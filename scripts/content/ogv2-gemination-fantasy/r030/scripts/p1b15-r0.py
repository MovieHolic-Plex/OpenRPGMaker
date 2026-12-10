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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=color)


def draw_crown_biscuit(img: Image.Image, bx: int, top_y: int, right_shaded: bool = False) -> None:
    yel = PAL["yellow"]
    org = PAL["orange"]
    out = yel[0]
    hi = yel[4] if right_shaded else yel[5]
    mid = yel[3] if right_shaded else yel[4]
    low = yel[2] if right_shaded else yel[3]
    bak = org[2] if right_shaded else org[3]

    # Three blunt crown point caps
    for dx in (1, 3, 5):
        px(img, bx + dx, top_y, out)

    # Row 1: distinct blunt golden crown prongs
    y1 = top_y + 1
    px(img, bx + 0, y1, out)
    px(img, bx + 1, y1, hi)
    px(img, bx + 2, y1, out)
    px(img, bx + 3, y1, hi)
    px(img, bx + 4, y1, out)
    px(img, bx + 5, y1, mid)
    px(img, bx + 6, y1, out)

    # Row 2: prongs joining into upper crown band
    y2 = top_y + 2
    px(img, bx + 0, y2, out)
    px(img, bx + 1, y2, mid)
    px(img, bx + 2, y2, low)
    px(img, bx + 3, y2, hi)
    px(img, bx + 4, y2, low)
    px(img, bx + 5, y2, low)
    px(img, bx + 6, y2, out)

    # Row 3: stamped biscuit crown band with jewel-dimples
    y3 = top_y + 3
    px(img, bx + 0, y3, out)
    px(img, bx + 1, y3, mid)
    px(img, bx + 2, y3, bak)
    px(img, bx + 3, y3, mid)
    px(img, bx + 4, y3, bak)
    px(img, bx + 5, y3, low)
    px(img, bx + 6, y3, out)

    # Rows 4..6: stacked biscuit thickness tucked inside the open tin
    for y in range(top_y + 4, 7):
        px(img, bx + 0, y, out)
        px(img, bx + 1, y, low)
        px(img, bx + 2, y, mid if y == top_y + 4 else bak)
        px(img, bx + 3, y, low)
        px(img, bx + 4, y, bak)
        px(img, bx + 5, y, org[2])
        px(img, bx + 6, y, out)


