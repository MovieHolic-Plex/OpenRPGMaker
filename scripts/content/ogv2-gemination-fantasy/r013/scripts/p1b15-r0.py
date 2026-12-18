import math
import os
import random
import sys
from PIL import Image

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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    if 0 <= y < h:
        for x in range(max(0, x0), min(w - 1, x1) + 1):
            px[x, y] = color


def vline(px, w, h, x, y0, y1, color):
    if 0 <= x < w:
        for y in range(max(0, y0), min(h - 1, y1) + 1):
            px[x, y] = color


def fill_rect(px, w, h, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(h - 1, y1) + 1):
        for x in range(max(0, x0), min(w - 1, x1) + 1):
            px[x, y] = color


def validate_image(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_w, idx // expected_w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % expected_w, idx // expected_w
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_salvage_pontoon():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    yel = PAL["yellow"]
    stl = PAL["steel"]
    wod = PAL["wood"]
    ora = PAL["orange"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    hline(px, w, h, 8, 40, 25, asp[0])
    hline(px, w, h, 6, 42, 26, pav[0])
    hline(px, w, h, 7, 41, 26, asp[0])
    hline(px, w, h, 9, 36, 27, pav[0])
    hline(px, w, h, 9, 19, 27, asp[0])
    hline(px, w, h, 26, 36, 27, asp[0])

    for wx in (10, 27):
        set_px(px, w, h, wx - 1, 28, pav[0])
        hline(px, w, h, wx + 8, wx + 9, 28, asp[0])
        hline(px, w, h, wx - 1, wx + 9, 29, pav[0])
        hline(px, w, h, wx, wx + 8, 29, asp[0])

    # 2. Mustard-yellow cylindrical pontoon body (x=3..44, y=7..24)
    # Left end (x=3..7): snub aft bulkhead cap; Right end (x=36..44): rounded hemispherical front end
    bounds = {}
    bounds[3] = (11, 20)
    bounds[4] = (9, 22)
    bounds[5] = (8, 23)
    bounds[6] = (8, 23)
    for x in range(7, 37):
        bounds[x] = (7, 24)
    bounds[37] = (8, 23)
    bounds[38] = (8, 23)
    bounds[39] = (9, 22)
    bounds[40] = (10, 21)
    bounds[41] = (11, 20)
    bounds[42] = (12, 19)
    bounds[43] = (13, 18)
    bounds[44] = (14, 17)

    # Fill body shading by cylindrical height + top-left lighting
    for x in range(3, 45):
        yt, yb = bounds[x]
        for y in range(yt, yb + 1):
            # Top plane (y=8..13) vs front curved face (y=14..23)
            if y == 8:
                col = yel[3] if x <= 36 else yel[2]
            elif y == 9:
                col = yel[4] if x <= 35 else yel[3]
            elif y in (10, 11):
                if (6 <= x <= 29 and y == 10) or (7 <= x <= 23 and y == 11):
                    col = yel[5]
                elif 36 <= x <= 39:
                    col = yel[5] if (x <= 38 and y == 10) else yel[4]
                elif x <= 40:
                    col = yel[4]
                else:
                    col = yel[3]
            elif y in (12, 13):
                col = yel[4] if x <= 31 else (yel[3] if x <= 41 else yel[2])
            elif y in (14, 15, 16):
                col = yel[3] if x <= 39 else yel[2]
            elif y in (17, 18, 19):
                col = yel[2] if x <= 38 else yel[1]
            elif y == 20:
                col = yel[2] if x <= 21 else yel[1]
            else:
                col = yel[1]
            set_px(px, w, h, x, y, col)

    # Outline pontoon material cleanly in yellow[0]
    for x in range(3, 45):
        yt, yb = bounds[x]
        set_px(px, w, h, x, yt, yel[0])
        set_px(px, w, h, x, yb, yel[0])
        if x == 3 or x == 44:
            vline(px, w, h, x, yt, yb, yel[0])
        else:
            pyt, pyb = bounds[x - 1]
            if yt > pyt:
                vline(px, w, h, x - 1, pyt, yt, yel[0])
            elif yt < pyt:
                vline(px, w, h, x, yt, pyt, yel[0])
            if yb < pyb:
                vline(px, w, h, x - 1, yb, pyb, yel[0])
            elif yb > pyb:
                vline(px, w, h, x, pyb, yb, yel[0])

    # Aft bulkhead bevel, weld rib at x=19, inspection hatch, and salvage rust streaks
    vline(px, w, h, 6, 10, 13, yel[4])
    vline(px, w, h, 6, 15, 20, yel[2])
    # Sealed aft drain plug
    fill_rect(px, w, h, 4, 15, 5, 16, stl[0])
    set_px(px, w, h, 4, 15, stl[4])

    # Mid-body welded rib seam
    vline(px, w, h, 19, 8, 14, yel[3])
    vline(px, w, h, 19, 15, 22, yel[1])
    vline(px, w, h, 20, 9, 14, yel[5])
    vline(px, w, h, 20, 15, 19, yel[3])

    # Subtle weathered salvage rust marks
    set_px(px, w, h, 19, 18, ora[1])
    set_px(px, w, h, 19, 19, ora[2])
    set_px(px, w, h, 14, 16, ora[2])
    set_px(px, w, h, 26, 18, ora[2])
    set_px(px, w, h, 32, 20, ora[1])

    # 3. Bolted seam around its rounded front end (circumferential flange collar + curved nose flange)
    # Part A: Circumferential bolted flange ring around base of rounded front end (x=33..35, proud at y=6 & y=25)
    hline(px, w, h, 33, 35, 6, stl[0])
    hline(px, w, h, 33, 35, 25, stl[0])
    for y in range(7, 25):
        cx = 34 if 10 <= y <= 21 else 33
        set_px(px, w, h, cx - 1, y, stl[0])
        if y <= 10:
            c1, c2 = stl[5], stl[4]
        elif y <= 16:
            c1, c2 = stl[4], stl[3]
        elif y <= 21:
            c1, c2 = stl[3], stl[2]
        else:
            c1, c2 = stl[2], stl[1]
        set_px(px, w, h, cx, y, c1)
        set_px(px, w, h, cx + 1, y, c2)
        set_px(px, w, h, cx + 2, y, stl[0])

    # Bolt heads spaced along circumferential flange ring
    for by in (8, 11, 14, 17, 20, 23):
        cx = 34 if 10 <= by <= 21 else 33
        set_px(px, w, h, cx, by, stl[6] if by <= 17 else stl[5])
        set_px(px, w, h, cx + 1, by, stl[1])

    # Part B: Horizontal bolted clamshell seam wrapping in 3/4 view around the rounded front nose (x=36..45)
    nose_seam_y = {
        36: 16,
        37: 16,
        38: 15,
        39: 15,
        40: 15,
        41: 14,
        42: 14,
        43: 13,
        44: 13,
    }
    for x, sy in nose_seam_y.items():
        set_px(px, w, h, x, sy - 1, stl[4] if x <= 41 else stl[3])
        set_px(px, w, h, x, sy, stl[2])
        set_px(px, w, h, x, sy + 1, stl[0])
    # Proud nose-tip flange lip at x=44..45
    set_px(px, w, h, 44, 12, stl[0])
    set_px(px, w, h, 45, 13, stl[0])
    set_px(px, w, h, 45, 14, stl[4])
    set_px(px, w, h, 45, 15, stl[0])

    # Bolt heads along the curved front nose seam
    for bx in (37, 39, 41, 43):
        sy = nose_seam_y[bx]
        set_px(px, w, h, bx, sy - 1, stl[6])
        set_px(px, w, h, bx, sy, stl[0])

    # 4. Three steel lifting lugs welded along its back spine (y=4..9)
    for lx in (10, 19, 27):
        # Welded base pad sitting inside upper top plane of pontoon
        hline(px, w, h, lx, lx + 4, 9, stl[1])
        hline(px, w, h, lx, lx + 3, 8, stl[4])
        set_px(px, w, h, lx + 4, 8, stl[2])
        # Vertical padeye lug tab with shackle hole
        hline(px, w, h, lx + 1, lx + 3, 4, stl[0])
        set_px(px, w, h, lx, 5, stl[0])
        set_px(px, w, h, lx + 1, 5, stl[6])
        set_px(px, w, h, lx + 2, 5, stl[5])
        set_px(px, w, h, lx + 3, 5, stl[4])
        set_px(px, w, h, lx + 4, 5, stl[0])

        set_px(px, w, h, lx, 6, stl[0])
        set_px(px, w, h, lx + 1, 6, stl[5])
        set_px(px, w, h, lx + 2, 6, stl[0])  # Shackle eye hole
        set_px(px, w, h, lx + 3, 6, stl[3])
        set_px(px, w, h, lx + 4, 6, stl[0])

        set_px(px, w, h, lx, 7, stl[0])
        set_px(px, w, h, lx + 1, 7, stl[4])
        set_px(px, w, h, lx + 2, 7, stl[2])
        set_px(px, w, h, lx + 3, 7, stl[3])
        set_px(px, w, h, lx + 4, 7, stl[0])

    # 5. Two timber cradle wedges underneath (protruding forward at y=20..28)
    for wx in (10, 27):
        # Cradle horn tips hugging lower pontoon curve
        set_px(px, w, h, wx, 20, wod[0])
        set_px(px, w, h, wx + 1, 20, wod[0])
        set_px(px, w, h, wx + 6, 20, wod[0])
        set_px(px, w, h, wx + 7, 20, wod[0])

        set_px(px, w, h, wx, 21, wod[0])
        set_px(px, w, h, wx + 1, 21, wod[5])
        set_px(px, w, h, wx + 2, 21, wod[0])
        set_px(px, w, h, wx + 5, 21, wod[0])
        set_px(px, w, h, wx + 6, 21, wod[3])
        set_px(px, w, h, wx + 7, 21, wod[0])

        set_px(px, w, h, wx, 22, wod[0])
        set_px(px, w, h, wx + 1, 22, wod[5])
        hline(px, w, h, wx + 2, wx + 5, 22, wod[0])
        set_px(px, w, h, wx + 6, 22, wod[3])
        set_px(px, w, h, wx + 7, 22, wod[0])

        # Upper sloped ramp shaded by pontoon belly
        set_px(px, w, h, wx, 23, wod[0])
        set_px(px, w, h, wx + 1, 23, wod[5])
        hline(px, w, h, wx + 2, wx + 4, 23, wod[3])
        hline(px, w, h, wx + 5, wx + 6, 23, wod[2])
        set_px(px, w, h, wx + 7, 23, wod[0])

        # Sunlit sloped wedge top plane
        set_px(px, w, h, wx, 24, wod[0])
        hline(px, w, h, wx + 1, wx + 2, 24, wod[6])
        hline(px, w, h, wx + 3, wx + 5, 24, wod[5])
        set_px(px, w, h, wx + 6, 24, wod[4])
        set_px(px, w, h, wx + 7, 24, wod[0])

        set_px(px, w, h, wx, 25, wod[0])
        set_px(px, w, h, wx + 1, 25, wod[6])
        set_px(px, w, h, wx + 2, 25, wod[5])
        set_px(px, w, h, wx + 3, 25, wod[4])
        set_px(px, w, h, wx + 4, 25, wod[5])
        hline(px, w, h, wx + 5, wx + 6, 25, wod[4])
        set_px(px, w, h, wx + 7, 25, wod[0])

        # Front bevel & blunt timber end-grain toe
        set_px(px, w, h, wx, 26, wod[0])
        hline(px, w, h, wx + 1, wx + 4, 26, wod[4])
        hline(px, w, h, wx + 5, wx + 6, 26, wod[3])
        set_px(px, w, h, wx + 7, 26, wod[0])

        set_px(px, w, h, wx, 27, wod[0])
        set_px(px, w, h, wx + 1, 27, wod[3])
        set_px(px, w, h, wx + 2, 27, wod[2])
        set_px(px, w, h, wx + 3, 27, wod[3])
        set_px(px, w, h, wx + 4, 27, wod[1])
        set_px(px, w, h, wx + 5, 27, wod[2])
        set_px(px, w, h, wx + 6, 27, wod[1])
        set_px(px, w, h, wx + 7, 27, wod[0])

        hline(px, w, h, wx, wx + 7, 28, wod[0])

    return img


def draw_tide_pool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    kur = PAL["kuro"]
    tea = PAL["teal"]
    fol = PAL["foliage"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow beneath charcoal shore rock slab
    hline(px, w, h, 4, 28, 28, pav[0])
    hline(px, w, h, 5, 27, 28, asp[0])
    hline(px, w, h, 5, 27, 29, pav[0])
    hline(px, w, h, 6, 26, 29, asp[0])
    hline(px, w, h, 7, 14, 30, pav[0])
    hline(px, w, h, 17, 24, 30, pav[0])

    # 2. Charcoal shore rock slab mask (y=6..29, x=2..29)
    rock_spans = {
        6: (9, 22),
        7: (6, 25),
        8: (4, 27),
        9: (3, 28),
        10: (3, 28),
        11: (3, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (3, 29),
        22: (3, 29),
        23: (3, 28),
        24: (3, 28),
        25: (4, 28),
        26: (4, 27),
        27: (5, 26),
        28: (6, 25),
        29: (7, 23),
    }

    rock_mask = [[False] * w for _ in range(h)]
    for y, (x0, x1) in rock_spans.items():
        for x in range(x0, x1 + 1):
            rock_mask[y][x] = True
    # Carve natural craggy toe indents at bottom front
    for x in (15, 16):
        rock_mask[29][x] = False

    # Shade rock top plane (y=6..16) and front stratified cliff face (y=17..29)
    for y in range(h):
        for x in range(w):
            if not rock_mask[y][x]:
                continue
            if y <= 16:
                # Top rock rim plane lit from top-left
                if x <= 13 and y <= 13:
                    col = kur[6] if (x + y) % 5 != 0 else kur[5]
                elif x <= 20:
                    col = kur[5]
                elif x <= 26:
                    col = kur[4]
                else:
                    col = kur[3]
            else:
                # Front rock face showing depth, fissures, and stepped ledges
                if y in (17, 18):
                    col = kur[5] if x <= 9 else (kur[4] if x <= 22 else kur[3])
                elif y <= 23:
                    if x <= 8:
                        col = kur[4] if y <= 20 else kur[3]
                    elif x <= 11:
                        col = kur[3] if y <= 19 else kur[2]
                    elif x <= 20:
                        # Lower rock sill beneath the near-rim notch (wet & shaded)
                        col = kur[1] if y >= 22 else kur[2]
                    elif x <= 25:
                        col = kur[2]
                    else:
                        col = kur[1]
                else:
                    # Stepped lower shore ledges (y=24..29)
                    if y == 24 and 4 <= x <= 10:
                        col = kur[4]
                    elif y == 24 and 21 <= x <= 26:
                        col = kur[3]
                    elif x <= 10:
                        col = kur[2] if y <= 26 else kur[1]
                    elif x <= 20:
                        col = kur[1]
                    else:
                        col = kur[1]
            set_px(px, w, h, x, y, col)

    # Rock cracks and stratified geological detail on front face & rim
    hline(px, w, h, 4, 8, 21, kur[2])
    vline(px, w, h, 7, 19, 23, kur[1])
    vline(px, w, h, 24, 19, 25, kur[1])
    hline(px, w, h, 22, 27, 23, kur[1])
    set_px(px, w, h, 4, 13, kur[4])
    set_px(px, w, h, 5, 14, kur[4])
    set_px(px, w, h, 26, 12, kur[3])
    set_px(px, w, h, 27, 13, kur[3])

    # Outline charcoal rock silhouette strictly in kuro[0]
    for y in range(h):
        for x in range(w):
            if not rock_mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not rock_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                set_px(px, w, h, x, y, kur[0])

    # 3. Hollow basin inner rock wall & bright teal pool in top plane (y=8..16, x=6..25)
    basin_spans = {
        8: (9, 21),
        9: (7, 23),
        10: (6, 24),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (7, 24),
        15: (8, 23),
        16: (11, 20),
    }

    # Carve recessed inner rock lip (shaded back-left overhang, lit right inner wall)
    for x in range(9, 22):
        set_px(px, w, h, x, 8, kur[1] if x <= 16 else kur[2])
        set_px(px, w, h, x, 7, kur[3] if x >= 17 else kur[4])
    for y in range(9, 16):
        x0, x1 = basin_spans[y]
        set_px(px, w, h, x0, y, kur[1])
        set_px(px, w, h, x1, y, kur[3] if y <= 11 else kur[4])

    # Fill bright teal pool water (y=9..16)
    water_spans = {
        9: (8, 22),
        10: (7, 23),
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (8, 23),
        15: (9, 22),
        16: (11, 20),
    }
    for y, (wx0, wx1) in water_spans.items():
        for x in range(wx0, wx1 + 1):
            if y == 9 or x == wx0:
                col = tea[1]
            elif y == 10 or x == wx0 + 1 or x == wx1:
                col = tea[2] if (y == 10 and x <= 13) or x == wx0 + 1 else tea[3]
            elif y >= 15:
                col = tea[3]
            else:
                # Wide bright teal core
                col = tea[4] if (9 <= x <= 22 and 11 <= y <= 14) else tea[3]
            set_px(px, w, h, x, y, col)

    # Crisp teal water surface highlights & caustics
    hline(px, w, h, 11, 14, 11, tea[5])
    set_px(px, w, h, 10, 12, tea[5])
    hline(px, w, h, 17, 20, 13, tea[5])
    hline(px, w, h, 13, 14, 14, tea[5])
    set_px(px, w, h, 21, 12, tea[5])

    # 4. Notch in the near rim exposing a thick green band of seaweed (x=10..21, y=15..23)
    # Dark notched rock cheeks framing the gap in the near rim
    vline(px, w, h, 10, 16, 21, kur[1])
    vline(px, w, h, 21, 16, 21, kur[0])
    hline(px, w, h, 11, 20, 24, kur[1])
    # Wet tidal trickle on rock below seaweed
    set_px(px, w, h, 15, 24, tea[1])
    set_px(px, w, h, 15, 25, tea[2])

    # Thick green seaweed band mask wedged through and draping into the near-rim notch
    seaweed_spans = {
        15: (11, 20),
        16: (10, 21),
        17: (10, 21),
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (11, 20),
        22: (11, 19),
    }
    sw_mask = [[False] * w for _ in range(h)]
    for y, (sx0, sx1) in seaweed_spans.items():
        for x in range(sx0, sx1 + 1):
            sw_mask[y][x] = True
    # Organic scalloped hanging kelp fronds along bottom edge (y=22..23)
    sw_mask[22][14] = False
    sw_mask[22][18] = False
    for x in (12, 13, 15, 16, 17):
        sw_mask[23][x] = True
    sw_mask[23][14] = False

    # Shade thick leafy seaweed band (foliage[0..6])
    for y in range(15, 24):
        for x in range(10, 22):
            if not sw_mask[y][x]:
                continue
            # Outline against rock (keep top water-contact edge wet & blended)
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not sw_mask[ny][nx]:
                    if dy == -1 and y == 15:
                        continue
                    is_edge = True
                    break
            if is_edge:
                set_px(px, w, h, x, y, fol[0])
            else:
                if y == 15:
                    col = fol[3] if x <= 16 else fol[2]
                elif y <= 18:
                    col = fol[5] if x <= 15 else fol[4]
                elif y <= 20:
                    col = fol[4] if x <= 16 else fol[3]
                else:
                    col = fol[2] if x <= 16 else fol[1]
                set_px(px, w, h, x, y, col)

    # Frond creases & glossy wet seaweed highlights so the green band reads lush and thick
    set_px(px, w, h, 11, 15, tea[3])
    set_px(px, w, h, 20, 15, tea[2])
    set_px(px, w, h, 15, 17, fol[2])
    set_px(px, w, h, 14, 18, fol[1])
    set_px(px, w, h, 15, 19, fol[2])
    set_px(px, w, h, 18, 19, fol[2])
    set_px(px, w, h, 17, 20, fol[1])
    # Wet sunlit frond tips
    set_px(px, w, h, 12, 16, fol[6])
    set_px(px, w, h, 13, 17, fol[6])
    set_px(px, w, h, 16, 16, fol[5])
    set_px(px, w, h, 17, 17, fol[6])
    set_px(px, w, h, 18, 18, fol[5])
    set_px(px, w, h, 12, 19, fol[5])

    return img


def draw_keel_block():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    dw = PAL["darkwood"]
    crm = PAL["cream"]
    kur = PAL["kuro"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow under squat freestanding block
    hline(px, w, h, 2, 29, 30, pav[0])
    hline(px, w, h, 3, 28, 30, asp[0])
    vline(px, w, h, 28, 27, 29, asp[0])
    vline(px, w, h, 29, 28, 29, pav[0])

    # 2. Three courses of tar-blackened sleepers (x=3..27, y=11..29)
    # 4 sleepers per course -> 12 exact 5x5 square end-grain faces facing forward
    fill_rect(px, w, h, 3, 11, 27, 29, dw[0])

    # 1px side silhouette notches at the two inter-course horizontal seams (y=17, y=23)
    # so the three horizontal courses read unmistakably in the block's silhouette
    for sy in (17, 23):
        set_px(px, w, h, 3, sy, TRANSPARENT)
        set_px(px, w, h, 27, sy, TRANSPARENT)

    course_y_starts = [12, 18, 24]  # Top course, middle course, bottom course
    col_x_starts = [4, 10, 16, 22]  # 4 square sleepers across (each 5x5 interior)

    # Deterministic check-crack directions per sleeper for organic hand-hewn timber grain
    crack_dirs = [
        [(0, -1), (1, 0), (0, 1), (-1, 0)],
        [(1, 0), (0, 1), (-1, 0), (0, -1)],
        [(0, 1), (-1, 0), (1, 0), (0, 1)],
    ]

    for r, y0 in enumerate(course_y_starts):
        for c, x0 in enumerate(col_x_starts):
            # Shade sleepers subtly darker toward right and bottom while preserving crisp square end-grain
            bright = (r + c) <= 2
            c_hi = dw[4] if bright else dw[3]
            c_top_corner = dw[5] if (r == 0 and c <= 1) or (r == 1 and c == 0) else c_hi
            c_mid = dw[3] if bright else dw[2]
            c_ring = dw[2] if bright else dw[1]
            c_lo = dw[1]
            c_core = dw[4] if bright else dw[3]

            # Outer 5x5 square wood ring
            for ix in range(5):
                set_px(px, w, h, x0 + ix, y0, c_hi if ix <= 3 else c_mid)
                set_px(px, w, h, x0 + ix, y0 + 4, c_lo)
            for iy in range(1, 4):
                set_px(px, w, h, x0, y0 + iy, c_hi if iy <= 2 else c_mid)
                set_px(px, w, h, x0 + 4, y0 + iy, c_ring if iy <= 2 else c_lo)
            set_px(px, w, h, x0, y0, c_top_corner)

            # Inner 3x3 concentric square growth ring
            for iy in range(1, 4):
                for ix in range(1, 4):
                    ring_col = c_ring if (ix == 1 or iy == 1) else c_lo
                    set_px(px, w, h, x0 + ix, y0 + iy, ring_col)
            # Subtle bottom-right ring catch so concentric square box reads all around
            set_px(px, w, h, x0 + 3, y0 + 2, c_mid)
            set_px(px, w, h, x0 + 2, y0 + 3, c_mid)

            # Heartwood center core + radial check crack
            set_px(px, w, h, x0 + 2, y0 + 2, c_core)
            cdx, cdy = crack_dirs[r][c]
            set_px(px, w, h, x0 + 2 + cdx, y0 + 2 + cdy, dw[0])

    # Glossy black tar drips/coating accents across sleeper joints
    vline(px, w, h, 9, 13, 18, kur[0])
    set_px(px, w, h, 9, 15, kur[2])
    vline(px, w, h, 21, 19, 24, kur[0])
    set_px(px, w, h, 21, 20, kur[2])
    set_px(px, w, h, 14, 17, kur[0])
    set_px(px, w, h, 14, 18, kur[0])

    # 3. Exposed tar-blackened top plane in the center V-bottom (x=14..16, y=6..11)
    set_px(px, w, h, 15, 6, dw[0])
    for y in range(7, 11):
        set_px(px, w, h, 14, y, dw[1])
        set_px(px, w, h, 15, y, dw[0])
        set_px(px, w, h, 16, y, dw[1])
    set_px(px, w, h, 15, 11, dw[0])

    # 4. Two pale oak wedges on top making a deep 5px V (y=1..11, left x=3..14, right x=16..27)
    # Front ridge y-profile indexed by distance d=0..11 from outer side edge
    yf_profile = [6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11]
    depth = 5

    # Left pale oak wedge (x=3..14): top cheek slopes down-right
    for d in range(12):
        x = 3 + d
        yf = yf_profile[d]
        yb = yf - depth
        if d == 0:
            vline(px, w, h, x, yb, 10, crm[0])
            continue

        # Back edge outline in cream[0]
        set_px(px, w, h, x, yb, crm[0])

        # 3/4 receding top plane of left wedge
        for y in range(yb + 1, yf):
            if d == 1:
                col = crm[6] if y == yb + 1 else crm[5]
            elif d == 11:
                col = crm[1]
            elif d in (3, 6):
                col = crm[4]  # Pale oak longitudinal grain highlight
            elif d in (5, 8):
                col = crm[2]  # Oak grain line
            elif d <= 7:
                col = crm[3]
            else:
                col = crm[2]
            set_px(px, w, h, x, y, col)

        # Front upper bevel ridge
        if yf <= 10:
            if d == 1:
                ridge_col = crm[5]
            elif d <= 5:
                ridge_col = crm[4]
            else:
                ridge_col = crm[3]
            set_px(px, w, h, x, yf, ridge_col)
        else:
            set_px(px, w, h, x, 10, crm[0] if d == 11 else crm[1])

        # Front triangular face of left wedge (above Course 3 seam at y=11)
        for y in range(yf + 1, 11):
            if y == 10:
                fcol = crm[1]
            elif d <= 3:
                fcol = crm[3]
            else:
                fcol = crm[2]
            set_px(px, w, h, x, y, fcol)

    # Right pale oak wedge (x=16..27): inner V-cheek faces top-left directly into the light
    for d in range(12):
        x = 27 - d
        yf = yf_profile[d]
        yb = yf - depth
        if d == 0:
            vline(px, w, h, x, yb, 10, crm[0])
            continue

        # Back edge outline in cream[0]
        set_px(px, w, h, x, yb, crm[0])

        # 3/4 receding top plane of right wedge (bright sunlit pale oak)
        for y in range(yb + 1, yf):
            if d == 1:
                col = crm[4]
            elif d == 11:
                col = crm[2]
            elif d in (3, 4) and y <= yb + 2:
                col = crm[6]  # Sunlit top-left specular gleam on angled oak face
            elif d in (5, 8):
                col = crm[3]  # Longitudinal oak grain line
            elif d <= 7:
                col = crm[5]
            else:
                col = crm[4]
            set_px(px, w, h, x, y, col)

        # Front upper bevel ridge
        if yf <= 10:
            if d == 1:
                ridge_col = crm[3]
            elif d <= 6:
                ridge_col = crm[5]
            else:
                ridge_col = crm[4]
            set_px(px, w, h, x, yf, ridge_col)
        else:
            set_px(px, w, h, x, 10, crm[0] if d == 11 else crm[2])

        # Front triangular face of right wedge (shaded right side)
        for y in range(yf + 1, 11):
            if y == 10 or d <= 3:
                fcol = crm[1]
            else:
                fcol = crm[2] if y == yf + 1 else crm[1]
            set_px(px, w, h, x, y, fcol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-salvage-pontoon", 48, 32, draw_salvage_pontoon),
        ("fa-harbor-tide-pool", 32, 32, draw_tide_pool),
        ("fa-harbor-keel-block", 32, 32, draw_keel_block),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_image(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()