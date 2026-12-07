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


C = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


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


def draw_leaf_from_mask(
    img: Image.Image,
    mask: set[tuple[int, int]],
    outline_col: tuple[int, int, int, int],
    shade_fn,
) -> None:
    for x, y in mask:
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_border = True
                break
        if is_border:
            px(img, x, y, outline_col)
        else:
            px(img, x, y, shade_fn(x, y))


def build_rhubarb() -> Image.Image:
    """32x32 px: Three broad crinkled leaves spread like fans above a rhubarb crown,
    exposing thick crimson stalks that converge at the pale cut stub in front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = C["foliage"]
    mapl = C["maple"]
    red = C["red"]
    pink = C["pink"]
    crm = C["cream"]
    kin = C["kinari"]
    soil = C["soil"]

    # 1. Soft opaque contact shadow under the crown and low leaf tips
    hline(img, 8, 23, 27, soil[0])
    hline(img, 6, 25, 28, soil[0])
    hline(img, 7, 24, 29, soil[0])
    hline(img, 10, 21, 30, soil[0])
    hline(img, 9, 22, 28, soil[1])
    hline(img, 11, 20, 29, soil[1])
    # Subtle ground shadow drops under outer fan leaves
    hline(img, 3, 6, 22, soil[0])
    hline(img, 25, 28, 22, soil[0])

    # 2. Dark interior canopy pocket so crimson stalks have deep contrast
    draw.polygon([(10, 13), (21, 13), (21, 25), (10, 25)], fill=fol[0])
    draw.rectangle([11, 14, 13, 21], fill=fol[1])
    draw.rectangle([18, 14, 20, 21], fill=fol[1])

    # 3. Back-center broad crinkled fan leaf (y = 1..14, x = 7..24)
    back_spans = {
        1: [(11, 14), (17, 20)],
        2: [(9, 22)],
        3: [(8, 23)],
        4: [(7, 24)],
        5: [(7, 24)],
        6: [(8, 23)],
        7: [(7, 24)],
        8: [(8, 23)],
        9: [(9, 22)],
        10: [(10, 21)],
        11: [(11, 20)],
        12: [(12, 19)],
        13: [(13, 18)],
        14: [(14, 17)],
    }
    back_mask: set[tuple[int, int]] = set()
    for y, segs in back_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                back_mask.add((x, y))

    def shade_back_leaf(x: int, y: int) -> tuple[int, int, int, int]:
        # Crinkled puckered waves between veins, lit from top-left
        wave = (x + y * 2) % 4
        if y <= 4:
            return fol[6] if (x <= 15 and wave < 2) else (fol[5] if x <= 19 else fol[4])
        if y <= 8:
            if x <= 14:
                return fol[6] if wave == 0 else (fol[5] if wave < 3 else fol[3])
            return fol[5] if wave == 0 else (fol[4] if wave < 3 else fol[2])
        if y <= 11:
            return fol[4] if x <= 15 else (fol[3] if wave < 2 else fol[2])
        return fol[2] if x <= 15 else fol[1]

    draw_leaf_from_mask(img, back_mask, fol[0], shade_back_leaf)
    # Back-center leaf fan veins & crinkled highlights
    vline(img, 15, 4, 10, fol[6])
    vline(img, 16, 8, 11, fol[4])
    px(img, 15, 11, pink[4])
    px(img, 15, 12, red[4])
    px(img, 16, 12, mapl[3])
    for vx, vy in [(14, 7), (13, 6), (12, 5), (11, 4), (13, 9), (11, 8), (10, 7)]:
        px(img, vx, vy, fol[6])
    for vx, vy in [(17, 7), (18, 6), (19, 5), (20, 4), (18, 9), (20, 8), (21, 7)]:
        px(img, vx, vy, fol[5])
    # Deep crinkle dimples on back leaf
    for dx, dy in [(12, 6), (13, 8), (18, 5), (19, 7), (21, 6), (17, 10)]:
        px(img, dx, dy, fol[2])

    # 4. Left broad crinkled fan leaf (x = 1..13, y = 5..21)
    left_spans = {
        5: [(5, 9)],
        6: [(3, 11)],
        7: [(2, 12)],
        8: [(1, 12)],
        9: [(1, 13)],
        10: [(2, 13)],
        11: [(1, 13)],
        12: [(1, 13)],
        13: [(1, 12)],
        14: [(2, 12)],
        15: [(1, 11)],
        16: [(1, 11)],
        17: [(2, 10)],
        18: [(2, 9)],
        19: [(3, 8)],
        20: [(4, 7)],
    }
    left_mask: set[tuple[int, int]] = set()
    for y, segs in left_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                left_mask.add((x, y))

    def shade_left_leaf(x: int, y: int) -> tuple[int, int, int, int]:
        if y in (10, 14):
            return fol[3] if x <= 7 else fol[2]
        if y >= 17:
            return fol[3] if x <= 5 else fol[2]
        if x <= 6 and y <= 13:
            return fol[6] if (x + y) % 3 != 0 else fol[5]
        if y <= 9:
            return fol[5]
        return fol[4] if x <= 9 else fol[3]

    draw_leaf_from_mask(img, left_mask, fol[0], shade_left_leaf)
    # Left leaf fan veins & crinkle troughs
    for vx, vy in [(9, 14), (8, 13), (7, 11), (6, 10), (5, 8), (4, 7)]:
        px(img, vx, vy, fol[6])
    for vx, vy in [(8, 14), (6, 13), (5, 12), (3, 12), (7, 15), (5, 16), (4, 16)]:
        px(img, vx, vy, fol[6] if vx <= 5 else fol[5])
    for dx, dy in [(5, 10), (6, 10), (4, 14), (6, 14), (7, 17), (6, 18)]:
        px(img, dx, dy, fol[2])
    px(img, 10, 15, pink[4])
    px(img, 9, 15, red[4])

    # 5. Right broad crinkled fan leaf (x = 18..30, y = 5..21)
    right_spans = {
        5: [(22, 26)],
        6: [(20, 28)],
        7: [(19, 29)],
        8: [(19, 30)],
        9: [(18, 30)],
        10: [(18, 29)],
        11: [(18, 30)],
        12: [(18, 30)],
        13: [(19, 30)],
        14: [(19, 29)],
        15: [(20, 30)],
        16: [(20, 30)],
        17: [(21, 29)],
        18: [(22, 29)],
        19: [(23, 28)],
        20: [(24, 27)],
    }
    right_mask: set[tuple[int, int]] = set()
    for y, segs in right_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                right_mask.add((x, y))

    def shade_right_leaf(x: int, y: int) -> tuple[int, int, int, int]:
        if y in (10, 14):
            return fol[2] if x <= 25 else fol[1]
        if y >= 17:
            return fol[2] if x <= 25 else fol[1]
        if x <= 24 and y <= 9:
            return fol[5] if (x + y) % 3 == 0 else fol[4]
        if x >= 27:
            return fol[2] if y >= 12 else fol[3]
        return fol[4] if y <= 12 else fol[3]

    draw_leaf_from_mask(img, right_mask, fol[0], shade_right_leaf)
    # Right leaf fan veins & crinkle crests
    for vx, vy in [(21, 14), (22, 13), (23, 11), (24, 10), (25, 8), (26, 7)]:
        px(img, vx, vy, fol[5])
    for vx, vy in [(23, 13), (25, 12), (27, 12), (23, 15), (25, 16), (27, 16)]:
        px(img, vx, vy, fol[4])
    px(img, 23, 6, fol[6])
    px(img, 24, 6, fol[5])
    px(img, 21, 15, pink[3])
    px(img, 22, 15, mapl[3])

    # 6. Three thick crimson stalks converging toward the crown
    # Center-back thick stalk (x = 14..17, y = 13..24)
    for y in range(13, 25):
        px(img, 13, y, mapl[0])
        px(img, 14, y, red[5] if 15 <= y <= 19 else red[4])
        px(img, 15, y, red[3] if y <= 20 else pink[3])
        px(img, 16, y, mapl[3] if y <= 19 else mapl[2])
        px(img, 17, y, mapl[1])
        px(img, 18, y, mapl[0])

    # Left thick crimson stalk curving down-right from left fan leaf to crown
    left_stalk_x = {
        15: 9,
        16: 9,
        17: 10,
        18: 10,
        19: 10,
        20: 11,
        21: 11,
        22: 11,
        23: 12,
        24: 12,
        25: 12,
        26: 13,
    }
    for y, sx in left_stalk_x.items():
        px(img, sx - 1, y, mapl[0])
        if y <= 22:
            px(img, sx, y, red[5] if 16 <= y <= 20 else red[4])
            px(img, sx + 1, y, red[3])
            px(img, sx + 2, y, mapl[2])
        else:
            px(img, sx, y, pink[4])
            px(img, sx + 1, y, red[4] if y == 23 else pink[3])
            px(img, sx + 2, y, mapl[3] if y == 23 else pink[2])
        px(img, sx + 3, y, mapl[0])

    # Right thick crimson stalk curving down-left from right fan leaf to crown
    right_stalk_x = {
        15: 20,
        16: 20,
        17: 19,
        18: 19,
        19: 19,
        20: 18,
        21: 18,
        22: 18,
        23: 17,
        24: 17,
        25: 17,
        26: 16,
    }
    for y, sx in right_stalk_x.items():
        px(img, sx - 1, y, mapl[0])
        if y <= 22:
            px(img, sx, y, red[4] if 16 <= y <= 20 else red[3])
            px(img, sx + 1, y, mapl[3])
            px(img, sx + 2, y, mapl[1])
        else:
            px(img, sx, y, pink[3])
            px(img, sx + 1, y, mapl[2])
            px(img, sx + 2, y, mapl[1])
        px(img, sx + 3, y, mapl[0])

    # 7. Woody rhubarb crown husks wrapping the converging stalk bases (y = 25..28)
    # Left crown husk
    for cx, cy, col in [
        (8, 26, soil[0]), (8, 27, soil[0]), (9, 25, soil[0]), (10, 25, soil[0]),
        (9, 26, soil[3]), (10, 26, soil[2]), (11, 26, soil[1]),
        (9, 27, soil[2]), (10, 27, soil[2]), (11, 27, soil[1]), (12, 27, soil[1]),
        (9, 28, soil[0]), (10, 28, soil[0]), (11, 28, soil[0]), (12, 28, soil[0]),
    ]:
        px(img, cx, cy, col)
    # Right crown husk
    for cx, cy, col in [
        (21, 25, soil[0]), (22, 25, soil[0]), (23, 26, soil[0]), (23, 27, soil[0]),
        (20, 26, soil[1]), (21, 26, soil[2]), (22, 26, soil[1]),
        (19, 27, soil[1]), (20, 27, soil[1]), (21, 27, soil[1]), (22, 27, soil[0]),
        (19, 28, soil[0]), (20, 28, soil[0]), (21, 28, soil[0]),
    ]:
        px(img, cx, cy, col)

    # 8. Pale cut stub in front (x = 13..18, y = 21..28)
    # 3/4 oval pale sliced cross-section on top (y = 21..24)
    hline(img, 14, 17, 21, crm[0])
    px(img, 13, 22, crm[0])
    px(img, 14, 22, crm[6])
    px(img, 15, 22, crm[6])
    px(img, 16, 22, crm[5])
    px(img, 17, 22, crm[4])
    px(img, 18, 22, crm[0])

    px(img, 13, 23, crm[0])
    px(img, 14, 23, crm[6])
    px(img, 15, 23, crm[5])
    px(img, 16, 23, kin[4])
    px(img, 17, 23, kin[3])
    px(img, 18, 23, crm[0])

    # Rosy skin rim along front lip of the cut and short front stalk stub wall
    px(img, 13, 24, mapl[0])
    px(img, 14, 24, pink[5])
    px(img, 15, 24, pink[4])
    px(img, 16, 24, pink[4])
    px(img, 17, 24, pink[3])
    px(img, 18, 24, mapl[0])

    px(img, 13, 25, mapl[0])
    px(img, 14, 25, pink[5])
    px(img, 15, 25, pink[4])
    px(img, 16, 25, pink[3])
    px(img, 17, 25, pink[2])
    px(img, 18, 25, mapl[0])

    px(img, 13, 26, mapl[0])
    px(img, 14, 26, pink[4])
    px(img, 15, 26, red[4])
    px(img, 16, 26, red[3])
    px(img, 17, 26, mapl[2])
    px(img, 18, 26, mapl[0])

    px(img, 13, 27, soil[0])
    px(img, 14, 27, pink[3])
    px(img, 15, 27, mapl[3])
    px(img, 16, 27, mapl[2])
    px(img, 17, 27, mapl[1])
    px(img, 18, 27, soil[0])

    hline(img, 14, 17, 28, soil[0])

    return img


def build_croquet_set() -> Image.Image:
    """32x16 px: A stout white croquet hoop stands in the turf with a large red wooden
    ball under its crown and a blue ball against the front foot."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    fol = C["foliage"]
    lawn = C["lawn"]
    wht = C["white"]
    red = C["red"]
    blu = C["blue"]

    # 1. Turf patch in 3/4 view (x = 1..30, y = 7..15) with contact shadow
    turf_spans = {
        7: (6, 23),
        8: (3, 27),
        9: (2, 29),
        10: (1, 30),
        11: (1, 30),
        12: (2, 30),
        13: (3, 29),
        14: (5, 28),
        15: (8, 26),
    }
    turf_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in turf_spans.items():
        for x in range(x1, x2 + 1):
            turf_mask.add((x, y))

    # Grass tuft notches along upper rim
    for gx in (4, 8, 15, 24, 26):
        turf_mask.add((gx, 7))

    def shade_turf(x: int, y: int) -> tuple[int, int, int, int]:
        if y >= 14:
            return fol[1]
        if y == 13:
            return fol[2] if x < 20 else fol[1]
        # Contact shadow pockets under red ball, hoop posts, and blue ball
        if 9 <= x <= 18 and 10 <= y <= 12:
            return fol[1]
        if 19 <= x <= 28 and 12 <= y <= 14:
            return fol[1]
        if x <= 8 and y <= 10:
            return fol[6] if (x + y) % 3 == 0 else lawn[5]
        if (x * 3 + y * 5) % 7 == 0:
            return lawn[5]
        if (x + y) % 2 == 0:
            return lawn[3]
        return lawn[1] if x > 22 else lawn[2]

    draw_leaf_from_mask(img, turf_mask, fol[0], shade_turf)
    # Extra crisp contact shadow at bottom underside
    hline(img, 8, 26, 15, fol[0])
    hline(img, 5, 8, 14, fol[0])
    hline(img, 25, 28, 14, fol[0])

    # 2. Stout white croquet hoop standing in 3/4 view
    # Back-left leg planted at (x = 5..8, y = 2..11), crown (x = 5..22, y = 0..3),
    # front-right leg ("front foot") planted deeper/lower at (x = 19..22, y = 2..13).
    # Back-left leg
    for y in range(2, 11):
        px(img, 5, y, wht[0])
        px(img, 6, y, wht[6] if y <= 7 else wht[5])
        px(img, 7, y, wht[4] if y <= 8 else wht[3])
        px(img, 8, y, wht[0])
    # Turf blades wrapping back-left leg foot
    px(img, 5, 11, fol[0])
    px(img, 6, 11, lawn[5])
    px(img, 7, 10, lawn[3])
    px(img, 7, 11, fol[1])
    px(img, 8, 11, fol[0])

    # Front-right leg ("front foot", extends down to y = 13)
    for y in range(2, 13):
        px(img, 19, y, wht[0])
        px(img, 20, y, wht[5] if y <= 9 else wht[4])
        px(img, 21, y, wht[3] if y <= 9 else wht[2])
        px(img, 22, y, wht[0])
    # Turf cuff at front foot base
    px(img, 19, 13, fol[0])
    px(img, 20, 13, lawn[3])
    px(img, 20, 14, fol[0])

    # Stout arched crown (x = 5..22, y = 0..3) showing bright 3/4 top plane
    hline(img, 7, 20, 0, wht[0])
    px(img, 6, 1, wht[0])
    hline(img, 7, 18, 1, wht[6])
    hline(img, 19, 20, 1, wht[5])
    px(img, 21, 1, wht[0])

    px(img, 5, 2, wht[0])
    hline(img, 6, 8, 2, wht[6])
    hline(img, 9, 18, 2, wht[5])
    hline(img, 19, 20, 2, wht[4])
    px(img, 21, 2, wht[3])
    px(img, 22, 2, wht[0])

    px(img, 5, 3, wht[0])
    px(img, 6, 3, wht[6])
    px(img, 7, 3, wht[4])
    hline(img, 8, 19, 3, wht[2])
    px(img, 20, 3, wht[4])
    px(img, 21, 3, wht[3])
    px(img, 22, 3, wht[0])

    # Crown inner-underside outline
    hline(img, 8, 19, 4, wht[0])

    # 3. Large red wooden ball (8x8 sphere at x = 10..17, y = 4..11) right under the crown
    red_rows = {
        4: (12, 15),
        5: (11, 16),
        6: (10, 17),
        7: (10, 17),
        8: (10, 17),
        9: (10, 17),
        10: (11, 16),
        11: (12, 15),
    }
    red_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in red_rows.items():
        for x in range(x1, x2 + 1):
            red_mask.add((x, y))

    def shade_red_ball(x: int, y: int) -> tuple[int, int, int, int]:
        # Turned wooden ball with top-left specular gleam and subtle lathe band
        dx = x - 12.2
        dy = y - 6.3
        dist = math.hypot(dx, dy)
        if (x, y) in ((12, 6), (13, 6), (12, 7)):
            return red[5]
        # Subtle turned-wood equator band at y == 8
        if y == 8 and 11 <= x <= 16:
            return red[4] if x <= 12 else (red[3] if x <= 14 else red[1])
        if dist < 2.1:
            return red[4]
        if dist < 3.4:
            return red[3]
        if dist < 4.5:
            return red[2]
        return red[1]

    draw_leaf_from_mask(img, red_mask, red[0], shade_red_ball)
    # Ground contact shadow directly beneath the red ball
    hline(img, 11, 16, 12, fol[0])

    # 4. Blue wooden ball (7x7 sphere at x = 21..27, y = 8..14) resting against front foot
    blue_rows = {
        8: (23, 25),
        9: (22, 26),
        10: (21, 27),
        11: (21, 27),
        12: (21, 27),
        13: (22, 26),
        14: (23, 25),
    }
    blue_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in blue_rows.items():
        for x in range(x1, x2 + 1):
            blue_mask.add((x, y))

    def shade_blue_ball(x: int, y: int) -> tuple[int, int, int, int]:
        if (x, y) in ((23, 10), (22, 10)):
            return blu[5]
        dx = x - 22.8
        dy = y - 10.2
        dist = math.hypot(dx, dy)
        if dist < 1.8:
            return blu[4]
        if dist < 2.9:
            return blu[3]
        if dist < 3.9:
            return blu[2]
        return blu[1]

    draw_leaf_from_mask(img, blue_mask, blu[0], shade_blue_ball)
    # Contact shadow under blue ball
    hline(img, 22, 26, 15, fol[0])

    return img


