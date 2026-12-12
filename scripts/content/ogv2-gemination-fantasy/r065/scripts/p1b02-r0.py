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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def draw_poppy_seed_bin():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    navy = PAL["navy"]
    kawara = PAL["kawara"]
    kuro = PAL["kuro"]
    tile = PAL["tile"]
    ink = PAL["ink"]

    # Contact shadow underneath hull
    hline(img, 7, 27, 14, ink[0])
    hline(img, 5, 6, 13, ink[0])
    put(img, 28, 13, ink[0])
    hline(img, 10, 24, 14, kuro[0])

    # Boat-shaped low wooden bin profile (pointed bow on left x=1..11, broad belly x=11..26, curved transom stern x=27..30)
    top_back = {}
    top_front = {}
    hull_bot = {}

    profile = {
        1: (5, 6, 9),
        2: (5, 6, 10),
        3: (4, 7, 11),
        4: (4, 7, 11),
        5: (3, 8, 12),
        6: (3, 8, 12),
        7: (3, 8, 13),
        8: (3, 8, 13),
        9: (2, 9, 13),
        10: (2, 9, 13),
        11: (2, 9, 13),
        12: (2, 9, 13),
        13: (2, 9, 13),
        14: (2, 9, 13),
        15: (2, 9, 13),
        16: (2, 9, 13),
        17: (2, 9, 13),
        18: (2, 9, 13),
        19: (2, 9, 13),
        20: (2, 9, 13),
        21: (2, 9, 13),
        22: (2, 9, 13),
        23: (2, 9, 13),
        24: (2, 9, 13),
        25: (2, 9, 13),
        26: (2, 9, 13),
        27: (3, 8, 12),
        28: (3, 8, 12),
        29: (3, 8, 11),
        30: (4, 7, 10),
    }

    for x, (tb, tf, hb) in profile.items():
        top_back[x] = tb
        top_front[x] = tf
        hull_bot[x] = hb

    # Fill back gunwale & inner wooden trough walls first
    for x in range(1, 31):
        tb = top_back[x]
        tf = top_front[x]
        hb = hull_bot[x]
        put(img, x, tb, wood[0])
        if tb + 1 < tf:
            put(img, x, tb + 1, cedar[3] if x < 24 else wood[3])
        for y in range(tb + 2, tf):
            put(img, x, y, wood[2] if x < 26 else wood[1])

    # Heaped mound of blue-black poppy seeds inside the boat cavity (rising slightly above back gunwale in center-right)
    for x in range(4, 29):
        if 16 <= x <= 23:
            sy_top = 1
        elif 13 <= x <= 25:
            sy_top = 2
        elif 9 <= x <= 27:
            sy_top = 3
        else:
            sy_top = top_back[x] + 1
        sy_bot = top_front[x] - 1
        if sy_bot < sy_top:
            continue

        for y in range(sy_top, sy_bot + 1):
            if y == sy_top and sy_top <= top_back[x]:
                put(img, x, y, navy[0] if (x + y) % 2 == 0 else kawara[0])
                continue
            # Top-left lit mound gradient + granular seed texture
            nx = (x - 18.5) / 8.5
            ny = (y - 4.2) / 4.0
            light = -0.55 * nx - 0.65 * ny + (rng.random() - 0.5) * 0.42
            if x >= 27 or y == sy_bot:
                col = kuro[0] if (x + y) % 2 == 0 else navy[0]
            elif light > 0.42:
                col = kawara[3]
            elif light > 0.18:
                col = navy[2] if (x * 3 + y) % 2 == 0 else kawara[2]
            elif light > -0.08:
                col = kawara[1] if (x + y) % 2 == 0 else navy[1]
            else:
                col = navy[0] if (x + y * 2) % 3 != 0 else kuro[0]
            put(img, x, y, col)

    # Distinct specular blue-slate seed glints on upper-left mound slope
    for gx, gy, gc in [
        (15, 2, kawara[4]),
        (17, 2, tile[3]),
        (19, 2, kawara[3]),
        (16, 4, kawara[4]),
        (18, 3, tile[3]),
        (21, 3, kawara[3]),
        (14, 5, kawara[3]),
        (20, 5, navy[2]),
        (23, 4, kawara[2]),
    ]:
        put(img, gx, gy, gc)

    # Inner right wooden lip visible inside stern
    put(img, 28, 4, wood[3])
    put(img, 28, 5, wood[2])
    put(img, 28, 6, wood[1])
    put(img, 29, 4, cedar[3])
    put(img, 29, 5, wood[2])
    put(img, 29, 6, wood[1])

    # Draw front wooden hull face (lapstrake planks, gunwale lip, pointed bow stem-post, dark outline)
    for x in range(1, 31):
        tf = top_front[x]
        hb = hull_bot[x]

        # Front gunwale top rail
        if x == 1:
            vline(img, 1, 5, 9, wood[0])
            continue
        if x == 30:
            vline(img, 30, 4, 10, wood[0])
            continue

        if x <= 7:
            rail_col = cedar[5]
        elif x <= 19:
            rail_col = cedar[4]
        elif x <= 25:
            rail_col = cedar[3]
        else:
            rail_col = wood[4]
        put(img, x, tf, rail_col)

        # Front hull planks below gunwale
        for y in range(tf + 1, hb):
            if x == 2:
                col = cedar[5] if y <= 8 else cedar[4]
            elif x >= 29:
                col = wood[1]
            elif x >= 27:
                col = wood[2]
            else:
                # Lapstrake seam around y=11
                if y == 11 and 7 <= x <= 26:
                    col = wood[2] if x < 20 else wood[1]
                elif y < 11:
                    col = wood[5] if x < 14 else (wood[4] if x < 23 else wood[3])
                else:
                    col = wood[4] if x < 11 else (wood[3] if x < 21 else wood[2])
            put(img, x, y, col)

        # Bottom keel outline
        put(img, x, hb, wood[0])

    # Crisp wooden prow highlight & plank rivets
    put(img, 2, 5, cedar[6])
    put(img, 2, 6, cedar[5])
    put(img, 3, 5, cedar[4])
    put(img, 3, 6, wood[3])
    for rx in (9, 15, 21, 26):
        put(img, rx, 10, wood[2])

    # Two broad crowned poppy pods resting across the pointed bow (keeping bow prow x=1..3 clearly visible)
    # Pod 1: broad capsule at x=4..9, y=1..6 with notched overhanging crown & stem crossing front bow rail
    put(img, 4, 1, straw[0])
    put(img, 5, 1, cream[5])
    put(img, 6, 1, straw[1])
    put(img, 7, 1, cream[5])
    put(img, 8, 1, straw[2])
    put(img, 9, 1, straw[0])

    put(img, 4, 2, cream[4])
    put(img, 5, 2, straw[4])
    put(img, 6, 2, straw[0])  # dark radial stigma center
    put(img, 7, 2, straw[4])
    put(img, 8, 2, straw[2])
    put(img, 9, 2, straw[0])

    # Slight pinch under crown at y=3, then broad 6px globe at y=4..5
    put(img, 4, 3, straw[0])
    put(img, 5, 3, cream[5])
    put(img, 6, 3, straw[3])
    put(img, 7, 3, straw[3])
    put(img, 8, 3, straw[1])

    put(img, 4, 4, straw[0])
    put(img, 5, 4, cream[6])
    put(img, 6, 4, straw[4])
    put(img, 7, 4, straw[2])  # vertical pod rib
    put(img, 8, 4, straw[3])
    put(img, 9, 4, straw[0])

    put(img, 4, 5, straw[0])
    put(img, 5, 5, cream[4])
    put(img, 6, 5, straw[3])
    put(img, 7, 5, straw[2])
    put(img, 8, 5, straw[1])
    put(img, 9, 5, straw[0])

    put(img, 5, 6, straw[0])
    put(img, 6, 6, straw[2])
    put(img, 7, 6, straw[1])
    put(img, 8, 6, straw[0])

    # Pod 1 stem crossing front wooden bow rail
    put(img, 5, 7, straw[3])
    put(img, 4, 8, straw[2])
    put(img, 6, 7, wood[2])
    put(img, 5, 8, wood[1])

    # Pod 2: broad 7px capsule at x=9..15, y=2..7 resting beside Pod 1 across the bow rails
    put(img, 10, 2, straw[0])
    put(img, 11, 2, cream[5])
    put(img, 12, 2, straw[1])
    put(img, 13, 2, cream[5])
    put(img, 14, 2, straw[0])

    put(img, 9, 3, straw[0])
    put(img, 10, 3, cream[5])
    put(img, 11, 3, straw[4])
    put(img, 12, 3, straw[0])  # dark radial stigma center
    put(img, 13, 3, straw[4])
    put(img, 14, 3, straw[2])
    put(img, 15, 3, straw[0])

    # Slight 1px neck pinch at y=4 under overhanging crown
    put(img, 10, 4, straw[0])
    put(img, 11, 4, cream[5])
    put(img, 12, 4, straw[3])
    put(img, 13, 4, straw[3])
    put(img, 14, 4, straw[1])

    # Broad 7px ribbed pod body y=5..6
    put(img, 9, 5, straw[0])
    put(img, 10, 5, cream[6])
    put(img, 11, 5, cream[4])
    put(img, 12, 5, straw[3])  # rib
    put(img, 13, 5, straw[4])
    put(img, 14, 5, straw[2])
    put(img, 15, 5, straw[0])

    put(img, 9, 6, straw[0])
    put(img, 10, 6, cream[4])
    put(img, 11, 6, straw[3])
    put(img, 12, 6, straw[2])
    put(img, 13, 6, straw[2])
    put(img, 14, 6, straw[1])
    put(img, 15, 6, straw[0])

    put(img, 10, 7, straw[0])
    put(img, 11, 7, straw[2])
    put(img, 12, 7, straw[2])
    put(img, 13, 7, straw[1])
    put(img, 14, 7, straw[0])

    # Pod 2 stem resting across front bow gunwale
    put(img, 11, 8, straw[3])
    put(img, 11, 9, straw[2])
    put(img, 10, 9, straw[1])
    put(img, 12, 9, wood[2])
    put(img, 12, 10, wood[2])

    return img


