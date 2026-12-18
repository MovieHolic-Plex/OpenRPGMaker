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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RGB_PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {rgb for cols in RGB_PALETTE.values() for rgb in cols}
TRANSPARENT = (0, 0, 0, 0)


def col(ramp, idx):
    r, g, b = RGB_PALETTE[ramp][idx]
    return (r, g, b, 255)


def pset(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return TRANSPARENT


def hline(img, x0, x1, y, rgba):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, rgba)


def rect(img, x0, y0, x1, y1, rgba):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, rgba)


def bresenham(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def draw_log_waffle_stool():
    """fa-lodge-log-waffle-stool: 32x32 px."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Grounded opaque contact shadow beneath the 4 flared split-log feet
    hline(img, 3, 28, 28, col("ink", 1))
    hline(img, 2, 8, 27, col("ink", 1))
    hline(img, 23, 29, 27, col("ink", 1))
    hline(img, 9, 22, 29, col("ink", 1))
    hline(img, 10, 15, 30, col("ink", 1))
    hline(img, 16, 21, 30, col("ink", 1))
    # Core dark shadows directly under feet
    rect(img, 2, 26, 7, 27, col("ink", 0))
    rect(img, 24, 26, 29, 27, col("ink", 0))
    rect(img, 10, 28, 15, 29, col("ink", 0))
    rect(img, 16, 28, 21, 29, col("ink", 0))

    # 2. Recessed under-seat wooden apron/cavity for 3D depth
    rect(img, 7, 15, 24, 18, col("darkwood", 1))
    hline(img, 8, 23, 19, col("darkwood", 0))

    # 3. Four flaring split logs beneath the seat with pale split flanks,
    #    bold dark-bark zigzag (/\/\) along the front, and pale wedge-shaped cut ends.

    # Log 1 (outer-left split log flaring down-left: (9,15) -> (3,25))
    for i, (bx, by) in enumerate(bresenham(9, 15, 3, 25)):
        # Pale split inner wood on upper-left flank
        pset(img, bx - 2, by, col("darkwood", 0))
        pset(img, bx - 1, by, col("cedar", 5 if i < 6 else 4))
        pset(img, bx, by - 1, col("cedar", 4))
        # Dark bark ridge (left "/" stroke of front zigzag)
        pset(img, bx, by, col("darkwood", 3))
        pset(img, bx + 1, by, col("darkwood", 2))
        pset(img, bx + 2, by, col("darkwood", 1))
        pset(img, bx + 3, by, col("darkwood", 0))

    # Log 4 (outer-right split log flaring down-right: (22,15) -> (28,25))
    for i, (bx, by) in enumerate(bresenham(22, 15, 28, 25)):
        # Shaded split wood flank on outer-right
        pset(img, bx + 2, by, col("darkwood", 0))
        pset(img, bx + 1, by, col("cedar", 3))
        # Dark bark ridge (right "\" stroke of front zigzag)
        pset(img, bx, by, col("darkwood", 2))
        pset(img, bx - 1, by, col("darkwood", 1))
        pset(img, bx - 2, by, col("darkwood", 1))
        pset(img, bx - 3, by, col("darkwood", 0))

    # Log 2 (front-left split log flaring forward/down-right: (9,15) -> (14,27))
    for i, (bx, by) in enumerate(bresenham(9, 15, 14, 27)):
        # Lit split inner wood on left face
        pset(img, bx - 3, by, col("darkwood", 0))
        pset(img, bx - 2, by, col("cedar", 5))
        pset(img, bx - 1, by, col("cedar", 4))
        # Bold dark bark front ridge ("\" stroke of front zigzag)
        pset(img, bx, by, col("darkwood", 3 if i < 7 else 2))
        pset(img, bx + 1, by, col("darkwood", 2 if i % 3 != 0 else 4))
        pset(img, bx + 2, by, col("darkwood", 0))

    # Log 3 (front-right split log flaring forward/down-left: (22,15) -> (17,27))
    for i, (bx, by) in enumerate(bresenham(22, 15, 17, 27)):
        # Split wood on inner-left face
        pset(img, bx - 2, by, col("darkwood", 0))
        pset(img, bx - 1, by, col("cedar", 4 if i > 4 else 3))
        # Bold dark bark front ridge ("/" stroke of front zigzag)
        pset(img, bx, by, col("darkwood", 3 if i % 3 == 1 else 2))
        pset(img, bx + 1, by, col("darkwood", 1))
        pset(img, bx + 2, by, col("cedar", 3))
        pset(img, bx + 3, by, col("darkwood", 0))

    # Reinforce continuous bold dark-bark zigzag crest (/\/\) across the front
    zigzag_segs = [
        (4, 24, 9, 16),
        (10, 16, 15, 26),
        (16, 26, 21, 16),
        (22, 16, 27, 24),
    ]
    for idx, (x0, y0, x1, y1) in enumerate(zigzag_segs):
        for step, (zx, zy) in enumerate(bresenham(x0, y0, x1, y1)):
            bark_hi = col("darkwood", 4 if idx < 2 and step % 2 == 0 else 3)
            bark_lo = col("darkwood", 2 if idx < 2 else 1)
            pset(img, zx, zy, bark_hi)
            pset(img, zx + (1 if idx % 2 == 0 else -1), zy, bark_lo)

    # Small pale split-wedge notches at the two upper bark joints under seat
    for ux in (9, 22):
        pset(img, ux, 15, col("cream", 5))
        pset(img, ux, 16, col("cream", 3))

    # Pale wedge-shaped cut ends on all 4 flared split logs:
    # End 1: Outer-left flared wedge (x=2..6, y=23..27)
    wedge_left = [
        (4, 23, "darkwood", 0), (5, 23, "darkwood", 0),
        (3, 24, "darkwood", 0), (4, 24, "cream", 6), (5, 24, "cream", 4), (6, 24, "darkwood", 0),
        (2, 25, "darkwood", 0), (3, 25, "cream", 6), (4, 25, "cream", 5), (5, 25, "cedar", 5), (6, 25, "darkwood", 1),
        (2, 26, "darkwood", 0), (3, 26, "cream", 5), (4, 26, "cream", 4), (5, 26, "cream", 3), (6, 26, "darkwood", 0),
        (3, 27, "darkwood", 0), (4, 27, "darkwood", 1), (5, 27, "darkwood", 0),
    ]
    for wx, wy, rmp, sh in wedge_left:
        pset(img, wx, wy, col(rmp, sh))

    # End 2: Front-left flared wedge (x=10..15, y=25..29)
    wedge_fl = [
        (12, 25, "darkwood", 0), (13, 25, "darkwood", 0),
        (11, 26, "darkwood", 0), (12, 26, "cream", 6), (13, 26, "cream", 5), (14, 26, "darkwood", 0),
        (10, 27, "darkwood", 0), (11, 27, "cream", 6), (12, 27, "cream", 5), (13, 27, "cedar", 5), (14, 27, "cream", 4), (15, 27, "darkwood", 0),
        (10, 28, "darkwood", 0), (11, 28, "cream", 4), (12, 28, "cream", 5), (13, 28, "cream", 3), (14, 28, "darkwood", 1), (15, 28, "darkwood", 0),
        (11, 29, "darkwood", 0), (12, 29, "darkwood", 1), (13, 29, "darkwood", 1), (14, 29, "darkwood", 0),
    ]
    for wx, wy, rmp, sh in wedge_fl:
        pset(img, wx, wy, col(rmp, sh))

    # End 3: Front-right flared wedge (x=16..21, y=25..29)
    wedge_fr = [
        (18, 25, "darkwood", 0), (19, 25, "darkwood", 0),
        (17, 26, "darkwood", 0), (18, 26, "cream", 5), (19, 26, "cream", 4), (20, 26, "darkwood", 0),
        (16, 27, "darkwood", 0), (17, 27, "cream", 5), (18, 27, "cedar", 5), (19, 27, "cream", 4), (20, 27, "cream", 3), (21, 27, "darkwood", 0),
        (16, 28, "darkwood", 0), (17, 28, "darkwood", 1), (18, 28, "cream", 4), (19, 28, "cream", 3), (20, 28, "cream", 2), (21, 28, "darkwood", 0),
        (17, 29, "darkwood", 0), (18, 29, "darkwood", 1), (19, 29, "darkwood", 1), (20, 29, "darkwood", 0),
    ]
    for wx, wy, rmp, sh in wedge_fr:
        pset(img, wx, wy, col(rmp, sh))

    # End 4: Outer-right flared wedge (x=25..29, y=23..27)
    wedge_right = [
        (26, 23, "darkwood", 0), (27, 23, "darkwood", 0),
        (25, 24, "darkwood", 0), (26, 24, "cream", 5), (27, 24, "cream", 4), (28, 24, "darkwood", 0),
        (25, 25, "darkwood", 1), (26, 25, "cedar", 4), (27, 25, "cream", 4), (28, 25, "cream", 3), (29, 25, "darkwood", 0),
        (25, 26, "darkwood", 0), (26, 26, "cream", 3), (27, 26, "cream", 4), (28, 26, "cream", 2), (29, 26, "darkwood", 0),
        (26, 27, "darkwood", 0), (27, 27, "darkwood", 1), (28, 27, "darkwood", 0),
    ]
    for wx, wy, rmp, sh in wedge_right:
        pset(img, wx, wy, col(rmp, sh))

    # 4. Square Rawhide Waffle Seat in 3/4 top-down perspective (y=3..15)
    seat_bounds = {
        3: (7, 24),
        4: (6, 25),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
    }

    # Wooden frame perimeter & outline of top plane
    for y, (lx, rx) in seat_bounds.items():
        if y == 3:
            hline(img, lx, rx, y, col("wood", 0))
        else:
            pset(img, lx, y, col("wood", 0))
            pset(img, rx, y, col("wood", 0))
            pset(img, lx + 1, y, col("wood", 5 if y < 9 else 4))
            pset(img, rx - 1, y, col("wood", 3 if y < 9 else 2))

    # Woven rawhide waffle interior (x=6..25, y=4..12)
    v_strips = {(7, 8): 0, (11, 12): 1, (15, 16): 2, (19, 20): 3, (23, 24): 4}
    h_strips = {(4, 5): 0, (7, 8): 1, (10, 11): 2}

    def find_band(val, bands):
        for (a, b), idx in bands.items():
            if a <= val <= b:
                return idx, val - a
        return None, 0

    for y in range(4, 13):
        lx, rx = seat_bounds[y]
        for x in range(lx + 1, rx):
            vi, vpos = find_band(x, v_strips)
            hi, hpos = find_band(y, h_strips)
            light_bias = 1 if (x + y < 22) else (0 if (x + y < 31) else -1)

            if vi is not None and hi is not None:
                # Strip crossover weave
                v_over = (vi + hi) % 2 == 0
                if v_over:
                    sh = 5 + (1 if vpos == 0 and light_bias >= 0 else 0) + min(0, light_bias)
                else:
                    sh = 4 + (1 if hpos == 0 and light_bias >= 0 else 0) + min(0, light_bias)
                pset(img, x, y, col("cream", max(2, min(6, sh))))
            elif vi is not None:
                # Vertical rawhide strip bridging a waffle pocket row
                sh = 4 + (1 if vpos == 0 else 0) + light_bias
                pset(img, x, y, col("cream", max(2, min(5, sh))))
            elif hi is not None:
                # Horizontal rawhide strip bridging a waffle pocket column
                sh = 4 + (1 if hpos == 0 else 0) + light_bias
                pset(img, x, y, col("cream", max(2, min(5, sh))))
            else:
                # Deep recessed waffle pocket square
                if y == 12:
                    pset(img, x, y, col("straw", 1))
                else:
                    is_tl = (x % 2 == 1)
                    pset(img, x, y, col("cream", 0) if is_tl else col("straw", 1))

    # Rawhide wrap ticks over back & side wooden frame rails
    for wx in (8, 12, 16, 20, 23):
        pset(img, wx, 3, col("cream", 0))
        pset(img, wx, 4, col("cream", 5))
    for wy in (5, 8, 11):
        lx, rx = seat_bounds[wy]
        pset(img, lx + 1, wy, col("cream", 5))
        pset(img, rx - 1, wy, col("cream", 3))

    # Front thickness of the square seat frame (y=13..15, x=4..27)
    hline(img, 4, 27, 13, col("wood", 4))
    hline(img, 5, 15, 13, col("wood", 5))
    hline(img, 4, 27, 14, col("wood", 3))
    hline(img, 18, 26, 14, col("wood", 2))
    hline(img, 4, 27, 15, col("wood", 0))
    for y in (13, 14):
        pset(img, 4, y, col("wood", 0))
        pset(img, 27, y, col("wood", 0))

    # Rawhide lacing wraps binding the front rail
    for bx in (7, 8, 11, 12, 15, 16, 19, 20, 23, 24):
        hi = 5 if bx < 17 else 4
        lo = 3 if bx < 17 else 2
        pset(img, bx, 13, col("cream", hi))
        pset(img, bx, 14, col("cream", lo))
        pset(img, bx, 15, col("cream", 0))

    return img


def draw_trail_blanket_pannier():
    """fa-lodge-trail-blanket-pannier: 32x32 px."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Grounded opaque contact shadows under both square panniers
    rect(img, 2, 28, 14, 29, col("ink", 1))
    hline(img, 3, 13, 30, col("ink", 1))
    rect(img, 3, 28, 13, 29, col("ink", 0))

    rect(img, 17, 28, 29, 29, col("ink", 1))
    hline(img, 18, 28, 30, col("ink", 1))
    rect(img, 18, 28, 28, 29, col("ink", 0))

    # Subtle floor shadow bridging the gap at floor level while keeping arch open above
    hline(img, 14, 17, 29, col("ink", 1))

    # 2. Central leather saddle-yoke bridging the two upright panniers (x=13..18, y=11..23)
    rect(img, 13, 11, 18, 22, col("cha", 2))
    rect(img, 13, 11, 18, 14, col("cha", 1))
    hline(img, 14, 17, 16, col("cha", 3))
    hline(img, 13, 18, 22, col("cha", 0))
    pset(img, 14, 23, col("cha", 0))
    pset(img, 17, 23, col("cha", 0))

    # 3. Helper to draw each upright square leather pannier with broad forward buckle
    def draw_pannier(x0, x1, is_left):
        # Top leather plane (y=10..14)
        top_x0 = x0 + (1 if is_left else 0)
        top_x1 = x1 - (0 if is_left else 1)
        rect(img, top_x0, 10, top_x1, 12, col("cha", 5 if is_left else 4))
        rect(img, x0, 12, x1, 14, col("cha", 5 if is_left else 4))
        hline(img, top_x0, top_x1, 10, col("cha", 0))
        pset(img, x0, 11, col("cha", 0))
        pset(img, x1, 11, col("cha", 0))

        # Upright square front body (y=14..28, 13px wide x 15px tall)
        base_mid = 4 if is_left else 3
        base_dark = 3 if is_left else 2
        rect(img, x0, 14, x1, 28, col("cha", base_mid))
        # Right & bottom shading on front leather box
        rect(img, x1 - 3, 15, x1 - 1, 27, col("cha", base_dark))
        hline(img, x0 + 1, x1 - 1, 27, col("cha", 2 if is_left else 1))
        # Left piping highlight
        vline(img, x0 + 1, 15, 26, col("cha", 5 if is_left else 4))

        # Overlapping top lid flap (y=14..19)
        hline(img, x0 + 1, x1 - 1, 14, col("cha", 6 if is_left else 5))
        rect(img, x0 + 1, 15, x1 - 1, 18, col("cha", 4 if is_left else 3))
        vline(img, x0 + 1, 15, 18, col("cha", 6 if is_left else 5))
        # Saddle stitching dots along flap hem
        for sx in range(x0 + 2, x1 - 1, 2):
            pset(img, sx, 17, col("cha", 6 if is_left else 5))
        # Flap bottom outline & cast shadow onto bag body
        hline(img, x0 + 1, x1 - 1, 19, col("cha", 0))
        pset(img, x0 + 1, 19, col("cha", 2))
        pset(img, x1 - 1, 19, col("cha", 1))
        hline(img, x0 + 1, x1 - 1, 20, col("cha", 1))

        # Outer dark leather contour (cha[0]) with slightly rounded bottom corners
        vline(img, x0, 12, 27, col("cha", 0))
        vline(img, x1, 12, 27, col("cha", 0))
        hline(img, x0 + 1, x1 - 1, 28, col("cha", 0))
        pset(img, x0 + 1, 27, col("cha", 0))
        pset(img, x1 - 1, 27, col("cha", 0))

        # Vertical cinch strap running down center of pannier
        cx = (x0 + x1) // 2
        rect(img, cx - 1, 11, cx + 1, 26, col("darkwood", 3 if is_left else 2))
        vline(img, cx - 2, 12, 26, col("darkwood", 1))
        vline(img, cx + 2, 12, 26, col("darkwood", 0))
        vline(img, cx - 1, 12, 25, col("wood", 4 if is_left else 3))
        hline(img, cx - 1, cx + 1, 27, col("darkwood", 0))
        # Brass strap rivet near bottom
        pset(img, cx, 25, col("yellow", 4))

        # Broad forward-facing brass buckle (7px wide x 5px tall: cx-3..cx+3, y=18..22)
        bx0, bx1 = cx - 3, cx + 3
        by0, by1 = 18, 22
        # Cast shadow under buckle
        hline(img, bx0 + 1, bx1, by1 + 1, col("cha", 1))
        # Brass frame body
        rect(img, bx0, by0, bx1, by1, col("yellow", 3 if is_left else 2))
        # Beveled corners & dark brass outline on bottom/right
        pset(img, bx0, by0, col("yellow", 1))
        pset(img, bx1, by0, col("yellow", 0))
        pset(img, bx0, by1, col("yellow", 0))
        pset(img, bx1, by1, col("yellow", 0))
        hline(img, bx0 + 1, bx1 - 1, by1, col("yellow", 1))
        vline(img, bx1, by0 + 1, by1 - 1, col("yellow", 1))
        # Top-left bright brass highlights
        hline(img, bx0 + 1, bx1 - 1, by0, col("yellow", 4))
        vline(img, bx0, by0 + 1, by1 - 1, col("yellow", 4))
        pset(img, bx0 + 1, by0, col("yellow", 5))
        pset(img, bx0 + 2, by0, col("yellow", 5))
        pset(img, bx0 + 1, by0 + 1, col("yellow", 5))
        # Dark recessed strap window & bright center buckle prong
        rect(img, cx - 1, by0 + 1, cx + 1, by1 - 1, col("darkwood", 1))
        vline(img, cx, by0 + 1, by1 - 1, col("yellow", 5 if is_left else 4))

    draw_pannier(2, 14, True)
    draw_pannier(17, 29, False)

    # Shadow cast by rolled blanket onto pannier tops & bridge
    hline(img, 4, 26, 11, col("cha", 1))
    hline(img, 6, 25, 12, col("cha", 2))

    # 4. Rolled green wool trail blanket bridging both panniers (x=3..29, y=2..12)
    # Cylindrical roll body (x=3..23) angled slightly in 3/4 view toward right spiral end
    for x in range(3, 24):
        y_off = 0 if x < 13 else 1
        yt = 2 + y_off
        yb = 10 + y_off

        if x == 3:
            vline(img, x, yt + 2, yb - 2, col("foliage", 0))
            continue
        if x == 4:
            pset(img, x, yt + 1, col("foliage", 0))
            pset(img, x, yt + 2, col("green", 3))
            pset(img, x, yt + 3, col("green", 4))
            pset(img, x, yt + 4, col("green", 3))
            pset(img, x, yt + 5, col("green", 2))
            pset(img, x, yt + 6, col("foliage", 2))
            pset(img, x, yb - 1, col("foliage", 0))
            continue

        pset(img, x, yt, col("foliage", 0))
        pset(img, x, yt + 1, col("green", 3))
        pset(img, x, yt + 2, col("green", 4 if (x + yt) % 4 != 0 else 5))
        pset(img, x, yt + 3, col("green", 3 if x % 3 != 0 else 4))
        pset(img, x, yt + 4, col("green", 2))
        pset(img, x, yt + 5, col("foliage", 3))
        # Rolled blanket longitudinal layer seam
        pset(img, x, yt + 6, col("foliage", 1))
        pset(img, x, yt + 7, col("foliage", 2 if x % 2 == 0 else 1))
        pset(img, x, yb, col("foliage", 0))

    # Red heritage trail stripe curving around the middle of the green wool roll (x=13..15)
    for dy, r_idx in enumerate([0, 3, 4, 4, 3, 2, 1, 1, 0]):
        sx = 13 if 2 <= dy <= 6 else 14
        sy = 3 + dy
        if dy in (0, 8):
            pset(img, sx, sy, col("maple", 0))
        else:
            pset(img, sx, sy, col("maple", r_idx))
            pset(img, sx + 1, sy, col("maple", max(1, r_idx - 1)))
            pset(img, sx - 1, sy, col("moss", 4 if dy < 5 else 2))

    # Two leather tie-down straps cinching the blanket over left and right panniers
    for strap_x, y_off in ((8, 0), (19, 1)):
        yt = 2 + y_off
        pset(img, strap_x, yt, col("wood", 0))
        pset(img, strap_x + 1, yt, col("wood", 0))
        for dy, sh in enumerate([4, 5, 4, 3, 3, 2, 1], start=1):
            pset(img, strap_x, yt + dy, col("floorwood", min(5, sh)))
            pset(img, strap_x + 1, yt + dy, col("wood", sh))
        pset(img, strap_x, yt + 8, col("wood", 0))
        pset(img, strap_x + 1, yt + 8, col("wood", 0))

    # Visible rolled blanket spiral at the front-right end (x=21..29, y=3..12, 9x10 oval)
    spiral_map = [
        "..OOOOO..",
        ".OLMMMLO.",
        "OLMOOOMGO",
        "OLOMMLOGO",
        "OLOMOMOGO",
        "OLOMLOGGO",
        "OGOLLGDGO",
        "OGDOOODO.",
        ".OGGGDO..",
        "..OOOO...",
    ]
    spiral_colors = {
        "O": col("foliage", 0),
        "D": col("foliage", 1),
        "G": col("green", 2),
        "L": col("green", 4),
        "M": col("moss", 5),
    }
    for ry, row in enumerate(spiral_map):
        for rx, ch in enumerate(row):
            if ch != ".":
                pset(img, 21 + rx, 3 + ry, spiral_colors[ch])

    return img


def draw_plank_hat_dryer():
    """fa-lodge-plank-hat-dryer: 32x48 px."""
    img = Image.new("RGBA", (32, 48), TRANSPARENT)

    # 1. Crossed Plank Foot in 3/4 top-down perspective (y=33..46, x=3..28)
    cx, cy = 15.5, 38.2
    plank1_top = set()
    plank2_top = set()

    for y in range(32, 46):
        for x in range(2, 30):
            rx = (x - cx) * 0.86
            ry = (y - cy) / 0.46
            a = (rx + ry) * 0.7071
            b = (rx - ry) * 0.7071
            if abs(b) <= 3.15 and abs(a) <= 13.6:
                plank1_top.add((x, y))
            if abs(a) <= 3.15 and abs(b) <= 13.6:
                plank2_top.add((x, y))

    all_top = plank1_top | plank2_top

    # Vertical 2px front/side thickness extruded below the plank top planes
    side_pixels = {}
    for x, y in sorted(all_top, key=lambda p: p[1]):
        for drop in (1, 2):
            ny = y + drop
            if (x, ny) not in all_top:
                rx = (x - cx) * 0.86
                ry = (y - cy) / 0.46
                a = (rx + ry) * 0.7071
                b = (rx - ry) * 0.7071
                # Determine face orientation for top-left lighting
                if (x, y) in plank2_top and a < -10.5:
                    # Front-left cut end-grain face (lit)
                    c_rgba = col("cedar", 4 if drop == 1 else 3)
                elif (x, y) in plank1_top and a > 10.5:
                    # Front-right cut end-grain face (shaded)
                    c_rgba = col("cedar", 3 if drop == 1 else 2)
                elif x < cx:
                    # Left-facing long plank edge
                    c_rgba = col("wood", 4 if drop == 1 else 3)
                else:
                    # Right-facing long plank edge (shaded)
                    c_rgba = col("wood", 2 if drop == 1 else 1)
                side_pixels[(x, ny)] = c_rgba

    foot_body = all_top | set(side_pixels.keys())

    # Opaque contact shadow on floor hugging the crossed planks
    for fx, fy in foot_body:
        for sx, sy, sh in ((fx, fy + 1, 0), (fx + 1, fy + 1, 0), (fx, fy + 2, 1), (fx + 1, fy + 2, 1)):
            if (sx, sy) not in foot_body:
                cur = pget(img, sx, sy)
                if cur == TRANSPARENT or (sh == 0 and cur == col("ink", 1)):
                    pset(img, sx, sy, col("ink", sh))

    # Draw plank vertical side thickness
    for (sx, sy), c_rgba in side_pixels.items():
        pset(img, sx, sy, c_rgba)

    # Draw plank top planes with sawn wood grain, half-lap joint, and post cast shadow
    for x, y in all_top:
        rx = (x - cx) * 0.86
        ry = (y - cy) / 0.46
        a = (rx + ry) * 0.7071
        b = (rx - ry) * 0.7071

        # Base sawn cedar plank tone with subtle lengthwise grain
        if (x, y) in plank2_top:
            grain = int(round(a)) % 4 == 0
            sh = 3 if grain else 4
            if b < -1.8:
                sh = 5
        else:
            grain = int(round(b)) % 4 == 0
            sh = 3 if grain else 4
            if b > 1.8 and x < cx:
                sh = 5

        # Top-left quadrant slightly brighter, bottom-right slightly shaded
        if x < 13 and y < 38:
            sh = min(6, sh + 1)
        elif x > 18 and y >= 38:
            sh = max(2, sh - 1)

        # Half-lap seam lines where Plank 2 crosses Plank 1 in the center
        if (x, y) in plank1_top and (x, y) in plank2_top:
            if abs(abs(a) - 3.0) < 0.65:
                pset(img, x, y, col("wood", 2))
                continue

        # Cast shadow from the grounded center post toward bottom-right
        if 16 <= x <= 21 and 37 <= y <= 40:
            sh = max(2, sh - 2)

        pset(img, x, y, col("cedar", sh))

    # Outer dark wood outline (wood[0]) around the entire crossed plank foot
    outline_pts = set()
    for fx, fy in foot_body:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = fx + dx, fy + dy
            if (nx, ny) not in foot_body:
                outline_pts.add((fx, fy))
                break

    for ox, oy in outline_pts:
        pset(img, ox, oy, col("wood", 0))

    # Re-establish crisp front step highlight along interior top-to-side lip
    for x, y in all_top:
        if (x, y) not in outline_pts and (x, y + 1) in side_pixels and (x, y + 1) not in outline_pts:
            pset(img, x, y, col("cedar", 5 if x <= 16 else 4))

    # Iron pegs/nails securing the half-lap plank joint
    for nx, ny in ((11, 38), (20, 38), (15, 41)):
        pset(img, nx, ny, col("steel", 1))
        pset(img, nx, ny - 1, col("steel", 5))

    # 2. Short Grounded Vertical Post & Y-Fork (y=19..39)
    # Main timber post trunk (x=13..18, y=26..39)
    post_cols = [
        col("wood", 0),
        col("cedar", 4),
        col("wood", 5),
        col("wood", 4),
        col("wood", 2),
        col("wood", 0),
    ]
    for y in range(26, 40):
        for dx, c_rgba in enumerate(post_cols):
            pset(img, 13 + dx, y, c_rgba)
        # Bark & timber grain accents
        if y in (29, 30, 35):
            pset(img, 14, y, col("cedar", 5))
        if y in (32, 33):
            pset(img, 16, y, col("wood", 1))
    # Mortise base collar where post meets crossed planks
    hline(img, 14, 17, 39, col("wood", 1))
    hline(img, 13, 18, 40, col("wood", 0))

    # Y-fork branches splitting outward from y=26 up to y=19 under the hat
    # Left fork branch: x shifts from 12..15 at y=26 out to 8..12 at y=19
    for y in range(19, 27):
        t = (26 - y) / 7.0
        lx = int(round(12.5 - 4.2 * t))
        pset(img, lx, y, col("wood", 0))
        pset(img, lx + 1, y, col("cedar", 4 if y > 20 else 2))
        pset(img, lx + 2, y, col("wood", 4 if y > 20 else 2))
        pset(img, lx + 3, y, col("wood", 3 if y > 20 else 1))
        pset(img, lx + 4, y, col("wood", 0))

    # Right fork branch: x shifts from 16..19 at y=26 out to 19..23 at y=19
    for y in range(19, 27):
        t = (26 - y) / 7.0
        rx = int(round(15.0 + 4.2 * t))
        pset(img, rx, y, col("wood", 0))
        pset(img, rx + 1, y, col("wood", 4 if y > 20 else 2))
        pset(img, rx + 2, y, col("wood", 2 if y > 20 else 1))
        pset(img, rx + 3, y, col("wood", 1))
        pset(img, rx + 4, y, col("wood", 0))

    # Clean V-crotch split-wood notch at (15..16, 25..26), keeping y=20..24 open between tines
    pset(img, 15, 26, col("cedar", 5))
    pset(img, 16, 26, col("cedar", 4))
    pset(img, 15, 25, col("wood", 0))
    pset(img, 16, 25, col("wood", 0))

    # 3. Rain-Darkened Felt Hunting Hat (y=3..20, x=2..29)
    # 3a. Broad side brims sweeping out left (x=2..10) and right (x=21..29)
    for y in range(10, 19):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 14.3) / 4.2
            # Slight downward droop at outer rain-heavy brim tips
            droop = 0.22 * (dx * dx)
            dist = dx * dx + (dy - droop) * (dy - droop)
            if dist <= 1.0:
                if dist > 0.80:
                    pset(img, x, y, col("midori", 0))
                else:
                    # Top-left lit felt with rain-darkened soaked patches on right & outer basins
                    if x < 10:
                        sh = 4 if (y <= 14 and x >= 4) else 3
                        if (x + y) % 5 == 0 and y >= 15:
                            sh = 2  # rain-darkened spot
                        if y in (12, 13) and 4 <= x <= 7:
                            sh = 5  # damp sheen highlight
                    elif x > 21:
                        sh = 2 if y <= 15 else 1
                        if y == 13 and 23 <= x <= 25:
                            sh = 3
                    else:
                        sh = 2
                    pset(img, x, y, col("midori", sh))

    # 3b. Small pale hunting feather tucked on left side of crown (x=6..8, y=7..12)
    feather_px = [
        (6, 7, "cream", 6), (7, 7, "cream", 4),
        (6, 8, "cream", 5), (7, 8, "cream", 6), (8, 8, "cream", 3),
        (7, 9, "cream", 5), (8, 9, "maple", 4),
        (7, 10, "cream", 4), (8, 10, "cream", 3),
        (8, 11, "wood", 4),
    ]
    for fx, fy, rmp, sh in feather_px:
        pset(img, fx, fy, col(rmp, sh))

    # 3c. Pinched felt hunting hat crown in 3/4 view (y=3..14, x=8..23)
    crown_spans = {
        3: (11, 20),
        4: (10, 21),
        5: (9, 22),
        6: (9, 22),
        7: (9, 22),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
    }
    for y, (lx, rx) in crown_spans.items():
        for x in range(lx, rx + 1):
            if y == 3 or x == lx or x == rx:
                pset(img, x, y, col("midori", 0))
                continue

            if y <= 7:
                # 3/4 top plane of crown with pinched center rain-soaked crease
                if y in (5, 6) and 13 <= x <= 19:
                    sh = 1 if x >= 16 else 2
                elif y == 4 and 11 <= x <= 15:
                    sh = 5
                elif x <= 14:
                    sh = 4
                elif x <= 18:
                    sh = 3
                else:
                    sh = 2
            else:
                # Front/side walls of crown with rain-darkened blotches
                if x <= 11:
                    sh = 4 if y <= 10 else 3
                elif x <= 15:
                    # Soaked dark rain streak down center-right of crown
                    sh = 2 if (x + y) % 3 == 0 else 3
                elif x <= 19:
                    sh = 2 if y <= 10 else 1
                else:
                    sh = 1
            pset(img, x, y, col("midori", sh))

    # Wet specular catchlight on top-left crown bulge
    pset(img, 11, 4, col("midori", 6))
    pset(img, 12, 4, col("midori", 6))
    pset(img, 10, 5, col("midori", 5))

    # Crimson hunting hatband wrapping base of crown (peeks out on both sides behind upturned brim)
    for x in range(9, 23):
        hy = 12 if (x <= 10 or x >= 21) else 13
        sh = 4 if x < 12 else (3 if x < 17 else 2)
        pset(img, x, hy - 1, col("maple", max(1, sh - 1)))
        pset(img, x, hy, col("maple", sh))

    # 3d. Broad Front Brim Turned Up Across the Front (x=6..25, y=12..20)
    # Upper curled lip rises up to y=12 across center (occluding front middle of hatband)
    for x in range(6, 26):
        dx = abs(x - 15.5)
        if dx <= 4.5:
            top_y = 12
            bot_y = 20
        elif dx <= 7.0:
            top_y = 13
            bot_y = 19
        elif dx <= 8.5:
            top_y = 14
            bot_y = 19
        else:
            top_y = 15
            bot_y = 18

        # 1px dark separation crease behind upturned front lip
        if dx <= 6.5:
            pset(img, x, top_y - 1, col("midori", 0))

        for y in range(top_y, bot_y + 1):
            if y == bot_y or x in (6, 25):
                pset(img, x, y, col("midori", 0))
            elif y == top_y:
                # Upturned front brim top lip highlight
                lip_sh = 5 if x <= 14 else (4 if x <= 19 else 3)
                pset(img, x, y, col("midori", lip_sh))
            elif y == bot_y - 1:
                # Lower rain-darkened fold curve at base of upturned brim
                pset(img, x, y, col("midori", 1))
            else:
                # Broad upturned underside face of front brim
                if x <= 11:
                    sh = 4 if y == top_y + 1 else 3
                elif x <= 16:
                    sh = 3 if (x + y) % 4 != 0 else 2
                elif x <= 20:
                    sh = 2
                else:
                    sh = 1 if y >= top_y + 2 else 2
                pset(img, x, y, col("midori", sh))

    # Extra wet glint pixel on top-left curve of upturned front brim
    pset(img, 11, 12, col("midori", 6))
    pset(img, 12, 12, col("midori", 5))

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-log-waffle-stool", 32, 32, draw_log_waffle_stool),
        ("fa-lodge-trail-blanket-pannier", 32, 32, draw_trail_blanket_pannier),
        ("fa-lodge-plank-hat-dryer", 32, 48, draw_plank_hat_dryer),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()