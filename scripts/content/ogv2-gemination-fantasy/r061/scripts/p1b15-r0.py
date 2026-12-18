import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for ramp in RAMPS.values() for rgba in ramp}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = rgba

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def vline(self, x, y1, y2, rgba):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, rgba)

    def hline(self, x1, x2, y, rgba):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, rgba)


def clean_mask(mask, w, h):
    cleaned = set(mask)
    for y in range(h):
        for x in range(w):
            if (x, y) not in cleaned:
                if all(
                    (nx, ny) in cleaned
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                ):
                    cleaned.add((x, y))
    to_remove = set()
    for (x, y) in cleaned:
        if not any(
            (nx, ny) in cleaned
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        ):
            to_remove.add((x, y))
    return cleaned - to_remove


def is_contour(x, y, mask, w, h):
    if x <= 0 or x >= w - 1 or y <= 0 or y >= h - 1:
        return True
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_ellipse_shadow(canvas, ellipses, outer_col, inner_col):
    for y in range(canvas.h):
        for x in range(canvas.w):
            min_d = 999.0
            for (cx, cy, rx, ry) in ellipses:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < min_d:
                    min_d = d
            if min_d <= 0.56:
                canvas.set(x, y, inner_col)
            elif min_d <= 1.0:
                canvas.set(x, y, outer_col)


