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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


class PixelCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), (0, 0, 0, 0) if col is None else col)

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

    def rect(self, x1, y1, x2, y2, col):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, col)


def validate_image(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB ({r},{g},{b}) at ({x},{y}) is not in palette"
                )


def draw_linen_roll(c, x0, y_face, barrel_len, flip_spiral=False):
    C = PAL["cream"]
    top_dy = [2, 1, 0, 0, 0, 0, 0, 1, 2]

    # 3/4 cylindrical top barrel extending back-upward from the spiral face
    for dx in range(9):
        x = x0 + dx
        yb = (y_face - barrel_len) + top_dy[dx]
        yf = y_face + top_dy[dx]
        if dx == 0 or dx == 8:
            c.vline(x, yb, y_face + 4, C[0])
        else:
            c.px(x, yb, C[0])
            for y in range(yb + 1, yf):
                if dx <= 2:
                    col = C[6]
                elif dx <= 4:
                    col = C[6] if y < yf - 1 else C[5]
                elif dx <= 6:
                    col = C[5]
                else:
                    col = C[4]
                c.px(x, y, col)
            # Subtle cloth layer crease on barrel
            if yb + 2 < yf:
                if dx in (2, 3):
                    c.px(x, yb + 2, C[5])
                elif dx in (5, 6):
                    c.px(x, yb + 2, C[4])

    # 9x9 forward-turned spiral cut end
    # Codes: -1=skip, 0..6=C[idx], 7=top bevel between barrel and front cut face
    face_map = [
        [-1, -1,  7,  7,  7,  7,  7, -1, -1],
        [-1,  7,  6,  6,  6,  5,  5,  7, -1],
        [ 0,  6,  5,  1,  1,  5,  5,  4,  0],
        [ 0,  6,  1,  6,  6,  1,  5,  4,  0],
        [ 0,  5,  1,  6,  1,  2,  5,  4,  0],
        [ 0,  5,  1,  5,  5,  4,  1,  3,  0],
        [ 0,  4,  4,  1,  1,  1,  3,  3,  0],
        [-1,  0,  4,  4,  4,  3,  3,  0, -1],
        [-1, -1,  0,  0,  0,  0,  0, -1, -1],
    ]

    for dy in range(9):
        row = face_map[dy]
        for dx in range(9):
            src_dx = (8 - dx) if flip_spiral else dx
            code = row[src_dx]
            if code == -1:
                continue
            x = x0 + dx
            y = y_face + dy
            if code == 7:
                # Top bevel separating top barrel from forward spiral cut plane
                col = C[4] if dx <= 4 else C[3]
            elif code in (3, 4, 5, 6):
                # Keep top-left lighting consistent even if spiral coil is mirrored
                if dx <= 2 and dy <= 4:
                    col = C[6] if dy <= 3 else C[5]
                elif dx >= 6 and dy >= 4:
                    col = C[3] if dx == 7 else C[4]
                else:
                    col = C[code]
            else:
                col = C[code]
            c.px(x, y, col)


