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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_reed_surf_sled() -> Image.Image:
    """48x32: Two fat bundles of golden reeds lashed side by side,
    tips curling up together at the nose, cut ends forming a broad square stern."""
    c = SpriteCanvas(48, 32)
    Y = PAL["yellow"]
    S = PAL["straw"]
    W = PAL["wood"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]
    rng = random.Random(101)

    # 1. Soft opaque contact shadow under hull, prow lift, and square stern
    c.hline(12, 45, 27, INK[0])
    c.hline(14, 44, 28, PAV[0])
    c.hline(18, 41, 28, INK[0])
    c.hline(9, 13, 25, PAV[0])
    c.hline(10, 14, 26, PAV[0])
    c.hline(12, 15, 26, INK[0])
    c.put(45, 26, INK[0])
    c.put(46, 26, PAV[0])
    c.put(46, 25, PAV[0])

    # 2. Main side-by-side double reed hull (x = 13..41)
    lashing_cols = {18, 19, 27, 28, 36, 37}
    for x in range(13, 42):
        cinch = 1 if x in lashing_cols else 0
        if x == 13:
            y_top, y_seam, y_bot = 8, 15, 25
        elif x == 14:
            y_top, y_seam, y_bot = 9, 16, 25
        else:
            y_top = 9 + cinch
            y_seam = 16
            y_bot = 26 - cinch

        # Back (upper/farther) fat golden reed bundle: top plane clearly visible
        c.put(x, y_top, Y[0])
        for y in range(y_top + 1, y_seam):
            rel = y - (y_top + 1)
            if rel == 0:
                col = Y[5] if (x < 35 and (x % 5 != 0)) else Y[4]
            elif rel == 1:
                col = S[4] if (x + y) % 4 == 0 else Y[4]
            elif rel == 2:
                col = S[3] if (x * 3 + y) % 5 == 0 else Y[3]
            elif rel == 3:
                col = Y[3] if x < 33 else Y[2]
            elif rel == 4:
                col = S[2] if (x + y) % 3 == 0 else Y[2]
            else:
                col = Y[1]
            c.put(x, y, col)

        # Deep valley seam between the two parallel bundles
        c.put(x, y_seam, Y[0] if x % 2 == 0 else Y[1])

        # Front (lower/nearer) fat golden reed bundle: lit top crown + shaded front face
        c.put(x, y_bot, Y[0])
        span = y_bot - (y_seam + 1)
        for y in range(y_seam + 1, y_bot):
            rel = y - (y_seam + 1)
            if rel == 0:
                col = Y[4] if x < 37 else Y[3]
            elif rel == 1:
                col = Y[5] if (x < 34 and (x % 4 != 2)) else Y[4]
            elif rel == 2:
                col = S[4] if (x + 2) % 5 == 0 else Y[4]
            elif rel == 3:
                col = Y[3]
            elif rel == 4:
                col = S[2] if (x + y) % 4 == 0 else Y[2]
            elif rel == 5:
                col = Y[2] if (x % 3 != 0 and x < 35) else Y[1]
            elif rel >= span - 2:
                col = Y[1]
            else:
                col = S[1] if rng.random() < 0.35 else Y[1]
            c.put(x, y, col)

    # Extra reed stalk highlights & strand grooves for crisp 1x readability
    for x in (15, 16, 21, 22, 23, 30, 31, 32):
        c.put(x, 10, Y[5])
        c.put(x, 18, Y[5])
    for x in (20, 24, 25, 33, 34, 38):
        c.put(x, 13, S[2])
        c.put(x, 21, S[2])
        c.put(x, 23, Y[1])

    # 3. Upturned nose where both bundles taper and curl up together (x = 3..12)
    prow_hull = {
        12: (9, 24, 15),
        11: (9, 23, 15),
        10: (8, 22, 14),
        9: (8, 21, 13),
        8: (2, 20, 12),
        7: (2, 19, 10),
        6: (3, 18, 8),
        5: (4, 16, 8),
        4: (6, 14, 9),
        3: (8, 12, 10),
    }
    for x, (yt, yb, y_sm) in prow_hull.items():
        for y in range(yt, yb + 1):
            is_border = (y == yt) or (y == yb) or (x == 3)
            if x == 4 and y in (6, 7, 13, 14):
                is_border = True
            if x == 5 and y in (4, 5, 15, 16):
                is_border = True
            if x == 6 and y in (3, 17, 18):
                is_border = True
            if x == 7 and y in (2, 19):
                is_border = True
            if x == 8 and y in (2, 20):
                is_border = True
            if is_border:
                c.put(x, y, Y[0])
            elif y == y_sm:
                c.put(x, y, Y[1] if x > 6 else Y[2])
            elif y < y_sm:
                # Upper/inner bundle sweeping up the curl
                if y <= yt + 2:
                    c.put(x, y, Y[5] if x <= 8 else Y[4])
                elif y <= yt + 4:
                    c.put(x, y, Y[4])
                else:
                    c.put(x, y, Y[3])
            else:
                # Near/front bundle sweeping up the outer curve of the prow
                dist_bot = yb - y
                if y == y_sm + 1:
                    c.put(x, y, Y[5] if x >= 6 else Y[4])
                elif dist_bot <= 2:
                    c.put(x, y, Y[1])
                elif dist_bot <= 4:
                    c.put(x, y, Y[2])
                else:
                    c.put(x, y, Y[4] if x <= 8 else Y[3])

    # Overhanging curled scroll tip (x = 9..11, y = 2..6) curling inward together
    curl_tip = {
        9: (2, 6),
        10: (3, 6),
        11: (4, 6),
    }
    for x, (yt, yb) in curl_tip.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or (x == 11 and y in (4, 5, 6)):
                c.put(x, y, Y[0])
            elif y == yt + 1:
                c.put(x, y, Y[5] if x == 9 else Y[4])
            else:
                c.put(x, y, Y[3] if x == 9 else Y[2])
    # Inner scroll spiral crease and twin-tip seam inside the curl
    c.put(8, 6, Y[0])
    c.put(8, 7, Y[0])
    c.put(9, 7, Y[0])
    c.put(7, 5, Y[2])
    c.put(8, 4, Y[2])
    c.put(9, 4, Y[1])
    c.put(10, 5, Y[1])

    # 4. Broad square stern formed by the two fat cut bundle ends (x = 40..45)
    # Back bundle cut end cross-section (x = 40..44, y = 9..16)
    for y in range(9, 17):
        for x in range(40, 45):
            if y in (9, 16) and x in (40, 44):
                continue
            is_rim = (
                y in (9, 16)
                or x in (40, 44)
                or (y in (10, 15) and x in (40, 44))
            )
            if is_rim:
                c.put(x, y, Y[0])
            else:
                # Stippled cut reed stalks on end-grain face
                pattern = (x * 3 + y * 5) % 4
                if pattern == 0:
                    c.put(x, y, Y[1])
                elif pattern == 1:
                    c.put(x, y, S[2])
                elif pattern == 2:
                    c.put(x, y, Y[3])
                else:
                    c.put(x, y, Y[2])

    # Front bundle cut end cross-section (x = 41..45, y = 17..26)
    for y in range(17, 27):
        for x in range(41, 46):
            if y in (17, 26) and x in (41, 45):
                continue
            is_rim = (
                y in (17, 26)
                or x in (41, 45)
                or (y in (18, 25) and x in (41, 45))
            )
            if is_rim:
                c.put(x, y, Y[0])
            else:
                pattern = (x * 5 + y * 3) % 4
                if pattern == 0:
                    c.put(x, y, Y[1])
                elif pattern == 1:
                    c.put(x, y, S[1])
                elif pattern == 2:
                    c.put(x, y, Y[3])
                else:
                    c.put(x, y, Y[2])

    # 5. Sturdy hemp rope lashings binding the two bundles side by side
    for lx in (18, 27, 36):
        # Upper bundle wrap
        c.put(lx, 10, W[0])
        c.put(lx + 1, 10, W[0])
        for y in range(11, 16):
            c.put(lx, y, W[5] if y <= 12 else (W[4] if y == 13 else W[2]))
            c.put(lx + 1, y, W[3] if y <= 12 else (W[2] if y == 13 else W[1]))
        # Center figure-eight cross-lashing knot in the valley between bundles
        c.hline(lx - 1, lx + 2, 16, W[0])
        c.put(lx, 16, W[4])
        c.put(lx + 1, 16, W[2])
        c.put(lx - 1, 15, W[1])
        c.put(lx + 2, 17, W[1])
        # Front bundle wrap
        for y in range(17, 25):
            if y == 17:
                c.put(lx, y, W[5])
                c.put(lx + 1, y, W[3])
            elif y <= 19:
                c.put(lx, y, W[4])
                c.put(lx + 1, y, W[3])
            elif y <= 22:
                c.put(lx, y, W[3])
                c.put(lx + 1, y, W[2])
            else:
                c.put(lx, y, W[1])
                c.put(lx + 1, y, W[0])
        c.put(lx, 25, W[0])
        c.put(lx + 1, 25, W[0])

    # Centerline marline stitches along the valley showing side-by-side binding
    for sx in (15, 23, 32, 39):
        c.put(sx, 15, W[2])
        c.put(sx, 16, W[4])
        c.put(sx + 1, 16, W[1])
        c.put(sx + 1, 17, W[0])

    # Diagonal prow lashing binding the rising nose bundles
    prow_rope = [(9, 9), (9, 10), (10, 11), (10, 12), (10, 13), (11, 14),
                 (11, 15), (11, 16), (11, 17), (12, 18), (12, 19), (12, 20), (12, 21), (12, 22)]
    for rx, ry in prow_rope:
        c.put(rx, ry, W[4] if ry < 15 else W[2])
        c.put(rx + 1, ry, W[2] if ry < 16 else W[1])
    c.put(9, 8, W[0])
    c.put(12, 23, W[0])
    c.put(10, 14, W[5])

    # Tight tip lashing near the curled reed tips
    for rx, ry, col in [
        (5, 6, W[4]), (6, 6, W[5]), (7, 6, W[3]),
        (5, 7, W[2]), (6, 7, W[3]), (7, 7, W[1]),
        (4, 7, W[0]), (7, 5, W[0]),
    ]:
        c.put(rx, ry, col)

    return c.img