def build_tavern_biscuit_stamp() -> Image.Image:
    # 32x16: Open shallow red tin with three stacked crown-shaped biscuits
    # (blunt gold points above rim) and matching red lid propped in front.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    red = PAL["red"]
    maple = PAL["maple"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    shd = PAL["asphalt"]

    # Opaque floor contact shadow beneath tin and propped lid
    hline(img, 3, 14, 14, shd[0])
    px(img, 2, 14, shd[1])
    hline(img, 16, 28, 15, shd[0])
    px(img, 15, 15, shd[1])
    px(img, 29, 15, shd[1])
    px(img, 29, 14, shd[0])
    px(img, 30, 14, shd[1])

    # Open tin silhouette & dark interior cavity (x=1..25, y=4..13)
    hline(img, 3, 23, 4, red[0])
    px(img, 2, 5, red[0])
    px(img, 24, 5, red[0])
    vline(img, 1, 6, 12, red[0])
    vline(img, 25, 6, 12, red[0])
    hline(img, 2, 24, 13, red[0])

    # Dark inner tin cavity & back inner rim
    rect(img, 3, 5, 23, 7, maple[0])
    hline(img, 3, 14, 5, maple[2])
    hline(img, 15, 23, 5, maple[1])

    # Side rims of 3/4 top opening
    px(img, 2, 6, red[5])
    px(img, 2, 7, red[4])
    px(img, 3, 5, red[4])
    px(img, 24, 6, red[3])
    px(img, 24, 7, red[2])
    px(img, 23, 5, red[2])

    # Lower stacked biscuit edge peeking inside right cavity
    px(img, 22, 5, yel[3])
    px(img, 23, 5, org[2])
    px(img, 22, 6, org[3])
    px(img, 23, 6, org[1])

    # Three crown-shaped biscuits stacked inside with blunt gold points above rim
    draw_crown_biscuit(img, 3, 1, right_shaded=False)
    draw_crown_biscuit(img, 16, 1, right_shaded=True)
    draw_crown_biscuit(img, 9, 0, right_shaded=False)

    # Rolled front rim of open tin (y=7..8) overlapping biscuit bases
    hline(img, 2, 10, 7, red[5])
    hline(img, 11, 18, 7, red[4])
    hline(img, 19, 24, 7, red[3])
    hline(img, 2, 14, 8, red[1])
    hline(img, 15, 24, 8, red[0])

    # Shallow front vertical wall of red tin (y=9..12)
    for y in range(9, 13):
        px(img, 2, y, red[3] if y < 12 else red[2])
        px(img, 3, y, red[4] if y < 12 else red[3])
        px(img, 4, y, red[4] if y < 12 else red[3])
        for x in range(5, 12):
            c = red[3] if y < 12 else red[2]
            if y == 9 and x <= 8:
                c = red[4]
            px(img, x, y, c)
        for x in range(12, 15):
            px(img, x, y, red[2] if y < 12 else red[1])
        # Cast shadow from propped lid on tin front
        px(img, 14, y, red[1] if y == 9 else red[0])

    # Gold decorative pinstripe on shallow tin front
    px(img, 2, 11, yel[2])
    hline(img, 3, 5, 11, yel[5])
    hline(img, 6, 10, 11, yel[4])
    hline(img, 11, 13, 11, yel[3])
    px(img, 14, 11, yel[1])

    # Matching red lid propped at a lean in front (x=15..28, y=7..14)
    hline(img, 16, 27, 7, red[0])
    hline(img, 16, 27, 14, red[0])
    vline(img, 15, 8, 13, red[0])
    vline(img, 28, 8, 13, red[0])

    # Top thickness lip of propped lid catching top-left light
    hline(img, 16, 21, 8, red[5])
    hline(img, 22, 27, 8, red[4])

    # Front face of propped lid with flanged border
    for y in range(9, 14):
        for x in range(16, 28):
            if x == 16:
                c = red[4] if y < 13 else red[3]
            elif x == 27 or y == 13:
                c = red[1] if x >= 24 else red[2]
            elif y == 9:
                c = red[2]
            else:
                c = red[3] if x <= 21 else red[2]
            px(img, x, y, c)

    # Matching stamped gold crown emblem on center of propped lid
    px(img, 19, 10, yel[5])
    px(img, 21, 10, yel[5])
    px(img, 23, 10, yel[4])
    hline(img, 19, 21, 11, yel[4])
    hline(img, 22, 23, 11, yel[3])
    hline(img, 19, 23, 12, yel[1])

    return img


def build_mug_shaped_tip_box() -> Image.Image:
    # 32x32: Knee-high oak tankard tip box with square loop handle,
    # dark coin slot in cream foam-shaped lid, and two brass hoops.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    ink = PAL["ink"]
    shd = PAL["asphalt"]

    # Opaque floor contact shadow under curved barrel base and handle overhang
    hline(img, 6, 20, 30, shd[0])
    px(img, 5, 30, shd[1])
    px(img, 21, 30, shd[1])
    hline(img, 4, 5, 29, shd[0])
    hline(img, 20, 23, 29, shd[0])
    hline(img, 24, 27, 29, shd[1])
    px(img, 22, 28, shd[0])
    px(img, 23, 28, shd[1])

    # Square loop oak handle on right side (x=22..29, y=12..25)
    # Top horizontal strut (shows 3/4 top plane + front plane)
    hline(img, 22, 28, 12, wood[0])
    hline(img, 22, 28, 13, wood[5])
    px(img, 27, 13, wood[4])
    px(img, 28, 13, wood[3])
    hline(img, 22, 28, 14, wood[3])
    hline(img, 23, 26, 15, wood[0])

    # Outer vertical post of square loop
    vline(img, 29, 13, 24, wood[0])
    vline(img, 26, 15, 22, wood[0])
    for y in range(14, 24):
        px(img, 27, y, wood[3] if y < 20 else wood[2])
        px(img, 28, y, wood[2] if y < 19 else wood[1])

    # Bottom horizontal strut (shows 3/4 upward-facing inner ledge + front face)
    hline(img, 23, 26, 22, wood[0])
    hline(img, 22, 27, 23, wood[4])
    px(img, 27, 23, wood[3])
    hline(img, 22, 28, 24, wood[2])
    px(img, 28, 24, wood[1])
    hline(img, 22, 28, 25, wood[0])

    # Cylindrical oak tankard body (x=3..22, y=10..29)
    def base_y_for_x(x: int) -> int:
        if x in (3, 22):
            return 26
        if x in (4, 5, 20, 21):
            return 27
        if x in (6, 7, 8, 17, 18, 19):
            return 28
        return 29

    for x in range(3, 23):
        by = base_y_for_x(x)
        if x in (3, 22):
            vline(img, x, 10, by, wood[0])
            continue
        px(img, x, by, wood[0])
        for y in range(10, by):
            # Vertical oak staves with top-left cylindrical shading
            if x == 4:
                c = wood[4] if y < 23 else wood[3]
            elif x in (5, 6):
                c = wood[6] if (x == 5 and y < 22) else wood[5]
            elif x == 7:
                c = wood[2]  # stave seam
            elif x in (8, 9, 10):
                c = wood[6] if (x == 8 and y < 19) else (wood[5] if y < 25 else wood[4])
            elif x == 11:
                c = wood[2]  # stave seam
            elif x in (12, 13, 14):
                c = wood[5] if (x == 12 and y < 21) else (wood[4] if y < 26 else wood[3])
            elif x == 15:
                c = wood[1]  # stave seam
            elif x in (16, 17, 18):
                c = wood[3] if y < 24 else wood[2]
            elif x == 19:
                c = wood[1]  # stave seam
            else:
                c = wood[2] if (x == 20 and y < 21) else wood[1]

            # Subtle wood grain knots/streaks
            if (x == 9 and y in (19, 20)) or (x == 13 and y in (13, 26)):
                c = wood[4] if x == 9 else wood[3]
            if y == by - 1 and c not in (wood[0], wood[1]):
                c = wood[2] if x >= 14 else wood[3]
            px(img, x, y, c)

    # Two curved 3/4 brass hoops across the tankard front
    for hoop_base in (15, 22):
        for x in range(3, 23):
            curve = 1 if 7 <= x <= 18 else 0
            hy = hoop_base + curve
            if x in (3, 22):
                vline(img, x, hy - 1, hy + 2, yel[0])
                continue
            # Top & bottom metallic edge outlines + cast shadow on wood
            px(img, x, hy - 1, yel[0] if x >= 15 else yel[1])
            px(img, x, hy + 2, yel[0])
            if hy + 3 < base_y_for_x(x):
                px(img, x, hy + 3, wood[1] if x < 16 else wood[0])

            # 2px metallic brass band shaded left-to-right
            if x in (4, 5):
                top_c, bot_c = yel[4], yel[3]
            elif 6 <= x <= 9:
                top_c, bot_c = yel[5], yel[4]
            elif 10 <= x <= 14:
                top_c, bot_c = yel[4], yel[3]
            elif 15 <= x <= 18:
                top_c, bot_c = yel[3], yel[2]
            else:
                top_c, bot_c = yel[2], yel[1]
            px(img, x, hy, top_c)
            px(img, x, hy + 1, bot_c)

            # Brass rivets along each hoop
            if x in (6, 13, 19):
                px(img, x, hy, yel[5] if x < 19 else yel[3])
                px(img, x, hy + 1, yel[1] if x == 19 else yel[2])

    # Cream foam-shaped lid (x=2..23, y=2..13) with scalloped overhanging lobes
    top_edge = {
        2: 6, 3: 4, 4: 4, 5: 3, 6: 3, 7: 3,
        8: 2, 9: 2, 10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2,
        17: 3, 18: 3, 19: 3, 20: 4, 21: 4, 22: 5, 23: 6,
    }
    bot_edge = {
        2: 10, 3: 11, 4: 12, 5: 12, 6: 11,
        7: 12, 8: 13, 9: 13, 10: 13, 11: 12,
        12: 11, 13: 12, 14: 12, 15: 12, 16: 12, 17: 11,
        18: 12, 19: 12, 20: 12, 21: 11, 22: 11, 23: 10,
    }

    # Cast shadow from foam overhang onto upper oak staves
    for x in range(4, 22):
        sy = bot_edge[x] + 1
        px(img, x, sy, wood[1] if x < 15 else wood[0])

    for x in range(2, 24):
        ty = top_edge[x]
        by = bot_edge[x]
        if x in (2, 23):
            vline(img, x, ty, by, crm[0])
            continue
        px(img, x, ty, crm[0])
        px(img, x, by, crm[0])
        for y in range(ty + 1, by):
            # Top plane of foam lid (y <= 9) vs front scalloped overhang (y >= 10)
            if y <= 4 and x <= 14:
                c = crm[6]
            elif y <= 8:
                if x <= 9:
                    c = crm[6] if y <= 6 else crm[5]
                elif x <= 16:
                    c = crm[5]
                elif x <= 19:
                    c = crm[4]
                else:
                    c = crm[3]
            else:
                # Rounded puffy shading on overhanging foam lobes
                if y == by - 1:
                    c = crm[2] if x <= 15 else crm[1]
                elif x in (6, 12, 17):
                    c = crm[3] if x <= 12 else crm[2]  # dimple crease between lobes
                elif x <= 11:
                    c = crm[5]
                elif x <= 17:
                    c = crm[4]
                else:
                    c = crm[3] if y == 9 else crm[2]
            px(img, x, y, c)

    # Extra foam puff highlights on front lobes
    px(img, 4, 10, crm[6])
    px(img, 8, 10, crm[6])
    px(img, 9, 10, crm[6])
    px(img, 14, 10, crm[5])

    # Unmistakable dark coin slot carved into center of cream foam lid (x=8..17, y=5..8)
    hline(img, 9, 16, 5, crm[1])
    px(img, 8, 6, crm[0])
    px(img, 17, 6, crm[0])
    px(img, 8, 7, crm[1])
    px(img, 17, 7, crm[0])
    rect(img, 9, 6, 16, 7, ink[0])
    # Bright lower lip catch-light on front inner edge of coin slot
    hline(img, 9, 15, 8, crm[6])
    px(img, 16, 8, crm[5])

    return img


def draw_upright_pasty(img: Image.Image, bx: int, top_y: int, shade_shift: int = 0) -> None:
    yel = PAL["yellow"]
    org = PAL["orange"]

    O = yel[0]
    H = yel[5] if shade_shift == 0 else yel[4]
    G = yel[4] if shade_shift == 0 else yel[3]
    M = yel[3] if shade_shift == 0 else yel[2]
    B = org[3] if shade_shift == 0 else org[2]
    D = org[2] if shade_shift == 0 else org[1]
    S = org[1]
    N = None

    # 9px-wide upright half-moon pasty with scalloped crimped golden crust arch
    grid = [
        [N, N, O, O, N, O, O, N, N],
        [N, O, H, H, O, G, G, O, N],
        [O, H, G, D, G, M, D, G, O],
        [O, G, D, H, H, G, B, D, O],
        [O, H, G, H, G, S, B, G, O],
        [O, D, B, G, B, B, S, D, O],
        [O, M, B, G, B, B, D, D, O],
        [O, D, B, B, B, D, D, D, O],
        [O, B, B, D, D, D, D, D, O],
        [N, O, D, D, D, D, D, O, N],
    ]

    for ry, row in enumerate(grid):
        for rx, col in enumerate(row):
            if col is not None:
                px(img, bx + rx, top_y + ry, col)


def build_open_pasty_hamper() -> Image.Image:
    # 32x32: Shallow rectangular wicker hamper holding three upright half-moon
    # pasties (scalloped golden crusts above rim) and red linen corner folded down front.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    red = PAL["red"]
    aka = PAL["aka"]
    shd = PAL["asphalt"]

    # Opaque floor contact shadow beneath shallow hamper
    hline(img, 4, 27, 29, shd[0])
    px(img, 3, 29, shd[1])
    px(img, 28, 29, shd[1])
    px(img, 29, 29, shd[1])
    px(img, 29, 28, shd[0])
    px(img, 30, 28, shd[1])

    # Back braided rim (y=10) & red linen interior lining (x=3..27, y=11..16)
    hline(img, 3, 27, 10, cha[0])
    rect(img, 3, 11, 27, 16, red[2])
    hline(img, 3, 27, 11, red[1])
    # Soft red linen folds at left & right interior edges
    rect(img, 4, 11, 6, 15, red[3])
    rect(img, 24, 11, 26, 15, red[1])

    # Three upright half-moon pasties with scalloped golden crusts above the back rim (y=10)
    draw_upright_pasty(img, 3, 5, shade_shift=0)
    draw_upright_pasty(img, 19, 5, shade_shift=1)
    draw_upright_pasty(img, 11, 4, shade_shift=0)

    # Bunched red linen folds cradling the front of the pasties inside the open top plane
    for x in range(4, 27):
        c14 = red[4] if x % 5 in (1, 2) else (red[3] if x < 18 else red[2])
        c15 = red[3] if x < 16 else red[2]
        if (x + 1) % 4 == 0:
            c15 = red[1]
        px(img, x, 14, c14)
        px(img, x, 15, c15)

    # Left and right 3/4 side rims of the rectangular wicker hamper (y=11..17)
    vline(img, 2, 11, 17, cha[0])
    vline(img, 28, 11, 17, cha[0])
    for y in range(11, 17):
        px(img, 3, y, cha[6] if y % 2 == 1 else cha[5])
        px(img, 27, y, cha[4] if y % 2 == 1 else cha[3])

    # Front braided wicker rim collar (x=2..28, y=16..18)
    hline(img, 3, 27, 16, cha[1])
    px(img, 2, 16, cha[0])
    px(img, 28, 16, cha[0])
    for x in range(3, 28):
        if x < 14:
            braid_top = cha[6] if x % 2 == 0 else cha[5]
            braid_bot = cha[4] if x % 2 == 0 else cha[3]
        elif x < 22:
            braid_top = cha[5] if x % 2 == 0 else cha[4]
            braid_bot = cha[3] if x % 2 == 0 else cha[2]
        else:
            braid_top = cha[4] if x % 2 == 0 else cha[3]
            braid_bot = cha[2] if x % 2 == 0 else cha[1]
        px(img, x, 17, braid_top)
        px(img, x, 18, braid_bot)
    vline(img, 2, 17, 27, cha[0])
    vline(img, 28, 17, 27, cha[0])

    # Shallow rectangular woven wicker front face (x=2..28, y=19..28)
    hline(img, 3, 27, 28, cha[0])
    px(img, 2, 27, cha[0])
    px(img, 28, 27, cha[0])

    for y in range(19, 28):
        for x in range(3, 28):
            if y == 19:
                # Undercut shadow beneath rolled front rim
                c = cha[2] if x < 14 else cha[1]
            elif y == 27:
                # Braided bottom base trim
                if x < 15:
                    c = cha[4] if x % 2 == 0 else cha[3]
                else:
                    c = cha[3] if x % 2 == 0 else cha[2]
            else:
                # Basketweave splint texture shaded top-left to bottom-right
                phase = ((x + (y % 2) * 2) % 4)
                is_gap = (phase == 0)
                is_hi = (phase == 1)
                if x < 13:
                    c = cha[2] if is_gap else (cha[5] if is_hi else cha[4])
                elif x < 21:
                    c = cha[2] if is_gap else (cha[4] if is_hi else cha[3])
                else:
                    c = cha[1] if is_gap else (cha[3] if is_hi else cha[2])
            px(img, x, y, c)

    # Small braided wicker side handles on left (x=1) and right (x=29)
    px(img, 1, 20, cha[0])
    px(img, 1, 21, cha[5])
    px(img, 1, 22, cha[4])
    px(img, 1, 23, cha[0])
    vline(img, 0, 21, 22, cha[0])

    px(img, 29, 20, cha[0])
    px(img, 29, 21, cha[3])
    px(img, 29, 22, cha[2])
    px(img, 29, 23, cha[0])
    vline(img, 30, 21, 22, cha[0])

    # Corner of red linen folded over the front rim and draping down to a point (x=15..25, y=15..25)
    linen_spans = {
        15: (15, 25),
        16: (15, 25),
        17: (15, 25),
        18: (15, 25),
        19: (16, 24),
        20: (16, 24),
        21: (17, 23),
        22: (18, 22),
        23: (19, 21),
        24: (20, 20),
    }

    # Cast shadow on wicker right/below the hanging cloth flap
    for y, (lx, rx) in linen_spans.items():
        if y >= 18:
            if rx + 1 <= 27:
                px(img, rx + 1, y, cha[1] if y < 22 else cha[0])
            if y + 1 <= 26 and rx <= 27:
                px(img, rx, y + 1, cha[0])
    px(img, 20, 25, cha[0])
    px(img, 21, 25, cha[1])

    # Draw folded red linen cloth corner
    for y, (lx, rx) in linen_spans.items():
        if y == 24:
            # Pointed tip outline
            px(img, lx, y, red[0])
            continue
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                c = red[0]
            elif y in (15, 16):
                # Rollover lift from hamper interior onto rim
                c = red[4] if x <= 20 else red[3]
            elif y == 17:
                # Top-facing crest crossing the front rim (brightest highlight)
                c = red[5] if x <= 21 else red[4]
            else:
                # Hanging triangular corner with soft diagonal fabric pleat & woven linen hem
                if x == lx + 1:
                    c = aka[6] if (y % 2 == 0) else red[5]
                elif x == rx - 1:
                    c = aka[5] if (y % 2 == 0) else red[2]
                elif x - y == -2:
                    c = red[2]  # subtle diagonal fold shadow
                elif x <= 20:
                    c = red[4] if y <= 20 else red[3]
                else:
                    c = red[3] if y <= 19 else red[2]
            px(img, x, y, c)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-biscuit-stamp", (32, 16), build_tavern_biscuit_stamp()),
        ("fa-mug-shaped-tip-box", (32, 32), build_mug_shaped_tip_box()),
        ("fa-open-pasty-hamper", (32, 32), build_open_pasty_hamper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()