def make_bandage_roll_hamper():
    c = PixelCanvas(32, 32)
    P = PAL["pavement"]
    Y = PAL["yellow"]
    C = PAL["cream"]

    # Contact shadow under hamper and unrolled floor strip (opaque dark ramp shades)
    c.hline(5, 28, 28, P[0])
    c.px(4, 28, P[1])
    c.px(29, 28, P[1])
    c.px(28, 27, P[0])
    c.px(29, 27, P[1])
    c.px(29, 26, P[1])
    c.hline(15, 22, 30, P[0])
    c.px(14, 30, P[1])
    c.px(23, 30, P[1])
    c.px(23, 29, P[0])
    c.px(24, 29, P[1])

    # Back & side rims and dark interior cavity of the low ochre hamper
    c.rect(4, 11, 27, 18, Y[0])
    c.rect(5, 12, 26, 17, Y[1])
    c.hline(5, 26, 10, Y[0])
    c.hline(5, 15, 11, Y[3])
    c.hline(16, 26, 11, Y[2])

    # Left rim (3/4 perspective side wall top)
    c.vline(3, 12, 19, Y[0])
    c.px(4, 11, Y[0])
    c.vline(4, 12, 18, Y[4])
    c.vline(5, 12, 18, Y[0])

    # Right rim
    c.vline(28, 12, 19, Y[0])
    c.px(27, 11, Y[0])
    c.vline(27, 12, 18, Y[2])
    c.vline(26, 12, 18, Y[0])

    # Three fat rolls of unbleached linen filling the hamper (spirals turned forward)
    draw_linen_roll(c, x0=11, y_face=6, barrel_len=3, flip_spiral=False)
    draw_linen_roll(c, x0=4, y_face=9, barrel_len=4, flip_spiral=True)
    draw_linen_roll(c, x0=19, y_face=9, barrel_len=4, flip_spiral=False)

    # Small woven side handles on the low ochre hamper
    c.vline(1, 19, 22, Y[0])
    c.px(2, 18, Y[0])
    c.px(2, 23, Y[0])
    c.px(2, 19, Y[4])
    c.px(2, 20, Y[3])
    c.px(2, 21, Y[3])
    c.px(2, 22, Y[2])

    c.vline(30, 19, 22, Y[0])
    c.px(29, 18, Y[0])
    c.px(29, 23, Y[0])
    c.px(29, 19, Y[2])
    c.px(29, 20, Y[2])
    c.px(29, 21, Y[1])
    c.px(29, 22, Y[1])

    # Hamper front rolled rim (y=18..19)
    c.px(3, 18, Y[0])
    c.hline(4, 15, 18, Y[4])
    c.hline(16, 27, 18, Y[3])
    c.px(28, 18, Y[0])

    c.px(3, 19, Y[0])
    c.hline(4, 15, 19, Y[2])
    c.hline(16, 27, 19, Y[1])
    c.px(28, 19, Y[0])

    # Woven ochre front face of the low hamper (y=20..27)
    for y in range(20, 27):
        c.px(3, y, Y[0])
        c.px(28, y, Y[0])
        shift = (y % 2) * 2
        for x in range(4, 28):
            cell = (x + shift) % 4
            if x < 16:
                if cell == 0:
                    col = Y[1]
                elif cell == 1:
                    col = Y[4] if (x < 10 and y < 25) else Y[3]
                elif cell == 2:
                    col = Y[3]
                else:
                    col = Y[2]
            else:
                if cell == 0:
                    col = Y[0] if x >= 23 else Y[1]
                elif cell == 1:
                    col = Y[3] if x < 21 else Y[2]
                elif cell == 2:
                    col = Y[2]
                else:
                    col = Y[1]
            c.px(x, y, col)

    # Rounded hamper bottom corners and base outline
    c.px(3, 26, None)
    c.px(28, 26, None)
    c.px(4, 26, Y[0])
    c.px(27, 26, Y[0])
    c.hline(4, 27, 27, Y[0])

    # Broad linen strip unrolling from the middle roll over the front rim onto the floor
    # Segment 1: emerging under center roll toward front rim (y=15..17, x=12..18)
    for y in range(15, 18):
        c.px(12, y, C[0])
        c.px(18, y, C[0])
        for x in range(13, 18):
            if y == 15:
                col = C[3] if x >= 16 else C[4]
            elif y == 16:
                col = C[4] if x >= 16 else C[5]
            else:
                col = C[5] if x >= 16 else C[6]
            c.px(x, y, col)

    # Segment 2: arching up and over the ochre front rim (y=18..19)
    c.px(12, 18, C[0])
    c.hline(13, 16, 18, C[6])
    c.px(17, 18, C[5])
    c.px(18, 18, C[0])
    c.px(19, 18, Y[1])  # contact shadow on rim

    c.px(12, 19, C[0])
    c.hline(13, 15, 19, C[5])
    c.hline(16, 17, 19, C[4])
    c.px(18, 19, C[0])
    c.px(19, 19, Y[0])

    # Segment 3: draping vertically down the front wall of the hamper (y=20..25)
    for y in range(20, 26):
        c.px(12, y, C[0])
        c.px(18, y, C[0])
        c.px(19, y, Y[0] if y < 24 else Y[1])  # cast shadow on basket weave
        for x in range(13, 18):
            if y in (22, 25):
                col = C[4] if x <= 15 else C[3]
            else:
                col = C[5] if x <= 15 else C[4]
            c.px(x, y, col)

    # Segment 4: folding forward-right onto the floor (y=26..29)
    c.px(12, 26, C[0])
    c.hline(13, 15, 26, C[4])
    c.hline(16, 17, 26, C[3])
    c.px(18, 26, C[4])
    c.px(19, 26, C[0])
    c.px(20, 26, Y[0])

    c.px(13, 27, C[0])
    c.hline(14, 17, 27, C[6])
    c.hline(18, 19, 27, C[5])
    c.px(20, 27, C[4])
    c.px(21, 27, C[0])

    c.px(14, 28, C[0])
    c.hline(15, 18, 28, C[6])
    c.hline(19, 20, 28, C[5])
    c.px(21, 28, C[4])
    c.px(22, 28, C[0])

    c.hline(15, 22, 29, C[0])

    return c.img


