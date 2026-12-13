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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (0, 0, 0, 0) if col is None else col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in palette")


def draw_snow_covered_porch_accordion() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    cream = PAL["cream"]
    white = PAL["white"]
    cw = PAL["coolwhite"]
    steel = PAL["steel"]
    ink = PAL["ink"]

    # 1. Contact shadow under snow cushion on porch
    hline(img, 5, 26, 30, cw[0])
    hline(img, 9, 22, 30, ink[2])
    hline(img, 3, 28, 29, cw[0])
    hline(img, 11, 20, 29, ink[2])

    # 2. Snow drift bed in 3/4 view (cradling left and right flat ends)
    snow_spans = {
        21: (20, 28),
        22: (2, 29),
        23: (1, 30),
        24: (1, 30),
        25: (1, 30),
        26: (1, 30),
        27: (2, 29),
        28: (3, 28),
    }
    for y, (x1, x2) in snow_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                x == x1
                or x == x2
                or (y - 1 not in snow_spans or not (snow_spans[y - 1][0] <= x <= snow_spans[y - 1][1]))
                or (y == 28)
            )
            if is_edge:
                px(img, x, y, cw[0])
            else:
                if y <= 23 and x < 18:
                    px(img, x, y, white[6])
                elif y <= 25 and x < 12:
                    px(img, x, y, white[6] if (x + y) % 3 != 0 else white[5])
                elif y <= 25 and x < 23:
                    px(img, x, y, white[5])
                elif y == 26:
                    px(img, x, y, cw[4] if x < 16 else cw[3])
                else:
                    px(img, x, y, cw[3] if x < 14 else cw[2])

    # Deep shadow pocket under arched open bellows
    hline(img, 10, 21, 25, cw[1])
    hline(img, 11, 20, 24, cw[0])
    hline(img, 13, 18, 25, cw[0])

    # 3. Left flat red end (bass casing) sitting flat on snow at y=25
    # Top plane (y=7..12, x=3..9)
    hline(img, 4, 9, 7, red[0])
    for y in range(8, 12):
        px(img, 3, y, red[0])
        px(img, 4, y, red[5] if y >= 10 else red[4])
        px(img, 5, y, red[5] if y == 11 else red[4])
        px(img, 6, y, red[4])
        px(img, 7, y, red[4] if y >= 10 else red[3])
        px(img, 8, y, red[3])
        px(img, 9, y, red[0])
    # Top-front bevel ridge y=12
    px(img, 2, 12, red[0])
    px(img, 3, 12, steel[5])
    hline(img, 4, 7, 12, red[5])
    px(img, 8, 12, steel[4])
    px(img, 9, 12, red[0])

    # Front & outer-left bass button face (y=13..25, x=2..9)
    for y in range(13, 25):
        px(img, 2, y, red[0])
        # Left angled bass-button cheek (x=3..4)
        px(img, 3, y, red[3] if y < 20 else red[2])
        px(img, 4, y, red[2] if y < 21 else red[1])
        # Front main lacquered face (x=5..8)
        px(img, 5, y, red[4] if y < 21 else red[3])
        px(img, 6, y, red[3] if y < 22 else red[2])
        px(img, 7, y, red[3] if y < 21 else red[2])
        px(img, 8, y, red[2] if y < 19 else red[1])
        px(img, 9, y, red[0])

    # Decorative vertical slot & bass buttons & metal bottom corners
    vline(img, 7, 15, 21, red[0])
    for bx, by in [(3, 15), (4, 16), (3, 18), (4, 19), (3, 21), (4, 22)]:
        px(img, bx, by, cream[5] if bx == 3 else white[4])
    px(img, 5, 24, steel[4])
    px(img, 8, 24, steel[3])
    hline(img, 3, 9, 25, red[0])

    # 4. Three chunky cream bellows folds (x=10..21: 3 folds x 4px each)
    # Center fold arches 1px higher to read unmistakably open between flat ends
    folds = [
        (10, 0),  # Fold 1: x=10..13
        (14, -1), # Fold 2: x=14..17 (arched open)
        (18, 0),  # Fold 3: x=18..21
    ]
    for fx, dy in folds:
        y_top_start = 8 + dy
        y_ridge = 13 + dy
        y_bot = 24 + dy

        # Top pleated 3/4 plane (5px deep)
        for y in range(y_top_start, y_ridge):
            px(img, fx + 0, y, cream[5])
            px(img, fx + 1, y, cream[6])
            px(img, fx + 2, y, cream[3])
            px(img, fx + 3, y, cream[0] if fx == 18 else cream[1])

        # Front-top pleat ridge
        px(img, fx + 0, y_ridge, cream[6])
        px(img, fx + 1, y_ridge, cream[6])
        px(img, fx + 2, y_ridge, cream[4])
        px(img, fx + 3, y_ridge, cream[0])

        # Front chunky vertical fold faces
        for y in range(y_ridge + 1, y_bot):
            rel = y - (y_ridge + 1)
            px(img, fx + 0, y, cream[5] if rel < 6 else cream[4])
            if rel < 2:
                px(img, fx + 1, y, cream[6])
            elif rel < 7:
                px(img, fx + 1, y, cream[5])
            else:
                px(img, fx + 1, y, cream[4])
            px(img, fx + 2, y, cream[3] if rel < 5 else cream[2])
            if fx == 18:
                px(img, fx + 3, y, cream[0])
            else:
                px(img, fx + 3, y, cream[1] if rel < 3 else cream[0])

        # Bottom outline of fold
        hline(img, fx, fx + 3, y_bot, cream[0])

    # 5. Right flat red end (treble grille + piano keyboard casing, x=22..29)
    # Top plane of main treble box (x=22..26, y=7..12)
    hline(img, 22, 26, 7, red[0])
    for y in range(8, 12):
        px(img, 22, y, red[4])
        px(img, 23, y, red[4])
        px(img, 24, y, red[4] if y >= 10 else red[3])
        px(img, 25, y, red[3])
        px(img, 26, y, red[0])
    px(img, 22, 12, steel[5])
    hline(img, 23, 25, 12, red[5])
    px(img, 26, 12, steel[3])

    # Front face of main treble box (x=22..26, y=13..25)
    for y in range(13, 25):
        px(img, 22, y, red[4] if y < 19 else red[3])
        px(img, 23, y, red[3] if y < 20 else red[2])
        px(img, 24, y, red[3] if y < 19 else red[2])
        px(img, 25, y, red[2] if y < 20 else red[1])
        px(img, 26, y, red[0])
    px(img, 22, 24, steel[4])
    px(img, 25, 24, steel[2])
    hline(img, 22, 26, 25, red[0])

    # Silver perforated treble grille (x=23..25, y=15..22)
    rect(img, 23, 15, 25, 22, steel[4])
    vline(img, 25, 15, 22, steel[3])
    for gx, gy in [(23, 16), (25, 16), (24, 17), (23, 19), (25, 19), (24, 21), (23, 22), (25, 22)]:
        px(img, gx, gy, red[0])

    # Projecting right keyboard bed (x=27..29, y=9..24)
    hline(img, 27, 29, 9, red[0])
    for y in range(10, 13):
        px(img, 27, y, white[5] if y >= 11 else red[3])
        px(img, 28, y, white[4] if y >= 11 else red[2])
        px(img, 29, y, red[0])
    for y in range(13, 24):
        key_col = white[2] if y in (15, 18, 21) else (white[5] if y < 19 else white[4])
        px(img, 27, y, key_col)
        px(img, 28, y, key_col if key_col != white[5] else white[4])
        px(img, 29, y, red[0])
    # Black sharp keys
    for ky in (14, 16, 19, 22):
        px(img, 27, ky, ink[1])
    hline(img, 27, 29, 24, red[0])

    # 6. White snow ridge along upper edge of accordion (x=3..28, y=4..8)
    for x in range(3, 29):
        if 14 <= x <= 17:
            y0 = 4
        elif 4 <= x <= 26:
            y0 = 5
        else:
            y0 = 6
        px(img, x, y0, cw[0])
        px(img, x, y0 + 1, white[6] if x < 23 else white[5])
        low_col = white[5] if (x < 16 and x not in (13,)) else cw[4]
        if x in (13, 17, 21):
            low_col = cw[3]
        px(img, x, y0 + 2, low_col)
    # Extra soft snow ridge clumps & edge caps
    px(img, 2, 6, cw[0])
    px(img, 2, 7, cw[0])
    px(img, 6, 8, white[5])
    px(img, 15, 7, white[5])
    px(img, 24, 8, cw[4])
    px(img, 29, 7, cw[0])
    px(img, 29, 8, cw[0])

    # 7. Small snow tufts lapping against the two flat ends in the snow
    px(img, 2, 24, white[6])
    px(img, 3, 25, white[6])
    px(img, 4, 25, white[5])
    px(img, 8, 25, cw[4])
    px(img, 22, 25, cw[4])
    px(img, 26, 25, white[5])
    px(img, 27, 24, white[5])
    px(img, 28, 24, cw[4])
    px(img, 27, 25, cw[3])

    return img


