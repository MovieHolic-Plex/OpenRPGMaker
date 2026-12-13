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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        if fill is not None:
            self.draw.rectangle([x1, y1, x2, y2], fill=fill)
        if outline is not None:
            self.draw.rectangle([x1, y1, x2, y2], outline=outline)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_trencher_return_sled():
    c = SpriteCanvas(48, 32)
    W = P["wood"]
    CD = P["cedar"]
    CH = P["cha"]
    ST = P["steel"]
    DW = P["darkwood"]
    INK = P["ink"]
    ASP = P["asphalt"]

    # 1. Contact shadow beneath sled runners
    c.hline(5, 43, 30, ASP[1])
    c.hline(8, 40, 30, INK[0])
    c.hline(4, 42, 29, ASP[1])
    c.hline(7, 40, 29, INK[0])

    # 2. Far sled runner curved prow peeking at right-rear (3/4 perspective)
    far_prow = [
        (41, 17, W[4]), (42, 17, W[3]),
        (42, 16, W[5]), (43, 16, W[3]), (43, 17, ST[2]),
        (43, 15, W[5]), (44, 15, W[4]), (44, 16, ST[2]),
        (44, 14, W[6]), (45, 14, W[4]), (45, 15, ST[1]),
        (45, 13, W[0]), (44, 13, W[0]), (43, 14, W[0]), (42, 15, W[0]),
        (46, 14, W[0]), (46, 15, W[0]), (45, 16, W[0]),
    ]
    for x, y, col in far_prow:
        c.px(x, y, col)

    # 3. Far rear handle upright post (leans slightly backward-left from deck)
    for y in range(2, 17):
        xl = 5 + ((y - 2) * 2) // 14
        if y == 2:
            c.hline(xl, xl + 2, y, W[0])
        else:
            c.px(xl, y, W[0])
            c.px(xl + 1, y, W[5] if y < 12 else W[4])
            c.px(xl + 2, y, W[3] if y < 12 else W[2])
            c.px(xl + 3, y, W[0])

    # 4. Sled oak deck (3/4 top plane y=15..22 + front apron y=23..25)
    c.hline(6, 42, 15, W[0])
    c.vline(6, 15, 25, W[0])
    c.vline(42, 15, 25, W[0])

    # Plank 1 (y=16..17)
    c.hline(7, 41, 16, W[5])
    c.hline(8, 22, 16, W[6])
    c.hline(7, 41, 17, W[4])
    for gx in (12, 19, 28, 35):
        c.px(gx, 17, W[5])
    # Groove 1
    c.hline(7, 41, 18, W[3])
    c.px(16, 18, W[2])
    c.px(31, 18, W[2])

    # Plank 2 (y=19..20)
    c.hline(7, 41, 19, W[4])
    c.hline(9, 25, 19, W[5])
    c.hline(7, 41, 20, W[4])
    for gx in (11, 21, 33, 38):
        c.px(gx, 20, W[3])
    # Groove 2
    c.hline(7, 41, 21, W[2])

    # Plank 3 & front top bevel (y=22)
    c.hline(7, 26, 22, W[6])
    c.hline(27, 41, 22, W[5])

    # Front apron thickness (y=23..25)
    c.hline(7, 24, 23, W[4])
    c.hline(25, 41, 23, W[3])
    c.hline(7, 26, 24, W[3])
    c.hline(27, 41, 24, W[2])
    c.hline(6, 42, 25, W[0])

    # Iron corner straps & bolts on sled apron
    for bx in (7, 41):
        c.px(bx, 22, ST[4])
        c.px(bx, 23, ST[3])
        c.px(bx, 24, ST[2])
    for rx in (10, 24, 38):
        c.px(rx, 23, ST[5])
        c.px(rx, 24, ST[1])

    # 5. Sled struts and near runner with iron shoe & curved front prow
    # Open space shadow under deck
    c.hline(12, 22, 26, DW[0])
    c.hline(27, 36, 26, DW[0])
    for sx in (8, 23, 37):
        c.px(sx, 26, W[0])
        c.px(sx + 1, 26, W[4])
        c.px(sx + 2, 26, W[2])
        c.px(sx + 3, 26, W[0])

    # Rear runner heel curl (left)
    c.px(3, 26, W[0])
    c.px(4, 26, W[4])
    c.px(5, 26, W[0])
    c.px(3, 27, W[0])
    c.px(4, 27, W[3])
    c.px(4, 28, ST[1])
    c.px(3, 28, ST[0])

    # Main near horizontal runner (x=5..41, y=27..29)
    c.hline(5, 41, 27, W[5])
    c.hline(28, 41, 27, W[4])
    c.hline(5, 26, 28, W[3])
    c.hline(27, 41, 28, W[2])
    # Iron runner shoe on bottom
    c.hline(5, 40, 29, ST[0])
    c.hline(7, 25, 29, ST[2])
    c.hline(26, 39, 29, ST[1])
    c.px(5, 28, W[0])

    # Curved front near runner prow (x=41..46, y=18..28) + front nose crossbar
    near_prow = [
        (41, 26, W[4]), (42, 26, W[3]), (42, 27, W[2]), (41, 28, ST[2]), (42, 28, ST[0]),
        (42, 25, W[5]), (43, 25, W[3]), (43, 26, W[2]), (43, 27, ST[0]),
        (43, 23, W[5]), (43, 24, W[4]), (44, 24, W[2]), (44, 25, ST[1]), (44, 26, ST[0]),
        (44, 21, W[5]), (44, 22, W[4]), (44, 23, W[3]), (45, 23, ST[1]), (45, 24, ST[0]),
        (44, 20, W[0]), (45, 19, W[6]), (45, 20, W[5]), (45, 21, W[3]), (45, 22, ST[1]),
        (46, 19, W[4]), (46, 20, ST[2]), (46, 21, ST[0]), (46, 22, ST[0]),
        (45, 18, W[0]), (46, 18, W[0]), (47, 19, W[0]), (47, 20, ST[0]),
        (42, 24, W[0]), (43, 22, W[0]), (41, 25, W[0]),
    ]
    for x, y, col in near_prow:
        c.px(x, y, col)

    # Front wooden nose dowel joining far prow tip and near prow tip
    for y in range(15, 19):
        c.px(44, y, W[0])
        c.px(45, y, W[5] if y < 17 else W[4])
        c.px(46, y, W[0])

    # 6. Far front short peg (back-right corner of deck, x=38..42, y=10..16)
    c.hline(39, 41, 10, W[0])
    c.px(38, 11, W[0])
    c.px(39, 11, W[6])
    c.px(40, 11, W[5])
    c.px(41, 11, W[5])
    c.px(42, 11, W[0])
    for y in range(12, 17):
        c.px(38, y, W[0])
        c.px(39, y, W[5] if y == 12 else W[4])
        c.px(40, y, W[4] if y == 12 else W[3])
        c.px(41, y, W[2])
        c.px(42, y, W[0])
    c.hline(39, 41, 17, W[1])

    # 7. Mid-brace slat on rear handle (supports the leaning plates)
    for idx, y in enumerate(range(8, 16)):
        bx = 5 + (idx // 4)
        c.px(bx, y, W[0])
        c.px(bx + 1, y, W[4])
        c.px(bx + 2, y, W[2])

    # 8. Leaning stack of 5 thick rectangular wooden plates (trenchers)
    # Bottom plate rests against front pegs (x=37) and stack leans left toward rear handle (x=9)
    plates = [
        (15, 37, 12, 19, CD),  # Plate 0 (bottom)
        (13, 35, 10, 17, CH),  # Plate 1
        (12, 34, 8, 15, CD),   # Plate 2
        (10, 32, 6, 13, CH),   # Plate 3
        (9, 31, 3, 11, CD),    # Plate 4 (topmost trencher)
    ]

    # Contact shadow of bottom plate on sled deck
    c.hline(15, 38, 21, W[1])
    c.hline(16, 37, 22, W[2])

    for idx, (x1, x2, yt, yf, ramp) in enumerate(plates):
        hi_bright = ramp[6]
        hi = ramp[5]
        mid = ramp[4]
        sh = ramp[3]
        deep = ramp[2]
        vdeep = ramp[1]
        out = ramp[0]

        # Top plane fill (for lower plates, right & left stepped edges remain visible)
        c.rect(x1, yt, x2, yf, fill=mid, outline=out)
        c.hline(x1 + 1, x2 - 1, yt + 1, hi)
        c.hline(x1 + 1, (x1 + x2) // 2, yt + 1, hi_bright)
        c.vline(x1 + 1, yt + 1, yf - 1, hi_bright)
        c.vline(x2 - 1, yt + 1, yf - 1, hi)
        # Subtle recessed corner hint on exposed right steps of lower plates
        if idx < 4:
            c.vline(x2 - 2, yt + 2, yf - 1, sh)
            c.hline(x1 + 1, x2 - 2, yf, hi)

        # Thick front slab face of rectangular wooden plate (2 px thick + bottom outline)
        c.px(x1, yf + 1, out)
        c.px(x2, yf + 1, out)
        c.px(x1, yf + 2, out)
        c.px(x2, yf + 2, out)
        c.hline(x1 + 1, x2 - 1, yf, hi_bright if idx == 4 else hi)
        c.hline(x1 + 1 + (x2 - x1) // 2, x2 - 1, yf, hi)
        c.hline(x1 + 1, x2 - 1, yf + 1, sh)
        c.hline(x1 + 1, x1 + 5, yf + 1, mid)
        c.hline(x2 - 4, x2 - 1, yf + 1, deep)
        c.hline(x1 + 1, x2 - 1, yf + 2, vdeep if idx > 0 else out)
        if idx > 0:
            c.hline(x2 - 2, x2, yf + 2, out)
            c.px(x1, yf + 2, out)

        # Detailed carved rectangular trencher well on the topmost plate
        if idx == 4:
            # Outer raised rim (2 px wide on left/right, 1 px top/bottom)
            c.hline(x1 + 1, x2 - 1, yt + 1, hi_bright)
            c.hline(x1 + 12, x2 - 1, yt + 1, hi)
            c.vline(x1 + 1, yt + 1, yf, hi_bright)
            c.vline(x1 + 2, yt + 1, yf, hi)
            c.vline(x2 - 2, yt + 1, yf, hi)
            c.vline(x2 - 1, yt + 1, yf, mid)
            c.hline(x1 + 1, x2 - 8, yf, hi_bright)
            c.hline(x2 - 7, x2 - 1, yf, hi)

            # Carved recessed rectangular dish center (x1+3 .. x2-3, yt+2 .. yf-1)
            wx1, wx2 = x1 + 3, x2 - 3
            wy1, wy2 = yt + 2, yf - 1
            c.rect(wx1, wy1, wx2, wy2, fill=mid)
            # Top & left inner walls cast in shadow from top-left light
            c.hline(wx1, wx2, wy1, deep)
            c.vline(wx1, wy1, wy2, deep)
            c.px(wx1 + 1, wy1 + 1, sh)
            c.hline(wx1 + 1, wx2 - 1, wy1 + 1, sh)
            # Sunlit bottom & right inner bevels of trencher well
            c.hline(wx1 + 1, wx2, wy2, hi_bright)
            c.vline(wx2, wy1 + 1, wy2, hi)
            # Wood grain inside trencher well
            c.hline(wx1 + 3, wx1 + 8, wy1 + 2, hi)
            c.hline(wx1 + 9, wx2 - 2, wy1 + 3, hi)
            c.px(wx1 + 5, wy1 + 3, sh)

    # 9. Near rear handle post & top push-bar (in front of left corner)
    for y in range(9, 24):
        xl = 4 + ((y - 9) * 2) // 14
        c.px(xl, y, W[0])
        c.px(xl + 1, y, W[6] if y < 16 else W[5])
        c.px(xl + 2, y, W[4] if y < 18 else W[3])
        c.px(xl + 3, y, W[0])
    c.hline(7, 8, 23, W[2])

    # Top push-handle crossbar spanning front-to-back from far post top (y=2) to near post top (y=10)
    for y in range(2, 11):
        hx = 5 if y < 6 else 4
        if y == 2:
            c.hline(hx, hx + 2, y, W[0])
        elif y == 10:
            c.px(hx, y, W[0])
            c.px(hx + 1, y, W[5])
            c.px(hx + 2, y, W[3])
            c.px(hx + 3, y, W[0])
        else:
            c.px(hx, y, W[0])
            c.px(hx + 1, y, W[6])
            c.px(hx + 2, y, W[5] if y < 8 else W[4])
            c.px(hx + 3, y, W[0])
    c.hline(4, 7, 11, W[0])

    # 10. Near front short peg (front-right corner of sled deck, x=37..41, y=16..23)
    c.hline(38, 40, 16, W[0])
    c.px(37, 17, W[0])
    c.px(38, 17, W[6])
    c.px(39, 17, W[6])
    c.px(40, 17, W[5])
    c.px(41, 17, W[0])
    for y in range(18, 23):
        c.px(37, y, W[0])
        c.px(38, y, W[5])
        c.px(39, y, W[4])
        c.px(40, y, W[2])
        c.px(41, y, W[0])
    c.hline(38, 40, 23, W[1])

    return c.img


def draw_single_barley_sheaf(c, x0):
    Y = P["yellow"]
    S = P["straw"]
    B = P["brick"]

    # 1. Rear feathery golden barley ears / grain heads (y=4..10)
    ear_rows = {
        4: (4, 8),
        5: (2, 9),
        6: (1, 10),
        7: (1, 10),
        8: (1, 10),
        9: (1, 10),
        10: (2, 9),
    }
    for y, (d1, d2) in ear_rows.items():
        for dx in range(d1, d2 + 1):
            x = x0 + dx
            if y == 4 or dx == d1 or dx == d2 or (y == 5 and dx in (2, 9)):
                c.px(x, y, Y[0])
            else:
                # Plump herringbone barley kernels with top-left light
                if dx <= 4:
                    col = Y[5] if (dx + y) % 2 == 0 else Y[4]
                elif dx <= 7:
                    col = Y[4] if (dx + y) % 2 == 0 else Y[3]
                else:
                    col = Y[3] if (dx + y) % 2 == 0 else S[2]
                c.px(x, y, col)
    # Bearded barley awn tips at rear top
    for dx, ay in ((2, 4), (5, 3), (7, 3), (9, 4)):
        c.px(x0 + dx, ay, S[0])
    c.px(x0 + 4, 4, Y[5])
    c.px(x0 + 6, 4, Y[4])

    # 2. Sheaf top stalk plane converging into bound waist and flaring forward (y=10..17)
    stalk_rows = {
        10: (1, 10),
        11: (2, 9),
        12: (2, 9),  # Binding strap row 1
        13: (2, 9),  # Binding strap row 2
        14: (2, 9),  # Binding strap row 3
        15: (2, 9),
        16: (1, 10),
        17: (1, 10),
    }
    for y, (d1, d2) in stalk_rows.items():
        for dx in range(d1, d2 + 1):
            x = x0 + dx
            if 12 <= y <= 14:
                # Tightly cinched rustic russet binding cord
                if dx == d1 or dx == d2:
                    c.px(x, y, B[0])
                elif y == 12:
                    c.px(x, y, B[6] if dx <= 4 else (B[5] if dx <= 6 else B[3]))
                elif y == 13:
                    # Twisted double-cord texture + knot in middle
                    if dx in (5, 6):
                        c.px(x, y, B[6] if dx == 5 else B[2])
                    else:
                        c.px(x, y, B[4] if (dx % 2 == 1) else B[2])
                else:
                    c.px(x, y, B[3] if dx <= 5 else B[1])
            else:
                if dx == d1 or dx == d2:
                    c.px(x, y, Y[0])
                else:
                    # Longitudinal golden barley stalks on top plane
                    if y == 11 or y == 15:
                        # Subtle pinch shadow right adjacent to binding strap
                        if dx <= 4:
                            col = Y[4] if dx % 2 == 1 else Y[3]
                        elif dx <= 7:
                            col = Y[3] if dx % 2 == 0 else S[2]
                        else:
                            col = Y[1]
                    else:
                        if dx <= 4:
                            col = Y[5] if dx % 2 == 1 else Y[4]
                        elif dx <= 7:
                            col = Y[4] if dx % 2 == 0 else Y[3]
                        else:
                            col = Y[2] if dx == 8 else Y[1]
                    c.px(x, y, col)

    # Knot highlight on binding band
    c.px(x0 + 5, 12, B[6])
    c.px(x0 + 6, 14, B[0])

    # 3. Broad cut end facing directly forward (y=17..28, 12x12 plump stalk-bundle cross-section)
    cut_spans = {
        17: (2, 9),
        18: (1, 10),
        19: (0, 11),
        20: (0, 11),
        21: (0, 11),
        22: (0, 11),
        23: (0, 11),
        24: (0, 11),
        25: (0, 11),
        26: (1, 10),
        27: (1, 10),
        28: (2, 9),
    }

    for y, (d1, d2) in cut_spans.items():
        dy = y - 17
        for dx in range(d1, d2 + 1):
            x = x0 + dx
            # Top ridge (y=17..18 upper transition) gets sunlit cut-straw rim, outer edges get Y[0] outline
            is_bottom_out = (y == 28) or (y == 27 and dx in (1, 10)) or (y == 25 and dx in (0, 11))
            is_side_out = (dx == d1 or dx == d2) and y >= 18
            if is_bottom_out or is_side_out:
                c.px(x, y, Y[0])
            elif y == 17:
                # Sunlit top bevel separating stalk cylinder top plane from front cut face
                if dx in (2, 9):
                    c.px(x, y, Y[1] if dx == 9 else Y[3])
                elif dx <= 6:
                    c.px(x, y, Y[5])
                else:
                    c.px(x, y, Y[4])
            elif y == 18 and dx in (2, 3, 4, 5):
                c.px(x, y, Y[5] if dx != 4 else Y[3])
            else:
                # Packed cut hollow barley stalk cross-sections with directional top-left lighting
                u = (dx - 3.5) * 0.55 + (dy - 3.5) * 0.65
                is_pith = ((dx + (dy % 2)) % 2 == 0) and (dy % 2 == 1)
                if u < -1.5:
                    col = Y[3] if is_pith else Y[5]
                elif u < 0.8:
                    col = S[2] if is_pith else (Y[4] if (dx + dy) % 3 != 0 else Y[5])
                elif u < 2.8:
                    col = Y[1] if is_pith else Y[3]
                else:
                    col = S[0] if is_pith else Y[2]
                c.px(x, y, col)


def draw_barley_sheaf_couch():
    c = SpriteCanvas(48, 32)
    G = P["green"]
    W = P["wood"]
    INK = P["ink"]
    ASP = P["asphalt"]

    # 1. Contact shadow beneath entire couch and sheaf arms
    c.hline(2, 45, 29, ASP[1])
    c.hline(4, 43, 29, INK[0])
    c.hline(3, 12, 30, ASP[1])
    c.hline(13, 34, 30, ASP[1])
    c.hline(35, 44, 30, ASP[1])
    c.hline(4, 11, 30, INK[0])
    c.hline(36, 43, 30, INK[0])

    # 2. Low oak sofa frame & stubby bun feet under seat
    c.hline(12, 35, 26, W[2])
    c.hline(13, 24, 26, W[3])
    c.hline(12, 35, 27, W[0])
    for fx in (14, 31):
        c.px(fx, 27, W[0])
        c.px(fx + 1, 27, W[4])
        c.px(fx + 2, 27, W[2])
        c.px(fx + 3, 27, W[0])
        c.px(fx, 28, W[0])
        c.px(fx + 1, 28, W[3])
        c.px(fx + 2, 28, W[1])
        c.px(fx + 3, 28, W[0])
        c.hline(fx + 1, fx + 2, 29, W[0])

    # 3. Low green sofa backrest (x=11..36, y=4..14)
    # Cushion silhouette top outline with subtle center dip
    c.hline(13, 22, 4, G[0])
    c.hline(25, 34, 4, G[0])
    for x in (12, 23, 24, 35):
        c.px(x, 5, G[0])
    c.vline(11, 6, 14, G[0])
    c.vline(36, 6, 14, G[0])

    # Backrest top plane (y=5..8, 4 px deep)
    for x in range(13, 23):
        c.px(x, 5, G[5] if x <= 19 else G[4])
    for x in range(25, 35):
        c.px(x, 5, G[5] if x <= 30 else G[4])

    for y in (6, 7):
        c.hline(12, 22, y, G[4])
        c.hline(13, 16, y, G[5])
        c.px(23, y, G[2])
        c.px(24, y, G[3])
        c.hline(25, 34, y, G[4])
        c.hline(25, 27, y, G[5])
        c.px(35, y, G[3])

    # Front crown piping of backrest top plane (y=8)
    c.hline(12, 21, 8, G[5])
    c.px(22, 8, G[4])
    c.px(23, 8, G[2])
    c.px(24, 8, G[2])
    c.hline(25, 32, 8, G[5])
    c.hline(33, 35, 8, G[4])

    # Backrest padded front face (y=9..14)
    for y in range(9, 15):
        base = G[3] if y <= 11 else (G[2] if y <= 13 else G[1])
        c.hline(12, 35, y, base)
        if y <= 10:
            c.hline(13, 16, y, G[4])
            c.hline(25, 27, y, G[4])
        # Center cushion division & outer arm tuck shadows
        c.px(23, y, G[1] if y >= 11 else G[2])
        c.px(24, y, G[2] if y <= 11 else G[1])
        c.px(12, y, G[2] if y <= 11 else G[1])
        c.px(35, y, G[1])

    # Upholstery button tufts on backrest front face
    for bx in (16, 20, 27, 31):
        c.px(bx, 11, G[1])
        c.px(bx + 1, 12, G[4])
        c.px(bx - 1, 10, G[2])

    # 4. Low green sofa seat cushions (top plane y=15..21, front cushion apron y=22..25)
    for y in range(15, 22):
        if y == 15:
            c.hline(12, 35, y, G[2])
        elif y <= 17:
            c.hline(12, 35, y, G[3])
            c.hline(14, 21, y, G[4])
            c.hline(26, 32, y, G[4])
        elif y <= 20:
            c.hline(12, 35, y, G[4])
            c.hline(14, 19, y, G[5] if y == 20 else G[4])
            c.hline(33, 35, y, G[3])
        else:
            # y == 21 front cushion roll highlight piping
            c.hline(13, 21, y, G[5])
            c.px(22, y, G[4])
            c.hline(25, 32, y, G[5])
            c.hline(33, 34, y, G[4])

        # Center seat cushion seam & sheaf contact shadow on seat edges
        c.px(23, y, G[2] if y < 21 else G[3])
        c.px(24, y, G[2] if y < 18 else G[3])
        c.px(13, y, G[2] if y < 20 else G[3])
        c.px(34, y, G[2])

    # Seat front cushion face & lower trim (y=22..25)
    c.hline(12, 22, 22, G[3])
    c.hline(14, 18, 22, G[4])
    c.hline(25, 34, 22, G[3])
    c.hline(12, 35, 23, G[2])
    c.hline(14, 20, 23, G[3])
    c.hline(12, 35, 24, G[2])
    c.hline(26, 35, 24, G[1])
    for y in (22, 23, 24):
        c.px(23, y, G[1])
        c.px(24, y, G[1] if y >= 23 else G[2])
        c.px(13, y, G[1])
        c.px(34, y, G[1])

    # Upholstered lower welt above wood rail
    c.hline(12, 35, 25, G[0])
    c.hline(14, 22, 25, G[1])
    c.hline(25, 33, 25, G[1])

    # 5. Two bound golden barley sheaves forming left & right sofa arms
    draw_single_barley_sheaf(c, 1)
    draw_single_barley_sheaf(c, 35)

    return c.img


def draw_pretzel_bass_drum():
    c = SpriteCanvas(32, 32)
    FW = P["floorwood"]
    W = P["wood"]
    CD = P["cedar"]
    CR = P["cream"]
    ST = P["steel"]
    INK = P["ink"]
    ASP = P["asphalt"]

    # 1. Contact shadow beneath the two oak feet and elevated drum cradle
    c.hline(5, 12, 30, INK[0])
    c.hline(19, 26, 30, INK[0])
    c.hline(6, 11, 31, ASP[1])
    c.hline(20, 25, 31, ASP[1])
    c.hline(12, 19, 29, ASP[1])

    # 2. Thick pretzel-shaped wooden frame (twin upper loops y=1..10 + side/bottom cradle y=11..28)
    # Build mask for left & right loops and outer cradle, leaving twin open windows at y=5..8
    pretzel_mask = set()

    # Top twin loop arches and outer side tubes
    loop_half_rows = {
        1: [(5, 11)],
        2: [(3, 13)],
        3: [(2, 14)],
        4: [(1, 15)],
        5: [(1, 4), (12, 15)],   # x=5..11 and x=20..26 stay completely open!
        6: [(1, 4), (13, 15)],   # x=5..12 and x=19..26 stay completely open!
        7: [(1, 4), (13, 15)],   # x=5..12 and x=19..26 stay completely open!
        8: [(2, 5), (12, 15)],   # x=6..11 and x=20..25 stay completely open!
        9: [(2, 15)],            # Lower loop strands close the bottom of the twin loops
        10: [(3, 15)],
        11: [(3, 9)],
        12: [(3, 8)],
        13: [(3, 8)],
        14: [(3, 7)],
        15: [(3, 7)],
        16: [(3, 7)],
        17: [(3, 7)],
        18: [(3, 7)],
        19: [(3, 7)],
        20: [(3, 7)],
        21: [(3, 7)],
        22: [(4, 7)],
        23: [(4, 8)],
        24: [(5, 9)],
        25: [(6, 10)],
        26: [(7, 15)],
        27: [(9, 15)],
        28: [(11, 15)],
    }

    for y, spans in loop_half_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                pretzel_mask.add((x, y))
                pretzel_mask.add((31 - x, y))

    # Shade pretzel wooden frame with 3/4 top-plane volume and top-left lighting
    for (x, y) in pretzel_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pretzel_mask:
                is_edge = True
                break
        if is_edge:
            c.px(x, y, FW[0])
        else:
            above_out = (x, y - 1) not in pretzel_mask
            above2_out = (x, y - 2) not in pretzel_mask
            left_out = (x - 1, y) not in pretzel_mask
            right_out = (x + 1, y) not in pretzel_mask
            below_out = (x, y + 1) not in pretzel_mask

            if above_out or (above2_out and not below_out and y <= 9):
                col = FW[5] if x < 22 else FW[4]
            elif left_out:
                col = FW[5] if y < 18 else FW[4]
            elif right_out or below_out:
                col = FW[1] if x > 16 else FW[2]
            else:
                col = FW[4] if x < 16 else FW[3]
            c.px(x, y, col)

    # Crisp over-under X-twist knot detail in the center of the pretzel (x=12..19, y=4..10)
    # Right-going strand (from left loop top-right down to right shoulder) crosses OVER left-going strand
    c.px(15, 3, FW[0])
    c.px(16, 3, FW[0])
    over_strand = [
        (13, 4, FW[5]), (14, 4, FW[4]),
        (13, 5, FW[4]), (14, 5, FW[5]), (15, 5, FW[4]), (16, 5, FW[0]),
        (14, 6, FW[3]), (15, 6, FW[5]), (16, 6, FW[4]), (17, 6, FW[0]),
        (14, 7, FW[0]), (15, 7, FW[4]), (16, 7, FW[5]), (17, 7, FW[4]), (18, 7, FW[0]),
        (15, 8, FW[0]), (16, 8, FW[3]), (17, 8, FW[5]), (18, 8, FW[4]), (19, 8, FW[1]),
        (17, 9, FW[0]), (18, 9, FW[3]), (19, 9, FW[4]), (20, 9, FW[4]),
    ]
    for x, y, col in over_strand:
        c.px(x, y, col)
    # Pretzel knot tip outlines tucking onto left & right upper drum shoulders
    for kx, ky in ((6, 10), (7, 11), (8, 11), (23, 11), (24, 11), (25, 10)):
        c.px(kx, ky, FW[2])
    c.hline(6, 11, 9, FW[5])
    c.hline(20, 25, 9, FW[4])

    # 3. Bass drum 3/4 top cylindrical shell (y=9..14, x=9..22) projecting forward inside frame
    shell_rows = {
        9: (12, 19),
        10: (10, 21),
        11: (9, 22),
        12: (8, 23),
        13: (8, 23),
        14: (8, 23),
    }
    for y, (x1, x2) in shell_rows.items():
        for x in range(x1, x2 + 1):
            if y == 9 or (y == 10 and x in (10, 11, 20, 21)) or (y == 11 and x in (9, 22)):
                # Rear hoop rim of bass drum top cylinder
                if y == 9:
                    c.px(x, y, W[0])
                else:
                    c.px(x, y, CD[5] if x < 16 else CD[4])
            elif x == x1 or x == x2:
                c.px(x, y, W[0])
            else:
                # Curved wooden staves across top plane of bass drum barrel
                if x <= 12:
                    col = W[5]
                elif x <= 16:
                    col = W[4]
                elif x <= 19:
                    col = W[3]
                else:
                    col = W[2]
                c.px(x, y, col)

    # Rear hoop wood highlight arc at y=10
    c.hline(12, 16, 10, CD[6])
    c.hline(17, 19, 10, CD[5])
    # Zigzag cream rope tensioners & metal lugs across the visible top drum shell (y=11..13)
    tension_pts = [
        (11, 11, CR[5]), (12, 12, CR[5]), (13, 13, CR[4]),
        (14, 12, CR[5]), (15, 11, CR[5]), (16, 12, CR[4]),
        (17, 13, CR[3]), (18, 12, CR[4]), (19, 11, CR[3]),
        (20, 12, CR[2]),
    ]
    for x, y, col in tension_pts:
        c.px(x, y, col)

    # 4. Front circular wooden drum hoop & cream drumhead (centered at 15.5, 20.0)
    cx, cy = 15.5, 20.2
    rx, ry = 7.7, 7.2
    for y in range(13, 28):
        for x in range(8, 24):
            dx = x - cx
            dy = y - cy
            dist = math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)
            if dist <= 1.03:
                if dist >= 0.87:
                    # Hoop outer edge (soft dark wood join along top, W[0] outline elsewhere)
                    if dy < -3.0 and 0.87 <= dist < 0.96:
                        c.px(x, y, CD[2] if dx > 0 else CD[4])
                    else:
                        c.px(x, y, W[0])
                elif dist >= 0.70:
                    # Front wooden bass drum hoop rim
                    u = dx * 0.7 + dy * 0.7
                    if u < -3.0:
                        col = CD[6]
                    elif u < 0.0:
                        col = CD[5]
                    elif u < 3.0:
                        col = CD[3]
                    else:
                        col = CD[1]
                    c.px(x, y, col)
                else:
                    # Taut cream drumhead parchment
                    u = dx * 0.65 + dy * 0.65
                    r_inner = math.sqrt(dx * dx + dy * dy)
                    # 1px inset shadow cast by top-left wooden hoop onto drumhead
                    if dist >= 0.57 and (dx * 0.5 + dy * 0.85) < -2.4:
                        col = CR[2]
                    elif 1.4 <= r_inner <= 2.3:
                        # Subtle resonant center patch ring on bass drumhead
                        col = CR[4] if u < 0 else CR[3]
                    elif r_inner < 1.4:
                        col = CR[6] if u < 0.3 else CR[5]
                    else:
                        if u < -2.2:
                            col = CR[6]
                        elif u < 0.5:
                            col = CR[5]
                        elif u < 2.4:
                            col = CR[4]
                        elif u < 3.8:
                            col = CR[3]
                        else:
                            col = CR[2]
                    c.px(x, y, col)

    # Steel rim tension hooks gripping the front drum hoop
    for lx, ly, lcol in (
        (11, 14, ST[6]), (20, 14, ST[5]),
        (8, 19, ST[5]), (23, 19, ST[3]),
        (10, 25, ST[4]), (21, 25, ST[2]),
    ):
        c.px(lx, ly, lcol)

    # 5. Two sturdy carved oak feet supporting the drum & pretzel frame (y=26..30)
    # Left oak foot (x=6..11, y=26..30) with visible 3/4 top surface & front face
    c.hline(7, 10, 26, W[0])
    c.px(6, 27, W[0])
    c.px(7, 27, W[6])
    c.px(8, 27, W[6])
    c.px(9, 27, W[5])
    c.px(10, 27, W[4])
    c.px(11, 27, W[0])

    c.px(6, 28, W[0])
    c.px(7, 28, W[5])
    c.px(8, 28, W[5])
    c.px(9, 28, W[4])
    c.px(10, 28, W[3])
    c.px(11, 28, W[0])

    c.px(6, 29, W[0])
    c.px(7, 29, W[3])
    c.px(8, 29, W[3])
    c.px(9, 29, W[2])
    c.px(10, 29, W[1])
    c.px(11, 29, W[0])
    c.hline(6, 11, 30, W[0])

    # Right oak foot (x=20..25, y=26..30) shaded consistently from top-left light
    c.hline(21, 24, 26, W[0])
    c.px(20, 27, W[0])
    c.px(21, 27, W[5])
    c.px(22, 27, W[5])
    c.px(23, 27, W[4])
    c.px(24, 27, W[4])
    c.px(25, 27, W[0])

    c.px(20, 28, W[0])
    c.px(21, 28, W[5])
    c.px(22, 28, W[4])
    c.px(23, 28, W[4])
    c.px(24, 28, W[3])
    c.px(25, 28, W[0])

    c.px(20, 29, W[0])
    c.px(21, 29, W[3])
    c.px(22, 29, W[2])
    c.px(23, 29, W[2])
    c.px(24, 29, W[1])
    c.px(25, 29, W[0])
    c.hline(20, 25, 30, W[0])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-trencher-return-sled", (48, 32), draw_trencher_return_sled),
        ("fa-barley-sheaf-couch", (48, 32), draw_barley_sheaf_couch),
        ("fa-pretzel-bass-drum", (32, 32), draw_pretzel_bass_drum),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()