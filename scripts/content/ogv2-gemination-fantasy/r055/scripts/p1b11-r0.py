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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.pix = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def clear_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def poly_coords(self, points):
        mask = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon(points, fill=255)
        mp = mask.load()
        return {(x, y) for y in range(self.h) for x in range(self.w) if mp[x, y] > 0}


def ellipse_coords(w, h, cx, cy, rx, ry, tilt=0.0):
    coords = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx)
            dy = (y - cy) - tilt * dx
            if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0:
                coords.add((x, y))
    return coords


def bezier_tube_coords(w, h, p0, p1, p2, p3, radius_fn, steps=60):
    centers = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        by = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        centers.append((bx, by, radius_fn(t)))
    coords = set()
    for y in range(h):
        for x in range(w):
            for bx, by, r in centers:
                if (x - bx) ** 2 + (y - by) ** 2 <= r * r:
                    coords.add((x, y))
                    break
    return coords


def is_edge(x, y, coords):
    return (
        (x - 1, y) not in coords
        or (x + 1, y) not in coords
        or (x, y - 1) not in coords
        or (x, y + 1) not in coords
    )


def draw_wishbone_coat_tree():
    c = SpriteCanvas(32, 48)
    gold = RAMP["yellow"]
    blue = RAMP["blue"]
    red = RAMP["red"]
    shad = RAMP["asphalt"]

    # 1. Soft opaque contact shadow beneath triangular foot
    for x, y in ellipse_coords(32, 48, 15.5, 42.8, 10.6, 3.0):
        c.px(x, y, shad[1])
    for x, y in ellipse_coords(32, 48, 15.5, 42.8, 8.2, 2.0):
        c.px(x, y, shad[0])

    # 2. Broad triangular foot in front (3/4 top plane y=35..41 + front face y=42..44)
    foot = set()
    spans = {
        35: (14, 17),
        36: (13, 18),
        37: (11, 20),
        38: (10, 21),
        39: (8, 23),
        40: (7, 24),
        41: (6, 25),
        42: (6, 25),
        43: (6, 25),
        44: (7, 24),
    }
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            foot.add((x, y))

    for x, y in foot:
        if is_edge(x, y, foot):
            c.px(x, y, gold[0])
        elif y == 41:
            # Bright front bevel separating top triangular plane from vertical front face
            c.px(x, y, gold[5] if x <= 15 else gold[4])
        elif y == 42:
            c.px(x, y, gold[3] if x <= 15 else gold[2])
        elif y == 43:
            c.px(x, y, gold[2] if x <= 13 else gold[1])
        else:
            # 3/4 sloping triangular top plane
            x0, x1 = spans[y]
            if x == x0 + 1 or x == 15:
                c.px(x, y, gold[5])
            elif x < 15:
                c.px(x, y, gold[4])
            elif x <= x1 - 2:
                c.px(x, y, gold[3])
            else:
                c.px(x, y, gold[2])

    # Sculpted relief accent on front triangular plinth
    c.hline(14, 17, 42, gold[4])
    c.px(14, 42, gold[5])
    c.hline(12, 19, 39, gold[4])
    c.px(15, 38, gold[5])

    # 3. Gold central stem, turned collars, and wishbone forked branches
    stand = set()
    for y in range(26, 37):
        x0, x1 = (13, 18) if y in (34, 35) else (14, 17)
        for x in range(x0, x1 + 1):
            stand.add((x, y))
    # Fork wishbone hub
    for y in range(25, 28):
        for x in range(12, 20):
            if (y == 25 or y == 27) and (x == 12 or x == 19):
                continue
            stand.add((x, y))

    # High left branch curving out and up under the blue hat
    left_arm = bezier_tube_coords(
        32, 48,
        (14.3, 26.0), (7.6, 23.2), (7.4, 16.5), (9.5, 11.5),
        lambda t: 1.75 - 0.2 * t,
    )
    # Lower right branch curving out and up to support the shorter red cape
    right_arm = bezier_tube_coords(
        32, 48,
        (16.8, 26.0), (20.8, 23.8), (23.2, 18.5), (24.0, 13.5),
        lambda t: 1.7 - 0.15 * t,
    )
    finial_right = ellipse_coords(32, 48, 24.0, 12.6, 2.3, 2.1)
    stand |= left_arm | right_arm | finial_right

    for x, y in stand:
        if is_edge(x, y, stand):
            # Blend cleanly into foot top at y=36
            if y == 36 and 15 <= x <= 16:
                c.px(x, y, gold[1])
            else:
                c.px(x, y, gold[0])
        else:
            # Cylindrical top-left lit gold shading
            left_inner = (x - 2, y) not in stand or (x, y - 2) not in stand
            right_inner = (x + 2, y) not in stand and (x + 1, y + 1) in stand
            if left_inner and ((x - 1, y - 1) not in stand or x in (8, 9, 14, 15)):
                c.px(x, y, gold[5] if (y % 4 == 1 or y in (26, 34)) else gold[4])
            elif (x + 1, y) not in stand or (x, y + 1) not in stand or x >= 17 and y >= 25:
                c.px(x, y, gold[2])
            elif right_inner:
                c.px(x, y, gold[3])
            else:
                c.px(x, y, gold[3])

    # Turned ring definitions on column and fork hub
    c.hline(14, 17, 36, gold[1])
    c.hline(14, 17, 34, gold[5])
    c.px(17, 34, gold[3])
    c.px(17, 35, gold[1])
    c.hline(14, 17, 28, gold[1])
    c.hline(13, 16, 26, gold[5])
    c.px(17, 26, gold[3])
    c.px(18, 26, gold[2])

    # 4. Shorter red cape draped over the right branch (y=14..32, x=19..30)
    cape = set()
    cape_spans = {
        14: (21, 26),
        15: (20, 28),
        16: (20, 28),
        17: (20, 29),
        18: (20, 29),
        19: (20, 29),
        20: (20, 29),
        21: (20, 29),
        22: (20, 30),
        23: (19, 30),
        24: (19, 30),
        25: (19, 30),
        26: (19, 30),
        27: (19, 30),
        28: (19, 30),
        29: (19, 30),
        30: (19, 30),
    }
    for y, (x0, x1) in cape_spans.items():
        for x in range(x0, x1 + 1):
            cape.add((x, y))
    # Wavy scalloped 3/4 drapery hem
    for x in (20, 21, 24, 25, 26, 28, 29):
        cape.add((x, 31))
    for x in (24, 25):
        cape.add((x, 32))

    for x, y in cape:
        if is_edge(x, y, cape):
            c.px(x, y, red[0])
        elif y <= 18:
            # 3/4 top shoulder plane of draped cape
            if x <= 23 and y <= 16:
                c.px(x, y, red[5])
            elif x <= 25:
                c.px(x, y, red[4])
            elif x <= 27:
                c.px(x, y, red[3])
            else:
                c.px(x, y, red[2])
        else:
            # Vertical pleated folds with clear depth
            if x in (20, 21):
                c.px(x, y, red[4] if x == 20 and y <= 26 else red[3])
            elif x == 22:
                c.px(x, y, red[2] if y <= 21 else red[1])
            elif x == 23:
                c.px(x, y, red[1])
            elif x == 24:
                c.px(x, y, red[5] if y <= 22 else red[4])
            elif x == 25:
                c.px(x, y, red[3])
            elif x == 26:
                c.px(x, y, red[2])
            elif x == 27:
                c.px(x, y, red[1])
            elif x == 28:
                c.px(x, y, red[3] if y <= 25 else red[2])
            else:
                c.px(x, y, red[1])

    # Re-expose top of right branch gold finial knob peeking out of cape collar + front gold clasp
    for x, y in finial_right:
        if y <= 14:
            if is_edge(x, y, finial_right):
                c.px(x, y, gold[0])
            elif x <= 23 and y <= 12:
                c.px(x, y, gold[5])
            elif x <= 24:
                c.px(x, y, gold[4])
            else:
                c.px(x, y, gold[2])
    c.px(22, 17, gold[5])
    c.px(23, 17, gold[3])
    c.px(22, 18, gold[0])
    c.px(23, 18, gold[0])

    # 5. Blue pointed hat balanced on high left branch (3/4 broad brim + curved cone)
    brim_top = ellipse_coords(32, 48, 10.0, 13.0, 8.8, 3.6, tilt=0.10)
    brim_front = {(x, y + 1) for (x, y) in brim_top}
    brim = brim_top | brim_front

    for x, y in brim:
        if is_edge(x, y, brim):
            c.px(x, y, blue[0])
        elif (x, y + 1) not in brim or ((x, y + 2) not in brim and y >= 15):
            # Thick front felt brim edge
            c.px(x, y, blue[2] if x <= 9 else blue[1])
        else:
            # Broad 3/4 top surface of hat brim
            if x <= 7 and y <= 13:
                c.px(x, y, blue[5] if (x + y) <= 17 else blue[4])
            elif x <= 11:
                c.px(x, y, blue[4])
            elif x <= 14 and y >= 14:
                c.px(x, y, blue[3])
            else:
                # Cast shadow from cone across right-back brim
                c.px(x, y, blue[1] if y <= 13 else blue[2])

    # Pointed cone rising from center of brim and curving softly right at tip
    cone_spans = {
        1: (10, 12),
        2: (9, 14),
        3: (9, 15),
        4: (8, 13),
        5: (8, 12),
        6: (7, 12),
        7: (7, 13),
        8: (6, 13),
        9: (6, 13),
        10: (6, 14),
        11: (6, 14),
        12: (6, 14),
        13: (7, 13),
    }
    cone = set()
    for y, (x0, x1) in cone_spans.items():
        for x in range(x0, x1 + 1):
            cone.add((x, y))

    for x, y in cone:
        x0, x1 = cone_spans[y]
        if is_edge(x, y, cone):
            c.px(x, y, blue[0])
        else:
            rel = (x - x0) / max(1, (x1 - x0))
            if y == 7 and 8 <= x <= 11:
                # Subtle wizard hat fabric crease
                c.px(x, y, blue[2])
            elif rel <= 0.30:
                c.px(x, y, blue[5])
            elif rel <= 0.58:
                c.px(x, y, blue[4])
            elif rel <= 0.80:
                c.px(x, y, blue[3])
            else:
                c.px(x, y, blue[2] if y >= 6 else blue[1])

    # Drooping pointed tip accent
    c.px(14, 2, blue[2])
    c.px(15, 3, blue[0])

    # Gold hatband and front buckle wrapping cone base (y=10..12)
    band_rows = {10: (7, 13), 11: (7, 13), 12: (8, 12)}
    for y, (x0, x1) in band_rows.items():
        for x in range(x0, x1 + 1):
            if y == 12:
                c.px(x, y, gold[0])
            else:
                c.px(x, y, gold[4] if x <= 9 else (gold[3] if x <= 11 else gold[1]))
    # Crisp 3x3 gold buckle on front-left of hatband
    c.rect(8, 10, 10, 12, gold[4])
    c.px(8, 10, gold[5])
    c.px(9, 10, gold[5])
    c.px(9, 11, blue[1])
    c.px(10, 12, gold[2])

    return c.img


