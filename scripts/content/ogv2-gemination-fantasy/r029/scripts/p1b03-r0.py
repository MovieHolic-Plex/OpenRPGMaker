import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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

CLEAR = (0, 0, 0, 0)


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x1, x2, y, col):
    if 0 <= y < h:
        for x in range(max(0, x1), min(w - 1, x2) + 1):
            px[x, y] = col


def rect_fill(px, w, h, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(px, w, h, x1, x2, y, col)


def draw_date_berry(px, w, h, cx, cy, bright=True, shade_bias=0):
    """Draws one plump 5x4 3/4-view amber date berry centered near (cx, cy)."""
    o = PAL["orange"]
    b = PAL["brick"]
    # Outer dark amber outline (5x4 rounded oval)
    for dx in (-1, 0, 1):
        pset(px, w, h, cx + dx, cy - 1, o[0])
        pset(px, w, h, cx + dx, cy + 2, o[0])
    for dy in (0, 1):
        pset(px, w, h, cx - 2, cy + dy, o[0])
        pset(px, w, h, cx + 2, cy + dy, o[0])

    # Interior 3x2 core + bevel pixels for rich 3D volume
    top_hi = o[5] if bright else o[4]
    top_mid = o[4] if shade_bias == 0 else o[3]
    mid_col = o[3] if shade_bias == 0 else o[2]
    low_col = o[2] if shade_bias == 0 else o[1]
    deep_col = b[2] if shade_bias > 0 else o[1]

    pset(px, w, h, cx - 1, cy, top_hi)
    pset(px, w, h, cx, cy, top_mid)
    pset(px, w, h, cx + 1, cy, mid_col)

    pset(px, w, h, cx - 1, cy + 1, mid_col)
    pset(px, w, h, cx, cy + 1, low_col)
    pset(px, w, h, cx + 1, cy + 1, deep_col)


def make_oasis_date_bunch():
    """32x16 px: Heavy bunch of amber dates on sand, 3 lobed clusters on 1 thick hooked golden stem."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), CLEAR)
    px = img.load()
    rng = random.Random(101)

    cr = PAL["cream"]
    so = PAL["soil"]
    st = PAL["straw"]
    yl = PAL["yellow"]
    or_ = PAL["orange"]

    # 1. Warm desert sand pad & contact shadow underneath the date bunch
    sand_rows = {
        9: (6, 26),
        10: (4, 28),
        11: (2, 29),
        12: (1, 30),
        13: (2, 30),
        14: (4, 28),
        15: (8, 24),
    }
    for y, (x1, x2) in sand_rows.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                x == x1
                or x == x2
                or y == 15
                or (y == 9 and 6 <= x <= 26)
                or (y not in sand_rows or x < sand_rows.get(y + 1, (x, x))[0] or x > sand_rows.get(y + 1, (x, x))[1])
            )
            if y == 15 or (x == x2 and y >= 12):
                col = so[1]
            elif x == x1 and y <= 12:
                col = cr[1]
            elif is_edge and y >= 13:
                col = so[2]
            else:
                # Top-left lit desert sand graduating to shaded right sand
                if x + y < 22:
                    col = cr[5]
                elif x + y < 29:
                    col = cr[4]
                elif x + y < 35:
                    col = cr[3]
                else:
                    col = cr[2]
            pset(px, w, h, x, y, col)

    # Subtle wind-blown sand ripples and grains
    for gx, gy, gc in [
        (3, 11, cr[6]), (4, 11, cr[5]), (3, 12, st[4]), (5, 13, cr[4]),
        (27, 11, cr[3]), (28, 12, so[3]), (26, 13, so[2]), (7, 14, so[2]),
        (17, 14, cr[3]), (18, 14, so[3]), (22, 14, so[2]),
    ]:
        if rng.random() >= 0.0:
            pset(px, w, h, gx, gy, gc)

    # Soft opaque contact shadow directly under the heavy lobes and hooked stem
    hline(px, w, h, 3, 7, 10, so[2])
    hline(px, w, h, 7, 27, 12, so[1])
    hline(px, w, h, 8, 27, 13, so[0])
    hline(px, w, h, 9, 16, 14, so[1])
    hline(px, w, h, 19, 26, 14, so[1])
    # Distinct sand cleft highlight/shadow between front-left and front-right lobes
    pset(px, w, h, 17, 13, so[1])
    pset(px, w, h, 18, 13, so[2])

    # 2. Cluster 1: Upper-back lobed cluster (y=1..6, x=11..26)
    upper_lobe_berries = [
        (23, 3, False, 1),
        (19, 2, True, 0),
        (15, 2, True, 0),
        (12, 3, True, 0),
        (21, 4, False, 1),
        (17, 4, True, 0),
        (13, 4, True, 0),
    ]
    for bx, by, brt, sb in upper_lobe_berries:
        draw_date_berry(px, w, h, bx, by, bright=brt, shade_bias=sb)

    # Deep separation crease under upper lobe so 3 lobes stay distinct
    hline(px, w, h, 11, 24, 6, or_[0])

    # 3. Cluster 2: Heavy front-right lobed cluster (x=18..29, y=6..13)
    right_lobe_berries = [
        (26, 8, False, 1),
        (23, 7, True, 0),
        (20, 7, True, 0),
        (27, 10, False, 1),
        (24, 9, False, 0),
        (20, 9, True, 0),
        (25, 11, False, 1),
        (21, 11, True, 0),
    ]
    for bx, by, brt, sb in right_lobe_berries:
        draw_date_berry(px, w, h, bx, by, bright=brt, shade_bias=sb)

    # 4. Cluster 3: Heavy front-left lobed cluster (x=7..17, y=6..13)
    left_lobe_berries = [
        (14, 7, True, 0),
        (10, 7, True, 0),
        (15, 9, False, 0),
        (12, 9, True, 0),
        (9, 9, True, 0),
        (15, 11, False, 1),
        (11, 11, True, 0),
    ]
    for bx, by, brt, sb in left_lobe_berries:
        draw_date_berry(px, w, h, bx, by, bright=brt, shade_bias=sb)

    # Reinforce dark cleft notch between Cluster 2 and Cluster 3
    for cy in range(8, 13):
        pset(px, w, h, 17, cy, or_[0])
    pset(px, w, h, 18, 12, so[0])

    # 5. Thick hooked golden stem & three branching stalks joining the 3 clusters
    # Outline of thick J-hook stem on left (x=1..11, y=1..9)
    hook_outline = [
        (5, 1), (6, 1), (7, 1), (8, 1), (9, 1),
        (4, 2), (10, 2),
        (3, 3), (11, 3),
        (3, 4), (6, 4), (7, 4),
        (1, 5), (2, 5), (3, 5), (6, 5),
        (1, 6), (6, 6),
        (1, 7), (5, 7), (6, 7),
        (2, 8), (5, 8),
        (3, 9), (4, 9),
    ]
    for hx, hy in hook_outline:
        pset(px, w, h, hx, hy, yl[0])

    # Golden stem core with 3/4 top-left highlight and shaded underside
    stem_pixels = [
        # Top arch
        (5, 2, yl[5]), (6, 2, yl[5]), (7, 2, yl[4]), (8, 2, yl[4]), (9, 2, yl[3]),
        (4, 3, yl[5]), (5, 3, yl[4]), (6, 3, yl[3]), (7, 3, yl[2]), (8, 3, yl[4]), (9, 3, yl[3]), (10, 3, yl[3]),
        # Thick vertical hook bend & curled tip
        (4, 4, yl[4]), (5, 4, yl[3]),
        (4, 5, yl[4]), (5, 5, yl[2]),
        (2, 6, yl[4]), (3, 6, yl[1]), (4, 6, yl[3]), (5, 6, yl[2]),
        (2, 7, yl[3]), (3, 7, yl[3]), (4, 7, yl[2]),
        (3, 8, yl[2]), (4, 8, yl[1]),
        # Central crown junction knot (x=8..11, y=4..6)
        (8, 4, yl[4]), (9, 4, yl[4]), (10, 4, yl[3]),
        (8, 5, yl[3]), (9, 5, yl[3]), (10, 5, yl[2]), (7, 5, yl[0]),
        (8, 6, yl[0]), (9, 6, yl[2]),
    ]
    for sx, sy, sc in stem_pixels:
        pset(px, w, h, sx, sy, sc)

    # Three visible golden stalks radiating from junction into the 3 lobed clusters
    # Stalk 1 -> Upper cluster
    pset(px, w, h, 11, 3, yl[4])
    pset(px, w, h, 12, 3, yl[3])
    pset(px, w, h, 11, 2, yl[0])
    pset(px, w, h, 12, 2, yl[0])
    # Stalk 2 -> Front-right cluster
    for sx, sy, sc in [
        (11, 4, yl[3]), (12, 5, yl[4]), (13, 5, yl[3]), (14, 5, yl[3]),
        (15, 6, yl[3]), (16, 6, yl[2]), (17, 6, yl[3]), (18, 7, yl[2]),
        (11, 5, yl[2]), (12, 6, yl[0]), (14, 6, yl[0]), (16, 7, yl[0]),
    ]:
        pset(px, w, h, sx, sy, sc)
    # Stalk 3 -> Front-left cluster
    for sx, sy, sc in [
        (9, 6, yl[3]), (10, 6, yl[3]), (10, 7, yl[2]),
        (8, 7, yl[0]), (11, 6, yl[0]),
    ]:
        pset(px, w, h, sx, sy, sc)

    return img


def make_desert_copper_bath_heater():
    """32x48 px: Bulbous copper water boiler on 3 squat feet, short central chimney, 2 loop handles, low dark front tap."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), CLEAR)
    px = img.load()

    or_ = PAL["orange"]
    br = PAL["brick"]
    ku = PAL["kuro"]
    so = PAL["soil"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on desert floor (y=41..46, x=4..27)
    for y in range(41, 47):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 43.6) / 2.8
            d2 = nx * nx + ny * ny
            if d2 <= 0.42:
                pset(px, w, h, x, y, ink[0])
            elif d2 <= 0.75:
                pset(px, w, h, x, y, so[0])
            elif d2 <= 1.0:
                pset(px, w, h, x, y, so[1])

    # 2. Left & Right Squat Iron Feet (drawn behind/under lower base curve)
    # Left squat foot (x=4..9, y=37..43)
    left_foot = {
        37: (6, 9),
        38: (5, 9),
        39: (5, 9),
        40: (4, 8),
        41: (4, 8),
        42: (4, 8),
        43: (5, 7),
    }
    for y, (x1, x2) in left_foot.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 37 or y == 43 or (y == 42 and x in (4, 8)):
                col = ku[0]
            elif x <= x1 + 1 and y <= 41:
                col = ku[4]
            elif x == x1 + 2:
                col = ku[3]
            else:
                col = ku[2]
            pset(px, w, h, x, y, col)

    # Right squat foot (x=22..27, y=37..43)
    right_foot = {
        37: (22, 25),
        38: (22, 26),
        39: (22, 26),
        40: (23, 27),
        41: (23, 27),
        42: (23, 27),
        43: (24, 26),
    }
    for y, (x1, x2) in right_foot.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 37 or y == 43 or (y == 42 and x in (23, 27)):
                col = ku[0]
            elif x == x1 + 1 and y <= 41:
                col = ku[3]
            elif x == x1 + 2:
                col = ku[2]
            else:
                col = ku[1]
            pset(px, w, h, x, y, col)

    # 3. Two Copper Loop Handles on Left & Right Sides (y=18..28) with transparent cutout holes
    # Left loop handle (x=1..5, y=18..28; cutout at x=3..4, y=21..25)
    for y in range(18, 29):
        for x in range(1, 6):
            if 3 <= x <= 4 and 21 <= y <= 25:
                continue
            if (x == 1 and y in (18, 28)):
                continue
            if (
                (x == 1 and 19 <= y <= 27)
                or (y == 18 and 2 <= x <= 5)
                or (y == 28 and 2 <= x <= 5)
                or (y in (20, 26) and 3 <= x <= 4)
            ):
                pset(px, w, h, x, y, br[0])
            elif y == 19:
                pset(px, w, h, x, y, or_[5] if x <= 3 else or_[4])
            elif y == 27:
                pset(px, w, h, x, y, or_[2] if x <= 3 else br[2])
            elif x == 2:
                pset(px, w, h, x, y, or_[4] if y <= 23 else or_[3])

    # Right loop handle (x=26..30, y=18..28; cutout at x=27..28, y=21..25)
    for y in range(18, 29):
        for x in range(26, 31):
            if 27 <= x <= 28 and 21 <= y <= 25:
                continue
            if (x == 30 and y in (18, 28)):
                continue
            if (
                (x == 30 and 19 <= y <= 27)
                or (y == 18 and 26 <= x <= 29)
                or (y == 28 and 26 <= x <= 29)
                or (y in (20, 26) and 27 <= x <= 28)
            ):
                pset(px, w, h, x, y, br[0])
            elif y == 19:
                pset(px, w, h, x, y, or_[3] if x <= 28 else or_[2])
            elif y == 27:
                pset(px, w, h, x, y, br[2] if x <= 28 else br[1])
            elif x == 29:
                pset(px, w, h, x, y, or_[2] if y <= 23 else br[2])

    # 4. Bulbous Copper Boiler Body & 3/4 Upper Dome (y=7..40, x=5..26)
    profile = {
        7: (11, 20),
        8: (9, 22),
        9: (8, 23),
        10: (7, 24),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (5, 26),
        28: (5, 26),
        29: (6, 25),
        30: (6, 25),
        31: (6, 25),
        32: (7, 24),
        33: (7, 24),
        34: (7, 24),
        35: (7, 24),
        36: (7, 24),
        37: (7, 24),
        38: (7, 24),
        39: (8, 23),
        40: (10, 21),
    }

    for y, (x1, x2) in profile.items():
        prev_span = profile.get(y - 1)
        next_span = profile.get(y + 1)
        span_w = max(1.0, float(x2 - x1))
        for x in range(x1, x2 + 1):
            is_outline = (
                x == x1
                or x == x2
                or prev_span is None
                or next_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_outline:
                pset(px, w, h, x, y, br[0])
                continue

            u = (x - x1) / span_w  # 0.0 left .. 1.0 right
            # 3/4 top dome curve line: curves downward toward viewer at front center
            norm_cx = (x - 15.5) / 10.5
            shoulder_seam_y = int(round(18.6 - 2.6 * (norm_cx * norm_cx)))
            skirt_seam_y = int(round(36.0 - 1.6 * (norm_cx * norm_cx)))

            if y < shoulder_seam_y:
                # 3/4 Top plane / upper dome (strongly lit from top-left)
                dx = (x - 11.0) / 8.0
                dy = (y - 11.5) / 5.5
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 0.42:
                    col = or_[5]
                elif dist < 0.85:
                    col = or_[4]
                elif dist < 1.25:
                    col = or_[3]
                elif u < 0.78:
                    col = br[4]
                else:
                    col = br[2]
            elif y == shoulder_seam_y:
                # Dark hammered seam groove separating 3/4 top dome from bulbous belly
                col = or_[1] if u < 0.55 else br[1]
            elif y == shoulder_seam_y + 1:
                # Raised copper seam lip with periodic rivets
                if x in (8, 11, 14, 17, 20, 23):
                    col = or_[5] if u < 0.45 else (or_[4] if u < 0.72 else br[4])
                else:
                    col = or_[4] if u < 0.42 else (or_[3] if u < 0.72 else br[3])
            elif y < skirt_seam_y:
                # Bulbous copper belly with metallic cylindrical + spherical shading
                vy = (y - 25.0) / 9.0
                if 0.12 <= u <= 0.24 and 21 <= y <= 26:
                    col = or_[5]
                elif 0.08 <= u <= 0.34 and vy < 0.45:
                    col = or_[4]
                elif u < 0.08:
                    col = or_[3]
                elif u < 0.52 and vy < 0.65:
                    col = or_[3]
                elif u < 0.66:
                    col = br[4] if (x + y) % 2 == 0 else or_[2]
                elif u < 0.82:
                    col = br[2] if vy > 0.2 else br[3]
                elif u < 0.92:
                    col = br[1]
                else:
                    # Subtle warm metallic bounce light just inside right outline
                    col = br[2]
            elif y == skirt_seam_y:
                col = br[1] if u > 0.4 else or_[1]
            else:
                # Cylindrical lower firebox skirt (y ~ 36..39)
                if u < 0.32:
                    col = or_[3]
                elif u < 0.58:
                    col = or_[2]
                elif u < 0.80:
                    col = br[2]
                else:
                    col = br[1]

            pset(px, w, h, x, y, col)

    # Small draft slots on left/right sides of lower firebox skirt
    for vx in (9, 10):
        pset(px, w, h, vx, 37, ku[0])
        pset(px, w, h, vx, 38, or_[0])
    for vx in (21, 22):
        pset(px, w, h, vx, 37, ku[0])
        pset(px, w, h, vx, 38, br[0])

    # 5. Third Squat Front-Center Foot (x=13..18, y=40..45)
    front_foot = {
        40: (14, 17),
        41: (13, 18),
        42: (13, 18),
        43: (13, 18),
        44: (13, 18),
        45: (14, 17),
    }
    for y, (x1, x2) in front_foot.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 40 or y == 45 or (y == 44 and x in (13, 18)):
                col = ku[0]
            elif x == 14 and y <= 43:
                col = ku[4]
            elif x == 15:
                col = ku[3]
            elif x == 16:
                col = ku[2]
            else:
                col = ku[1]
            pset(px, w, h, x, y, col)

    # 6. Short Central Chimney & Riveted Collar on Top Dome (x=10..21, y=1..12)
    # Elliptical base collar ring around chimney (cx=15.5, cy=10.5, rx=5.2, ry=2.4)
    for y in range(8, 14):
        for x in range(10, 22):
            nx = (x - 15.5) / 5.2
            ny = (y - 10.5) / 2.4
            d = nx * nx + ny * ny
            if 0.68 <= d <= 1.05:
                if y >= 12 or x >= 20 or x <= 10:
                    pset(px, w, h, x, y, br[0])
                elif x <= 14:
                    pset(px, w, h, x, y, or_[5] if x in (12, 14) else or_[4])
                elif x <= 17:
                    pset(px, w, h, x, y, or_[3])
                else:
                    pset(px, w, h, x, y, br[2])

    # Short vertical chimney cylinder (x=12..19, y=4..10)
    for y in range(4, 11):
        if y == 10:
            x_range = range(13, 19)
        else:
            x_range = range(12, 20)
        for x in x_range:
            if x == 12 or x == 19 or (y == 10 and x in (13, 18)):
                pset(px, w, h, x, y, br[0])
            elif y == 10:
                pset(px, w, h, x, y, or_[1] if x <= 15 else br[1])
            elif x == 13:
                pset(px, w, h, x, y, or_[5] if y <= 7 else or_[4])
            elif x == 14:
                pset(px, w, h, x, y, or_[4])
            elif x <= 16:
                pset(px, w, h, x, y, or_[3])
            elif x == 17:
                pset(px, w, h, x, y, br[3])
            else:
                pset(px, w, h, x, y, br[1])

    # Flared rolled chimney top rim + 3/4 dark interior flue opening (y=1..5, x=11..20)
    chimney_rim = {
        1: (13, 18),
        2: (11, 20),
        3: (11, 20),
        4: (11, 20),
        5: (13, 18),
    }
    for y, (x1, x2) in chimney_rim.items():
        for x in range(x1, x2 + 1):
            if y == 1 or (y in (2, 3, 4) and x in (11, 20)) or (y == 5 and x in (13, 18)) or (y == 4 and x in (12, 19)):
                pset(px, w, h, x, y, br[0])
            elif y in (2, 3) and 13 <= x <= 18:
                # Sooty dark chimney interior visible from 3/4 top-down angle
                pset(px, w, h, x, y, ku[0] if y == 2 or x >= 15 else ink[0])
            elif y == 4:
                # Front rolled copper rim lip
                pset(px, w, h, x, y, or_[5] if x <= 14 else (or_[4] if x <= 16 else or_[2]))
            elif y == 5:
                pset(px, w, h, x, y, br[1] if x >= 16 else or_[1])
            else:
                pset(px, w, h, x, y, or_[4] if x == 12 else br[2])

    # 7. Dark Iron Tap Low on the Front (x=13..18, y=27..35)
    # Cast shadow of tap onto lower copper belly
    pset(px, w, h, 18, 32, br[1])
    pset(px, w, h, 18, 33, br[0])
    pset(px, w, h, 17, 34, br[1])

    # Round mounting boss on boiler front (x=14..17, y=30..33)
    rect_fill(px, w, h, 14, 30, 17, 33, ku[0])
    pset(px, w, h, 15, 31, ku[3])
    pset(px, w, h, 16, 31, ku[2])

    # Top T-handle valve bar (x=13..18, y=27..29)
    hline(px, w, h, 13, 18, 27, ku[0])
    pset(px, w, h, 13, 28, ku[0])
    pset(px, w, h, 14, 28, ku[5])
    pset(px, w, h, 15, 28, ku[5])
    pset(px, w, h, 16, 28, ku[4])
    pset(px, w, h, 17, 28, ku[3])
    pset(px, w, h, 18, 28, ku[0])
    hline(px, w, h, 13, 18, 29, ku[0])
    pset(px, w, h, 15, 29, ku[3])
    pset(px, w, h, 16, 29, ku[2])

    # Forward & downward curved dark tap spout (x=14..17, y=31..35)
    for y in range(32, 36):
        pset(px, w, h, 14, y, ku[0])
        pset(px, w, h, 17, y, ku[0])
    pset(px, w, h, 15, 32, ku[4])
    pset(px, w, h, 16, 32, ku[2])
    pset(px, w, h, 15, 33, ku[3])
    pset(px, w, h, 16, 33, ku[1])
    pset(px, w, h, 15, 34, ku[2])
    pset(px, w, h, 16, 34, ku[1])
    pset(px, w, h, 15, 35, ku[0])
    pset(px, w, h, 16, 35, ku[0])

    return img


def make_caravan_ink_dye_blocks():
    """32x16 px: Three thick wooden cloth-printing blocks on an indigo cloth, one tipped up showing raised ochre diamond and loop grip."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), CLEAR)
    px = img.load()

    nv = PAL["navy"]
    bl = PAL["blue"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    or_ = PAL["orange"]
    ink = PAL["ink"]

    # 1. Draped Indigo Cloth in 3/4 view (x=1..30, y=5..15; left back rises to y=4, right dips to y=6 under loop cutout)
    cloth_spans = {
        4: (4, 11),
        5: (3, 18),
        6: (2, 28),
        7: (2, 29),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (1, 30),
        12: (2, 30),
        13: (2, 29),
        14: (4, 28),
        15: (6, 25),
    }
    for y, (x1, x2) in cloth_spans.items():
        next_s = cloth_spans.get(y + 1)
        prev_s = cloth_spans.get(y - 1)
        for x in range(x1, x2 + 1):
            if y == 15:
                pset(px, w, h, x, y, ink[0])
                continue
            is_border = (
                x == x1
                or x == x2
                or prev_s is None
                or x < prev_s[0]
                or x > prev_s[1]
                or (next_s is not None and (x < next_s[0] or x > next_s[1]))
            )
            if is_border:
                pset(px, w, h, x, y, nv[0])
            else:
                # 3/4 cloth folds & top-left lighting
                fold = (x + 2 * y) % 7
                if x + y < 18:
                    col = bl[3] if fold in (0, 1) else nv[3]
                elif x + y < 29:
                    col = nv[3] if fold != 4 else nv[4]
                elif x + y < 37:
                    col = nv[2]
                else:
                    col = nv[1]
                pset(px, w, h, x, y, col)

    # Subtle woven indigo border dots & small stamped ochre motif on left corner of cloth
    for sx in range(5, 27, 2):
        if sx < 10 or sx > 20:
            pset(px, w, h, sx, 13, nv[4])
    # Tiny freshly-printed ochre diamond impression on the cloth at left-front (x=5..7, y=11..13)
    pset(px, w, h, 6, 11, yl[3])
    pset(px, w, h, 5, 12, yl[3])
    pset(px, w, h, 6, 12, yl[4])
    pset(px, w, h, 7, 12, yl[2])
    pset(px, w, h, 6, 13, yl[2])

    # Cast shadows of the 3 blocks onto the indigo cloth
    rect_fill(px, w, h, 3, 10, 9, 10, nv[0])
    hline(px, w, h, 4, 9, 11, nv[1])
    rect_fill(px, w, h, 11, 13, 21, 14, nv[0])
    rect_fill(px, w, h, 24, 13, 29, 13, nv[0])

    # 2. Block 1 (Left flat thick wooden cloth-printing block, x=2..8, y=2..10)
    # Main block box (x=2..8, y=3..10): 3/4 top plane y=4..6, front thickness y=7..9
    rect_fill(px, w, h, 2, 3, 8, 10, wd[0])
    # 3/4 top wooden face
    hline(px, w, h, 3, 7, 4, cd[5])
    hline(px, w, h, 3, 7, 5, cd[4])
    pset(px, w, h, 3, 6, cd[5])
    hline(px, w, h, 4, 7, 6, wd[5])
    # Thick vertical front wooden wall
    hline(px, w, h, 3, 7, 7, wd[4])
    hline(px, w, h, 3, 7, 8, wd[3])
    # Dark indigo/ochre dye-stained bottom printing edge
    hline(px, w, h, 3, 7, 9, nv[1])
    pset(px, w, h, 5, 9, yl[1])
    # Small carved wooden grip ridge on top (x=4..6, y=2..4)
    hline(px, w, h, 4, 6, 2, wd[0])
    pset(px, w, h, 3, 3, wd[0])
    pset(px, w, h, 7, 3, wd[0])
    pset(px, w, h, 4, 3, cd[6])
    pset(px, w, h, 5, 3, cd[5])
    pset(px, w, h, 6, 3, wd[5])
    pset(px, w, h, 4, 4, wd[3])
    pset(px, w, h, 5, 4, wd[3])
    pset(px, w, h, 6, 4, wd[2])

    # 3. Block 2 (Right flat thick wooden cloth-printing block, x=24..30, y=5..13)
    rect_fill(px, w, h, 24, 6, 30, 13, wd[0])
    # 3/4 top wooden face (y=7..9)
    hline(px, w, h, 25, 29, 7, cd[4])
    hline(px, w, h, 25, 29, 8, wd[5])
    hline(px, w, h, 25, 29, 9, wd[4])
    pset(px, w, h, 25, 8, cd[4])
    # Thick front vertical face (y=10..11) + dyed stamp base (y=12)
    hline(px, w, h, 25, 29, 10, wd[3])
    hline(px, w, h, 25, 29, 11, wd[2])
    hline(px, w, h, 25, 29, 12, dw[1])
    # Top carved block handle (x=26..28, y=5..7)
    hline(px, w, h, 26, 28, 5, wd[0])
    pset(px, w, h, 25, 6, wd[0])
    pset(px, w, h, 29, 6, wd[0])
    pset(px, w, h, 26, 6, cd[5])
    pset(px, w, h, 27, 6, cd[4])
    pset(px, w, h, 28, 6, wd[4])
    hline(px, w, h, 26, 28, 7, wd[3])

    # 4. Block 3 (Center-front HERO block tipped up to show raised ochre diamond AND loop grip!)
    # 4a. Protruding Back Loop Grip (x=19..23, y=1..6) with 2x2 transparent cutout hole at (20..21, 3..4)
    hline(px, w, h, 19, 22, 1, wd[0])
    pset(px, w, h, 19, 2, cd[5])
    pset(px, w, h, 20, 2, cd[6])
    pset(px, w, h, 21, 2, cd[5])
    pset(px, w, h, 22, 2, cd[4])
    pset(px, w, h, 23, 2, wd[0])

    # Right loop arch & 2x2 transparent center hole
    pset(px, w, h, 20, 3, CLEAR)
    pset(px, w, h, 21, 3, CLEAR)
    pset(px, w, h, 20, 4, CLEAR)
    pset(px, w, h, 21, 4, CLEAR)
    pset(px, w, h, 22, 3, cd[4])
    pset(px, w, h, 23, 3, wd[0])
    pset(px, w, h, 22, 4, wd[5])
    pset(px, w, h, 23, 4, wd[0])

    # Lower return bar of loop grip
    pset(px, w, h, 20, 5, wd[4])
    pset(px, w, h, 21, 5, wd[3])
    pset(px, w, h, 22, 5, wd[2])
    pset(px, w, h, 23, 5, wd[0])
    hline(px, w, h, 20, 22, 6, wd[0])

    # 4b. Thick 3D Wooden Body Depth behind the tilted stamp face (x=10..20, y=2..13)
    # Top thickness bevel (y=2..4, x=11..19)
    hline(px, w, h, 11, 18, 2, wd[0])
    hline(px, w, h, 10, 18, 3, cd[5])
    pset(px, w, h, 10, 3, wd[0])
    pset(px, w, h, 19, 3, wd[0])
    # Right side thickness wall (x=18..20, y=4..12)
    for y in range(4, 13):
        pset(px, w, h, 18, y, wd[5] if y <= 7 else wd[3])
        pset(px, w, h, 19, y, wd[4] if y <= 7 else wd[2])
        pset(px, w, h, 20, y, wd[0])
    pset(px, w, h, 18, 13, wd[0])
    pset(px, w, h, 19, 13, wd[0])

    # 4c. Tilted Stamp Face (x=9..17, y=4..13)
    # Outer frame & dark outline of stamp face
    hline(px, w, h, 10, 17, 4, cd[6])
    pset(px, w, h, 9, 4, wd[0])
    for y in range(5, 13):
        pset(px, w, h, 9, y, wd[0])
        pset(px, w, h, 17, y, cd[4] if y <= 8 else wd[4])
    hline(px, w, h, 9, 17, 13, wd[0])

    # Dark dye-stained recessed wood cavity (x=10..16, y=5..12)
    for y in range(5, 13):
        for x in range(10, 17):
            if y == 5 or x == 10:
                pset(px, w, h, x, y, dw[1])
            else:
                pset(px, w, h, x, y, dw[2] if (x + y) % 2 == 0 else wd[1])

    # 4d. Raised Ochre Diamond Relief centered at (13, 8)
    # 1px dark shadow & extruded 3D ochre relief wall under the raised diamond
    for rx, ry, rc in [
        (13, 12, dw[0]), (14, 11, dw[0]), (15, 10, dw[0]),
        (11, 9, yl[1]), (12, 10, yl[1]), (13, 11, yl[1]),
        (14, 10, or_[1]), (15, 9, yl[0]),
    ]:
        pset(px, w, h, rx, ry, rc)

    # Raised 5x5 top ochre diamond face (|x - 13| + |y - 8| <= 2)
    diamond_pixels = [
        (13, 6, yl[5]),
        (12, 7, yl[5]), (13, 7, yl[4]), (14, 7, yl[4]),
        (11, 8, yl[5]), (12, 8, yl[4]), (13, 8, yl[4]), (14, 8, yl[3]), (15, 8, yl[2]),
        (12, 9, yl[3]), (13, 9, yl[3]), (14, 9, yl[2]),
        (13, 10, yl[2]),
    ]
    for dx, dy, dc in diamond_pixels:
        pset(px, w, h, dx, dy, dc)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-date-bunch", (32, 16), make_oasis_date_bunch()),
        ("fa-desert-copper-bath-heater", (32, 48), make_desert_copper_bath_heater()),
        ("fa-caravan-ink-dye-blocks", (32, 16), make_caravan_ink_dye_blocks()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()