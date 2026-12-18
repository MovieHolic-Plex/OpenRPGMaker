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
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height and rgba is not None:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, rgba)


def stamp_grid(img, ox, oy, rows, cmap, mask_fn=None):
    for dy, row in enumerate(rows):
        y = oy + dy
        for dx, ch in enumerate(row):
            if ch == "." or ch == " ":
                continue
            x = ox + dx
            if mask_fn is not None and not mask_fn(x, y):
                continue
            put_px(img, x, y, cmap[ch])


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected mode RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_cork_stopper_hopper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    C = PAL["cedar"]
    CR = PAL["cream"]
    ST = PAL["steel"]
    INK = PAL["ink"]

    # Soft opaque contact shadow beneath tapered hopper base & corner feet
    hline(img, 5, 27, 29, DW[0])
    hline(img, 6, 26, 30, INK[0])
    hline(img, 5, 9, 30, DW[0])
    hline(img, 22, 27, 30, INK[0])

    # Outer hopper horizontal bounds tapering inward from upper flare down to base
    def hopper_bounds(y):
        if y <= 2:
            return (4, 27)
        if y <= 3:
            return (3, 28)
        if y <= 11:
            return (2, 29)
        if y <= 16:
            return (3, 28)
        if y <= 21:
            return (4, 27)
        return (5, 26)

    # Deep U-shaped front scoop floor coordinate (wood rim starts at y_scoop(x))
    def y_scoop(x):
        if x < 8 or x > 23:
            return 14
        table = {
            8: 15, 23: 15,
            9: 17, 22: 17,
            10: 19, 21: 19,
            11: 21, 20: 21,
            12: 22, 19: 22,
            13: 23, 14: 23, 15: 23, 16: 23, 17: 23, 18: 23,
        }
        return table[x]

    # 1. Back top plane of wooden hopper (y=2..6)
    hline(img, 4, 27, 2, W[0])
    put_px(img, 3, 3, W[0])
    put_px(img, 28, 3, W[0])
    for x in range(4, 28):
        put_px(img, x, 3, W[6] if x < 18 else W[5])
        put_px(img, x, 4, W[5] if x < 20 else W[4])
        put_px(img, x, 5, W[4] if x < 17 else W[3])
    # Subtle wood grain & corner joinery on top plane
    hline(img, 8, 12, 4, W[6])
    hline(img, 19, 23, 3, W[4])
    vline(img, 6, 3, 5, W[2])
    vline(img, 25, 3, 5, W[2])
    hline(img, 6, 25, 6, W[0])

    # 2. Deep interior back cavity behind cork pile (y=7..23)
    for y in range(7, 24):
        xl, xr = hopper_bounds(y)
        for x in range(xl + 2, xr - 1):
            put_px(img, x, y, DW[1] if (y % 4 != 0) else DW[0])

    # Mask for cork cavity (tucked beneath sloping sides & exposed in front scoop)
    def in_cork_cavity(x, y):
        if y < 6 or y >= y_scoop(x):
            return False
        if y <= 9:
            return 6 <= x <= 25
        if y <= 13:
            return 6 <= x <= 25
        return 8 <= x <= 23

    # Chunky tapered cork stamps (shaded dark-to-light from cedar & cream ramps)
    cmap_back = {
        "o": C[0], "1": C[1], "2": C[2], "3": C[3], "4": C[4], "5": C[5],
    }
    cmap_mid = {
        "o": C[0], "1": C[2], "2": C[3], "3": C[4], "4": C[5], "5": C[6],
    }
    cmap_front = {
        "o": C[0], "1": C[2], "2": C[3], "3": C[4], "4": C[5], "5": C[6], "6": CR[4],
    }

    # Horizontal right-tapered cork (6x5)
    cork_hr = [
        ".oooo.",
        "o5543o",
        "o4342o",
        "o2211o",
        ".oooo.",
    ]
    # Horizontal left-tapered cork (6x5)
    cork_hl = [
        ".oooo.",
        "o3455o",
        "o2424o",
        "o1122o",
        ".oooo.",
    ]
    # Upright downward-tapered stopper frustum (6x5)
    cork_up = [
        "oooooo",
        "o5543o",
        "o4342o",
        ".o32o.",
        ".oooo.",
    ]
    # Diagonal tilted chunky tapered cork (6x5)
    cork_diag_r = [
        "oooo..",
        "o543o.",
        "o4342o",
        ".o221o",
        "..ooo.",
    ]
    cork_diag_l = [
        "..oooo",
        ".o454o",
        "o3423o",
        "o122o.",
        ".ooo..",
    ]
    # End-on circular cork top showing concentric bevel & pore (5x5)
    cork_end = [
        ".ooo.",
        "o554o",
        "o524o",
        "o332o",
        ".ooo.",
    ]
    # Bright hero front tapered cork (6x5)
    cork_hero = [
        ".oooo.",
        "o6554o",
        "o5353o",
        "o3221o",
        ".oooo.",
    ]

    # Base cork fill so deep gaps read as recessed shaded corks
    for y in range(7, 23):
        for x in range(6, 26):
            if in_cork_cavity(x, y):
                put_px(img, x, y, C[1] if (x + y) % 3 else C[0])

    # Back tier of corks tucked directly beneath the sloping sides
    stamp_grid(img, 5, 6, cork_hr, cmap_back, in_cork_cavity)
    stamp_grid(img, 10, 6, cork_diag_l, cmap_back, in_cork_cavity)
    stamp_grid(img, 15, 6, cork_hr, cmap_back, in_cork_cavity)
    stamp_grid(img, 20, 6, cork_hl, cmap_back, in_cork_cavity)

    # Upper-mid tier of corks
    stamp_grid(img, 6, 9, cork_diag_r, cmap_back, in_cork_cavity)
    stamp_grid(img, 11, 8, cork_up, cmap_mid, in_cork_cavity)
    stamp_grid(img, 16, 9, cork_diag_l, cmap_mid, in_cork_cavity)
    stamp_grid(img, 20, 9, cork_end, cmap_back, in_cork_cavity)

    # Mid-front tier bulging toward the scooped opening
    stamp_grid(img, 7, 12, cork_hl, cmap_mid, in_cork_cavity)
    stamp_grid(img, 13, 11, cork_end, cmap_front, in_cork_cavity)
    stamp_grid(img, 17, 12, cork_hr, cmap_mid, in_cork_cavity)

    # Front exposed jumble inside the deep scooped cutout
    stamp_grid(img, 8, 15, cork_diag_r, cmap_front, in_cork_cavity)
    stamp_grid(img, 18, 15, cork_diag_l, cmap_mid, in_cork_cavity)
    stamp_grid(img, 13, 14, cork_hero, cmap_front, in_cork_cavity)
    stamp_grid(img, 10, 18, cork_hr, cmap_front, in_cork_cavity)
    stamp_grid(img, 16, 18, cork_up, cmap_front, in_cork_cavity)
    stamp_grid(img, 13, 19, cork_end, cmap_front, in_cork_cavity)

    # Ambient shadow cast onto corks right under back rim & inner sloping sides
    for x in range(7, 25):
        if in_cork_cavity(x, 7):
            put_px(img, x, 7, C[0] if x in (7, 8, 23, 24) else C[1])
    for y in range(7, 14):
        put_px(img, 7, y, C[1])
        put_px(img, 24, y, C[0])

    # 3. Sloping left & right wooden hopper side walls (y=4..14)
    # Left side wall sloping forward & downward from back rim (y=4) to front shoulder (y=14)
    for y in range(4, 15):
        xl, xr = hopper_bounds(y)
        put_px(img, xl, y, W[0])
        # Sloping top bevel of left wall (3px wide, brightest at upper-back, stepping down)
        top_shade = W[6] if y < 8 else (W[5] if y < 12 else W[4])
        mid_shade = W[5] if y < 9 else (W[4] if y < 13 else W[3])
        put_px(img, xl + 1, y, top_shade)
        put_px(img, xl + 2, y, mid_shade)
        # Angled inner hopper baffle sloping inward over edge of corks
        in_x = 6 if y < 11 else 7
        for bx in range(xl + 3, in_x):
            put_px(img, bx, y, W[3] if y < 10 else W[2])
        put_px(img, in_x, y, W[0])

        # Right side wall sloping forward & downward (shaded darker on right)
        put_px(img, xr, y, W[0])
        r_top = W[5] if y < 7 else (W[4] if y < 11 else W[3])
        r_outer = W[3] if y < 9 else W[2]
        put_px(img, xr - 2, y, r_top)
        put_px(img, xr - 1, y, r_outer)
        rin_x = 25 if y < 11 else 24
        for bx in range(rin_x + 1, xr - 2):
            put_px(img, bx, y, W[2] if y < 10 else W[1])
        put_px(img, rin_x, y, W[0])

    # Diagonal step lines on sloping side rims to emphasize downward slope
    put_px(img, 4, 7, W[4])
    put_px(img, 4, 11, W[3])
    put_px(img, 27, 7, W[2])
    put_px(img, 27, 11, W[1])

    # 4. Front face of tapered wooden bin with deep U-shaped scooped cutout (y=14..27)
    for y in range(14, 28):
        xl, xr = hopper_bounds(y)
        for x in range(xl, xr + 1):
            ys = y_scoop(x)
            if y < ys:
                continue
            # Outer left/right tapered silhouette outlines & bottom rim outline
            if x == xl or x == xr or y == 27:
                put_px(img, x, y, W[0])
                continue
            # Top horizontal shoulder edge on left (x<8) and right (x>23)
            if y == 14 and (x <= 8 or x >= 23):
                put_px(img, x, y, W[0])
                continue
            # Carved U-scoop rim outline & upward-facing lit wood thickness bevel
            if y == ys:
                put_px(img, x, y, W[0])
                continue
            if y == ys + 1 and 8 <= x <= 23:
                if 11 <= x <= 19:
                    put_px(img, x, y, W[6] if x <= 16 else W[5])
                elif x < 11:
                    put_px(img, x, y, W[4])
                else:
                    put_px(img, x, y, W[3])
                continue

            # Front wooden planks with top-left lighting & plank seams
            if y == 15 and (x < 8 or x > 23):
                put_px(img, x, y, W[5] if x < 8 else W[3])
            elif y in (19, 24):
                # Horizontal plank joint groove
                put_px(img, x, y, DW[2] if x < 16 else DW[1])
            else:
                if x == xl + 1:
                    put_px(img, x, y, W[5] if y < 22 else W[4])
                elif x == xr - 1:
                    put_px(img, x, y, DW[2])
                elif x < 13:
                    put_px(img, x, y, W[4] if (y != 20) else W[5])
                elif x < 20:
                    put_px(img, x, y, W[3] if (y != 25) else W[4])
                else:
                    put_px(img, x, y, W[2])

    # Subtle wood grain details & iron corner brackets on lower hopper front
    hline(img, 6, 8, 17, W[3])
    hline(img, 23, 25, 17, DW[2])
    hline(img, 9, 13, 25, W[4])
    hline(img, 18, 22, 26, DW[2])

    # Small dark-steel corner straps at base (x=6..7 and x=24..25, y=25..26)
    put_px(img, 6, 25, ST[0])
    put_px(img, 7, 25, ST[3])
    put_px(img, 6, 26, ST[2])
    put_px(img, 7, 26, ST[1])

    put_px(img, 24, 25, ST[2])
    put_px(img, 25, 25, ST[0])
    put_px(img, 24, 26, ST[1])
    put_px(img, 25, 26, ST[0])

    # 5. Short sturdy corner feet at y=28..29
    # Left foot (x=5..9)
    put_px(img, 5, 28, W[0])
    put_px(img, 6, 28, W[4])
    put_px(img, 7, 28, W[3])
    put_px(img, 8, 28, W[2])
    put_px(img, 9, 28, W[0])
    hline(img, 5, 9, 29, W[0])

    # Right foot (x=22..26)
    put_px(img, 22, 28, W[0])
    put_px(img, 23, 28, W[2])
    put_px(img, 24, 28, W[1])
    put_px(img, 25, 28, DW[2])
    put_px(img, 26, 28, W[0])
    hline(img, 22, 26, 29, W[0])

    # Dark under-bin clearance shadow between feet
    hline(img, 10, 21, 28, DW[0])

    return img