def build_cold_frame_melon() -> Image.Image:
    """16x16 px: A single oval golden melon rests on a three-lobed straw pad,
    with a curled stem on top and broad ivory stripes bending around its front."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    yel = C["yellow"]
    org = C["orange"]
    crm = C["cream"]
    strw = C["straw"]
    fol = C["foliage"]
    soil = C["soil"]

    # 1. Opaque contact shadow under the three straw lobes
    hline(img, 1, 4, 13, soil[0])
    hline(img, 11, 14, 13, soil[0])
    px(img, 4, 14, soil[0])
    px(img, 11, 14, soil[0])
    hline(img, 5, 10, 15, soil[0])

    # 2. Three-lobed straw pad (left lobe x=0..4, center-front lobe x=4..11, right lobe x=11..15)
    # Left straw lobe
    hline(img, 1, 3, 8, strw[0])
    px(img, 0, 9, strw[0])
    px(img, 1, 9, strw[5])
    px(img, 2, 9, strw[4])
    px(img, 0, 10, strw[0])
    px(img, 1, 10, strw[4])
    px(img, 2, 10, strw[5])
    px(img, 3, 10, strw[3])
    px(img, 0, 11, strw[0])
    px(img, 1, 11, strw[3])
    px(img, 2, 11, strw[4])
    px(img, 3, 11, strw[2])
    px(img, 4, 11, strw[1])
    hline(img, 1, 4, 12, strw[0])

    # Right straw lobe
    hline(img, 12, 14, 8, strw[0])
    px(img, 13, 9, strw[3])
    px(img, 14, 9, strw[2])
    px(img, 15, 9, strw[0])
    px(img, 12, 10, strw[2])
    px(img, 13, 10, strw[3])
    px(img, 14, 10, strw[1])
    px(img, 15, 10, strw[0])
    px(img, 11, 11, strw[1])
    px(img, 12, 11, strw[2])
    px(img, 13, 11, strw[2])
    px(img, 14, 11, strw[1])
    px(img, 15, 11, strw[0])
    hline(img, 11, 14, 12, strw[0])

    # Center-front straw lobe protruding forward (x = 4..11, y = 12..14)
    px(img, 4, 12, strw[0])
    px(img, 5, 12, strw[3])
    px(img, 6, 12, strw[1])
    px(img, 7, 12, strw[2])
    px(img, 8, 12, strw[1])
    px(img, 9, 12, strw[2])
    px(img, 10, 12, strw[1])
    px(img, 11, 12, strw[0])

    px(img, 4, 13, strw[0])
    px(img, 5, 13, strw[4])
    px(img, 6, 13, strw[5])
    px(img, 7, 13, strw[4])
    px(img, 8, 13, strw[3])
    px(img, 9, 13, strw[2])
    px(img, 10, 13, strw[1])
    px(img, 11, 13, strw[0])

    hline(img, 5, 10, 14, strw[0])

    # 3. Oval golden melon (x = 2..13, y = 3..11) with broad 2px ivory stripes bending around front
    # Row y = 3: top outline
    hline(img, 5, 10, 3, yel[0])

    # Row y = 4: upper top plane around stem calyx
    px(img, 3, 4, yel[0])
    px(img, 4, 4, yel[0])
    px(img, 5, 4, yel[4])
    px(img, 6, 4, crm[6])
    px(img, 7, 4, fol[3])  # stem attachment calyx
    px(img, 8, 4, fol[1])
    px(img, 9, 4, crm[5])
    px(img, 10, 4, yel[3])
    px(img, 11, 4, yel[0])
    px(img, 12, 4, yel[0])

    # Row y = 5: top-front transition, stripes curve outward from top crown
    px(img, 2, 5, yel[0])
    px(img, 3, 5, yel[5])
    px(img, 4, 5, crm[6])
    px(img, 5, 5, crm[6])
    px(img, 6, 5, yel[4])
    px(img, 7, 5, yel[3])
    px(img, 8, 5, org[4])
    px(img, 9, 5, crm[5])
    px(img, 10, 5, crm[4])
    px(img, 11, 5, yel[3])
    px(img, 12, 5, yel[2])
    px(img, 13, 5, yel[0])

    # Row y = 6: upper equator, two broad 2px ivory stripes (x=4..5 and x=9..10)
    px(img, 2, 6, yel[0])
    px(img, 3, 6, yel[4])
    px(img, 4, 6, crm[6])
    px(img, 5, 6, crm[5])
    px(img, 6, 6, yel[3])
    px(img, 7, 6, org[4])
    px(img, 8, 6, yel[3])
    px(img, 9, 6, crm[5])
    px(img, 10, 6, crm[4])
    px(img, 11, 6, yel[2])
    px(img, 12, 6, yel[1])
    px(img, 13, 6, yel[0])

    # Row y = 7: plump front belly, stripes bow widest across front curve
    px(img, 2, 7, yel[0])
    px(img, 3, 7, yel[3])
    px(img, 4, 7, crm[6])
    px(img, 5, 7, crm[5])
    px(img, 6, 7, org[4])
    px(img, 7, 7, yel[3])
    px(img, 8, 7, yel[2])
    px(img, 9, 7, crm[5])
    px(img, 10, 7, crm[4])
    px(img, 11, 7, yel[2])
    px(img, 12, 7, yel[1])
    px(img, 13, 7, yel[0])

    # Row y = 8: lower belly
    px(img, 2, 8, yel[0])
    px(img, 3, 8, yel[3])
    px(img, 4, 8, crm[5])
    px(img, 5, 8, crm[4])
    px(img, 6, 8, yel[3])
    px(img, 7, 8, yel[2])
    px(img, 8, 8, org[3])
    px(img, 9, 8, crm[4])
    px(img, 10, 8, crm[3])
    px(img, 11, 8, yel[1])
    px(img, 12, 8, yel[1])
    px(img, 13, 8, yel[0])

    # Row y = 9: stripes bend inward around the rounded lower front!
    px(img, 2, 9, yel[0])
    px(img, 3, 9, yel[2])
    px(img, 4, 9, yel[2])
    px(img, 5, 9, crm[4])
    px(img, 6, 9, crm[3])
    px(img, 7, 9, yel[2])
    px(img, 8, 9, crm[3])
    px(img, 9, 9, crm[2])
    px(img, 10, 9, yel[1])
    px(img, 11, 9, yel[1])
    px(img, 12, 9, yel[0])
    px(img, 13, 9, strw[0])

    # Row y = 10: shaded underside curving into straw pad
    px(img, 3, 10, yel[0])
    px(img, 4, 10, yel[0])
    px(img, 5, 10, yel[1])
    px(img, 6, 10, crm[2])
    px(img, 7, 10, yel[1])
    px(img, 8, 10, crm[2])
    px(img, 9, 10, yel[1])
    px(img, 10, 10, yel[1])
    px(img, 11, 10, yel[0])
    px(img, 12, 10, yel[0])

    # Row y = 11: bottom melon outline resting in straw
    hline(img, 5, 10, 11, yel[0])

    # 4. Curled stem on top (x = 6..10, y = 0..3) with open 1px curl eye at (8, 2)
    hline(img, 7, 9, 0, fol[0])
    px(img, 6, 1, fol[0])
    px(img, 7, 1, fol[5])
    px(img, 8, 1, fol[6])
    px(img, 9, 1, fol[4])
    px(img, 10, 1, fol[0])

    px(img, 6, 2, fol[0])
    px(img, 7, 2, fol[5])
    # (8, 2) left transparent so the curl loop reads clearly at 1x
    px(img, 9, 2, fol[3])
    px(img, 10, 2, fol[0])

    px(img, 6, 3, fol[0])
    px(img, 7, 3, fol[4])
    px(img, 8, 3, fol[0])
    px(img, 9, 3, fol[0])

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-rhubarb", (32, 32), build_rhubarb()),
        ("fa-garden-croquet-set", (32, 16), build_croquet_set()),
        ("fa-garden-cold-frame-melon", (16, 16), build_cold_frame_melon()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()