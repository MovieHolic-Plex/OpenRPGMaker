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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_rolling_folio_desk():
    """48x32 px: Cream writing slope over one large red wheel & two rear legs,
    with twin handles extending behind and a dark book lip across the near edge."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)

    ink = PAL["ink"]
    pave = PAL["pavement"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    red = PAL["red"]
    yel = PAL["yellow"]

    # 1. Soft opaque contact shadow on ground plane
    hline(img, 9, 38, 27, pave[1])
    hline(img, 7, 37, 28, pave[1])
    hline(img, 7, 36, 29, pave[1])
    hline(img, 8, 20, 30, pave[1])
    hline(img, 28, 35, 30, pave[1])

    hline(img, 33, 38, 26, pave[0])
    hline(img, 10, 37, 28, pave[0])
    hline(img, 8, 20, 29, pave[0])
    hline(img, 29, 34, 29, pave[0])
    hline(img, 10, 17, 30, ink[0])
    hline(img, 30, 33, 30, ink[0])

    # 2. Far rear leg (back-right in 3/4 depth) & stretcher bar
    rect(img, 35, 18, 37, 26, wood[0])
    vline(img, 36, 19, 25, wood[2])
    px(img, 35, 20, wood[0])
    hline(img, 17, 35, 24, wood[0])
    hline(img, 18, 35, 23, wood[2])
    hline(img, 18, 29, 22, wood[0])

    # 3. Twin wooden handles extending behind (right/rear end in 3/4 view)
    # Far (upper) handle
    hline(img, 36, 43, 6, wood[0])
    hline(img, 36, 43, 7, wood[4])
    hline(img, 36, 43, 8, wood[2])
    hline(img, 36, 43, 9, wood[0])
    # Turned grip on far handle
    hline(img, 42, 43, 5, wood[0])
    px(img, 41, 6, wood[0])
    hline(img, 42, 43, 6, wood[5])
    px(img, 44, 6, wood[0])
    px(img, 44, 7, wood[3])
    px(img, 44, 8, wood[1])
    px(img, 45, 7, wood[0])
    px(img, 45, 8, wood[0])
    px(img, 44, 9, wood[0])

    # Near (lower) handle
    hline(img, 37, 44, 14, wood[0])
    hline(img, 37, 44, 15, wood[5])
    hline(img, 37, 44, 16, wood[3])
    hline(img, 37, 44, 17, wood[0])
    # Turned grip on near handle
    hline(img, 43, 44, 13, wood[0])
    px(img, 42, 14, wood[0])
    hline(img, 43, 44, 14, wood[6])
    px(img, 45, 14, wood[0])
    px(img, 45, 15, wood[4])
    px(img, 45, 16, wood[2])
    px(img, 46, 15, wood[0])
    px(img, 46, 16, wood[0])
    px(img, 45, 17, wood[0])

    # 4. Wooden desk carcass / right side cheek & front apron
    rect(img, 35, 5, 37, 16, wood[0])
    vline(img, 36, 6, 13, wood[3])
    vline(img, 37, 7, 13, wood[0])

    rect(img, 5, 17, 36, 21, wood[0])
    rect(img, 6, 17, 35, 20, wood[3])
    hline(img, 6, 35, 17, wood[1])
    hline(img, 6, 21, 18, wood[4])
    # Recessed drawer/apron panel on right half
    rect(img, 21, 18, 33, 20, wood[2])
    hline(img, 22, 33, 20, wood[4])
    vline(img, 33, 18, 20, wood[4])
    px(img, 27, 19, yel[4])
    px(img, 28, 19, yel[1])

    # 5. Near rear leg (front-right of rear end)
    rect(img, 30, 21, 33, 29, wood[0])
    vline(img, 31, 21, 28, wood[5])
    vline(img, 32, 21, 28, wood[3])
    px(img, 31, 24, wood[6])
    px(img, 32, 24, wood[4])
    px(img, 31, 28, wood[3])
    px(img, 32, 28, wood[1])

    # 6. Large red wheel under left side of desk (center 13, 23, diameter 13px)
    cx, cy = 13, 23
    # 3D tire tread thickness shifted +1 right
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d = math.hypot(dx, dy)
            if 4.4 <= d <= 6.35:
                c = red[0] if d >= 5.3 else red[1]
                px(img, cx + 1 + dx, cy + dy, c)

    # Clear/shade background inside wheel open windows
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if math.hypot(dx, dy) < 3.1:
                wy = cy + dy
                if wy <= 21:
                    px(img, cx + dx, wy, wood[1])
                elif wy >= 28:
                    px(img, cx + dx, wy, pave[0])
                else:
                    px(img, cx + dx, wy, TRANSPARENT)

    # 4 cardinal spokes (+ pattern) leaving four 2x2 open quadrants
    for step in (1, 2, 3):
        px(img, cx, cy - step, red[4])
        px(img, cx - step, cy, red[4])
        px(img, cx, cy + step, red[2])
        px(img, cx + step, cy, red[3])

    # Wooden axle fork bracket descending from chassis toward wheel hub
    vline(img, 12, 18, 20, wood[0])
    vline(img, 13, 18, 21, wood[4])
    vline(img, 14, 18, 20, wood[1])

    # Wheel outer outline, shaded red felloe rim, and inner rim edge
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d = math.hypot(dx, dy)
            if 5.3 <= d <= 6.35:
                px(img, cx + dx, cy + dy, red[0])
            elif 3.6 <= d < 5.3:
                s = dx + dy
                if s <= -4:
                    c = red[5]
                elif s <= -1:
                    c = red[4]
                elif s <= 3:
                    c = red[3]
                else:
                    c = red[2]
                px(img, cx + dx, cy + dy, c)
            elif 3.0 <= d < 3.6 and dx != 0 and dy != 0:
                px(img, cx + dx, cy + dy, red[0])

    # Brass center wheel hub
    px(img, cx, cy, yel[4])
    px(img, cx - 1, cy, yel[5])
    px(img, cx, cy - 1, yel[5])
    px(img, cx + 1, cy, yel[1])
    px(img, cx, cy + 1, yel[1])

    # 7. Cream writing slope (3/4 top-down angled top plane, y=3..13)
    for y in range(3, 14):
        xl = 5 if y <= 7 else 4
        xr = 35 if y <= 7 else 36
        for x in range(xl, xr + 1):
            if y == 3 or x == xl or x == xr:
                px(img, x, y, cream[0])
            elif y == 4:
                px(img, x, y, cream[6] if x < 26 else cream[5])
            elif x == xl + 1:
                px(img, x, y, cream[6])
            elif x == xr - 1:
                px(img, x, y, cream[2])
            else:
                # Top-left to bottom-right soft surface lighting
                tone = (x - 5) + (y - 4) * 2
                if tone < 16:
                    c = cream[5]
                elif tone < 32:
                    c = cream[4]
                else:
                    c = cream[3]
                px(img, x, y, c)

    # Recessed pen tray groove near top of cream slope & folio center crease
    hline(img, 9, 22, 5, cream[2])
    hline(img, 9, 22, 6, cream[6])
    vline(img, 20, 7, 12, cream[3])
    vline(img, 21, 7, 12, cream[5])
    # Subtle inlaid border detail on cream folio surface
    hline(img, 7, 33, 7, cream[3])
    vline(img, 7, 7, 12, cream[3])
    vline(img, 33, 7, 12, cream[2])

    # 8. Dark book lip across the near edge (y=13..16, x=3..38)
    hline(img, 5, 35, 12, cream[2])  # contact crease right behind raised lip
    rect(img, 3, 13, 38, 16, dwood[0])
    hline(img, 4, 24, 14, dwood[5])
    hline(img, 25, 37, 14, dwood[4])
    hline(img, 4, 20, 15, dwood[3])
    hline(img, 21, 37, 15, dwood[2])
    # Center notch detail on dark book lip
    px(img, 20, 14, dwood[3])
    px(img, 21, 14, dwood[4])

    return img


def draw_broad_leaf(img, x0, y0, foliage, right_side=False):
    """Draws one distinct 7x7 broad cordate ivy leaf with vein & highlight."""
    mask = [
        ".##.##.",
        "#######",
        "#######",
        "#######",
        ".#####.",
        "..###..",
        "...#...",
    ]
    inside = set()
    for dy, row in enumerate(mask):
        for dx, ch in enumerate(row):
            if ch == "#":
                inside.add((dx, dy))

    for (dx, dy) in inside:
        x, y = x0 + dx, y0 + dy
        is_edge = any(
            (dx + ox, dy + oy) not in inside
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, foliage[0])
        elif dx == 3 and 1 <= dy <= 4:
            # Central leaf midrib vein
            px(img, x, y, foliage[3] if dy <= 2 else foliage[2])
        else:
            if dx < 3:
                if dy <= 2 and not right_side:
                    c = foliage[6]
                else:
                    c = foliage[5]
            else:
                if dy <= 2:
                    c = foliage[4]
                else:
                    c = foliage[3] if not right_side else foliage[2]
            px(img, x, y, c)

    # Crisp top-left highlight pixel on lobe & stem entry notch
    px(img, x0 + 1, y0 + 1, foliage[6] if not right_side else foliage[5])
    px(img, x0 + 2, y0 + 1, foliage[6])
    px(img, x0 + 3, y0, foliage[1])


def draw_book_shaped_planter():
    """32x32 px: White ceramic planter opens like a thick book, with ivy rising
    from the central gutter and three broad leaves trailing over ridged page edges."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    ink = PAL["ink"]
    pave = PAL["pavement"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    soil = PAL["soil"]
    fol = PAL["foliage"]

    # Curved open-book page arch profile across x=3..28 (dips at gutter x=15..16)
    def arch_dy(x):
        if x in (15, 16):
            return 3
        if x in (14, 17):
            return 2
        if x in (3, 12, 13, 18, 19, 28):
            return 1
        return 0

    # 1. Soft ground contact shadow following open-book double arch
    for x in range(3, 29):
        yb = 25 + arch_dy(x)
        px(img, x, yb + 1, pave[0])
        px(img, x, yb + 2, pave[1])
    hline(img, 5, 12, 26, ink[0])
    hline(img, 19, 26, 26, ink[0])
    hline(img, 14, 17, 28, ink[0])
    px(img, 2, 26, pave[1])
    px(img, 29, 26, pave[1])

    # 2. Ceramic book cover bottom binding lip (x=2..29)
    for x in range(2, 30):
        ax = max(3, min(28, x))
        dy = arch_dy(ax)
        y_cov = 24 + dy
        if x in (2, 29):
            px(img, x, y_cov, cwhite[0])
            px(img, x, y_cov + 1, white[0])
        else:
            c_top = cwhite[2] if x <= 15 else cwhite[1]
            if x in (15, 16):
                c_top = cwhite[0]
            px(img, x, y_cov, c_top)
            px(img, x, y_cov + 1, white[0])

    # 3. Open-book top plane (white ceramic walls + dark central soil trough)
    for x in range(3, 29):
        dy = arch_dy(x)
        y_top = 7 + dy
        y_rim = 15 + dy
        for y in range(y_top, y_rim + 1):
            if y == y_top or y == y_rim or x in (3, 28):
                px(img, x, y, white[0])
            elif y == y_top + 1:
                px(img, x, y, white[6] if x <= 15 else white[5])
            elif y == y_rim - 1:
                px(img, x, y, white[6] if x <= 14 else (white[3] if x in (15, 16) else white[5]))
            elif x in (4, 5):
                px(img, x, y, white[6] if x == 4 else white[5])
            elif x in (26, 27):
                px(img, x, y, white[4] if x == 26 else white[3])
            else:
                # Hollow planter basin with potting soil concentrated around gutter
                if 7 <= x <= 24 and (y_top + 2) <= y <= (y_rim - 2):
                    if (x + y) % 5 == 0:
                        sc = soil[3]
                    elif (x * 3 + y) % 4 == 0:
                        sc = soil[2]
                    elif x in (14, 15, 16, 17):
                        sc = soil[0]
                    else:
                        sc = soil[1]
                    px(img, x, y, sc)
                else:
                    px(img, x, y, white[4] if x <= 15 else white[3])

    # 4. Thick front & side faces with horizontal ridged page edges
    for x in range(3, 29):
        dy = arch_dy(x)
        y_start = 16 + dy
        y_end = 23 + dy
        for k, y in enumerate(range(y_start, y_end + 1)):
            if x == 3:
                # Ridged outer-left stepped page profile
                px(img, 3, y, white[0] if k % 2 == 0 else white[2])
                if k % 2 == 1:
                    px(img, 2, y, white[0])
            elif x == 28:
                # Ridged outer-right stepped page profile
                px(img, 28, y, white[0])
                if k % 2 == 1:
                    px(img, 29, y, white[0])
                    px(img, 28, y, white[1])
            elif x == 15:
                px(img, x, y, white[1] if k % 2 == 1 else white[0])
            elif x == 16:
                px(img, x, y, white[0])
            elif x < 15:
                # Lit left page block: alternating crisp ceramic page ridges
                if k % 2 == 0:
                    c = white[5] if x <= 11 else white[4]
                else:
                    c = white[2] if x <= 11 else white[1]
                px(img, x, y, c)
            else:
                # Shaded right page block: alternating ceramic page ridges
                if k % 2 == 0:
                    c = white[4] if x <= 23 else white[3]
                else:
                    c = white[1] if x <= 24 else white[0]
                px(img, x, y, c)

    # 5. Ivy rising from the central gutter (x=9..22, y=2..14)
    # Deep background foliage mass in central gutter
    for y in range(6, 15):
        xl = 10 if y >= 8 else 12
        xr = 21 if y >= 8 else 19
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 6:
                px(img, x, y, fol[0])
            else:
                px(img, x, y, fol[1] if (x + y) % 2 == 0 else fol[2])

    # Sculpted overlapping small ivy leaves rising upward from the gutter
    ivy_clusters = [
        # (cx, cy, radius_type, bright_shift)
        (11, 10, 0),
        (20, 10, -1),
        (15, 11, 0),
        (12, 7, 1),
        (19, 7, 0),
        (15, 5, 1),
    ]
    small_leaf = [
        ".###.",
        "#####",
        "#####",
        ".###.",
        "..#..",
    ]
    for cx, cy, shift in ivy_clusters:
        pts = set()
        for dy, row in enumerate(small_leaf):
            for dx, ch in enumerate(row):
                if ch == "#":
                    pts.add((dx, dy))
        x0, y0 = cx - 2, cy - 2
        for dx, dy in pts:
            is_edge = any(
                (dx + ox, dy + oy) not in pts
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                px(img, x0 + dx, y0 + dy, fol[0])
            else:
                idx = 5 + shift if (dx <= 2 and dy <= 2) else 3 + max(0, shift)
                idx = max(2, min(6, idx))
                px(img, x0 + dx, y0 + dy, fol[idx])
        px(img, x0 + 1, y0 + 1, fol[6] if shift >= 0 else fol[5])

    # Central rising ivy shoot tip at very top (y=2..4)
    px(img, 15, 2, fol[0])
    hline(img, 14, 16, 3, fol[0])
    px(img, 15, 3, fol[6])
    px(img, 14, 4, fol[6])
    px(img, 15, 4, fol[5])
    px(img, 16, 4, fol[4])

    # 6. Three vine tendrils + THREE broad leaves trailing over ridged page edges
    # Trailing vine stems from central gutter to each broad leaf
    for sx, sy in ((12, 12), (10, 13), (8, 13), (6, 14)):
        px(img, sx, sy, fol[1])
        px(img, sx, sy - 1, fol[4])
    for sx, sy in ((15, 13), (15, 15), (15, 16)):
        px(img, sx, sy, fol[4])
        px(img, sx + 1, sy, fol[0])
    for sx, sy in ((19, 12), (21, 13), (23, 13), (24, 14)):
        px(img, sx, sy, fol[1])
        px(img, sx, sy - 1, fol[3])

    # Subtle 1px drop shadows cast onto the white ridged pages under each leaf
    for lx, ly in ((3, 14), (12, 17), (21, 14)):
        px(img, lx + 3, ly + 7, cwhite[0])
        px(img, lx + 4, ly + 6, cwhite[0])
        px(img, lx + 5, ly + 5, cwhite[0])

    # Broad Leaf 1 (left page ridges), Leaf 2 (center/gutter ridges), Leaf 3 (right ridges)
    draw_broad_leaf(img, 3, 14, fol, right_side=False)
    draw_broad_leaf(img, 12, 17, fol, right_side=False)
    draw_broad_leaf(img, 21, 14, fol, right_side=True)

    return img


def draw_quill_back_chair():
    """32x48 px: Broad cream quill carved from ash forms the slanting back
    of a walnut chair, with a notched feather edge above a square blue seat."""
    img = Image.new("RGBA", (32, 48), TRANSPARENT)

    ink = PAL["ink"]
    pave = PAL["pavement"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    blue = PAL["blue"]

    # 1. Soft opaque contact shadow under the four chair legs
    rect(img, 6, 41, 25, 45, pave[1])
    hline(img, 5, 26, 44, pave[1])
    hline(img, 5, 26, 45, pave[1])
    hline(img, 6, 9, 46, pave[1])
    hline(img, 22, 25, 46, pave[1])

    rect(img, 8, 41, 23, 44, pave[0])
    hline(img, 6, 9, 45, ink[0])
    hline(img, 22, 25, 45, ink[0])
    hline(img, 10, 12, 41, ink[0])
    hline(img, 19, 21, 41, ink[0])

    # 2. Rear walnut legs (tucked inward & higher in 3/4 view) + side stretchers
    rect(img, 10, 35, 12, 41, wood[0])
    vline(img, 11, 36, 40, wood[2])
    rect(img, 19, 35, 21, 41, wood[0])
    vline(img, 20, 36, 40, wood[1])

    # Side stretchers linking front legs to rear legs
    hline(img, 8, 10, 39, wood[3])
    hline(img, 8, 10, 40, wood[0])
    hline(img, 21, 23, 39, wood[2])
    hline(img, 21, 23, 40, wood[0])

    # 3. Walnut rear backrest posts / curved yoke rail behind seat (y=19..22)
    rect(img, 7, 19, 9, 22, wood[0])
    px(img, 8, 20, wood[4])
    rect(img, 22, 19, 24, 22, wood[0])
    px(img, 23, 20, wood[3])
    rect(img, 9, 20, 22, 22, wood[0])
    hline(img, 9, 22, 21, wood[3])

    # 4. Broad slanting cream quill carved from ash (y=2..20)
    # Row table: y -> (x_left, x_right, spine_x)
    # Includes staggered feather V-notches on left (y=11..12) and right (y=8..9, y=14..15)
    quill_rows = {
        2: (23, 24, 23.5),
        3: (20, 25, 23.0),
        4: (17, 26, 22.2),
        5: (15, 26, 21.4),
        6: (13, 26, 20.6),
        7: (11, 26, 19.8),
        8: (10, 23, 19.0),   # Right feather notch 1 cut
        9: (9, 21, 18.2),    # Right feather notch 1 apex
        10: (8, 25, 17.4),   # Lower barb flares back out
        11: (11, 25, 16.6),  # Left feather notch cut
        12: (12, 25, 15.8),  # Left feather notch apex
        13: (7, 25, 15.0),   # Left lower barb flares out broadly
        14: (6, 21, 14.3),   # Right feather notch 2 cut
        15: (6, 19, 13.6),   # Right feather notch 2 apex
        16: (7, 24, 13.0),   # Right lower barb flares out above blue seat
        17: (8, 23, 12.4),
        18: (9, 21, 11.9),
        19: (10, 18, 11.4),
        20: (10, 14, 11.0),  # Stout carved ash quill shaft entering walnut collar
    }

    quill_pts = set()
    for y, (xl, xr, _) in quill_rows.items():
        for x in range(xl, xr + 1):
            quill_pts.add((x, y))

    for y, (xl, xr, rx) in quill_rows.items():
        sx = int(round(rx))
        for x in range(xl, xr + 1):
            if y == 20:
                is_outline = x in (xl, xr)
            else:
                is_outline = any(
                    (x + ox, y + oy) not in quill_pts
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )

            if is_outline:
                px(img, x, y, cream[0])
            else:
                right_or_bot_bevel = (
                    (x + 1, y) not in quill_pts
                    or (y < 20 and (x, y + 1) not in quill_pts)
                    or (x + 2, y) not in quill_pts and x > sx + 2
                )
                top_left_catch = (
                    (x - 1, y) not in quill_pts or (x, y - 1) not in quill_pts
                ) and x <= sx

                if x == sx and y >= 3:
                    # Raised carved central quill shaft / rachis highlight
                    px(img, x, y, cream[6])
                elif x == sx + 1 and y >= 4:
                    # Carved shadow groove alongside central rachis
                    px(img, x, y, cream[2])
                elif top_left_catch:
                    px(img, x, y, cream[6])
                elif right_or_bot_bevel:
                    # 3D carved ash timber edge thickness
                    px(img, x, y, cream[2] if (x + y) % 2 == 0 else cream[1])
                elif x < sx:
                    # Upper-left feather vane facing top-left light with diagonal barbs
                    c = cream[4] if (x + y) % 3 == 0 else cream[5]
                    px(img, x, y, c)
                else:
                    # Lower-right feather vane with diagonal barb grooves leading to notches
                    if (x - y) % 3 == 0:
                        c = cream[2]
                    elif x - sx <= 3:
                        c = cream[4]
                    else:
                        c = cream[3]
                    px(img, x, y, c)

    # Carved walnut socket collar anchoring the base of the ash quill shaft
    rect(img, 9, 20, 15, 21, wood[0])
    hline(img, 10, 12, 20, wood[5])
    hline(img, 13, 14, 20, wood[3])

    # 5. Square blue upholstered seat in 3/4 top-down view (y=21..32, x=5..26)
    for y in range(21, 33):
        xl = 6 if y <= 24 else 5
        xr = 25 if y <= 24 else 26
        for x in range(xl, xr + 1):
            if y in (21, 32) or x in (xl, xr):
                px(img, x, y, blue[0])
            elif y == 22:
                px(img, x, y, blue[5] if x <= 19 else blue[4])
            elif y <= 28:
                # Top plane of square blue cushion
                if x == xl + 1:
                    c = blue[5]
                elif x == xr - 1:
                    c = blue[2]
                elif (x - 6) + (y - 22) * 2 < 14:
                    c = blue[4]
                else:
                    c = blue[3]
                px(img, x, y, c)
            elif y == 29:
                # Stitched front cushion piping ridge
                px(img, x, y, blue[5] if x <= 14 else (blue[4] if x <= 21 else blue[3]))
            elif y == 30:
                # Front face of blue cushion (depth)
                px(img, x, y, blue[2] if x <= 17 else blue[1])
            else:
                # Shaded lower roll of blue cushion (y=31)
                px(img, x, y, blue[1])

    # Subtle tufted upholstery dimples on square blue seat top plane
    for tx, ty in ((11, 24), (20, 24), (11, 27), (20, 27)):
        px(img, tx, ty, blue[2])
        px(img, tx + 1, ty + 1, blue[5])

    # 6. Walnut front seat frame/apron (y=33..35) & front walnut legs (y=35..45)
    rect(img, 5, 33, 26, 35, wood[0])
    hline(img, 6, 16, 33, wood[5])
    hline(img, 17, 25, 33, wood[3])
    hline(img, 6, 8, 34, wood[4])
    hline(img, 9, 22, 34, wood[2])
    hline(img, 23, 25, 34, wood[3])
    hline(img, 10, 21, 33, wood[4])

    # Front-left walnut leg (x=5..8, y=35..45)
    rect(img, 5, 35, 8, 45, wood[0])
    vline(img, 6, 35, 44, wood[5])
    vline(img, 7, 35, 44, wood[3])
    px(img, 6, 42, wood[6])
    px(img, 7, 42, wood[4])
    px(img, 6, 44, wood[4])
    px(img, 7, 44, wood[2])

    # Front-right walnut leg (x=23..26, y=35..45)
    rect(img, 23, 35, 26, 45, wood[0])
    vline(img, 24, 35, 44, wood[4])
    vline(img, 25, 35, 44, wood[2])
    px(img, 24, 42, wood[5])
    px(img, 25, 42, wood[3])
    px(img, 24, 44, wood[3])
    px(img, 25, 44, wood[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-rolling-folio-desk", (48, 32), draw_rolling_folio_desk()),
        ("fa-library-book-shaped-planter", (32, 32), draw_book_shaped_planter()),
        ("fa-library-quill-back-chair", (32, 48), draw_quill_back_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()