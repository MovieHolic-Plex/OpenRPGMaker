import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(1337)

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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(img, x0, x1, y, color)


def draw_bread_slicer() -> Image.Image:
    """fa-lodge-bread-slicer: 32x32 px.
    A dark oval loaf sits between two thick slotted oak cheeks on a low cutting stand,
    with one pale slice tipped forward on the base.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    oak = PAL["cedar"]
    loaf_dk = PAL["darkwood"]
    loaf_wd = PAL["wood"]
    crumb = PAL["cream"]

    # 1. Ground contact shadow (opaque dark ink shades, pushed slightly right/down)
    hline(img, 5, 28, 28, ink[0])
    hline(img, 6, 27, 29, ink[0])
    px(img, 4, 28, ink[1])
    px(img, 29, 28, ink[1])
    px(img, 5, 29, ink[1])
    px(img, 28, 29, ink[1])
    vline(img, 29, 23, 27, ink[0])
    px(img, 30, 25, ink[1])
    px(img, 30, 26, ink[1])

    # 2. Low oak cutting stand feet
    # Left foot (x=4..9, y=26..28)
    rect(img, 4, 26, 9, 28, oak[0])
    rect(img, 5, 26, 6, 27, oak[3])
    rect(img, 7, 26, 8, 27, oak[2])
    # Right foot (x=22..27, y=26..28)
    rect(img, 22, 26, 27, 28, oak[0])
    rect(img, 23, 26, 24, 27, oak[2])
    rect(img, 25, 26, 26, 27, oak[1])

    # 3. Low oak cutting stand base board (3/4 top plane y=15..23 + front face y=24..26)
    hline(img, 4, 27, 15, oak[0])
    for y in range(16, 26):
        x_l = 3 if y == 16 else 2
        x_r = 28 if y == 16 else 29
        px(img, x_l, y, oak[0])
        px(img, x_r, y, oak[0])
    hline(img, 3, 28, 26, oak[0])

    # Top plane fill of cutting board (y=16..23)
    for y in range(16, 24):
        x_l = 4 if y == 16 else 3
        x_r = 27 if y == 16 else 28
        for x in range(x_l, x_r + 1):
            if y == 16 and x < 18:
                col = oak[6]
            elif x <= 4 and y < 23:
                col = oak[5]
            elif x >= 24:
                col = oak[3]
            else:
                col = oak[4]
            px(img, x, y, col)

    # Subtle oak wood grain on visible board top
    hline(img, 5, 9, 22, oak[5])
    hline(img, 21, 26, 22, oak[2])
    hline(img, 23, 27, 19, oak[2])
    hline(img, 4, 7, 18, oak[3])

    # Front thickness bevel and vertical face of cutting stand (y=24..25)
    hline(img, 3, 18, 24, oak[5])
    hline(img, 19, 26, 24, oak[4])
    hline(img, 27, 28, 24, oak[3])
    hline(img, 3, 14, 25, oak[3])
    hline(img, 15, 23, 25, oak[2])
    hline(img, 24, 28, 25, oak[1])

    # 4. Rear pillars of the two thick slotted oak cheeks (y=6..13)
    # Left cheek rear pillar (x=4..8, y=6..12) + vertical knife slot trench (y=12..13)
    rect(img, 4, 6, 8, 13, oak[0])
    hline(img, 5, 6, 7, oak[6])
    px(img, 7, 7, oak[5])
    hline(img, 5, 7, 8, oak[5])
    hline(img, 5, 7, 9, oak[4])
    for y in range(10, 12):
        px(img, 5, y, oak[3])
        px(img, 6, y, oak[2])
        px(img, 7, y, oak[2])
    # Deep knife guide slot channel at y=12..13
    hline(img, 5, 7, 12, oak[1])
    hline(img, 5, 7, 13, oak[0])

    # Right cheek rear pillar (x=23..27, y=6..12) + vertical knife slot trench (y=12..13)
    rect(img, 23, 6, 27, 13, oak[0])
    hline(img, 24, 25, 7, oak[5])
    px(img, 26, 7, oak[4])
    hline(img, 24, 26, 8, oak[4])
    hline(img, 24, 26, 9, oak[3])
    for y in range(10, 12):
        px(img, 24, y, oak[2])
        px(img, 25, y, oak[1])
        px(img, 26, y, oak[1])
    # Matching deep knife guide slot channel at y=12..13
    hline(img, 24, 26, 12, oak[1])
    hline(img, 24, 26, 13, oak[0])

    # 5. Dark oval loaf nestled between the two slotted oak cheeks (x=9..22, y=3..18)
    loaf_spans = {
        3: (13, 18),
        4: (11, 20),
        5: (10, 21),
        6: (9, 22),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (9, 22),
        15: (9, 22),
        16: (9, 22),
        17: (9, 22),
        18: (10, 21),
    }
    for y, (x0, x1) in loaf_spans.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0 or x == x1 or (y == 4 and (x <= 12 or x >= 19)):
                px(img, x, y, loaf_dk[0])
            else:
                # Top-left lit dark rye crust dome
                dx = (x - 13.0) / 5.5
                dy = (y - 7.5) / 5.5
                d = math.hypot(dx, dy)
                if d < 0.55:
                    col = loaf_wd[4]
                elif d < 0.9:
                    col = loaf_wd[3]
                elif x < 17 and y < 12:
                    col = loaf_dk[4]
                elif x < 19 and y < 14:
                    col = loaf_dk[3]
                elif x < 21:
                    col = loaf_dk[2]
                else:
                    col = loaf_dk[1]
                px(img, x, y, col)

    # Top-left crust highlights & 3 diagonal flour-dusted baker's score slashes
    px(img, 12, 5, loaf_wd[5])
    px(img, 13, 5, loaf_wd[5])
    for sx, sy in [(12, 6), (13, 6), (14, 7)]:
        px(img, sx, sy, crumb[3])
        px(img, sx, sy + 1, loaf_dk[2])
    for sx, sy in [(13, 9), (14, 9), (15, 10), (16, 10)]:
        px(img, sx, sy, crumb[3])
        px(img, sx, sy + 1, loaf_dk[2])
    for sx, sy in [(15, 11), (16, 12), (17, 12)]:
        px(img, sx, sy, loaf_wd[6])
        px(img, sx, sy + 1, loaf_dk[1])

    # Freshly sliced vertical front face of the dark loaf at the slot line (y=12..18)
    cut_arch = {
        12: (12, 19),
        13: (10, 21),
        14: (9, 22),
        15: (9, 22),
        16: (9, 22),
        17: (9, 22),
        18: (10, 21),
    }
    for y, (x0, x1) in cut_arch.items():
        for x in range(x0, x1 + 1):
            is_crust = (
                y == 12
                or (y == 13 and (x <= 11 or x >= 20))
                or x == x0
                or x == x1
            )
            if is_crust:
                col = loaf_dk[0] if (x == x0 or x == x1) else loaf_dk[2]
                px(img, x, y, col)
            else:
                # Shaded inner crumb face just behind the tipped slice
                if y >= 15:
                    col = crumb[1] if x >= 16 else crumb[2]
                else:
                    col = crumb[3] if x <= 15 else crumb[2]
                px(img, x, y, col)

    # 6. Front pillars of the two thick slotted oak cheeks (y=14..21)
    # Left cheek front pillar (x=4..8, y=14..21)
    rect(img, 4, 14, 8, 21, oak[0])
    # Crisp bright top face right in front of the dark y=12..13 knife slot
    hline(img, 5, 6, 14, oak[6])
    px(img, 7, 14, oak[5])
    hline(img, 5, 7, 15, oak[5])
    hline(img, 5, 7, 16, oak[4])
    for y in range(17, 21):
        px(img, 5, y, oak[3])
        px(img, 6, y, oak[3] if y < 19 else oak[2])
        px(img, 7, y, oak[2])
    # Contact shade on cutting board around left cheek
    hline(img, 5, 8, 22, oak[2])

    # Right cheek front pillar (x=23..27, y=14..21)
    rect(img, 23, 14, 27, 21, oak[0])
    hline(img, 24, 25, 14, oak[5])
    px(img, 26, 14, oak[4])
    hline(img, 24, 26, 15, oak[4])
    hline(img, 24, 26, 16, oak[3])
    for y in range(17, 21):
        px(img, 24, y, oak[2])
        px(img, 25, y, oak[2] if y < 19 else oak[1])
        px(img, 26, y, oak[1])
    hline(img, 24, 27, 22, oak[1])

    # 7. One pale slice tipped forward on the base (x=10..21, y=16..23)
    # Upper arched crust thickness of the tipped slice (y=16..17)
    hline(img, 12, 19, 16, loaf_wd[0])
    hline(img, 12, 15, 17, loaf_wd[4])
    hline(img, 16, 19, 17, loaf_wd[3])
    px(img, 11, 17, loaf_wd[0])
    px(img, 20, 17, loaf_wd[0])

    # Broad pale crumb face of the slice tilted toward top-front (y=18..22)
    for y in range(18, 23):
        px(img, 10, y, loaf_wd[1])
        px(img, 21, y, loaf_dk[0])
        for x in range(11, 21):
            if y == 18 and (x == 11 or x == 20):
                col = loaf_wd[3] if x == 11 else loaf_wd[2]
            elif x + y <= 31:
                col = crumb[6]
            elif x + y <= 35:
                col = crumb[5]
            elif x <= 18:
                col = crumb[4]
            else:
                col = crumb[3]
            px(img, x, y, col)

    # Small bread-crumb pores on the pale slice + dark bottom crust resting on the stand
    px(img, 13, 20, crumb[4])
    px(img, 16, 19, crumb[3])
    px(img, 18, 21, crumb[3])
    px(img, 14, 21, crumb[4])
    hline(img, 11, 20, 23, loaf_wd[0])
    # Cast shadow of the tipped slice onto the base board
    px(img, 21, 23, oak[1])
    px(img, 22, 23, oak[2])

    # Tiny scattered bread crumbs on the oak stand
    px(img, 8, 23, crumb[5])
    px(img, 23, 22, crumb[4])

    _ = draw
    return img


def draw_sap_pail_pack() -> Image.Image:
    """fa-sap-pail-pack: 32x48 px.
    A broad maple-sap pail sits in the lower fork of an upright pack frame,
    with its oval lid visible between two leather shoulder straps.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    ink = PAL["ink"]
    ash = PAL["cedar"]      # Upright wooden pack frame & lower fork
    strap = PAL["brick"]    # Deep russet saddle-leather shoulder straps
    brass = PAL["yellow"]   # Brass buckles & rivets
    tin = PAL["steel"]      # Broad galvanized maple-sap pail & oval lid

    # 1. Ground contact shadow under frame posts & protruding lower fork
    for y, (x0, x1) in [(43, (5, 26)), (44, (4, 27)), (45, (5, 27)), (46, (7, 25))]:
        hline(img, x0, x1, y, ink[0])
        px(img, x0, y, ink[1])
        px(img, x1, y, ink[1])

    # 2. Upright wooden pack frame (tall side posts, arched top crossbar, back slats)
    # Left upright post (x=5..8, y=3..44)
    rect(img, 5, 3, 8, 44, ash[0])
    hline(img, 6, 7, 4, ash[6])  # Top 3/4 bevel of post
    for y in range(5, 44):
        px(img, 6, y, ash[5] if y < 22 else ash[4])
        px(img, 7, y, ash[3] if y < 28 else ash[2])

    # Right upright post (x=23..26, y=3..44)
    rect(img, 23, 3, 26, 44, ash[0])
    hline(img, 24, 25, 4, ash[5])  # Top 3/4 bevel of post
    for y in range(5, 44):
        px(img, 24, y, ash[4] if y < 22 else ash[3])
        px(img, 25, y, ash[2] if y < 28 else ash[1])

    # Top arched wooden crossbar mortised between upright posts (x=7..24, y=2..8)
    for x in range(8, 24):
        y_top = 2 if 11 <= x <= 20 else 3
        px(img, x, y_top, ash[0])
        px(img, x, y_top + 1, ash[6] if x < 17 else ash[5])  # Top plane
        px(img, x, y_top + 2, ash[5] if x < 17 else ash[4])  # Top plane front lip
        px(img, x, y_top + 3, ash[4] if x < 16 else ash[3])  # Front face
        px(img, x, y_top + 4, ash[3] if x < 16 else ash[2])  # Lower front face
        px(img, x, y_top + 5, ash[0])

    # Middle horizontal wooden cross-slat (x=8..23, y=12..16)
    hline(img, 8, 23, 12, ash[0])
    hline(img, 8, 16, 13, ash[5])
    hline(img, 17, 23, 13, ash[4])
    hline(img, 8, 16, 14, ash[3])
    hline(img, 17, 23, 14, ash[2])
    hline(img, 8, 15, 15, ash[2])
    hline(img, 16, 23, 15, ash[1])
    hline(img, 8, 23, 16, ash[0])

    # Lower rear cross-beam behind the sap pail (x=7..24, y=35..41)
    rect(img, 7, 36, 24, 42, ash[0])
    rect(img, 8, 37, 23, 41, ash[2])

    # 3. Two leather shoulder straps sweeping down left & right so the oval lid sits clearly between them
    # Left shoulder strap: anchored at (9..12, 6..9), arches outward along (4..8, 10..26), ties at (5..8, 26..29)
    left_strap_rows = {
        6: (9, 12),
        7: (8, 12),
        8: (7, 11),
        9: (6, 10),
        10: (5, 9),
        11: (5, 9),
        12: (4, 8),
        13: (4, 8),
        14: (4, 8),
        15: (4, 8),
        16: (4, 8),
        17: (4, 8),
        18: (4, 8),
        19: (4, 8),
        20: (4, 8),
        21: (4, 8),
        22: (4, 8),
        23: (4, 8),
        24: (4, 8),
        25: (5, 8),
        26: (5, 8),
        27: (5, 8),
        28: (6, 8),
    }
    for y, (x0, x1) in left_strap_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (6, 28):
                px(img, x, y, strap[0])
            elif y <= 10:
                # Top arched shoulder pad plane (bright 3/4 top surface)
                px(img, x, y, strap[5] if x <= x0 + 2 else strap[4])
            else:
                if x == x0 + 1:
                    col = strap[5] if y < 18 else strap[4]
                elif x == x0 + 2:
                    col = strap[4] if y < 20 else strap[3]
                else:
                    col = strap[2]
                px(img, x, y, col)

    # Brass rivet at top anchor + brass adjustment buckle on left strap
    px(img, 10, 7, brass[4])
    rect(img, 4, 15, 8, 17, brass[1])
    hline(img, 5, 7, 15, brass[5])
    px(img, 5, 16, brass[4])
    px(img, 6, 16, strap[2])
    px(img, 7, 16, brass[3])
    hline(img, 5, 7, 17, brass[2])

    # Right shoulder strap: anchored at (19..22, 6..9), arches outward along (23..27, 10..26), ties at (23..26, 26..29)
    right_strap_rows = {
        y: (31 - x1, 31 - x0) for y, (x0, x1) in left_strap_rows.items()
    }
    for y, (x0, x1) in right_strap_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (6, 28):
                px(img, x, y, strap[0])
            elif y <= 10:
                px(img, x, y, strap[4] if x <= x0 + 2 else strap[3])
            else:
                if x == x0 + 1:
                    col = strap[4] if y < 18 else strap[3]
                elif x == x0 + 2:
                    col = strap[3] if y < 20 else strap[2]
                else:
                    col = strap[1]
                px(img, x, y, col)

    # Brass rivet at top anchor + brass adjustment buckle on right strap
    px(img, 21, 7, brass[3])
    rect(img, 23, 15, 27, 17, brass[0])
    hline(img, 24, 26, 15, brass[4])
    px(img, 24, 16, brass[3])
    px(img, 25, 16, strap[1])
    px(img, 26, 16, brass[2])
    hline(img, 24, 26, 17, brass[1])

    # 4. Broad galvanized maple-sap pail sitting in the lower fork (x=7..24, y=18..41)
    # Pail cylindrical body (y=23..41), broad 18px upper diameter tapering slightly to 16px
    for y in range(23, 42):
        if y < 35:
            x0, x1 = 7, 24
        elif y < 39:
            x0, x1 = 8, 23
        elif y == 39:
            x0, x1 = 9, 22
        elif y == 40:
            x0, x1 = 10, 21
        else:
            x0, x1 = 12, 19

        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 41 or (y == 40 and (x <= 11 or x >= 20)):
                px(img, x, y, tin[0])
            else:
                # Cylindrical top-left lit metal shading across width
                rel = (x - x0) / max(1, (x1 - x0))
                if rel < 0.14:
                    col = tin[3]
                elif rel < 0.26:
                    col = tin[5]
                elif rel < 0.36:
                    col = tin[6]  # Specular highlight strip
                elif rel < 0.54:
                    col = tin[4]
                elif rel < 0.72:
                    col = tin[3]
                elif rel < 0.86:
                    col = tin[2]
                else:
                    col = tin[1]
                px(img, x, y, col)

    # Curved horizontal rolled rib hoop around mid-pail (following 3/4 cylinder curvature)
    for x in range(8, 24):
        ry = 32 if 11 <= x <= 20 else 31
        px(img, x, ry, tin[2])
        px(img, x, ry + 1, tin[5] if x < 16 else tin[3])

    # Wire bail handle resting across the upper front of the sap pail
    px(img, 7, 25, tin[2])
    px(img, 24, 25, tin[1])
    bail_pts = [
        (8, 26), (9, 27), (10, 28), (11, 29), (12, 29), (13, 30), (14, 30),
        (15, 30), (16, 30), (17, 30), (18, 30), (19, 29), (20, 29), (21, 28),
        (22, 27), (23, 26),
    ]
    for bx, by in bail_pts:
        px(img, bx, by, tin[6] if bx < 17 else tin[4])
        px(img, bx, by + 1, tin[1])

    # 5. Broad oval lid visible clearly between the two leather shoulder straps (x=7..24, y=18..27)
    lid_cx, lid_cy = 15.5, 22.5
    lid_rx, lid_ry = 8.4, 4.6
    for y in range(18, 28):
        for x in range(7, 25):
            nx = (x - lid_cx) / lid_rx
            ny = (y - lid_cy) / lid_ry
            d = nx * nx + ny * ny
            if d <= 1.04:
                if d >= 0.77:
                    px(img, x, y, tin[0])
                elif d >= 0.56:
                    # Raised rolled rim of the oval sap-pail lid
                    if nx + ny < -0.15:
                        px(img, x, y, tin[6])
                    elif nx + ny < 0.35:
                        px(img, x, y, tin[4])
                    else:
                        px(img, x, y, tin[2])
                else:
                    # Flat top oval surface of the lid (3/4 top plane)
                    val = nx * 0.7 + ny * 0.7
                    if val < -0.35:
                        col = tin[6]
                    elif val < 0.05:
                        col = tin[5]
                    elif val < 0.38:
                        col = tin[4]
                    else:
                        col = tin[3]
                    px(img, x, y, col)

    # Under-lid shadow skirt on top of bucket body
    for x in range(10, 22):
        px(img, x, 27, tin[0] if 12 <= x <= 19 else tin[1])
        px(img, x, 28, tin[1] if x >= 15 else tin[2])

    # Raised center metal loop handle on the oval lid
    px(img, 14, 22, tin[1])
    px(img, 17, 22, tin[0])
    px(img, 15, 21, tin[6])
    px(img, 16, 21, tin[5])
    px(img, 15, 22, tin[2])
    px(img, 16, 22, tin[1])

    # 6. Protruding wooden lower fork of the upright pack frame cradling the broad sap pail
    # Left fork prong jutting forward from left post and curving under/around the lower pail (x=3..12, y=29..42)
    left_fork = {
        29: (4, 7),
        30: (3, 7),
        31: (3, 7),
        32: (3, 8),
        33: (3, 8),
        34: (3, 9),
        35: (3, 9),
        36: (3, 10),
        37: (4, 11),
        38: (4, 12),
        39: (5, 12),
        40: (5, 12),
        41: (6, 12),
        42: (7, 11),
    }
    for y, (x0, x1) in left_fork.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (29, 42) or (y == 41 and x == 6):
                px(img, x, y, ash[0])
            elif y <= 38:
                # Clear 3/4 top surface of the left wooden fork arm
                if x == x0 + 1:
                    px(img, x, y, ash[6])
                elif x <= x1 - 2:
                    px(img, x, y, ash[5])
                else:
                    px(img, x, y, ash[4])
            elif y == 39:
                # Front bevel lip of left fork arm
                px(img, x, y, ash[5] if x < 9 else ash[4])
            else:
                # Front vertical face of left fork arm (3px thick wood)
                px(img, x, y, ash[3] if x < 9 else ash[2])

    # Right fork prong jutting forward from right post and curving under/around the lower pail (x=19..28, y=29..42)
    right_fork = {
        y: (31 - x1, 31 - x0) for y, (x0, x1) in left_fork.items()
    }
    for y, (x0, x1) in right_fork.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (29, 42) or (y == 41 and x == 25):
                px(img, x, y, ash[0])
            elif y <= 38:
                # 3/4 top surface of right wooden fork arm
                if x <= x0 + 2:
                    px(img, x, y, ash[5])
                elif x <= x1 - 2:
                    px(img, x, y, ash[4])
                else:
                    px(img, x, y, ash[3])
            elif y == 39:
                px(img, x, y, ash[4] if x < 23 else ash[3])
            else:
                px(img, x, y, ash[2] if x < 23 else ash[1])

    return img


