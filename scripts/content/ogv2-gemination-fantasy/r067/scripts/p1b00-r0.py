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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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


def rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill: tuple[int, int, int, int] | None = None,
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def draw_loaf(img: Image.Image, cx_left: int, cy_top: int, width: int, height: int) -> None:
    """Draws a plump, golden-crust RPG loaf in 3/4 top-down view with baker slashes."""
    org = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    flw = PAL["floorwood"]

    x0, y0 = cx_left, cy_top
    x1, y1 = x0 + width - 1, y0 + height - 1
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = width / 2.0
    ry = height / 2.0

    inside = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.02:
                inside.add((x, y))

    for (x, y) in inside:
        is_edge = any((x + nx, y + ny) not in inside for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_edge:
            px(img, x, y, flw[0] if y >= cy + 1 else org[0])
        else:
            u = (x - x0) / max(1.0, width - 1.0)
            v = (y - y0) / max(1.0, height - 1.0)
            if v > 0.72:
                col = org[1] if u > 0.55 else org[2]
            elif v > 0.45:
                col = org[2] if u > 0.68 else org[3]
            else:
                if u < 0.45 and v < 0.34:
                    col = yel[4]
                elif u < 0.68:
                    col = org[4]
                else:
                    col = org[3]
            px(img, x, y, col)

    # Diagonal baker score slashes across top plane
    num_slashes = 2 if width <= 12 else 3
    start_x = x0 + 2 if width <= 12 else x0 + 3
    step_x = 3
    sy = y0 + 2
    for s in range(num_slashes):
        sx = start_x + s * step_x
        if (sx, sy) in inside:
            px(img, sx, sy, yel[5] if s == 0 else crm[5])
        if (sx + 1, sy + 1) in inside:
            px(img, sx + 1, sy + 1, crm[4])
        if height >= 9 and (sx + 2, sy + 2) in inside:
            px(img, sx + 2, sy + 2, org[5])


def draw_brass_buckle(img: Image.Image, bx: int, by: int) -> None:
    """Draws a crisp 5x5 brass buckle on a front strap."""
    yel = PAL["yellow"]
    flw = PAL["floorwood"]

    # Subtle drop shadow underneath buckle
    hline(img, bx, bx + 4, by + 5, flw[0])
    px(img, bx + 4, by + 5, yel[0])

    # Top bar
    px(img, bx, by, yel[5])
    hline(img, bx + 1, bx + 3, by, yel[4])
    px(img, bx + 4, by, yel[2])

    # Left & right vertical bars
    vline(img, bx, by + 1, by + 3, yel[4])
    vline(img, bx + 4, by + 1, by + 3, yel[2])
    px(img, bx + 4, by + 3, yel[1])

    # Bottom bar
    px(img, bx, by + 4, yel[3])
    hline(img, bx + 1, bx + 3, by + 4, yel[3])
    px(img, bx + 3, by + 4, yel[2])
    px(img, bx + 4, by + 4, yel[0])

    # Dark leather interior + gleaming brass prong
    rect(img, bx + 1, by + 1, bx + 3, by + 3, fill=flw[0])
    px(img, bx + 1, by + 1, flw[1])
    px(img, bx + 2, by + 2, yel[5])
    px(img, bx + 2, by + 3, yel[3])


def draw_pouch(img: Image.Image, x_left: int, is_left: bool) -> None:
    """Draws one broad open chestnut leather saddlebag pouch with front flap and brass buckle."""
    flw = PAL["floorwood"]
    cha = PAL["cha"]
    dkw = PAL["darkwood"]
    crm = PAL["cream"]
    kin = PAL["kinari"]

    # Base coordinates: 17px core width (x_left .. x_left+16), outer belly bulge by 1px
    x0 = x_left
    x1 = x_left + 16

    # Determine per-row spans for plump organic leather silhouette (y=7..28)
    spans: dict[int, tuple[int, int]] = {}
    spans[7] = (x0 + 3, x1 - 3)
    spans[8] = (x0 + 1, x1 - 1)
    for y in range(9, 27):
        if 17 <= y <= 25:
            if is_left:
                spans[y] = (x0 - 1, x1)
            else:
                spans[y] = (x0, x1 + 1)
        else:
            spans[y] = (x0, x1)
    spans[27] = (x0 + 1, x1 - 1)
    spans[28] = (x0 + 3, x1 - 3)

    # Fill leather body with 3/4 cylindrical shading (light from top-left)
    for y, (lx, rx) in spans.items():
        for x in range(lx, rx + 1):
            is_border = (
                y in (7, 28)
                or x in (lx, rx)
                or (y - 1 in spans and (x < spans[y - 1][0] or x > spans[y - 1][1]))
                or (y + 1 in spans and (x < spans[y + 1][0] or x > spans[y + 1][1]))
            )
            if is_border:
                px(img, x, y, flw[0])
            else:
                u = (x - lx) / max(1.0, rx - lx)
                if not is_left:
                    u += 0.12  # Right pouch receives slightly deeper right-side global shade
                if y >= 26:
                    col = flw[1] if u > 0.45 else flw[2]
                elif u < 0.25:
                    col = flw[4] if y < 23 else flw[3]
                elif u < 0.62:
                    col = flw[3]
                elif u < 0.84:
                    col = flw[2]
                else:
                    col = flw[1]
                px(img, x, y, col)

    # Subtle side leather stitching along lower belly
    for sy in (18, 20, 22, 24):
        px(img, x0 + 1, sy, cha[6] if is_left else flw[4])
        px(img, x1 - 1, sy, flw[1])

    # Top open mouth rim (back collar + deep dark interior cavity, y=8..14 -> ~36% top plane)
    hline(img, x0 + 3, x1 - 3, 8, flw[5] if is_left else flw[4])
    hline(img, x0 + 10, x1 - 2, 8, flw[3])
    px(img, x0 + 2, 9, flw[4])
    px(img, x1 - 2, 9, flw[2])

    # Open dark interior cavity (x0+2 .. x1-2, y=9..13)
    for y in range(9, 14):
        ix0 = x0 + 3 if y in (9, 13) else x0 + 2
        ix1 = x1 - 3 if y in (9, 13) else x1 - 2
        for x in range(ix0, ix1 + 1):
            if y == 9:
                col = dkw[2] if x > (x0 + x1) // 2 else dkw[1]
            elif x >= ix1 - 1:
                col = dkw[2]
            elif y >= 12:
                col = dkw[0]
            else:
                col = dkw[0] if x < (x0 + x1) // 2 + 2 else dkw[1]
            px(img, x, y, col)

    # Contents inside open mouth
    if is_left:
        # Crusty loaf rising proudly above the left pouch rim (y=3..13)
        draw_loaf(img, x0 + 3, 3, 11, 10)
    else:
        # Tucked linen pantry sack nestled inside right open cavity (below rim so pouch stays clearly open)
        hline(img, x0 + 5, x0 + 10, 10, crm[3])
        hline(img, x0 + 4, x0 + 11, 11, crm[4])
        px(img, x0 + 5, 11, crm[5])
        hline(img, x0 + 9, x0 + 11, 11, kin[2])
        hline(img, x0 + 4, x0 + 11, 12, crm[2])
        px(img, x0 + 7, 11, kin[1])

    # Front rolled leather rim overlapping bottom of cavity/loaf (y=10..15)
    for y in (10, 11, 12):
        px(img, x0 + 1, y, flw[4])
        px(img, x1 - 1, y, flw[2])
    hline(img, x0 + 2, x1 - 2, 13, flw[0])
    px(img, x0 + 2, 13, flw[2])
    px(img, x1 - 2, 13, flw[1])
    hline(img, x0 + 2, x0 + 10, 14, flw[5] if is_left else flw[4])
    hline(img, x0 + 11, x1 - 2, 14, flw[3])
    px(img, x0 + 1, 13, flw[4])
    px(img, x1 - 1, 13, flw[2])

    # Front leather flap hanging below the open collar (y=15..21)
    hline(img, x0 + 2, x1 - 2, 15, flw[1])
    for y in range(16, 21):
        fx0 = x0 + 2 if y < 20 else x0 + 3
        fx1 = x1 - 2 if y < 20 else x1 - 3
        px(img, fx0, y, flw[0])
        px(img, fx1, y, flw[0])
        for x in range(fx0 + 1, fx1):
            u = (x - fx0) / max(1.0, fx1 - fx0)
            if y == 16:
                col = cha[6] if (u < 0.6 and is_left) else cha[5]
            elif u < 0.55:
                col = flw[4] if is_left else cha[5]
            elif u < 0.82:
                col = flw[3]
            else:
                col = flw[2]
            px(img, x, y, col)
    # Flap bottom outline and cast shadow on belly
    hline(img, x0 + 3, x1 - 3, 21, flw[0])
    hline(img, x0 + 4, x1 - 4, 22, dkw[1])

    # Vertical billet strap on front face (x_mid-1 .. x_mid+1, y=16..26)
    xm = x0 + 8
    for y in range(16, 27):
        px(img, xm - 1, y, flw[0])
        px(img, xm, y, flw[3] if y < 25 else flw[2])
        px(img, xm + 1, y, flw[0])
    px(img, xm, 26, flw[0])

    # Brass buckle centered on front flap/strap
    draw_brass_buckle(img, xm - 2, 19)


def build_saddlebag_pantry() -> Image.Image:
    """fa-saddlebag-pantry: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    asp = PAL["asphalt"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    flw = PAL["floorwood"]
    yel = PAL["yellow"]
    stl = PAL["steel"]

    # 1. Soft opaque contact shadows under left pouch, low packing block, and right pouch
    hline(img, 4, 16, 30, asp[1])
    hline(img, 3, 18, 29, asp[0])
    hline(img, 18, 29, 28, asp[0])
    hline(img, 19, 28, 29, asp[1])
    hline(img, 29, 44, 29, asp[0])
    hline(img, 31, 43, 30, asp[1])

    # 2. Center low wooden packing block (x=18..29, y=11..27)
    # Top plane of packing block (y=11..17)
    hline(img, 18, 29, 11, wod[0])
    for y in range(12, 18):
        px(img, 18, y, wod[0])
        px(img, 29, y, wod[0])
        for x in range(19, 29):
            if y == 17:
                col = ced[5] if x < 25 else ced[4]
            elif x < 24:
                col = ced[4]
            else:
                col = ced[3]
            px(img, x, y, col)

    # Leather saddle-bridge strap connecting the two pouches across the packing block top (y=13..15)
    hline(img, 18, 29, 13, flw[0])
    for x in range(19, 29):
        px(img, x, 14, flw[4] if x < 25 else flw[3])
    hline(img, 18, 29, 15, flw[1])
    px(img, 20, 14, yel[4])
    px(img, 27, 14, yel[3])

    # Front face of low packing block (y=18..27)
    hline(img, 18, 29, 18, wod[1])
    for y in range(19, 27):
        px(img, 18, y, wod[0])
        px(img, 29, y, wod[0])
        for x in range(19, 29):
            if y == 22:
                col = wod[1]
            elif y == 23:
                col = ced[4] if x < 24 else ced[3]
            elif x < 23:
                col = ced[3] if y < 25 else wod[4]
            elif x < 27:
                col = wod[4] if y < 25 else wod[3]
            else:
                col = wod[2]
            px(img, x, y, col)
    # Timber grain & iron corner pins on packing block
    px(img, 21, 20, wod[3])
    px(img, 22, 20, wod[3])
    px(img, 25, 25, wod[2])
    px(img, 20, 19, stl[3])
    px(img, 27, 19, stl[2])
    px(img, 20, 25, stl[2])
    px(img, 27, 25, stl[1])
    hline(img, 18, 29, 27, wod[0])

    # 3. Left & right broad open chestnut leather pouches
    draw_pouch(img, 2, is_left=True)
    draw_pouch(img, 29, is_left=False)

    return img


def build_birch_bark_bassinet() -> Image.Image:
    """fa-birch-bark-bassinet: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asp = PAL["asphalt"]
    wht = PAL["white"]
    kin = PAL["kinari"]
    crm = PAL["cream"]
    ced = PAL["cedar"]
    wod = PAL["wood"]
    blu = PAL["blue"]
    cha = PAL["cha"]
    yel = PAL["yellow"]

    # 1. Soft ground contact shadow beneath flat heel
    hline(img, 7, 24, 30, asp[1])
    hline(img, 5, 26, 29, asp[0])
    px(img, 5, 29, asp[1])
    px(img, 26, 29, asp[1])
    hline(img, 6, 25, 28, asp[0])

    # 2. Deep white birch-bark carrier body tapering gently to a flat heel (y=9..28)
    row_bounds: dict[int, tuple[int, int]] = {}
    for y in range(9, 28):
        t = (y - 9) / 18.0
        hw = 12.6 - 2.8 * (t ** 1.25)
        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        row_bounds[y] = (xl, xr)
    row_bounds[28] = (7, 24)  # Dead-flat resting heel bottom

    for y in range(9, 26):
        xl, xr = row_bounds[y]
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                px(img, x, y, wht[0])
            else:
                u = (x - xl) / max(1.0, xr - xl)
                if u < 0.11:
                    idx = 4
                elif u < 0.36:
                    idx = 6
                elif u < 0.58:
                    idx = 5
                elif u < 0.76:
                    idx = 4
                elif u < 0.90:
                    idx = 2
                else:
                    idx = 1
                if y >= 24 and idx > 1:
                    idx -= 1
                px(img, x, y, wht[idx])

    # Characteristic horizontal birch-bark lenticels and side overlap stitches
    lenticels = [
        (6, 15, 2, wht[2]),
        (13, 17, 3, wht[2]),
        (14, 17, 1, kin[1]),
        (7, 20, 2, wht[3]),
        (15, 22, 2, wht[2]),
        (23, 16, 2, wht[1]),
        (13, 24, 2, kin[2]),
        (24, 21, 2, wht[0]),
        (6, 23, 2, wht[2]),
    ]
    for lx, ly, length, lcol in lenticels:
        hline(img, lx, lx + length - 1, ly, lcol)

    for sy in (15, 18, 21, 24):
        px(img, 24, sy, kin[1])

    # Reinforced flat heel base at bottom (y=25..28)
    hline(img, 6, 25, 25, kin[1])
    for x in range(6, 26):
        if x in (6, 25):
            px(img, x, 26, kin[0])
            px(img, x, 27, kin[0])
        else:
            u = (x - 6) / 19.0
            c_top = kin[5] if u < 0.38 else (kin[4] if u < 0.72 else kin[2])
            c_bot = kin[3] if u < 0.38 else (kin[2] if u < 0.72 else kin[1])
            px(img, x, 26, c_top)
            px(img, x, 27, c_bot)
            if (x - 7) % 4 == 0:
                px(img, x, 26, wod[2])  # Root-lashed heel binding stitches
    hline(img, 7, 24, 28, kin[0])

    # 3. Top plane: oval lashed birch/cedar opening with puffed blue quilt inside (y=3..14)
    cx, cy = 15.5, 8.5
    rx, ry = 12.8, 5.7
    oval_cells = set()
    inner_cells = set()
    for y in range(2, 16):
        for x in range(2, 30):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                oval_cells.add((x, y))
            if d <= 0.72:
                inner_cells.add((x, y))

    # Rim hoop (cedar hoop lashed around birch bark edge)
    for (x, y) in oval_cells:
        if (x, y) in inner_cells:
            continue
        is_outer = any(
            (x + nx, y + ny) not in oval_cells for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_outer:
            px(img, x, y, ced[0])
        else:
            # Diagonal root-lashing accents every few pixels along the rim
            if (x + y) % 4 == 0:
                col = wod[2] if x > 18 or y > 11 else ced[6]
            else:
                if x < 16 and y < 10:
                    col = ced[5]
                elif x < 22 and y < 12:
                    col = ced[4]
                else:
                    col = ced[3]
            px(img, x, y, col)

    # Interior of oval opening: warm inner bark crescent at back + cozy blue quilt
    for (x, y) in sorted(inner_cells, key=lambda p: (p[1], p[0])):
        is_rim_adj = any(
            (x + nx, y + ny) not in inner_cells for nx, ny in ((0, -1), (-1, 0), (1, 0))
        )
        if y <= 5 or (y == 6 and is_rim_adj):
            # Inner birch-bark wall visible just above the tucked quilt
            px(img, x, y, crm[2] if x > 17 else crm[3])
        else:
            # Blue quilt with stitched diamond puffs and top-left illumination
            is_quilt_border = (
                (x, y - 1) not in inner_cells
                or y == 6
                or (x - 1, y) not in inner_cells
                or (x + 1, y) not in inner_cells
                or (x, y + 1) not in inner_cells
            )
            if y == 6:
                px(img, x, y, blu[1])
            elif is_quilt_border:
                px(img, x, y, blu[0] if (x > 20 or y >= 12) else blu[1])
            else:
                seam = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
                if y == 7 and 8 <= x <= 21:
                    # Plump folded top edge of the blue quilt
                    col = blu[5] if x < 16 else blu[4]
                elif seam:
                    col = blu[2] if x < 18 else blu[1]
                else:
                    if x < 15 and y < 10:
                        col = blu[5]
                    elif x < 20 and y < 11:
                        col = blu[4]
                    else:
                        col = blu[3]
                px(img, x, y, col)

    # 4. Two broad carrying straps folded down the front (x=8..11 and x=19..22, y=13..29)
    strap_specs = [
        (8, True),   # Left strap (brighter top-left illumination)
        (19, False), # Right strap (slightly deeper shade)
    ]
    for sx, is_left_strap in strap_specs:
        # 1px cast shadow to the right of each strap onto the white bark
        for sy in range(15, 28):
            px(img, sx + 4, sy, wht[1] if is_left_strap else wht[0])

        # Anchor slot just at front rim crease (y=13)
        hline(img, sx, sx + 3, 13, cha[0])
        hline(img, sx + 1, sx + 2, 13, cha[3])

        # Folded-over top bend (y=14..15)
        px(img, sx, 14, cha[1])
        px(img, sx + 1, 14, cha[7] if is_left_strap else cha[6])
        px(img, sx + 2, 14, cha[6] if is_left_strap else cha[5])
        px(img, sx + 3, 14, cha[0])

        # Broad strap body draping down the front face (y=15..26)
        for sy in range(15, 27):
            px(img, sx, sy, cha[1])
            px(img, sx + 3, sy, cha[0])
            if sy == 15:
                c1, c2 = (cha[6], cha[5]) if is_left_strap else (cha[5], cha[4])
            elif sy < 22:
                c1, c2 = (cha[5], cha[4]) if is_left_strap else (cha[4], cha[3])
            else:
                c1, c2 = (cha[4], cha[3]) if is_left_strap else (cha[3], cha[2])
            px(img, sx + 1, sy, c1)
            px(img, sx + 2, sy, c2)

        # Small brass mount rivet near top of strap
        px(img, sx + 1, 16, yel[4] if is_left_strap else yel[3])

        # Folded resting loop tip at the heel (y=27..29)
        px(img, sx, 27, cha[1])
        px(img, sx + 1, 27, cha[6] if is_left_strap else cha[5])
        px(img, sx + 2, 27, cha[5] if is_left_strap else cha[4])
        px(img, sx + 3, 27, cha[0])

        px(img, sx, 28, cha[0])
        px(img, sx + 1, 28, cha[4] if is_left_strap else cha[3])
        px(img, sx + 2, 28, cha[3] if is_left_strap else cha[2])
        px(img, sx + 3, 28, cha[0])

        hline(img, sx + 1, sx + 2, 29, cha[0])

    return img


def draw_oak_leg(img: Image.Image, lx: int, y_top: int, y_bot: int, is_front: bool, is_left: bool) -> None:
    """Draws one sturdy 4px-wide short oak leg in 3/4 view."""
    wod = PAL["wood"]
    ced = PAL["cedar"]

    for y in range(y_top, y_bot + 1):
        if y == y_bot:
            hline(img, lx, lx + 3, y, wod[0])
        else:
            px(img, lx, y, wod[0])
            px(img, lx + 3, y, wod[0])
            if not is_front:
                c1 = wod[3] if is_left else wod[2]
                c2 = wod[2] if is_left else wod[1]
                if y <= y_top + 1:
                    c1, c2 = wod[1], wod[1]
            else:
                if y == y_top:
                    c1, c2 = wod[2], wod[1]
                elif is_left:
                    c1 = ced[5] if 24 <= y <= 26 else ced[4]
                    c2 = ced[3] if y < 27 else wod[4]
                else:
                    c1 = ced[3]
                    c2 = wod[3]
            px(img, lx + 1, y, c1)
            px(img, lx + 2, y, c2)


def draw_iron_armrests(img: Image.Image) -> None:
    """Draws curled wrought-iron armrests rising at both ends of the wagon seat."""
    stl = PAL["steel"]

    # Explicit 8x18 pixel map for left armrest (x=1..8, y=3..20)
    # Preserves crisp open scroll hole at (4..5, 6) & (5, 7) and top-left metallic glint
    left_map = [
        "..0000..",  # y=3
        ".065540.",  # y=4
        "05300340",  # y=5
        "050..043",  # y=6 (connects at x=8 to rear rail corner)
        "0400.032",  # y=7
        "03450030",  # y=8
        ".000.030",  # y=9
        ".....040",  # y=10
        "....0430",  # y=11
        "....0420",  # y=12
        "....0320",  # y=13
        "....0320",  # y=14
        "....0310",  # y=15
        "....0310",  # y=16
        "....0420",  # y=17
        "....0530",  # y=18
        "....0310",  # y=19
        ".....00.",  # y=20
    ]

    # Mirrored right armrest (x=39..46, y=3..20) re-lit for top-left light source
    right_map = [
        "..0000..",  # y=3
        ".054430.",  # y=4
        "04300430",  # y=5
        "240..030",  # y=6
        "130..030",  # y=7
        "03004320",  # y=8
        "020.000.",  # y=9
        "030.....",  # y=10
        "0420....",  # y=11
        "0320....",  # y=12
        "0310....",  # y=13
        "0310....",  # y=14
        "0210....",  # y=15
        "0210....",  # y=16
        "0320....",  # y=17
        "0420....",  # y=18
        "0210....",  # y=19
        ".00.....",  # y=20
    ]

    # Add inner volute tip pixel at (43, 7) on right map to mirror (4, 7) on left
    right_map[4] = "130.0030"

    for dy, row in enumerate(left_map):
        y = 3 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 1 + dx, y, stl[int(ch)])

    for dy, row in enumerate(right_map):
        y = 3 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 39 + dx, y, stl[int(ch)])