def make_buried_sand_flasks():
    c = PixelCanvas(32, 32)
    P = PAL["pavement"]
    A = PAL["aka"]
    S = PAL["cream"]
    G = PAL["green"]
    W6 = PAL["white"][6]

    # Contact shadow under redwood box
    c.hline(5, 28, 29, P[0])
    c.px(4, 29, P[1])
    c.px(29, 29, P[1])
    c.px(29, 28, P[0])
    c.px(29, 27, P[1])
    c.px(29, 26, P[1])

    # Open redwood box back & side board rims (3/4 top plane y=9..18)
    c.hline(4, 27, 9, A[0])
    c.px(3, 10, A[0])
    c.hline(4, 18, 10, A[5])
    c.hline(19, 27, 10, A[4])
    c.px(28, 10, A[0])
    c.hline(5, 26, 11, A[2])

    # Left and right side rims
    c.vline(3, 11, 18, A[0])
    c.vline(4, 11, 18, A[5])
    c.vline(5, 11, 17, A[2])

    c.vline(28, 11, 18, A[0])
    c.vline(27, 11, 18, A[3])
    c.vline(26, 11, 17, A[1])

    # Pale sand bed filling the open redwood box (including behind the front dip)
    c.rect(5, 12, 26, 24, S[4])
    # Gentle sunlit sand mounds along back & left
    c.hline(7, 13, 11, S[5])
    c.hline(17, 23, 11, S[4])
    c.rect(6, 12, 12, 15, S[5])
    c.hline(6, 9, 13, S[6])
    c.hline(14, 17, 13, S[5])
    c.px(15, 12, S[6])
    # Shaded right sand slope and grain texture
    c.rect(23, 12, 26, 18, S[3])
    c.vline(26, 13, 17, S[2])
    for gx, gy, gc in [
        (6, 16, S[6]), (8, 17, S[3]), (13, 15, S[6]), (16, 14, S[3]),
        (24, 14, S[4]), (25, 16, S[2]), (14, 19, S[5]), (23, 19, S[2]),
    ]:
        c.px(gx, gy, gc)

    # Flask 1 (Left round-bottomed flask, tilted UP-LEFT '\', partly buried in sand)
    # Round bulb centered around (11, 14)
    cx1, cy1 = 11, 14
    for dy in range(-4, 4):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            if r2 <= 18:
                x, y = cx1 + dx, cy1 + dy
                if r2 >= 12:
                    col = G[0]
                elif dx <= -1 and dy <= -1:
                    col = G[4]
                elif dx + dy <= 1:
                    col = G[3]
                elif dx >= 2 or dy >= 2:
                    col = G[1]
                else:
                    col = G[2]
                c.px(x, y, col)
    c.px(9, 12, W6)
    c.px(10, 12, G[5])
    c.px(9, 13, G[5])

    # Left flask 45-degree neck tilting UP-LEFT ('\')
    for s in range(6, 11):
        # Diagonal cross-section from upper-right to lower-left
        c.px(s, s - 2, G[0])
        c.px(s, s - 1, G[4] if s > 7 else G[5])
        c.px(s - 1, s - 1, G[3])
        c.px(s - 1, s, G[2])
        c.px(s - 2, s, G[0])

    # Flared 3/4 rim at top-left mouth of Flask 1 (x=3..7, y=3..7)
    lip1 = [
        (5, 3, G[0]), (6, 3, G[0]),
        (4, 4, G[0]), (5, 4, G[5]), (6, 4, G[1]), (7, 4, G[0]),
        (3, 5, G[0]), (4, 5, G[5]), (5, 5, G[1]), (6, 5, G[4]), (7, 5, G[0]),
        (3, 6, G[0]), (4, 6, G[4]), (5, 6, G[3]),
        (4, 7, G[0]),
    ]
    for lx, ly, lcol in lip1:
        c.px(lx, ly, lcol)

    # Bank pale sand mound over the buried lower portion of Flask 1's bulb
    c.hline(6, 14, 16, S[4])
    c.hline(7, 13, 15, S[2])  # soft sand hollow shadow hugging buried glass
    c.px(7, 15, S[5])
    c.px(8, 16, S[5])
    c.px(9, 16, S[5])
    c.hline(6, 13, 17, S[5])
    c.hline(11, 14, 17, S[4])
    c.px(6, 15, S[6])

    # Flask 2 (Front-right round-bottomed flask, tilted UP-RIGHT '/',
    # broad 11x11 green bulb showing right through the dip in the front board)
    cx2, cy2 = 19, 17
    # Neck tilting UP-RIGHT ('/') drawn just before/integrated with bulb shoulder
    for y in range(7, 14):
        x_mid = 34 - y
        c.px(x_mid - 2, y, G[0])
        c.px(x_mid - 1, y, G[5] if y <= 9 else G[4])
        c.px(x_mid, y, G[3])
        c.px(x_mid + 1, y, G[2])
        c.px(x_mid + 2, y, G[0])
        # Bridge diagonal staircase cleanly
        if y < 13:
            c.px(x_mid - 2, y + 1, G[4])
            c.px(x_mid + 1, y + 1, G[1])

    # Flared 3/4 rim at top-right mouth of Flask 2 (x=25..29, y=4..8)
    lip2 = [
        (26, 4, G[0]), (27, 4, G[0]),
        (25, 5, G[0]), (26, 5, G[5]), (27, 5, G[1]), (28, 5, G[0]),
        (25, 6, G[0]), (26, 6, G[4]), (27, 6, G[1]), (28, 6, G[5]), (29, 6, G[0]),
        (27, 7, G[3]), (28, 7, G[4]), (29, 7, G[0]),
        (28, 8, G[0]),
    ]
    for lx, ly, lcol in lip2:
        c.px(lx, ly, lcol)

    # Broad 11x11 round green glass bulb centered at (19, 17): x=14..24, y=12..22
    bulb_spans = {
        -5: (-2, 2),
        -4: (-3, 3),
        -3: (-4, 4),
        -2: (-5, 5),
        -1: (-5, 5),
         0: (-5, 5),
         1: (-5, 5),
         2: (-5, 5),
         3: (-4, 4),
         4: (-3, 3),
         5: (-2, 2),
    }
    for dy, (x_min, x_max) in bulb_spans.items():
        y = cy2 + dy
        for dx in range(x_min, x_max + 1):
            x = cx2 + dx
            is_edge = (
                dx == x_min
                or dx == x_max
                or dy == -5
                or dy == 5
                or (dy - 1 in bulb_spans and not (bulb_spans[dy - 1][0] <= dx <= bulb_spans[dy - 1][1]))
                or (dy + 1 in bulb_spans and not (bulb_spans[dy + 1][0] <= dx <= bulb_spans[dy + 1][1]))
            )
            if is_edge:
                # Open smoothly into tilted neck at upper-right shoulder
                if dy in (-4, -3) and 1 <= dx <= 3:
                    col = G[3] if dx == 2 else G[4] if dx == 1 else G[2]
                else:
                    col = G[0]
            else:
                if dx <= -1 and dy <= -1:
                    col = G[4]
                elif dx + dy <= 0:
                    col = G[3]
                elif dx + dy <= 3:
                    col = G[2]
                else:
                    col = G[1]
            c.px(x, y, col)

    # Specular glass highlight and bottom-right translucent refractive bounce on broad green bulb
    c.px(16, 14, G[5])
    c.px(17, 14, W6)
    c.px(16, 15, W6)
    c.px(17, 15, G[5])
    c.px(15, 15, G[5])
    c.px(16, 16, G[5])
    # Refractive bounce inside bottom-right shadow
    c.px(21, 20, G[3])
    c.px(22, 19, G[3])
    c.px(20, 21, G[2])

    # Pale sand cradle nestled around the broad green bulb inside the dip
    c.px(14, 20, S[3])
    c.px(15, 21, S[3])
    c.px(16, 22, S[2])
    c.hline(17, 21, 23, S[2])
    c.px(17, 23, S[3])
    c.px(18, 23, S[3])
    c.px(22, 22, S[2])
    c.px(23, 21, S[2])
    c.px(24, 20, S[3])

    # Front redwood board with a scooped U-dip across x=13..25 revealing the broad green bulb
    def dip_top(x):
        dip_table = {
            13: 19, 14: 21, 15: 22, 16: 23,
            17: 24, 18: 24, 19: 24, 20: 24, 21: 24,
            22: 23, 23: 22, 24: 21, 25: 19,
        }
        return dip_table.get(x, 18)

    for x in range(3, 29):
        yt = dip_top(x)
        if x == 3 or x == 28:
            c.vline(x, 18, 27, A[0])
            continue
        # Top outline of front board / scooped dip
        c.px(x, yt, A[0])
        # Sunlit redwood top bevel along rim and dip curve
        if yt + 1 <= 27:
            c.px(x, yt + 1, A[5] if x <= 20 else A[4])
        # Redwood plank front face down to y=27
        for y in range(yt + 2, 28):
            if x in (4, 5):
                col = A[4] if x == 4 else A[3]
            elif x == 6:
                col = A[1]  # left corner joinery seam
            elif x in (26, 27):
                col = A[2] if x == 26 else A[1]
            elif x == 25 and y >= 22:
                col = A[1]  # right corner joinery seam
            elif y == 23 and (x <= 13 or x >= 25):
                col = A[1]  # horizontal plank joint
            elif y == 24 and x <= 12:
                col = A[4]  # lit lower plank top edge
            else:
                if x <= 13:
                    col = A[3] if y >= 22 else A[4]
                elif x <= 20:
                    col = A[3]
                else:
                    col = A[2]
            c.px(x, y, col)
        # Bottom outline of redwood box
        c.px(x, 28, A[0])

    # Corner wooden pegs & rounded bottom corners
    c.px(5, 21, A[5])
    c.px(5, 25, A[5])
    c.px(26, 21, A[3])
    c.px(26, 25, A[3])
    c.px(4, 27, A[0])
    c.px(27, 27, A[0])

    return c.img


