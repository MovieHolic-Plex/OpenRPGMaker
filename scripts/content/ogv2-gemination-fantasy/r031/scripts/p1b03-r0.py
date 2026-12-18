import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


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


def rect_fill(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_knights_gauntlet_pair() -> Image.Image:
    """32x16: Two oversized silver gauntlets palm-down, overlapping fingers forward, flared cuffs lined in blue velvet."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    S = PAL["steel"]
    CW = PAL["coolwhite"]
    B = PAL["blue"]
    Y = PAL["yellow"]
    ASP = PAL["asphalt"]
    PAV = PAL["pavement"]

    # Contact shadows under cuffs, thumbs, palms, and overlapping front fingers
    hline(img, 2, 8, 8, ASP[0])
    hline(img, 3, 8, 9, PAV[0])
    hline(img, 23, 29, 8, ASP[0])
    hline(img, 23, 28, 9, PAV[0])

    hline(img, 5, 11, 13, ASP[0])
    hline(img, 6, 10, 14, PAV[0])
    hline(img, 20, 26, 13, ASP[0])
    hline(img, 21, 25, 14, PAV[0])

    hline(img, 9, 22, 14, ASP[0])
    hline(img, 11, 20, 15, PAV[0])
    hline(img, 13, 18, 15, ASP[0])

    # --- LEFT GAUNTLET ---
    # Blue velvet lining inside flared upper-left cuff opening
    hline(img, 2, 4, 2, B[0])
    for x, c in [(1, B[0]), (2, B[4]), (3, B[4]), (4, B[3])]:
        px(img, x, 3, c)
    for x, c in [(1, B[0]), (2, B[4]), (3, B[2]), (4, B[1])]:
        px(img, x, 4, c)
    for x, c in [(1, B[0]), (2, B[3]), (3, B[1]), (4, B[1]), (5, B[2])]:
        px(img, x, 5, c)
    for x, c in [(1, B[0]), (2, B[2]), (3, B[2]), (4, B[1]), (5, B[3])]:
        px(img, x, 6, c)
    hline(img, 2, 5, 7, B[0])

    # Left flared silver cuff bell (3/4 top plane + lower side bevel)
    hline(img, 4, 9, 1, S[0])
    for x, c in [(5, S[0]), (6, S[6]), (7, S[6]), (8, S[5]), (9, S[5]), (10, S[0])]:
        px(img, x, 2, c)
    for x, c in [(5, S[0]), (6, S[6]), (7, CW[5]), (8, CW[5]), (9, S[5]), (10, S[4]), (11, S[0])]:
        px(img, x, 3, c)
    for x, c in [(5, S[0]), (6, S[5]), (7, S[6]), (8, S[6]), (9, S[5]), (10, S[4]), (11, S[1]), (12, S[0])]:
        px(img, x, 4, c)
    for x, c in [(6, S[0]), (7, S[4]), (8, Y[4]), (9, S[5]), (10, S[1]), (11, S[5]), (12, S[4]), (13, S[0])]:
        px(img, x, 5, c)
    for x, c in [(6, S[0]), (7, S[3]), (8, S[3]), (9, S[1]), (10, S[5]), (11, S[6]), (12, S[5]), (13, S[4]), (14, S[0])]:
        px(img, x, 6, c)
    for x, c in [(6, S[1]), (7, S[2]), (8, S[1]), (9, S[4]), (10, S[5]), (11, S[6]), (12, S[5]), (13, S[4]), (14, S[3]), (15, S[0])]:
        px(img, x, 7, c)
    hline(img, 5, 8, 8, S[0])

    # Left dorsal hand plate & knuckle gadlings
    for x, c in [(8, S[0]), (9, S[4]), (10, Y[4]), (11, S[5]), (12, CW[5]), (13, S[4]), (14, CW[5]), (15, S[0])]:
        px(img, x, 8, c)
    for x, c in [(9, S[3]), (10, S[4]), (11, CW[5]), (12, S[1]), (13, S[5]), (14, S[1])]:
        px(img, x, 9, c)
    for x, c in [(9, S[2]), (10, S[1]), (11, S[1]), (12, S[4])]:
        px(img, x, 10, c)

    # Left armored thumb (palm-down on outer-left front)
    hline(img, 6, 8, 8, S[0])
    for x, c in [(5, S[0]), (6, S[5]), (7, S[6]), (8, S[4]), (9, S[0])]:
        px(img, x, 9, c)
    for x, c in [(5, S[0]), (6, S[4]), (7, S[1]), (8, S[4]), (9, S[0])]:
        px(img, x, 10, c)
    for x, c in [(5, S[0]), (6, S[2]), (7, S[3]), (8, S[2]), (9, S[0])]:
        px(img, x, 11, c)
    hline(img, 6, 8, 12, S[0])

    # --- RIGHT GAUNTLET ---
    # Blue velvet lining inside flared upper-right cuff opening
    hline(img, 27, 29, 2, B[0])
    for x, c in [(27, B[3]), (28, B[4]), (29, B[4]), (30, B[0])]:
        px(img, x, 3, c)
    for x, c in [(27, B[1]), (28, B[2]), (29, B[3]), (30, B[0])]:
        px(img, x, 4, c)
    for x, c in [(26, B[2]), (27, B[1]), (28, B[1]), (29, B[3]), (30, B[0])]:
        px(img, x, 5, c)
    for x, c in [(26, B[3]), (27, B[1]), (28, B[2]), (29, B[2]), (30, B[0])]:
        px(img, x, 6, c)
    hline(img, 26, 29, 7, B[0])

    # Right flared silver cuff bell (lit from top-left, shaded toward right)
    hline(img, 22, 27, 1, S[0])
    for x, c in [(21, S[0]), (22, S[6]), (23, S[5]), (24, S[5]), (25, S[4]), (26, S[0])]:
        px(img, x, 2, c)
    for x, c in [(20, S[0]), (21, CW[5]), (22, S[6]), (23, S[5]), (24, S[4]), (25, S[3]), (26, S[0])]:
        px(img, x, 3, c)
    for x, c in [(19, S[0]), (20, S[1]), (21, S[5]), (22, S[5]), (23, S[4]), (24, S[4]), (25, S[3]), (26, S[0])]:
        px(img, x, 4, c)
    for x, c in [(18, S[0]), (19, S[5]), (20, S[4]), (21, S[1]), (22, S[4]), (23, Y[3]), (24, S[3]), (25, S[0])]:
        px(img, x, 5, c)
    for x, c in [(17, S[0]), (18, S[5]), (19, S[5]), (20, S[4]), (21, S[3]), (22, S[1]), (23, S[2]), (24, S[2]), (25, S[0])]:
        px(img, x, 6, c)
    for x, c in [(16, S[0]), (17, S[5]), (18, S[5]), (19, S[4]), (20, S[4]), (21, S[3]), (22, S[2]), (23, S[1]), (24, S[1]), (25, S[1])]:
        px(img, x, 7, c)
    hline(img, 23, 26, 8, S[0])

    # Right dorsal hand plate & knuckle gadlings
    for x, c in [(16, S[0]), (17, CW[5]), (18, S[4]), (19, S[6]), (20, S[4]), (21, Y[3]), (22, S[3]), (23, S[0])]:
        px(img, x, 8, c)
    for x, c in [(17, S[1]), (18, S[5]), (19, S[1]), (20, S[5]), (21, S[3]), (22, S[2])]:
        px(img, x, 9, c)
    for x, c in [(19, S[3]), (20, S[1]), (21, S[1]), (22, S[2])]:
        px(img, x, 10, c)

    # Right armored thumb (palm-down on outer-right front)
    hline(img, 23, 25, 8, S[0])
    for x, c in [(22, S[0]), (23, S[5]), (24, S[4]), (25, S[3]), (26, S[0])]:
        px(img, x, 9, c)
    for x, c in [(22, S[0]), (23, S[4]), (24, S[1]), (25, S[3]), (26, S[0])]:
        px(img, x, 10, c)
    for x, c in [(22, S[0]), (23, S[2]), (24, S[2]), (25, S[1]), (26, S[0])]:
        px(img, x, 11, c)
    hline(img, 23, 25, 12, S[0])

    # --- OVERLAPPING ARTICULATED FINGERS POINTING FORWARD ---
    # Outer pinky fingers pointing forward
    for x, c in [(9, S[0]), (10, S[4]), (11, S[5]), (12, S[3])]:
        px(img, x, 11, c)
    for x, c in [(9, S[0]), (10, S[2]), (11, S[3]), (12, S[2])]:
        px(img, x, 12, c)
    hline(img, 10, 12, 13, S[0])

    for x, c in [(19, S[3]), (20, S[4]), (21, S[3]), (22, S[0])]:
        px(img, x, 11, c)
    for x, c in [(19, S[2]), (20, S[2]), (21, S[1]), (22, S[0])]:
        px(img, x, 12, c)
    hline(img, 19, 21, 13, S[0])

    # Layer 1 (back-center): Left index finger pointing forward-right
    hline(img, 13, 16, 7, S[0])
    for x, c in [(13, S[5]), (14, S[1]), (15, S[6]), (16, S[4]), (17, S[0])]:
        px(img, x, 8, c)

    # Layer 2 (front-bottom overlap): Right ring finger reaching forward-left
    for x, c in [(12, S[0]), (13, S[5]), (14, S[4]), (15, S[1]), (16, S[4]), (17, S[3]), (18, S[2]), (19, S[0])]:
        px(img, x, 13, c)
    hline(img, 13, 18, 14, S[0])

    # Layer 3 (middle overlap): Left middle/ring finger crossing over to the right
    hline(img, 12, 18, 12, S[0])
    for x, c in [(12, S[5]), (13, S[6]), (14, S[1]), (15, S[6]), (16, S[5]), (17, S[1]), (18, CW[5]), (19, S[0])]:
        px(img, x, 11, c)

    # Layer 4 (upper-front overlap): Right index/middle finger crossing over to the left
    hline(img, 12, 18, 10, S[0])
    for x, c in [(11, S[0]), (12, CW[5]), (13, S[5]), (14, S[1]), (15, S[6]), (16, S[5]), (17, S[1]), (18, S[4]), (19, S[0])]:
        px(img, x, 9, c)

    return img


def _outline_from_spans(img: Image.Image, spans: dict[int, tuple[int, int]], outline_col: tuple[int, int, int, int]) -> None:
    ys = sorted(spans.keys())
    for y in ys:
        xl, xr = spans[y]
        for x in range(xl, xr + 1):
            is_edge = (x == xl) or (x == xr)
            if (y - 1) not in spans or x < spans[y - 1][0] or x > spans[y - 1][1]:
                is_edge = True
            if (y + 1) not in spans or x < spans[y + 1][0] or x > spans[y + 1][1]:
                is_edge = True
            if is_edge:
                px(img, x, y, outline_col)


def draw_court_mirror() -> Image.Image:
    """32x32: Three leaf-shaped silver mirrors open like a fan from a single gilded foot, side mirrors angled toward broad central glass."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    S = PAL["steel"]
    CW = PAL["coolwhite"]
    G = PAL["glass"]
    Y = PAL["yellow"]
    ASP = PAL["asphalt"]
    PAV = PAL["pavement"]

    # Contact shadow under single gilded foot and lower side mirror tips
    hline(img, 8, 23, 29, ASP[0])
    hline(img, 7, 24, 30, PAV[0])
    hline(img, 9, 22, 30, ASP[0])
    hline(img, 10, 21, 31, PAV[0])

    # --- 1. LEFT NARROW LEAF MIRROR (fanned left & angled forward-right toward central glass) ---
    left_spans = {
        5: (3, 4),
        6: (2, 5),
        7: (2, 7),
        8: (1, 8),
        9: (1, 8),
        10: (1, 9),
        11: (1, 9),
        12: (1, 9),
        13: (2, 9),
        14: (2, 10),
        15: (2, 10),
        16: (3, 10),
        17: (3, 10),
        18: (4, 10),
        19: (5, 11),
        20: (6, 11),
        21: (7, 12),
        22: (9, 12),
    }
    for y, (xl, xr) in left_spans.items():
        for x in range(xl, xr + 1):
            # 3/4 outer-left and top silver bevel (lit from top-left)
            if y <= 7:
                c = CW[5] if x <= xl + 1 else S[5]
            elif x == xl + 1:
                c = CW[5] if y <= 12 else S[6]
            elif x == xl + 2:
                c = S[4] if y <= 15 else S[3]
            elif x >= xr - 1 or y >= 20:
                c = S[3]
            else:
                # Foreshortened narrow leaf glass angled toward central mirror
                if y == 8:
                    c = G[1]
                elif (x + y) in (17, 18):
                    c = G[6]
                elif (x + y) == 19:
                    c = G[5]
                elif y <= 13:
                    c = G[3]
                else:
                    c = G[2]
            px(img, x, y, c)
    _outline_from_spans(img, left_spans, S[0])

    # --- 2. RIGHT NARROW LEAF MIRROR (fanned right & angled forward-left catching top-left light) ---
    right_spans = {y: (31 - xr, 31 - xl) for y, (xl, xr) in left_spans.items()}
    for y, (xl, xr) in right_spans.items():
        for x in range(xl, xr + 1):
            if y <= 7:
                c = S[6] if x <= xl + 2 else S[4]
            elif x == xr - 1:
                c = S[1] if y >= 13 else S[2]
            elif x == xr - 2:
                c = S[3] if y <= 14 else S[2]
            elif x <= xl + 1 or y >= 20:
                c = S[4]
            else:
                # Angled glass facing front-left toward light & central glass
                if y == 8:
                    c = G[1]
                elif (x + y) == 36:
                    c = CW[5]
                elif (x + y) in (35, 37):
                    c = G[6]
                elif y <= 14:
                    c = G[5]
                else:
                    c = G[4]
            px(img, x, y, c)
    _outline_from_spans(img, right_spans, S[0])

    # --- 3. BROAD CENTRAL LEAF-SHAPED SILVER MIRROR ---
    center_spans = {
        1: (15, 16),
        2: (14, 17),
        3: (12, 19),
        4: (11, 20),
        5: (10, 21),
        6: (10, 21),
        7: (9, 22),
        8: (9, 22),
        9: (10, 21),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (10, 21),
        14: (9, 22),
        15: (9, 22),
        16: (10, 21),
        17: (10, 21),
        18: (11, 20),
        19: (12, 19),
        20: (13, 18),
        21: (14, 17),
    }
    glass_spans = {
        5: (13, 18),
        6: (12, 19),
        7: (11, 20),
        8: (11, 20),
        9: (11, 20),
        10: (11, 20),
        11: (11, 20),
        12: (11, 20),
        13: (11, 20),
        14: (11, 20),
        15: (11, 20),
        16: (12, 19),
        17: (12, 19),
        18: (13, 18),
        19: (14, 17),
    }
    for y, (xl, xr) in center_spans.items():
        for x in range(xl, xr + 1):
            # 3/4 visible top thickness of silver leaf arch (y=2..4) and side frames
            if y <= 4:
                if x <= 14:
                    c = CW[5] if y >= 3 else S[6]
                elif x <= 16:
                    c = S[6]
                else:
                    c = S[5] if x <= 18 else S[4]
            elif y in glass_spans and glass_spans[y][0] <= x <= glass_spans[y][1]:
                gxl, gxr = glass_spans[y]
                # 1px top overhang shadow inside silver frame
                if y == 5 or (y in (6, 7) and (x == gxl or x == gxr)):
                    c = G[0] if y == 5 else G[1]
                elif (x + y) == 23:
                    c = CW[5]
                elif (x + y) in (22, 24):
                    c = G[6]
                elif (x + y) == 28:
                    c = G[5]
                elif x <= 13 and y <= 14:
                    c = G[5]
                elif x >= 18 and y >= 14:
                    c = G[2]
                elif y >= 18:
                    c = G[2]
                else:
                    c = G[4] if (x + y) < 28 else G[3]
            else:
                # Silver leaf bezel around broad central glass
                if x <= 15:
                    c = S[6] if y <= 11 else S[5]
                else:
                    c = S[4] if y <= 11 else S[2]
            px(img, x, y, c)
    _outline_from_spans(img, center_spans, S[0])
    # Highlight bead on leaf finial apex
    px(img, 15, 2, CW[5])
    px(img, 16, 2, S[6])

    # --- 4. SINGLE GILDED FOOT & FAN HINGE CLASP (3/4 top-down pedestal) ---
    # Central golden calyx clasp & three radiating fan arms
    hline(img, 15, 16, 19, Y[0])
    for x, c in [(14, Y[0]), (15, Y[5]), (16, Y[4]), (17, Y[0])]:
        px(img, x, 20, c)
    for x, c in [
        (9, Y[0]), (10, Y[5]), (11, Y[4]), (12, Y[3]),
        (13, Y[1]), (14, Y[5]), (15, Y[5]), (16, Y[4]), (17, Y[3]), (18, Y[1]),
        (19, Y[3]), (20, Y[4]), (21, Y[2]), (22, Y[0]),
    ]:
        px(img, x, 21, c)
    for x, c in [
        (9, Y[0]), (10, Y[4]), (11, Y[3]), (12, Y[2]),
        (13, Y[4]), (14, Y[5]), (15, Y[4]), (16, Y[3]), (17, Y[2]), (18, Y[2]),
        (19, Y[2]), (20, Y[2]), (21, Y[1]), (22, Y[0]),
    ]:
        px(img, x, 22, c)
    for x, c in [(10, Y[0]), (11, Y[0]), (12, Y[0]), (13, Y[3]), (14, Y[4]), (15, Y[3]), (16, Y[2]), (17, Y[1]), (18, Y[1]), (19, Y[0]), (20, Y[0]), (21, Y[0])]:
        px(img, x, 23, c)

    # Gilded stem neck
    for x, c in [(12, Y[0]), (13, Y[4]), (14, Y[5]), (15, Y[4]), (16, Y[3]), (17, Y[2]), (18, Y[1]), (19, Y[0])]:
        px(img, x, 24, c)

    # Gilded foot: clearly visible 3/4 elliptical top plane (y=25..26) + sculpted front claw skirt (y=27..29)
    for x, c in [(10, Y[0]), (11, Y[5]), (12, Y[5]), (13, Y[5]), (14, Y[4]), (15, Y[4]), (16, Y[4]), (17, Y[3]), (18, Y[3]), (19, Y[3]), (20, Y[2]), (21, Y[0])]:
        px(img, x, 25, c)
    for x, c in [(9, Y[0]), (10, Y[5]), (11, Y[5]), (12, Y[5]), (13, Y[4]), (14, Y[4]), (15, Y[4]), (16, Y[3]), (17, Y[3]), (18, Y[3]), (19, Y[2]), (20, Y[2]), (21, Y[1]), (22, Y[0])]:
        px(img, x, 26, c)
    for x, c in [(9, Y[0]), (10, Y[4]), (11, Y[5]), (12, Y[3]), (13, Y[1]), (14, Y[4]), (15, Y[4]), (16, Y[3]), (17, Y[2]), (18, Y[1]), (19, Y[3]), (20, Y[2]), (21, Y[1]), (22, Y[0])]:
        px(img, x, 27, c)
    for x, c in [(9, Y[0]), (10, Y[3]), (11, Y[3]), (12, Y[2]), (13, Y[0]), (14, Y[2]), (15, Y[3]), (16, Y[2]), (17, Y[1]), (18, Y[0]), (19, Y[2]), (20, Y[1]), (21, Y[1]), (22, Y[0])]:
        px(img, x, 28, c)
    for x in [10, 11, 12, 14, 15, 16, 17, 19, 20, 21]:
        px(img, x, 29, Y[0])

    return img


def _draw_towel_roll(img: Image.Image, fx: int, fy: int, top_dy: int, right_bias: bool = False) -> None:
    """Draw one 11px-wide rolled white bath sheet with 3/4 receding cylindrical top plane and 11x9 blue spiral front face."""
    W = PAL["white"]
    B = PAL["blue"]

    # Top arch profile of the 11x9 circular cross-section for u in 0..10
    top_arch = {0: 3, 1: 2, 2: 1, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 1, 9: 2, 10: 3}

    # 1. Receding 3/4 cylindrical top plane
    for u in range(0, 11):
        x = fx + u
        y_back = fy + top_arch[u] - top_dy
        y_front = fy + top_arch[u]
        if u in (0, 10):
            vline(img, x, y_back, y_front, W[0])
            continue
        px(img, x, y_back, W[0])

        # Cylindrical top-left shading across u = 1..9
        if u == 1:
            base_w = W[4]
            stripe_b = B[3]
        elif u == 2:
            base_w = W[5]
            stripe_b = B[4]
        elif u in (3, 4, 5):
            base_w = W[6]
            stripe_b = B[5] if u <= 4 else B[4]
        elif u in (6, 7):
            base_w = W[5] if not right_bias else W[4]
            stripe_b = B[3]
        elif u == 8:
            base_w = W[4] if not right_bias else W[3]
            stripe_b = B[2]
        else:
            base_w = W[3] if not right_bias else W[2]
            stripe_b = B[1]

        for y in range(y_back + 1, y_front):
            rel = y - y_back
            # Woven blue decorative stripe wrapping over the curved towel cylinder
            if rel in (2, 3):
                c = stripe_b if rel == 2 else B[max(1, B.index(stripe_b) - 1)]
            else:
                # Subtle woven terry-cloth texture dot
                if (x + y) % 5 == 0 and u in (3, 5, 7) and rel != 1:
                    c = W[5] if base_w == W[6] else W[4]
                else:
                    c = base_w
            px(img, x, y, c)

    # 2. Front 11x9 circular face with crisp 1px-gapped blue spiral
    face_spans = {
        0: (3, 7),
        1: (2, 8),
        2: (1, 9),
        3: (0, 10),
        4: (0, 10),
        5: (0, 10),
        6: (1, 9),
        7: (2, 8),
        8: (3, 7),
    }
    spiral_pixels = {
        (7, 7): B[0],
        (8, 6): B[1],
        (8, 5): B[2],
        (8, 4): B[2],
        (8, 3): B[3],
        (7, 2): B[3],
        (6, 2): B[4],
        (5, 2): B[4],
        (4, 2): B[4],
        (3, 2): B[4],
        (2, 3): B[4],
        (2, 4): B[3],
        (2, 5): B[3],
        (3, 6): B[2],
        (4, 6): B[2],
        (5, 6): B[2],
        (6, 5): B[2],
        (6, 4): B[3],
        (5, 4): B[2],
        (4, 4): B[1],
    }

    for v, (ul, ur) in face_spans.items():
        y = fy + v
        for u in range(ul, ur + 1):
            x = fx + u
            is_outer_bottom_or_side = (
                (v == 8)
                or (u == ul and v >= 3)
                or (u == ur and v >= 3)
                or (v in (6, 7) and (u == ul or u == ur))
            )
            is_upper_rim = (
                (v == 0)
                or (v == 1 and u in (2, 8))
                or (v == 2 and u in (1, 9))
                or (v == 3 and u in (0, 10))
            )
            if is_outer_bottom_or_side:
                c = W[0]
            elif is_upper_rim:
                # Soft fabric crease separating receding top cylinder from front cut face
                c = W[0] if u in (0, 10) else W[2]
            elif (u, v) in spiral_pixels:
                c = spiral_pixels[(u, v)]
            else:
                if u + v <= 7:
                    c = W[6]
                elif u + v <= 11:
                    c = W[5]
                elif u + v <= 14:
                    c = W[4]
                else:
                    c = W[3]
            px(img, x, y, c)


def draw_royal_bath_sheet_rolls() -> Image.Image:
    """32x32: Low brass trolley holding three thick rolled towels with blue spiral ends facing forward above two broad wooden wheels."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["white"]
    Y = PAL["yellow"]
    WD = PAL["wood"]
    ASP = PAL["asphalt"]
    PAV = PAL["pavement"]

    # --- 1. CONTACT SHADOW ---
    hline(img, 3, 11, 30, ASP[0])
    hline(img, 4, 10, 31, PAV[0])
    hline(img, 5, 9, 31, ASP[0])

    hline(img, 19, 27, 30, ASP[0])
    hline(img, 20, 26, 31, PAV[0])
    hline(img, 21, 25, 31, ASP[0])

    hline(img, 11, 19, 29, PAV[0])
    hline(img, 12, 18, 30, PAV[0])

    # --- 2. TWO BROAD WOODEN WHEELS & BRASS UNDER-AXLE ---
    # Brass axle bar linking the two wheels beneath the low chassis
    hline(img, 11, 19, 24, Y[0])
    for x in range(11, 20):
        px(img, x, 25, Y[3] if x <= 14 else Y[2])
    hline(img, 11, 19, 26, Y[0])

    def draw_broad_wheel(wx: int, is_right: bool) -> None:
        # 7px-wide x 8px-tall broad cylindrical wooden wheel (y=23..30)
        hline(img, wx + 1, wx + 5, 23, WD[0])
        rows = {
            24: [WD[5], WD[6], WD[6], WD[5], WD[4]] if not is_right else [WD[3], WD[5], WD[5], WD[4], WD[3]],
            25: [WD[3], WD[4], WD[3], WD[3], WD[2]] if not is_right else [WD[2], WD[3], WD[3], WD[2], WD[2]],
            26: [WD[5], WD[6], WD[5], WD[4], WD[3]] if not is_right else [WD[3], WD[5], WD[4], WD[4], WD[3]],
            27: [WD[4], WD[4], WD[3], WD[3], WD[2]] if not is_right else [WD[2], WD[3], WD[3], WD[2], WD[2]],
            28: [WD[2], WD[2], WD[1], WD[2], WD[1]] if not is_right else [WD[1], WD[2], WD[1], WD[1], WD[1]],
        }
        for y, cols in rows.items():
            px(img, wx, y, WD[0])
            for i, c in enumerate(cols):
                px(img, wx + 1 + i, y, c)
            px(img, wx + 6, y, WD[0])
        for x, c in [(wx + 1, WD[0]), (wx + 2, WD[2]), (wx + 3, WD[1]), (wx + 4, WD[1]), (wx + 5, WD[0])]:
            px(img, x, 29, c)
        hline(img, wx + 2, wx + 4, 30, WD[0])

        # Outer brass axle fork/hub pin
        if not is_right:
            vline(img, 2, 24, 26, Y[0])
            for y, c in [(24, Y[4]), (25, Y[5]), (26, Y[3]), (27, Y[0])]:
                px(img, 3, y, c)
        else:
            vline(img, 28, 24, 26, Y[0])
            for y, c in [(24, Y[3]), (25, Y[4]), (26, Y[2]), (27, Y[0])]:
                px(img, 27, y, c)

    draw_broad_wheel(4, is_right=False)
    draw_broad_wheel(20, is_right=True)

    # --- 3. BACK BRASS TROLLEY PUSH-RAIL & RECEDING 3/4 SIDE BARS ---
    hline(img, 8, 22, 1, Y[0])
    px(img, 7, 2, Y[0])
    for x in range(8, 23):
        px(img, x, 2, Y[5] if x <= 16 else Y[4])
    px(img, 23, 2, Y[0])
    px(img, 6, 3, Y[0])
    hline(img, 7, 23, 3, Y[2])
    px(img, 24, 3, Y[0])

    # Receding brass side rails connecting back arch (x=6 / x=24, y=4) forward to front posts (x=2 / x=28, y=11)
    left_rail = [(6, 4), (5, 5), (5, 6), (4, 7), (4, 8), (3, 9), (3, 10)]
    for rx, ry in left_rail:
        px(img, rx - 1, ry, Y[0])
        px(img, rx, ry, Y[5])
        px(img, rx + 1, ry, Y[3])
    right_rail = [(24, 4), (25, 5), (25, 6), (26, 7), (26, 8), (27, 9), (27, 10)]
    for rx, ry in right_rail:
        px(img, rx - 1, ry, Y[2])
        px(img, rx, ry, Y[4])
        px(img, rx + 1, ry, Y[0])

    # --- 4. THREE THICK ROLLED TOWELS WITH BLUE SPIRAL ENDS ---
    # Lower-left and lower-right rolled bath sheets
    _draw_towel_roll(img, fx=4, fy=13, top_dy=5, right_bias=False)
    _draw_towel_roll(img, fx=16, fy=13, top_dy=5, right_bias=True)

    # Snug crease valley between the two lower rolls
    vline(img, 15, 10, 15, W[1])
    vline(img, 15, 16, 20, W[0])

    # Soft cast shadow where the top roll rests on the two lower rolls
    for x in range(9, 22):
        for y in range(9, 15):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (r, g, b) != (W[0][0], W[0][1], W[0][2]):
                px(img, x, y, W[2])

    # Upper centered rolled bath sheet
    _draw_towel_roll(img, fx=10, fy=7, top_dy=5, right_bias=False)

    # --- 5. FOREGROUND LOW BRASS TROLLEY CRADLE, FINIALS & FRONT TRAY ---
    # Front-left brass upright & finial knob
    hline(img, 1, 3, 10, Y[0])
    for x, c in [(1, Y[0]), (2, Y[5]), (3, Y[4]), (4, Y[0])]:
        px(img, x, 11, c)
    for y in range(12, 22):
        px(img, 1, y, Y[0])
        px(img, 2, y, Y[5] if y <= 17 else Y[4])
        px(img, 3, y, Y[3])
        if y <= 15 or y >= 20:
            px(img, 4, y, Y[0])

    # Front-right brass upright & finial knob
    hline(img, 27, 29, 10, Y[0])
    for x, c in [(26, Y[0]), (27, Y[4]), (28, Y[3]), (29, Y[0])]:
        px(img, x, 11, c)
    for y in range(12, 22):
        if y <= 15 or y >= 20:
            px(img, 26, y, Y[0])
        px(img, 27, y, Y[3])
        px(img, 28, y, Y[2])
        px(img, 29, y, Y[0])

    # Low brass tray upper lip cradling the lower towels (y=21) + front brass apron (y=22..23)
    px(img, 1, 21, Y[0])
    for x in [2, 3, 4, 5, 6, 12, 13, 14, 15, 16, 17, 18, 24, 25, 26, 27, 28]:
        px(img, x, 21, Y[5] if x <= 16 else Y[4])
    px(img, 29, 21, Y[0])

    px(img, 1, 22, Y[0])
    for x in range(2, 29):
        if x in (5, 15, 25):
            c = Y[5]  # Brass rivets along front apron
        elif x <= 14:
            c = Y[4]
        elif x <= 22:
            c = Y[3]
        else:
            c = Y[2]
        px(img, x, 22, c)
    px(img, 29, 22, Y[0])

    hline(img, 2, 28, 23, Y[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-knights-gauntlet-pair", (32, 16), draw_knights_gauntlet_pair()),
        ("fa-court-bellows-camera-free-mirror", (32, 32), draw_court_mirror()),
        ("fa-royal-bath-sheet-rolls", (32, 32), draw_royal_bath_sheet_rolls()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()