def draw_split_husk_in_dye(img, x0, y0, mode="olive"):
    moss = PAL["moss"]
    straw = PAL["straw"]
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    soil = PAL["soil"]

    if mode == "olive":
        out = moss[0]
        hi = moss[4]
        mid = moss[3]
        sh = moss[1]
        pith = straw[4]
    elif mode == "warm":
        out = soil[0]
        hi = straw[3]
        mid = moss[2]
        sh = soil[1]
        pith = straw[4]
    else:
        out = darkwood[1]
        hi = moss[3]
        mid = cha[3]
        sh = cha[2]
        pith = straw[3]

    # 8x5 oversized split walnut husk floating cup-up with notched split ends and dye-filled hollow cavity
    # Row 0: .XXXXXX.
    put(img, x0 + 1, y0, out)
    put(img, x0 + 2, y0, hi)
    put(img, x0 + 3, y0, hi)
    put(img, x0 + 4, y0, mid)
    put(img, x0 + 5, y0, mid)
    put(img, x0 + 6, y0, out)

    # Row 1: XPPPPPpX (pale split rim + hollow dark interior)
    put(img, x0, y0 + 1, out)
    put(img, x0 + 1, y0 + 1, hi)
    put(img, x0 + 2, y0 + 1, pith)
    put(img, x0 + 3, y0 + 1, darkwood[2])
    put(img, x0 + 4, y0 + 1, darkwood[1])
    put(img, x0 + 5, y0 + 1, pith)
    put(img, x0 + 6, y0 + 1, mid)
    put(img, x0 + 7, y0 + 1, out)

    # Row 2: >PddddP< (split V-seam notches at ends + deep hollow cup)
    put(img, x0, y0 + 2, sh)  # split seam notch left
    put(img, x0 + 1, y0 + 2, pith)
    put(img, x0 + 2, y0 + 2, darkwood[1])
    put(img, x0 + 3, y0 + 2, floorwood[0])
    put(img, x0 + 4, y0 + 2, darkwood[0])
    put(img, x0 + 5, y0 + 2, darkwood[1])
    put(img, x0 + 6, y0 + 2, pith)
    put(img, x0 + 7, y0 + 2, out)

    # Row 3: XmPPPPsX (thick fleshy front husk wall)
    put(img, x0, y0 + 3, out)
    put(img, x0 + 1, y0 + 3, mid)
    put(img, x0 + 2, y0 + 3, hi)
    put(img, x0 + 3, y0 + 3, pith)
    put(img, x0 + 4, y0 + 3, pith)
    put(img, x0 + 5, y0 + 3, mid)
    put(img, x0 + 6, y0 + 3, sh)
    put(img, x0 + 7, y0 + 3, out)

    # Row 4: .XmmssX. (submerged rounded husk bottom)
    put(img, x0 + 1, y0 + 4, out)
    put(img, x0 + 2, y0 + 4, mid)
    put(img, x0 + 3, y0 + 4, mid)
    put(img, x0 + 4, y0 + 4, sh)
    put(img, x0 + 5, y0 + 4, sh)
    put(img, x0 + 6, y0 + 4, out)


