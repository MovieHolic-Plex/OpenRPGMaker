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


VALID_RGBS = {hex_to_rgba(c)[:3] for ramp in PALETTE.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def hspan(img: Image.Image, x0: int, x1: int, y: int, hex_color: str) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, hex_color)


def draw_marble_5x5(img: Image.Image, cx: int, cy: int, ramp: list[str], glint: str) -> None:
    """Draws a 5x5 glossy spherical marble centered at (cx, cy) with ramp[0] outline."""
    o = ramp[0]
    s1, s2, s3, s4 = ramp[1], ramp[2], ramp[3], ramp[4]
    # Row cy - 2
    for dx in (-1, 0, 1):
        put(img, cx + dx, cy - 2, o)
    # Row cy - 1
    put(img, cx - 2, cy - 1, o)
    put(img, cx - 1, cy - 1, glint)
    put(img, cx, cy - 1, s4)
    put(img, cx + 1, cy - 1, s3)
    put(img, cx + 2, cy - 1, o)
    # Row cy
    put(img, cx - 2, cy, o)
    put(img, cx - 1, cy, s4)
    put(img, cx, cy, s3)
    put(img, cx + 1, cy, s2)
    put(img, cx + 2, cy, o)
    # Row cy + 1
    put(img, cx - 2, cy + 1, o)
    put(img, cx - 1, cy + 1, s2)
    put(img, cx, cy + 1, s2)
    put(img, cx + 1, cy + 1, s1)
    put(img, cx + 2, cy + 1, o)
    # Row cy + 2
    for dx in (-1, 0, 1):
        put(img, cx + dx, cy + 2, o)