def draw_wind_pruned_spruce():
    w, h = 32, 48
    c = PixelCanvas(w, h)
    cha = RAMPS["cha"]
    grn = RAMPS["green"]
    soil = RAMPS["soil"]

    # 1. Opaque soft contact shadow anchored under root flare and windswept boughs
    draw_ellipse_shadow(
        c,
        [(9.2, 44.2, 6.4, 2.2), (18.2, 44.6, 7.6, 1.7)],
        soil[1],
        soil[0],
    )

    # 2. Bare russet trunk down the left (windward) side
    trunk_spans = {
        4: (7, 8),
        5: (7, 8),
        6: (7, 9),
        7: (7, 9),
        8: (7, 9),
        9: (6, 9),
        10: (6, 9),
        11: (6, 9),
        12: (6, 9),
        13: (6, 9),
        14: (6, 9),
        15: (6, 9),
        16: (6, 10),
        17: (6, 10),
        18: (6, 10),
        19: (6, 10),
        20: (6, 10),
        21: (6, 10),
        22: (6, 10),
        23: (6, 10),
        24: (6, 10),
        25: (6, 10),
        26: (6, 10),
        27: (6, 11),
        28: (6, 11),
        29: (6, 11),
        30: (6, 11),
        31: (6, 11),
        32: (6, 11),
        33: (6, 11),
        34: (6, 11),
        35: (6, 11),
        36: (6, 11),
        37: (6, 11),
        38: (5, 11),
        39: (5, 11),
        40: (5, 11),
        41: (5, 12),
        42: (5, 12),
        43: (6, 11),
    }

    trunk_mask = set()
    for y, (x0, x1) in trunk_spans.items():
        for x in range(x0, x1 + 1):
            trunk_mask.add((x, y))

    # Flared 3/4 roots at trunk base
    root_pixels = [
        (3, 44), (4, 43), (4, 44), (5, 43), (5, 44), (6, 44),
        (7, 44), (8, 44), (8, 45), (9, 44), (9, 45),
        (10, 44), (11, 43), (11, 44), (12, 43), (12, 44), (13, 44),
    ]
    # Wind-snapped bare branch nubs on windward left flank
    wind_stubs = [
        (4, 17), (5, 17), (5, 18),
        (4, 29), (5, 29), (5, 30),
    ]
    # Branch collars extending right into the three boughs
    branch_collars = [
        (9, 9), (10, 9), (10, 10), (11, 10),
        (10, 20), (11, 20), (11, 21), (12, 21),
        (11, 32), (12, 32), (12, 33), (13, 33),
    ]
    for pt in root_pixels + wind_stubs + branch_collars:
        trunk_mask.add(pt)

    trunk_mask = clean_mask(trunk_mask, w, h)

    for (x, y) in trunk_mask:
        if is_contour(x, y, trunk_mask, w, h):
            c.set(x, y, cha[0])
        else:
            row_xs = sorted(px for (px, py) in trunk_mask if py == y and not is_contour(px, py, trunk_mask, w, h))
            if not row_xs:
                c.set(x, y, cha[3])
                continue
            min_x, max_x = row_xs[0], row_xs[-1]
            dx = x - min_x
            span = max(1, max_x - min_x)
            grain = (x * 3 + y // 2) % 4
            if dx == 0:
                col = cha[6] if (grain == 0 and 7 <= y <= 38) else cha[5]
            elif dx == 1 and span >= 2:
                col = cha[4] if grain != 1 else cha[3]
            elif x >= max_x:
                col = cha[1] if (y in (11, 12, 22, 23, 24, 34, 35, 36)) else cha[2]
            else:
                col = cha[3] if grain != 2 else cha[2]
            c.set(x, y, col)

    # Extra 3/4 top-plane root ridge highlights
    c.set(5, 42, cha[5])
    c.set(6, 41, cha[6])
    c.set(8, 43, cha[4])
    c.set(11, 42, cha[3])

    # 3. Three deep-green spruce boughs sweeping to the right
    bough_1 = {
        9: (6, 11),
        10: (5, 12),
        11: (4, 13),
        12: (4, 14),
        13: (4, 13),
        14: (4, 12),
        15: (5, 13),
        16: (5, 14),
        17: (5, 15),
        18: (6, 14),
        19: (6, 13),
        20: (7, 14),
        21: (7, 14),
        22: (8, 13),
        23: (8, 12),
        24: (9, 12),
        25: (9, 11),
    }

    bough_2 = {
        9: (17, 23),
        10: (16, 24),
        11: (16, 25),
        12: (16, 26),
        13: (16, 25),
        14: (16, 24),
        15: (16, 25),
        16: (16, 26),
        17: (17, 27),
        18: (17, 26),
        19: (17, 25),
        20: (17, 26),
        21: (18, 27),
        22: (18, 26),
        23: (18, 25),
        24: (19, 26),
        25: (19, 25),
        26: (20, 24),
        27: (20, 23),
        28: (21, 22),
    }

    bough_3 = {
        10: (29, 36),
        11: (28, 37),
        12: (28, 38),
        13: (28, 39),
        14: (28, 38),
        15: (28, 37),
        16: (28, 38),
        17: (29, 39),
        18: (29, 40),
        19: (29, 39),
        20: (29, 38),
        21: (30, 39),
        22: (30, 40),
        23: (30, 39),
        24: (31, 38),
        25: (31, 39),
        26: (31, 39),
        27: (32, 38),
        28: (33, 37),
        29: (33, 36),
        30: (34, 36),
    }

    def render_bough(col_spans, bough_idx):
        mask = set()
        for x, (y0, y1) in col_spans.items():
            for y in range(y0, y1 + 1):
                mask.add((x, y))

        min_bx = min(col_spans.keys())
        max_bx = max(col_spans.keys())

        for (x, y) in mask:
            if is_contour(x, y, mask, w, h):
                c.set(x, y, grn[0])
                continue
            y0, y1 = col_spans[x]
            iy0, iy1 = y0 + 1, y1 - 1
            if iy1 <= iy0:
                c.set(x, y, grn[2])
                continue
            t = (y - iy0) / float(iy1 - iy0)
            xt = (x - min_bx) / float(max(1, max_bx - min_bx))
            tuft_wave = ((x - y) % 3 == 0)

            # 3/4 top needle plane (upper ~38% of bough height)
            if t <= 0.36:
                if bough_idx > 0 and xt < 0.24 and y == iy0:
                    col = grn[2]
                elif xt < 0.45 and y == iy0 and ((x + bough_idx) % 3 == 0):
                    col = grn[5]
                elif xt < 0.72:
                    col = grn[4] if (y == iy0 or tuft_wave) else grn[3]
                else:
                    col = grn[3]
            elif t <= 0.68:
                if xt < 0.65 and tuft_wave:
                    col = grn[3]
                else:
                    col = grn[2]
            else:
                col = grn[1] if (t > 0.82 or xt > 0.65 or not tuft_wave) else grn[2]
            c.set(x, y, col)

        # Internal needle-fan tuck creases above notches for layered spruce depth
        for x, (y0, y1) in col_spans.items():
            prev_y1 = col_spans.get(x - 1, (y0, y1))[1]
            next_y1 = col_spans.get(x + 1, (y0, y1))[1]
            if y1 < prev_y1 and y1 <= next_y1 and (y1 - y0) >= 6:
                c.set(x, y1 - 1, grn[0])
                if (x, y1 - 2) in mask and not is_contour(x, y1 - 2, mask, w, h):
                    c.set(x, y1 - 2, grn[1])

    # Render bottom-to-top so upper boughs overlap cleanly
    render_bough(bough_3, 2)
    render_bough(bough_2, 1)
    render_bough(bough_1, 0)

    return c.img


def draw_cracked_wild_gourd():
    w, h = 32, 16
    c = PixelCanvas(w, h)
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    wood = RAMPS["wood"]
    soil = RAMPS["soil"]

    # 1. Soft opaque contact shadow beneath upper bulb, waist, and split lower bulb
    for x in range(5, 11):
        c.set(x, 13, soil[0] if 6 <= x <= 9 else soil[1])
    for x in range(6, 10):
        c.set(x, 14, soil[1])
    for x in range(11, 15):
        c.set(x, 12, soil[1])
        if x in (11, 14):
            c.set(x, 13, soil[1])
    for x in range(15, 29):
        c.set(x, 14, soil[0] if 17 <= x <= 27 else soil[1])
    for x in range(18, 29):
        c.set(x, 15, soil[0] if 21 <= x <= 26 else soil[1])

    # 2. Intact upper bulb (left), pinched waist (center-left), and bulbous base before split
    intact_spans = {
        4: (5, 10),
        5: (4, 11),
        6: (3, 12),
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (4, 11),
        11: (5, 11),
        12: (5, 10),
        13: (5, 10),
        14: (4, 11),
        15: (3, 12),
        16: (2, 13),
        17: (2, 13),
        18: (2, 13),
    }

    for x, (y0, y1) in intact_spans.items():
        c.set(x, y0, cedar[0])
        c.set(x, y1, cedar[0])
        if x == 4:
            for y in range(y0, y1 + 1):
                c.set(x, y, cedar[0])
            continue

        iy0, iy1 = y0 + 1, y1 - 1
        in_waist = (11 <= x <= 13)
        for y in range(iy0, iy1 + 1):
            t = (y - iy0) / float(max(1, iy1 - iy0))
            if t <= 0.28:
                # 3/4 top plane of gourd domes and waist
                if (x in (7, 8) and y == 4) or (x in (16, 17) and y == 3):
                    col = cream[5]
                elif (6 <= x <= 9) or (15 <= x <= 18):
                    col = cedar[6]
                else:
                    col = cedar[5]
            elif t <= 0.55:
                col = cedar[4] if not in_waist else cedar[3]
            elif t <= 0.80:
                col = cedar[3] if not in_waist else cedar[2]
            else:
                col = cedar[1] if (y == iy1 and (in_waist or x >= 15)) else cedar[2]
            c.set(x, y, col)

    # Dry rind texture speckles
    c.set(9, 8, cedar[2])
    c.set(7, 9, cedar[2])
    c.set(15, 8, cedar[3])
    c.set(15, 10, cedar[2])

    # 3. Dried curved woody stem on far left
    for sx in (1, 2, 3):
        c.set(sx, 6, wood[0])
    c.set(1, 7, wood[0])
    c.set(2, 7, wood[5])
    c.set(3, 7, wood[4])
    c.set(4, 7, wood[3])
    c.set(1, 8, wood[0])
    c.set(2, 8, wood[2])
    c.set(3, 8, wood[2])
    c.set(4, 8, wood[1])
    c.set(2, 9, wood[0])
    c.set(3, 9, wood[0])
    c.set(4, 9, cedar[1])

    # 4. Split fissure and dark hollow interior cavity with two pale dried seeds
    c.set(16, 7, cedar[1])
    c.set(17, 7, cedar[0])
    c.set(18, 5, cream[3])
    c.set(18, 6, cedar[0])
    c.set(18, 7, wood[0])
    c.set(18, 8, cedar[0])
    c.set(18, 9, cream[3])

    cavity_cols = {
        19: [(6, wood[0]), (7, wood[0]), (8, wood[0])],
        20: [(6, wood[0]), (7, wood[1]), (8, cream[4])],
        21: [(6, wood[1]), (7, wood[1]), (8, cedar[3])],
        22: [(6, wood[1]), (7, wood[0]), (8, wood[0])],
        23: [(6, cedar[1]), (7, cream[3]), (8, wood[0])],
        24: [(6, cedar[1]), (7, wood[1]), (8, wood[0])],
        25: [(5, cedar[0]), (6, cedar[0]), (7, cedar[0]), (8, cedar[0])],
    }
    for x, entries in cavity_cols.items():
        for (y, col) in entries:
            c.set(x, y, col)

    # 5. Upper thick curling lip (arching up-right and curling back at tip)
    upper_lip = {
        19: [(2, cedar[0]), (3, cedar[6]), (4, cedar[5]), (5, cream[4]), (6, cedar[0])],
        20: [(1, cedar[0]), (2, cedar[6]), (3, cedar[5]), (4, cream[4]), (5, cream[3]), (6, cedar[0])],
        21: [(1, cedar[0]), (2, cream[5]), (3, cedar[5]), (4, cream[4]), (5, cedar[0])],
        22: [(1, cedar[0]), (2, cedar[6]), (3, cedar[5]), (4, cream[4]), (5, cedar[0])],
        23: [(1, cedar[0]), (2, cedar[6]), (3, cream[5]), (4, cream[3]), (5, cedar[0])],
        24: [(1, cedar[0]), (2, cedar[5]), (3, cream[4]), (4, cream[3]), (5, cedar[0])],
        25: [(0, cedar[0]), (1, cedar[6]), (2, cedar[5]), (3, cream[4]), (4, cedar[0])],
        26: [(0, cedar[0]), (1, cedar[6]), (2, cream[5]), (3, cream[3]), (4, cedar[0])],
        27: [(0, cedar[0]), (1, cedar[5]), (2, cream[4]), (3, cream[3]), (4, cedar[0])],
        28: [(0, cedar[0]), (1, cream[5]), (2, cream[4]), (3, cedar[3]), (4, cedar[0])],
        29: [(0, cedar[0]), (1, cream[4]), (2, cedar[4]), (3, cedar[0])],
        30: [(1, cedar[0]), (2, cedar[0])],
    }
    for x, entries in upper_lip.items():
        for (y, col) in entries:
            c.set(x, y, col)

    # 6. Lower thick curling lip (showing thick pale upward-facing pith rim above tan outer rind)
    lower_lip = {
        19: [(8, cedar[0]), (9, cream[4]), (10, cedar[4]), (11, cedar[3]), (12, cedar[1]), (13, cedar[0])],
        20: [(8, cedar[0]), (9, cream[4]), (10, cream[3]), (11, cedar[3]), (12, cedar[2]), (13, cedar[0])],
        21: [(9, cedar[0]), (10, cream[4]), (11, cream[3]), (12, cedar[3]), (13, cedar[1]), (14, cedar[0])],
        22: [(9, cedar[0]), (10, cream[4]), (11, cream[3]), (12, cedar[3]), (13, cedar[1]), (14, cedar[0])],
        23: [(9, cedar[0]), (10, cream[4]), (11, cream[2]), (12, cedar[2]), (13, cedar[1]), (14, cedar[0])],
        24: [(9, cedar[0]), (10, cream[4]), (11, cream[3]), (12, cedar[3]), (13, cedar[1]), (14, cedar[0])],
        25: [(9, cedar[0]), (10, cream[4]), (11, cream[3]), (12, cedar[3]), (13, cedar[2]), (14, cedar[0])],
        26: [(9, cedar[0]), (10, cream[4]), (11, cream[3]), (12, cedar[4]), (13, cedar[2]), (14, cedar[0])],
        27: [(10, cedar[0]), (11, cream[4]), (12, cream[3]), (13, cedar[3]), (14, cedar[0])],
        28: [(10, cedar[0]), (11, cream[4]), (12, cream[2]), (13, cedar[2]), (14, cedar[0])],
        29: [(11, cedar[0]), (12, cream[3]), (13, cedar[2]), (14, cedar[0])],
        30: [(12, cedar[0]), (13, cedar[0])],
    }
    for x, entries in lower_lip.items():
        for (y, col) in entries:
            c.set(x, y, col)

    return c.img


def make_oak_leaf_mask(w, h, x0, y0, angle_deg, length, width_scale):
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -uy, ux

    # Distinct paired oak lobes separated by deep rounded sinuses
    discs = [
        (0.14, 0.0, 1.25 * width_scale),
        (0.32, -1.58 * width_scale, 1.55 * width_scale),
        (0.32, 1.58 * width_scale, 1.55 * width_scale),
        (0.48, 0.0, 1.22 * width_scale),
        (0.64, -1.98 * width_scale, 1.75 * width_scale),
        (0.64, 1.98 * width_scale, 1.75 * width_scale),
        (0.80, 0.0, 1.18 * width_scale),
        (0.93, 0.0, 1.65 * width_scale),
    ]

    centers = []
    for (t, v_off, r) in discs:
        cx = x0 + (t * length) * ux + v_off * vx
        cy = y0 + (t * length) * uy + v_off * vy
        centers.append((cx, cy, r))

    mask = set()
    for py in range(h):
        for px in range(w):
            for (cx, cy, r) in centers:
                if (px - cx) ** 2 + (py - cy) ** 2 <= r * r:
                    mask.add((px, py))
                    break

    return clean_mask(mask, w, h), (ux, uy, vx, vy)


def draw_crook_root_sapling():
    w, h = 32, 32
    c = PixelCanvas(w, h)
    wood = RAMPS["wood"]
    fol = RAMPS["foliage"]
    soil = RAMPS["soil"]

    # 1. Ground contact shadow under root anchor and projected under low sideways crook
    draw_ellipse_shadow(
        c,
        [(7.5, 28.6, 5.0, 1.7), (17.5, 29.0, 7.6, 1.35)],
        soil[1],
        soil[0],
    )

    # 2. Crooked young oak trunk: emerges left, bends sideways right above ground, bare elbow, straight up
    trunk_mask = set()

    # Left root flare & ground emergence (x=3..11, y=22..29)
    root_pts = [
        (3, 28), (4, 27), (4, 28), (5, 26), (5, 27), (5, 28),
        (6, 22), (6, 23), (6, 24), (6, 25), (6, 26), (6, 27), (6, 28),
        (7, 21), (7, 22), (7, 23), (7, 24), (7, 25), (7, 26), (7, 27), (7, 28), (7, 29),
        (8, 21), (8, 22), (8, 23), (8, 24), (8, 25), (8, 26), (8, 27), (8, 28), (8, 29),
        (9, 21), (9, 22), (9, 23), (9, 24), (9, 25), (9, 26), (9, 27), (9, 28),
        (10, 27), (10, 28), (11, 28),
    ]
    for pt in root_pts:
        trunk_mask.add(pt)

    # Sideways bend just above the ground (clear air gap above y=28..29 shadow)
    for x in range(9, 14):
        for y in range(21, 26):
            trunk_mask.add((x, y))
    for x in range(14, 19):
        for y in range(22, 27):
            trunk_mask.add((x, y))

    # Prominent bare elbow turning straight up (x=19..24, y=20..26)
    elbow_cols = {
        19: (13, 26),
        20: (13, 26),
        21: (13, 26),
        22: (13, 26),
        23: (18, 25),
        24: (21, 24),
    }
    for x, (y0, y1) in elbow_cols.items():
        for y in range(y0, y1 + 1):
            trunk_mask.add((x, y))

    trunk_mask = clean_mask(trunk_mask, w, h)

    for (x, y) in trunk_mask:
        if is_contour(x, y, trunk_mask, w, h):
            c.set(x, y, wood[0])
            continue

        # Vertical upright riser above elbow (x=19..23, y=13..20)
        if x >= 19 and y <= 20:
            under_crown_shadow = (y <= 16)
            if x == 20:
                col = wood[3] if under_crown_shadow else wood[6]
            elif x == 21:
                col = wood[2] if under_crown_shadow else wood[4]
            else:
                col = wood[1] if under_crown_shadow else wood[2]
        # Horizontal sideways crook & bare elbow (y=21..26)
        elif 9 <= x <= 23 and 21 <= y <= 26:
            top_y = min(py for (px, py) in trunk_mask if px == x)
            dy = y - top_y
            if dy == 1:
                # 3/4 top bark plane catching top-left light
                col = wood[6] if (x <= 14 or (x in (20, 21) and y == 21)) else wood[5]
            elif dy == 2:
                col = wood[4] if ((x + y) % 3 != 0) else wood[3]
            else:
                col = wood[2] if x < 20 else wood[1]
        # Root base on left
        else:
            if x <= 7 and y <= 26:
                col = wood[6] if y <= 23 else wood[5]
            elif x == 8 and y <= 26:
                col = wood[4]
            else:
                col = wood[3] if y <= 27 else wood[2]
        c.set(x, y, col)

    # Extra bark & elbow joint highlights
    c.set(7, 22, wood[6])
    c.set(20, 21, wood[5])
    c.set(22, 23, wood[3])
    c.set(23, 22, wood[2])

    # 3. Single cluster of 5 oversized lobed oak leaves over the bare elbow (leaves y=16..26 bare)
    leaf_specs = [
        # (x0, y0, angle_deg, length, width_scale, base_tier, cast_shadow)
        (20.5, 10.5, 12.0, 8.8, 0.90, 0, False),    # Lower-right leaf
        (18.5, 10.5, 168.0, 10.5, 0.95, 1, False),  # Lower-left leaf
        (20.5, 9.5, -28.0, 9.2, 0.92, 1, False),    # Upper-right leaf
        (18.5, 9.5, -150.0, 10.5, 0.95, 2, False),  # Upper-left sunlit leaf
        (19.5, 11.2, -95.0, 8.8, 1.00, 2, True),    # Top-center 3/4 crown leaf
    ]

    for (x0, y0, ang, length, wscale, tier, cast_sh) in leaf_specs:
        lmask, (ux, uy, vx, vy) = make_oak_leaf_mask(w, h, x0, y0, ang, length, wscale)

        # Subtle 1px overlap shadow on underlying foliage for crisp leaf separation
        if cast_sh:
            for (lx, ly) in lmask:
                sx, sy = lx + 1, ly + 1
                if (sx, sy) not in lmask and 0 <= sx < w and 0 <= sy < h:
                    existing = c.get(sx, sy)
                    if existing in fol and existing != fol[0]:
                        c.set(sx, sy, fol[1])

        for (lx, ly) in lmask:
            if is_contour(lx, ly, lmask, w, h):
                c.set(lx, ly, fol[0])
                continue

            rx, ry = lx - x0, ly - y0
            along = rx * ux + ry * uy
            perp = rx * vx + ry * vy

            # Light vector from top-left (-0.7, -0.7)
            lit_score = -(lx - x0) * 0.12 - (ly - y0) * 0.16

            # Central oak leaf midrib vein
            if abs(perp) <= 0.55 and 1.2 <= along <= length * 0.84:
                vein_idx = min(6, 4 + tier)
                c.set(lx, ly, fol[vein_idx])
                continue

            # Planar shading across upper-left vs lower-right half of blade
            blade_light = (-0.707 * (lx - (x0 + along * ux)) - 0.707 * (ly - (y0 + along * uy)))
            shade = 2 + tier
            if blade_light > 0.45 or lit_score > 0.75:
                shade += 1
            elif blade_light < -0.55:
                shade -= 1

            # Extra top-left specular accent on crown and upper-left oak lobes
            if tier == 2 and blade_light > 0.8 and ly <= 8 and ((lx + ly) % 2 == 0):
                shade = 6

            shade = max(1, min(6, shade))
            c.set(lx, ly, fol[shade])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at index {idx} is not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wind-pruned-spruce", (32, 48), draw_wind_pruned_spruce()),
        ("fa-cracked-wild-gourd", (32, 16), draw_cracked_wild_gourd()),
        ("fa-crook-root-sapling", (32, 32), draw_crook_root_sapling()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()