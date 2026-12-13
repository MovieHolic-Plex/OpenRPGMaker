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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


class Layer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def px(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def erase(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, rgb):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, rgb)

    def vline(self, x, y1, y2, rgb):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, rgb)

    def rect(self, x1, y1, x2, y2, rgb):
        self.draw.rectangle([x1, y1, x2, y2], fill=(rgb[0], rgb[1], rgb[2], 255))

    def poly(self, pts, rgb):
        self.draw.polygon(pts, fill=(rgb[0], rgb[1], rgb[2], 255))

    def outline4(self, outline_rgb, skip_predicate=None):
        filled = set()
        for y in range(self.h):
            for x in range(self.w):
                if self.pix[x, y][3] == 255:
                    filled.add((x, y))
        to_add = []
        for x, y in filled:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in filled:
                    if skip_predicate is None or not skip_predicate(nx, ny):
                        to_add.append((nx, ny))
        for nx, ny in to_add:
            self.px(nx, ny, outline_rgb)

    def blit_to(self, target):
        for y in range(self.h):
            for x in range(self.w):
                c = self.pix[x, y]
                if c[3] == 255:
                    target.px(x, y, (c[0], c[1], c[2]))


def draw_willow_boat_linen_hamper():
    w, h = 32, 32
    canvas = Layer(w, h)
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    white = PAL["white"]
    kinari = PAL["kinari"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadow beneath the flat wicker foot
    canvas.hline(7, 24, 26, asphalt[1])
    canvas.hline(5, 26, 27, asphalt[1])
    canvas.hline(7, 24, 27, asphalt[0])
    canvas.hline(6, 25, 28, asphalt[1])
    canvas.hline(8, 23, 28, asphalt[0])
    canvas.hline(9, 22, 29, asphalt[1])

    # 2. Flat wicker foot
    foot = Layer(w, h)
    foot_spans = {24: (8, 23), 25: (7, 24), 26: (8, 23)}
    for y, (x1, x2) in foot_spans.items():
        for x in range(x1, x2 + 1):
            twist = (x + y) % 2
            if x < 12:
                col = straw[4] if (twist == 0 and y < 26) else cedar[4]
            elif x <= 19:
                col = straw[3] if (twist == 0 and y < 26) else cedar[3]
            else:
                col = cedar[2] if y < 26 else cedar[1]
            if y == 26 and x >= 13:
                col = cedar[2] if x <= 19 else cedar[1]
            foot.px(x, y, col)
    foot.outline4(cedar[0])
    foot.blit_to(canvas)

    # 3. Back willow rim & dark interior cavity (3/4 top opening)
    back = Layer(w, h)
    back_spans = {
        8: (10, 21),
        9: (8, 23),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (7, 24),
    }
    for y, (x1, x2) in back_spans.items():
        for x in range(x1, x2 + 1):
            if y == 8 or (y == 9 and (x <= 9 or x >= 22)):
                if x < 14:
                    col = straw[4] if x % 2 == 0 else cedar[5]
                elif x <= 18:
                    col = straw[3] if x % 2 == 0 else cedar[4]
                else:
                    col = cedar[3]
            else:
                col = wood[2] if x < 16 else wood[1]
            back.px(x, y, col)
    back.outline4(cedar[0])
    back.blit_to(canvas)

    # 4. Pale folded sheet nestled in the top opening
    inner_sheet = Layer(w, h)
    sheet_spans = {
        9: (9, 22),
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
        13: (8, 23),
        14: (9, 22),
    }
    for y, (x1, x2) in sheet_spans.items():
        for x in range(x1, x2 + 1):
            if y == 9:
                col = white[6] if x < 15 else (white[5] if x < 20 else white[4])
            elif y == 10:
                col = white[6] if x < 12 else (white[5] if x < 18 else white[4])
            elif y == 11:
                # Fold crease separating stacked sheet layers
                col = white[3] if x < 16 else white[2]
            elif y == 12:
                col = white[5] if x < 14 else (white[4] if x < 20 else white[3])
            else:
                col = white[4] if x < 15 else white[3]
            inner_sheet.px(x, y, col)
    # Soft kinari warmth in deep right tuck
    inner_sheet.px(23, 11, kinari[3])
    inner_sheet.px(22, 12, kinari[4])
    inner_sheet.outline4(white[0])
    inner_sheet.blit_to(canvas)

    # 5. Boat-shaped willow hull with pointed curled ends rising above the sheet
    hull = Layer(w, h)
    hull_spans = {
        13: [(4, 8), (23, 27)],
        14: [(4, 27)],
        15: [(4, 27)],
        16: [(5, 26)],
        17: [(5, 26)],
        18: [(6, 25)],
        19: [(6, 25)],
        20: [(7, 24)],
        21: [(8, 23)],
        22: [(9, 22)],
        23: [(10, 21)],
    }
    for y, segs in hull_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                curve_y = y - int(((x - 15.5) / 7.2) ** 2)
                is_rim = (y == 13) or (y == 14 and 8 <= x <= 23) or (y == 15 and 10 <= x <= 21 and curve_y == 14)
                is_under_rim = (y == 15 and (x < 10 or x > 21)) or (y == 16 and 9 <= x <= 22)
                if is_rim:
                    twist = (x + y) % 2
                    if x < 12:
                        col = straw[5] if twist == 0 else cedar[5]
                    elif x <= 19:
                        col = straw[4] if twist == 0 else cedar[4]
                    else:
                        col = cedar[3] if twist == 0 else cedar[2]
                elif is_under_rim:
                    col = cedar[2] if x < 15 else cedar[1]
                else:
                    weave = (x // 2 + curve_y) % 2
                    rib = curve_y % 2
                    if x < 11:
                        col = straw[4] if (weave == 0 and rib == 0) else (cedar[5] if weave == 0 else cedar[4])
                    elif x <= 18:
                        col = straw[3] if (weave == 0 and rib == 0) else (cedar[4] if weave == 0 else cedar[3])
                    elif x <= 22:
                        col = cedar[3] if weave == 0 else cedar[2]
                    else:
                        col = cedar[2] if weave == 0 else wood[2]
                    if y >= 22:
                        col = cedar[2] if x < 15 else (cedar[1] if x < 20 else wood[1])
                hull.px(x, y, col)

    # Pointed curled ends (prow and stern spirals curling inward at y=5..12)
    left_curl_pts = [
        (3, 12), (4, 12), (5, 12), (6, 12),
        (2, 11), (3, 11), (4, 11), (5, 11),
        (2, 10), (3, 10), (4, 10),
        (2, 9), (3, 9), (4, 9),
        (2, 8), (3, 8), (4, 8),
        (2, 7), (3, 7), (4, 7), (6, 7),
        (3, 6), (4, 6), (5, 6), (6, 6),
        (4, 5), (5, 5),
    ]
    for lx, ly in left_curl_pts:
        if ly <= 6 or lx == 2:
            lcol = straw[5] if (lx + ly) % 2 == 0 else cedar[6]
        elif lx == 6 and ly == 7:
            lcol = straw[4]
        else:
            lcol = cedar[5] if lx <= 3 else cedar[4]
        hull.px(lx, ly, lcol)

        # Mirror right curl with top-left lighting shaded slightly darker on right
        rx = 31 - lx
        if ly <= 6:
            rcol = straw[4] if lx >= 4 else cedar[5]
        elif lx == 6 and ly == 7:
            rcol = cedar[4]
        elif rx >= 29:
            rcol = cedar[2]
        else:
            rcol = cedar[3] if (rx + ly) % 2 == 0 else cedar[4]
        hull.px(rx, ly, rcol)

    hull.outline4(cedar[0])
    hull.blit_to(canvas)

    # Cast shadow from the spilled sheet onto the willow front hull
    shadow_pts = [
        (20, 15), (20, 16), (19, 17), (19, 18), (18, 19),
        (17, 20), (16, 21), (15, 22), (14, 22), (13, 22), (12, 21),
    ]
    for sx, sy in shadow_pts:
        cur = canvas.get(sx, sy)
        if cur[3] == 255:
            canvas.px(sx, sy, wood[2] if sx < 16 else wood[1])

    # 6. Pale folded sheet spilling over the near rim
    spill = Layer(w, h)
    spill_spans = {
        12: (11, 18),
        13: (10, 19),
        14: (10, 19),
        15: (10, 18),
        16: (10, 18),
        17: (10, 17),
        18: (11, 17),
        19: (11, 16),
        20: (12, 15),
    }
    for y, (x1, x2) in spill_spans.items():
        for x in range(x1, x2 + 1):
            if y == 12:
                col = white[6] if x <= 15 else white[5]
            elif y == 13:
                col = white[6] if x <= 13 else (white[5] if x <= 16 else white[4])
            elif y == 14:
                # Subtle rim-bend crease
                col = white[5] if x <= 13 else (white[3] if x == 14 else white[4])
            else:
                if x <= 12:
                    col = white[6] if x == 11 and y <= 17 else white[5]
                elif x == 13:
                    col = white[5] if y <= 17 else white[4]
                elif x == 14:
                    # Soft vertical fold valley
                    col = white[3] if y <= 18 else white[2]
                elif x <= 16:
                    col = white[5] if y <= 15 else (white[4] if y <= 18 else kinari[4])
                else:
                    col = white[3] if y <= 16 else white[2]
            # Double-folded bottom hem detail
            if (y == 19 and 12 <= x <= 15) or (y == 18 and x == 16):
                col = kinari[4] if x <= 14 else white[3]
            spill.px(x, y, col)

    # Skip top outline at y=11 where spill connects seamlessly to the inner sheet
    spill.outline4(white[0], skip_predicate=lambda nx, ny: ny <= 11 and 11 <= nx <= 18)
    spill.blit_to(canvas)
    # Soft fold crease where inner sheet rolls over the rim
    canvas.hline(11, 15, 11, white[4])
    canvas.hline(16, 18, 11, white[3])

    return canvas.img


def draw_lily_of_the_valley_cupboard():
    w, h = 32, 48
    canvas = Layer(w, h)
    midori = PAL["midori"]
    foliage = PAL["foliage"]
    white = PAL["white"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    canvas.hline(7, 24, 43, asphalt[1])
    canvas.hline(9, 22, 43, asphalt[0])
    canvas.hline(5, 26, 44, asphalt[1])
    canvas.hline(7, 24, 44, asphalt[0])
    canvas.hline(6, 25, 45, asphalt[1])
    canvas.hline(8, 23, 45, asphalt[0])
    canvas.hline(9, 22, 46, asphalt[1])

    # 2. Back feet visible in 3/4 depth
    back_feet = Layer(w, h)
    for y in (41, 42):
        back_feet.px(9, y, midori[2])
        back_feet.px(10, y, midori[1])
        back_feet.px(21, y, midori[1])
        back_feet.px(22, y, midori[1])
    back_feet.outline4(midori[0])
    back_feet.blit_to(canvas)

    # Curve helper matching the flared bell-flower contour
    def curve_dy(x):
        if 13 <= x <= 18:
            return 2
        if 11 <= x <= 20:
            return 1
        return 0

    # 3. Narrow green cupboard body, curved open shelves, scalloped apron & front feet
    body = Layer(w, h)
    for y in range(15, 39):
        if y <= 16:
            x1, x2 = 5, 26
        elif y <= 20:
            x1, x2 = 6, 25
        else:
            x1, x2 = 7, 24
        for x in range(x1, x2 + 1):
            body.px(x, y, midori[3])

    # Scalloped apron (3 rounded scallops across x=9..22) and outward-curved leaf feet
    apron_rows = {
        39: [(6, 8), (9, 11), (13, 18), (20, 22), (23, 25)],
        40: [(6, 8), (10, 10), (14, 17), (21, 21), (23, 25)],
        41: [(6, 8), (15, 16), (23, 25)],
        42: [(6, 8), (23, 25)],
        43: [(6, 7), (24, 25)],
        44: [(6, 7), (24, 25)],
    }
    for y, segs in apron_rows.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                body.px(x, y, midori[3])

    # Shade side stiles, apron scallops, feet, and two open curved shelf alcoves
    for y in range(15, 45):
        for x in range(5, 27):
            if body.get(x, y)[3] != 255:
                continue
            if y <= 16:
                lx, rx = 5, 26
            elif y <= 20:
                lx, rx = 6, 25
            else:
                lx, rx = 7, 24

            # Left flaring stile
            if y <= 38 and x <= lx + 1:
                col = midori[6] if x == lx else midori[5]
                if y <= 18:
                    col = midori[3]
                body.px(x, y, col)
                continue

            # Right flaring stile with 3/4 side bevel
            if y <= 38 and x >= rx - 2:
                if x == rx - 2:
                    col = midori[4] if y > 18 else midori[2]
                elif x == rx - 1:
                    col = midori[2]
                else:
                    col = midori[1]
                body.px(x, y, col)
                continue

            # Front feet & lower scalloped apron (below Shelf 2)
            dy = curve_dy(x)
            s1_top = 21 + dy
            s1_lip = 24 + dy
            s2_top = 30 + dy
            s2_lip = 33 + dy

            if y >= s2_lip + 2:
                # Scalloped apron and front feet
                if x <= 8:
                    col = midori[5] if x == 6 else midori[4]
                elif x >= 23:
                    col = midori[2] if x == 23 else midori[1]
                else:
                    if x <= 12:
                        col = midori[5] if y <= 38 else midori[4]
                    elif x <= 18:
                        col = midori[4] if y <= 39 else midori[3]
                    else:
                        col = midori[3] if y <= 38 else midori[2]
                    # Embossed highlight on each scallop belly
                    if (x == 10 and y == 38) or (x in (15, 16) and y == 39) or (x == 21 and y == 38):
                        col = midori[6] if x <= 16 else midori[4]
                body.px(x, y, col)
            elif y == s2_lip + 1:
                # Groove shadow above apron
                body.px(x, y, midori[0])
            elif y == s2_lip:
                # Curved front edge of Open Shelf 2
                col = midori[6] if x < 14 else (midori[5] if x < 19 else midori[4])
                body.px(x, y, col)
            elif s2_top <= y < s2_lip:
                # 3/4 top surface of Open Shelf 2
                if y == s2_top:
                    col = midori[3] if x < 16 else midori[2]
                else:
                    col = midori[5] if x < 14 else (midori[4] if x < 19 else midori[3])
                body.px(x, y, col)
            elif s1_lip + 1 < y < s2_top:
                # Open Alcove 2 recessed back wall
                plank = (x in (12, 16, 20))
                if plank:
                    col = midori[0]
                elif x <= 10:
                    # Inner side wall of left stile visible in 3/4 view
                    col = midori[2]
                else:
                    col = midori[1] if (y < s1_lip + 3 or x >= 18) else midori[2]
                body.px(x, y, col)
            elif y == s1_lip + 1:
                # Under-shelf shadow below Open Shelf 1
                body.px(x, y, midori[0])
            elif y == s1_lip:
                # Curved front edge of Open Shelf 1
                col = midori[6] if x < 14 else (midori[5] if x < 19 else midori[4])
                body.px(x, y, col)
            elif s1_top <= y < s1_lip:
                # 3/4 top surface of Open Shelf 1
                if y == s1_top:
                    col = midori[3] if x < 16 else midori[2]
                else:
                    col = midori[5] if x < 14 else (midori[4] if x < 19 else midori[3])
                body.px(x, y, col)
            else:
                # Open Alcove 1 recessed back wall under bell-flower crown
                plank = (x in (12, 16, 20))
                if y <= 18 or plank:
                    col = midori[0]
                elif x <= 10:
                    col = midori[2]
                else:
                    col = midori[1] if x >= 17 else midori[2]
                body.px(x, y, col)

    body.outline4(midori[0])
    body.blit_to(canvas)

    # 4. Flared white bell-flower crown (3/4 dome + 5 recurved bell-petal lobes)
    crown = Layer(w, h)
    crown_spans = {
        4: [(11, 20)],
        5: [(9, 22)],
        6: [(8, 23)],
        7: [(7, 24)],
        8: [(6, 25)],
        9: [(6, 25)],
        10: [(6, 25)],
        11: [(5, 26)],
        12: [(5, 26)],
        13: [(4, 27)],
        14: [(4, 27)],
        15: [(4, 6), (8, 11), (13, 18), (20, 23), (25, 27)],
        16: [(5, 5), (8, 11), (13, 18), (20, 23), (26, 26)],
        17: [(9, 10), (14, 17), (21, 22)],
        18: [(15, 16)],
    }
    for y, segs in crown_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                # Radiating petal creases feeding into the 4 inter-petal notches
                is_rib = (
                    (y >= 8 and x == 7 and y <= 14)
                    or (y >= 7 and x == 12 and y <= 14)
                    or (y >= 7 and x == 19 and y <= 14)
                    or (y >= 8 and x == 24 and y <= 14)
                )
                if is_rib:
                    col = white[3] if x <= 12 else white[2]
                elif y <= 7:
                    # Bright 3/4 top dome plane
                    if x < 14:
                        col = white[6]
                    elif x <= 18:
                        col = cream[6] if y <= 5 else white[5]
                    else:
                        col = white[4] if x <= 21 else white[3]
                elif y <= 12:
                    if x < 11:
                        col = white[6]
                    elif x <= 17:
                        col = white[5]
                    elif x <= 22:
                        col = white[4]
                    else:
                        col = white[3] if x <= 24 else white[2]
                else:
                    # Flared recurved bell-petal lobes
                    if x <= 6:
                        col = white[6] if (x <= 5 or y == 16) else white[5]
                    elif x <= 11:
                        col = white[6] if (x <= 9 or y == 17) else white[5]
                    elif x <= 18:
                        col = white[6] if (x <= 15 and y >= 16) else (white[5] if x <= 16 else white[4])
                    elif x <= 23:
                        col = white[5] if (x == 20 or y == 17) else (white[4] if x <= 22 else white[3])
                    else:
                        col = white[4] if y == 16 else (white[3] if x == 25 else white[2])
                crown.px(x, y, col)

    crown.outline4(white[0])
    crown.blit_to(canvas)

    # 5. Botanical green calyx star & tiny curved stem nub on top of the 3/4 bell dome
    calyx = Layer(w, h)
    calyx_pts = [
        (15, 2), (16, 2),
        (15, 3),
        (13, 4), (14, 4), (15, 4), (16, 4), (17, 4), (18, 4),
        (12, 5), (14, 5), (15, 5), (16, 5), (17, 5), (19, 5),
        (15, 6), (16, 6),
    ]
    for cx, cy in calyx_pts:
        if cy <= 3:
            col = foliage[6] if cx == 15 else foliage[5]
        elif cx <= 14:
            col = foliage[5] if cy == 4 else foliage[4]
        elif cx <= 16:
            col = foliage[4] if cy <= 5 else foliage[3]
        else:
            col = foliage[3] if cy == 4 else foliage[2]
        calyx.px(cx, cy, col)
    calyx.outline4(foliage[0])
    calyx.blit_to(canvas)

    return canvas.img


def draw_maple_samara_trundle():
    w, h = 48, 32
    canvas = Layer(w, h)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    aka = PAL["aka"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the floor
    canvas.hline(6, 43, 26, asphalt[1])
    canvas.hline(5, 43, 27, asphalt[1])
    canvas.hline(7, 41, 27, asphalt[0])
    canvas.hline(6, 42, 28, asphalt[1])
    canvas.hline(8, 39, 28, asphalt[0])
    canvas.hline(7, 13, 29, asphalt[0])
    canvas.hline(14, 32, 29, asphalt[1])
    canvas.hline(33, 39, 29, asphalt[0])

    # 2. Far-right wheel peeking behind the foot corner in 3/4 view
    far_wheel = Layer(w, h)
    for wy in range(21, 24):
        for wx in range(41, 44):
            far_wheel.px(wx, wy, wood[2] if wx == 41 else wood[1])
    far_wheel.px(42, 22, steel[3])
    far_wheel.outline4(darkwood[0])
    far_wheel.blit_to(canvas)

    # 3. Far-side maple-seed wing rail (back rail + back-left thick seed pod)
    back_wing = Layer(w, h)
    # Thick back-left seed nutlet + cradling headboard bridge
    for y in range(5, 15):
        for x in range(5, 14):
            dx = (x - 9.0) / 4.3
            dy = (y - 8.5) / 3.4
            in_pod = (dx * dx + dy * dy <= 1.0)
            in_bridge = (5 <= x <= 8 and 9 <= y <= 14)
            if in_pod or in_bridge:
                if x <= 9 and y <= 7:
                    col = cedar[6] if (x <= 8 and y == 6) else cedar[5]
                elif x <= 11 and y <= 9:
                    col = cedar[4]
                else:
                    col = wood[4] if x <= 8 else wood[3]
                back_wing.px(x, y, col)

    # Sweeping back samara wing blade
    for x in range(13, 44):
        if x <= 16:
            top_y = 7
        elif x <= 19:
            top_y = 6
        elif x <= 23:
            top_y = 5
        elif x <= 35:
            top_y = 4
        elif x <= 39:
            top_y = 5
        elif x <= 42:
            top_y = 6
        else:
            top_y = 7
        bot_y = 10 if x == 43 else 11
        for y in range(top_y, bot_y + 1):
            if y == top_y:
                # Thickened dorsal leading margin of the maple samara
                col = straw[5] if x < 30 else cedar[5]
            elif y == top_y + 1:
                col = cedar[5] if x < 28 else cedar[4]
            else:
                vein = ((x - (y - top_y) * 2) % 4 == 0)
                if vein:
                    col = cedar[3] if x < 32 else cedar[2]
                else:
                    col = straw[4] if x < 28 else (straw[3] if x < 37 else cedar[4])
            back_wing.px(x, y, col)

    back_wing.outline4(wood[0])
    back_wing.blit_to(canvas)

    # 4. Low wooden trundle under-frame
    trundle = Layer(w, h)
    for y in range(21, 26):
        for x in range(6, 42):
            if y == 23 and 13 <= x <= 33:
                # Recessed trundle drawer seam
                col = darkwood[2]
            elif y <= 22:
                col = wood[4] if x < 25 else wood[3]
            elif y == 24:
                col = wood[5] if x < 22 else (wood[4] if x < 34 else wood[3])
            else:
                col = wood[3] if x < 24 else wood[2]
            trundle.px(x, y, col)
    trundle.outline4(wood[0])
    trundle.blit_to(canvas)

    # 5. Russet quilt & cream top-sheet fold covering the 3/4 mattress plane
    quilt = Layer(w, h)
    for y in range(9, 23):
        for x in range(15, 44):
            if x == 43 and (y < 11 or y > 21):
                continue
            if y == 9 and x >= 41:
                continue
            if y == 22 and x < 39:
                continue

            if x <= 18 and y <= 19:
                # Folded cream top sheet turn-down next to the pillow
                if x == 15:
                    col = cream[3]
                elif x == 16:
                    col = cream[6] if y <= 14 else cream[5]
                elif x == 17:
                    col = cream[5] if y <= 15 else cream[4]
                else:
                    col = cream[4] if y <= 15 else cream[2]
            elif x == 19 and y <= 19:
                # Subtle overlap shadow of sheet fold onto russet quilt
                col = brick[2]
            elif x >= 41 or y >= 19:
                # Foot and front 3/4 drop of the russet quilt
                if x >= 42 or y >= 21:
                    col = brick[1] if y >= 20 else brick[2]
                else:
                    stitch = ((x + y) % 4 == 0)
                    col = brick[2] if stitch else brick[3]
            else:
                # Visible 3/4 top plane of the diamond-stitched russet quilt
                d1 = (x + y) % 5
                d2 = (x - y) % 5
                if d1 == 0 or d2 == 0:
                    col = brick[2] if (x >= 32 or y >= 16) else brick[3]
                elif d1 == 2 and d2 == 2:
                    col = brick[6] if x < 28 else aka[5]
                elif (x // 5 + y // 5) % 2 == 0:
                    col = brick[5] if (x < 30 and y < 14) else brick[4]
                else:
                    col = rooftile[4] if (x < 31 and y < 15) else brick[4]
            quilt.px(x, y, col)

    quilt.outline4(brick[0])
    quilt.blit_to(canvas)

    # 6. Plump cream pillow cupped between the two thick seed ends
    pillow = Layer(w, h)
    pillow_spans = {
        9: (8, 15),
        10: (7, 16),
        11: (6, 16),
        12: (6, 16),
        13: (6, 16),
        14: (6, 16),
        15: (6, 16),
        16: (7, 16),
        17: (8, 15),
    }
    for y, (x1, x2) in pillow_spans.items():
        for x in range(x1, x2 + 1):
            if 10 <= x <= 13 and 12 <= y <= 13:
                # Soft cozy pillow dimple
                col = cream[3] if (x == 11 and y == 13) else cream[4]
            elif y <= 11 and x <= 13:
                col = cream[6] if (x <= 11 and y <= 10) else cream[5]
            elif x <= 9 and y <= 14:
                col = cream[6] if x <= 7 else cream[5]
            elif y <= 14 and x <= 14:
                col = cream[5]
            elif y <= 15 and x <= 15:
                col = cream[4] if x <= 12 else cream[3]
            elif y == 16:
                col = cream[3] if x <= 12 else cream[2]
            else:
                col = cream[2] if x <= 12 else cream[1]
            pillow.px(x, y, col)

    pillow.outline4(cream[0])
    pillow.blit_to(canvas)

    # 7. Two round front trundle wheels (5x5 pixel circles)
    for cx in (10, 36):
        wheel = Layer(w, h)
        cy = 26
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    col = steel[5] if cx == 10 else steel[4]
                elif dx + dy < 0:
                    col = wood[5] if cx == 10 else wood[4]
                elif dx + dy == 0:
                    col = wood[4] if cx == 10 else wood[3]
                else:
                    col = wood[2] if dx + dy == 1 else wood[1]
                wheel.px(cx + dx, cy + dy, col)
        wheel.outline4(darkwood[0])
        wheel.blit_to(canvas)

    # 8. Near-side maple-seed wing rail (front thick seed pod cupping pillow + veined wing)
    front_wing = Layer(w, h)

    # Thick front-left seed nutlet curving up at x=4..6 to cup the cream pillow
    pod_spans = {
        12: (4, 6),
        13: (4, 8),
        14: (4, 10),
        15: (4, 12),
        16: (4, 13),
        17: (4, 13),
        18: (4, 13),
        19: (4, 13),
        20: (5, 13),
        21: (6, 12),
    }
    for y, (x1, x2) in pod_spans.items():
        for x in range(x1, x2 + 1):
            dist = math.hypot((x - 8.5) / 4.2, (y - 17.2) / 3.8)
            if y <= 14 and x <= 7:
                col = cedar[6] if x <= 5 else cedar[5]
            elif dist < 0.42:
                # Seed nutlet central cavity contour
                col = wood[4] if y >= 18 else cedar[4]
            elif x <= 9 and y <= 17:
                col = cedar[6] if (x <= 7 and y <= 16) else cedar[5]
            elif y <= 19 and x <= 11:
                col = cedar[4] if y <= 18 else wood[5]
            else:
                col = wood[3] if y == 20 else wood[2]
            front_wing.px(x, y, col)

    # Sweeping front samara wing blade
    for x in range(13, 45):
        if x <= 17:
            top_y, bot_y = 18, 21
        elif x <= 20:
            top_y, bot_y = 17, 21
        elif x <= 24:
            top_y, bot_y = 16, 22
        elif x <= 35:
            top_y, bot_y = 15, 22
        elif x <= 39:
            top_y, bot_y = 16, 21
        elif x <= 42:
            top_y, bot_y = 17, 20
        else:
            top_y, bot_y = 17, 19

        for y in range(top_y, bot_y + 1):
            if y == top_y:
                # Thickened fibrous upper edge of the samara wing
                col = straw[5] if x < 31 else (cedar[6] if x < 38 else cedar[5])
            elif y == top_y + 1:
                col = cedar[5] if x < 33 else cedar[4]
            elif y == bot_y and x >= 18:
                col = cedar[3] if x < 32 else cedar[2]
            else:
                # Branching samara wing veins radiating down-right from upper rib
                rel_y = y - top_y
                main_vein = ((x - rel_y * 2) % 5 == 0)
                sub_vein = (rel_y >= 4 and (x - rel_y) % 4 == 0)
                if main_vein or sub_vein:
                    col = cedar[3] if x < 28 else wood[4]
                else:
                    if x < 27:
                        col = straw[4] if rel_y <= 3 else straw[3]
                    elif x < 36:
                        col = straw[4] if rel_y == 2 else (cedar[5] if rel_y <= 4 else straw[3])
                    else:
                        col = cedar[4] if rel_y <= 3 else cedar[3]
            front_wing.px(x, y, col)

    front_wing.outline4(wood[0])
    front_wing.blit_to(canvas)

    return canvas.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in the locked palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-willow-boat-linen-hamper", (32, 32), draw_willow_boat_linen_hamper()),
        ("fa-lily-of-the-valley-cupboard", (32, 48), draw_lily_of_the_valley_cupboard()),
        ("fa-maple-samara-trundle", (48, 32), draw_maple_samara_trundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()