def make_copper_measuring_pitchers():
    c = PixelCanvas(32, 32)
    P = PAL["pavement"]
    A = PAL["aka"]
    CW = PAL["coolwhite"]

    # Contact shadow under taller copper pitcher
    c.hline(9, 23, 29, P[0])
    c.px(8, 29, P[1])
    c.px(24, 29, P[1])
    c.hline(11, 20, 30, P[0])
    c.px(10, 30, P[1])
    c.px(21, 30, P[1])

    def copper_col(x):
        if x == 8:
            return A[4]
        if x == 9:
            return A[6]
        if x in (10, 11):
            return A[7]
        if x in (12, 13):
            return A[6]
        if x in (14, 15, 16):
            return A[5]
        if x in (17, 18):
            return A[4]
        if x in (19, 20):
            return A[2]
        return A[3]

    def pale_col(x):
        if x in (7, 22):
            return CW[0]
        if x == 8:
            return CW[3]
        if x == 9:
            return CW[4]
        if x in (10, 11):
            return CW[5]
        if x in (12, 13, 14):
            return CW[4]
        if x in (15, 16, 17):
            return CW[3]
        if x in (18, 19):
            return CW[2]
        return CW[1]

    # 1. Outer taller copper pitcher collar, belly, and curved base (y=13..29)
    for y in range(13, 30):
        if y in (13, 14, 27):
            x_left, x_right = 8, 21
        elif 15 <= y <= 26:
            x_left, x_right = 7, 22
        elif y == 28:
            x_left, x_right = 8, 21
        else:
            x_left, x_right = 10, 19

        for x in range(x_left, x_right + 1):
            if y == 29 or (y == 28 and (x <= 9 or x >= 20)):
                c.px(x, y, A[0])
            elif x == x_left or x == x_right:
                c.px(x, y, A[0])
            else:
                col = copper_col(x)
                if x_right == 21 and x == 20:
                    col = A[2]
                c.px(x, y, col)

    # 2. Three broad pale measuring bands across the taller front belly
    for y_base in (16, 17, 20, 21, 24, 25):
        for x in range(7, 23):
            dy = 1 if 10 <= x <= 19 else 0
            c.px(x, y_base + dy, pale_col(x))

    # 3. Outer pitcher's back rim & dark mouth cavity around nested pitcher
    c.hline(10, 19, 10, A[0])
    c.px(9, 11, A[0])
    c.px(20, 11, A[0])
    c.px(8, 12, A[0])
    c.px(21, 12, A[0])
    c.rect(9, 11, 20, 13, A[1])
    c.px(9, 12, A[0])
    c.px(20, 12, A[0])

    # 4. Outer pitcher's squared handle on the right (x=22..29, y=14..24)
    c.hline(23, 28, 14, A[0])
    c.hline(22, 26, 15, A[6])
    c.hline(27, 28, 15, A[5])
    c.px(29, 15, A[0])
    c.hline(23, 26, 16, A[0])

    for y in range(16, 23):
        c.px(27, y, A[0])
        c.px(28, y, A[5] if y <= 19 else A[4])
        c.px(29, y, A[0])

    c.hline(23, 26, 22, A[0])
    c.px(22, 23, A[2])
    c.hline(23, 28, 23, A[3])
    c.px(29, 23, A[0])
    c.hline(23, 28, 24, A[0])

    # 5. Inner smaller graduated copper pitcher nested inside the outer pitcher (y=2..13)
    # Upper cylindrical copper body (x=10..19, y=5..13)
    c.vline(10, 4, 12, A[0])
    c.vline(19, 4, 12, A[0])
    inner_cols = {
        11: A[5], 12: A[7], 13: A[7], 14: A[6],
        15: A[6], 16: A[5], 17: A[4], 18: A[2],
    }
    for y in range(6, 14):
        for x in range(11, 19):
            c.px(x, y, inner_cols[x])

    # Inner pitcher's 3/4 elliptical open mouth (y=2..6, x=10..19)
    c.hline(12, 17, 2, A[0])
    c.px(11, 3, A[0])
    c.hline(12, 15, 3, A[5])
    c.hline(16, 17, 3, A[4])
    c.px(18, 3, A[0])

    for y in (4, 5):
        c.hline(11, 14, y, A[1])
        c.hline(15, 16, y, A[2])
        c.hline(17, 18, y, A[3])

    c.px(11, 5, A[6])
    c.px(18, 5, A[4])
    c.hline(12, 15, 6, A[7])
    c.hline(16, 17, 6, A[6])
    c.px(12, 7, A[5])
    c.hline(13, 16, 7, A[4])
    c.px(17, 7, A[3])

    # Inner pitcher's offset pointed lip (10 o'clock / upper-left, x=6..10, y=3..6)
    inner_lip = [
        (7, 3, A[0]), (8, 3, A[0]), (9, 3, A[6]), (10, 3, A[6]),
        (6, 4, A[0]), (7, 4, A[7]), (8, 4, A[1]), (9, 4, A[1]), (10, 4, A[1]),
        (7, 5, A[0]), (8, 5, A[6]), (9, 5, A[7]), (10, 5, A[7]),
        (8, 6, A[0]), (9, 6, A[0]), (10, 6, A[5]),
    ]
    for lx, ly, lcol in inner_lip:
        c.px(lx, ly, lcol)

    # Inner pitcher's smaller squared handle (upper-right, x=19..25, y=3..10)
    c.hline(20, 24, 3, A[0])
    c.hline(19, 23, 4, A[6])
    c.px(24, 4, A[5])
    c.px(25, 4, A[0])
    c.hline(20, 23, 5, A[0])
    c.px(24, 5, A[5])
    c.px(25, 5, A[0])

    for y in (6, 7):
        c.px(23, y, A[0])
        c.px(24, y, A[4])
        c.px(25, y, A[0])

    c.hline(20, 23, 8, A[0])
    c.px(24, 8, A[3])
    c.px(25, 8, A[0])
    c.px(19, 9, A[2])
    c.hline(20, 24, 9, A[3])
    c.px(25, 9, A[0])
    c.hline(20, 24, 10, A[0])

    # 6. Outer pitcher's front rim arc & offset pointed lip (7:30 o'clock / front-left)
    c.px(9, 13, A[6])
    c.hline(10, 14, 14, A[7])
    c.hline(15, 18, 14, A[6])
    c.px(19, 14, A[5])
    c.px(20, 13, A[5])

    c.px(10, 15, A[5])
    c.hline(11, 15, 15, A[4])
    c.hline(16, 19, 15, A[3])

    outer_lip = [
        (6, 11, A[0]), (7, 11, A[0]), (8, 11, A[6]),
        (4, 12, A[0]), (5, 12, A[0]), (6, 12, A[7]), (7, 12, A[1]), (8, 12, A[1]), (9, 12, A[1]),
        (3, 13, A[0]), (4, 13, A[7]), (5, 13, A[1]), (6, 13, A[1]), (7, 13, A[7]), (8, 13, A[7]), (9, 13, A[6]),
        (4, 14, A[0]), (5, 14, A[6]), (6, 14, A[7]), (7, 14, A[6]), (8, 14, A[5]),
        (5, 15, A[0]), (6, 15, A[0]), (7, 15, A[0]),
    ]
    for lx, ly, lcol in outer_lip:
        c.px(lx, ly, lcol)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bandage-roll-hamper": make_bandage_roll_hamper(),
        "fa-buried-sand-flasks": make_buried_sand_flasks(),
        "fa-copper-measuring-pitchers": make_copper_measuring_pitchers(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()