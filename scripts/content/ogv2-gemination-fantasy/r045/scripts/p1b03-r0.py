import math
import os
import sys
from PIL import Image

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


class PixelCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, rgb):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, rgb)

    def vline(self, x, y1, y2, rgb):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, rgb)

    def rect(self, x1, y1, x2, y2, rgb):
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, rgb)


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_glass_stopper_bin():
    """
    fa-glass-stopper-bin: 32x32 px.
    Three oversized glass stoppers stand in a shallow sloped pine bin,
    their ball, wedge and mushroom tops rising above a cutaway front.
    """
    c = PixelCanvas(32, 32)
    pine = PAL["cedar"]
    gls = PAL["glass"]
    frost = PAL["coolwhite"]
    wht = PAL["white"]
    shd = PAL["asphalt"]

    # Soft opaque contact shadow under the pine bin
    c.hline(4, 28, 29, shd[1])
    c.hline(3, 29, 28, shd[1])
    c.hline(5, 27, 29, shd[0])
    c.set(29, 27, shd[1])

    # 1. Pine bin back board & interior bed (3/4 top-down open sloped tray)
    # Back rim sits at y=10..11, interior runs y=12..22
    c.hline(3, 28, 10, pine[0])
    c.hline(3, 28, 11, pine[5])
    for x in range(4, 15):
        c.set(x, 11, pine[6])
    c.set(2, 11, pine[0])
    c.set(29, 11, pine[0])

    # Interior back board and sloped pine bed
    for y in range(12, 23):
        for x in range(4, 28):
            if y <= 14:
                col = pine[3] if x < 18 else pine[2]
            elif y <= 17:
                col = pine[2] if x < 20 else pine[1]
            else:
                # Sloped inner floor catching subtle top-left bounce near cutaway
                col = pine[3] if (y >= 20 and x < 19) else pine[2]
            c.set(x, y, col)

    # Interior shadow line right under back rim & right wall
    c.hline(4, 27, 12, pine[2])
    c.vline(27, 12, 21, pine[1])

    # Two interior pine slot dividers at x=10..11 and x=20..21
    for dx in (10, 20):
        for y in range(12, 22):
            # Sloped divider top edge (y=12..14 high, dropping forward)
            c.set(dx, y, pine[4] if y < 18 else pine[5])
            c.set(dx + 1, y, pine[1])
        c.set(dx, 12, pine[5])

    # Dark recessed socket holes in the 3 slots where tapered plugs rest
    for sx1, sx2 in ((5, 8), (13, 17), (23, 26)):
        c.hline(sx1, sx2, 20, pine[0])
        c.hline(sx1, sx2, 21, pine[1])

    # 2. Sloped left & right side walls of the pine bin
    # Left wall (x=2..3) slopes downward from y=11 at back to y=18 at front wing
    left_slope_top = {11: 5, 12: 6, 13: 6, 14: 6, 15: 5, 16: 6, 17: 5, 18: 6}
    for y in range(11, 28):
        c.set(2, y, pine[0])
        if y <= 18:
            c.set(3, y, pine[left_slope_top[y]])
            # Inner bevel step showing downward forward slope
            if y in (13, 15, 17):
                c.set(4, y, pine[5])
                c.set(4, y + 1, pine[2])
        else:
            c.set(3, y, pine[5] if y < 26 else pine[3])

    # Right wall (x=28..29) slopes downward from y=11 to y=18
    for y in range(11, 28):
        c.set(29, y, pine[0])
        if y <= 18:
            c.set(28, y, pine[4] if y % 2 == 0 else pine[3])
            if y in (13, 15, 17):
                c.set(27, y, pine[3])
                c.set(27, y + 1, pine[1])
        else:
            c.set(28, y, pine[2] if y < 26 else pine[1])

    # 3. Three oversized glass stoppers (drawn before the cutaway front plank overlaps their bases)

    # --- STOPPER 1 (LEFT, center x=6.5): Oversized BALL top ---
    # Frosted ground-glass tapered plug (y=15..20, x=5..8)
    for y in range(15, 21):
        x1 = 5 if y < 19 else 6
        x2 = 8 if y < 19 else 7
        c.set(x1 - 1 if y < 18 else x1, y, gls[0])
        for x in range(x1, x2 + 1):
            if x == x1:
                c.set(x, y, frost[4] if (x + y) % 2 == 0 else gls[5])
            elif x == x2:
                c.set(x, y, gls[2])
            else:
                c.set(x, y, frost[3] if (x + y) % 2 == 0 else gls[4])
        c.set(x2, y, gls[1])
    # Collar flange (y=13..14, x=4..9)
    c.hline(4, 9, 13, gls[0])
    c.set(5, 13, gls[6])
    c.set(6, 13, gls[5])
    c.set(7, 13, gls[4])
    c.set(8, 13, gls[2])
    c.hline(4, 9, 14, gls[0])
    c.set(5, 14, gls[4])
    c.set(6, 14, gls[3])
    c.set(7, 14, gls[2])
    c.set(8, 14, gls[1])
    # Pinched neck (y=12, x=5..8)
    c.set(5, 12, gls[0])
    c.set(6, 12, gls[5])
    c.set(7, 12, gls[3])
    c.set(8, 12, gls[0])

    # Ball top sphere (x=3..10, y=4..11, 8x8 circle)
    ball_rows = {
        4: (5, 8),
        5: (4, 9),
        6: (3, 10),
        7: (3, 10),
        8: (3, 10),
        9: (3, 10),
        10: (4, 9),
        11: (5, 8),
    }
    for y, (bx1, bx2) in ball_rows.items():
        for x in range(bx1, bx2 + 1):
            is_edge = (
                x == bx1
                or x == bx2
                or y in (4, 11)
                or (y == 5 and x in (4, 9))
                or (y == 10 and x in (4, 9))
            )
            if is_edge:
                c.set(x, y, gls[0])
            else:
                # Distance from top-left highlight center (5.5, 6.2)
                d = math.hypot(x - 5.4, y - 6.1)
                if d < 1.2:
                    c.set(x, y, wht[6])
                elif d < 2.1:
                    c.set(x, y, gls[6])
                elif d < 3.1:
                    c.set(x, y, gls[5])
                elif d < 4.0:
                    c.set(x, y, gls[4])
                else:
                    c.set(x, y, gls[2])
    # Refracted caustic bounce light at bottom-right inside sphere
    c.set(8, 9, gls[5])
    c.set(7, 10, gls[4])
    c.set(8, 8, gls[3])
    c.set(9, 8, gls[1])

    # --- STOPPER 2 (CENTER, center x=15): Oversized WEDGE top ---
    # Frosted ground-glass tapered plug (y=14..21, x=13..17 -> 14..16), exposed by cutaway
    for y in range(14, 22):
        wx1 = 13 if y < 19 else 14
        wx2 = 17 if y < 19 else 16
        c.set(wx1, y, gls[0])
        c.set(wx2, y, gls[0])
        for x in range(wx1 + 1, wx2):
            if x == wx1 + 1:
                c.set(x, y, frost[5] if y % 2 == 0 else gls[6])
            elif x == wx2 - 1 and wx2 - wx1 >= 4:
                c.set(x, y, gls[3])
            else:
                c.set(x, y, frost[3] if (x + y) % 2 == 0 else gls[4])
    # Collar disk (y=12..13, x=12..18)
    c.hline(12, 18, 12, gls[0])
    c.set(13, 12, gls[6])
    c.set(14, 12, gls[5])
    c.set(15, 12, gls[4])
    c.set(16, 12, gls[3])
    c.set(17, 12, gls[2])
    c.hline(12, 18, 13, gls[0])
    c.set(13, 13, gls[4])
    c.set(14, 13, gls[3])
    c.set(15, 13, gls[2])
    c.set(16, 13, gls[2])
    c.set(17, 13, gls[1])
    # Neck (y=11, x=13..17)
    c.hline(13, 17, 11, gls[0])
    c.set(14, 11, gls[5])
    c.set(15, 11, gls[4])
    c.set(16, 11, gls[2])

    # Flared trapezoidal wedge paddle top (y=2..10) with visible 3/4 top bevel & side thickness
    # y=2: top back outline
    c.hline(12, 18, 2, gls[0])
    # y=3: top flat bevel plane of the wedge
    c.set(11, 3, gls[0])
    c.set(12, 3, wht[6])
    c.hline(13, 16, 3, gls[6])
    c.set(17, 3, gls[5])
    c.set(18, 3, gls[3])
    c.set(19, 3, gls[0])
    # y=4: front-top bevel crest
    c.set(11, 4, gls[0])
    c.hline(12, 17, 4, gls[5])
    c.set(13, 4, gls[6])
    c.set(18, 4, gls[2])
    c.set(19, 4, gls[0])
    # y=5..10: broad flat wedge face tapering down + right thickness bevel
    wedge_spans = {
        5: (11, 19),
        6: (11, 19),
        7: (12, 18),
        8: (12, 18),
        9: (12, 18),
        10: (13, 17),
    }
    for y, (wx1, wx2) in wedge_spans.items():
        c.set(wx1, y, gls[0])
        c.set(wx2, y, gls[0])
        # Right thickness side facet just inside right outline
        if wx2 - wx1 >= 5:
            c.set(wx2 - 1, y, gls[1] if y >= 7 else gls[2])
            inner_r = wx2 - 2
        else:
            inner_r = wx2 - 1
        for x in range(wx1 + 1, inner_r + 1):
            # Diagonal glass sheen across flat wedge face
            diag = (x - 12) + (y - 5)
            if diag in (1, 2):
                c.set(x, y, gls[6])
            elif diag in (0, 3):
                c.set(x, y, gls[5])
            elif diag in (4, 5):
                c.set(x, y, gls[4])
            else:
                c.set(x, y, gls[3])
    c.set(13, 5, wht[6])

    # --- STOPPER 3 (RIGHT, center x=24.5): Oversized MUSHROOM top ---
    # Frosted ground-glass plug (y=15..20, x=23..26)
    for y in range(15, 21):
        mx1 = 23 if y < 19 else 24
        mx2 = 26 if y < 19 else 25
        c.set(mx1 - 1 if y < 18 else mx1, y, gls[0])
        for x in range(mx1, mx2 + 1):
            if x == mx1:
                c.set(x, y, frost[4] if y % 2 == 1 else gls[5])
            elif x == mx2:
                c.set(x, y, gls[1])
            else:
                c.set(x, y, frost[3] if (x + y) % 2 == 0 else gls[4])
        if y < 18:
            c.set(mx2 + 1, y, gls[0])
    # Collar disk (y=13..14, x=22..27)
    c.hline(22, 27, 13, gls[0])
    c.set(23, 13, gls[5])
    c.set(24, 13, gls[4])
    c.set(25, 13, gls[3])
    c.set(26, 13, gls[2])
    c.hline(22, 27, 14, gls[0])
    c.set(23, 14, gls[4])
    c.set(24, 14, gls[3])
    c.set(25, 14, gls[2])
    c.set(26, 14, gls[1])
    # Narrow stem under overhanging mushroom cap (y=11..12, x=23..26)
    for y in (11, 12):
        c.set(23, y, gls[0])
        c.set(24, y, gls[3] if y == 11 else gls[5])
        c.set(25, y, gls[1] if y == 11 else gls[3])
        c.set(26, y, gls[0])

    # Wide overhanging domed mushroom cap (x=20..29, y=5..10, 10px wide!)
    mush_rows = {
        5: (22, 27),
        6: (21, 28),
        7: (20, 29),
        8: (20, 29),
        9: (20, 29),
        10: (21, 28),
    }
    for y, (mx1, mx2) in mush_rows.items():
        for x in range(mx1, mx2 + 1):
            if y == 5 or y == 10 or x == mx1 or x == mx2 or (y == 6 and x in (21, 28)):
                c.set(x, y, gls[0])
            elif y == 9:
                # Tucked underside rim of mushroom cap with internal reflection
                if x in (21, 28):
                    c.set(x, y, gls[1])
                elif x in (26, 27):
                    c.set(x, y, gls[4])
                else:
                    c.set(x, y, gls[2])
            else:
                d = math.hypot((x - 23.0) * 0.8, y - 6.8)
                if d < 1.1:
                    c.set(x, y, wht[6])
                elif d < 2.1:
                    c.set(x, y, gls[6])
                elif d < 3.2:
                    c.set(x, y, gls[5])
                elif d < 4.3:
                    c.set(x, y, gls[4])
                else:
                    c.set(x, y, gls[2])

    # 4. Pine bin CUTAWAY FRONT wall (overlapping bottom of bin y=18..28)
    # Front rim height profile: wings at y=18, sloped cutaway shoulders, low center sill at y=22
    def front_rim_y(x):
        if x <= 6:
            return 18
        if x == 7:
            return 19
        if x == 8:
            return 21
        if 9 <= x <= 22:
            return 22
        if x == 23:
            return 21
        if x == 24:
            return 19
        return 18

    for x in range(3, 29):
        ry = front_rim_y(x)
        # Dark outline along top/inner cutaway lip
        c.set(x, ry - 1 if ry > 18 and x in (7, 8, 23, 24) else ry, pine[0])
        if ry == 18:
            c.set(x, 18, pine[0])
            c.set(x, 19, pine[6] if x < 16 else pine[5])
            body_start = 20
        elif x in (7, 8, 23, 24):
            c.set(x, ry, pine[0])
            c.set(x, ry + 1, pine[6] if x < 16 else pine[4])
            body_start = ry + 2
        else:
            c.set(x, 22, pine[0])
            c.set(x, 23, pine[6] if x < 18 else pine[5])
            body_start = 24

        for y in range(body_start, 28):
            # Warm pine front plank shading + subtle wood grain
            if x <= 4:
                base = pine[5]
            elif x <= 14:
                base = pine[4]
            elif x <= 23:
                base = pine[3]
            else:
                base = pine[2]

            # Horizontal wood grain streaks
            if y == 25 and x in (6, 7, 8, 14, 15, 16, 17, 21, 22):
                base = pine[3] if x < 16 else pine[2]
            elif y == 24 and x in (9, 10, 11, 12):
                base = pine[5]
            elif y == 27:
                base = pine[2] if x < 18 else pine[1]
            c.set(x, y, base)

    # Outer frame outlines & joinery pegs on front plank
    c.vline(2, 18, 27, pine[0])
    c.vline(29, 18, 27, pine[0])
    c.hline(3, 28, 28, pine[0])
    # Dovetail / corner joint details
    for jy in (21, 25):
        c.set(4, jy, pine[2])
        c.set(5, jy, pine[5])
        c.set(27, jy, pine[1])

    return c.img