def draw_giant_blue_jay_quill():
    c = SpriteCanvas(48, 16)
    blue = RAMP["blue"]
    white = RAMP["white"]
    cwhite = RAMP["coolwhite"]
    brass = RAMP["yellow"]
    shad = RAMP["asphalt"]

    # 1. Ground contact shadows under stone pen rest, giant feather belly, and heavy nib
    c.hline(5, 19, 13, shad[1])
    c.hline(7, 17, 13, shad[0])
    c.hline(8, 16, 14, shad[1])

    c.hline(20, 35, 13, shad[1])
    c.hline(20, 35, 14, shad[1])
    c.hline(22, 33, 14, shad[0])

    c.hline(37, 43, 12, shad[1])
    c.hline(38, 42, 13, shad[1])

    # 2. White stone pen rest (x=21..34, y=2..13) with 3/4 top plane & carved U-saddle
    rest = set()
    for y in range(2, 14):
        for x in range(21, 35):
            if (x in (21, 34)) and (y in (2, 13)):
                continue
            rest.add((x, y))

    for x, y in rest:
        if is_edge(x, y, rest):
            c.px(x, y, white[0])
        elif y <= 4:
            # Back bolster top plane (visible behind the quill)
            c.px(x, y, white[6] if x <= 29 else white[5])
        elif y <= 8:
            # Concave carved saddle trough
            c.px(x, y, white[3] if x <= 27 else white[2])
        elif y == 9:
            # Front top plane ledge (visible in front of the quill)
            c.px(x, y, white[6] if x <= 28 else white[5])
        elif y == 10:
            # Front vertical face upper row
            c.px(x, y, white[4] if x <= 28 else white[3])
        elif y == 11:
            # Front vertical face mid row with subtle stone grain
            if (x, y) in ((24, 11), (30, 11)):
                c.px(x, y, white[2] if x == 24 else white[1])
            else:
                c.px(x, y, white[3] if x <= 27 else white[2])
        else:
            # Front vertical face bottom shaded bevel (y=12)
            c.px(x, y, white[2] if x <= 25 else white[1])

    # 3. Giant Blue Jay quill vane (x=1..25) & hollow barrel crossing stone rest (x=25..33)
    vane_spans = {
        1: (6, 7),
        2: (5, 8),
        3: (4, 9),
        4: (3, 10),
        5: (2, 11),
        6: (1, 12),
        7: (1, 12),
        8: (1, 12),
        9: (1, 12),
        10: (1, 12),
        # Angled upper barb notch at x=11..13
        11: (2, 12),
        12: (4, 12),
        13: (3, 12),
        14: (1, 12),
        15: (1, 12),
        # Angled front/lower barb notch at x=16..18
        16: (1, 11),
        17: (1, 9),
        18: (1, 10),
        19: (1, 11),
        20: (1, 11),
        21: (2, 11),
        22: (2, 10),
        23: (3, 10),
        24: (4, 9),
        25: (5, 8),
    }
    quill = set()
    for x, (y0, y1) in vane_spans.items():
        for y in range(y0, y1 + 1):
            quill.add((x, y))
    # Thick quill shaft crossing flat over the stone rest
    for x in range(26, 34):
        for y in range(5, 9):
            quill.add((x, y))

    for x, y in quill:
        if is_edge(x, y, quill):
            c.px(x, y, blue[0])
        elif x >= 25:
            # Cylindrical blue quill barrel across white stone rest
            if y == 6:
                c.px(x, y, cwhite[5] if x <= 30 else blue[5])
            else:
                c.px(x, y, blue[3])
        else:
            y0, y1 = vane_spans[x]
            if y == 6:
                # Prominent central rachis highlight
                c.px(x, y, cwhite[5] if x >= 4 else blue[5])
            elif y == 7:
                c.px(x, y, blue[4] if x <= 14 else blue[3])
            elif y == y1 - 1 and x >= 4:
                # 3/4 lower-front feather thickness edge
                c.px(x, y, blue[1] if x >= 12 else blue[2])
            elif y < 6:
                # Top-left lit broad upper vane with Blue Jay tiger barring & pale tip markings
                if x <= 5 and y <= 5:
                    c.px(x, y, cwhite[5] if (x + y) <= 8 else blue[5])
                elif (x - y) % 4 == 0:
                    c.px(x, y, blue[2] if y >= 4 else blue[3])
                elif y <= y0 + 2:
                    c.px(x, y, blue[5])
                else:
                    c.px(x, y, blue[4])
            else:
                # Broad front-half of flat vane with matching angled Blue Jay bars
                if (x + y) % 4 == 0:
                    c.px(x, y, blue[2])
                elif y == 8:
                    c.px(x, y, blue[4])
                else:
                    c.px(x, y, blue[3])

    # Crisp stone cradle shadow & raised front stone cheeks flanking the quill barrel
    c.hline(25, 31, 9, white[4])
    c.hline(22, 24, 8, white[6])
    c.hline(31, 33, 8, white[5])
    c.hline(22, 24, 9, white[5])
    c.hline(31, 33, 9, white[4])
    c.px(25, 8, white[1])
    c.px(30, 8, white[1])

    # 4. Thick split brass nib extending past the right side of the pen rest (x=33..46)
    nib_spans = {
        33: (4, 9),
        34: (4, 9),
        35: (4, 9),
        36: (3, 10),
        37: (3, 11),
        38: (3, 11),
        39: (3, 11),
        40: (4, 10),
        41: (4, 10),
        42: (5, 9),
        43: (5, 9),
        44: (5, 9),
        45: (5, 9),
    }
    nib = set()
    for x, (y0, y1) in nib_spans.items():
        for y in range(y0, y1 + 1):
            nib.add((x, y))
    # Forked twin-tine point at x=46 (leaving (46, 7) open so the split tip reads distinctly)
    nib.add((46, 6))
    nib.add((46, 8))

    for x, y in nib:
        y0, y1 = nib_spans.get(x, (6, 8))
        if is_edge(x, y, nib):
            c.px(x, y, brass[0])
        elif x <= 35:
            # Cylindrical brass ferrule collar clamping the quill shaft
            if x == 35:
                c.px(x, y, brass[2] if y <= 6 else brass[1])
            elif y == 5:
                c.px(x, y, brass[5])
            elif y == 6:
                c.px(x, y, brass[4])
            elif y == 7:
                c.px(x, y, brass[3])
            else:
                c.px(x, y, brass[1])
        else:
            # Broad flared split brass nib plate (3/4 top shield + lower thickness edge)
            if y == y1 - 1 and x <= 41:
                # 3/4 metallic front-bottom thickness bevel
                c.px(x, y, brass[1] if x >= 39 else brass[2])
            elif y <= 5:
                c.px(x, y, brass[5] if x <= 39 else brass[4])
            elif y == 6:
                c.px(x, y, brass[4] if x <= 44 else brass[3])
            elif y == 8:
                c.px(x, y, brass[4] if x <= 38 else (brass[3] if x <= 44 else brass[2]))
            else:
                c.px(x, y, brass[2])

    # Central breather hole and prominent split slit dividing the upper and lower tines
    c.rect(38, 6, 39, 7, brass[0])
    c.hline(40, 45, 7, brass[0])

    return c.img


