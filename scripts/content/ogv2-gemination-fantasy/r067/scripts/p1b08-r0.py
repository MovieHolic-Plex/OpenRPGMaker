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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_stalk_segment(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    frond_side: int,
) -> None:
    fol = PAL["foliage"]
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * t)
        if not pts or pts[-1] != (x, y):
            pts.append((x, y))

    # Outline pass around stalk core
    for x, y in pts:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, x + ox, y + oy, fol[0])
        px(img, x + 1, y + 1, fol[0])

    # Wispy fennel fronds near upper half
    for idx, (x, y) in enumerate(pts):
        if 2 <= idx <= len(pts) - 1 and idx % 2 == 0 and frond_side != 0:
            fx = x + frond_side * 2
            fy = y - 1
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if img.getpixel((max(0, min(img.width - 1, fx + ox)), max(0, min(img.height - 1, fy + oy))))[3] == 0:
                    px(img, fx + ox, fy + oy, fol[0])
            px(img, x + frond_side, y, fol[4])
            px(img, fx, fy, fol[5])

    # Inner stalk fill with top-left highlight and bright cut tip
    for idx, (x, y) in enumerate(pts):
        if idx == len(pts) - 1:
            px(img, x, y, fol[6])
        elif idx < 2:
            px(img, x, y, fol[3])
            px(img, x + 1, y, fol[2])
        else:
            px(img, x, y, fol[5] if idx > len(pts) // 2 else fol[4])
            if idx < len(pts) - 2:
                px(img, x + 1, y, fol[3])


def draw_fennel_bulb(img: Image.Image, x0: int, y_off: int = 0, bright_boost: int = 0) -> None:
    crm = PAL["cream"]
    mos = PAL["moss"]
    # 10px wide bulb (x0 .. x0+9), y from 10+y_off .. 22+y_off
    # Row specs: (dy, left_dx, right_dx)
    bounds = [
        (10, 2, 7),
        (11, 1, 8),
        (12, 0, 9),
        (13, 0, 9),
        (14, 0, 9),
        (15, 0, 9),
        (16, 0, 9),
        (17, 0, 9),
        (18, 0, 9),
        (19, 0, 9),
        (20, 1, 8),
        (21, 2, 7),
        (22, 3, 6),
    ]
    # Fill outline shell first
    for dy, lx, rx in bounds:
        hline(img, x0 + lx, x0 + rx, dy + y_off, crm[0])

    # Interior shading: plump 3/4 top dome (dy=11..16) + ribbed forward-facing front & root button (dy=17..21)
    # Values are cream ramp indices (1..6), negative values (-4, -5) indicate moss[4], moss[5] stalk collar
    rows = {
        11: (2, [-5, 4, 4, -4]),
        12: (1, [5, 5, 4, 5, 4, 3]),
        13: (1, [5, 6, 6, 4, 5, 5, 3, 3]),
        14: (1, [5, 6, 5, 3, 5, 4, 3, 2]),
        15: (1, [4, 5, 5, 3, 5, 4, 2, 2]),
        16: (1, [4, 3, 5, 3, 5, 4, 2, 2]),
        17: (1, [4, 2, 5, 3, 4, 3, 1, 2]),
        18: (1, [3, 4, 2, 4, 3, 2, 3, 1]),
        19: (1, [2, 3, 2, 4, 3, 1, 2, 1]),
        20: (2, [2, 1, 4, 3, 1, 1]),
        21: (3, [2, 3, 2, 1]),
    }
    for dy, (start_dx, shades) in rows.items():
        y = dy + y_off
        for i, s in enumerate(shades):
            x = x0 + start_dx + i
            if s < 0:
                col = mos[-s]
            else:
                idx = min(6, max(1, s + (1 if (bright_boost and dy in (13, 14) and i in (2, 4)) else 0)))
                col = crm[idx]
            px(img, x, y, col)


def make_fennel_bulb_sled() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    grn = PAL["green"]
    stl = PAL["steel"]
    asp = PAL["asphalt"]
    wod = PAL["wood"]

    # 1. Ground contact shadow under front & back runners
    hline(img, 5, 42, 29, asp[1])
    hline(img, 7, 40, 29, asp[0])
    for sx in (9, 22, 35):
        hline(img, sx, sx + 2, 30, asp[1])
    px(img, 42, 28, asp[1])
    px(img, 43, 27, asp[1])
    hline(img, 4, 7, 11, asp[1])
    hline(img, 38, 41, 11, asp[1])

    # 2. Back runner (y=8..10) + left tail + right curled nose (x=39..44, y=3..10)
    hline(img, 4, 39, 8, grn[0])
    hline(img, 4, 22, 9, grn[4])
    hline(img, 23, 39, 9, grn[3])
    hline(img, 4, 39, 10, grn[2])
    # Back runner left tail kick-up
    px(img, 2, 7, grn[0])
    px(img, 3, 7, grn[0])
    px(img, 2, 8, grn[0])
    px(img, 3, 8, grn[4])
    px(img, 3, 9, grn[0])
    px(img, 4, 10, grn[0])

    # Back runner right curled scroll
    back_scroll = [(39, 9), (40, 9), (41, 8), (42, 7), (43, 6), (43, 5), (43, 4), (42, 4)]
    for x, y in back_scroll:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, x + ox, y + oy, grn[0])
    for idx, (x, y) in enumerate(back_scroll):
        px(img, x, y, grn[4] if idx > 2 else grn[3])
    px(img, 43, 7, stl[2])
    px(img, 44, 6, stl[0])

    # Wooden pull-bar connecting back runner curl (42,5) and front runner curl (44,14)
    pull_pts = [(42, 6), (42, 7), (43, 8), (43, 9), (43, 10), (44, 11), (44, 12), (44, 13)]
    for x, y in pull_pts:
        px(img, x - 1, y, wod[0])
        px(img, x + 1, y, wod[0])
        px(img, x, y, wod[5] if y < 10 else wod[4])

    # 3. Low green delivery sled deck (3/4 top plane y=10..20, front apron y=21..23)
    hline(img, 5, 39, 10, grn[0])
    vline(img, 5, 10, 23, grn[0])
    vline(img, 39, 10, 23, grn[0])

    for y in range(11, 21):
        for x in range(6, 39):
            if y == 11 or x <= 7:
                col = grn[4]
            elif x >= 36:
                col = grn[2]
            else:
                col = grn[3]
            px(img, x, y, col)

    # Slatted deck plank seams on top plane
    for py in (14, 17):
        hline(img, 6, 38, py, grn[2])
        hline(img, 7, 25, py + 1, grn[4])
    vline(img, 8, 11, 20, grn[2])
    vline(img, 36, 11, 20, grn[1])

    # Cast shadows of bulbs on sled deck
    fill_rect(img, 9, 12, 37, 20, grn[1])

    # Front apron of sled deck (y=21..23)
    hline(img, 6, 20, 21, grn[4])
    hline(img, 21, 38, 21, grn[3])
    hline(img, 6, 26, 22, grn[2])
    hline(img, 27, 38, 22, grn[1])
    for rx in (8, 22, 36):
        px(img, rx, 22, grn[0])
    hline(img, 5, 39, 23, grn[0])

    # 4. Front runner struts (y=24..25) leaving open daylight gaps under the sled
    for sx, shade in ((8, grn[3]), (21, grn[2]), (34, grn[2])):
        for sy in (24, 25):
            px(img, sx, sy, grn[0])
            px(img, sx + 1, sy, shade)
            px(img, sx + 2, sy, grn[0])

    # Front runner horizontal bar & steel wear glide (y=26..28)
    hline(img, 4, 40, 26, grn[0])
    for sx in (9, 22, 35):
        px(img, sx, 26, grn[2])
    hline(img, 5, 21, 27, grn[3])
    hline(img, 22, 40, 27, grn[2])
    hline(img, 4, 8, 28, grn[0])
    hline(img, 9, 38, 28, stl[0])
    for gx in (11, 12, 16, 17, 25, 26, 31, 32, 37, 38):
        px(img, gx, 27, grn[3] if gx < 24 else grn[2])
    hline(img, 10, 15, 28, stl[0])
    # Steel runner blade edge glint
    for gx in (7, 8, 14, 15, 27, 28, 38, 39):
        px(img, gx, 27, stl[4] if gx < 20 else stl[3])
    hline(img, 4, 40, 28, stl[0])

    # Front runner left tail kick-up
    px(img, 2, 25, grn[0])
    px(img, 3, 25, grn[0])
    px(img, 2, 26, grn[0])
    px(img, 3, 26, grn[4])
    px(img, 4, 26, grn[3])
    px(img, 3, 27, grn[0])
    px(img, 4, 27, grn[3])

    # Front runner right curved nose scroll (x=40..45, y=13..28)
    front_scroll = [
        (40, 27), (41, 26), (42, 25), (43, 24), (44, 22), (44, 21),
        (45, 19), (45, 18), (45, 16), (45, 15), (44, 14), (43, 14),
    ]
    for x, y in front_scroll:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, x + ox, y + oy, grn[0])
    for idx, (x, y) in enumerate(front_scroll):
        px(img, x, y, grn[4] if idx >= 6 else grn[3])
    # Outer steel runner edge on curved nose
    for sx, sy in ((42, 27), (43, 26), (44, 25), (45, 23), (45, 22)):
        px(img, sx, sy, stl[3])
        px(img, sx + 1 if sy < 25 else sx, sy + (0 if sy < 25 else 1), stl[0])

    # 5. Short green fennel stalks fanning past the back runner (y=2..11)
    stalks = [
        # Bulb 1 stalks (left)
        (11, 11, 7, 4, -1),
        (13, 11, 12, 2, -1),
        (15, 11, 16, 4, 1),
        # Bulb 2 stalks (middle)
        (20, 11, 18, 3, -1),
        (22, 11, 22, 2, 1),
        (24, 11, 26, 4, 1),
        # Bulb 3 stalks (right)
        (29, 11, 28, 3, -1),
        (31, 11, 32, 2, 1),
        (33, 11, 37, 5, 1),
    ]
    for x0, y0, x1, y1, fside in stalks:
        draw_stalk_segment(img, x0, y0, x1, y1, fside)

    # 6. Three plump ivory ribbed fennel bulbs facing forward across the sled
    draw_fennel_bulb(img, 9, y_off=0, bright_boost=1)
    draw_fennel_bulb(img, 18, y_off=0, bright_boost=0)
    draw_fennel_bulb(img, 27, y_off=0, bright_boost=0)

    return img


