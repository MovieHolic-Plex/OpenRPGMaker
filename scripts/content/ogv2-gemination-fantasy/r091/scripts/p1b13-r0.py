import math
import os
from pathlib import Path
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, color)


def is_span_outline(spans: dict[int, tuple[int, int]], x: int, y: int) -> bool:
    t, b = spans[x]
    if y == t or y == b:
        return True
    if x - 1 not in spans or y < spans[x - 1][0] or y > spans[x - 1][1]:
        return True
    if x + 1 not in spans or y < spans[x + 1][0] or y > spans[x + 1][1]:
        return True
    return False


def draw_fallen_jackfruit() -> Image.Image:
    """32x16: Heavy yellow-green jackfruit on its side, knobbled belly, thick broken stem raised at narrow end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    moss = PAL["moss"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # Opaque ground contact shadow beneath the heavy belly
    draw.rectangle([4, 14, 22, 14], fill=soil[0])
    hline(img, 6, 20, 14, ink[0])
    hline(img, 5, 20, 15, soil[0])
    hline(img, 7, 18, 15, ink[0])

    # Knobbled jackfruit silhouette spans: heavy blunt left/center belly tapering to narrow right stem end
    spans = {
        2: (6, 10),
        3: (4, 12),
        4: (3, 13),
        5: (2, 13),
        6: (2, 14),
        7: (2, 14),
        8: (1, 14),
        9: (2, 14),
        10: (1, 14),
        11: (2, 14),
        12: (1, 14),
        13: (2, 14),
        14: (2, 14),
        15: (2, 13),
        16: (2, 14),
        17: (3, 13),
        18: (2, 13),
        19: (3, 13),
        20: (3, 12),
        21: (4, 12),
        22: (4, 11),
        23: (5, 11),
        24: (6, 10),
    }

    # Rind color ramp from dark yellow-green shadow to ripe yellow-green highlights
    rind_ramp = [moss[1], moss[2], moss[3], moss[4], moss[5], yellow[4]]

    for x, (t, b) in spans.items():
        u = (x - 2) / 22.0
        height = max(1, b - t)
        for y in range(t, b + 1):
            if is_span_outline(spans, x, y) and not (x == 24 and 7 <= y <= 9):
                put_px(img, x, y, moss[0])
                continue

            v = (y - t) / height
            # 3/4 top-down planes: ~40% top plane lit from top-left, 60% rounded knobbled front belly
            if v < 0.38:
                base_idx = 4 if u < 0.52 else 3
            elif v < 0.56:
                base_idx = 3 if u < 0.72 else 2
            elif v < 0.78:
                base_idx = 2 if u < 0.68 else 1
            else:
                base_idx = 1 if u < 0.55 else 0

            # Staggered hexagonal knobble grid for blunt jackfruit tubercles
            row = y // 2
            kx = (x + (row % 2)) % 3
            ky = y % 2

            idx = base_idx
            if kx == 0 and ky == 0:
                idx = min(5, base_idx + 1)
            elif kx == 2 and ky == 1:
                idx = max(0, base_idx - 1)

            col = rind_ramp[idx]

            # Warm ripe yellow-green undertone along the 3/4 upper belly ridge
            if 0.32 <= v <= 0.54 and u < 0.66 and kx == 1 and ky == 0:
                col = yellow[3] if u < 0.42 else straw[4]
            elif v >= 0.84 and kx == 2 and ky == 1:
                col = moss[0]

            put_px(img, x, y, col)

    # Extra crispness on top-left knobbled belly highlights and 3/4 plane break
    for hx, hy in [(6, 3), (9, 3), (12, 3), (15, 4), (7, 5), (10, 5), (13, 5)]:
        put_px(img, hx, hy, yellow[4])
    for sx, sy in [(5, 4), (8, 2), (10, 2), (12, 2), (18, 3)]:
        put_px(img, sx, sy, moss[5])
    for cx, cy in [(8, 7), (11, 7), (14, 7), (17, 7), (20, 8)]:
        put_px(img, cx, cy, straw[3])

    # Stem calyx collar at narrow right end (x=23..24, y=6..10)
    put_px(img, 23, 6, moss[0])
    put_px(img, 23, 7, straw[3])
    put_px(img, 23, 8, moss[2])
    put_px(img, 23, 9, moss[1])
    put_px(img, 23, 10, moss[0])

    put_px(img, 24, 6, wood[0])
    put_px(img, 24, 7, wood[4])
    put_px(img, 24, 8, wood[3])
    put_px(img, 24, 9, wood[1])
    put_px(img, 24, 10, wood[0])

    # Thick curved woody stem raised upward at narrow end (x=25..29, y=2..9)
    stem_pixels = {
        (25, 5): wood[0],
        (25, 6): wood[5],
        (25, 7): wood[4],
        (25, 8): wood[2],
        (25, 9): wood[0],
        (26, 4): wood[0],
        (26, 5): wood[5],
        (26, 6): wood[4],
        (26, 7): wood[2],
        (26, 8): wood[1],
        (26, 9): wood[0],
        (27, 2): wood[0],
        (27, 3): wood[5],
        (27, 4): cedar[5],
        (27, 5): wood[3],
        (27, 6): wood[2],
        (27, 7): wood[1],
        (27, 8): wood[0],
        # Jagged broken fibrous wood cross-section at raised tip
        (28, 2): wood[0],
        (28, 3): cream[4],
        (28, 4): cedar[5],
        (28, 5): cedar[3],
        (28, 6): wood[1],
        (28, 7): wood[0],
        (29, 2): wood[0],
        (29, 3): cedar[4],
        (29, 4): wood[0],
        (29, 5): cedar[3],
        (29, 6): wood[0],
    }
    for (sx, sy), scol in stem_pixels.items():
        put_px(img, sx, sy, scol)

    return img


def draw_cup_mushroom(
    img: Image.Image,
    spans: dict[int, tuple[int, int]],
    hollow_rows: dict[int, tuple[int, int]],
    front_lip_y: dict[int, tuple[int, int]],
) -> None:
    """Helper to sculpt a 3/4 top-down yellow cup mushroom with thick uneven lip and concave orange hollow."""
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    xs = sorted(spans.keys())
    x_min, x_max = xs[0], xs[-1]
    w = max(1, x_max - x_min)

    # 1. Base fleshy cup silhouette & shaded exterior front wall
    for x, (t, b) in spans.items():
        u = (x - x_min) / w
        for y in range(t, b + 1):
            if is_span_outline(spans, x, y):
                put_px(img, x, y, yellow[0])
            else:
                v = (y - t) / max(1, b - t)
                if v < 0.45:
                    col = yellow[5] if u < 0.45 else (yellow[4] if u < 0.78 else yellow[3])
                else:
                    if u < 0.25:
                        col = yellow[4] if v < 0.75 else yellow[3]
                    elif u < 0.58:
                        col = yellow[3] if v < 0.82 else yellow[2]
                    elif u < 0.82:
                        col = yellow[2] if v < 0.80 else yellow[1]
                    else:
                        col = yellow[1]
                put_px(img, x, y, col)

    # 2. Concave orange hollow visible from above (cast shadow top-left, lit inner bowl bottom-right)
    h_ys = sorted(hollow_rows.keys())
    y_hmin, y_hmax = h_ys[0], h_ys[-1]
    for hy, (hx1, hx2) in hollow_rows.items():
        vy = (hy - y_hmin) / max(1, y_hmax - y_hmin)
        hw = max(1, hx2 - hx1)
        for hx in range(hx1, hx2 + 1):
            ux = (hx - hx1) / hw
            light = 0.55 * ux + 0.45 * vy
            if light < 0.24:
                ocol = orange[1]
            elif light < 0.46:
                ocol = orange[2]
            elif light < 0.70:
                ocol = orange[3]
            elif light < 0.88:
                ocol = orange[4]
            else:
                ocol = orange[5]
            put_px(img, hx, hy, ocol)

    # 3. Thick uneven yellow front lip & under-lip roll crease
    for lx, (ly_top, ly_bot) in front_lip_y.items():
        u = (lx - x_min) / w
        for ly in range(ly_top, ly_bot + 1):
            if ly == ly_top:
                lcol = yellow[5] if u < 0.55 else yellow[4]
            else:
                lcol = yellow[4] if u < 0.65 else yellow[3]
            put_px(img, lx, ly, lcol)
        # Under-lip shadow crease separating thick top rim from front cup body
        crease_y = ly_bot + 1
        if crease_y < spans[lx][1]:
            put_px(img, lx, crease_y, yellow[2] if u < 0.5 else yellow[1])


def draw_yellow_mushroom_cups() -> Image.Image:
    """32x16: Three yellow cup mushrooms growing directly from soil, thick uneven lips, orange hollows."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(42)

    soil = PAL["soil"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # Textured damp soil mound base spanning most of the 32x16 canvas
    soil_spans = {
        1: (12, 13),
        2: (10, 14),
        3: (9, 14),
        4: (9, 14),
        5: (9, 15),
        6: (9, 15),
        7: (9, 15),
        8: (9, 15),
        9: (9, 15),
        10: (9, 15),
        11: (10, 15),
        12: (10, 15),
        13: (10, 15),
        14: (10, 15),
        15: (10, 15),
        16: (10, 15),
        17: (10, 15),
        18: (10, 15),
        19: (10, 15),
        20: (9, 15),
        21: (9, 15),
        22: (9, 15),
        23: (9, 15),
        24: (9, 15),
        25: (9, 15),
        26: (9, 15),
        27: (10, 14),
        28: (10, 14),
        29: (11, 14),
        30: (12, 13),
    }

    for x, (t, b) in soil_spans.items():
        for y in range(t, b + 1):
            if is_span_outline(soil_spans, x, y):
                put_px(img, x, y, ink[0] if y == 15 and 6 <= x <= 25 else soil[0])
            else:
                if y <= t + 1 and x < 22:
                    col = soil[3] if (x + y) % 3 != 0 else soil[4]
                elif y >= b - 1 or x > 24:
                    col = soil[1]
                else:
                    col = soil[2] if rng.random() > 0.3 else soil[1]
                put_px(img, x, y, col)

    # Cup 1: Left-back yellow cup mushroom (x=2..13, y=1..11)
    cup1_spans = {
        2: (4, 7),
        3: (2, 9),
        4: (2, 10),
        5: (1, 11),
        6: (1, 11),
        7: (2, 11),
        8: (1, 11),
        9: (1, 11),
        10: (2, 10),
        11: (2, 10),
        12: (3, 9),
        13: (4, 7),
    }
    cup1_hollow = {
        3: (5, 10),
        4: (4, 11),
        5: (6, 10),
    }
    cup1_front_lip = {
        4: (5, 6),
        5: (5, 6),
        6: (6, 6),
        7: (6, 6),
        8: (6, 7),
        9: (6, 7),
        10: (6, 6),
        11: (5, 6),
    }
    draw_cup_mushroom(img, cup1_spans, cup1_hollow, cup1_front_lip)
    # Fleshy vertical rib detail on Cup 1
    vline(img, 6, 8, 9, yellow[4])
    vline(img, 9, 8, 9, yellow[1])

    # Cup 3: Right-back yellow cup mushroom (x=19..30, y=2..12)
    cup3_spans = {
        19: (5, 8),
        20: (3, 10),
        21: (2, 11),
        22: (2, 11),
        23: (2, 12),
        24: (3, 12),
        25: (2, 12),
        26: (2, 12),
        27: (2, 11),
        28: (3, 11),
        29: (4, 10),
        30: (5, 8),
    }
    cup3_hollow = {
        4: (22, 27),
        5: (21, 28),
        6: (22, 27),
    }
    cup3_front_lip = {
        21: (6, 7),
        22: (7, 7),
        23: (7, 8),
        24: (7, 8),
        25: (7, 7),
        26: (7, 7),
        27: (7, 8),
        28: (6, 7),
    }
    draw_cup_mushroom(img, cup3_spans, cup3_hollow, cup3_front_lip)
    vline(img, 23, 9, 10, yellow[3])
    vline(img, 26, 9, 10, yellow[1])

    # Soil contact shadow behind center-front cup
    hline(img, 10, 21, 14, soil[0])
    hline(img, 12, 19, 15, ink[0])

    # Cup 2: Center-front hero yellow cup mushroom (x=9..22, y=4..14)
    cup2_spans = {
        9: (7, 10),
        10: (5, 12),
        11: (4, 13),
        12: (4, 14),
        13: (4, 14),
        14: (5, 14),
        15: (4, 14),
        16: (4, 14),
        17: (4, 14),
        18: (5, 14),
        19: (4, 13),
        20: (5, 13),
        21: (6, 12),
        22: (7, 10),
    }
    cup2_hollow = {
        6: (12, 18),
        7: (11, 19),
        8: (13, 18),
    }
    cup2_front_lip = {
        11: (8, 9),
        12: (8, 9),
        13: (9, 9),
        14: (9, 9),
        15: (9, 10),
        16: (9, 10),
        17: (9, 10),
        18: (9, 9),
        19: (8, 9),
        20: (8, 8),
    }
    draw_cup_mushroom(img, cup2_spans, cup2_hollow, cup2_front_lip)
    # Fleshy vertical ribs on Cup 2 front face
    vline(img, 13, 11, 12, yellow[4])
    vline(img, 16, 11, 13, yellow[3])
    vline(img, 18, 11, 13, yellow[1])

    # Organic soil granules lapping directly onto the stemless mushroom bases
    soil_clods = [
        (4, 11, soil[2]),
        (5, 11, soil[0]),
        (6, 12, soil[1]),
        (8, 11, soil[0]),
        (11, 14, soil[1]),
        (14, 14, soil[0]),
        (17, 14, soil[0]),
        (20, 13, soil[1]),
        (23, 12, soil[0]),
        (25, 12, soil[1]),
        (27, 12, soil[2]),
        (3, 12, soil[3]),
        (7, 13, soil[3]),
        (24, 13, soil[2]),
        (28, 12, soil[2]),
    ]
    for cx, cy, ccol in soil_clods:
        put_px(img, cx, cy, ccol)

    return img


def draw_stepped_snow_shelf() -> Image.Image:
    """32x32: Dark riverbank stone carrying a thick white shelf of snow jutting out on one side, two blue icicles beneath."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    ink = PAL["ink"]
    white = PAL["white"]
    cool = PAL["coolwhite"]
    blue = PAL["blue"]
    glass = PAL["glass"]

    # 1. Ground contact shadow at base of riverbank stone
    hline(img, 3, 20, 29, kuro[0])
    hline(img, 5, 19, 30, ink[0])
    put_px(img, 4, 30, kuro[0])
    put_px(img, 20, 30, kuro[0])

    # 2. Dark stepped riverbank stone (left/center anchor, x=2..20, y=8..29)
    stone_spans = {
        2: (12, 26),
        3: (10, 28),
        4: (10, 28),
        5: (9, 29),
        6: (9, 29),
        7: (9, 29),
        8: (9, 29),
        9: (8, 29),
        10: (8, 29),
        11: (8, 29),
        12: (8, 29),
        13: (8, 29),
        14: (8, 29),
        15: (8, 29),
        16: (8, 29),
        17: (9, 29),
        18: (11, 29),
        19: (14, 28),
        20: (23, 27),  # Stepped river-edge rock toe
    }

    for x, (t, b) in stone_spans.items():
        for y in range(t, b + 1):
            if is_span_outline(stone_spans, x, y):
                put_px(img, x, y, kuro[0])
                continue

            # Exposed wet 3/4 top plane on the stone's left stepped shoulder (x=3..9, y=10..14)
            if x <= 9 and y <= 14:
                if y <= 12 and x <= 7:
                    col = kuro[5] if (x + y) % 3 == 0 else kuro[4]
                else:
                    col = kuro[4] if x <= 6 else kuro[3]
            # Front faceted stone cliff face (y >= 15)
            else:
                if x <= 7:
                    col = kuro[3] if y < 25 else kuro[2]
                elif x <= 13:
                    col = kuro[2] if y < 26 else kuro[1]
                elif x <= 16:
                    col = kuro[2] if (y in (20, 21, 25)) else kuro[1]
                else:
                    # Deep overhang recess on right rock wall
                    col = kuro[1] if y in (21, 25) else kuro[0]
            put_px(img, x, y, col)

    # Crisp 3/4 bevel & water-worn horizontal strata ledges on the dark riverbank stone
    hline(img, 3, 7, 14, kuro[5])
    put_px(img, 8, 14, kuro[4])

    # Stratum crack 1 (y=19..20)
    hline(img, 3, 17, 19, kuro[1])
    hline(img, 12, 18, 19, kuro[0])
    hline(img, 4, 10, 20, kuro[4])
    hline(img, 11, 15, 20, kuro[3])

    # Stratum crack 2 (y=24..25)
    hline(img, 4, 18, 24, kuro[0])
    hline(img, 5, 11, 25, kuro[4])
    hline(img, 12, 16, 25, kuro[3])
    put_px(img, 19, 24, kuro[3])

    # Vertical rock fracture facets
    vline(img, 9, 15, 23, kuro[1])
    vline(img, 10, 16, 18, kuro[3])
    vline(img, 14, 20, 27, kuro[1])

    # 3. Main Thick Jutting Snow Shelf (steps across stone and overhangs boldly right to x=30)
    # Per column: (top_y, front_rim_y, bottom_y)
    lower_shelf = {
        8: (10, 12, 15),
        9: (9, 13, 16),
        10: (8, 13, 17),
        11: (7, 13, 17),
        12: (7, 14, 17),
        13: (7, 14, 18),
        14: (6, 14, 18),
        15: (6, 14, 18),
        16: (6, 14, 18),
        17: (6, 13, 17),
        18: (6, 13, 18),
        19: (6, 13, 18),
        20: (6, 13, 18),
        21: (6, 13, 18),
        22: (6, 13, 19),
        23: (7, 13, 18),
        24: (7, 13, 18),
        25: (7, 13, 18),
        26: (7, 12, 17),
        27: (8, 12, 18),
        28: (8, 12, 17),
        29: (9, 12, 16),
        30: (10, 12, 14),
    }
    lower_spans = {x: (t, b) for x, (t, _, b) in lower_shelf.items()}

    # Cast shadow on stone directly beneath the snow shelf lip
    for x in range(8, 20):
        sb = lower_shelf[x][2]
        for sy in (sb + 1, sb + 2):
            if x in stone_spans and stone_spans[x][0] < sy < stone_spans[x][1]:
                put_px(img, x, sy, kuro[0] if sy == sb + 1 else kuro[1])

    for x, (t, f, b) in lower_shelf.items():
        for y in range(t, b + 1):
            if is_span_outline(lower_spans, x, y):
                put_px(img, x, y, cool[0])
                continue

            if y < f:
                # 3/4 Top plane of jutting snow shelf
                if x < 24 and y > t + 1:
                    col = white[6]
                elif x < 27:
                    col = cool[5]
                else:
                    col = cool[4]
            elif y == f:
                # Crisp front snow rim bevel
                col = white[6] if x < 22 else cool[5]
            else:
                # Thick vertical front snow cliff & shaded overhang underside
                depth = y - f
                thick = max(1, b - f)
                if x >= 20 and y == b - 1:
                    col = cool[1]  # Shaded overhang underside
                elif depth <= thick * 0.45:
                    col = cool[3] if x < 25 else cool[2]
                else:
                    col = cool[2] if x < 23 else cool[1]
            put_px(img, x, y, col)

    # 4. Upper Stepped Snow Crown (sits on top-left boulder peak and steps down onto main shelf)
    upper_shelf = {
        5: (5, 7, 10),
        6: (4, 7, 10),
        7: (3, 7, 11),
        8: (3, 8, 11),
        9: (2, 8, 11),
        10: (2, 8, 11),
        11: (2, 8, 11),
        12: (2, 8, 11),
        13: (2, 7, 10),
        14: (3, 7, 10),
        15: (3, 7, 10),
        16: (3, 7, 10),
        17: (4, 7, 9),
        18: (4, 6, 9),
        19: (5, 6, 8),
    }
    upper_spans = {x: (t, b) for x, (t, _, b) in upper_shelf.items()}

    # Cast shadow on left stone terrace under upper snow cap
    for x in (5, 6, 7):
        ub = upper_shelf[x][2]
        put_px(img, x, ub + 1, kuro[1])

    for x, (t, f, b) in upper_shelf.items():
        in_lower = x in lower_spans
        for y in range(t, b + 1):
            is_outer_sky = not in_lower or y < lower_spans[x][0]
            if is_span_outline(upper_spans, x, y):
                if is_outer_sky or x <= 7:
                    put_px(img, x, y, cool[0])
                else:
                    # Internal snow step riser edge merging onto the lower snow shelf
                    put_px(img, x, y, cool[2] if x < 16 else cool[1])
                continue

            if y < f:
                col = white[6] if x < 16 else cool[5]
            elif y == f:
                col = white[6] if x < 15 else cool[5]
            else:
                col = cool[3] if (y == f + 1 and x < 15) else cool[2]
            put_px(img, x, y, col)

        # Soft snow-drift step shadow right beneath the upper step onto the lower shelf top plane
        if x >= 9 and b + 1 < lower_shelf[x][1]:
            put_px(img, x, b + 1, cool[4])

    # Subtle snow surface texture sparkles / drift contours
    put_px(img, 18, 9, cool[5])
    put_px(img, 19, 9, cool[4])
    put_px(img, 23, 10, cool[5])
    put_px(img, 24, 10, cool[4])

    # 5. Two Short Blue Icicles hanging beneath the right-hand snow overhang (open air x=21..29)
    # Icicle 1 (x=21..24, y=18..24)
    icicle_1 = {
        (21, 18): blue[1],
        (22, 18): glass[6],
        (23, 18): blue[4],
        (24, 18): blue[0],
        (21, 19): blue[0],
        (22, 19): glass[6],
        (23, 19): blue[4],
        (24, 19): blue[0],
        (21, 20): blue[0],
        (22, 20): blue[5],
        (23, 20): blue[3],
        (24, 20): blue[0],
        (21, 21): blue[0],
        (22, 21): blue[5],
        (23, 21): blue[2],
        (24, 21): blue[0],
        (21, 22): blue[0],
        (22, 22): blue[4],
        (23, 22): blue[0],
        (21, 23): blue[0],
        (22, 23): blue[3],
        (23, 23): blue[0],
        (22, 24): blue[0],
    }

    # Icicle 2 (x=26..29, y=17..22)
    icicle_2 = {
        (26, 17): blue[1],
        (27, 17): glass[6],
        (28, 17): blue[4],
        (29, 17): blue[0],
        (26, 18): blue[0],
        (27, 18): blue[5],
        (28, 18): blue[3],
        (29, 18): blue[0],
        (26, 19): blue[0],
        (27, 19): blue[4],
        (28, 19): blue[2],
        (29, 19): blue[0],
        (26, 20): blue[0],
        (27, 20): blue[4],
        (28, 20): blue[0],
        (26, 21): blue[0],
        (27, 21): blue[3],
        (28, 21): blue[0],
        (27, 22): blue[0],
    }

    for (ix, iy), icol in icicle_1.items():
        put_px(img, ix, iy, icol)
    for (ix, iy), icol in icicle_2.items():
        put_px(img, ix, iy, icol)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fallen-jackfruit", (32, 16), draw_fallen_jackfruit()),
        ("fa-yellow-mushroom-cups", (32, 16), draw_yellow_mushroom_cups()),
        ("fa-stepped-snow-shelf", (32, 32), draw_stepped_snow_shelf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()