def draw_cloud_head(c, puffs, face_cx, face_cy, face_rx, face_ry, facing_left):
    blue = RAMP["blue"]
    cwhite = RAMP["coolwhite"]

    cloud = set()
    puff_sets = []
    for cx, cy, rx, ry in puffs:
        ps = ellipse_coords(c.w, c.h, cx, cy, rx, ry)
        puff_sets.append((cx, cy, rx, ry, ps))
        cloud |= ps

    # Bounds per column for top-plane vs belly shading
    col_bounds = {}
    for x, y in cloud:
        if x not in col_bounds:
            col_bounds[x] = [y, y]
        else:
            col_bounds[x][0] = min(col_bounds[x][0], y)
            col_bounds[x][1] = max(col_bounds[x][1], y)

    for x, y in cloud:
        if is_edge(x, y, cloud):
            c.px(x, y, blue[0])
            continue

        ymin, ymax = col_bounds[x]
        span = max(1, ymax - ymin)
        v_frac = (y - ymin) / span

        # Check local top dome highlights on individual cloud puffs
        best_dome = 1.0
        for cx, cy, rx, ry, _ in puff_sets:
            d = ((x - (cx - 0.7)) / rx) ** 2 + ((y - (cy - 0.9)) / ry) ** 2
            if d < best_dome:
                best_dome = d

        if v_frac <= 0.28 or best_dome <= 0.28:
            if best_dome <= 0.14 and (x <= 10 or (19 <= x <= 25)):
                c.px(x, y, cwhite[5])
            elif v_frac <= 0.16 and ((x - ymin) % 3 != 0):
                c.px(x, y, cwhite[4] if x <= 24 else blue[5])
            else:
                c.px(x, y, blue[5])
        elif v_frac <= 0.58:
            c.px(x, y, blue[4])
        elif v_frac <= 0.80:
            c.px(x, y, blue[3])
        else:
            c.px(x, y, blue[2] if (y < ymax - 1) else blue[1])

    # Internal cumulus billow contour creases for chunky 3D cloud definition
    for cx, cy, rx, ry, ps in puff_sets[1:3]:
        for x, y in ps:
            if not is_edge(x, y, cloud) and is_edge(x, y, ps):
                if y > cy + 0.5 and ((facing_left and x >= cx) or (not facing_left and x <= cx)):
                    c.px(x, y, blue[3] if y <= cy + 2 else blue[2])

    # Sculpted 3/4 oval mallet striking face on the leading end of each cloud head
    face = ellipse_coords(c.w, c.h, face_cx, face_cy, face_rx, face_ry) & cloud
    for x, y in face:
        if is_edge(x, y, cloud):
            c.px(x, y, blue[0])
        elif is_edge(x, y, face):
            # Inner sculpted rim framing the mallet striking face
            c.px(x, y, blue[2] if not facing_left else blue[3])
        else:
            if facing_left:
                # Left-facing striking face catches top-left light
                c.px(x, y, cwhite[4] if y <= face_cy - 1 else (blue[5] if y <= face_cy + 1 else blue[4]))
            else:
                # Right-facing striking face turns away from top-left light
                c.px(x, y, blue[4] if y <= face_cy - 1 else (blue[3] if y <= face_cy + 1 else blue[2]))


