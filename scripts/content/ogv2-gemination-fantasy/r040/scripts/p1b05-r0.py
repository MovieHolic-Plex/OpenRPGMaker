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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def hline(px, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(px, x, y, col)


def vline(px, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(px, x, y, col)


def fill_rect(px, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(px, x1, x2, y, col)


def draw_porters_slate_backpack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    ASPH = PAL["asphalt"]
    CHA = PAL["cha"]
    WOOD = PAL["wood"]
    DWOOD = PAL["darkwood"]
    KAW = PAL["kawara"]
    YEL = PAL["yellow"]
    STRW = PAL["straw"]

    # Soft opaque ground contact shadow
    hline(px, 6, 25, 29, ASPH[1])
    hline(px, 8, 23, 29, ASPH[0])
    hline(px, 8, 23, 30, ASPH[1])
    hline(px, 11, 20, 30, ASPH[0])
    put(px, 4, 28, ASPH[1])
    put(px, 5, 28, ASPH[0])
    put(px, 26, 28, ASPH[0])
    put(px, 27, 28, ASPH[1])

    # Back rim and dark open mouth of stiff leather pack
    hline(px, 7, 24, 11, CHA[0])
    hline(px, 6, 15, 12, CHA[5])
    hline(px, 16, 21, 12, CHA[4])
    hline(px, 22, 25, 12, CHA[3])
    put(px, 5, 12, CHA[0])
    put(px, 26, 12, CHA[0])
    fill_rect(px, 6, 13, 25, 15, DWOOD[0])
    hline(px, 7, 24, 13, DWOOD[1])

    # --- Left slate slab (tilted left in an uneven fan, x=3..11, y=3..15) ---
    draw.polygon([(3, 7), (10, 3), (11, 4), (11, 14), (4, 14), (3, 13)], fill=KAW[3], outline=KAW[0])
    # 3D left thickness plane & top thickness bevel
    vline(px, 4, 7, 13, KAW[5])
    vline(px, 5, 6, 14, KAW[5])
    for x, yt in [(5, 5), (6, 5), (7, 4), (8, 4), (9, 3), (10, 3)]:
        put(px, x, yt, KAW[0])
        put(px, x, yt + 1, KAW[6])
        put(px, x, yt + 2, KAW[5])
        put(px, x, yt + 3, KAW[6] if x <= 8 else KAW[5])
        for y in range(yt + 4, 15):
            if y >= 13:
                col = KAW[2]
            elif x <= 7:
                col = KAW[4]
            else:
                col = KAW[3]
            put(px, x, y, col)
    # Riven cleavage texture on left slab
    put(px, 6, 9, KAW[2])
    put(px, 7, 10, KAW[2])
    put(px, 8, 10, KAW[2])
    put(px, 6, 10, KAW[5])
    put(px, 7, 11, KAW[5])
    put(px, 4, 9, KAW[3])

    # --- Right slate slab (tilted right in an uneven fan, x=19..28, y=4..15) ---
    draw.polygon([(19, 4), (20, 4), (28, 8), (28, 13), (27, 14), (19, 14)], fill=KAW[2], outline=KAW[0])
    for x, yt in [(20, 4), (21, 4), (22, 5), (23, 5), (24, 6), (25, 6)]:
        put(px, x, yt, KAW[0])
        put(px, x, yt + 1, KAW[5] if x <= 22 else KAW[4])
        put(px, x, yt + 2, KAW[4])
        put(px, x, yt + 3, KAW[5] if x <= 21 else KAW[3])
        for y in range(yt + 4, 15):
            if y >= 13:
                col = KAW[1]
            elif x <= 22:
                col = KAW[3]
            else:
                col = KAW[2]
            put(px, x, y, col)
    # 3D right side thickness plane of right slab
    put(px, 26, 6, KAW[0])
    put(px, 26, 7, KAW[4])
    put(px, 26, 8, KAW[3])
    vline(px, 26, 9, 14, KAW[1])
    put(px, 27, 7, KAW[0])
    vline(px, 27, 8, 13, KAW[1])
    put(px, 27, 14, KAW[0])
    vline(px, 28, 8, 13, KAW[0])
    # Cleavage step on right slab
    put(px, 21, 10, KAW[1])
    put(px, 22, 10, KAW[1])
    put(px, 23, 11, KAW[1])
    put(px, 21, 11, KAW[4])
    put(px, 22, 11, KAW[4])

    # --- Center tallest slate slab (overlapping between left & right, x=10..20, y=1..15) ---
    vline(px, 10, 2, 14, KAW[0])
    for x, yt in [(11, 1), (12, 1), (13, 1), (14, 1), (15, 2), (16, 2), (17, 2)]:
        put(px, x, yt, KAW[0])
        put(px, x, yt + 1, KAW[7] if x <= 13 else KAW[6])
        put(px, x, yt + 2, KAW[6] if x <= 14 else KAW[5])
        put(px, x, yt + 3, KAW[6] if x <= 13 else KAW[5])
        for y in range(yt + 4, 15):
            if y >= 13:
                col = KAW[2] if x <= 14 else KAW[1]
            elif x <= 14:
                col = KAW[4]
            else:
                col = KAW[3]
            put(px, x, y, col)
    # 3D right side thickness plane of center slab
    put(px, 18, 2, KAW[0])
    put(px, 18, 3, KAW[5])
    put(px, 18, 4, KAW[4])
    vline(px, 18, 5, 14, KAW[2])
    put(px, 19, 3, KAW[0])
    vline(px, 19, 4, 14, KAW[1])
    vline(px, 20, 4, 14, KAW[0])
    # Natural cleaved strata marks on center slab
    hline(px, 12, 15, 7, KAW[2])
    hline(px, 12, 14, 8, KAW[5])
    hline(px, 14, 17, 11, KAW[2])
    hline(px, 14, 16, 12, KAW[4])

    # Side lashing cords binding the slate load to upper pack rim
    fill_rect(px, 5, 13, 6, 14, STRW[4])
    put(px, 4, 13, STRW[0])
    put(px, 4, 14, STRW[0])
    put(px, 6, 14, STRW[2])
    fill_rect(px, 25, 13, 26, 14, STRW[3])
    put(px, 27, 13, STRW[0])
    put(px, 27, 14, STRW[0])
    put(px, 26, 14, STRW[1])

    # --- Stiff leather backpack body (y=14..28, x=4..27) ---
    # Left and right stiff leather side gussets
    vline(px, 4, 15, 26, CHA[0])
    vline(px, 5, 15, 19, CHA[5])
    vline(px, 6, 15, 19, CHA[4])
    vline(px, 5, 20, 24, CHA[4])
    vline(px, 6, 20, 24, CHA[3])

    vline(px, 27, 15, 26, CHA[0])
    vline(px, 25, 15, 19, CHA[2])
    vline(px, 26, 15, 19, CHA[2])
    vline(px, 25, 20, 24, CHA[1])
    vline(px, 26, 20, 24, CHA[1])

    # Side cinch straps & brass rings
    hline(px, 4, 6, 19, WOOD[2])
    put(px, 5, 19, YEL[4])
    hline(px, 25, 27, 19, WOOD[1])
    put(px, 26, 19, YEL[2])

    # Lower main pack body & reinforced dark leather boot
    for x in range(7, 25):
        col = CHA[4] if x <= 13 else (CHA[3] if x <= 19 else CHA[2])
        put(px, x, 23, CHA[1])  # Cast shadow under forward-turned flap
        put(px, x, 24, col)

    # Reinforced leather boot at bottom (y=25..28)
    put(px, 5, 27, WOOD[0])
    put(px, 26, 27, WOOD[0])
    hline(px, 6, 25, 28, WOOD[0])
    for x in range(5, 27):
        if x in (5, 26):
            put(px, x, 25, WOOD[0])
            put(px, x, 26, WOOD[0])
        else:
            welt = WOOD[5] if x <= 12 else (WOOD[4] if x <= 19 else WOOD[2])
            boot = WOOD[3] if x <= 12 else (WOOD[2] if x <= 19 else WOOD[1])
            put(px, x, 25, welt)
            put(px, x, 26, boot)
            put(px, x, 27, boot)
    # Brass corner studs on bottom boot
    put(px, 7, 26, YEL[4])
    put(px, 24, 26, YEL[3])

    # --- Forward-turned leather flap (arches forward at y=13..15 and hangs down y=16..22) ---
    hline(px, 8, 23, 13, CHA[0])
    put(px, 7, 14, CHA[0])
    put(px, 24, 14, CHA[0])
    # Top fold plane of forward-turned flap (3/4 top surface)
    for x in range(8, 24):
        c14 = CHA[7] if 9 <= x <= 14 else (CHA[6] if x <= 19 else CHA[5])
        c15 = CHA[6] if x <= 15 else (CHA[5] if x <= 20 else CHA[4])
        put(px, x, 14, c14)
        put(px, x, 15, c15)
    put(px, 7, 15, CHA[0])
    put(px, 24, 15, CHA[0])

    # Hanging front face of turned-forward flap (y=16..22)
    vline(px, 7, 16, 20, CHA[0])
    vline(px, 24, 16, 20, CHA[0])
    put(px, 8, 21, CHA[0])
    put(px, 23, 21, CHA[0])
    hline(px, 9, 22, 22, CHA[0])

    for y in range(16, 22):
        for x in range(8, 24):
            if y == 21 and x in (8, 23):
                continue
            # Stitched perimeter piping inside flap
            if x == 8 or (y == 21 and x <= 16):
                col = CHA[5]
            elif y == 21 and x > 16:
                col = CHA[4]
            elif x == 23:
                col = CHA[2]
            elif y == 16:
                col = CHA[4] if x <= 15 else CHA[3]
            else:
                col = CHA[4] if x <= 14 else (CHA[3] if x <= 19 else CHA[2])
            put(px, x, y, col)

    # Twin vertical leather straps & brass buckles securing the front
    for sx, bright in [(10, True), (19, False)]:
        # Upper strap on flap
        for y in range(17, 21):
            put(px, sx, y, WOOD[3] if bright else WOOD[2])
            put(px, sx + 1, y, WOOD[2] if bright else WOOD[1])
        # Brass buckle at y=21..22 (3px wide x 2px tall)
        bx = sx
        put(px, bx, 21, YEL[5] if bright else YEL[4])
        put(px, bx + 1, 21, YEL[4] if bright else YEL[3])
        put(px, bx + 2, 21, YEL[3] if bright else YEL[2])
        put(px, bx, 22, YEL[4] if bright else YEL[3])
        put(px, bx + 1, 22, WOOD[1])  # buckle pin center
        put(px, bx + 2, 22, YEL[2] if bright else YEL[1])
        # Lower strap tongue below buckle
        for y in range(23, 27):
            put(px, bx + 1, y, WOOD[2] if bright else WOOD[1])
        put(px, bx + 1, 27, WOOD[0])

    return img


def draw_cave_scoop_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    ASPH = PAL["asphalt"]
    INK = PAL["ink"]
    WOOD = PAL["wood"]
    BRK = PAL["brick"]
    ROOF = PAL["rooftile"]
    CED = PAL["cedar"]

    # Soft opaque ground contact shadows under both timber blocks & deep scoop belly
    hline(px, 4, 13, 29, ASPH[1])
    hline(px, 5, 12, 29, ASPH[0])
    hline(px, 5, 12, 30, ASPH[1])
    hline(px, 6, 11, 30, ASPH[0])

    hline(px, 18, 27, 29, ASPH[1])
    hline(px, 19, 26, 29, ASPH[0])
    hline(px, 19, 26, 30, ASPH[1])
    hline(px, 20, 25, 30, ASPH[0])

    fill_rect(px, 13, 26, 18, 28, INK[0])
    hline(px, 13, 18, 29, ASPH[1])

    # --- Two heavy squared timber blocks (left x=5..12, right x=19..26, y=23..29) ---
    # Left timber block
    fill_rect(px, 5, 23, 12, 29, WOOD[0])
    hline(px, 6, 8, 24, WOOD[6])
    hline(px, 9, 11, 24, WOOD[5])
    for y in range(25, 29):
        for x in range(6, 12):
            put(px, x, y, WOOD[4] if x <= 9 else WOOD[3])
    hline(px, 6, 8, 25, WOOD[5])
    put(px, 6, 26, WOOD[5])
    # End-grain rings & check crack
    put(px, 8, 26, WOOD[2])
    put(px, 9, 27, WOOD[2])
    put(px, 7, 27, WOOD[5])
    put(px, 8, 28, WOOD[5])
    put(px, 10, 28, WOOD[1])

    # Right timber block
    fill_rect(px, 19, 23, 26, 29, WOOD[0])
    hline(px, 20, 22, 24, WOOD[4])
    hline(px, 23, 25, 24, WOOD[3])
    for y in range(25, 29):
        for x in range(20, 26):
            put(px, x, y, WOOD[3] if x <= 22 else WOOD[2])
    hline(px, 20, 21, 25, WOOD[4])
    put(px, 22, 26, WOOD[1])
    put(px, 23, 27, WOOD[1])
    put(px, 21, 27, WOOD[4])
    put(px, 24, 28, WOOD[1])

    # --- Broad rust-red iron scoop (x=2..29, y=2..25) ---
    scoop_bounds = {
        2: (10, 21),
        3: (7, 24),
        4: (5, 26),
        5: (4, 27),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (3, 28),
        20: (3, 28),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (8, 23),
        25: (11, 20),
    }

    for y, (xl, xr) in scoop_bounds.items():
        for x in range(xl, xr + 1):
            # Material outline on outer contour
            is_edge = (
                x == xl
                or x == xr
                or y == 2
                or y == 25
                or (y - 1 in scoop_bounds and (x < scoop_bounds[y - 1][0] or x > scoop_bounds[y - 1][1]))
                or (y + 1 in scoop_bounds and (x < scoop_bounds[y + 1][0] or x > scoop_bounds[y + 1][1]))
            )
            if is_edge:
                put(px, x, y, BRK[0])
                continue

            # 3/4 Top plane of curved back hood (y=3..6)
            if y <= 6:
                if x <= 14 and y <= 4:
                    col = BRK[6] if (9 <= x <= 13 and y == 3) else BRK[5]
                elif x <= 17:
                    col = BRK[5]
                elif x <= 22:
                    col = BRK[4]
                else:
                    col = BRK[3]
                put(px, x, y, col)

            # Left raised side wall (x < 8, y=7..20)
            elif x <= 7 and y <= 20:
                if y <= 17 and x >= 4:
                    # Sloped top rim plane of left raised side
                    col = BRK[6] if (x == 4 and y <= 14) else BRK[5]
                else:
                    # Outer cheek wall of left raised side
                    col = BRK[4] if y <= 16 else BRK[3]
                put(px, x, y, col)

            # Right raised side wall (x >= 24, y=7..20)
            elif x >= 24 and y <= 20:
                if y <= 17 and x <= 27:
                    # Sloped top rim plane of right raised side
                    col = BRK[4] if y <= 12 else BRK[3]
                else:
                    # Shaded outer wall of right raised side
                    col = BRK[2] if y <= 15 else BRK[1]
                put(px, x, y, col)

            # Concave inner back/side bowl wall of iron scoop (x=8..23, y=7..14)
            elif 8 <= x <= 23 and y <= 14:
                if y == 7:
                    # Inner rim lip bevel
                    col = BRK[2] if x <= 15 else BRK[3]
                elif x <= 13:
                    col = BRK[1] if x <= 11 else BRK[2]
                elif x <= 17:
                    col = BRK[2]
                else:
                    # Inner right wall catches top-left light
                    col = BRK[3] if x <= 20 else BRK[4]
                put(px, x, y, col)

            # Front cutting lip & lower belly of scoop (y=21..24)
            else:
                if y == 21:
                    col = BRK[5] if x <= 13 else (BRK[4] if x <= 20 else BRK[3])
                elif y == 22:
                    col = BRK[4] if x <= 11 else (BRK[3] if x <= 18 else BRK[2])
                elif y == 23:
                    col = BRK[3] if x <= 10 else (BRK[2] if x <= 18 else BRK[1])
                else:
                    col = BRK[2] if x <= 13 else BRK[1]
                put(px, x, y, col)

    # Oxidized orange-rust patches & structural seams/rivets on iron scoop
    for rx, ry in [(11, 4), (12, 4), (7, 5), (5, 11), (6, 18), (11, 22)]:
        put(px, rx, ry, ROOF[4])
    for rx, ry in [(19, 4), (20, 5), (21, 9), (22, 10), (25, 15), (17, 22)]:
        put(px, rx, ry, ROOF[3])

    # Inner scoop vertical plate seam & rivets
    vline(px, 15, 7, 11, BRK[1])
    vline(px, 16, 7, 11, BRK[3])
    for rx, ry in [(9, 4), (15, 4), (21, 4), (5, 8), (5, 13), (5, 17)]:
        put(px, rx, ry, BRK[2])
        put(px, rx, ry + 1, BRK[6])
    for rx, ry in [(26, 8), (26, 13), (26, 17)]:
        put(px, rx, ry, BRK[1])
        put(px, rx, ry + 1, BRK[4])
    # Heavy front scoop scraper lip bolts
    for bx in [8, 13, 18, 23]:
        put(px, bx, 22, BRK[1])
        put(px, bx, 23, BRK[5] if bx <= 15 else BRK[4])

    # Inner side shadow creases framing the enclosed cushion
    vline(px, 7, 8, 20, BRK[1])
    vline(px, 24, 8, 20, BRK[0])

    # --- Single square leather cushion enclosed inside (x=8..23, y=11..20) ---
    hline(px, 9, 22, 11, CED[0])
    vline(px, 8, 12, 19, CED[0])
    vline(px, 23, 12, 19, CED[0])
    hline(px, 8, 23, 20, CED[0])

    # Plump square top plane of cushion (x=9..22, y=12..17)
    for y in range(12, 18):
        for x in range(9, 23):
            if y == 17:
                # Front stitched leather piping ridge
                col = CED[6] if x <= 14 else (CED[5] if x <= 19 else CED[4])
            elif y == 12:
                col = CED[6] if 10 <= x <= 15 else (CED[5] if x <= 20 else CED[4])
            elif x + y <= 24:
                col = CED[6]
            elif x + y <= 31:
                col = CED[5]
            elif x + y <= 35:
                col = CED[4]
            else:
                col = CED[3]
            put(px, x, y, col)

    # Central button tuft & subtle leather pull creases on square cushion
    put(px, 15, 14, CED[1])
    put(px, 16, 14, CED[2])
    put(px, 14, 13, CED[4])
    put(px, 17, 13, CED[3])
    put(px, 14, 15, CED[3])
    put(px, 15, 15, CED[6])
    put(px, 16, 15, CED[6])
    put(px, 17, 15, CED[6])

    # Front vertical bolster thickness of leather cushion (y=18..19)
    for x in range(9, 23):
        c18 = CED[3] if x <= 14 else (CED[2] if x <= 19 else CED[1])
        c19 = CED[2] if x <= 13 else CED[1]
        put(px, x, 18, c18)
        put(px, x, 19, c19)

    return img


def draw_giants_thimble_bucket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    ASPH = PAL["asphalt"]
    WOOD = PAL["wood"]
    YEL = PAL["yellow"]
    ORG = PAL["orange"]
    STL = PAL["steel"]

    # Soft opaque ground contact shadow
    hline(px, 5, 26, 29, ASPH[1])
    hline(px, 7, 24, 29, ASPH[0])
    hline(px, 6, 25, 30, ASPH[1])
    hline(px, 9, 22, 30, ASPH[0])
    put(px, 4, 28, ASPH[1])
    put(px, 27, 28, ASPH[1])

    # Back/side upper rim ears of wooden foot ring (behind lower thimble dome)
    for x in range(5, 8):
        put(px, x, 21, WOOD[0])
        put(px, x, 22, WOOD[6] if x <= 6 else WOOD[5])
        put(px, x, 23, WOOD[5])
    put(px, 4, 22, WOOD[0])
    put(px, 4, 23, WOOD[0])

    for x in range(24, 27):
        put(px, x, 21, WOOD[0])
        put(px, x, 22, WOOD[4] if x == 24 else WOOD[3])
        put(px, x, 23, WOOD[3])
    put(px, 27, 22, WOOD[0])
    put(px, 27, 23, WOOD[0])

    # --- Huge tapered brass thimble body standing open end up (y=8..25) ---
    body_spans = {
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (7, 24),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (8, 23),
        21: (8, 23),
        22: (8, 23),
        23: (9, 22),
        24: (10, 21),
        25: (12, 19),
    }

    for y, (xl, xr) in body_spans.items():
        put(px, xl, y, YEL[0])
        put(px, xr, y, YEL[0])
        span = float(xr - xl)
        for x in range(xl + 1, xr):
            u = (x - xl) / span
            if u < 0.14:
                col = YEL[2]
            elif u < 0.24:
                col = YEL[3]
            elif u < 0.44:
                col = YEL[5] if (0.28 <= u < 0.37 and y <= 12) else YEL[4]
            elif u < 0.66:
                col = YEL[3]
            elif u < 0.82:
                col = YEL[2]
            else:
                col = YEL[1] if y < 17 else ORG[1]
            put(px, x, y, col)

    # Engraved smooth collar groove below open lip (y=10..11 curving with cylinder)
    for x in range(7, 25):
        yc = 10 + (1 if 10 <= x <= 21 else 0)
        put(px, x, yc, YEL[1] if x <= 18 else ORG[1])
        bevel = YEL[5] if 9 <= x <= 14 else (YEL[4] if x <= 19 else YEL[2])
        put(px, x, yc + 1, bevel)

    # Sunken 2x2 thimble dimples (dark top-left pit shadow, bright bottom-right rim)
    dimples = [
        # Row 1 below collar
        (8, 12), (12, 13), (16, 13), (20, 12),
        # Row 2 in upper front bay
        (10, 14), (14, 15), (18, 14),
        # Side dimples flanking lower handle curve
        (9, 19), (21, 19),
        # Lower row above wooden foot ring
        (10, 22), (14, 22), (18, 22),
    ]
    for dx, dy in dimples:
        put(px, dx, dy, YEL[1] if dx <= 15 else YEL[0])
        put(px, dx + 1, dy, YEL[2] if dx <= 15 else ORG[1])
        put(px, dx, dy + 1, YEL[2] if dx <= 15 else YEL[1])
        hi = YEL[5] if dx <= 14 else (YEL[4] if dx <= 18 else YEL[3])
        put(px, dx + 1, dy + 1, hi)

    # --- Open elliptical top mouth & thick rolled brass lip (3/4 top plane, y=2..9) ---
    hline(px, 11, 20, 2, YEL[0])

    hline(px, 8, 10, 3, YEL[0])
    hline(px, 11, 16, 3, YEL[5])
    hline(px, 17, 20, 3, YEL[4])
    hline(px, 21, 23, 3, YEL[0])

    hline(px, 6, 7, 4, YEL[0])
    hline(px, 8, 10, 4, YEL[5])
    hline(px, 11, 16, 4, YEL[1])
    hline(px, 17, 20, 4, YEL[2])
    hline(px, 21, 23, 4, YEL[3])
    hline(px, 24, 25, 4, YEL[0])

    # Rows y=5..6: wide rolled rim sides + deep shaded hollow interior
    for y in (5, 6):
        put(px, 5, y, YEL[0])
        put(px, 6, y, YEL[5] if y == 5 else YEL[4])
        put(px, 7, y, YEL[4])
        put(px, 8, y, YEL[0])
        # Hollow thimble interior (cast shadow on left, warm brass light on inner right)
        hline(px, 9, 12, y, YEL[0])
        hline(px, 13, 15, y, ORG[1])
        hline(px, 16, 19, y, YEL[1])
        hline(px, 20, 22, y, YEL[2])
        put(px, 23, y, YEL[1])
        put(px, 24, y, YEL[3] if y == 5 else YEL[2])
        put(px, 25, y, YEL[2])
        put(px, 26, y, YEL[0])
    # Subtle inner dimple glints on right interior wall
    put(px, 18, 6, YEL[2])
    put(px, 21, 5, YEL[3])

    # Row y=7: front inner lip closing the hollow mouth
    put(px, 5, 7, YEL[0])
    hline(px, 6, 8, 7, YEL[4])
    hline(px, 9, 10, 7, YEL[5])
    hline(px, 11, 14, 7, YEL[0])
    hline(px, 15, 18, 7, ORG[1])
    hline(px, 19, 20, 7, YEL[1])
    hline(px, 21, 23, 7, YEL[3])
    hline(px, 24, 25, 7, YEL[2])
    put(px, 26, 7, YEL[0])

    # Row y=8..9: gleaming front rolled brass lip & under-lip shadow
    put(px, 6, 8, YEL[0])
    hline(px, 7, 8, 8, YEL[4])
    hline(px, 9, 15, 8, YEL[5])
    hline(px, 16, 20, 8, YEL[4])
    hline(px, 21, 24, 8, YEL[2])
    put(px, 25, 8, YEL[0])

    hline(px, 7, 8, 9, YEL[1])
    hline(px, 9, 14, 9, YEL[4])
    hline(px, 15, 20, 9, YEL[3])
    hline(px, 21, 24, 9, ORG[1])

    # --- Front arc of circular wooden foot ring cradling the thimble base (y=23..29) ---
    for x in range(4, 28):
        if x in (4, 27):
            vline(px, x, 24, 26, WOOD[0])
            continue
        if x in (5, 6, 25, 26):
            y_top = 23
            y_bot = 27
        elif x in (7, 24):
            y_top = 24
            y_bot = 28
        elif x in (8, 9, 10, 21, 22, 23):
            y_top = 24
            y_bot = 29 if 9 <= x <= 22 else 28
        else:
            y_top = 25
            y_bot = 29

        # Inner dark seating seam between brass dome and wooden ring
        if 7 <= x <= 24:
            put(px, x, y_top - 1, WOOD[0])

        # 3/4 Top rim bevel of wooden foot ring
        if x <= 12:
            top_c = WOOD[6]
        elif x <= 18:
            top_c = WOOD[5]
        elif x <= 23:
            top_c = WOOD[4]
        else:
            top_c = WOOD[3]
        put(px, x, y_top, top_c)

        # Cylindrical wooden front face of foot ring
        for y in range(y_top + 1, y_bot):
            if x <= 7:
                fc = WOOD[4]
            elif x <= 13:
                fc = WOOD[5] if y == y_top + 1 else WOOD[4]
            elif x <= 18:
                fc = WOOD[4] if y == y_top + 1 else WOOD[3]
            elif x <= 22:
                fc = WOOD[2]
            else:
                fc = WOOD[1]
            put(px, x, y, fc)

        put(px, x, y_bot, WOOD[0])

    # Coopered stave joinery seams on wooden foot ring
    vline(px, 10, 25, 28, WOOD[2])
    vline(px, 11, 26, 28, WOOD[5])
    vline(px, 21, 25, 28, WOOD[1])
    vline(px, 22, 25, 27, WOOD[3])

    # --- Broad forged iron carrying handle folded against front (STEEL ramp) ---
    # Side pivot lugs riveted below the brass rim
    fill_rect(px, 3, 8, 5, 11, STL[0])
    put(px, 4, 9, STL[5])
    put(px, 5, 9, STL[4])
    put(px, 4, 10, STL[3])
    put(px, 5, 10, STL[3])

    fill_rect(px, 26, 8, 28, 11, STL[0])
    put(px, 26, 9, STL[2])
    put(px, 27, 9, STL[3])
    put(px, 26, 10, STL[1])
    put(px, 27, 10, STL[1])

    # Broad U-curved flat iron strap handle sweeping across the front
    handle_curve = {
        5: 10,
        6: 11,
        7: 13,
        8: 14,
        9: 15,
        10: 16,
        11: 16,
        12: 17,
        13: 17,
        14: 17,
        15: 17,
        16: 17,
        17: 17,
        18: 17,
        19: 17,
        20: 16,
        21: 16,
        22: 15,
        23: 14,
        24: 13,
        25: 11,
        26: 10,
    }

    for x, yt in handle_curve.items():
        # 4px tall strap cross-section: outline, upper steel bevel, lower steel band, outline
        put(px, x, yt, STL[0])
        if 12 <= x <= 14:
            c_up = STL[6]
        elif x <= 16:
            c_up = STL[5]
        elif x <= 21:
            c_up = STL[4]
        else:
            c_up = STL[2]

        if x <= 15:
            c_lo = STL[3]
        elif x <= 21:
            c_lo = STL[2]
        else:
            c_lo = STL[1]

        put(px, x, yt + 1, c_up)
        put(px, x, yt + 2, c_lo)
        put(px, x, yt + 3, STL[0])

        # Cast shadow on the brass thimble body directly beneath folded handle
        if 8 <= x <= 23:
            sh = YEL[1] if x <= 15 else (ORG[1] if x <= 20 else YEL[0])
            put(px, x, yt + 4, sh)

    # Rivets marking the broad center grip plate on the iron handle
    put(px, 12, 18, STL[6])
    put(px, 12, 19, STL[1])
    put(px, 19, 18, STL[5])
    put(px, 19, 19, STL[1])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    px = img.load()
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: unauthorized color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely blank")


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-porters-slate-backpack": draw_porters_slate_backpack(),
        "fa-cave-scoop-chair": draw_cave_scoop_chair(),
        "fa-giants-thimble-bucket": draw_giants_thimble_bucket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()