def draw_poppy_petal_press():
    """
    fa-poppy-petal-press: 32x32 px.
    A heavy oval stone sits off-center in a white crock,
    pressing scarlet petals into a thick fringe over the near rim.
    """
    c = PixelCanvas(32, 32)
    wht = PAL["white"]
    stn = PAL["flagstone"]
    red = PAL["red"]
    shd = PAL["asphalt"]

    # Contact shadow at bottom of white crock
    c.hline(7, 25, 29, shd[1])
    c.hline(9, 23, 30, shd[0])
    c.hline(8, 24, 29, shd[0])
    c.set(25, 28, shd[1])
    c.set(26, 28, shd[1])

    # 1. White stoneware crock body & top rim ellipse
    # Crock cylinder spans x=4..27, top ellipse centered at (15.5, 10.5), rx=11.5, ry=4.5
    # Bottom curves smoothly down to y=28
    for y in range(6, 29):
        if y <= 11:
            dy = (y - 10.5) / 4.6
            if abs(dy) > 1.0:
                continue
            half_w = 11.6 * math.sqrt(max(0.0, 1.0 - dy * dy))
            x1 = int(round(15.5 - half_w))
            x2 = int(round(15.5 + half_w))
        elif y <= 23:
            x1, x2 = 4, 27
        else:
            # Rounded stoneware base
            dy = (y - 23.0) / 5.5
            half_w = 11.6 * math.sqrt(max(0.0, 1.0 - dy * dy * 0.78))
            x1 = int(round(15.5 - half_w))
            x2 = int(round(15.5 + half_w))

        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 28:
                c.set(x, y, wht[0])
                continue
            # Check top ellipse outline
            top_dy = (y - 10.5) / 4.6
            if y < 11:
                inner_hw = 10.4 * math.sqrt(max(0.0, 1.0 - top_dy * top_dy))
                if x < 15.5 - inner_hw or x > 15.5 + inner_hw:
                    # Rolled ceramic back/side rim
                    if y == 6 or (y == 7 and (x <= x1 + 1 or x >= x2 - 1)):
                        c.set(x, y, wht[0])
                    else:
                        c.set(x, y, wht[6] if x < 16 else wht[4])
                    continue

            # Cylindrical ceramic shading on outer body (left-top light)
            nx = (x - 4.0) / 23.0  # 0.0 left .. 1.0 right
            if nx < 0.12:
                col = wht[4]
            elif nx < 0.30:
                col = wht[6]
            elif nx < 0.54:
                col = wht[5]
            elif nx < 0.74:
                col = wht[4]
            elif nx < 0.88:
                col = wht[3]
            else:
                col = wht[2]

            # Stoneware horizontal ribs & curved bottom shading
            if y >= 27:
                col = wht[1] if nx > 0.5 else wht[2]
            elif y == 26 and nx > 0.65:
                col = wht[1]

            # Curved stoneware Decorative Groove around y=23..24
            curve_y = 23 + (1 if 9 <= x <= 22 else 0)
            if y == curve_y:
                col = wht[3] if nx < 0.55 else wht[1]
            elif y == curve_y + 1 and 7 <= x <= 23:
                col = wht[6] if nx < 0.45 else (wht[4] if nx < 0.75 else wht[2])

            c.set(x, y, col)

    # Top back outline cleanup of the crock opening
    for x in range(4, 28):
        for y in range(6, 11):
            if c.get(x, y)[3] == 255 and c.get(x, y - 1)[3] == 0:
                c.set(x, y, wht[0])
                break

    # Crock interior cavity (shaded ceramic inner wall before petals & stone)
    for y in range(7, 15):
        dy = (y - 10.6) / 3.6
        if abs(dy) >= 1.0:
            continue
        hw = 9.8 * math.sqrt(max(0.0, 1.0 - dy * dy))
        ix1 = int(round(15.5 - hw))
        ix2 = int(round(15.5 + hw))
        for x in range(ix1, ix2 + 1):
            # Inside ceramic wall lit on inner-right, shaded on inner-left
            if y <= 8:
                c.set(x, y, wht[1] if x < 15 else wht[2])
            else:
                c.set(x, y, wht[2] if x < 16 else wht[3])

    # Small stoneware side lug handles on crock (x=2..4 and x=27..29, y=15..19)
    # Left lug
    c.vline(2, 16, 18, wht[0])
    c.set(3, 15, wht[0])
    c.set(3, 16, wht[6])
    c.set(3, 17, wht[5])
    c.set(3, 18, wht[3])
    c.set(3, 19, wht[0])
    c.set(4, 19, wht[1])
    # Right lug
    c.vline(29, 16, 18, wht[0])
    c.set(28, 15, wht[0])
    c.set(28, 16, wht[3])
    c.set(28, 17, wht[2])
    c.set(28, 18, wht[1])
    c.set(28, 19, wht[0])
    c.set(27, 19, wht[0])

    # 2. Scarlet poppy petals inside the crock bowl (x=5..26, y=8..14)
    for y in range(8, 15):
        dy = (y - 11.0) / 3.4
        if abs(dy) > 1.0:
            continue
        hw = 10.0 * math.sqrt(max(0.0, 1.0 - dy * dy))
        px1 = int(round(15.5 - hw))
        px2 = int(round(15.5 + hw))
        for x in range(px1, px2 + 1):
            if (x + y * 2) % 5 == 0:
                c.set(x, y, red[1])
            elif x < 12:
                c.set(x, y, red[4] if y < 11 else red[3])
            else:
                c.set(x, y, red[2])
    # Left rim petals mounding up from under the stone
    for px, py, pc in [
        (6, 9, 0), (7, 8, 0), (8, 8, 0), (9, 8, 0), (10, 8, 1),
        (6, 10, 4), (7, 9, 5), (8, 9, 4), (9, 9, 3), (10, 9, 2),
        (5, 11, 0), (6, 11, 5), (7, 10, 4), (8, 10, 3), (9, 10, 1),
        (6, 12, 4), (7, 11, 3), (8, 11, 5), (9, 11, 4), (10, 11, 1),
    ]:
        c.set(px, py, red[pc])

    # 3. Thick scarlet poppy petal fringe pressed OVER the near rim (x=4..25, y=12..21)
    # Define 6 lush overlapping petal lobes draping down across the front rim
    lobes = [
        # (center_x, top_y, bottom_y, half_width, highlight_shift)
        (6.3, 11.5, 18.2, 2.5, -0.5),
        (9.6, 12.0, 20.4, 2.7, -0.6),
        (13.2, 12.3, 21.2, 2.8, -0.5),
        (16.8, 12.5, 20.8, 2.7, -0.5),
        (20.2, 12.2, 19.8, 2.6, -0.4),
        (23.3, 11.6, 18.0, 2.3, -0.3),
    ]

    # Cast shadow on the white crock front directly beneath each hanging petal lobe
    for cx, ty, by, hw, _ in lobes:
        for x in range(int(cx - hw), int(cx + hw) + 2):
            if 5 <= x <= 26:
                dx = (x - cx) / hw
                if abs(dx) <= 1.05:
                    lobe_bot = int(round(by - 1.3 * dx * dx))
                    for sy in (lobe_bot + 1, lobe_bot + 2):
                        if sy <= 25 and c.get(x, sy)[3] == 255 and c.get(x, sy)[:3] != wht[0]:
                            c.set(x, sy, wht[1] if sy == lobe_bot + 1 else wht[2])

    # Paint overlapping scarlet petal lobes from right to left and outer to center for crisp layering
    draw_order = [0, 5, 1, 4, 2, 3]
    for idx in draw_order:
        cx, ty, by, hw, hshift = lobes[idx]
        x_min = max(4, int(math.floor(cx - hw)))
        x_max = min(25, int(math.ceil(cx + hw)))
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / hw
            if abs(dx) > 1.0:
                continue
            y_top = int(round(ty + 0.9 * dx * dx))
            y_bot = int(round(by - 1.5 * dx * dx))
            for y in range(y_top, y_bot + 1):
                is_border = (
                    y == y_bot
                    or (x == x_min and y >= y_top + 1)
                    or (x == x_max and y >= y_top + 1)
                    or (y == y_top and idx in (0, 5))
                )
                if is_border:
                    c.set(x, y, red[0])
                else:
                    # Ruffled scarlet petal shading: bright crest at top-left, deep crimson crease near stone & bottom fold
                    rel_y = (y - y_top) / max(1.0, (y_bot - y_top))
                    if rel_y < 0.28 and dx < 0.45:
                        col = red[5]
                    elif rel_y < 0.52 and dx < 0.35:
                        col = red[4]
                    elif rel_y < 0.75:
                        col = red[3] if dx < 0.3 else red[2]
                    else:
                        col = red[2] if dx < 0.0 else red[1]
                    c.set(x, y, col)

        # Crisp ruffled upper-left highlight ridge on each petal lobe
        hx = int(round(cx - 0.6))
        hy = int(round(ty + 1))
        c.set(hx, hy, red[5])
        c.set(hx + 1, hy, red[5])
        c.set(hx, hy + 1, red[4])

    # Extra curled scarlet ruffle peaks & dark poppy-heart flecks where stone squeezes petals
    for rx, ry, rc in [
        (5, 13, 5), (8, 13, 5), (9, 14, 5), (11, 14, 0), (12, 14, 5),
        (13, 15, 5), (15, 14, 0), (16, 15, 5), (17, 15, 4), (19, 14, 0),
        (20, 14, 5), (22, 13, 4), (24, 13, 3),
        (10, 13, 1), (14, 13, 1), (18, 13, 1), (21, 13, 1),
    ]:
        c.set(rx, ry, red[rc])

    # Keep extreme right near-rim glimpse (x=25..26, y=12..13) showing white ceramic rim under edge
    c.set(26, 12, wht[4])
    c.set(26, 13, wht[3])

    # 4. Heavy oval stone sitting OFF-CENTER (shifted right & back: center x=17.8, y=8.4)
    # Tilted plump river boulder pressing deeply into the petals
    scx, scy = 17.6, 8.4
    rx, ry = 7.3, 5.1
    angle = -0.16  # Slight natural tilt
    cos_a, sin_a = math.cos(angle), math.sin(angle)

    stone_pixels = set()
    for y in range(2, 15):
        for x in range(9, 26):
            dx = x - scx
            dy = y - scy
            ux = (dx * cos_a + dy * sin_a) / rx
            uy = (-dx * sin_a + dy * cos_a) / ry
            if ux * ux + uy * uy <= 1.0:
                stone_pixels.add((x, y))

    for (x, y) in stone_pixels:
        # Outline check
        is_outline = any(
            (x + ox, y + oy) not in stone_pixels
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            # Deep pressed crease where stone sinks into scarlet petals at bottom/left
            c.set(x, y, stn[0])
        else:
            # 3D river-cobble volume lit from top-left (14.8, 5.8)
            d = math.hypot((x - 14.8) * 0.78, (y - 5.8) * 1.05)
            if d < 2.0:
                col = stn[5]
            elif d < 3.6:
                col = stn[4]
            elif d < 5.3:
                col = stn[3]
            elif d < 6.8:
                col = stn[2]
            else:
                col = stn[1]
            c.set(x, y, col)

    # Organic stone texture flecks & weight shadow along bottom-left petal junction
    for sx, sy, sc in [
        (14, 5, 5), (15, 5, 5), (16, 6, 5), (13, 7, 4),
        (18, 7, 3), (20, 8, 2), (16, 9, 2), (21, 6, 3),
        (13, 10, 1), (19, 11, 1), (22, 10, 1),
    ]:
        if (sx, sy) in stone_pixels:
            c.set(sx, sy, stn[sc])

    # Pressed scarlet petal overlap curling slightly up against the front-left of the heavy stone
    for px, py, pc in [
        (10, 11, 0), (11, 12, 0), (10, 12, 5), (11, 13, 4),
        (14, 13, 0), (15, 13, 1), (15, 14, 5), (19, 13, 0), (20, 13, 4),
    ]:
        c.set(px, py, red[pc])

    return c.img


def draw_blue_powder_scoop_bin():
    """
    fa-blue-powder-scoop-bin: 32x32 px.
    A copper bin has a high curved back and a scooped-out front,
    exposing a steep bank of blue pigment with one broad scoop mark.
    """
    c = PixelCanvas(32, 32)
    cop = PAL["rooftile"]
    blu = PAL["blue"]
    shd = PAL["asphalt"]

    # Contact shadow under copper bin
    c.hline(5, 27, 29, shd[1])
    c.hline(6, 26, 30, shd[0])
    c.hline(7, 25, 29, shd[0])
    c.set(28, 28, shd[1])
    c.set(29, 28, shd[1])

    # 1. Copper bin outer silhouette (x=3..28, y=3..28)
    # High curved back hood at y=3..10, side cheeks & lower front apron down to y=28
    def bin_x_bounds(y):
        if y == 3:
            return (9, 22)
        if y == 4:
            return (6, 25)
        if y == 5:
            return (4, 27)
        return (3, 28)

    for y in range(3, 29):
        bx1, bx2 = bin_x_bounds(y)
        for x in range(bx1, bx2 + 1):
            if y == 3 or y == 28 or x == bx1 or x == bx2:
                c.set(x, y, cop[0])
            elif (y == 4 and (x <= 7 or x >= 24)) or (y == 5 and (x == 5 or x == 26)):
                c.set(x, y, cop[0])
            else:
                # Cylindrical metallic copper sheen lit from top-left
                nx = (x - 3.0) / 25.0
                if y <= 10:
                    # High curved top hood plane (25-35% height top plane!)
                    if nx < 0.14:
                        col = cop[4]
                    elif nx < 0.34:
                        col = cop[6] if y in (5, 6, 7) else cop[5]
                    elif nx < 0.56:
                        col = cop[5] if y <= 6 else cop[4]
                    elif nx < 0.78:
                        col = cop[3]
                    else:
                        col = cop[2]
                else:
                    # Front cheeks and lower front copper body
                    if nx < 0.14:
                        col = cop[4]
                    elif nx < 0.32:
                        col = cop[5]
                    elif nx < 0.58:
                        col = cop[4]
                    elif nx < 0.80:
                        col = cop[3]
                    else:
                        col = cop[2] if nx < 0.90 else cop[1]
                c.set(x, y, col)

    # Riveted copper seam bands along left/right hood arches (x=6 and x=25, y=5..9)
    for ry in (5, 7, 9):
        c.set(6, ry, cop[2])
        c.set(7, ry, cop[6])
        c.set(25, ry, cop[1])

    # Flared copper base molding (y=26..28)
    c.hline(4, 27, 26, cop[2])
    for x in range(4, 28):
        if x < 11:
            c.set(x, 27, cop[5])
        elif x < 20:
            c.set(x, 27, cop[4])
        else:
            c.set(x, 27, cop[2])
    c.set(3, 27, cop[0])
    c.set(28, 27, cop[0])

    # 2. Scooped-out front opening & rolled copper rim
    # Opening spans y=9..21: upper arched hood overhang at y=9..10, U-shaped scooped front down to y=21
    def opening_x_bounds(y):
        if y == 9:
            return (9, 22)
        if y == 10:
            return (6, 25)
        if 11 <= y <= 15:
            return (6, 25)
        if y in (16, 17):
            return (7, 24)
        if y == 18:
            return (8, 23)
        if y == 19:
            return (9, 22)
        if y == 20:
            return (10, 21)
        if y == 21:
            return (11, 20)
        return None

    # Rolled copper rim framing the entire U-shaped scooped-out opening
    # Upper arched hood lip (y=8..9)
    for x in range(6, 26):
        hy = 8 if 9 <= x <= 22 else 9
        c.set(x, hy, cop[6] if x < 15 else (cop[5] if x < 21 else cop[3]))
        c.set(x, hy + 1, cop[0])

    # U-shaped scooped-out side & bottom rolled copper bezel
    for y in range(10, 22):
        ox1, ox2 = opening_x_bounds(y)
        # Outer bezel highlight & dark inner edge
        c.set(ox1 - 1, y, cop[0])
        if ox1 - 2 >= 4:
            c.set(ox1 - 2, y, cop[5] if y < 19 else cop[6])
        c.set(ox2 + 1, y, cop[0])
        if ox2 + 2 <= 27:
            c.set(ox2 + 2, y, cop[3] if y < 19 else cop[4])

    # Bottom front rolled scoop lip at y=22..23
    for x in range(8, 24):
        ly = 22 if 11 <= x <= 20 else (21 if x in (10, 21) else 20)
        c.set(x, ly, cop[0])
        c.set(x, ly + 1, cop[6] if x < 16 else (cop[5] if x < 21 else cop[4]))
        c.set(x, ly + 2, cop[2] if x >= 18 else cop[3])

    # Lower copper apron rivets on front corners
    c.set(5, 24, cop[2])
    c.set(6, 24, cop[6])
    c.set(26, 24, cop[1])

    # 3. Dark copper interior ceiling under hood + Steep bank of blue pigment
    for y in range(9, 22):
        bounds = opening_x_bounds(y)
        if not bounds:
            continue
        ox1, ox2 = bounds
        for x in range(ox1, ox2 + 1):
            # Mound crest of blue pigment inside hood: arches up to y=10 in center, y=12 at sides
            dx_center = abs(x - 15.2)
            pigment_top = 10 + int(dx_center * dx_center * 0.03)
            if y < pigment_top:
                # Shadowed inner copper hood cavity visible behind pigment bank corners
                c.set(x, y, cop[0] if y == 9 or x > 20 else cop[1])
                continue
            if y == pigment_top:
                # Hood cast shadow / dark pigment outline at top of bank
                c.set(x, y, blu[0] if (y <= 10 or x > 21) else blu[1])
                continue

            # Undisturbed steep bank of blue pigment (left lit, right shaded)
            if x <= 10:
                if (x + y) % 4 == 0 and y < 18:
                    col = blu[5]
                elif y < 15:
                    col = blu[4]
                else:
                    col = blu[4] if x <= 8 else blu[3]
            elif x >= 20:
                if x >= 24:
                    col = blu[1]
                elif x >= 22:
                    col = blu[2] if (x + y) % 3 != 0 else blu[1]
                else:
                    col = blu[3] if y < 16 else blu[2]
            else:
                col = blu[3]

            # Shadow right next to left copper inner rim
            if x == ox1:
                col = blu[2] if y < 16 else blu[3]
            elif x == ox2:
                col = blu[0] if y < 14 else blu[1]

            c.set(x, y, col)

    # 4. ONE BROAD SCOOP MARK carved down the steep blue pigment bank (x=11..19, y=11..21)
    # Concave channel under top-left light:
    # - Crisp bright crest along outer-left & upper arch of scoop
    # - Deep shadow immediately inside the top-left wall of the concave trough
    # - Smooth curved transition to bright lit blue on the inner-right wall facing top-left light
    for y in range(11, 22):
        bounds = opening_x_bounds(y)
        if not bounds:
            continue
        ox1, ox2 = bounds

        if y == 11:
            # Arched top crest of the broad scoop mark
            for x in range(13, 18):
                c.set(x, y, blu[5] if x <= 15 else blu[4])
            continue

        if y == 12:
            s_left, s_right = 12, 18
        else:
            s_left, s_right = 11, 19

        # Crisp lit left powder ridge bordering the scoop mark
        if s_left - 1 >= ox1:
            c.set(s_left - 1, y, blu[5])
        # Sharp right ridge crest dropping off into shaded outer bank
        if s_right + 1 <= ox2:
            c.set(s_right + 1, y, blu[2] if y < 18 else blu[1])

        width = s_right - s_left  # 6..8 px wide broad scoop hollow
        for x in range(s_left, s_right + 1):
            t = (x - s_left) / float(width)  # 0.0 (left inner wall) -> 1.0 (right inner wall)
            if y == 12 and 0.15 <= t <= 0.65:
                # Steepest upper overhang shadow right below arched top rim
                col = blu[0] if t < 0.45 else blu[1]
            elif t < 0.16:
                col = blu[0] if y <= 15 else blu[1]
            elif t < 0.34:
                col = blu[1]
            elif t < 0.54:
                col = blu[2]
            elif t < 0.74:
                col = blu[3]
            elif t < 0.90:
                col = blu[4]
            else:
                col = blu[5] if y <= 19 else blu[4]
            c.set(x, y, col)

    # Powdery granular highlights on left bank crest & small spilled powder dusting on front copper lip
    for gx, gy, gc in [
        (8, 12, 5), (9, 11, 5), (10, 12, 5), (7, 14, 5), (9, 16, 5),
        (8, 17, 4), (21, 13, 3), (22, 15, 2), (20, 12, 4),
        # Loose blue powder grains resting on the rolled copper front lip (y=22)
        (13, 21, 4), (14, 21, 5), (15, 21, 5), (16, 21, 4), (17, 21, 3),
        (13, 22, 3), (14, 22, 5), (15, 22, 4), (16, 22, 2),
    ]:
        c.set(gx, gy, blu[gc])

    return c.img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-glass-stopper-bin": draw_glass_stopper_bin(),
        "fa-poppy-petal-press": draw_poppy_petal_press(),
        "fa-blue-powder-scoop-bin": draw_blue_powder_scoop_bin(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()