def build_wagon_seat_supper_table() -> Image.Image:
    """fa-wagon-seat-supper-table: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    asp = PAL["asphalt"]
    mid = PAL["midori"]
    ced = PAL["cedar"]
    stl = PAL["steel"]

    # 1. Soft ground contact shadows beneath all four short oak legs
    # Rear leg shadows
    hline(img, 12, 17, 26, asp[0])
    hline(img, 13, 16, 27, asp[1])
    hline(img, 30, 35, 26, asp[0])
    hline(img, 31, 34, 27, asp[1])
    # Front leg shadows
    hline(img, 6, 11, 29, asp[0])
    hline(img, 7, 10, 30, asp[1])
    hline(img, 36, 41, 29, asp[0])
    hline(img, 37, 40, 30, asp[1])

    # 2. Four short oak legs (two inset rear legs + two front corner legs)
    draw_oak_leg(img, 13, 22, 26, is_front=False, is_left=True)
    draw_oak_leg(img, 31, 22, 26, is_front=False, is_left=False)
    draw_oak_leg(img, 7, 22, 29, is_front=True, is_left=True)
    draw_oak_leg(img, 37, 22, 29, is_front=True, is_left=False)

    # 3. Salvaged green wagon seat broad plank top & front apron (x=6..41, y=6..22)
    # Low salvaged wagon-seat back lip (y=6..8)
    hline(img, 7, 40, 6, mid[0])
    for x in range(7, 41):
        px(img, x, 7, mid[6] if x < 24 else mid[5])
        px(img, x, 8, mid[3] if x < 30 else mid[2])
    # Small weathered paint chip revealing oak on rear rail
    px(img, 33, 7, ced[4])
    px(img, 34, 7, ced[3])

    # Broad 2-plank tabletop (y=9..17 -> ~38% top plane height)
    for y in range(9, 18):
        px(img, 6, y, mid[0])
        px(img, 41, y, mid[0])
        for x in range(7, 41):
            if y == 13:
                # Horizontal seam between the two broad wagon-seat planks
                col = mid[1]
            elif y == 14:
                # Top-left catchlight along front plank edge
                col = mid[6] if x < 18 else (mid[5] if x < 34 else mid[4])
            else:
                if x < 16 and y < 13:
                    col = mid[5]
                elif x < 31:
                    col = mid[4]
                else:
                    col = mid[3]
            px(img, x, y, col)

    # Subtle salvaged plank grain & chipped green paint spots
    hline(img, 10, 14, 10, mid[6])
    hline(img, 32, 36, 11, mid[2])
    hline(img, 9, 12, 16, mid[5])
    px(img, 11, 11, ced[4])
    px(img, 12, 11, ced[3])
    px(img, 35, 16, ced[4])
    px(img, 36, 16, ced[3])

    # Front plank bevel & apron (y=18..22)
    px(img, 6, 18, mid[0])
    px(img, 41, 18, mid[0])
    for x in range(7, 41):
        if x < 16:
            c18 = mid[6]
        elif x < 31:
            c18 = mid[5]
        else:
            c18 = mid[4]
        px(img, x, 18, c18)

    for y in range(19, 22):
        px(img, 6, y, mid[0])
        px(img, 41, y, mid[0])
        for x in range(7, 41):
            if y == 19:
                col = mid[3] if x < 26 else mid[2]
            else:
                col = mid[2] if x < 20 else mid[1]
            px(img, x, y, col)

    # Iron corner rivets on front apron
    px(img, 8, 20, stl[4])
    px(img, 9, 20, stl[1])
    px(img, 38, 20, stl[3])
    px(img, 39, 20, stl[1])
    hline(img, 6, 41, 22, mid[0])

    # 4. Curled wrought-iron armrests rising at both ends
    draw_iron_armrests(img)

    # 5. Supper loaf resting on the broad green plank top (x=17..30, y=7..15)
    # Cast shadow from loaf onto green planks (bottom-right)
    hline(img, 19, 30, 15, mid[1])
    hline(img, 20, 29, 16, mid[1])
    vline(img, 30, 11, 14, mid[1])
    vline(img, 31, 11, 14, mid[2])
    px(img, 30, 13, mid[0])

    draw_loaf(img, 17, 7, 14, 9)

    return img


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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-saddlebag-pantry", (48, 32), build_saddlebag_pantry()),
        ("fa-birch-bark-bassinet", (32, 32), build_birch_bark_bassinet()),
        ("fa-wagon-seat-supper-table", (48, 32), build_wagon_seat_supper_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()