def make_pear_shaped_bread_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ced = PAL["cedar"]
    stw = PAL["straw"]
    dkw = PAL["darkwood"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow
    hline(img, 6, 24, 29, asp[1])
    hline(img, 8, 22, 29, asp[0])
    hline(img, 9, 21, 30, asp[1])
    hline(img, 23, 26, 28, asp[1])

    # 2. Row-by-row pear silhouette: narrow woven neck curving above bulbous front
    pear_rows = {
        2: (16, 18),
        3: (15, 19),
        4: (12, 19),
        5: (11, 19),
        6: (10, 18),
        7: (9, 17),
        8: (9, 17),
        9: (8, 17),
        10: (8, 18),
        11: (8, 19),
        12: (6, 21),
        13: (5, 23),
        14: (4, 24),
        15: (4, 25),
        16: (3, 25),
        17: (3, 26),
        18: (3, 26),
        19: (3, 26),
        20: (3, 26),
        21: (3, 26),
        22: (3, 26),
        23: (4, 25),
        24: (4, 25),
        25: (5, 24),
        26: (6, 23),
        27: (7, 22),
        28: (9, 20),
    }

    # Open side wicker flap swung out along the right side (x=25..28, y=15..24)
    flap_rows = {
        15: (25, 27),
        16: (25, 28),
        17: (25, 28),
        18: (25, 29),
        19: (25, 29),
        20: (25, 29),
        21: (25, 29),
        22: (25, 28),
        23: (25, 28),
        24: (24, 27),
    }
    for y, (lx, rx) in flap_rows.items():
        for x in range(lx, rx + 1):
            is_edge = (
                x == lx
                or x == rx
                or (y - 1 not in flap_rows or x > flap_rows[y - 1][1])
                or (y + 1 not in flap_rows or x > flap_rows[y + 1][1])
            )
            if is_edge:
                px(img, x, y, ced[0])
            else:
                weave = 1 if ((x + y) % 2 == 0) else 0
                px(img, x, y, ced[2 + weave] if y < 21 else ced[1 + weave])

    # Draw pear body outline + 3D top-left lit woven wicker texture
    for y, (lx, rx) in pear_rows.items():
        cx = 0.5 * (lx + rx)
        hw = max(1.0, 0.5 * (rx - lx))
        for x in range(lx, rx + 1):
            prev_span = pear_rows.get(y - 1)
            next_span = pear_rows.get(y + 1)
            is_outline = (
                x == lx
                or x == rx
                or prev_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or next_span is None
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_outline:
                px(img, x, y, ced[0])
                continue

            nx = (x - cx) / hw
            if y <= 11:
                ny = (y - 7.5) / 5.0
            else:
                ny = (y - 19.5) / 8.5

            # 3/4 top-left illumination
            light = -0.55 * nx - 0.55 * ny + 0.52
            if light > 0.72:
                base = 5
            elif light > 0.45:
                base = 4
            elif light > 0.18:
                base = 3
            elif light > -0.10:
                base = 2
            else:
                base = 1

            # Woven horizontal reed basketweave modulation
            if y % 2 == 0:
                reed = 1 if (((x // 2) + (y // 2)) % 2 == 0) else 0
                idx = min(6, base + reed)
            else:
                tuck = -1 if ((x + (y // 2)) % 3 == 0) else 0
                idx = max(1, base + tuck)

            px(img, x, y, ced[idx])

    # 3. 3/4 elliptical top cap on the curved narrow neck (y=4..6, x=11..19) + finial knob
    px(img, 16, 3, stw[5])
    px(img, 17, 3, ced[5])
    px(img, 18, 3, ced[3])
    hline(img, 13, 17, 4, ced[6])
    px(img, 18, 4, ced[4])
    hline(img, 12, 15, 5, ced[6])
    hline(img, 16, 18, 5, ced[5])
    px(img, 15, 5, ced[3])  # woven center dimple
    hline(img, 11, 14, 6, ced[3])
    hline(img, 15, 17, 6, ced[2])

    # 3/4 curved braided neck-to-bulb collar (dips downward in front center y=11..12)
    for x in range(9, 19):
        cy_collar = 12 if 11 <= x <= 16 else 11
        px(img, x, cy_collar, stw[4] if x < 14 else ced[4])
        px(img, x, cy_collar + 1, ced[2] if x < 15 else ced[1])

    # Extra top-left shoulder highlight on 3/4 upper dome of bulbous front
    for hx, hy in ((6, 14), (7, 13), (8, 13), (9, 13), (6, 15), (7, 15), (8, 14), (10, 14)):
        px(img, hx, hy, stw[5] if (hx + hy) % 2 == 0 else ced[6])

    # 4. Side opening cut along the front-right side of bulbous body (y=15..25, x=13..25)
    opening_rows = {
        15: (16, 22),
        16: (14, 24),
        17: (13, 25),
        18: (13, 25),
        19: (13, 25),
        20: (13, 25),
        21: (13, 25),
        22: (13, 25),
        23: (13, 25),
        24: (14, 24),
        25: (15, 23),
    }

    # Braided wicker rim framing the side opening + dark recessed interior
    for y, (olx, orx) in opening_rows.items():
        px(img, olx - 1, y, ced[5] if y < 21 else ced[4])
        for x in range(olx, orx + 1):
            prev_o = opening_rows.get(y - 1)
            next_o = opening_rows.get(y + 1)
            is_rim = (
                x == olx
                or (x == orx and y in (15, 16, 24, 25))
                or prev_o is None
                or x < prev_o[0]
                or x > prev_o[1]
                or next_o is None
                or x < next_o[0]
                or x > next_o[1]
            )
            if is_rim:
                if y == 25:
                    px(img, x, y, ced[4] if x < 20 else ced[3])
                else:
                    px(img, x, y, ced[0])
            else:
                # Shaded bin cavity
                px(img, x, y, dkw[0] if y <= 18 else (dkw[1] if x < 21 else dkw[2]))

    # 5. Golden loaf nestled inside the open side of the bin (x=14..25, y=17..24)
    loaf_rows = {
        17: (16, 23),
        18: (15, 24),
        19: (14, 25),
        20: (14, 25),
        21: (14, 25),
        22: (14, 25),
        23: (15, 24),
        24: (16, 23),
    }
    for y, (llx, lrx) in loaf_rows.items():
        for x in range(llx, lrx + 1):
            prev_l = loaf_rows.get(y - 1)
            next_l = loaf_rows.get(y + 1)
            is_edge = (
                x == llx
                or x == lrx
                or prev_l is None
                or x < prev_l[0]
                or x > prev_l[1]
                or next_l is None
                or x < next_l[0]
                or x > next_l[1]
            )
            if is_edge:
                px(img, x, y, org[0])
            else:
                # 3/4 golden top crust (y=18..20) above baked front/side face (y=21..23)
                if y == 18:
                    col = org[5] if x <= 19 else org[4]
                elif y == 19:
                    col = org[5] if x <= 17 else (org[4] if x <= 22 else org[3])
                elif y == 20:
                    col = org[4] if x <= 20 else org[3]
                elif y == 21:
                    col = org[3] if x <= 20 else org[2]
                elif y == 22:
                    col = org[3] if x <= 17 else (org[2] if x <= 22 else org[1])
                else:
                    col = org[2] if x <= 18 else org[1]
                px(img, x, y, col)

    # Diagonal golden crumb scores across the loaf's 3/4 top crust
    for sx, sy, c in (
        (17, 19, yel[5]),
        (18, 18, yel[5]),
        (16, 20, yel[4]),
        (20, 19, yel[5]),
        (21, 18, yel[4]),
        (19, 20, yel[4]),
    ):
        px(img, sx, sy, c)

    return img


def draw_striped_melon(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    stem_dx: int,
) -> None:
    yel = PAL["yellow"]
    mos = PAL["moss"]
    fol = PAL["foliage"]

    inside = set()
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                inside.add((x, y))

    for x, y in inside:
        is_border = any((x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            px(img, x, y, yel[0])
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
        light = -0.52 * nx - 0.56 * ny + 0.64 * nz

        # Curved meridian stripe coordinates originating near upper stem pole
        sx = x - (cx + stem_dx * 0.8)
        sy = y - (cy - ry * 0.45)
        angle = math.atan2(sy, sx)
        # 5 meridian stripes spaced around the pole while keeping ~70% vivid yellow rind
        stripe_wave = math.cos(angle * 3.2 - nx * 0.7)
        is_stripe = stripe_wave > 0.58 and (abs(sx) + abs(sy) > 1.1)

        if is_stripe:
            if light > 0.62:
                col = mos[4]
            elif light > 0.30:
                col = mos[3]
            elif light > 0.02:
                col = mos[2]
            else:
                col = mos[1]
        else:
            if light > 0.80:
                col = yel[5]
            elif light > 0.50:
                col = yel[4]
            elif light > 0.20:
                col = yel[3]
            elif light > -0.08:
                col = yel[2]
            else:
                col = yel[1]

        px(img, x, y, col)

    # Stem dimple + tiny green stem fleck on upper dome
    st_x = round(cx + stem_dx)
    st_y = round(cy - ry * 0.42)
    px(img, st_x, st_y, mos[1])
    px(img, st_x, st_y - 1, fol[5])


def make_crescent_melon_crate() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    grn = PAL["green"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]

    # Symmetric crescent profile for x = 2..29 (index i = 0..13 for left half x=2..15, mirrored for 16..29)
    # (y_back_top, y_front_top, y_front_bot)
    half_spec = [
        (7, 9, 14),   # x=2, 29 (outer horn tip)
        (5, 8, 16),   # x=3, 28 (horn cap)
        (5, 9, 18),   # x=4, 27 (horn cap)
        (6, 11, 19),  # x=5, 26 (inner horn)
        (6, 13, 21),  # x=6, 25
        (7, 14, 22),  # x=7, 24
        (8, 15, 23),  # x=8, 23
        (8, 16, 24),  # x=9, 22
        (9, 17, 24),  # x=10, 21
        (9, 18, 25),  # x=11, 20
        (10, 18, 25), # x=12, 19
        (10, 19, 26), # x=13, 18
        (10, 19, 26), # x=14, 17
        (10, 19, 26), # x=15, 16
    ]

    spec = {}
    for i, triple in enumerate(half_spec):
        spec[2 + i] = triple
        spec[29 - i] = triple

    # 1. Ground contact shadow following the curved crescent base
    for x in range(3, 29):
        _, _, fbot = spec[x]
        px(img, x, fbot + 1, asp[0] if 6 <= x <= 25 else asp[1])
        if 5 <= x <= 27:
            px(img, x + 1, fbot + 2, asp[1])

    # 2. Concave back wall & interior of the crescent green crate + 3/4 horn caps
    for x in range(2, 30):
        btop, ftop, fbot = spec[x]
        if x in (2, 29):
            vline(img, x, btop, fbot, grn[0])
            continue

        # Top outline of concave back rim
        px(img, x, btop, grn[0])
        # 3/4 top plane of concave back rim & crescent horn caps
        top_col = grn[5] if x in (3, 4) else (grn[4] if x <= 17 else grn[3])
        px(img, x, btop + 1, top_col)
        if x in (3, 4, 27, 28):
            px(img, x, btop + 2, grn[4] if x < 16 else grn[3])
            px(img, x, btop + 3, grn[0])
        else:
            px(img, x, btop + 2, grn[0])

        # Shaded crate interior wall before melons are placed
        for y in range(btop + 3, fbot):
            px(img, x, y, grn[1] if y < btop + 6 else grn[0])

    # 3. Three yellow striped melons nestled along the crescent arc
    draw_striped_melon(img, 8.5, 13.5, 4.1, 3.7, stem_dx=-1)
    draw_striped_melon(img, 22.5, 13.5, 4.1, 3.7, stem_dx=1)
    # Middle melon sits forward in the cradle so its upper body rises well above the low front slat
    draw_striped_melon(img, 15.5, 15.8, 4.7, 4.2, stem_dx=0)

    # 4. Low curved front slat & lower base rail (drawn in front of melon bottoms)
    for x in range(2, 30):
        btop, ftop, fbot = spec[x]
        if x in (2, 29):
            vline(img, x, btop, fbot, grn[0])
            continue

        # Connect steep curve steps cleanly along top & bottom outlines
        for nx in (x - 1, x + 1):
            if nx in spec:
                n_ftop = spec[nx][1]
                if n_ftop < ftop - 1:
                    vline(img, x, n_ftop + 1, ftop, grn[0])
                n_fbot = spec[nx][2]
                if n_fbot > fbot + 1:
                    vline(img, nx, fbot + 1, n_fbot, grn[0])

        # Top outline of low curved front slat
        px(img, x, ftop, grn[0])
        # Bottom outline of curved crate base
        px(img, x, fbot, grn[0])

        wall_h = fbot - ftop
        is_post = x in (3, 4, 9, 10, 21, 22, 27, 28)

        for dy in range(1, wall_h):
            y = ftop + dy
            # Horizontal lighting across the convex curved front face
            if x <= 9:
                c_top, c_face, c_low = grn[5], grn[4], grn[3]
            elif x <= 17:
                c_top, c_face, c_low = grn[4], grn[3], grn[2]
            elif x <= 23:
                c_top, c_face, c_low = grn[3], grn[2], grn[1]
            else:
                c_top, c_face, c_low = grn[3], grn[1], grn[1]

            if dy == 1:
                # 3/4 top thickness of the low curved front slat
                px(img, x, y, c_top)
            elif wall_h >= 7 and dy == 4 and not is_post:
                # Curved 1px slat gap revealing glimpses of the yellow melons inside
                if x in (7, 8, 14, 15, 16, 17, 23, 24):
                    px(img, x, y, yel[2] if x < 18 else yel[1])
                else:
                    px(img, x, y, grn[0])
            elif is_post and x in (9, 21):
                px(img, x, y, c_top if dy < 4 else c_face)
            elif is_post and x in (10, 22):
                px(img, x, y, grn[1] if dy in (2, wall_h - 2) else c_low)
            elif dy < 4:
                px(img, x, y, c_face)
            else:
                px(img, x, y, c_low)

        # Re-enforce crisp horn top caps so front wall joins seamlessly at the crescent tips
        if x in (3, 4):
            px(img, x, 5, grn[0])
            px(img, x, 6, grn[5] if x == 3 else grn[4])
            px(img, x, 7, grn[4])
            px(img, x, 8, grn[0])
        elif x in (27, 28):
            px(img, x, 5, grn[0])
            px(img, x, 6, grn[4] if x == 27 else grn[3])
            px(img, x, 7, grn[3])
            px(img, x, 8, grn[0])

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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fennel-bulb-sled", (48, 32), make_fennel_bulb_sled()),
        ("fa-pear-shaped-bread-bin", (32, 32), make_pear_shaped_bread_bin()),
        ("fa-crescent-melon-crate", (32, 32), make_crescent_melon_crate()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()