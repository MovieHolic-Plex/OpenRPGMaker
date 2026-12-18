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
    for ramp in PAL.values()
    for c in ramp
}


class SpriteCanvas:
    def __init__(self, w=48, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, col)

    def line(self, x1, y1, x2, y2, col):
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, col)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


def validate_sprite(img, sprite_id, expected_size=(48, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_date_drying_tray():
    c = SpriteCanvas(48, 32)
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    soil = PAL["soil"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    c.hline(3, 6, 17, soil[1])
    c.hline(3, 5, 16, soil[0])
    c.hline(41, 44, 17, soil[1])
    c.hline(42, 44, 16, soil[0])

    c.hline(7, 40, 28, soil[1])
    c.hline(5, 42, 29, soil[1])
    c.hline(6, 11, 30, soil[1])
    c.hline(36, 41, 30, soil[1])
    c.hline(10, 37, 29, soil[0])
    c.hline(6, 10, 29, soil[0])
    c.hline(37, 41, 29, soil[0])

    # 2. Four stubby wooden legs (back two + front two in 3/4 view)
    # Back-left stubby leg
    for y in range(10, 17):
        c.set(2, y, wood[0])
        c.set(3, y, wood[4] if y > 11 else wood[2])
        c.set(4, y, wood[3] if y > 11 else wood[1])
        c.set(5, y, wood[0])
    c.hline(3, 4, 16, wood[0])

    # Back-right stubby leg
    for y in range(10, 17):
        c.set(42, y, wood[0])
        c.set(43, y, wood[3] if y > 11 else wood[1])
        c.set(44, y, wood[1])
        c.set(45, y, wood[0])
    c.hline(43, 44, 16, wood[0])

    # Front-left stubby leg
    for y in range(23, 29):
        c.set(6, y, wood[0])
        c.set(10, y, wood[0])
        if y == 24:
            c.hline(7, 9, y, wood[1])
        else:
            c.set(7, y, wood[5] if y < 28 else wood[4])
            c.set(8, y, wood[4] if y < 28 else wood[3])
            c.set(9, y, wood[2])
    c.hline(7, 9, 29, wood[0])

    # Front-right stubby leg
    for y in range(23, 29):
        c.set(37, y, wood[0])
        c.set(41, y, wood[0])
        if y == 24:
            c.hline(38, 40, y, wood[1])
        else:
            c.set(38, y, wood[4] if y < 28 else wood[3])
            c.set(39, y, wood[3] if y < 28 else wood[2])
            c.set(40, y, wood[1])
    c.hline(38, 40, 29, wood[0])

    # 3. Broad reed tray top plane (y=4..16, tapering gently in 3/4 perspective)
    def row_bounds(y):
        if y <= 5:
            return 6, 41
        if y <= 8:
            return 5, 42
        if y <= 12:
            return 4, 43
        return 3, 44

    # Back outline
    c.hline(7, 40, 4, straw[0])
    c.set(6, 5, straw[0])
    c.set(41, 5, straw[0])

    # Back braided rim (y=5..6)
    for x in range(7, 41):
        right_dim = 1 if x > 32 else 0
        m = x % 3
        if m == 0:
            col_top = straw[5 - right_dim]
            col_in = straw[3 - right_dim]
        elif m == 1:
            col_top = straw[4 - right_dim]
            col_in = straw[2 - right_dim]
        else:
            col_top = straw[3 - right_dim]
            col_in = straw[1]
        c.set(x, 5, col_top)
        c.set(x, 6, col_in)

    # Woven reed interior bed + side braided rims (y=6..16)
    for y in range(6, 17):
        xl, xr = row_bounds(y)
        # Left braided side rim
        c.set(xl, y, straw[0])
        c.set(xl + 1, y, straw[5] if (y % 2 == 0) else straw[4])
        c.set(xl + 2, y, straw[3] if (y % 2 == 0) else straw[2])

        # Right braided side rim (shaded)
        c.set(xr, y, straw[0])
        c.set(xr - 1, y, straw[3] if (y % 2 == 0) else straw[2])
        c.set(xr - 2, y, straw[4] if (y % 2 == 1) else straw[3])

        if y >= 7:
            for x in range(xl + 3, xr - 2):
                # Woven reed slats with vertical binding warps
                right_bias = 1 if x > 33 else 0
                base_idx = 4 - (y % 2) - right_bias
                col = straw[max(2, base_idx)]
                if (x + (y % 2) * 3) % 6 == 0:
                    col = straw[5 - right_bias] if (y % 2 == 0) else cedar[3]
                elif (x + (y % 2) * 3) % 6 == 1:
                    col = straw[2]
                # Recessed rim drop-shadow along top & left inner edges
                if y == 7 or x == xl + 3:
                    col = straw[1] if ((x + y) % 3 == 0) else straw[2]
                c.set(x, y, col)

    # 4. Thick braided rim along the front (y=17..23, 7px tall herringbone plait)
    for y in range(17, 23):
        c.set(3, y, straw[0])
        c.set(44, y, straw[0])
    c.hline(4, 43, 23, straw[0])

    for x in range(4, 44):
        sh = 1 if x >= 33 else 0
        # Top crest of front braid (y=17)
        t_mod = x % 4
        if t_mod in (0, 1):
            c.set(x, 17, straw[5 - sh])
        elif t_mod == 2:
            c.set(x, 17, straw[4 - sh])
        else:
            c.set(x, 17, straw[3 - sh])

        # Upper diagonal braid strand (y=18..19)
        u1 = (x + 0) % 4
        row18 = [straw[5 - sh], straw[4 - sh], straw[3 - sh], straw[2]][u1]
        u2 = (x + 1) % 4
        row19 = [straw[4 - sh], straw[5 - sh], cedar[4 - sh], straw[1]][u2]

        # Center plait interlock (y=20)
        mid = (x + 2) % 4
        row20 = [straw[2], straw[4 - sh], cedar[3], straw[1]][mid]

        # Lower reverse diagonal braid strand (y=21..22)
        d1 = (47 - x) % 4
        row21 = [straw[4 - sh], straw[3 - sh], straw[2], straw[1]][d1]
        d2 = (46 - x) % 4
        row22 = [straw[2], straw[1], cedar[1], straw[0]][d2]

        c.set(x, 18, row18)
        c.set(x, 19, row19)
        c.set(x, 20, row20)
        c.set(x, 21, row21)
        c.set(x, 22, row22)

    # Vertical reed lashing bands cinching the front braided rim
    for bx in (8, 16, 24, 32, 39):
        sh = 1 if bx >= 32 else 0
        c.set(bx - 1, 18, straw[2])
        c.set(bx - 1, 20, straw[1])
        c.set(bx - 1, 22, straw[0])
        c.set(bx, 17, straw[5 - sh])
        c.set(bx, 18, cedar[5 - sh])
        c.set(bx, 19, cedar[5 - sh])
        c.set(bx, 20, cedar[4 - sh])
        c.set(bx, 21, cedar[3])
        c.set(bx, 22, cedar[1])
        c.set(bx, 23, cedar[0])
        c.set(bx + 1, 17, cedar[4 - sh])
        c.set(bx + 1, 18, cedar[3])
        c.set(bx + 1, 19, cedar[3])
        c.set(bx + 1, 20, cedar[2])
        c.set(bx + 1, 21, cedar[1])
        c.set(bx + 1, 22, straw[0])
        c.set(bx + 1, 23, cedar[0])
        if bx + 2 <= 43:
            c.set(bx + 2, 19, straw[1])
            c.set(bx + 2, 21, straw[0])

    # 5. Rust-red date clusters spread across the top reed mat
    def draw_date(dx, dy, wide=True, warm=False, bright=False):
        # Soft contact shadow on reed mat
        if c.get(dx + 1, dy + 2)[3] == 255 and dy + 2 <= 16:
            c.set(dx + 1, dy + 2, straw[1])
        if wide:
            hi = brick[6] if bright else (rooftile[4] if warm else brick[5])
            mid = rooftile[3] if warm else brick[4]
            c.set(dx, dy, hi)
            c.set(dx + 1, dy, mid)
            c.set(dx + 2, dy, brick[2])
            c.set(dx, dy + 1, brick[3])
            c.set(dx + 1, dy + 1, brick[2])
            c.set(dx + 2, dy + 1, brick[0])
        else:
            hi = brick[6] if bright else (rooftile[4] if warm else brick[5])
            c.set(dx, dy, hi)
            c.set(dx + 1, dy, brick[3])
            c.set(dx, dy + 1, brick[2])
            c.set(dx + 1, dy + 1, brick[0])

    # Golden date-palm cluster stalks
    stalks = [
        (8, 8, 14, 9),
        (10, 9, 13, 11),
        (10, 14, 16, 13),
        (23, 7, 24, 12),
        (21, 9, 27, 10),
        (36, 8, 30, 9),
        (37, 14, 30, 13),
    ]
    for x1, y1, x2, y2 in stalks:
        c.line(x1, y1, x2, y2, yellow[3])
        c.set(x1, y1, orange[4])

    # 5 distinct rust-red date clusters + a few loose dates
    dates = [
        # Cluster 1 (top-left)
        (9, 7, True, False, True),
        (12, 7, False, True, False),
        (10, 9, True, False, False),
        (14, 8, True, True, False),
        (13, 10, False, False, False),
        # Cluster 2 (bottom-left)
        (8, 13, True, False, True),
        (11, 12, True, True, False),
        (14, 12, False, False, False),
        (10, 14, True, False, False),
        (13, 14, True, False, True),
        (16, 14, False, True, False),
        # Cluster 3 (center)
        (20, 8, True, False, True),
        (24, 8, True, True, False),
        (19, 10, False, False, False),
        (22, 10, True, False, True),
        (25, 10, True, False, False),
        (21, 12, True, True, False),
        (24, 12, False, False, False),
        # Cluster 4 (top-right)
        (30, 7, True, False, False),
        (33, 7, False, True, False),
        (29, 9, False, False, True),
        (31, 9, True, False, False),
        (34, 9, True, True, False),
        # Cluster 5 (bottom-right)
        (28, 13, True, False, False),
        (31, 12, True, False, True),
        (34, 12, True, True, False),
        (30, 14, True, False, False),
        (33, 14, True, False, False),
        (36, 14, False, True, False),
        # Scattered single dates showing drying spread
        (17, 9, False, False, False),
        (18, 14, False, True, False),
        (27, 14, False, False, False),
        (38, 11, False, False, False),
    ]
    for dx, dy, wide, warm, bright in dates:
        draw_date(dx, dy, wide=wide, warm=warm, bright=bright)

    return c.img


def draw_wicker_basket(c, x0, y0, is_near=True):
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]

    # Basket dimensions: 22px wide (x0..x0+21), 25px tall (y0..y0+24)
    # 1. Deep front woven wicker body (y0+7 .. y0+24)
    for dy in range(7, 25):
        y = y0 + dy
        if dy <= 20:
            xl, xr = x0 + 1, x0 + 20
        elif dy <= 22:
            xl, xr = x0 + 2, x0 + 19
        elif dy == 23:
            xl, xr = x0 + 3, x0 + 18
        else:
            xl, xr = x0 + 5, x0 + 16

        if dy == 24:
            c.hline(xl, xr, y, wood[0])
            continue

        c.set(xl, y, wood[0] if not is_near else cedar[0])
        c.set(xr, y, wood[0])

        for x in range(xl + 1, xr):
            lx = x - x0
            # Cylindrical top-left lighting across basket front
            if lx <= 5:
                zone = 2
            elif lx <= 13:
                zone = 1
            else:
                zone = 0
            # Far basket gets cast shadow on its left edge from adjacent near basket
            if not is_near and lx <= 4:
                zone = 0

            # Braided foot ring near bottom
            if dy in (22, 23):
                twist = (lx + dy) % 3
                if dy == 23:
                    col = cedar[1 + min(1, zone)] if twist != 0 else wood[1]
                else:
                    col = straw[2 + zone] if twist == 0 else cedar[2 + zone]
                c.set(x, y, col)
                continue

            # Decorative mid-belly twisted rib band
            if dy in (15, 16):
                twist = (lx + (dy - 15)) % 3
                if dy == 15:
                    col = straw[3 + min(2, zone)] if twist != 2 else cedar[2 + zone]
                else:
                    col = cedar[2 + zone] if twist == 0 else wood[2 + min(1, zone)]
                c.set(x, y, col)
                continue

            # Overhang shadow right beneath rolled upper rim
            if dy == 9:
                c.set(x, y, wood[1] if zone > 0 else wood[0])
                continue

            # Checkerboard over-under wicker basket weave
            cell_x = (lx + ((dy // 2) % 2) * 2) % 4
            row_sub = dy % 2
            if cell_x in (0, 1):
                # Horizontal wicker reed bundle
                if row_sub == 0:
                    col = straw[2 + zone] if (lx % 2 == 0 and zone == 2) else cedar[3 + zone]
                else:
                    col = cedar[2 + zone]
            elif cell_x == 2:
                # Vertical wicker stake rib
                col = straw[3 + min(2, zone)] if row_sub == 0 else cedar[3 + zone]
            else:
                # Shadow crevice beside stake
                col = cedar[1 + zone] if zone > 0 else wood[1]

            c.set(x, y, col)

    # 2. Top 3/4 open mouth & thick braided wicker rim (y0 .. y0+8)
    rim_spans = {
        0: (4, 17),
        1: (2, 19),
        2: (1, 20),
        3: (0, 21),
        4: (0, 21),
        5: (0, 21),
        6: (1, 20),
        7: (2, 19),
        8: (4, 17),
    }
    cavity_spans = {
        2: (5, 16),
        3: (3, 18),
        4: (3, 18),
        5: (3, 18),
        6: (5, 16),
    }

    for dy, (rxl, rxr) in rim_spans.items():
        y = y0 + dy
        for lx in range(rxl, rxr + 1):
            x = x0 + lx
            # Outer boundary of rolled rim
            is_outer = (
                dy == 0
                or dy == 8
                or lx == rxl
                or lx == rxr
                or (dy == 1 and lx in (2, 3, 18, 19))
                or (dy == 7 and lx in (2, 3, 18, 19))
            )
            in_cavity = dy in cavity_spans and cavity_spans[dy][0] <= lx <= cavity_spans[dy][1]

            if in_cavity:
                # Deep dark open interior showing shaded woven inner back wall
                cxl, cxr = cavity_spans[dy]
                if dy == 2:
                    # Inner shadow just under back rim lip
                    col = wood[0] if lx < 10 else wood[1]
                elif dy == 3:
                    # Inner curved back wall (left side in shadow, right side catches faint top-left light)
                    if lx <= cxl + 3:
                        col = darkwood[1]
                    elif lx >= cxr - 2:
                        col = wood[1]
                    else:
                        col = wood[2] if (lx % 2 == 0) else wood[1]
                elif dy == 4:
                    if lx <= cxl + 4:
                        col = darkwood[0]
                    else:
                        col = wood[1] if (lx % 3 == 0) else wood[0]
                else:
                    # Deep bottom abyss of open pannier
                    col = darkwood[0] if lx < 13 else darkwood[1]
                c.set(x, y, col)
            elif is_outer:
                c.set(x, y, cedar[0] if dy < 8 else wood[0])
            else:
                # Thick rolled braided wicker rim with diagonal wrap texture
                braid = (lx + dy) % 3
                if dy <= 2:
                    # Back rim top
                    if lx < 14:
                        col = straw[5] if braid == 0 else straw[4]
                    else:
                        col = straw[4] if braid == 0 else cedar[4]
                elif dy >= 6:
                    # Front rolled rim (bright top-left highlight, shaded right)
                    if lx < 12:
                        col = straw[5] if (dy == 6 and braid != 2) else (straw[4] if braid == 0 else cedar[4])
                    elif lx < 17:
                        col = straw[4] if (dy == 6 and braid == 0) else cedar[3]
                    else:
                        col = cedar[2] if braid == 0 else cedar[1]
                else:
                    # Left and right side rims
                    if lx < 5:
                        col = straw[5] if braid == 0 else straw[4]
                    else:
                        col = cedar[3] if braid == 0 else cedar[2]
                c.set(x, y, col)


def draw_caravan_panniers():
    c = SpriteCanvas(48, 32)
    soil = PAL["soil"]
    earth = PAL["earth"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]

    # 1. Ground contact shadows on the sand (opaque dark ramp shades)
    # Far (right) pannier shadow
    c.hline(25, 44, 25, soil[1])
    c.hline(24, 45, 26, soil[1])
    c.hline(27, 43, 27, soil[1])
    c.hline(27, 42, 26, soil[0])
    c.set(44, 25, earth[0])
    c.set(45, 26, earth[0])

    # Near (left) pannier shadow
    c.hline(4, 24, 28, soil[1])
    c.hline(3, 25, 29, soil[1])
    c.hline(6, 22, 30, soil[1])
    c.hline(6, 22, 29, soil[0])
    c.set(3, 28, earth[0])
    c.set(24, 29, earth[0])
    # Shadow bridge between the two baskets
    c.rect(22, 26, 26, 28, soil[0])

    # 2. Far (right) deep open wicker pannier (x=24..45, y=2..26)
    draw_wicker_basket(c, 24, 2, is_near=False)

    # 3. Near (left) deep open wicker pannier (x=3..24, y=5..29)
    draw_wicker_basket(c, 3, 5, is_near=True)

    # 4. Broad indigo saddle strap joining across their rims & buckling down near basket
    # 4a. Anchor tab looped over Far basket's front-left rim (x=25..30, y=7..13)
    for y in range(7, 14):
        c.set(25, y, navy[0])
        c.set(30, y, navy[0])
        c.set(31, y, wood[0])  # cast shadow on far wicker wall
        for x in range(26, 30):
            if y == 7:
                col = navy[0]
            elif y in (8, 9):
                col = navy[5] if x == 26 else (blue[4] if y == 8 else navy[4])
            elif y == 10:
                col = navy[3] if x < 29 else navy[2]
            elif y in (11, 12):
                col = navy[2] if (x + y) % 2 == 0 else navy[3]
            else:
                col = navy[0]
            c.set(x, y, col)
    # Brass rivets securing strap anchor on far pannier
    c.set(27, 11, yellow[4])
    c.set(29, 11, yellow[3])

    # 4b. Broad indigo saddle yoke bridging across both rims (x=13..26, y=8..14)
    # Smoothly sweeps from far rim (x=25, y=8..12) across rim junction onto near rim (x=11..16, y=11..14)
    for x in range(11, 27):
        if x >= 22:
            yt = 8
            yb = 12
        elif x >= 18:
            yt = 9
            yb = 13
        elif x >= 14:
            yt = 10
            yb = 14
        else:
            yt = 11
            yb = 14

        c.set(x, yt, navy[0])
        c.set(x, yb, navy[0])
        if yb + 1 <= 15 and x >= 17:
            c.set(x, yb + 1, wood[0])
        for y in range(yt + 1, yb):
            if y == yt + 1:
                col = blue[4] if x < 20 else navy[5]
            elif y == yb - 1:
                col = navy[2] if x < 21 else navy[1]
            else:
                col = navy[4] if (x % 2 == 0) else navy[3]
            c.set(x, y, col)

    # 4c. Vertical billet strap dropping down the front of the near basket (x=11..16, y=13..27)
    for y in range(13, 27):
        c.set(11, y, navy[0])
        c.set(16, y, navy[0])
        c.set(17, y, wood[0])  # crisp 1px drop shadow onto near wicker face
        if y == 13:
            # Bright top-left crest where strap bends over the front rim
            c.set(12, y, navy[5])
            c.set(13, y, blue[4])
            c.set(14, y, navy[5])
            c.set(15, y, navy[4])
        else:
            c.set(12, y, blue[3] if (y % 2 == 0) else navy[4])
            c.set(13, y, navy[3] if (y % 2 == 1) else navy[4])
            c.set(14, y, navy[3] if (y % 2 == 0) else navy[2])
            c.set(15, y, navy[1] if y > 18 else navy[2])

    # Tapered pointed strap tail at bottom (y=27..28)
    c.set(12, 27, navy[0])
    c.set(13, 27, navy[3])
    c.set(14, 27, navy[2])
    c.set(15, 27, navy[0])
    c.set(16, 27, wood[0])
    c.hline(13, 14, 28, navy[0])
    c.set(15, 28, wood[0])

    # Punched eyelet holes along strap tail
    c.set(13, 24, navy[0])
    c.set(13, 25, navy[4])
    c.set(13, 26, navy[0])

    # 4d. Gleaming brass buckle on the near basket (x=10..17, y=18..22)
    # Buckle cast shadow below frame
    c.hline(11, 17, 23, wood[0])
    c.hline(12, 15, 23, navy[1])
    for y in range(18, 23):
        c.set(18, y, wood[0])

    # Buckle frame
    c.hline(11, 16, 18, yellow[4])
    c.set(11, 18, yellow[5])
    c.set(12, 18, yellow[5])
    c.set(10, 18, yellow[0])
    c.set(17, 18, yellow[0])

    for y in range(19, 22):
        c.set(10, y, yellow[0])
        c.set(11, y, yellow[5] if y == 19 else yellow[4])
        c.set(16, y, yellow[3] if y == 19 else yellow[2])
        c.set(17, y, yellow[0])

    c.set(10, 22, yellow[0])
    c.hline(11, 16, 22, yellow[0])
    c.hline(11, 15, 21, yellow[3])
    c.set(16, 21, yellow[1])
    c.set(17, 22, yellow[0])

    # Recessed indigo strap inside buckle + brass center prong
    c.rect(12, 19, 15, 20, navy[1])
    c.set(12, 19, navy[2])
    c.set(13, 19, yellow[5])
    c.set(14, 19, yellow[3])
    c.set(13, 20, yellow[4])

    return c.img


def draw_carpet_cylinder_body(c, cx, cy_front, rx_front, ry_front, cy_back, rx_back, ry_back, ramp, accent1, accent2):
    wood = PAL["wood"]
    cream = PAL["cream"]

    y_min = int(math.floor(cy_back - ry_back))
    y_max = int(math.ceil(cy_front))

    for y in range(y_min, y_max + 1):
        # Interpolate cylinder cross-section from back cap to front spiral face
        best_xl, best_xr = 999, -999
        steps = 24
        for s in range(steps + 1):
            t = s / steps
            cy = cy_back + (cy_front - cy_back) * t
            rx = rx_back + (rx_front - rx_back) * t
            ry = ry_back + (ry_front - ry_back) * t
            dy = (y - cy) / ry
            if abs(dy) <= 1.0:
                span = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
                xl = int(math.floor(cx - span))
                xr = int(math.ceil(cx + span))
                if xl < best_xl:
                    best_xl = xl
                if xr > best_xr:
                    best_xr = xr

        if best_xl > best_xr:
            continue

        for x in range(best_xl, best_xr + 1):
            is_edge = (x == best_xl or x == best_xr or y == y_min)
            if is_edge:
                c.set(x, y, ramp[0])
                continue

            u = (x - cx) / max(1.0, (best_xr - best_xl) * 0.5)
            # Top-left cylindrical lighting across u in [-1, 1]
            if u < -0.55:
                shade_idx = 3
            elif u < 0.05:
                shade_idx = 5 if y < cy_back + 3 else 4
            elif u < 0.45:
                shade_idx = 3
            elif u < 0.78:
                shade_idx = 2
            else:
                shade_idx = 1

            col = ramp[shade_idx]

            # Curved cross-sectional depth coordinate along cylinder length
            arch = int(round(1.6 * (1.0 - u * u)))
            yw = y + arch

            # Woven ornamental rug bands & motifs on top cylindrical surface
            cy_mid = int(round((cy_back + cy_front) * 0.5))
            if yw == cy_mid - 2:
                col = cream[5] if u < 0.3 else cream[3]
            elif yw == cy_mid - 1:
                if abs(int(round(x - cx))) % 4 in (0, 1):
                    col = accent1[4] if u < 0.3 else accent1[2]
                else:
                    col = accent2[3] if u < 0.3 else accent2[1]
            elif yw == cy_mid + 1:
                # Snug leather/twine tie-cord cinching the rolled carpet
                if u < -0.2:
                    col = wood[4]
                elif u < 0.35:
                    col = wood[3]
                elif u < 0.7:
                    col = wood[2]
                else:
                    col = wood[1]
            elif yw == cy_mid + 2:
                col = ramp[max(0, shade_idx - 1)]

            c.set(x, y, col)


def draw_carpet_spiral_face(c, cx, cy, rx, ry, ramp, clockwise=True, bottom_fringe=True, flap_side=None):
    cream = PAL["cream"]

    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))

    # 1. Base wool pile disk + dark outer rim
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if r > 1.0:
                continue
            if r >= 0.89:
                c.set(x, y, ramp[0])
            else:
                # Top-left directional shading across front face
                light = -0.65 * nx - 0.75 * ny
                if light > 0.32:
                    col = ramp[4]
                elif light > -0.12:
                    col = ramp[3]
                elif light > -0.52:
                    col = ramp[2]
                else:
                    col = ramp[1]
                c.set(x, y, col)

    # 2. Continuous crisp Archimedean spiral (cream warp backing + dark inner layer crease)
    turns = 1.85
    theta_max = turns * 2.0 * math.pi
    rx_sp = rx - 1.4
    ry_sp = ry - 1.1

    cream_pts = set()
    crease_pts = []

    steps = 320
    for i in range(18, steps + 1):
        theta = (i / steps) * theta_max
        ang = theta if clockwise else (math.pi - theta)
        frac = theta / theta_max
        sx = cx + (rx_sp * frac) * math.cos(ang)
        sy = cy + (ry_sp * frac) * math.sin(ang)
        px, py = int(round(sx)), int(round(sy))
        cream_pts.add((px, py))

        # Radially inward 1px dark shadow crease between rolled carpet layers
        ix = cx + max(0.0, rx_sp * frac - 1.05) * math.cos(ang)
        iy = cy + max(0.0, ry_sp * frac - 0.95) * math.sin(ang)
        crease_pts.append((int(round(ix)), int(round(iy))))

    for ix, iy in crease_pts:
        if (ix, iy) not in cream_pts:
            c.set(ix, iy, ramp[0])

    for px, py in cream_pts:
        nx = (px - cx) / rx
        ny = (py - cy) / ry
        light = -0.65 * nx - 0.75 * ny
        if light > 0.25:
            ccol = cream[6]
        elif light > -0.2:
            ccol = cream[5]
        elif light > -0.55:
            ccol = cream[4]
        else:
            ccol = cream[3]
        c.set(px, py, ccol)

    # Center spiral core knot
    cx_i, cy_i = int(round(cx)), int(round(cy))
    c.set(cx_i, cy_i, ramp[0])
    c.set(cx_i + (1 if clockwise else -1), cy_i, ramp[0])
    c.set(cx_i, cy_i - 1, cream[5])

    # 3. Forward-facing cream fringe tufts ringing the spiral perimeter
    fringe_steps = 26
    for k in range(fringe_steps):
        ang = (k / fringe_steps) * 2.0 * math.pi
        fx = int(round(cx + (rx - 0.3) * math.cos(ang)))
        fy = int(round(cy + (ry - 0.3) * math.sin(ang)))
        if k % 2 == 0:
            light = -0.65 * math.cos(ang) - 0.75 * math.sin(ang)
            if light > 0.2:
                fcol = cream[6]
            elif light > -0.25:
                fcol = cream[5]
            else:
                fcol = cream[3]
            c.set(fx, fy, fcol)
            # Subtle dark cream outline only if outer edge touches transparent canvas
            ox = int(round(cx + (rx + 0.65) * math.cos(ang)))
            oy = int(round(cy + (ry + 0.65) * math.sin(ang)))
            if (ox, oy) != (fx, fy) and c.get(ox, oy)[3] == 0:
                c.set(ox, oy, cream[1] if light > 0 else cream[0])

    # 4. Hanging cream fringe tassels along bottom edge
    if bottom_fringe:
        by = int(round(cy + ry))
        bx1 = int(round(cx - rx + 3))
        bx2 = int(round(cx + rx - 3))
        for x in range(bx1, bx2 + 1):
            if (x - bx1) % 2 == 0:
                tcol = cream[5] if x < cx else cream[4]
                bcol = cream[3] if x < cx else cream[2]
                c.set(x, by - 1, tcol)
                c.set(x, by, bcol)
                c.set(x, by + 1, cream[1])
            else:
                c.set(x, by, cream[1])

    # 5. Outer loose carpet flap edged with cream fringe comb
    if flap_side == "left":
        fx = int(round(cx - rx))
        fy = int(round(cy))
        for dy in range(-1, 4):
            c.set(fx, fy + dy, ramp[3] if dy < 1 else ramp[2])
            c.set(fx - 1, fy + dy, cream[5] if (dy % 2 == 0) else cream[3])
            c.set(fx - 2, fy + dy, cream[1] if (dy % 2 == 0) else cream[0])
        c.set(fx, fy + 4, ramp[0])
        c.set(fx - 1, fy + 4, cream[0])
    elif flap_side == "right":
        fx = int(round(cx + rx))
        fy = int(round(cy))
        for dy in range(-1, 4):
            c.set(fx, fy + dy, ramp[2] if dy < 1 else ramp[1])
            c.set(fx + 1, fy + dy, cream[4] if (dy % 2 == 0) else cream[2])
            c.set(fx + 2, fy + dy, cream[0])
        c.set(fx, fy + 4, ramp[0])
        c.set(fx + 1, fy + 4, cream[0])
    elif flap_side == "top_tuck":
        fx = int(round(cx - rx + 1))
        fy = int(round(cy + ry - 2))
        for dx in range(0, 5):
            if dx % 2 == 0:
                c.set(fx + dx, fy + 1, cream[5])
                c.set(fx + dx, fy + 2, cream[2])
            else:
                c.set(fx + dx, fy + 1, cream[1])


def draw_carpet_roll_pyramid():
    c = SpriteCanvas(48, 32)
    teal = PAL["teal"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    red = PAL["red"]
    maple = PAL["maple"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground contact shadow beneath the low triangular carpet stack
    c.hline(5, 42, 28, soil[1])
    c.hline(3, 44, 29, soil[1])
    c.hline(6, 41, 30, soil[1])
    c.hline(7, 22, 29, soil[0])
    c.hline(25, 40, 29, soil[0])
    c.rect(21, 28, 26, 30, ink[0])

    # 2. Receding 3/4 cylindrical bodies of the two bottom rolls (Ochre left, Crimson right)
    draw_carpet_cylinder_body(
        c,
        cx=14.0,
        cy_front=22.5,
        rx_front=9.5,
        ry_front=6.5,
        cy_back=13.5,
        rx_back=8.5,
        ry_back=4.8,
        ramp=yellow,
        accent1=red,
        accent2=orange,
    )
    draw_carpet_cylinder_body(
        c,
        cx=33.5,
        cy_front=22.5,
        rx_front=9.5,
        ry_front=6.5,
        cy_back=13.5,
        rx_back=8.5,
        ry_back=4.8,
        ramp=maple,
        accent1=yellow,
        accent2=red,
    )

    # Shadow cast by top turquoise roll onto inner shoulders of ochre & crimson cylinders
    for y in range(10, 19):
        for x in range(13, 24):
            if c.get(x, y)[3] == 255:
                c.set(x, y, yellow[0] if x >= 16 else yellow[1])
        for x in range(24, 35):
            if c.get(x, y)[3] == 255:
                c.set(x, y, maple[0] if x <= 31 else maple[1])

    # 3. Forward-facing ochre & crimson spirals fringed in cream
    draw_carpet_spiral_face(
        c,
        cx=14.0,
        cy=22.5,
        rx=9.5,
        ry=6.5,
        ramp=yellow,
        clockwise=True,
        bottom_fringe=True,
        flap_side="left",
    )
    draw_carpet_spiral_face(
        c,
        cx=33.5,
        cy=22.5,
        rx=9.5,
        ry=6.5,
        ramp=red,
        clockwise=False,
        bottom_fringe=True,
        flap_side="right",
    )

    # Central contact crease where the two bottom rolls press together
    for y in range(18, 29):
        if c.get(23, y)[3] == 255 and c.get(24, y)[3] == 255:
            c.set(23, y, yellow[0])
            c.set(24, y, maple[0])

    # Contact shadow ring right underneath where the top turquoise roll rests on the lower two
    for y in range(15, 22):
        for x in range(13, 35):
            nx = (x - 23.75) / 10.3
            ny = (y - 14.3) / 7.3
            if math.hypot(nx, ny) <= 1.05 and c.get(x, y)[3] == 255:
                c.set(x, y, yellow[0] if x <= 23 else maple[0])

    # 4. Top Turquoise roll: prominent 3/4 receding cylindrical body (y=2..14) + front spiral
    draw_carpet_cylinder_body(
        c,
        cx=23.75,
        cy_front=14.0,
        rx_front=9.5,
        ry_front=6.3,
        cy_back=6.2,
        rx_back=8.4,
        ry_back=4.2,
        ramp=teal,
        accent1=yellow,
        accent2=red,
    )

    draw_carpet_spiral_face(
        c,
        cx=23.75,
        cy=14.0,
        rx=9.5,
        ry=6.3,
        ramp=teal,
        clockwise=True,
        bottom_fringe=False,
        flap_side="top_tuck",
    )

    return c.img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-date-drying-tray", draw_date_drying_tray()),
        ("fa-caravan-panniers", draw_caravan_panniers()),
        ("fa-carpet-roll-pyramid", draw_carpet_roll_pyramid()),
    ]

    for sprite_id, img in sprites:
        validate_sprite(img, sprite_id, expected_size=(48, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()