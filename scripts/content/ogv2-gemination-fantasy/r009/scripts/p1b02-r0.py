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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for shades in PAL.values() for rgb in shades}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, ramp, idx):
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b = PAL[ramp][idx]
            self.draw.point((x, y), fill=(r, g, b, 255))

    def erase(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.draw.point((x, y), fill=(0, 0, 0, 0))

    def hspan(self, y, x1, x2, ramp, idx):
        if 0 <= y < self.h:
            xa = max(0, min(x1, x2))
            xb = min(self.w - 1, max(x1, x2))
            if xa <= xb:
                r, g, b = PAL[ramp][idx]
                self.draw.line([(xa, y), (xb, y)], fill=(r, g, b, 255))

    def rect(self, x1, y1, x2, y2, ramp, idx):
        r, g, b = PAL[ramp][idx]
        self.draw.rectangle([x1, y1, x2, y2], fill=(r, g, b, 255))

    def fill_shape(self, coords, ramp, shade_fn, outline_idx=0):
        pts = {(x, y) for (x, y) in coords if 0 <= x < self.w and 0 <= y < self.h}
        for x, y in pts:
            is_border = (
                (x - 1, y) not in pts
                or (x + 1, y) not in pts
                or (x, y - 1) not in pts
                or (x, y + 1) not in pts
            )
            if is_border:
                self.put(x, y, ramp, outline_idx)
            else:
                self.put(x, y, ramp, shade_fn(x, y))


def spans_to_coords(row_spans):
    pts = set()
    for y, segs in row_spans.items():
        if isinstance(segs[0], int):
            segs = [segs]
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                pts.add((x, y))
    return pts


def draw_camel_pack_saddle():
    c = PixelCanvas(32, 32)

    # 1. Soft opaque contact shadows & central arch tunnel shadow
    c.hspan(27, 3, 12, "pavement", 0)
    c.hspan(28, 4, 11, "pavement", 0)
    c.hspan(27, 4, 11, "ink", 0)

    c.hspan(27, 19, 28, "pavement", 0)
    c.hspan(28, 20, 28, "pavement", 0)
    c.hspan(27, 20, 27, "ink", 0)

    c.hspan(29, 7, 25, "ink", 0)
    c.hspan(30, 9, 24, "pavement", 0)
    c.put(25, 28, "pavement", 0)
    c.put(26, 28, "pavement", 0)

    # Dark tunnel between the two broad felt pads beneath the saddle bridge
    c.rect(12, 18, 19, 22, "ink", 0)
    c.rect(13, 22, 18, 24, "pavement", 0)

    # 2. Two broad felt pads (left pad and right pad)
    left_pad_spans = {
        11: (4, 8),
        12: (3, 9),
        13: (2, 10),
        14: (2, 11),
        15: (1, 12),
        16: (1, 13),
        17: (1, 13),
        18: (1, 13),
        19: (1, 13),
        20: (1, 13),
        21: (1, 13),
        22: (1, 13),
        23: (1, 13),
        24: (1, 13),
        25: (2, 13),
        26: (3, 12),
        27: (4, 11),
    }

    def shade_left_pad(x, y):
        if y <= 19:
            if x <= 3 and 14 <= y <= 18:
                return 6
            if x <= 5:
                return 5 if y <= 17 else 4
            return 4
        if y == 20:
            if x <= 6:
                return 5
            return 4 if x <= 10 else 3
        if y in (21, 22):
            if x <= 5:
                return 4
            return 3 if x <= 10 else 2
        if y == 23:
            return 2 if x <= 8 else 1
        if y == 24:
            if x <= 6:
                return 3
            return 2 if x <= 10 else 1
        return 2 if x <= 7 else 1

    c.fill_shape(spans_to_coords(left_pad_spans), "cream", shade_left_pad)
    c.put(3, 16, "cream", 4)
    c.put(4, 18, "cream", 3)

    right_pad_spans = {y: (31 - x2, 31 - x1) for y, (x1, x2) in left_pad_spans.items()}

    def shade_right_pad(x, y):
        if y <= 19:
            if x <= 25:
                return 4
            if x <= 27:
                return 4 if y <= 15 else 3
            return 3 if y <= 16 else 2
        if y == 20:
            if x <= 20:
                return 3
            return 4 if x <= 25 else 3
        if y in (21, 22):
            if x <= 20:
                return 2
            return 3 if x <= 26 else 2
        if y == 23:
            return 2 if 21 <= x <= 25 else 1
        if y == 24:
            return 2 if 21 <= x <= 25 else 1
        return 1

    c.fill_shape(spans_to_coords(right_pad_spans), "cream", shade_right_pad)
    c.put(27, 15, "cream", 3)
    c.put(28, 18, "cream", 1)

    # 3. Rear wooden saddle arch ridge & side pack-rails
    rear_arch_spans = {
        5: (14, 17),
        6: (12, 19),
        7: (11, 20),
        8: (11, 20),
    }
    c.fill_shape(
        spans_to_coords(rear_arch_spans),
        "wood",
        lambda x, y: 5 if x <= 14 else (4 if x <= 17 else 3),
    )

    # Wooden horizontal side cargo bars peeking out from under the blanket
    for y in (13, 14, 15):
        c.put(3, y, "wood", 0)
        c.put(28, y, "wood", 0)
    c.put(4, 13, "wood", 0)
    c.put(4, 14, "wood", 5)
    c.put(4, 15, "wood", 0)
    c.put(27, 13, "wood", 0)
    c.put(27, 14, "wood", 3)
    c.put(27, 15, "wood", 0)

    # 4. Indigo blanket draped over the saddle top plane and sides
    blanket_spans = {
        8: (8, 23),
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: [(5, 12), (19, 26)],
        21: [(6, 11), (20, 25)],
    }

    def shade_blanket(x, y):
        # 3/4 top seat plane (y = 9..14)
        if y <= 13:
            if x <= 10:
                if (x, y) in ((7, 9), (8, 9), (7, 10), (8, 10), (9, 10)):
                    return 5
                return 4
            if x <= 19:
                return 3 if y <= 10 else 2
            return 3 if x <= 22 else 2
        if y == 14:
            if x <= 16:
                return 4
            return 3 if x <= 23 else 2
        # Draped front and side skirts (y = 15..20)
        if x <= 11:
            return 4 if x in (7, 10) else 3
        if x <= 19:
            return 3 if x in (13, 16) else 2
        if x == 21:
            return 3
        return 2 if x <= 23 else 1

    c.fill_shape(spans_to_coords(blanket_spans), "navy", shade_blanket)

    # Woven indigo decorative border stripe above hem
    for x in range(6, 12):
        c.put(x, 19, "navy", 5 if x % 2 == 0 else 2)
    for x in range(13, 19):
        c.put(x, 17, "navy", 5 if x % 2 == 0 else 2)
    for x in range(20, 26):
        c.put(x, 19, "navy", 4 if x % 2 == 0 else 1)

    # 5. Twin wooden horns rising above the indigo blanket + front cross-arch
    horns_spans = {
        1: [(9, 10), (21, 22)],
        2: [(8, 11), (20, 23)],
        3: [(8, 11), (20, 23)],
        4: [(8, 12), (19, 23)],
        5: [(9, 12), (19, 22)],
        6: [(9, 13), (18, 22)],
        7: [(10, 13), (18, 21)],
        8: [(10, 14), (17, 21)],
        9: (11, 20),
        10: (11, 20),
        11: (10, 21),
        12: [(10, 14), (17, 21)],
        13: [(10, 13), (18, 21)],
    }

    def shade_horns(x, y):
        if y <= 8:
            if x <= 15:
                # Left wooden horn
                if x <= 9 or (y >= 6 and x == 10) or (y >= 8 and x == 11):
                    return 6 if y <= 4 else 5
                if x == 10 or (y >= 6 and x == 11):
                    return 5 if y <= 3 else 4
                return 3 if y <= 5 else 2
            else:
                # Right wooden horn
                if x <= 19 or (y <= 4 and x == 20) or (y <= 3 and x == 21):
                    return 5 if y <= 3 else 4
                if x <= 21:
                    return 3
                return 2
        # Cross-arch bridge & lower fork arms
        if x <= 13:
            return 5 if x <= 11 else 4
        if x <= 17:
            return 4 if y == 9 else 3
        return 3 if x <= 19 else 2

    c.fill_shape(spans_to_coords(horns_spans), "wood", shade_horns)

    # Wood overlap crease & rawhide X-lashing where the twin horn blades cross
    c.put(14, 9, "straw", 5)
    c.put(15, 10, "straw", 5)
    c.put(16, 10, "straw", 3)
    c.put(17, 9, "straw", 3)
    c.put(14, 11, "straw", 3)
    c.put(17, 11, "straw", 1)
    c.put(12, 11, "wood", 2)
    c.put(19, 11, "wood", 1)

    # 6. Red girth folded across the front + brass cinch ring
    # Left girth billet descending from under blanket
    for y in range(20, 23):
        c.put(6, y, "red", 0)
        c.put(7, y, "red", 4 if y == 20 else 3)
        c.put(8, y, "red", 3 if y == 20 else 2)
        c.put(9, y, "red", 0)

    # Upper pass of the folded red girth sweeping right across the front
    for x in range(6, 25):
        y_top = 22 if (x <= 10 or x >= 21) else 23
        c.put(x, y_top, "red", 0)
        c.put(x, y_top + 1, "red", 5 if (x <= 15 and x % 2 == 0) else (4 if x <= 20 else 3))
        c.put(x, y_top + 2, "red", 4 if x <= 12 else (3 if x <= 19 else 2))
        c.put(x, y_top + 3, "red", 0)

    c.put(6, 23, "red", 0)
    c.put(6, 24, "red", 0)

    # Right rounded fold-back loop bend (x = 22..25, y = 23..28)
    c.put(24, 23, "red", 0)
    c.put(25, 24, "red", 0)
    c.put(25, 25, "red", 0)
    c.put(25, 26, "red", 0)
    c.put(25, 27, "red", 0)
    c.put(24, 28, "red", 0)
    c.put(23, 24, "red", 4)
    c.put(24, 24, "red", 3)
    c.put(23, 25, "red", 3)
    c.put(24, 25, "red", 2)
    c.put(22, 25, "red", 1)
    c.put(23, 26, "red", 3)
    c.put(24, 26, "red", 2)
    c.put(23, 27, "red", 2)
    c.put(24, 27, "red", 1)

    # Lower folded-back pass sweeping left across the front base
    for x in range(10, 24):
        c.put(x, 26, "red", 0 if x <= 21 else 2)
        if x <= 21:
            c.put(x, 26, "red", 1 if x >= 19 else 0)
        c.put(x, 27, "red", 4 if (x <= 16 and x % 2 == 1) else (3 if x <= 21 else 2))
        c.put(x, 28, "red", 3 if x <= 14 else (2 if x <= 20 else 1))
        c.put(x, 29, "red", 0)

    # Tucked billet tongue on far left of folded pass
    c.put(6, 26, "red", 0)
    c.put(6, 27, "red", 0)
    c.put(7, 25, "red", 0)
    c.put(7, 26, "red", 4)
    c.put(7, 27, "red", 2)
    c.put(7, 28, "red", 0)

    # Brass cinch ring / buckle at x = 8..10, y = 25..28
    c.rect(8, 25, 10, 28, "yellow", 0)
    c.put(9, 26, "yellow", 5)
    c.put(10, 26, "yellow", 3)
    c.put(9, 27, "yellow", 4)
    c.put(10, 27, "yellow", 2)

    return c.img


def draw_amphora_shipment():
    c = PixelCanvas(32, 32)

    # 1. Soft opaque contact shadow beneath the sand mound
    c.hspan(29, 6, 26, "pavement", 0)
    c.hspan(30, 8, 25, "pavement", 0)
    c.hspan(29, 8, 24, "ink", 0)

    # 2. Desert sand mound cradling the pointed bases
    sand_spans = {
        19: (5, 14),
        20: (3, 25),
        21: (2, 28),
        22: (1, 30),
        23: (1, 30),
        24: (1, 30),
        25: (1, 30),
        26: (1, 30),
        27: (2, 29),
        28: (4, 28),
        29: (7, 25),
    }

    def shade_sand(x, y):
        if y <= 23 and x <= 14:
            if (x + y) % 5 == 0:
                return 6
            return 5
        if x <= 10 and y <= 26:
            return 5 if y <= 25 else 4
        if x >= 25 or y >= 28:
            return 2 if (x >= 27 or y == 28) else 3
        if x >= 20 and y >= 26:
            return 3
        return 4

    c.fill_shape(spans_to_coords(sand_spans), "cedar", shade_sand)

    # Sunlit sand dune ripples & displaced craters around both pointed bases
    c.hspan(21, 4, 7, "cedar", 6)
    c.hspan(25, 3, 6, "cedar", 5)
    c.hspan(23, 14, 18, "cedar", 5)

    # Back-left amphora sand pocket & cast shadow
    c.hspan(23, 6, 12, "cedar", 1)
    c.hspan(24, 6, 11, "cedar", 1)
    c.hspan(23, 12, 15, "cedar", 2)
    c.hspan(24, 11, 14, "cedar", 2)
    c.hspan(25, 6, 10, "cedar", 6)

    # Front-right amphora sand pocket & cast shadow
    c.hspan(26, 19, 26, "cedar", 1)
    c.hspan(27, 20, 26, "cedar", 1)
    c.hspan(25, 25, 28, "cedar", 2)
    c.hspan(26, 26, 29, "cedar", 2)
    c.hspan(28, 20, 24, "cedar", 5)

    # 3. Further (back-left) terracotta amphora standing point-down at cx1 = 8
    amp1_body = {
        1: (6, 10),
        2: (5, 11),
        3: (5, 11),
        4: (5, 11),
        5: (6, 10),
        6: (6, 10),
        7: (5, 11),
        8: (4, 12),
        9: (3, 13),
        10: (2, 14),
        11: (2, 14),
        12: (2, 14),
        13: (2, 14),
        14: (3, 13),
        15: (3, 13),
        16: (4, 12),
        17: (4, 12),
        18: (5, 11),
        19: (5, 11),
        20: (6, 10),
        21: (6, 10),
        22: (7, 9),
        23: (7, 9),
        24: (8, 8),
    }

    def shade_amp1(x, y):
        # 3/4 rim lip
        if y == 4:
            if x <= 7:
                return 6
            return 5 if x == 8 else (4 if x == 9 else 3)
        if y == 5:
            return 3 if x == 7 else (2 if x == 8 else 1)
        if y == 6:
            return 5 if x == 7 else (4 if x == 8 else 2)
        # Shoulder highlight & incised band
        if 8 <= y <= 11:
            if x in (4, 5, 6) and y in (9, 10):
                return 6
            if x <= 7:
                return 5
            if x <= 10:
                return 4
            return 3 if x == 11 else 2
        if y == 12:
            return 3 if x <= 6 else (2 if x <= 10 else 1)
        # Tapering pointed lower belly
        rel = x - 8
        if rel <= -3:
            return 5
        if rel <= -1:
            return 4 if y <= 17 else 3
        if rel == 0:
            return 3 if y <= 18 else 2
        if rel <= 2:
            return 2
        return 1

    c.fill_shape(spans_to_coords(amp1_body), "brick", shade_amp1)

    # Open black mouth of back-left amphora
    c.put(6, 2, "brick", 6)
    c.put(6, 3, "brick", 5)
    c.put(10, 2, "brick", 3)
    c.put(10, 3, "brick", 2)
    for mx in (7, 8, 9):
        c.put(mx, 2, "kuro", 0)
        c.put(mx, 3, "kuro" if mx <= 8 else "ink", 0)

    # High loop handles of back-left amphora (with transparent interior holes)
    # Left loop handle
    c.hspan(2, 2, 4, "brick", 0)
    c.put(1, 3, "brick", 0)
    c.put(2, 3, "brick", 6)
    c.put(3, 3, "brick", 5)
    c.put(4, 3, "brick", 4)
    for hy in range(4, 8):
        c.put(1, hy, "brick", 0)
        c.put(2, hy, "brick", 6 if hy <= 5 else 5)
        c.put(3, hy, "brick", 0)
    c.put(2, 8, "brick", 0)
    c.put(3, 8, "brick", 4)

    # Right loop handle
    c.hspan(2, 12, 14, "brick", 0)
    c.put(12, 3, "brick", 4)
    c.put(13, 3, "brick", 4)
    c.put(14, 3, "brick", 3)
    c.put(15, 3, "brick", 0)
    for hy in range(4, 8):
        c.put(13, hy, "brick", 0)
        c.put(14, hy, "brick", 3 if hy <= 5 else 2)
        c.put(15, hy, "brick", 0)
    c.put(13, 8, "brick", 2)
    c.put(14, 8, "brick", 0)

    # 4. Nearer (front-right) terracotta amphora standing point-down at cx2 = 22
    amp2_body = {
        4: (19, 25),
        5: (18, 26),
        6: (18, 26),
        7: (18, 26),
        8: (19, 25),
        9: (19, 25),
        10: (18, 26),
        11: (17, 27),
        12: (16, 28),
        13: (15, 29),
        14: (15, 29),
        15: (15, 29),
        16: (15, 29),
        17: (15, 29),
        18: (15, 29),
        19: (16, 28),
        20: (17, 27),
        21: (18, 26),
        22: (18, 26),
        23: (19, 25),
        24: (20, 24),
        25: (20, 24),
        26: (21, 23),
        27: (22, 22),
    }

    def shade_amp2(x, y):
        if y == 7:
            if x <= 20:
                return 6
            if x <= 22:
                return 5
            return 4 if x == 23 else (3 if x == 24 else 2)
        if y == 8:
            return 3 if x <= 21 else (2 if x <= 23 else 1)
        if y == 9:
            return 5 if x <= 20 else (4 if x <= 22 else 2)
        # 3/4 top shoulder plane (y = 10..14)
        if 10 <= y <= 14:
            if 18 <= x <= 20 and 11 <= y <= 13:
                return 6
            if x <= 22:
                return 5
            if x <= 25:
                return 4
            return 3 if x == 26 else 2
        # Lower belly & sharp cone taper
        rel = x - 22
        if rel <= -4:
            return 5
        if rel <= -1:
            return 4 if y <= 21 else 3
        if rel <= 1:
            return 3 if y <= 22 else 2
        if rel <= 3:
            return 2
        return 1

    c.fill_shape(spans_to_coords(amp2_body), "brick", shade_amp2)

    # Open black mouth of nearer amphora
    c.put(19, 5, "brick", 6)
    c.put(19, 6, "brick", 5)
    c.put(25, 5, "brick", 3)
    c.put(25, 6, "brick", 2)
    for mx in range(20, 25):
        c.put(mx, 5, "kuro", 0)
        c.put(mx, 6, "kuro" if mx <= 22 else "ink", 0)

    # High loop handles of nearer amphora (with clean open holes)
    # Left high loop handle
    c.hspan(5, 15, 17, "brick", 0)
    c.put(14, 6, "brick", 0)
    c.put(15, 6, "brick", 6)
    c.put(16, 6, "brick", 5)
    c.put(17, 6, "brick", 4)
    for hy in range(7, 11):
        c.put(14, hy, "brick", 0)
        c.put(15, hy, "brick", 6 if hy <= 8 else 5)
        c.put(16, hy, "brick", 0)
    c.put(15, 11, "brick", 0)
    c.put(16, 11, "brick", 4)

    # Right high loop handle
    c.hspan(5, 27, 29, "brick", 0)
    c.put(27, 6, "brick", 4)
    c.put(28, 6, "brick", 4)
    c.put(29, 6, "brick", 3)
    c.put(30, 6, "brick", 0)
    for hy in range(7, 11):
        c.put(28, hy, "brick", 0)
        c.put(29, hy, "brick", 3 if hy <= 8 else 2)
        c.put(30, hy, "brick", 0)
    c.put(28, 11, "brick", 2)
    c.put(29, 11, "brick", 0)

    # 5. Broad cream wave painted across the nearer belly (x = 16..28)
    wave_top = {
        16: 16,
        17: 15,
        18: 14,
        19: 14,
        20: 15,
        21: 16,
        22: 16,
        23: 15,
        24: 14,
        25: 14,
        26: 15,
        27: 16,
        28: 16,
    }
    for wx, wy in wave_top.items():
        for dy in range(3):
            if wx == 16:
                shade = 4
            elif wx <= 20:
                shade = 6 if dy == 0 else 5
            elif wx <= 23:
                shade = 5 if dy == 0 else 4
            elif wx <= 25:
                shade = 4 if dy == 0 else 3
            elif wx <= 27:
                shade = 2
            else:
                shade = 1
            c.put(wx, wy + dy, "cream", shade)

    return c.img


def draw_caravan_waterskin():
    c = PixelCanvas(16, 16)

    tokens = {
        ".": None,
        "s0": ("cream", 0),
        "s1": ("cream", 1),
        "s2": ("cream", 2),
        "s3": ("cream", 3),
        "s4": ("cream", 4),
        "s5": ("cream", 5),
        "r0": ("floorwood", 0),
        "r1": ("floorwood", 1),
        "r2": ("floorwood", 2),
        "r3": ("floorwood", 3),
        "r4": ("floorwood", 4),
        "r5": ("floorwood", 5),
        "w0": ("wood", 0),
        "w3": ("wood", 3),
        "w5": ("wood", 5),
        "w6": ("wood", 6),
        "t1": ("straw", 1),
        "t3": ("straw", 3),
        "t5": ("straw", 5),
    }

    grid = [
        [".", ".", ".", "w0", "w0", "w0", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],
        [".", ".", "w0", "w6", "w5", "w3", "w0", ".", ".", ".", ".", ".", ".", ".", ".", "."],
        [".", ".", ".", "w0", "w5", "w3", "w0", ".", ".", ".", ".", ".", ".", ".", ".", "."],
        [".", ".", "r0", "t5", "t3", "t1", "r0", ".", ".", ".", ".", ".", "r0", "r0", ".", "."],
        [".", ".", "r0", "r4", "r3", "r2", "r0", "r0", "r0", "r0", "r0", "r0", "t3", "r3", "r0", "."],
        [".", ".", "r0", "r4", "r5", "r5", "r4", "r4", "r4", "r3", "r3", "t1", "r2", "r0", ".", "."],
        [".", "r0", "r4", "r5", "r4", "r4", "r4", "r4", "r3", "r3", "r2", "r2", "r0", ".", ".", "."],
        [".", "r0", "r4", "r4", "r4", "r3", "r3", "r3", "r3", "r2", "r2", "r1", "r0", ".", ".", "."],
        ["r0", "r0", "r0", "r3", "t5", "r1", "r3", "r3", "r2", "r1", "t3", "r1", "r0", "r0", "r0", "."],
        ["r0", "r4", "t5", "r2", "r2", "r2", "t5", "r1", "t3", "r2", "r1", "r1", "t3", "r3", "r2", "r0"],
        ["r0", "r2", "t3", "r2", "r2", "r2", "r2", "r2", "r1", "r1", "r1", "r1", "t1", "r2", "r1", "r0"],
        ["s0", "r0", "r0", "r0", "r1", "r1", "r1", "r1", "r1", "r1", "r1", "r0", "r0", "r0", "r0", "s0"],
        ["s0", "s5", "s4", "s1", "r0", "r0", "r0", "r0", "r0", "r0", "r0", "s1", "s1", "s3", "s2", "s0"],
        ["s0", "s5", "s5", "s4", "s1", "s1", "s1", "s1", "s1", "s1", "s1", "s2", "s3", "s3", "s2", "s0"],
        [".", "s0", "s4", "s5", "s4", "s4", "s4", "s3", "s3", "s3", "s3", "s2", "s2", "s1", "s0", "."],
        [".", ".", "s0", "s0", "s0", "s0", "s0", "s0", "s0", "s0", "s0", "s0", "s0", "s0", ".", "."],
    ]

    for y, row in enumerate(grid):
        for x, tok in enumerate(row):
            val = tokens[tok]
            if val is not None:
                c.put(x, y, val[0], val[1])

    return c.img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camel-pack-saddle", (32, 32), draw_camel_pack_saddle()),
        ("fa-amphora-shipment", (32, 32), draw_amphora_shipment()),
        ("fa-caravan-waterskin", (16, 16), draw_caravan_waterskin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()