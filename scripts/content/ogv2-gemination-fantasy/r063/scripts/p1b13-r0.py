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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[int(x), int(y)] = color

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(int(x0), int(x1) + 1):
            self.set(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(int(y0), int(y1) + 1):
            self.set(x, y, color)

    def rect(self, x0, y0, x1, y1, fill=None, outline=None):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if fill is not None:
            for y in range(int(y0), int(y1) + 1):
                for x in range(int(x0), int(x1) + 1):
                    self.set(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def ellipse_set(self, cx, cy, rx, ry):
        pts = set()
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0.0
                dy = (y - cy) / ry if ry > 0 else 0.0
                if dx * dx + dy * dy <= 1.0:
                    if 0 <= x < self.w and 0 <= y < self.h:
                        pts.add((x, y))
        return pts

    def fill_ellipse(self, cx, cy, rx, ry, color):
        for x, y in self.ellipse_set(cx, cy, rx, ry):
            self.set(x, y, color)


def is_boundary(x, y, mask):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_shell_divers_sled():
    c = Canvas(48, 32)
    blue = PAL["blue"]
    orange = PAL["orange"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    tile = PAL["tile"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    c.fill_ellipse(23.5, 27.5, 19.5, 2.6, pave[0])
    c.fill_ellipse(8.0, 29.0, 4.8, 1.8, pave[0])
    c.fill_ellipse(39.0, 29.0, 4.8, 1.8, pave[0])
    c.fill_ellipse(23.5, 27.2, 16.0, 1.8, ink[0])
    c.hline(5, 11, 29, ink[0])
    c.hline(36, 42, 29, ink[0])

    # 2. Rear runner tips peeking behind sled deck
    c.rect(6, 10, 9, 11, fill=blue[2], outline=blue[0])
    c.rect(38, 10, 41, 11, fill=blue[1], outline=blue[0])

    # 3. Front spreader bar & coiled rope tow loop between runners
    c.hline(10, 37, 25, cedar[0])
    c.hline(10, 24, 26, cedar[4])
    c.hline(25, 37, 26, cedar[2])
    c.hline(10, 37, 27, cedar[0])

    # Small coiled rope loop at front center
    rope_pts = {
        (21, 26), (22, 26), (25, 26), (26, 26),
        (20, 27), (21, 27), (26, 27), (27, 27),
        (21, 28), (22, 28), (23, 28), (24, 28), (25, 28), (26, 28),
        (22, 29), (23, 29), (24, 29), (25, 29),
    }
    for rx, ry in rope_pts:
        c.set(rx, ry, straw[0])
    for rx, ry in ((21, 27), (22, 28), (23, 28)):
        c.set(rx, ry, straw[4])
    for rx, ry in ((24, 28), (25, 28), (26, 27)):
        c.set(rx, ry, straw[2])
    c.set(22, 26, straw[3])
    c.set(25, 26, straw[2])

    # 4. Sled timber deck & front apron (3/4 top-down)
    # Top deck plane: x=5..42, y=11..22
    deck_mask = set()
    for y in range(11, 23):
        for x in range(5, 43):
            if (x in (5, 42) and y in (11, 22)):
                continue
            deck_mask.add((x, y))

    for x, y in deck_mask:
        if is_boundary(x, y, deck_mask):
            c.set(x, y, blue[0])
        else:
            # Top-left lit blue timber planks
            if y == 12 and x < 36:
                col = blue[5] if x < 18 else blue[4]
            elif x <= 10:
                col = blue[4] if x <= 7 else blue[3]
                if x == 6 and y < 20:
                    col = blue[5]
            elif x >= 37:
                col = blue[3] if x <= 39 else blue[2]
                if x == 37 and y < 17:
                    col = blue[4]
            elif y <= 13:
                col = blue[4] if x < 24 else blue[3]
            else:
                col = blue[4] if x < 24 else blue[3]
            c.set(x, y, col)

    # Plank seams & wood grain on outer blue deck rails
    c.vline(8, 12, 21, blue[1])
    c.vline(39, 12, 21, blue[1])
    for gx, gy in ((7, 15), (7, 19), (9, 14), (9, 18), (38, 16), (40, 14), (40, 19)):
        c.set(gx, gy, blue[2])
    for gx, gy in ((6, 13), (9, 13), (38, 13)):
        c.set(gx, gy, blue[5])

    # Front timber apron face of sled (y=22..25, x=9..38)
    c.rect(9, 22, 38, 25, fill=blue[2], outline=blue[0])
    c.hline(10, 24, 22, blue[4])
    c.hline(25, 37, 22, blue[3])
    c.hline(10, 22, 23, blue[3])
    c.hline(23, 37, 23, blue[2])
    c.hline(10, 20, 24, blue[2])
    c.hline(21, 37, 24, blue[1])
    # Wooden dowels on front apron
    for px_x in (13, 19, 28, 34):
        c.set(px_x, 23, cedar[4] if px_x < 24 else cedar[3])

    # 5. Recessed seat well (x=11..36, y=13..20)
    c.rect(11, 13, 36, 20, outline=blue[0])
    # Inner vertical step-down walls (top & left shadow showing recessed depth)
    c.hline(12, 35, 14, blue[0])
    c.hline(12, 23, 15, tile[1])
    c.hline(24, 35, 15, blue[1])
    c.vline(12, 14, 19, blue[1])
    # Sunken slatted wooden seat floor (x=13..35, y=16..19)
    for y in range(16, 20):
        for x in range(13, 36):
            if y == 17:
                c.set(x, y, wood[1])
            else:
                c.set(x, y, wood[3] if x < 24 else wood[2])
    # Center wooden seat divider between the two flipper slots
    c.vline(23, 14, 19, blue[2])
    c.vline(24, 14, 19, blue[1])
    c.set(23, 15, blue[3])

    # 6. Heavy blue timber front sled runners with upturned curved prows
    # Left runner (x=4..10, y=19..28)
    left_runner = set()
    runner_rows = {
        19: (5, 7),
        20: (4, 8),
        21: (4, 8),
        22: (4, 9),
        23: (4, 10),
        24: (5, 10),
        25: (5, 10),
        26: (5, 10),
        27: (5, 10),
        28: (6, 10),
    }
    for ry, (rx0, rx1) in runner_rows.items():
        for rx in range(rx0, rx1 + 1):
            left_runner.add((rx, ry))

    for rx, ry in left_runner:
        if ry == 28:
            # Steel runner shoe at bottom
            c.set(rx, ry, steel[0] if rx in (6, 10) else steel[3])
        elif is_boundary(rx, ry, left_runner):
            c.set(rx, ry, blue[0])
        else:
            if ry <= 21:
                c.set(rx, ry, blue[5] if rx <= 6 else blue[4])
            elif rx <= 6:
                c.set(rx, ry, blue[4])
            elif rx <= 8:
                c.set(rx, ry, blue[3])
            else:
                c.set(rx, ry, blue[2])
    c.set(7, 24, cedar[5])

    # Right runner (x=37..43, y=19..28)
    right_runner = set()
    for ry, (rx0, rx1) in runner_rows.items():
        rrx0 = 47 - rx1
        rrx1 = 47 - rx0
        for rx in range(rrx0, rrx1 + 1):
            right_runner.add((rx, ry))

    for rx, ry in right_runner:
        if ry == 28:
            c.set(rx, ry, steel[0] if rx in (37, 41) else steel[2])
        elif is_boundary(rx, ry, right_runner):
            c.set(rx, ry, blue[0])
        else:
            if ry <= 21:
                c.set(rx, ry, blue[4] if rx <= 40 else blue[3])
            elif rx <= 39:
                c.set(rx, ry, blue[3])
            elif rx <= 41:
                c.set(rx, ry, blue[2])
            else:
                c.set(rx, ry, blue[1])
    c.set(40, 24, cedar[4])

    # 7. Two upright orange diving flippers rising above recessed seat, heel cups facing forward
    def draw_flipper(x_base, is_right=False):
        # Local x in 0..11 -> width 12 at top broad blade
        fin_mask = set()
        spans = {
            1: [(1, 3), (8, 10)],
            2: [(0, 11)],
            3: [(0, 11)],
            4: [(0, 11)],
            5: [(0, 11)],
            6: [(0, 11)],
            7: [(1, 10)],
            8: [(1, 10)],
            9: [(1, 10)],
            10: [(1, 10)],
            11: [(2, 9)],
            12: [(2, 9)],
            13: [(1, 10)],
            14: [(1, 10)],
            15: [(1, 10)],
            16: [(1, 10)],
            17: [(1, 10)],
            18: [(1, 10)],
            19: [(2, 9)],
            20: [(3, 8)],
        }
        for fy, segs in spans.items():
            for lx0, lx1 in segs:
                for lx in range(lx0, lx1 + 1):
                    fin_mask.add((lx, fy))

        for lx, fy in fin_mask:
            gx = x_base + lx
            if is_boundary(lx, fy, fin_mask):
                c.set(gx, fy, orange[0])
                continue

            # Broad upright blade (fy = 2..12)
            if fy <= 12:
                # Raised outer side ribs on each flipper blade
                if (fy <= 6 and lx == 1) or (7 <= fy <= 10 and lx == 2) or (11 <= fy <= 12 and lx == 3):
                    col = orange[5] if (fy <= 7 and not is_right) else orange[4]
                elif (fy <= 6 and lx == 10) or (7 <= fy <= 10 and lx == 9) or (11 <= fy <= 12 and lx == 8):
                    col = orange[2] if is_right else orange[3]
                # Central hydro-channel ribs & grooves
                elif lx == 5 and 3 <= fy <= 11:
                    col = orange[4]
                elif lx == 6 and 3 <= fy <= 11:
                    col = orange[1]
                else:
                    if lx <= 4:
                        col = orange[4] if fy <= 5 else orange[3]
                    else:
                        col = orange[3] if fy <= 5 else orange[2]
                        if is_right and fy >= 9 and lx >= 7:
                            col = orange[1]
                c.set(gx, fy, col)

            # Upper arch transition from blade to forward-facing heel cup (fy = 13)
            elif fy == 13:
                if lx <= 4:
                    col = orange[5] if not is_right else orange[4]
                elif lx <= 7:
                    col = orange[4] if not is_right else orange[3]
                else:
                    col = orange[2]
                c.set(gx, fy, col)

            # Molded forward-facing heel cup & foot pocket (fy = 14..19)
            else:
                # Concave open heel hollow facing forward (lx=3..8, fy=14..17)
                if 14 <= fy <= 17 and 3 <= lx <= 8:
                    if 14 <= fy <= 15 and 4 <= lx <= 7:
                        col = orange[0]
                    elif fy == 16 and 4 <= lx <= 7:
                        col = orange[1]
                    else:
                        col = orange[1] if lx >= 4 else orange[2]
                # Molded cup side walls (lx=2 and lx=9)
                elif lx == 2 and 14 <= fy <= 18:
                    col = orange[5] if fy <= 16 else orange[4]
                elif lx == 9 and 14 <= fy <= 18:
                    col = orange[3] if fy <= 15 else orange[2]
                # Curved front heel strap / front rim wrapping across bottom front (fy=18..19)
                elif fy == 18:
                    if lx <= 5:
                        col = orange[5]
                    elif lx <= 7:
                        col = orange[4]
                    else:
                        col = orange[3]
                else:  # fy == 19
                    if lx <= 5:
                        col = orange[3]
                    elif lx <= 7:
                        col = orange[2]
                    else:
                        col = orange[1]
                c.set(gx, fy, col)

        # Crisp top rib highlights & strap side studs
        c.set(x_base + 2, 2, orange[5])
        c.set(x_base + 9, 2, orange[4] if not is_right else orange[3])
        c.set(x_base + 2, 17, orange[2])
        c.set(x_base + 9, 17, orange[1])

    draw_flipper(11, is_right=False)
    draw_flipper(25, is_right=True)

    return c.img


def draw_ferry_paddle_seat():
    c = Canvas(32, 32)
    blue = PAL["blue"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under legs & seat
    c.fill_ellipse(15.5, 28.0, 13.0, 2.2, pave[0])
    c.fill_ellipse(7.0, 24.0, 2.6, 1.2, pave[0])
    c.fill_ellipse(24.0, 24.0, 2.6, 1.2, pave[0])
    c.hline(2, 5, 28, ink[0])
    c.hline(14, 17, 29, ink[0])
    c.hline(26, 29, 28, ink[0])
    c.hline(6, 8, 24, ink[0])
    c.hline(23, 25, 24, ink[0])

    # 2. Rear support legs & under-seat wooden cross-batten
    c.rect(6, 15, 8, 23, fill=cream[2], outline=cream[0])
    c.vline(7, 19, 22, cream[1])
    c.rect(23, 15, 25, 23, fill=cream[1], outline=cream[0])

    # Under-seat cleat joining the three oar blades
    c.rect(7, 16, 24, 17, fill=wood[2], outline=wood[0])

    # 3. Three blue oar blades meeting edge-to-edge to form a broad scalloped seat
    # Left blade (x=2..10), Center blade (x=11..20), Right blade (x=21..29)
    left_blade_spans = {
        4: (5, 8),
        5: (3, 9),
        6: (2, 10),
        7: (2, 10),
        8: (2, 10),
        9: (2, 10),
        10: (2, 10),
        11: (2, 10),
        12: (2, 10),
        13: (3, 10),
        14: (4, 9),
        15: (4, 9),
        16: (5, 9),
    }
    center_blade_spans = {
        3: (14, 17),
        4: (12, 19),
        5: (11, 20),
        6: (11, 20),
        7: (11, 20),
        8: (11, 20),
        9: (11, 20),
        10: (11, 20),
        11: (11, 20),
        12: (11, 20),
        13: (11, 20),
        14: (12, 19),
        15: (12, 19),
        16: (13, 18),
        17: (13, 18),
    }
    right_blade_spans = {
        4: (23, 26),
        5: (22, 28),
        6: (21, 29),
        7: (21, 29),
        8: (21, 29),
        9: (21, 29),
        10: (21, 29),
        11: (21, 29),
        12: (21, 29),
        13: (21, 28),
        14: (22, 27),
        15: (22, 27),
        16: (22, 26),
    }

    def build_mask(spans):
        m = set()
        for by, (bx0, bx1) in spans.items():
            for bx in range(bx0, bx1 + 1):
                m.add((bx, by))
        return m

    lm = build_mask(left_blade_spans)
    cm = build_mask(center_blade_spans)
    rm = build_mask(right_blade_spans)

    # Render left blue oar blade
    for x, y in lm:
        if is_boundary(x, y, lm):
            c.set(x, y, blue[0])
        elif y >= 15:
            c.set(x, y, blue[2] if x <= 6 else blue[1])
        else:
            if x <= 5 and y <= 9:
                col = blue[5] if (x in (4, 5) and 5 <= y <= 7) else blue[4]
            elif x <= 6:
                col = blue[4]
            elif x <= 8:
                col = blue[3]
            else:
                col = blue[2]
            c.set(x, y, col)

    # Render center blue oar blade
    for x, y in cm:
        if is_boundary(x, y, cm):
            c.set(x, y, blue[0])
        elif y >= 16:
            c.set(x, y, blue[2] if x <= 15 else blue[1])
        else:
            if x <= 14 and y <= 8:
                col = blue[5] if (x in (13, 14) and 4 <= y <= 6) else blue[4]
            elif x <= 15:
                col = blue[4]
            elif x <= 18:
                col = blue[3]
            else:
                col = blue[2]
            c.set(x, y, col)

    # Render right blue oar blade
    for x, y in rm:
        if is_boundary(x, y, rm):
            c.set(x, y, blue[0])
        elif y >= 15:
            c.set(x, y, blue[1])
        else:
            if x <= 24 and y <= 9:
                col = blue[4]
            elif x <= 25:
                col = blue[3]
            elif x <= 27:
                col = blue[2]
            else:
                col = blue[1]
            c.set(x, y, col)

    # Soften internal edge-to-edge bevel highlights next to the meeting seams
    for y in range(6, 13):
        c.set(11, y, blue[0])
        c.set(12, y, blue[4] if y <= 10 else blue[3])
        c.set(20, y, blue[2])
        c.set(21, y, blue[0])
        c.set(22, y, blue[4] if y <= 8 else blue[3])

    # Subtle oar-blade central spine highlights
    for y in range(6, 12):
        c.set(6, y, blue[4])
        c.set(15, y, blue[4])
        c.set(25, y, blue[3])

    # 4. Three pale shafts curving down from blade throats into splayed front legs
    left_leg_spans = {
        13: (6, 7),
        14: (5, 8),
        15: (5, 8),
        16: (4, 8),
        17: (4, 7),
        18: (3, 7),
        19: (3, 6),
        20: (3, 6),
        21: (2, 6),
        22: (2, 5),
        23: (2, 5),
        24: (1, 5),
        25: (1, 4),
        26: (1, 4),
        27: (1, 4),
        28: (2, 3),
    }
    center_leg_spans = {
        14: (15, 16),
        15: (14, 17),
        16: (13, 17),
        17: (13, 17),
        18: (13, 17),
        19: (13, 17),
        20: (13, 17),
        21: (14, 17),
        22: (14, 17),
        23: (14, 17),
        24: (14, 17),
        25: (14, 17),
        26: (14, 17),
        27: (14, 17),
        28: (14, 17),
        29: (15, 16),
    }
    right_leg_spans = {
        13: (24, 25),
        14: (23, 26),
        15: (23, 26),
        16: (23, 27),
        17: (24, 27),
        18: (24, 28),
        19: (25, 28),
        20: (25, 28),
        21: (25, 29),
        22: (26, 29),
        23: (26, 29),
        24: (26, 30),
        25: (27, 30),
        26: (27, 30),
        27: (27, 30),
        28: (28, 29),
    }

    def draw_pale_shaft(spans, shade_bias=0):
        m = build_mask(spans)
        for y, (x0, x1) in spans.items():
            for x in range(x0, x1 + 1):
                if is_boundary(x, y, m):
                    c.set(x, y, cream[0])
                elif y == 15:
                    # Rope/collar binding ring where blade meets pale shaft
                    c.set(x, y, straw[4] if x == x0 + 1 else straw[2])
                else:
                    # Cylindrical shading across curved shaft
                    pos = x - x0
                    if pos == 1:
                        idx = 6 if (16 <= y <= 20 and shade_bias == 0) else 5
                    elif pos == 2:
                        idx = 4
                    else:
                        idx = 3
                    idx = max(1, min(6, idx - shade_bias))
                    c.set(x, y, cream[idx])

    draw_pale_shaft(left_leg_spans, shade_bias=0)
    draw_pale_shaft(center_leg_spans, shade_bias=0)
    draw_pale_shaft(right_leg_spans, shade_bias=1)

    return c.img


def draw_galley_pot_carrier():
    c = Canvas(48, 32)
    kuro = PAL["kuro"]
    orange = PAL["orange"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under frame feet and pot cradle
    c.fill_ellipse(23.5, 28.3, 17.5, 2.3, pave[0])
    c.fill_ellipse(23.5, 28.0, 14.0, 1.5, ink[0])
    c.hline(9, 14, 29, ink[0])
    c.hline(33, 38, 29, ink[0])

    # 2. Rear portion of low oak carrying frame (behind pot)
    # Rear oak cross-beam
    c.rect(10, 12, 37, 15, fill=cedar[2], outline=cedar[0])
    c.hline(11, 24, 13, cedar[4])
    c.hline(25, 36, 13, cedar[3])
    # Rear-left & rear-right oak legs peeking in 3/4 perspective
    c.rect(8, 14, 10, 25, fill=cedar[2], outline=cedar[0])
    c.vline(9, 15, 24, cedar[3])
    c.rect(37, 14, 39, 25, fill=cedar[1], outline=cedar[0])
    # Low bottom oak cradle bed supporting pot base
    c.rect(11, 25, 36, 28, fill=cedar[2], outline=cedar[0])
    c.hline(12, 35, 26, cedar[1])

    # 3. Round black stewpot sitting in the frame, belly visible through open front
    # Cast-iron side lug handles resting on left and right oak side rails
    c.rect(12, 12, 15, 14, fill=kuro[3], outline=kuro[0])
    c.set(13, 13, kuro[5])
    c.rect(32, 12, 35, 14, fill=kuro[2], outline=kuro[0])

    # Round pot belly (x=14..33, y=10..27)
    belly_mask = c.ellipse_set(23.5, 18.2, 9.8, 8.8)
    for x, y in belly_mask:
        if is_boundary(x, y, belly_mask):
            c.set(x, y, kuro[0])
        else:
            # 3D spherical lighting from top-left (19.0, 15.0)
            dist = math.hypot((x - 19.0) * 0.95, (y - 15.0) * 1.05)
            if dist < 2.2:
                col = kuro[5]
            elif dist < 4.3:
                col = kuro[4]
            elif dist < 7.0:
                col = kuro[3]
            elif dist < 10.3:
                col = kuro[2]
            else:
                col = kuro[1]
            # Subtle bottom-left reflected oak bounce light
            if 16 <= x <= 19 and 23 <= y <= 25 and not is_boundary(x, y, belly_mask):
                col = kuro[2]
            c.set(x, y, col)

    # Crisp metallic specular crescent on upper-left pot belly
    for sx, sy in ((18, 14), (19, 14), (18, 15), (17, 15)):
        c.set(sx, sy, kuro[6])
    c.set(18, 14, kuro[7])

    # Rolled cast-iron pot rim collar (x=15..32, y=8..12)
    rim_mask = c.ellipse_set(23.5, 10.2, 8.7, 2.4)
    for x, y in rim_mask:
        if is_boundary(x, y, rim_mask):
            c.set(x, y, kuro[0])
        else:
            if x < 21:
                c.set(x, y, kuro[5] if y <= 10 else kuro[4])
            elif x < 27:
                c.set(x, y, kuro[4] if y <= 10 else kuro[3])
            else:
                c.set(x, y, kuro[2])

    # 4. Domed copper lid rising high between the two long handles (x=16..31, y=1..10)
    lid_mask = set()
    for x, y in c.ellipse_set(23.5, 8.2, 7.6, 4.4):
        if y <= 10:
            lid_mask.add((x, y))
    # Trim lower curve cleanly into pot collar
    lid_mask = {
        (x, y) for (x, y) in lid_mask
        if y <= 9 or (y == 10 and 18 <= x <= 29)
    }

    for x, y in lid_mask:
        if is_boundary(x, y, lid_mask):
            c.set(x, y, orange[0])
        elif y == 9 and 18 <= x <= 29:
            # Rolled lower copper lid flange
            if x <= 22:
                c.set(x, y, orange[5])
            elif x <= 26:
                c.set(x, y, orange[4])
            else:
                c.set(x, y, orange[2])
        elif y == 8 and 18 <= x <= 29:
            # Stepped copper ring seam
            c.set(x, y, orange[2] if x < 25 else orange[1])
        else:
            dist = math.hypot((x - 20.0) * 0.9, (y - 5.8) * 1.2)
            if dist < 2.2:
                col = orange[5]
            elif dist < 4.2:
                col = orange[4]
            elif dist < 6.8:
                col = orange[3]
            elif dist < 9.2:
                col = orange[2]
            else:
                col = orange[1]
            c.set(x, y, col)

    # Arched copper top loop handle on lid peak (x=21..26, y=1..4)
    c.hline(22, 25, 1, orange[0])
    c.set(21, 2, orange[0])
    c.set(22, 2, orange[5])
    c.set(23, 2, orange[5])
    c.set(24, 2, orange[4])
    c.set(25, 2, orange[3])
    c.set(26, 2, orange[0])
    c.set(21, 3, orange[0])
    c.set(22, 3, orange[4])
    c.set(23, 3, orange[0])
    c.set(24, 3, orange[0])
    c.set(25, 3, orange[2])
    c.set(26, 3, orange[0])
    c.set(22, 4, orange[3])
    c.set(25, 4, orange[2])

    # 5. Front of low oak carrying frame (open front x=14..33 exposing pot belly!)
    # Low 2px bottom front oak sill cradling bottom of pot
    c.hline(13, 34, 27, cedar[3])
    c.hline(24, 34, 27, cedar[2])
    c.hline(13, 34, 28, cedar[0])

    # Left oak side top rail & front corner post (x=9..13, y=13..28)
    c.rect(9, 13, 13, 15, fill=cedar[5], outline=cedar[0])
    c.hline(10, 12, 14, cedar[6])
    c.rect(10, 15, 13, 28, fill=cedar[3], outline=cedar[0])
    c.vline(11, 16, 27, cedar[4])
    c.vline(12, 16, 27, cedar[3])
    c.set(11, 15, cedar[5])
    c.set(12, 20, cedar[2])
    c.set(11, 24, cedar[2])
    c.set(11, 26, cedar[5])  # mortise dowel peg

    # Right oak side top rail & front corner post (x=34..38, y=13..28)
    c.rect(34, 13, 38, 15, fill=cedar[4], outline=cedar[0])
    c.hline(35, 37, 14, cedar[5])
    c.rect(34, 15, 37, 28, fill=cedar[2], outline=cedar[0])
    c.vline(35, 16, 27, cedar[3])
    c.vline(36, 16, 27, cedar[2])
    c.set(35, 15, cedar[4])
    c.set(36, 19, cedar[1])
    c.set(35, 23, cedar[1])
    c.set(35, 26, cedar[4])  # mortise dowel peg

    # 6. Two long horizontal oak carrying handles extending left and right
    # Left long handle (x=1..10, y=12..17)
    c.rect(2, 13, 10, 17, outline=cedar[0])
    c.hline(3, 6, 14, cedar[6])
    c.hline(7, 9, 14, cedar[5])
    c.hline(3, 7, 15, cedar[4])
    c.hline(8, 9, 15, cedar[3])
    c.hline(3, 9, 16, cedar[2])
    # Turned left grip pommel (x=1..2)
    c.set(2, 12, cedar[0])
    c.set(2, 13, cedar[6])
    c.set(2, 14, cedar[5])
    c.set(2, 15, cedar[4])
    c.set(2, 16, cedar[2])
    c.set(2, 17, cedar[0])
    c.vline(1, 13, 16, cedar[0])
    # Iron mounting collar at x=10
    c.set(10, 13, steel[0])
    c.set(10, 14, steel[5])
    c.set(10, 15, steel[3])
    c.set(10, 16, steel[1])
    c.set(10, 17, steel[0])

    # Right long handle (x=37..46, y=12..17)
    c.rect(37, 13, 45, 17, outline=cedar[0])
    c.hline(38, 41, 14, cedar[5])
    c.hline(42, 44, 14, cedar[4])
    c.hline(38, 41, 15, cedar[3])
    c.hline(42, 44, 15, cedar[2])
    c.hline(38, 44, 16, cedar[1])
    # Turned right grip pommel (x=45..46)
    c.set(45, 12, cedar[0])
    c.set(45, 13, cedar[5])
    c.set(45, 14, cedar[4])
    c.set(45, 15, cedar[3])
    c.set(45, 16, cedar[1])
    c.set(45, 17, cedar[0])
    c.vline(46, 13, 16, cedar[0])
    # Iron mounting collar at x=37
    c.set(37, 13, steel[0])
    c.set(37, 14, steel[4])
    c.set(37, 15, steel[2])
    c.set(37, 16, steel[1])
    c.set(37, 17, steel[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shell-divers-sled", (48, 32), draw_shell_divers_sled),
        ("fa-ferry-paddle-seat", (32, 32), draw_ferry_paddle_seat),
        ("fa-galley-pot-carrier", (48, 32), draw_galley_pot_carrier),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()