def draw_galley_pie_safe() -> Image.Image:
    """32x32: A low blue chest has a round brass viewing port in its domed lid,
    revealing a golden pie beneath, and a broad brass clasp folds over the front."""
    c = SpriteCanvas(32, 32)
    B = PAL["blue"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    W = PAL["wood"]
    GL = PAL["glass"]
    CW = PAL["coolwhite"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Soft opaque contact shadow (y = 28..29)
    c.hline(3, 28, 28, INK[0])
    c.put(29, 28, PAV[0])
    c.hline(4, 28, 29, PAV[0])
    c.hline(8, 23, 29, INK[0])
    c.put(29, 27, PAV[0])

    # 2. Domed blue lid (top plane: y = 3..13, 11px tall out of 25px total chest height = 44%)
    dome_bounds = {
        3: (8, 23),
        4: (6, 25),
        5: (4, 27),
        6: (3, 28),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
    }
    for y, (x0, x1) in dome_bounds.items():
        for x in range(x0, x1 + 1):
            is_outline = (
                x == x0
                or x == x1
                or y == 3
                or (y == 4 and x in (6, 7, 24, 25))
                or (y == 5 and x in (4, 5, 26, 27))
                or (y == 6 and x in (3, 28))
            )
            if is_outline:
                c.put(x, y, B[0])
            else:
                # 3/4 top-left dome lighting across curved blue wood/enamel lid
                if y == 13:
                    col = B[2] if x < 18 else B[1]
                elif y == 12:
                    col = B[3] if x < 16 else B[2]
                elif y <= 5:
                    col = B[5] if x < 17 else (B[4] if x < 22 else B[3])
                elif y <= 8:
                    if x < 11:
                        col = B[5] if (x + y < 15) else B[4]
                    elif x < 22:
                        col = B[4] if y <= 7 else B[3]
                    elif x < 26:
                        col = B[3]
                    else:
                        col = B[2]
                else:
                    if x < 9:
                        col = B[4]
                    elif x < 21:
                        col = B[3]
                    elif x < 26:
                        col = B[2]
                    else:
                        col = B[1]
                c.put(x, y, col)

    # Subtle curved end-ribs on the domed lid
    for y in range(5, 13):
        c.put(6, y, B[4] if y < 9 else B[2])
        c.put(7, y, B[2] if y < 10 else B[1])
        c.put(24, y, B[2] if y < 9 else B[1])
        c.put(25, y, B[3] if y < 8 else B[2])

    # Lid-to-body seam at y = 14
    c.hline(3, 28, 14, B[0])

    # 3. Low blue chest front face & corner feet (y = 15..27, x = 4..27)
    for y in range(15, 26):
        c.put(4, y, B[0])
        c.put(27, y, B[0])
        for x in range(5, 27):
            if y == 15:
                # Overhang shadow under domed lid
                c.put(x, y, B[1])
            elif y == 25:
                c.put(x, y, B[0] if 9 <= x <= 22 else B[1])
            elif x in (5, 6):
                c.put(x, y, B[4] if (x == 5 and y < 21) else B[3])
            elif x in (25, 26):
                c.put(x, y, B[2] if x == 25 else B[1])
            else:
                c.put(x, y, B[2] if x < 19 else B[1])

    # Squat corner feet (x = 4..8 and x = 23..27, y = 25..27)
    for fx0, fx1, lit in [(4, 8, True), (23, 27, False)]:
        c.hline(fx0, fx1, 27, B[0])
        c.put(fx0, 26, B[0])
        c.put(fx1, 26, B[0])
        for x in range(fx0 + 1, fx1):
            c.put(x, 25, B[3] if lit else B[2])
            c.put(x, 26, B[2] if lit else B[1])
    # Under-chest shadow gap between feet
    c.hline(9, 22, 26, INK[0])
    c.hline(9, 22, 27, INK[0])

    # Recessed ventilated pie-safe front panels flanking the central clasp
    # Left panel (x = 7..11, y = 17..23)
    c.hline(7, 11, 17, B[1])
    c.vline(7, 17, 23, B[1])
    c.hline(8, 11, 23, B[3])
    c.rect(8, 18, 11, 22, B[2])
    c.hline(8, 10, 19, B[0])
    c.hline(8, 10, 20, B[3])
    c.hline(8, 10, 21, B[0])
    c.hline(8, 10, 22, B[3])

    # Right panel (x = 20..24, y = 17..23)
    c.hline(20, 24, 17, B[0])
    c.vline(20, 17, 23, B[1])
    c.hline(21, 24, 23, B[2])
    c.rect(21, 18, 24, 22, B[1])
    c.hline(21, 23, 19, B[0])
    c.hline(21, 23, 20, B[2])
    c.hline(21, 23, 21, B[0])
    c.hline(21, 23, 22, B[2])

    # 4. Round brass viewing port in the domed lid (x = 9..22, y = 4..11)
    # Cast shadow of brass bezel onto blue dome
    c.hline(13, 19, 12, B[1])
    c.put(22, 9, B[1])
    c.put(21, 10, B[1])

    # Outer brass bezel outline & metallic shaded ring (14x8 foreshortened circle)
    port_rows = {
        4: (13, 18),
        5: (11, 20),
        6: (9, 22),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (11, 20),
        11: (13, 18),
    }
    for y, (x0, x1) in port_rows.items():
        for x in range(x0, x1 + 1):
            is_outer = (
                y in (4, 11)
                or x in (x0, x1)
                or (y in (5, 10) and x in (11, 12, 19, 20) and (x in (11, 20)))
            )
            if is_outer:
                c.put(x, y, Y[0])
            else:
                if y == 5:
                    c.put(x, y, Y[5] if x <= 16 else Y[4])
                elif y == 10:
                    c.put(x, y, Y[2] if x <= 15 else Y[1])
                elif x == 10:
                    c.put(x, y, Y[5] if y <= 7 else Y[4])
                elif x == 21:
                    c.put(x, y, Y[2] if y <= 7 else Y[1])
                else:
                    c.put(x, y, Y[3])

    # Clean bevel corners on the oval bezel
    c.put(10, 5, Y[0])
    c.put(21, 5, Y[0])
    c.put(10, 10, Y[0])
    c.put(21, 10, Y[0])

    # Tiny brass rivets on bezel
    c.put(12, 5, Y[5])
    c.put(19, 5, Y[4])
    c.put(12, 10, Y[3])
    c.put(19, 10, Y[1])

    # Inner viewing window (x = 11..20, y = 6..9) revealing a golden lattice pie beneath
    window_rows = {
        6: (12, 19),
        7: (11, 20),
        8: (11, 20),
        9: (12, 19),
    }
    for y, (wx0, wx1) in window_rows.items():
        for x in range(wx0, wx1 + 1):
            if y == 6 and x in (12, 19):
                # Deep recessed shadow under upper bezel lip
                c.put(x, y, W[0])
            elif y == 6:
                # Top dark interior rim + upper scalloped golden pie crust
                c.put(x, y, W[0] if x in (13, 18) else O[3])
            elif x == wx0 or x == wx1:
                # Crimped golden pie crust edge visible around the pie
                c.put(x, y, Y[4] if x < 16 else O[3])
            elif y == 9 and x in (13, 18):
                c.put(x, y, O[4])
            else:
                # Baked golden-amber lattice crust over caramelized filling
                if (x + y) % 2 == 0:
                    c.put(x, y, O[5] if x <= 16 else O[4])
                else:
                    c.put(x, y, O[2] if y == 7 else O[1])

    # Bright golden crust highlights & crisp diagonal glass reflection glint
    c.put(14, 7, Y[4])
    c.put(16, 7, O[5])
    c.put(15, 8, O[5])
    c.put(17, 8, O[4])
    c.put(14, 9, Y[4])
    c.put(16, 9, O[4])
    # Glass glint at top-left of port glass without obscuring the pie
    c.put(13, 7, CW[5])
    c.put(12, 8, GL[5])

    # 5. Broad brass clasp folding over the front (x = 12..19, y = 12..22)
    # Drop shadow cast by broad clasp onto chest front
    c.vline(20, 15, 22, B[0])
    c.hline(13, 19, 23, B[0])

    # Anchor plate on front slope of domed lid (y = 12..13)
    c.hline(12, 19, 12, Y[0])
    c.put(12, 13, Y[0])
    c.put(19, 13, Y[0])
    for x in range(13, 19):
        c.put(x, 13, Y[4] if x < 17 else Y[3])

    # Crisp 90-degree brass fold over the lid seam (y = 14..15)
    c.put(12, 14, Y[0])
    c.put(19, 14, Y[0])
    for x in range(13, 19):
        c.put(x, 14, Y[5] if x < 18 else Y[4])
    c.put(12, 15, Y[0])
    c.put(19, 15, Y[0])
    for x in range(13, 19):
        c.put(x, 15, Y[4] if x < 17 else Y[3])

    # Broad front hasp plate hanging down chest face (y = 16..22)
    for y in range(16, 22):
        c.put(12, y, Y[0])
        c.put(19, y, Y[0])
        for x in range(13, 19):
            if x == 13:
                col = Y[4] if y < 20 else Y[3]
            elif x == 18:
                col = Y[2] if y < 20 else Y[1]
            else:
                col = Y[3] if y < 19 else Y[2]
            c.put(x, y, col)
    # Beveled bottom edge of broad clasp
    c.put(12, 21, B[2])
    c.put(19, 21, B[0])
    c.put(13, 21, Y[0])
    c.put(18, 21, Y[0])
    c.hline(13, 18, 22, Y[0])

    # Raised central staple / turn-latch detail on the broad brass clasp
    c.rect(15, 17, 16, 19, Y[0])
    c.put(15, 17, Y[5])
    c.put(15, 18, Y[4])
    c.put(16, 18, Y[1])
    c.put(14, 16, Y[5])
    c.put(17, 16, Y[2])

    return c.img


def draw_boarding_pass_drum() -> Image.Image:
    """32x32: A cream ticket roll sits between two upright blue wooden discs
    on a squat iron base, feeding a broad blank strip over the notched front lip."""
    c = SpriteCanvas(32, 32)
    CR = PAL["cream"]
    B = PAL["blue"]
    ST = PAL["steel"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Soft opaque contact shadow under squat iron base (y = 28..29)
    c.hline(3, 28, 28, INK[0])
    c.put(29, 28, PAV[0])
    c.hline(4, 28, 29, PAV[0])
    c.hline(8, 23, 29, INK[0])
    c.put(29, 27, PAV[0])

    # 2. Squat iron base back/deck & side axle brackets (x = 3..28, y = 16..27)
    # Top feed bed of the squat iron base (3/4 top plane: y = 16..19)
    c.hline(4, 27, 16, ST[0])
    for y in range(17, 20):
        c.put(4, y, ST[0])
        c.put(27, y, ST[0])
        for x in range(5, 27):
            if x < 10:
                c.put(x, y, ST[5] if (x <= 6 and y == 17) else ST[4])
            elif x > 21:
                c.put(x, y, ST[3] if x < 25 else ST[2])
            else:
                c.put(x, y, ST[2])

    # Squat cast-iron lower housing & wide flange feet (y = 21..27)
    for y in range(21, 27):
        c.put(3, y, ST[0])
        c.put(28, y, ST[0])
        for x in range(4, 28):
            if y == 26:
                c.put(x, y, ST[0] if 9 <= x <= 22 else (ST[2] if x < 16 else ST[1]))
            elif x == 4:
                c.put(x, y, ST[4] if y <= 23 else ST[3])
            elif x == 27:
                c.put(x, y, ST[1])
            elif x < 11:
                c.put(x, y, ST[3] if y <= 23 else ST[2])
            elif x > 20:
                c.put(x, y, ST[2] if y <= 22 else ST[1])
            else:
                c.put(x, y, ST[1])

    # Squat bolted corner feet (x = 3..8 and x = 23..28, y = 26..27)
    c.hline(3, 8, 27, ST[0])
    c.hline(23, 28, 27, ST[0])
    c.put(8, 26, ST[0])
    c.put(23, 26, ST[0])
    c.put(5, 25, ST[5])
    c.put(6, 25, ST[1])
    c.put(25, 25, ST[3])
    c.put(26, 25, ST[0])
    # Dark recess under center of squat iron base
    c.hline(9, 22, 27, INK[0])

    # 3. Notched front lip of the squat iron base (y = 19..22, x = 3..28)
    # Raised outer lip shoulders (x = 3..7 on left, x = 24..28 on right)
    c.put(3, 20, ST[0])
    c.put(28, 20, ST[0])
    for x in range(4, 8):
        c.put(x, 19, ST[0])
        c.put(x, 20, ST[6] if x <= 5 else ST[5])
        c.put(x, 21, ST[3])
        c.put(x, 22, ST[1])
    for x in range(24, 28):
        c.put(x, 19, ST[0])
        c.put(x, 20, ST[4] if x <= 25 else ST[3])
        c.put(x, 21, ST[2])
        c.put(x, 22, ST[0])

    # Small guide notch serrations on the outer lip shoulders
    c.put(6, 20, ST[1])
    c.put(25, 20, ST[1])

    # Deep machined central feed notch cut into the front iron lip (x = 8..23):
    # Visible recessed notch walls & stepped floor flanking the emerging paper strip
    c.vline(8, 19, 21, ST[0])
    c.vline(23, 19, 21, ST[0])
    for x in (9, 10):
        c.put(x, 19, ST[1])
        c.put(x, 20, ST[0])
        c.put(x, 21, ST[4])
        c.put(x, 22, ST[1])
    for x in (21, 22):
        c.put(x, 19, ST[1])
        c.put(x, 20, ST[0])
        c.put(x, 21, ST[3])
        c.put(x, 22, ST[0])

    # 4. Outer iron axle stanchions cradling the drum (x = 3..4 and x = 27..28, y = 9..17)
    for y in range(9, 18):
        c.put(3, y, ST[0])
        c.put(4, y, ST[4] if y < 14 else ST[3])
        c.put(27, y, ST[2] if y < 14 else ST[1])
        c.put(28, y, ST[0])
    c.put(4, 9, ST[0])
    c.put(27, 9, ST[0])
    # Axle hub bolts
    c.put(4, 10, ST[6])
    c.put(4, 11, ST[2])
    c.put(27, 10, ST[4])
    c.put(27, 11, ST[0])

    # 5. Cream ticket roll sitting between the two discs (x = 10..21, y = 4..16)
    c.hline(10, 21, 4, CR[0])
    for y in range(5, 16):
        for x in range(10, 22):
            if y == 5:
                col = CR[5] if x < 18 else CR[4]
            elif y in (6, 7):
                col = CR[6] if x < 18 else (CR[5] if x < 20 else CR[4])
            elif y == 8:
                col = CR[5] if x < 19 else CR[4]
            elif y == 9:
                # Subtle wound paper layer line
                col = CR[4] if (x % 3 == 0) else (CR[5] if x < 17 else CR[4])
            elif y in (10, 11):
                col = CR[4] if x < 19 else CR[3]
            elif y == 12:
                col = CR[3] if (x % 4 != 1) else CR[2]
            elif y == 13:
                col = CR[3] if x < 17 else CR[2]
            elif y == 14:
                col = CR[2] if x < 18 else CR[1]
            else:
                col = CR[1]
            # Slight inner rim shadow right next to the upright wooden discs
            if x == 21 and y >= 7:
                col = CR[2] if y < 12 else CR[1]
            c.put(x, y, col)
    # Dark under-cylinder shadow crease before the flat strip feeds forward
    c.hline(10, 21, 16, CR[0])

    # 6. Two upright blue wooden discs framing the cream roll (x = 5..9 and x = 22..26, y = 3..18)
    for dx0, dx1, is_left in [(5, 9, True), (22, 26, False)]:
        # Rounded top & bottom disc arcs (3px -> 5px -> 3px)
        c.hline(dx0 + 1, dx1 - 1, 3, B[0])
        c.hline(dx0 + 1, dx1 - 1, 18, B[0])
        c.put(dx0, 4, B[0])
        c.put(dx1, 4, B[0])
        c.put(dx0, 17, B[0])
        c.put(dx1, 17, B[0])
        for x in range(dx0 + 1, dx1):
            c.put(x, 4, B[5] if (is_left or x == dx0 + 1) else B[4])
            c.put(x, 17, B[1])

        for y in range(5, 17):
            c.put(dx0, y, B[0])
            c.put(dx1, y, B[0])
            for x in range(dx0 + 1, dx1):
                if y <= 7:
                    col = B[5] if (is_left and x == dx0 + 1) else B[4]
                elif y <= 11:
                    col = B[4] if (x == dx0 + 1 and y <= 9) else B[3]
                elif y <= 14:
                    col = B[2] if (not is_left and x == dx1 - 1) else (B[3] if y == 12 else B[2])
                else:
                    col = B[1]
                # Subtle painted wood-grain join lines across the upright discs
                if y in (8, 13) and x == dx0 + 2:
                    col = B[2] if y == 8 else B[1]
                c.put(x, y, col)

    # 7. Broad blank cream strip feeding forward over the notched front lip (x = 11..20, y = 17..25)
    # Top horizontal run emerging from under the roll across the feed deck (y = 17..19)
    for y in range(17, 20):
        c.put(11, y, CR[0])
        c.put(20, y, CR[0])
        for x in range(12, 20):
            if y == 17:
                c.put(x, y, CR[4] if x < 18 else CR[3])
            else:
                c.put(x, y, CR[5] if x < 18 else CR[4])

    # Crisp lit bend where the broad blank strip folds over the notched front lip (y = 20)
    c.put(11, 20, CR[0])
    c.put(20, 20, CR[0])
    for x in range(12, 20):
        c.put(x, 20, CR[6] if x < 19 else CR[5])

    # Vertical/angled hanging blank strip draping over the front lip (y = 21..25)
    for y in range(21, 25):
        c.put(11, y, CR[0])
        c.put(20, y, CR[0])
        for x in range(12, 20):
            if y == 21:
                col = CR[6] if x < 16 else CR[5]
            elif y in (22, 23):
                col = CR[5] if x < 18 else CR[4]
            else:
                col = CR[4] if x < 18 else CR[3]
            c.put(x, y, col)
    # Clean square tear edge at bottom of blank strip + cast shadow on iron front
    c.hline(11, 20, 25, CR[0])
    c.hline(12, 21, 26, ST[0])
    c.vline(21, 22, 26, ST[0])

    return c.img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-reed-surf-sled", (48, 32), draw_reed_surf_sled()),
        ("fa-harbor-galley-pie-safe", (32, 32), draw_galley_pie_safe()),
        ("fa-harbor-boarding-pass-drum", (32, 32), draw_boarding_pass_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()