def draw_paste_roller_slab():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    KU = PAL["kuro"]
    WH = PAL["white"]
    CO = PAL["concrete"]
    INK = PAL["ink"]
    RT = PAL["rooftile"]
    NV = PAL["navy"]

    # Violet paste shades (strictly from palette ramps)
    VP0 = INK[0]   # #1a1226 dark violet outline
    VP1 = INK[1]   # #2b203f deep violet crease
    VP2 = RT[1]    # #562945 rich plum-violet core
    VP3 = INK[2]   # #3d2f52 dark royal violet
    VP4 = CO[1]    # #544c68 mid dusty violet
    VP5 = WH[0]    # #6e6a84 soft violet-lavender
    VP6 = NV[5]    # #8690c4 bright lavender crest
    VP7 = WH[3]    # #d0ccd4 glossy specular glint

    # 1. Soft opaque contact shadow under the low slate slab (y=14..15)
    hline(img, 3, 45, 14, KU[0])
    hline(img, 5, 44, 15, INK[0])

    # 2. Low slate slab in 3/4 top-down view (x=2..44, y=3..13)
    # Top outline & chamfered back corners
    hline(img, 4, 42, 3, KU[0])
    put_px(img, 3, 4, KU[0])
    put_px(img, 43, 4, KU[0])

    # Top horizontal plane of slate slab (y=4..9)
    for y in range(4, 10):
        xl = 3 if y == 4 else 2
        xr = 43 if y == 4 else 44
        put_px(img, xl, y, KU[0])
        put_px(img, xr, y, KU[0])
        for x in range(xl + 1, xr):
            if y == 4:
                put_px(img, x, y, KU[5] if x < 28 else KU[4])
            elif x == xl + 1:
                put_px(img, x, y, KU[5] if y < 8 else KU[4])
            elif x == xr - 1:
                put_px(img, x, y, KU[2])
            else:
                put_px(img, x, y, KU[4] if x < 24 else KU[3])

    # Natural chiseled slate surface texture on exposed left & right slab margins
    hline(img, 4, 6, 6, KU[5])
    put_px(img, 5, 8, KU[3])
    hline(img, 40, 42, 7, KU[2])
    put_px(img, 41, 5, KU[4])

    # Front chiseled top bevel edge of slate slab (y=10)
    put_px(img, 2, 10, KU[0])
    put_px(img, 44, 10, KU[0])
    for x in range(3, 44):
        if x in (5, 40):
            put_px(img, x, 10, KU[3])
        elif x < 25:
            put_px(img, x, 10, KU[5])
        else:
            put_px(img, x, 10, KU[4])

    # Front vertical thickness face of low slate slab (y=11..13)
    for y in range(11, 13):
        put_px(img, 2, y, KU[0])
        put_px(img, 44, y, KU[0])
        for x in range(3, 44):
            if y == 11:
                c = KU[3] if x < 18 else (KU[2] if x < 35 else KU[1])
            else:
                c = KU[2] if x < 15 else KU[1]
            put_px(img, x, y, c)
    # Slate cleavage strata lines on front vertical slab face
    hline(img, 4, 7, 11, KU[4])
    hline(img, 29, 34, 11, KU[1])
    hline(img, 11, 16, 12, KU[1])
    hline(img, 3, 43, 13, KU[0])

    # 3. Thick violet sheet of paste spread across the slab (x=6..40, y=4..11)
    # Back & side sheet body (visible left and right of roller, plus under/ahead)
    hline(img, 8, 12, 4, VP0)
    hline(img, 35, 38, 4, VP0)

    # Row y=5..7 flat rolled violet paste sheet with thick rounded outer edges
    for y in range(5, 8):
        xl = 7 if y == 5 else 6
        xr = 39 if y == 5 else 40
        put_px(img, xl, y, VP0)
        put_px(img, xr, y, VP0)
        for x in range(xl + 1, xr):
            if y == 5 and x < 12:
                put_px(img, x, y, VP6 if x < 10 else VP5)
            elif y == 5 and x > 34:
                put_px(img, x, y, VP4 if x < 38 else VP3)
            elif x == xl + 1:
                put_px(img, x, y, VP6 if y == 6 else VP5)
            elif x == xr - 1:
                put_px(img, x, y, VP2)
            elif y == 6 and 11 <= x <= 35:
                # Deep pressed indentation shadow right beneath roller
                put_px(img, x, y, VP1)
            elif y == 7 and 10 <= x <= 36:
                # Pressed paste trough curving upward into back of front curl
                put_px(img, x, y, VP3 if x < 26 else VP1)
            else:
                put_px(img, x, y, VP5 if x < 13 else VP4)

    # Thick left/right paste thickness edge at y=8..9
    put_px(img, 6, 8, VP0)
    put_px(img, 40, 8, VP0)
    put_px(img, 7, 9, VP0)
    put_px(img, 39, 9, VP0)

    # Raised curl of violet paste pushed along its entire front edge (x=7..39, y=8..11)
    # Row y=8: plump raised top crest of the paste curl catching top-left light
    for x in range(7, 40):
        if x in (7, 39):
            put_px(img, x, 8, VP4 if x == 7 else VP3)
        elif x in (13, 14, 15, 22, 23):
            put_px(img, x, 8, VP7)  # glossy wet paste highlight
        elif x < 29:
            put_px(img, x, 8, VP6)
        elif x < 36:
            put_px(img, x, 8, VP5)
        else:
            put_px(img, x, 8, VP4)

    # Row y=9: rounded curl rollover & spiral end-tucks showing curled lip
    for x in range(8, 39):
        if x in (8, 9):
            # Left spiral curl tuck
            put_px(img, x, 9, VP6 if x == 8 else VP1)
        elif x in (37, 38):
            # Right spiral curl tuck
            put_px(img, x, 9, VP1 if x == 37 else VP3)
        elif x in (11, 12, 18, 19, 20, 27, 28, 34, 35):
            # Overhanging curl lip shadow crease
            put_px(img, x, 9, VP1)
        elif x < 25:
            put_px(img, x, 9, VP4)
        else:
            put_px(img, x, 9, VP2)

    # Row y=10: thick lower belly of raised paste curl bulging over slab lip
    put_px(img, 8, 10, VP0)
    put_px(img, 38, 10, VP0)
    for x in range(9, 38):
        if x in (9, 10, 36, 37):
            put_px(img, x, 10, VP2 if x < 15 else VP1)
        elif x < 22:
            put_px(img, x, 10, VP2)
        elif x < 32:
            put_px(img, x, 10, VP3)
        else:
            put_px(img, x, 10, VP1)

    # Row y=11: undulating bottom outline of overhanging paste curl + cast shadow on slab
    hline(img, 9, 11, 11, VP0)
    hline(img, 12, 34, 11, VP0)
    hline(img, 35, 37, 11, VP0)
    # Extra 1px thick curl overhang wave in center-front (x=14..31)
    for x in range(14, 32):
        put_px(img, x, 10, VP4 if x < 21 else VP2)
    hline(img, 10, 36, 12, KU[1])  # shadow cast by overhanging curl onto front of slab

    # 4. Heavy white stone roller resting across the paste sheet (x=11..35, y=1..6)
    # Top & bottom dark stone silhouette outlines
    hline(img, 12, 34, 1, CO[0])
    hline(img, 12, 34, 6, VP0)
    vline(img, 11, 2, 5, CO[0])
    vline(img, 35, 2, 5, CO[0])

    # Foreshortened 3/4 left circular stone end-cap (x=12..14, y=2..5)
    put_px(img, 12, 2, WH[5])
    put_px(img, 13, 2, WH[4])
    put_px(img, 12, 3, WH[3])
    put_px(img, 13, 3, WH[1])  # carved stone center dimple
    put_px(img, 12, 4, WH[3])
    put_px(img, 13, 4, WH[2])
    put_px(img, 12, 5, WH[1])
    put_px(img, 13, 5, WH[1])

    # Bright bevel rim where left end-cap meets cylindrical stone barrel (x=14)
    put_px(img, 14, 2, WH[6])
    put_px(img, 14, 3, WH[6])
    put_px(img, 14, 4, WH[4])
    put_px(img, 14, 5, WH[2])

    # Cylindrical heavy white stone barrel (x=15..34, y=2..5)
    for x in range(15, 35):
        if x == 34:
            # Curved right end bevel shaded darker
            put_px(img, x, 2, WH[4])
            put_px(img, x, 3, WH[3])
            put_px(img, x, 4, WH[1])
            put_px(img, x, 5, WH[0])
        else:
            put_px(img, x, 2, WH[6] if x < 29 else WH[5])
            put_px(img, x, 3, WH[5] if x < 26 else WH[4])
            put_px(img, x, 4, WH[3] if x < 27 else WH[2])
            put_px(img, x, 5, WH[1] if x < 29 else WH[0])

    # Subtle carved stone mineral grain speckles across roller barrel
    put_px(img, 18, 3, WH[3])
    put_px(img, 23, 2, WH[5])
    put_px(img, 27, 3, WH[3])
    put_px(img, 20, 4, WH[4])
    put_px(img, 31, 4, WH[1])

    # Small squeezed beads of violet paste at roller ends where heavy stone sinks in
    put_px(img, 11, 6, VP5)
    put_px(img, 35, 6, VP3)

    return img