def build_poppy_pod_marble_run() -> Image.Image:
    """32x32 wooden marble run toy in 3/4 top-down view with zigzag tracks, marbles, and poppy finial."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PALETTE["wood"]
    DW = PALETTE["darkwood"]
    C = PALETTE["cedar"]
    M = PALETTE["midori"]
    FO = PALETTE["foliage"]
    MO = PALETTE["moss"]
    ASP = PALETTE["asphalt"]
    PAV = PALETTE["pavement"]
    WH = PALETTE["white"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    hspan(img, 4, 27, 31, PAV[0])
    hspan(img, 6, 25, 31, ASP[0])
    put(img, 3, 30, PAV[0])
    put(img, 28, 30, PAV[0])

    # 2. Sturdy 3/4 wooden base platform (y=26..30, x=2..29)
    hspan(img, 3, 28, 26, DW[0])  # back outline
    for y in (27, 28, 29):
        put(img, 2, y, DW[0])
        put(img, 29, y, DW[0])
    # Top plane (y=27..28)
    for x in range(3, 29):
        top_c1 = W[5] if x < 16 else W[4]
        top_c2 = W[6] if x < 13 else (W[5] if x < 22 else W[4])
        put(img, x, 27, top_c1)
        put(img, x, 28, top_c2)
    # Wood grain subtle accents on base top
    put(img, 10, 27, W[4])
    put(img, 11, 27, W[4])
    put(img, 15, 28, W[4])
    # Carved marble catch tray on right of base top (x=19..24, y=27..28)
    put(img, 19, 27, C[4])
    put(img, 19, 28, C[5])
    hspan(img, 20, 23, 27, W[1])
    hspan(img, 20, 23, 28, W[2])
    # Front vertical face of base (y=29) & bottom outline (y=30)
    for x in range(3, 29):
        put(img, x, 29, W[3] if x < 15 else (W[2] if x < 23 else W[1]))
    put(img, 6, 29, W[4])
    put(img, 7, 29, W[4])
    hspan(img, 3, 28, 30, DW[0])

    # 3. Tall upright wooden frame: Left post (x=3..7), Right post (x=24..28), Top crossbar (x=8..23)
    # Post shafts (y=6..27) showing lit front face + shaded right side face in 3/4 view
    for y in range(6, 28):
        # Left post
        put(img, 3, y, DW[0])
        put(img, 4, y, W[5] if y < 16 else W[4])
        put(img, 5, y, W[4] if y < 18 else W[3])
        put(img, 6, y, DW[3] if y < 16 else DW[2])
        put(img, 7, y, DW[0])
        # Right post
        put(img, 24, y, DW[0])
        put(img, 25, y, W[4] if y < 16 else W[3])
        put(img, 26, y, W[3] if y < 18 else W[2])
        put(img, 27, y, DW[2] if y < 16 else DW[1])
        put(img, 28, y, DW[0])

    # Post base mortise joints & cast shadow on base top
    hspan(img, 4, 6, 28, DW[0])
    hspan(img, 25, 27, 28, DW[0])
    put(img, 8, 27, W[2])
    put(img, 8, 28, W[3])

    # Post 3/4 top caps (y=5..6)
    hspan(img, 3, 7, 5, DW[0])
    put(img, 4, 6, W[6])
    put(img, 5, 6, W[5])
    put(img, 6, 6, W[4])

    hspan(img, 24, 28, 5, DW[0])
    put(img, 25, 6, W[5])
    put(img, 26, 6, W[4])
    put(img, 27, 6, W[3])

    # Top frame crossbar (x=8..23, y=5..7) with visible 3/4 top surface
    hspan(img, 8, 23, 5, DW[0])
    for x in range(8, 24):
        if 13 <= x <= 18:
            put(img, x, 6, W[2])  # shadow directly beneath poppy finial
        elif x < 13:
            put(img, x, 6, W[5])
        else:
            put(img, x, 6, W[4])
    hspan(img, 8, 23, 7, DW[0])
    # Join crossbar cleanly into posts at y=6
    put(img, 7, 6, W[4])
    put(img, 24, 6, W[3])

    # 4. Poppy seed pod finial crowning top center (x=12..19, y=0..6)
    # 3/4 scalloped radial crown disk (y=0..2)
    hspan(img, 14, 17, 0, M[0])
    row1 = [M[0], FO[6], MO[5], FO[6], MO[4], M[0]]
    for i, c in enumerate(row1):
        put(img, 13 + i, 1, c)
    row2 = [M[0], MO[4], M[2], MO[5], M[2], M[0]]
    for i, c in enumerate(row2):
        put(img, 13 + i, 2, c)
    # Bulbous ribbed poppy capsule body (y=3..5)
    row3 = [M[0], M[6], M[5], M[3], M[5], M[3], M[2], M[0]]
    for i, c in enumerate(row3):
        put(img, 12 + i, 3, c)
    row4 = [M[0], M[5], M[4], M[2], M[4], M[2], M[1], M[0]]
    for i, c in enumerate(row4):
        put(img, 12 + i, 4, c)
    row5 = [M[0], M[4], M[3], M[2], M[1], M[0]]
    for i, c in enumerate(row5):
        put(img, 13 + i, 5, c)
    # Turned wooden finial collar mounted on crossbar (y=6)
    row6 = [DW[0], C[5], C[3], DW[0]]
    for i, c in enumerate(row6):
        put(img, 14 + i, 6, c)

    # 5. Zigzag sloped wooden tracks (cedar ramp) + glossy 5x5 marbles nested inside channels
    # --- Track 1: slopes Left -> Right (x=7..20, open drop chute at x=21..23) ---
    def t1_y(x: int) -> int:
        return 9 + (x - 7) // 5

    for x in range(7, 21):
        ty = t1_y(x)
        put(img, x, ty, C[0])
        put(img, x, ty + 1, C[5] if x < 14 else C[4])

    # Red marble rolling on Track 1 (centered at x=15, y=10 -> spans x=13..17, y=8..12)
    draw_marble_5x5(img, 15, 10, PALETTE["red"], WH[6])

    # Front rail & bottom outline of Track 1 cradling marble base
    for x in range(7, 21):
        ty = t1_y(x)
        front_c = C[6] if x < 12 else (C[5] if x < 17 else C[4])
        put(img, x, ty + 2, front_c)
        put(img, x, ty + 3, C[0])
    # End cap of Track 1 chute at x=20
    ty_end1 = t1_y(20)
    put(img, 20, ty_end1 + 1, C[0])
    put(img, 20, ty_end1 + 2, C[0])

    # --- Track 2: slopes Right -> Left (x=11..24, open drop chute at x=8..10) ---
    def t2_y(x: int) -> int:
        return 15 + (24 - x) // 5

    for x in range(11, 25):
        ty = t2_y(x)
        put(img, x, ty, C[0])
        put(img, x, ty + 1, C[5] if x < 18 else C[4])

    # Golden-yellow marble rolling on Track 2 (centered at x=13, y=17 -> spans x=11..15, y=15..19)
    draw_marble_5x5(img, 13, 17, PALETTE["yellow"], WH[6])

    # Front rail & bottom outline of Track 2 cradling marble base
    for x in range(11, 25):
        ty = t2_y(x)
        front_c = C[6] if x < 15 else (C[5] if x < 20 else C[3])
        put(img, x, ty + 2, front_c)
        put(img, x, ty + 3, C[0])
    # End cap of Track 2 chute at x=11
    ty_end2 = t2_y(11)
    put(img, 11, ty_end2 + 1, C[0])
    put(img, 11, ty_end2 + 2, C[0])

    # --- Track 3: slopes Left -> Right into catch basin (x=7..22) ---
    def t3_y(x: int) -> int:
        return 21 + (x - 7) // 5

    for x in range(7, 23):
        ty = t3_y(x)
        put(img, x, ty, C[0])
        put(img, x, ty + 1, C[5] if x < 15 else C[4])

    # Blue marble rolling down Track 3 into catch tray (centered at x=20, y=23 -> spans x=18..22, y=21..25)
    draw_marble_5x5(img, 20, 23, PALETTE["blue"], WH[6])

    # Front rail & bottom outline of Track 3 cradling marble base
    for x in range(7, 23):
        ty = t3_y(x)
        front_c = C[6] if x < 13 else (C[5] if x < 19 else C[4])
        put(img, x, ty + 2, front_c)
        put(img, x, ty + 3, C[0])
    # End cap of Track 3 entering catch tray at x=22
    ty_end3 = t3_y(22)
    put(img, 22, ty_end3 + 1, C[0])
    put(img, 22, ty_end3 + 2, C[0])

    return img


def build_daisy_quill_rocker() -> Image.Image:
    """48x16 seesaw in 3/4 top-down view: long plank on central log pivot, white daisy seat & blue quill feather seat."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    W = PALETTE["wood"]
    DW = PALETTE["darkwood"]
    C = PALETTE["cedar"]
    FW = PALETTE["floorwood"]
    WH = PALETTE["white"]
    CR = PALETTE["cream"]
    YL = PALETTE["yellow"]
    OR = PALETTE["orange"]
    BL = PALETTE["blue"]
    ST = PALETTE["steel"]
    ASP = PALETTE["asphalt"]
    PAV = PALETTE["pavement"]

    # 1. Ground contact shadows under central log pivot and lowered left daisy end
    hspan(img, 19, 27, 14, PAV[0])
    hspan(img, 20, 26, 14, ASP[0])
    hspan(img, 20, 25, 15, PAV[0])
    hspan(img, 21, 24, 15, ASP[0])

    hspan(img, 6, 11, 14, PAV[0])
    hspan(img, 7, 10, 14, ASP[0])

    # 2. Far back end of cylindrical log fulcrum peeking behind plank in 3/4 depth (x=23..26, y=3..4)
    put(img, 24, 3, DW[0])
    put(img, 25, 3, DW[0])
    put(img, 23, 4, DW[0])
    put(img, 24, 4, DW[4])
    put(img, 25, 4, DW[3])
    put(img, 26, 4, DW[0])

    # 3. Long tilted wooden seesaw plank (x=6..35), sloping UP from left (py=8) to right (py=4)
    def plank_y(x: int) -> int:
        if x <= 11:
            return 8
        if x <= 16:
            return 7
        if x <= 21:
            return 6
        if x <= 27:
            return 5
        return 4

    for x in range(6, 36):
        py = plank_y(x)
        put(img, x, py, W[0])  # top-back outline
        # 2px-wide 3/4 top wooden plane with subtle wood grain
        top_back = C[6] if x < 20 else C[5]
        if x in (14, 25, 31):
            top_back = C[4]
        top_front = FW[5] if x < 18 else (C[4] if x < 28 else C[3])
        if x in (11, 19, 29):
            top_front = FW[3]
        put(img, x, py + 1, top_back)
        put(img, x, py + 2, top_front)
        # 1px vertical front thickness + 1px bottom outline
        put(img, x, py + 3, FW[2] if x < 23 else W[3])
        put(img, x, py + 4, W[0])

    # Cap right end of plank under quill mount
    for dy in range(1, 4):
        put(img, 35, 4 + dy, W[0])
    # Two small steel pivot bolt heads on top plane of plank directly over fulcrum
    put(img, 22, 6, ST[5])
    put(img, 23, 7, ST[3])

    # 4. Central log pivot below plank: receding bark cylinder + circular cut end-grain front face (x=19..26, y=8..14)
    # Small wooden saddle chocks gripping plank underside
    put(img, 19, 10, DW[0])
    put(img, 20, 9, DW[2])
    put(img, 26, 8, DW[2])
    put(img, 27, 8, DW[0])

    # Receding dark bark side wall on right of cylinder (x=25..26, y=9..12)
    put(img, 25, 9, DW[3])
    put(img, 26, 9, DW[0])
    put(img, 25, 10, DW[2])
    put(img, 26, 10, DW[0])
    put(img, 25, 11, DW[1])
    put(img, 26, 11, DW[0])
    put(img, 25, 12, DW[0])

    # Circular front cut end-grain face of log (x=19..24, y=9..14)
    hspan(img, 21, 24, 9, DW[0])

    row_log10 = [DW[0], CR[5], CR[4], C[5], DW[2]]
    for i, col in enumerate(row_log10):
        put(img, 20 + i, 10, col)

    row_log11 = [DW[0], CR[5], C[4], CR[4], C[4], DW[1]]
    for i, col in enumerate(row_log11):
        put(img, 19 + i, 11, col)

    row_log12 = [DW[0], C[5], W[2], C[3], C[4], DW[0]]
    for i, col in enumerate(row_log12):
        put(img, 19 + i, 12, col)

    row_log13 = [DW[0], C[4], C[3], DW[2], DW[0]]
    for i, col in enumerate(row_log13):
        put(img, 20 + i, 13, col)

    hspan(img, 21, 23, 14, DW[0])

    # 5. White daisy-petal seat on lowered left end (x=1..13, y=5..12)
    # 8-lobed 3/4 flower cushion with bright white petals, front thickness, and cupped golden center
    daisy_rows = {
        5: (3, [WH[0], WH[0], None, WH[0], WH[0], WH[0], None, WH[0], WH[0]]),
        6: (2, [WH[0], WH[6], WH[5], WH[0], WH[6], WH[6], WH[5], WH[0], WH[6], WH[5], WH[0]]),
        7: (1, [WH[0], WH[6], WH[6], WH[5], WH[3], YL[4], YL[5], YL[4], WH[2], WH[5], WH[5], WH[4], WH[0]]),
        8: (1, [WH[0], WH[6], WH[5], WH[3], YL[5], YL[5], YL[4], OR[3], YL[2], WH[3], WH[5], WH[4], WH[0]]),
        9: (2, [WH[0], WH[2], WH[4], WH[2], YL[3], OR[3], OR[2], WH[2], WH[4], WH[3], WH[0]]),
        10: (2, [WH[0], WH[6], WH[5], WH[2], WH[6], WH[5], WH[4], WH[2], WH[5], WH[4], WH[0]]),
        11: (3, [WH[0], WH[3], WH[0], WH[4], WH[4], WH[3], WH[0], WH[3], WH[2], WH[0]]),
        12: (4, [WH[0], None, WH[0], WH[0], WH[0], None, WH[0], WH[0]]),
    }
    for y, (start_x, cols) in daisy_rows.items():
        for i, col in enumerate(cols):
            if col is not None:
                put(img, start_x + i, y, col)

    # Wooden seat block peek beneath daisy on plank end (y=13)
    put(img, 7, 13, W[0])
    put(img, 8, 13, W[2])
    put(img, 9, 13, W[0])

    # 6. Big blue quill feather seat on raised right end (x=29..46, y=1..8)
    # Wooden/leather mounting strap clamping quill stem onto plank at x=29..30
    put(img, 29, 5, CR[5])
    put(img, 29, 6, CR[0])
    put(img, 30, 4, DW[0])
    put(img, 30, 5, W[5])
    put(img, 30, 6, W[3])
    put(img, 30, 7, DW[0])

    # Broad cupped blue feather with barb notches & bright curved cream quill rachis
    quill_rows = {
        1: (36, [BL[0], BL[0], BL[0], None, BL[0], BL[0], BL[0], BL[0]]),
        2: (33, [BL[0], BL[0], BL[0], BL[5], BL[5], BL[4], BL[0], BL[5], BL[5], BL[4], BL[4], BL[0], BL[0]]),
        3: (32, [BL[0], BL[5], BL[5], BL[4], BL[4], BL[3], BL[3], BL[4], CR[6], CR[6], CR[5], CR[5], BL[4], BL[3], BL[0]]),
        4: (31, [BL[0], BL[4], BL[4], BL[3], CR[6], CR[6], CR[6], CR[5], CR[5], BL[3], BL[3], BL[3], BL[2], BL[2], BL[1], BL[0]]),
        5: (31, [CR[6], CR[6], CR[5], BL[4], BL[4], BL[3], BL[3], BL[2], BL[3], BL[2], BL[2], BL[1], BL[0], BL[0]]),
        6: (31, [BL[0], BL[3], BL[4], BL[4], BL[3], BL[3], BL[2], BL[0], BL[2], BL[2], BL[1], BL[1], BL[0]]),
        7: (32, [BL[0], BL[2], BL[3], BL[2], BL[2], BL[1], BL[0], BL[1], BL[1], BL[0], BL[0]]),
        8: (33, [BL[0], BL[0], BL[0], BL[0], BL[0], None, BL[0], BL[0]]),
    }
    for y, (start_x, cols) in quill_rows.items():
        for i, col in enumerate(cols):
            if col is not None:
                put(img, start_x + i, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    pixels = list(img.getdata())
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(pixels):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                x, y = idx % img.width, idx // img.width
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-poppy-pod-marble-run", (32, 32), build_poppy_pod_marble_run()),
        ("fa-daisy-quill-rocker", (48, 16), build_daisy_quill_rocker()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()