def draw_walnut_dye_trough():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(202)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]

    # Opaque ground contact shadow under the half-log
    hline(img, 7, 41, 29, ink[0])
    hline(img, 5, 43, 28, darkwood[0])
    hline(img, 10, 38, 29, kuro[0])

    # Half-log outer span per column x=2..45
    for x in range(2, 46):
        if x == 2:
            y_top, y_rim, y_bot = 10, 15, 21
        elif x == 3:
            y_top, y_rim, y_bot = 8, 16, 24
        elif x == 4:
            y_top, y_rim, y_bot = 7, 16, 25
        elif x == 5:
            y_top, y_rim, y_bot = 6, 17, 26
        elif x == 6:
            y_top, y_rim, y_bot = 6, 17, 27
        elif x <= 41:
            # Subtle organic log bark wave along back & bottom
            bump = 0 if (x in (14, 15, 29, 30, 31)) else 0
            y_top = 5 + (1 if x in (7, 40, 41) else bump)
            y_rim = 17
            y_bot = 27 if x not in (18, 19, 20, 21, 34, 35) else 28
        elif x == 42:
            y_top, y_rim, y_bot = 6, 17, 27
        elif x == 43:
            y_top, y_rim, y_bot = 7, 16, 26
        elif x == 44:
            y_top, y_rim, y_bot = 8, 16, 24
        else:
            y_top, y_rim, y_bot = 10, 15, 21

        # Top outer bark outline
        put(img, x, y_top, darkwood[0])

        # Left semi-circular cut end-grain face (x=2..5) showing half-log cross-section
        if x <= 5:
            for y in range(y_top + 1, y_bot):
                if x == 2:
                    put(img, x, y, darkwood[0])
                else:
                    dist = math.hypot((x - 4.5) * 1.4, (y - 14.5) * 0.65)
                    if y >= y_bot - 2:
                        col = darkwood[1]
                    elif int(dist * 2.2) % 2 == 0:
                        col = cedar[5] if y < 16 else cedar[4]
                    else:
                        col = cedar[3] if y < 18 else wood[4]
                    put(img, x, y, col)
            put(img, x, y_bot, darkwood[0])
            continue

        # Right shaded bark end (x=43..45)
        if x >= 43:
            for y in range(y_top + 1, y_bot):
                if x == 45:
                    col = darkwood[0]
                elif y <= y_rim:
                    col = cedar[3] if x == 43 and y < 14 else wood[2]
                else:
                    col = darkwood[2] if y < 21 else darkwood[1]
                put(img, x, y, col)
            put(img, x, y_bot, darkwood[0])
            continue

        # Pale cut flat top surface & rim (y_top+1 .. y_rim)
        for y in range(y_top + 1, y_rim + 1):
            if y == y_rim:
                # Crisp lower bevel of the pale cut rim right above the dark bark
                col = cedar[4] if x < 34 else cedar[3]
            elif y == y_top + 1:
                col = cream[6] if x < 28 else cream[5]
            else:
                grain = (x // 4 + y) % 3
                if x < 16 and grain == 0:
                    col = cream[6]
                elif grain == 1:
                    col = cream[5]
                else:
                    col = cream[4] if x < 37 else cedar[5]
            put(img, x, y, col)

        # Front curved rough-bark face of the half-log (y_rim+1 .. y_bot)
        for y in range(y_rim + 1, y_bot):
            if y == y_rim + 1:
                # Bark edge shadow directly under pale cut rim
                col = wood[1] if (x % 5 != 0) else darkwood[0]
            elif y >= y_bot - 2:
                col = darkwood[1] if (x + y) % 3 != 0 else darkwood[0]
            else:
                # Horizontal rough bark ridges and dark fissures
                fissure = ((x + y * 3) % 7 == 0) or (y in (21, 24) and (x // 3) % 2 == (y % 2))
                if fissure:
                    col = darkwood[1] if y < 23 else darkwood[0]
                elif y <= 20:
                    col = wood[4] if x < 30 else wood[3]
                elif y <= 23:
                    col = wood[3] if x < 26 else darkwood[3]
                else:
                    col = darkwood[2] if x < 28 else darkwood[1]
            put(img, x, y, col)

        put(img, x, y_bot, darkwood[0])

    # Extra bright highlights along the pale cut front & left rim
    hline(img, 7, 24, 16, cream[6])
    hline(img, 34, 39, 16, cream[5])
    vline(img, 6, 8, 15, cream[6])

    # Hollowed dye trough cavity inside the top plane (x=8..39, y=8..15)
    for y in range(8, 16):
        x_left = 9 if y in (8, 15) else 8
        x_right = 38 if y in (8, 15) else 39
        for x in range(x_left, x_right + 1):
            if y == 8:
                # Wet stained inner back wall of hollowed log
                put(img, x, y, wood[2] if x < 30 else darkwood[2])
            elif x == x_left and y <= 12:
                put(img, x, y, cha[2])
            elif x == x_right:
                put(img, x, y, darkwood[0])
            else:
                # Rich dark brown walnut dye pool
                swirl = (x * 3 + y * 5) % 7
                if y == 9:
                    col = darkwood[0] if swirl < 4 else darkwood[1]
                elif y == 15:
                    col = darkwood[1] if x > 22 else cha[1]
                elif swirl == 0 and 11 <= x <= 35:
                    col = floorwood[1]
                elif swirl in (1, 2):
                    col = cha[1]
                elif swirl in (3, 4):
                    col = darkwood[2]
                else:
                    col = darkwood[1]
                put(img, x, y, col)

    # Subtle glossy brown dye surface ripples
    hline(img, 16, 18, 11, cha[2])
    hline(img, 27, 30, 10, floorwood[2])
    hline(img, 10, 13, 14, cha[2])
    hline(img, 35, 37, 14, cha[2])

    # Three oversized split walnut husks steeping in the dark brown dye
    draw_split_husk_in_dye(img, 9, 9, mode="olive")
    draw_split_husk_in_dye(img, 18, 10, mode="warm")
    draw_split_husk_in_dye(img, 30, 9, mode="steeped")

    # Small dark-brown dye stain trickling down the front bark beneath the hooked green husk
    put(img, 28, 18, cha[1])
    put(img, 29, 18, darkwood[1])
    put(img, 29, 19, cha[1])
    put(img, 29, 20, darkwood[1])
    put(img, 29, 21, cha[2])
    put(img, 29, 22, darkwood[1])
    put(img, 29, 23, darkwood[0])

    # One vivid green split walnut husk hooked saddle-style right over the pale cut front rim (x=25..33, y=14..22)
    # Cast shadow on pale rim & bark to the right of the hooked green husk
    put(img, 33, 16, cedar[3])
    put(img, 33, 17, cedar[1])
    put(img, 34, 17, cedar[3])
    vline(img, 33, 18, 21, darkwood[0])
    vline(img, 34, 19, 21, darkwood[1])

    # Back hooked lip dipping into the dye behind the pale rim (y=14..15)
    hline(img, 27, 31, 14, foliage[0])
    put(img, 26, 15, foliage[0])
    put(img, 27, 15, foliage[4])
    put(img, 28, 15, foliage[5])
    put(img, 29, 15, foliage[4])
    put(img, 30, 15, foliage[3])
    put(img, 31, 15, foliage[2])
    put(img, 32, 15, foliage[0])

    # Arching top dome bridging right across the pale cut rim (y=16..17)
    put(img, 25, 16, foliage[0])
    put(img, 26, 16, foliage[5])
    put(img, 27, 16, foliage[6])  # bright top-left highlight
    put(img, 28, 16, foliage[6])
    put(img, 29, 16, foliage[5])
    put(img, 30, 16, foliage[4])
    put(img, 31, 16, foliage[3])
    put(img, 32, 16, foliage[0])

    put(img, 25, 17, foliage[0])
    put(img, 26, 17, foliage[5])
    put(img, 27, 17, foliage[5])
    put(img, 28, 17, foliage[4])
    put(img, 29, 17, foliage[1])  # split cleft notch starting
    put(img, 30, 17, foliage[4])
    put(img, 31, 17, foliage[3])
    put(img, 32, 17, foliage[0])

    # Front overhanging split green husk gripping the rim (y=18..21) showing split cleft & pale pith edge
    put(img, 25, 18, foliage[0])
    put(img, 26, 18, foliage[4])
    put(img, 27, 18, foliage[5])
    put(img, 28, 18, moss[5])     # pale inner split edge
    put(img, 29, 18, foliage[0])  # split cleft revealing hollow hook
    put(img, 30, 18, moss[5])
    put(img, 31, 18, foliage[3])
    put(img, 32, 18, foliage[0])

    put(img, 25, 19, foliage[0])
    put(img, 26, 19, foliage[4])
    put(img, 27, 19, foliage[4])
    put(img, 28, 19, moss[5])
    put(img, 29, 19, darkwood[1])  # inner gripping shadow
    put(img, 30, 19, foliage[4])
    put(img, 31, 19, foliage[2])
    put(img, 32, 19, foliage[0])

    put(img, 26, 20, foliage[0])
    put(img, 27, 20, foliage[3])
    put(img, 28, 20, foliage[4])
    put(img, 29, 20, foliage[2])
    put(img, 30, 20, foliage[2])
    put(img, 31, 20, foliage[0])

    put(img, 27, 21, foliage[0])
    put(img, 28, 21, foliage[1])
    put(img, 29, 21, foliage[0])
    put(img, 30, 21, foliage[0])

    return img


def draw_amber_hexagon(img, x0, y0, shaded=False):
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 8x7 flat-topped bulging amber hexagon
    # Mask spans per dy=0..6: (2..5), (1..6), (0..7), (0..7), (0..7), (1..6), (2..5)
    spans = [(2, 5), (1, 6), (0, 7), (0, 7), (0, 7), (1, 6), (2, 5)]

    c_dark = orange[0]
    c_rim_lt = orange[2] if not shaded else orange[1]
    c_rim_dk = orange[0]
    c_hi2 = orange[5] if not shaded else orange[4]
    c_hi1 = orange[4] if not shaded else orange[3]
    c_mid = orange[3] if not shaded else orange[2]
    c_low = orange[2] if not shaded else orange[1]
    c_deep = orange[1] if not shaded else orange[0]

    for dy, (sx, ex) in enumerate(spans):
        for dx in range(sx, ex + 1):
            is_top = dy == 0
            is_bot = dy == 6
            is_left_edge = dx == sx
            is_right_edge = dx == ex

            if is_top:
                col = c_rim_lt if dx <= 4 else c_deep
            elif is_bot:
                col = c_rim_dk
            elif is_right_edge:
                col = c_rim_dk if dy >= 2 else c_deep
            elif is_left_edge:
                col = c_rim_lt if dy <= 4 else c_deep
            else:
                # Pillowed 3D amber interior dome
                if dy == 1:
                    col = c_hi2 if dx in (2, 3) else (c_hi1 if dx == 4 else c_mid)
                elif dy == 2:
                    if dx in (1, 2):
                        col = c_hi2
                    elif dx in (3, 4):
                        col = c_hi1
                    elif dx == 5:
                        col = c_mid
                    else:
                        col = c_low
                elif dy == 3:
                    if dx == 1:
                        col = c_hi1
                    elif dx in (2, 3):
                        col = c_hi1 if not shaded else c_mid
                    elif dx in (4, 5):
                        col = c_mid
                    else:
                        col = c_low
                elif dy == 4:
                    if dx in (1, 2):
                        col = c_mid
                    elif dx in (3, 4):
                        col = c_low
                    elif dx == 5:
                        col = c_mid  # subtle internal amber refraction
                    else:
                        col = c_deep
                else:  # dy == 5
                    col = c_low if dx in (2, 5) else c_mid
            put(img, x0 + dx, y0 + dy, col)

    # Extra crisp specular pinpoint on top-left dome
    put(img, x0 + 2, y0 + 2, yellow[5] if not shaded else orange[5])

    # 1px cast shadow underneath the bulging amber hexagon onto the yellow flask wall
    for sx in range(x0 + 2, x0 + 6):
        put(img, sx, y0 + 7, yellow[1])


def draw_honeycomb_potion_flask():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    yellow = PAL["yellow"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]

    # Opaque ground contact shadow underneath the flat foot
    hline(img, 7, 24, 30, ink[0])
    hline(img, 9, 22, 30, kuro[0])
    put(img, 5, 28, ink[0])
    put(img, 6, 29, ink[0])
    put(img, 25, 29, ink[0])
    put(img, 26, 28, ink[0])

    # 1. Six-sided top shoulder plane (y=6..14, vertices: (9,6)-(22,6)-(27,10)-(21,14)-(10,14)-(4,10))
    shoulder_bounds = {
        6: (9, 22),
        7: (8, 23),
        8: (6, 25),
        9: (5, 26),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
    }
    front_ridge_y = {}
    for x in range(4, 28):
        if x < 10:
            front_ridge_y[x] = 10 + ((x - 4) * 4) // 6
        elif x <= 21:
            front_ridge_y[x] = 14
        else:
            front_ridge_y[x] = 14 - ((x - 21) * 4) // 6

    # Fill top hexagonal shoulder & front vertical six-sided body (y=6..25)
    for y in range(6, 26):
        if y <= 14:
            xl, xr = shoulder_bounds[y]
        else:
            # Slight 1px taper below shoulder so the bulging amber hexagons & flat foot stand out
            xl, xr = 5, 26

        for x in range(xl, xr + 1):
            # Outer material outline
            if y == 6 or x == xl or x == xr:
                put(img, x, y, yellow[0])
                continue
            if y <= 10 and (x == xl + 1 and y in (8, 9)) and False:
                pass

            ry = front_ridge_y.get(x, 14)
            if y < ry:
                # Top plane of the six-sided flask (clearly visible 3/4 top-down plane)
                if x < 11:
                    col = yellow[5] if (x + y) < 20 else yellow[4]
                elif x <= 20:
                    col = yellow[4]
                else:
                    col = yellow[3] if y < 10 else yellow[3]
                put(img, x, y, col)
            elif y == ry:
                # Crisp 6-sided shoulder bevel highlight separating top plane from front faces
                if x <= 16:
                    col = yellow[5]
                elif x <= 21:
                    col = yellow[4]
                else:
                    col = yellow[3]
                put(img, x, y, col)
            else:
                # Three front vertical facets: left (x<=10), center (11..20), right (x>=21)
                if x < 10:
                    col = yellow[4] if y < 23 else yellow[3]
                elif x == 10:
                    col = yellow[5] if y < 22 else yellow[4]  # front-left vertical facet ridge
                elif x < 21:
                    if y <= 17 and x <= 17:
                        col = yellow[4]
                    elif y >= 24:
                        col = yellow[2]
                    else:
                        col = yellow[3]
                elif x == 21:
                    col = yellow[2]  # front-right vertical facet ridge
                else:
                    col = yellow[2] if (x < 25 and y < 22) else yellow[1]
                put(img, x, y, col)

    # Clean diagonal outer outlines on upper shoulder edges
    for y, (xl, xr) in shoulder_bounds.items():
        put(img, xl, y, yellow[0])
        put(img, xr, y, yellow[0])

    # Waist tuck at y=25 right above the flat foot
    put(img, 5, 25, yellow[0])
    hline(img, 6, 9, 25, yellow[3])
    hline(img, 10, 21, 25, yellow[1])
    hline(img, 22, 25, 25, yellow[1])
    put(img, 26, 25, yellow[0])

    # 2. Wide, crisp six-sided FLAT FOOT (y=26..29, x=4..27)
    # Top step of flat foot flaring out at y=26
    put(img, 4, 26, yellow[0])
    hline(img, 5, 9, 26, yellow[5])
    hline(img, 10, 20, 26, yellow[4])
    hline(img, 21, 26, 26, yellow[2])
    put(img, 27, 26, yellow[0])

    # Vertical pedestal band of flat foot y=27..28
    put(img, 4, 27, yellow[0])
    hline(img, 5, 9, 27, yellow[4])
    put(img, 10, 27, yellow[5])
    hline(img, 11, 20, 27, yellow[3])
    hline(img, 21, 26, 27, yellow[2])
    put(img, 27, 27, yellow[0])

    put(img, 5, 28, yellow[0])
    put(img, 6, 28, yellow[0])
    hline(img, 7, 10, 28, yellow[3])
    hline(img, 11, 20, 28, yellow[2])
    hline(img, 21, 24, 28, yellow[1])
    put(img, 25, 28, yellow[0])
    put(img, 26, 28, yellow[0])

    # Perfectly flat horizontal bottom outline of the foot at y=29
    hline(img, 7, 24, 29, yellow[0])

    # 3. STUBBY NECK rising from the center of the hexagonal top shoulder (x=10..21, y=2..9)
    # Hexagonal collar junction on top shoulder (y=7..9, x=11..20)
    for y in range(6, 9):
        put(img, 11, y, yellow[0])
        put(img, 12, y, yellow[5] if y < 8 else yellow[4])
        put(img, 13, y, yellow[4])
        hline(img, 14, 17, y, yellow[3])
        hline(img, 18, 19, y, yellow[2])
        put(img, 20, y, yellow[0])
    # Hexagonal neck-to-shoulder seam at y=9..10
    put(img, 11, 9, yellow[2])
    hline(img, 12, 19, 10, yellow[2])
    hline(img, 14, 19, 9, yellow[2])
    put(img, 20, 9, yellow[1])

    # Thick six-sided stubby lip & glowing amber-honey mouth (y=2..6, x=10..21)
    hline(img, 12, 19, 2, yellow[0])

    put(img, 10, 3, yellow[0])
    put(img, 11, 3, yellow[5])
    hline(img, 12, 19, 3, orange[1])
    put(img, 20, 3, yellow[3])
    put(img, 21, 3, yellow[0])

    put(img, 10, 4, yellow[0])
    put(img, 11, 4, yellow[5])
    put(img, 12, 4, orange[2])
    put(img, 13, 4, orange[4])  # honey potion liquid glint inside throat
    put(img, 14, 4, orange[3])
    hline(img, 15, 18, 4, orange[2])
    put(img, 19, 4, orange[1])
    put(img, 20, 4, yellow[3])
    put(img, 21, 4, yellow[0])

    put(img, 10, 5, yellow[0])
    put(img, 11, 5, yellow[5])
    hline(img, 12, 16, 5, yellow[5])
    hline(img, 17, 19, 5, yellow[4])
    put(img, 20, 5, yellow[2])
    put(img, 21, 5, yellow[0])

    put(img, 11, 6, yellow[0])
    hline(img, 12, 15, 6, yellow[3])
    hline(img, 16, 19, 6, yellow[2])
    put(img, 20, 6, yellow[0])

    # 4. THREE LARGE AMBER HEXAGONS bulging from the front of the squat yellow flask
    # Upper-left hexagon (x=4..11, y=14..20 — bulges 1px proud of left x=5 flask wall)
    draw_amber_hexagon(img, 4, 14, shaded=False)
    # Upper-right hexagon (x=20..27, y=14..20 — bulges 1px proud of right x=26 flask wall)
    draw_amber_hexagon(img, 20, 14, shaded=True)
    # Lower-center hexagon (x=12..19, y=18..24 — nestled in honeycomb triad, separated by 2px yellow glass ribs)
    draw_amber_hexagon(img, 12, 18, shaded=False)

    # Bright honeycomb rib highlights between the three bulging amber hexagons
    put(img, 12, 17, yellow[5])
    put(img, 13, 17, yellow[5])
    put(img, 11, 19, yellow[4])
    put(img, 10, 20, yellow[4])
    put(img, 19, 18, yellow[3])
    put(img, 20, 19, yellow[2])

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")

    pixels = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-poppy-seed-bin", (32, 16), draw_poppy_seed_bin()),
        ("fa-walnut-dye-trough", (48, 32), draw_walnut_dye_trough()),
        ("fa-honeycomb-potion-flask", (32, 32), draw_honeycomb_potion_flask()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(img, ew, eh, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()