def draw_hunt_lodge_banjo() -> Image.Image:
    """fa-hunt-lodge-banjo: 32x48 px.
    A long-necked banjo leans in a forked floor stand with a cream circular skin
    stretched across a deep orange gourd body.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    ink = PAL["ink"]
    stand = PAL["wood"]       # Walnut forked floor stand
    ebony = PAL["darkwood"]   # Long banjo fretboard, peghead, bridge, tailpiece
    gourd = PAL["orange"]     # Deep orange gourd body
    skin = PAL["cream"]       # Stretched circular parchment skin & ivory tuning pegs
    brass = PAL["yellow"]     # Brass skin tacks & tailpiece pin
    wire = PAL["steel"]       # Subtle string glints on dark neck

    # 1. Ground contact shadow under forked floor stand & gourd bowl
    for y, (x0, x1) in [(42, (6, 25)), (43, (4, 27)), (44, (4, 28)), (45, (5, 27)), (46, (8, 24))]:
        hline(img, x0, x1, y, ink[0])
        px(img, x0, y, ink[1])
        px(img, x1, y, ink[1])

    # 2. Forked floor stand — splayed wooden base legs, upright column & rear yoke
    # Rear base hub block (x=11..20, y=36..41)
    rect(img, 11, 36, 20, 41, stand[0])
    rect(img, 12, 37, 19, 40, stand[3])

    # Left splayed floor-stand base leg (x=4..12, y=37..44)
    left_leg = {
        37: (9, 12),
        38: (7, 12),
        39: (5, 11),
        40: (4, 10),
        41: (4, 10),
        42: (4, 9),
        43: (4, 9),
        44: (5, 8),
    }
    for y, (x0, x1) in left_leg.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (37, 44) or (y == 43 and x == 9):
                px(img, x, y, stand[0])
            elif y <= 40:
                px(img, x, y, stand[6] if x == x0 + 1 else stand[5])
            elif y == 41:
                px(img, x, y, stand[4])
            else:
                px(img, x, y, stand[3] if x <= 6 else stand[2])

    # Right splayed floor-stand base leg (x=19..27, y=37..44)
    right_leg = {
        y: (31 - x1, 31 - x0) for y, (x0, x1) in left_leg.items()
    }
    for y, (x0, x1) in right_leg.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (37, 44) or (y == 43 and x == 22):
                px(img, x, y, stand[0])
            elif y <= 40:
                px(img, x, y, stand[5] if x <= x0 + 2 else stand[4])
            elif y == 41:
                px(img, x, y, stand[3])
            else:
                px(img, x, y, stand[2] if x <= 24 else stand[1])

    # Upright stand column rising behind-right of the leaning neck (x=17..20, y=15..25)
    rect(img, 17, 15, 20, 25, stand[0])
    for y in range(15, 25):
        px(img, 18, y, stand[4] if y < 20 else stand[3])
        px(img, 19, y, stand[2])

    # Rear cross-bridge of the stand's upper Y-fork behind the banjo neck (x=10..21, y=13..16)
    rect(img, 10, 13, 21, 16, stand[0])
    hline(img, 11, 20, 14, stand[4])
    hline(img, 11, 20, 15, stand[2])

    # 3. Deep orange gourd body leaning back in the stand (x=5..26, y=22..43)
    # Plump organic gourd bowl: thick upper rim + wide lower-mid swell + deep 3/4 bottom bowl
    gourd_cx, gourd_cy = 15.5, 32.8
    for y in range(22, 44):
        # Slightly pear/gourd-shaped radius (fuller in lower half y=30..39)
        t = (y - 22) / 21.0
        rx = 10.2 + 0.9 * math.sin(t * math.pi) + (0.5 if t > 0.45 else -0.2)
        ry = 10.8
        ny = (y - gourd_cy) / ry
        for x in range(5, 27):
            nx = (x - gourd_cx) / rx
            d = nx * nx + ny * ny
            if d <= 1.0:
                # Check 4-neighbor boundary for crisp 1px orange[0] outline
                is_edge = False
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ty = y + oy
                    tt = max(0.0, min(1.0, (ty - 22) / 21.0))
                    trx = 10.2 + 0.9 * math.sin(tt * math.pi) + (0.5 if tt > 0.45 else -0.2)
                    tnx = (x + ox - gourd_cx) / trx
                    tny = (ty - gourd_cy) / ry
                    if ty < 22 or ty > 43 or (tnx * tnx + tny * tny) > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    px(img, x, y, gourd[0])
                else:
                    # Rich 3D bulbous gourd volume lit from top-left
                    lx = (x - 11.0) / 10.0
                    ly = (y - 28.0) / 10.0
                    ld = math.hypot(lx, ly)
                    if ld < 0.36:
                        col = gourd[5]
                    elif ld < 0.72:
                        col = gourd[4]
                    elif ld < 1.18:
                        col = gourd[3]
                    elif ld < 1.58:
                        col = gourd[2]
                    else:
                        col = gourd[1]
                    px(img, x, y, col)

    # Organic gourd contour rib accents on the thick lower gourd belly (y=38..41)
    for rx, ry, rc in [
        (11, 39, gourd[2]), (12, 40, gourd[2]), (12, 41, gourd[1]),
        (19, 39, gourd[1]), (18, 40, gourd[1]), (18, 41, gourd[1]),
        (7, 27, gourd[5]), (7, 28, gourd[5]), (8, 25, gourd[5]),
    ]:
        px(img, rx, ry, rc)

    # Two small wooden front cradle rest-pegs on the stand base supporting the gourd flanks
    rect(img, 7, 38, 9, 41, stand[0])
    px(img, 8, 39, stand[5])
    px(img, 8, 40, stand[3])
    rect(img, 22, 38, 24, 41, stand[0])
    px(img, 23, 39, stand[4])
    px(img, 23, 40, stand[2])

    # 4. Cream circular skin stretched across the upper-front face of the orange gourd (x=8..23, y=23..37)
    skin_cx, skin_cy = 15.5, 30.0
    skin_rx, skin_ry = 7.5, 7.2
    for y in range(23, 38):
        for x in range(8, 24):
            nx = (x - skin_cx) / skin_rx
            ny = (y - skin_cy) / skin_ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.78:
                    # Recessed stretched skin rim against orange gourd lip
                    px(img, x, y, skin[0] if (nx + ny > 0.1) else skin[1])
                else:
                    val = nx * 0.65 + ny * 0.65
                    if val < -0.35:
                        col = skin[6]
                    elif val < 0.08:
                        col = skin[5]
                    elif val < 0.45:
                        col = skin[4]
                    else:
                        col = skin[3]
                    px(img, x, y, col)

    # Brass tacks securing the stretched cream circular skin around the gourd opening
    for tx, ty in [
        (11, 24), (20, 24), (9, 27), (22, 27),
        (9, 32), (22, 32), (11, 35), (20, 35),
    ]:
        px(img, tx, ty, brass[3])

    # 5. Long banjo neck, peghead, 5th-string drone peg, bridge, tailpiece & strings
    # Long neck (x=13..18, y=9..24)
    for y in range(9, 25):
        px(img, 13, y, ebony[0])
        px(img, 18, y, ebony[0])
        px(img, 14, y, ebony[3])
        px(img, 15, y, ebony[2])
        px(img, 16, y, ebony[2])
        px(img, 17, y, ebony[1])  # 3/4 side thickness of neck

    # Fret markers along the long fingerboard
    for fy in (11, 14, 17, 20, 23):
        hline(img, 14, 16, fy, stand[4])

    # Authentic 5th-string drone tuning peg halfway down the left side of the neck (y=18)
    px(img, 11, 18, skin[5])
    px(img, 12, 18, ebony[1])
    px(img, 11, 19, skin[0])

    # Scrolled lodge peghead / headstock at top (x=12..19, y=2..9)
    head_rows = {
        2: (14, 17),
        3: (13, 18),
        4: (12, 19),
        5: (12, 19),
        6: (12, 19),
        7: (12, 19),
        8: (13, 18),
    }
    for y, (x0, x1) in head_rows.items():
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0 or x == x1:
                px(img, x, y, ebony[0])
            elif y == 3:
                # 3/4 top bevel of tilted headstock
                px(img, x, y, stand[5] if x <= 15 else stand[4])
            else:
                px(img, x, y, ebony[3] if x <= 15 else ebony[2])

    # Small inlaid lodge diamond dot on peghead + ivory nut at y=9
    px(img, 15, 5, skin[4])
    px(img, 16, 5, skin[3])
    hline(img, 14, 16, 9, skin[5])

    # 4 ivory tuning pegs flanking the headstock (2 left, 2 right)
    for py in (4, 7):
        # Left peg
        px(img, 9, py, skin[0])
        px(img, 10, py, skin[6])
        px(img, 11, py, ebony[2])
        px(img, 10, py + 1, skin[1])
        # Right peg
        px(img, 20, py, ebony[1])
        px(img, 21, py, skin[5])
        px(img, 22, py, skin[0])
        px(img, 21, py + 1, skin[1])

    # Strings running down the neck and stretched across the cream circular skin
    for sy in range(10, 25, 2):
        px(img, 14, sy, wire[4])
        px(img, 16, sy + 1 if sy + 1 < 25 else sy, wire[3])
    for sy in range(25, 37):
        px(img, 14, sy, skin[2])
        px(img, 16, sy, skin[2])

    # Dark wooden bridge resting on the lower half of the cream skin (y=33)
    hline(img, 13, 18, 33, ebony[1])
    hline(img, 14, 16, 33, stand[4])
    hline(img, 14, 18, 34, skin[2])  # Bridge contact shadow on parchment skin

    # Wooden tailpiece & brass endpin at the bottom rim of the skin (y=36..38)
    rect(img, 14, 36, 17, 38, ebony[0])
    px(img, 15, 36, ebony[3])
    px(img, 16, 36, ebony[2])
    px(img, 15, 37, brass[4])
    px(img, 16, 37, brass[3])

    # 6. Front wooden prongs of the forked floor stand's upper Y-fork embracing the neck (y=11..16)
    # Left fork horn (x=9..13, y=11..16)
    rect(img, 9, 11, 12, 15, stand[0])
    hline(img, 10, 11, 12, stand[6])  # Top 3/4 plane of fork prong
    px(img, 12, 12, stand[5])
    hline(img, 10, 11, 13, stand[4])  # Front face of fork prong
    hline(img, 10, 12, 14, stand[3])
    px(img, 12, 15, stand[0])

    # Right fork horn (x=18..22, y=11..16)
    rect(img, 19, 11, 22, 15, stand[0])
    hline(img, 20, 21, 12, stand[5])  # Top 3/4 plane of fork prong
    px(img, 19, 12, stand[4])
    hline(img, 20, 21, 13, stand[3])  # Front face of fork prong
    hline(img, 19, 21, 14, stand[2])
    px(img, 19, 15, stand[0])

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-bread-slicer", (32, 32), draw_bread_slicer()),
        ("fa-sap-pail-pack", (32, 48), draw_sap_pail_pack()),
        ("fa-hunt-lodge-banjo", (32, 48), draw_hunt_lodge_banjo()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()