def draw_winter_peaked_felt_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(202612)
    ib = PAL["ibushi"]
    conc = PAL["concrete"]
    red = PAL["red"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    kin = PAL["kinari"]
    white = PAL["white"]
    ink = PAL["ink"]

    # 1. Soft contact shadow beneath flat base (y=44..46, x=4..24)
    hline(img, 6, 21, 46, ib[0])
    hline(img, 5, 22, 45, ink[0])
    px(img, 4, 45, ib[0])
    px(img, 23, 45, ib[0])
    hline(img, 5, 22, 44, ink[0])

    # 2. Back rim of felt mouth (x=4..23, y=9..14) before inserting split birch staves
    cx_m, cy_m = 13.5, 14.0
    rx_m, ry_m = 9.6, 5.2
    for y in range(9, 20):
        for x in range(4, 24):
            dx = (x + 0.5 - cx_m) / rx_m
            dy = (y + 0.5 - cy_m) / ry_m
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d >= 0.84:
                    px(img, x, y, ib[0])
                elif d >= 0.64:
                    px(img, x, y, ib[5] if x < 14 else ib[4])
                else:
                    # Dark interior mouth cavity
                    px(img, x, y, ib[1] if x < 15 else ib[2])

    # Interior horizontal birch lath hoop visible inside the mouth cavity
    hline(img, 7, 13, 13, cedar[2])
    hline(img, 14, 20, 13, cedar[3])
    hline(img, 8, 19, 15, cedar[1])

    # 3. Four split birch ends rising above the mouth from inside back rim (y=2..15)
    staves = [
        (5, 8, 4, 14, True),    # Left stave: x=5..7 (width 3 + outline)
        (9, 12, 2, 15, False),  # Back-left stave: x=9..12 (width 4)
        (14, 17, 2, 15, True),  # Back-right stave: x=14..17 (width 4)
        (19, 22, 4, 14, False), # Right stave: x=19..21
    ]
    for x1, x2, y_top, y_bot, left_taller in staves:
        w = x2 - x1 + 1
        mid = x1 + w // 2
        for y in range(y_top, y_bot + 1):
            for x in range(x1, x2 + 1):
                # Split notch geometry at top 2px
                if y == y_top:
                    if left_taller and x >= mid:
                        continue
                    if not left_taller and x < mid:
                        continue
                    px(img, x, y, wood[0])
                    continue
                if y == y_top + 1:
                    if left_taller and x >= mid and x == x2:
                        px(img, x, y, wood[0])
                        continue
                    if not left_taller and x < mid and x == x1:
                        px(img, x, y, wood[0])
                        continue

                if x == x1 or x == x2:
                    px(img, x, y, wood[0])
                elif y <= y_top + 3 and x == mid:
                    # Central split cleft crack down the birch end
                    px(img, x, y, wood[0] if y <= y_top + 2 else cedar[2])
                else:
                    # Left half pale birch bark with dark lenticels; right half warm split wood
                    if x < mid:
                        col = white[5] if y < 10 else kin[4]
                        if (y + x1) % 4 == 0 and y < 12:
                            col = wood[1]
                        px(img, x, y, col)
                    else:
                        col = cedar[6] if y < 8 else (cedar[5] if y < 12 else cedar[3])
                        px(img, x, y, col)

    # 4. Tall grey felt basket front body & flat base (x=4..23, y=15..44)
    for y in range(15, 45):
        # Front mouth rim drop curve
        for x in range(4, 24):
            # Above front mouth rim ellipse, keep interior cavity untouched
            dx_m = (x + 0.5 - cx_m) / rx_m
            dy_m = (y + 0.5 - cy_m) / ry_m
            if y < 19 and (dy_m < 0 or math.hypot(dx_m, dy_m) < 0.66):
                continue

            # Slight 1px bottom corner tuck at y=44 for sturdy flat base
            if y == 44 and (x == 4 or x == 23):
                continue
            if y == 44 or x == 4 or x == 23:
                px(img, x, y, ib[0])
                continue
            if y == 43 and (x == 5 or x == 22):
                px(img, x, y, ib[0])
                continue

            # Rolled front mouth collar (y=16..19)
            in_collar = False
            if y <= 19 and math.hypot(dx_m, dy_m) <= 1.05:
                in_collar = True

            if in_collar:
                if math.hypot(dx_m, dy_m) >= 0.90 and y >= 18:
                    # Bottom seam under rolled felt collar
                    col = ib[2] if x < 14 else ib[1]
                elif x < 11:
                    col = ib[7] if y == 17 else ib[6]
                elif x < 17:
                    col = ib[6] if y <= 17 else ib[5]
                else:
                    col = ib[4] if y <= 17 else ib[3]
                px(img, x, y, col)
                continue

            # Reinforced flat base welt band (y=41..43)
            if y >= 41:
                if y == 41:
                    col = ib[2] if (x % 2 == 0) else (ib[5] if x < 14 else ib[3])
                else:
                    if x < 9:
                        col = ib[4]
                    elif x < 15:
                        col = ib[3]
                    elif x < 19:
                        col = ib[2]
                    else:
                        col = ib[1]
                px(img, x, y, col)
                continue

            # Main tall grey wool-felt cylinder shading
            if x == 5:
                base_idx = 4
            elif x <= 9:
                base_idx = 6 if y < 32 else 5
            elif x <= 14:
                base_idx = 5 if y < 34 else 4
            elif x <= 18:
                base_idx = 4 if y < 32 else 3
            else:
                base_idx = 3 if y < 28 else 2

            # Subtle deterministic felt wool heathering
            jitter = rng.randint(0, 9)
            if jitter == 0 and base_idx < 6:
                col = conc[min(6, base_idx)]
            elif jitter == 1 and base_idx > 2:
                col = ib[base_idx - 1]
            else:
                col = ib[base_idx]

            # Cast shadow on right side under folded-aside pointed flap
            if x >= 20 and 16 <= y <= 30:
                col = ib[1] if x >= 21 else ib[2]

            px(img, x, y, col)

    # Center wooden toggle peg between straps (for the folded-aside flap)
    px(img, 12, 23, wood[0])
    px(img, 13, 23, wood[0])
    px(img, 12, 24, cedar[5])
    px(img, 13, 24, cedar[3])
    px(img, 12, 25, wood[1])

    # 5. Pointed felt flap folded aside over right rim (x=19..29, y=9..29)
    draw = ImageDraw.Draw(img)
    # Top arched fold plane
    fold_top = [(19, 10), (24, 9), (28, 13), (29, 16), (22, 15), (19, 12)]
    draw.polygon(fold_top, fill=ib[5], outline=ib[0])
    hline(img, 21, 25, 10, ib[6])
    hline(img, 21, 26, 11, ib[6])
    hline(img, 22, 27, 12, ib[5])

    # Hanging peaked triangular flap folded aside to point (26, 28)
    flap_tri = [(22, 14), (29, 16), (26, 28), (22, 21)]
    draw.polygon(flap_tri, fill=ib[4], outline=ib[0])
    # Shade and stitch detail inside pointed flap
    for y in range(15, 28):
        for x in range(23, 29):
            if img.getpixel((x, y)) == ib[4]:
                if x <= 24 and y <= 20:
                    px(img, x, y, ib[5])
                elif x >= 27 or y >= 24:
                    px(img, x, y, ib[3])
    # Stitched inner V-seam along pointed flap
    px(img, 24, 19, conc[5])
    px(img, 25, 22, conc[5])
    px(img, 26, 25, conc[5])
    px(img, 27, 20, ib[2])
    px(img, 26, 23, ib[2])
    # Small red toggle loop dangling at the sharp flap point
    px(img, 26, 28, ib[0])
    px(img, 26, 29, red[2])
    px(img, 27, 29, red[0])

    # 6. Broad red straps down the front (Left: x=7..9, Right: x=16..18)
    for sx, is_left in [(7, True), (16, False)]:
        # Anchor inside rim & arch over rolled top-front collar (y=16..18)
        hline(img, sx, sx + 2, 16, red[0])
        px(img, sx, 17, red[5])
        px(img, sx + 1, 17, red[5] if is_left else red[4])
        px(img, sx + 2, 17, red[3])
        px(img, sx, 18, red[5] if is_left else red[4])
        px(img, sx + 1, 18, red[4])
        px(img, sx + 2, 18, red[2])

        # Vertical broad strap body down front (y=19..40)
        for y in range(19, 41):
            if y == 40:
                # Tapered strap tail tip
                px(img, sx, y, red[0])
                px(img, sx + 1, y, red[3] if is_left else red[2])
                px(img, sx + 2, y, red[0])
                px(img, sx + 1, y + 1, red[0])
                continue

            c_l = red[4] if (is_left and y < 34) else red[3]
            c_m = red[3] if y < 36 else red[2]
            c_r = red[2] if is_left else red[1]
            px(img, sx, y, c_l)
            px(img, sx + 1, y, c_m)
            px(img, sx + 2, y, c_r)
            # Subtle dark shadow edge on right side of broad strap
            if y < 40:
                px(img, sx + 3, y, ib[2] if is_left else ib[1])

        # Metal buckles at y=29..32
        hline(img, sx, sx + 2, 29, steel[6] if is_left else steel[5])
        px(img, sx, 30, steel[5])
        px(img, sx + 1, 30, red[1])
        px(img, sx + 2, 30, steel[3])
        px(img, sx, 31, steel[5])
        px(img, sx + 1, 31, steel[6])
        px(img, sx + 2, 31, steel[2])
        hline(img, sx, sx + 2, 32, steel[1])
        # Strap punch holes below buckle
        px(img, sx + 1, 35, red[0])
        px(img, sx + 1, 37, red[0])

    return img


def point_in_poly(px_f: float, py_f: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > py_f) != (yj > py_f):
            x_int = (xj - xi) * (py_f - yi) / (yj - yi) + xi
            if px_f < x_int:
                inside = not inside
        j = i
    return inside


def make_star_poly(
    cx: float, cy: float, rx: float, ry: float, ratio_valley: float, rot_deg: float
) -> list[tuple[float, float]]:
    pts = []
    rot = math.radians(rot_deg)
    for m in range(10):
        ang = rot + m * (math.pi / 5.0)
        rad = 1.0 if (m % 2 == 0) else ratio_valley
        pts.append((cx + rad * rx * math.cos(ang), cy + rad * ry * math.sin(ang)))
    return pts


def render_star_cake_tier(
    img: Image.Image,
    cx: float,
    cy_top: float,
    rx: float,
    ry: float,
    ratio_valley: float,
    ratio_band: float,
    height: int,
    rot_deg: float,
) -> list[tuple[float, float]]:
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    white = PAL["white"]

    poly = make_star_poly(cx, cy_top, rx, ry, ratio_valley, rot_deg)
    w, h = img.size

    top_star = [[False] * w for _ in range(h)]
    front_drum = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            xf, yf = x + 0.5, y + 0.5
            if point_in_poly(xf, yf, poly):
                top_star[y][x] = True
            dx = (xf - cx) / rx
            dy = (yf - cy_top) / ry
            if math.hypot(dx, dy) <= ratio_band and yf >= cy_top - 0.8:
                front_drum[y][x] = True

    y_front_star = [-999] * w
    y_front_drum = [-999] * w
    for x in range(w):
        for y in range(h):
            if top_star[y][x] and y > y_front_star[x]:
                y_front_star[x] = y
            if front_drum[y][x] and y > y_front_drum[x]:
                y_front_drum[x] = y

    # Classify every pixel in this 3D tier
    # 0 = empty, 1 = golden top plane, 2 = golden point wall, 3 = white icing band, 4 = dark cake base under band
    kind = [[0] * w for _ in range(h)]
    k_depth = [[0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            if top_star[y][x]:
                kind[y][x] = 1
                k_depth[y][x] = 0
                continue

            hit_star_k = 0
            for k in range(1, height + 1):
                if y - k >= 0 and top_star[y - k][x]:
                    hit_star_k = k
                    break

            if hit_star_k > 0 and (y_front_star[x] > y_front_drum[x] or y <= int(cy_top) + 1):
                kind[y][x] = 2
                k_depth[y][x] = hit_star_k
                continue

            hit_drum_k = 0
            for k in range(1, height + 1):
                if y - k >= 0 and front_drum[y - k][x]:
                    hit_drum_k = k
                    break

            if hit_drum_k > 0:
                if hit_drum_k == height:
                    kind[y][x] = 4
                else:
                    kind[y][x] = 3
                k_depth[y][x] = hit_drum_k

    # Paint classified pixels with proper ramp outlines and top-left lighting
    for y in range(h):
        for x in range(w):
            kd = kind[y][x]
            if kd == 0:
                continue

            is_outer = (
                x == 0
                or x == w - 1
                or y == 0
                or y == h - 1
                or kind[y - 1][x] == 0
                or kind[y + 1][x] == 0
                or kind[y][x - 1] == 0
                or kind[y][x + 1] == 0
            )

            if kd == 1:
                if is_outer and (y <= cy_top + 1 or kind[y + 1][x] == 0):
                    px(img, x, y, orange[0])
                elif not top_star[min(h - 1, y + 1)][x]:
                    # Front-top golden bevel highlight
                    px(img, x, y, yellow[5] if x <= cx + 1 else yellow[4])
                else:
                    light_val = (x - cx) * 0.55 + (y - cy_top) * 0.9
                    if light_val < -2.2:
                        col = yellow[5]
                    elif light_val < 1.2:
                        col = yellow[4] if (x + y) % 4 != 0 else orange[4]
                    elif light_val < 3.4:
                        col = orange[4]
                    else:
                        col = orange[3]
                    px(img, x, y, col)

            elif kd == 2:
                if is_outer or k_depth[y][x] == height:
                    px(img, x, y, orange[0])
                else:
                    # Determine 3D facet orientation of jutting star point
                    yl = y_front_star[max(0, x - 1)]
                    yc = y_front_star[x]
                    yr = y_front_star[min(w - 1, x + 1)]
                    adj_icing = (x > 0 and kind[y][x - 1] == 3) or (x < w - 1 and kind[y][x + 1] == 3)

                    if yc >= yl and yc >= yr and yc > -900:
                        # Sharp vertical star point prow
                        col = yellow[5] if x < cx + 2 else (yellow[4] if x < cx + 6 else orange[4])
                    elif yr > yl:
                        # Left-front lit facet
                        col = orange[4] if k_depth[y][x] < height - 1 else orange[3]
                        if x < cx and k_depth[y][x] == 1:
                            col = yellow[4]
                    else:
                        # Right-front shaded facet
                        col = orange[2] if k_depth[y][x] < height - 1 else orange[1]

                    if adj_icing and col in (yellow[4], yellow[5]) and x > cx:
                        col = orange[3]
                    px(img, x, y, col)

            elif kd == 3:
                # Crisp white icing band on the front
                if x == 0 or x == w - 1 or kind[y][x - 1] == 0 or kind[y][x + 1] == 0:
                    px(img, x, y, white[0])
                else:
                    if x < cx - 2:
                        col = white[6] if k_depth[y][x] <= 2 else white[5]
                    elif x <= cx + 2:
                        col = white[6] if k_depth[y][x] == 1 else (white[5] if k_depth[y][x] == 2 else white[4])
                    elif x <= cx + 6:
                        col = white[4] if k_depth[y][x] <= 2 else white[3]
                    else:
                        col = white[3] if k_depth[y][x] == 1 else white[2]
                    px(img, x, y, col)

            elif kd == 4:
                px(img, x, y, orange[0])

    return poly


def shade_cast_footprint(
    img: Image.Image, poly: list[tuple[float, float]], dark_col: tuple[int, int, int, int]
) -> None:
    w, h = img.size
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    replaceable = {yellow[5], yellow[4], yellow[3], orange[4], orange[3]}
    for y in range(h):
        for x in range(w):
            if point_in_poly(x + 0.5 - 0.8, y + 0.5 - 0.8, poly):
                if img.getpixel((x, y)) in replaceable:
                    px(img, x, y, dark_col)


def draw_solstice_stacked_star_cakes() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    ink = PAL["ink"]

    cx = 15.5
    # 1. Contact shadow under round wooden board
    cy_b, rx_b, ry_b, h_b = 22.3, 14.0, 5.2, 2
    for y in range(18, 31):
        for x in range(1, 31):
            dx = (x + 0.5 - (cx + 0.5)) / (rx_b + 0.4)
            dy = (y + 0.5 - (cy_b + h_b + 0.7)) / (ry_b + 0.3)
            if math.hypot(dx, dy) <= 1.0:
                px(img, x, y, ink[0] if abs(x - 15.5) < 10 else wood[0])

    # 2. Round wooden board in 3/4 view (top plane + 2px front rim)
    board_top = [[False] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            dx = (x + 0.5 - cx) / rx_b
            dy = (y + 0.5 - cy_b) / ry_b
            if math.hypot(dx, dy) <= 1.0:
                board_top[y][x] = True

    board_kind = [[0] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            if board_top[y][x]:
                board_kind[y][x] = 1
            else:
                for k in range(1, h_b + 1):
                    if y - k >= 0 and board_top[y - k][x]:
                        board_kind[y][x] = 2 if k < h_b else 3
                        break

    for y in range(32):
        for x in range(32):
            bk = board_kind[y][x]
            if bk == 0:
                continue
            is_outer = (
                x == 0
                or x == 31
                or y == 0
                or y == 31
                or board_kind[y - 1][x] == 0
                or board_kind[y + 1][x] == 0
                or board_kind[y][x - 1] == 0
                or board_kind[y][x + 1] == 0
            )
            if is_outer and (bk == 3 or y <= cy_b or board_kind[y][max(0, x - 1)] == 0 or board_kind[y][min(31, x + 1)] == 0):
                px(img, x, y, wood[0])
            elif bk == 1:
                if not board_top[min(31, y + 1)][x]:
                    px(img, x, y, cedar[5] if x < 16 else wood[5])
                else:
                    lv = (x - cx) * 0.4 + (y - cy_b) * 0.8
                    if lv < -2.0:
                        col = wood[6]
                    elif lv < 1.5:
                        col = wood[5] if y % 2 == 0 else cedar[4]
                    else:
                        col = wood[4] if (x + y) % 3 != 0 else wood[3]
                    px(img, x, y, col)
            elif bk == 2:
                if x < 11:
                    px(img, x, y, wood[4])
                elif x < 19:
                    px(img, x, y, wood[3])
                else:
                    px(img, x, y, wood[2])
            else:
                px(img, x, y, wood[0])

    # Cast shadow of bottom star cake onto wooden board
    poly1_shadow = make_star_poly(cx + 0.8, 21.8, 12.6, 5.6, 0.50, 54.0)
    for y in range(17, 29):
        for x in range(2, 30):
            if board_top[y][x] and point_in_poly(x + 0.5, y + 0.5, poly1_shadow):
                px(img, x, y, wood[2] if x < 16 else wood[1])

    # 3. Three stacked golden star cakes decreasing in size with offset points
    #    jutting past white icing bands on the front
    # Tier 1: Bottom largest star cake (rot = 54 deg)
    render_star_cake_tier(
        img, cx=cx, cy_top=16.8, rx=12.6, ry=5.6,
        ratio_valley=0.47, ratio_band=0.66, height=5, rot_deg=54.0
    )

    # Cast shadow of Tier 2 onto Tier 1 top plane
    poly2_base = make_star_poly(cx, 16.4, 9.3, 4.3, 0.48, 90.0)
    shade_cast_footprint(img, poly2_base, orange[2])

    # Tier 2: Middle medium star cake (offset by 36 deg -> rot = 90 deg)
    render_star_cake_tier(
        img, cx=cx, cy_top=11.4, rx=9.3, ry=4.3,
        ratio_valley=0.48, ratio_band=0.66, height=5, rot_deg=90.0
    )

    # Cast shadow of Tier 3 onto Tier 2 top plane
    poly3_base = make_star_poly(cx, 10.5, 6.4, 3.2, 0.48, 54.0)
    shade_cast_footprint(img, poly3_base, orange[2])

    # Tier 3: Top smallest star cake (offset by 36 deg -> rot = 54 deg)
    render_star_cake_tier(
        img, cx=cx, cy_top=6.5, rx=6.4, ry=3.2,
        ratio_valley=0.48, ratio_band=0.68, height=4, rot_deg=54.0
    )

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snow-covered-porch-accordion", (32, 32), draw_snow_covered_porch_accordion()),
        ("fa-winter-peaked-felt-basket", (32, 48), draw_winter_peaked_felt_basket()),
        ("fa-solstice-stacked-star-cakes", (32, 32), draw_solstice_stacked_star_cakes()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()