def draw_chamomile_clump():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    FO = PAL["foliage"]
    WH = PAL["white"]
    YE = PAL["yellow"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow beneath compact foliage mound (y=28..30)
    hline(img, 6, 26, 28, FO[0])
    hline(img, 5, 27, 29, FO[0])
    hline(img, 8, 25, 29, INK[0])
    hline(img, 8, 24, 30, INK[0])

    # 2. Compact mound of feathery green leaves (y=11..28, x=2..29)
    # Base interior cushion volume (kept inside perimeter so feathery sprigs define outline)
    for y in range(13, 28):
        dy = (y - 20.5) / 7.8
        half_w = int(math.sqrt(max(0.0, 1.0 - dy * dy)) * 11.5)
        cx = 16
        for x in range(cx - half_w, cx + half_w + 1):
            if y < 17:
                c = FO[3] if x < 17 else FO[2]
            elif y < 23:
                c = FO[2] if x < 18 else FO[1]
            else:
                c = FO[1]
            put_px(img, x, y, c)

    # Helper to draw a pinnate feathery chamomile leaf frond with crisp leaflets
    def draw_frond(x0, y0, dx, dy, length, tip_col, mid_col, base_col):
        px_list = []
        for i in range(length):
            fx = int(round(x0 + dx * i))
            fy = int(round(y0 + dy * i))
            c = base_col if i == 0 else (tip_col if i >= length - 2 else mid_col)
            px_list.append((fx, fy, c))
            # Fine opposing feathery pinnae (side leaflets) every other step
            if 1 <= i <= length - 2 and i % 2 == 1:
                nx = int(round(-dy))
                ny = int(round(dx))
                px_list.append((fx + nx, fy + ny, tip_col if i > 1 else mid_col))
                px_list.append((fx - nx, fy - ny, mid_col if i > 1 else base_col))
        # Dark foliage[0] outline around exterior transparent neighbors first
        for fx, fy, _ in px_list:
            for ox, oy in ((fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)):
                if 0 <= ox < 32 and 0 <= oy < 32 and img.getpixel((ox, oy))[3] == 0:
                    put_px(img, ox, oy, FO[0])
        for fx, fy, c in px_list:
            put_px(img, fx, fy, c)

    # Back & outer perimeter feathery sprigs (radiating out to give ferny silhouette)
    outer_fronds = [
        # Left feathery fringe
        (8, 16, -1.0, -0.3, 5, FO[5], FO[4], FO[3]),
        (7, 20, -1.0, 0.2, 5, FO[5], FO[3], FO[2]),
        (8, 24, -1.0, 0.4, 5, FO[4], FO[3], FO[2]),
        # Upper crown feathery sprigs
        (11, 14, -0.5, -0.9, 4, FO[6], FO[5], FO[3]),
        (16, 13, 0.0, -1.0, 4, FO[5], FO[4], FO[3]),
        (20, 14, 0.6, -0.8, 4, FO[5], FO[4], FO[2]),
        # Right feathery fringe (shaded darker on right)
        (23, 17, 1.0, -0.2, 5, FO[4], FO[3], FO[2]),
        (24, 21, 1.0, 0.2, 5, FO[4], FO[3], FO[1]),
        (23, 24, 0.9, 0.5, 5, FO[3], FO[2], FO[1]),
        # Front-bottom drooping feathery fronds overhanging contact shadow
        (10, 24, -0.4, 0.9, 4, FO[4], FO[3], FO[1]),
        (14, 24, -0.1, 1.0, 4, FO[4], FO[3], FO[2]),
        (18, 24, 0.2, 1.0, 4, FO[4], FO[2], FO[1]),
        (21, 24, 0.5, 0.8, 4, FO[3], FO[2], FO[1]),
    ]
    for params in outer_fronds:
        draw_frond(*params)

    # Ensure entire outer boundary of mound has unbroken foliage[0] outline
    mound_copy = img.copy()
    for y in range(9, 29):
        for x in range(1, 31):
            if mound_copy.getpixel((x, y))[3] == 0:
                continue
            if mound_copy.getpixel((x, y)) in (FO[0], INK[0]):
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < 32 and 0 <= ny < 32 and mound_copy.getpixel((nx, ny))[3] == 0:
                    put_px(img, x, y, FO[0])
                    break

    # Layer crisp interior feathery leaf clusters across top & front of mound
    inner_clusters = [
        # Sunlit upper-left & center-top feathery fronds
        (15, 16, -0.7, -0.6, 4, FO[6], FO[5], FO[3]),
        (17, 17, 0.5, -0.7, 4, FO[5], FO[4], FO[2]),
        (15, 19, -0.3, 0.8, 4, FO[6], FO[5], FO[3]),
        # Plush front-center & right-center feathery leaf layers
        (18, 20, -0.6, 0.7, 5, FO[5], FO[4], FO[2]),
        (19, 20, 0.7, 0.6, 5, FO[5], FO[3], FO[2]),
        (16, 22, 0.1, 0.9, 4, FO[5], FO[4], FO[2]),
        (22, 21, 0.6, 0.7, 4, FO[4], FO[3], FO[1]),
    ]
    for x0, y0, dx, dy, length, tip_col, mid_col, base_col in inner_clusters:
        for i in range(length):
            fx = int(round(x0 + dx * i))
            fy = int(round(y0 + dy * i))
            # Keep interior fronds inside the outlined bush margin
            if img.getpixel((fx, fy))[3] == 255 and img.getpixel((fx, fy)) != FO[0]:
                put_px(img, fx, fy + 1, FO[1])  # dark crevice under frond
                put_px(img, fx, fy, tip_col if i >= length - 2 else mid_col)
                if i % 2 == 1:
                    nx, ny = int(round(-dy)), int(round(dx))
                    if img.getpixel((fx + nx, fy + ny)) != FO[0]:
                        put_px(img, fx + nx, fy + ny, tip_col)
                    if img.getpixel((fx - nx, fy - ny)) != FO[0]:
                        put_px(img, fx - nx, fy - ny, base_col)

    # 3. Slender green stems rising to the three uneven flower heights
    # Stem 1 -> high upper-left bloom (x=12, y=10..15)
    vline(img, 11, 10, 14, FO[0])
    vline(img, 12, 10, 15, FO[5])
    vline(img, 13, 10, 15, FO[3])
    vline(img, 14, 11, 14, FO[0])

    # Stem 2 -> medium mid-right bloom (arching up to x=23, y=15..19)
    for sy, sx in ((19, 20), (18, 21), (17, 22), (16, 23)):
        put_px(img, sx - 1, sy, FO[0])
        put_px(img, sx, sy, FO[4])
        put_px(img, sx + 1, sy, FO[2])
        put_px(img, sx + 2, sy, FO[0])

    # Stem 3 -> low front-left bloom (tucked at x=10, y=21..24)
    vline(img, 9, 21, 24, FO[2])
    vline(img, 10, 21, 24, FO[4])
    vline(img, 11, 21, 24, FO[1])

    # 4. Three white daisy heads with domed yellow centers at clearly uneven heights
    flower_cmap = {
        "o": WH[0],  # #6e6a84 white ramp darkest outline
        "1": WH[1],  # #9490a4 petal shadow / under-dome crease
        "2": WH[2],  # #b4b0be shaded petal
        "3": WH[3],  # #d0ccd4 mid petal
        "4": WH[4],  # #e4e0e2 lit petal
        "5": WH[5],  # #f2eeea bright petal
        "6": WH[6],  # #fcfaf4 top-left highlight petal
        "y": YE[0],  # #4a3020 yellow ramp darkest outline
        "k": YE[1],  # #7a5420 dark amber dome rim
        "a": YE[2],  # #aa8024 shaded golden dome
        "b": YE[3],  # #d4ac38 mid golden dome
        "c": YE[4],  # #ecd060 bright yellow dome
        "d": YE[5],  # #f8eca0 top-left dome apex highlight
    }

    # Flower 1: Highest bloom (top at y=2, ox=5, oy=2, size 15x10)
    daisy_high = [
        "...oo.ooo.oo...",
        ".oo66o665o54oo.",
        "o6655kddcbk443o",
        "o654kddcbcbk33o",
        ".o43kcbcbcay2o.",
        "o5431ycbaay122o",
        "o43241yyyy1321o",
        ".oo354o43o32oo.",
        "...o43o32o2o...",
        "....oo.oo.o....",
    ]

    # Flower 2: Medium-height bloom on right (top at y=8, ox=17, oy=8, size 14x10)
    daisy_mid = [
        "..oo.ooo.oo...",
        ".o65o654o43oo.",
        "o654kddcbk332o",
        "o543kdcbcbk32o",
        ".o32kcbcbaay2o",
        "o4321ycbaay12o",
        "o33231yyyy121o",
        ".oo343o32o21o.",
        "...o32o32o1o..",
        "....oo.oo.o...",
    ]

    # Flower 3: Lowest bloom on front-left slope (top at y=14, ox=3, oy=14, size 14x9)
    daisy_low = [
        "..oo.ooo.oo...",
        ".o66o655o44oo.",
        "o654kddcbk432o",
        "o543kdcbcbk32o",
        ".o42kcbcbay2o.",
        "o5421ycbaay22o",
        "o43241yyyy131o",
        ".oo443o43o32o.",
        "...ooo.oo.oo..",
    ]

    stamp_grid(img, 5, 2, daisy_high, flower_cmap)
    stamp_grid(img, 17, 8, daisy_mid, flower_cmap)
    stamp_grid(img, 3, 14, daisy_low, flower_cmap)

    # Tiny overlapping feathery green leaflet tips hugging lower stem/mound junction
    put_px(img, 15, 13, FO[5])
    put_px(img, 16, 12, FO[6])
    put_px(img, 17, 19, FO[5])
    put_px(img, 16, 20, FO[4])

    return img


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Maintain ImageDraw reference compatibility while drawing crisp non-AA pixels
    _ = ImageDraw

    sprites = [
        ("fa-cork-stopper-hopper", (32, 32), draw_cork_stopper_hopper),
        ("fa-paste-roller-slab", (48, 16), draw_paste_roller_slab),
        ("fa-chamomile-clump", (32, 32), draw_chamomile_clump),
    ]

    for sprite_id, (w, h), builder in sprites:
        img = builder()
        validate_sprite(img, w, h)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()