def draw_cloud_croquet_mallets():
    c = SpriteCanvas(32, 48)
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    yellow = RAMP["yellow"]
    shad = RAMP["asphalt"]

    # 1. Soft opaque contact shadow beneath squat rack
    c.hline(3, 28, 44, shad[1])
    c.hline(3, 28, 45, shad[1])
    c.hline(5, 26, 45, shad[0])
    c.hline(6, 25, 46, shad[1])
    c.hline(10, 21, 44, shad[0])

    # 2. Squat wooden rack back deck & recessed trough interior (y=26..44, x=3..28)
    # Back holder bar top plane (y=26..31)
    c.hline(5, 26, 26, wood[0])
    for y in range(27, 31):
        c.px(4, y, wood[0])
        c.px(27, y, wood[0])
        for x in range(5, 27):
            if y == 30:
                c.px(x, y, wood[6] if x <= 17 else wood[5])
            elif y == 27:
                c.px(x, y, wood[5] if x <= 19 else wood[4])
            else:
                c.px(x, y, wood[5] if (x + y) % 5 != 0 else wood[4])
    c.hline(5, 26, 31, wood[0])

    # Recessed trough back wall (y=32..34) & dark trough floor (y=35..39)
    for y in range(32, 40):
        for x in range(7, 25):
            if y <= 34:
                c.px(x, y, wood[2] if (y == 32 or x >= 18) else wood[3])
            elif y <= 36:
                c.px(x, y, wood[1])
            else:
                c.px(x, y, wood[2] if x <= 16 else wood[1])

    # Side cheek blocks stepping forward to frame the front trough (x=3..6 and x=25..28)
    for y in range(28, 45):
        # Left cheek block
        if y == 28:
            c.hline(4, 6, y, wood[0])
        elif y <= 39:
            c.px(3, y, wood[0])
            c.px(4, y, wood[6] if y <= 35 else wood[5])
            c.px(5, y, wood[5])
            c.px(6, y, wood[0])
        elif y < 44:
            c.px(3, y, wood[0])
            c.px(4, y, wood[4])
            c.px(5, y, wood[3])
            c.px(6, y, wood[2])
        else:
            c.hline(4, 9, 44, wood[0])

        # Right cheek block
        if y == 28:
            c.hline(25, 27, y, wood[0])
        elif y <= 39:
            c.px(25, y, wood[0])
            c.px(26, y, wood[5] if y <= 33 else wood[4])
            c.px(27, y, wood[4] if y <= 33 else wood[3])
            c.px(28, y, wood[0])
        elif y < 44:
            c.px(25, y, wood[3])
            c.px(26, y, wood[2])
            c.px(27, y, wood[1])
            c.px(28, y, wood[0])
        else:
            c.hline(22, 27, 44, wood[0])

    # 3. Turned wooden mallet shafts standing upright in rack sockets
    # Socket shadows in back holder top plane
    c.rect(7, 28, 12, 30, wood[1])
    c.rect(19, 28, 24, 30, wood[1])
    c.hline(8, 11, 30, wood[0])
    c.hline(20, 23, 30, wood[0])

    # Left mallet shaft (x=8..11, y=13..29)
    for y in range(13, 30):
        c.px(8, y, cedar[0])
        c.px(9, y, cedar[6] if y % 4 == 0 else cedar[5])
        c.px(10, y, cedar[3])
        c.px(11, y, cedar[0])
    # Left turned neck collar under cloud head
    for y in (14, 15):
        c.px(7, y, cedar[0])
        c.px(8, y, cedar[6])
        c.px(9, y, cedar[5])
        c.px(10, y, cedar[4])
        c.px(11, y, cedar[2])
        c.px(12, y, cedar[0])

    # Right mallet shaft (x=20..23, y=18..29)
    for y in range(18, 30):
        c.px(20, y, cedar[0])
        c.px(21, y, cedar[5])
        c.px(22, y, cedar[3] if y % 4 != 0 else cedar[2])
        c.px(23, y, cedar[0])
    # Right turned neck collar under cloud head
    for y in (19, 20):
        c.px(19, y, cedar[0])
        c.px(20, y, cedar[6])
        c.px(21, y, cedar[5])
        c.px(22, y, cedar[3])
        c.px(23, y, cedar[2])
        c.px(24, y, cedar[0])

    # 4. Two chunky sky-blue cloud-shaped heads facing opposite ways
    # Left cloud head (x=1..15, y=2..14) facing LEFT
    left_puffs = [
        (4.3, 9.2, 3.5, 4.3),   # Blunt leading left cloud barrel
        (7.6, 6.6, 3.9, 4.7),   # Tall main cumulus dome
        (10.8, 8.6, 3.4, 4.3),  # Mid-right cloud billow
        (13.2, 9.8, 2.2, 2.7),  # Trailing right cloud puff
    ]
    draw_cloud_head(c, left_puffs, 3.2, 9.3, 2.2, 3.5, facing_left=True)

    # Right cloud head (x=16..30, y=7..19) facing RIGHT
    right_puffs = [
        (26.7, 14.2, 3.5, 4.3),  # Blunt leading right cloud barrel
        (23.4, 11.6, 3.9, 4.7),  # Tall main cumulus dome
        (20.2, 13.6, 3.4, 4.3),  # Mid-left cloud billow
        (17.8, 14.8, 2.2, 2.7),  # Trailing left cloud puff
    ]
    draw_cloud_head(c, right_puffs, 27.8, 14.3, 2.2, 3.5, facing_left=False)

    # 5. Yellow croquet ball nestled in the front trough (x=12..19, y=32..39)
    c.hline(11, 20, 38, wood[0])
    c.hline(11, 20, 39, wood[0])
    ball = ellipse_coords(32, 48, 15.5, 35.5, 4.1, 4.1)
    for x, y in ball:
        if is_edge(x, y, ball):
            c.px(x, y, yellow[0])
        else:
            dist_hl = math.hypot(x - 14.2, y - 34.0)
            if dist_hl <= 1.3:
                c.px(x, y, yellow[5])
            elif dist_hl <= 2.7:
                # Classic subtle engraved croquet equator band
                c.px(x, y, yellow[3] if y == 36 else yellow[4])
            elif dist_hl <= 3.9:
                c.px(x, y, yellow[2] if y == 36 else yellow[3])
            else:
                c.px(x, y, yellow[2] if x <= 16 else yellow[1])

    # 6. Front wooden trough rail overlapping bottom of ball to seat it inside trough (y=39..43)
    c.hline(7, 24, 39, wood[0])
    # Top bevel lip of front trough rail
    c.px(3, 40, wood[0])
    c.px(28, 40, wood[0])
    for x in range(4, 28):
        c.px(x, 40, wood[6] if x <= 17 else wood[5])
    # Front vertical plank face of squat rack
    for y in (41, 42):
        c.px(3, y, wood[0])
        c.px(28, y, wood[0])
        for x in range(4, 28):
            if y == 41:
                c.px(x, y, wood[4] if x <= 18 else wood[3])
            else:
                c.px(x, y, wood[3] if x <= 16 else wood[2])
    # Joinery peg details & stepped bottom rail arch
    c.px(5, 42, wood[1])
    c.px(26, 42, wood[1])
    c.hline(11, 15, 41, wood[5])
    c.px(3, 43, wood[0])
    c.hline(4, 9, 43, wood[2])
    c.hline(10, 21, 43, wood[0])
    c.hline(22, 27, 43, wood[1])
    c.px(28, 43, wood[0])

    return c.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wishbone-coat-tree", (32, 48), draw_wishbone_coat_tree()),
        ("fa-giant-blue-jay-quill", (48, 16), draw_giant_blue_jay_quill()),
        ("fa-cloud-croquet-mallets", (32, 48), draw_cloud_croquet_mallets()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()