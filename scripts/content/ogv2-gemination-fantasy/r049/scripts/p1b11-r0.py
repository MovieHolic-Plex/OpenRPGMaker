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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def stamp(self, ox, oy, grid, cmap):
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch in cmap and cmap[ch] is not None:
                    self.px(ox + dx, oy + dy, cmap[ch])


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def build_barnacle_barrel_drum():
    c = SpriteCanvas(32, 32)
    blue = PAL["blue"]
    steel = PAL["steel"]
    cw = PAL["coolwhite"]
    white = PAL["white"]
    stone = PAL["stone"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground plane
    for y in range(27, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.5
            ny = (y - 28.7) / 2.1
            d = nx * nx + ny * ny
            if d <= 0.55:
                c.px(x, y, ink[0])
            elif d <= 1.0:
                c.px(x, y, asphalt[0])

    # 2. Broad blue steel drum body (x=4..27)
    cx = 15.5
    rx = 11.6
    for x in range(4, 28):
        dx = (x - cx) / rx
        root = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_start = int(round(8.8))
        y_bot = int(round(23.0 + 4.1 * root))

        # Base horizontal cylinder shading (light from top-left)
        if x in (4, 27):
            base_idx = 0
        elif x == 5:
            base_idx = 2
        elif x == 6:
            base_idx = 3
        elif x in (7, 8, 9, 10):
            base_idx = 4
        elif x in (11, 12, 13, 14):
            base_idx = 3
        elif x in (15, 16, 17, 18, 19):
            base_idx = 2
        elif x in (20, 21, 22, 23, 24):
            base_idx = 1
        else:
            base_idx = 1

        c_off = int(round(3.7 * root))
        rib1 = 14 + c_off
        rib2 = 18 + c_off

        for y in range(y_start, y_bot + 1):
            if x in (4, 27) or y == y_bot or (x == 26 and y >= y_bot - 1):
                col = blue[0]
            else:
                idx = base_idx
                # Specular vertical band on upper-left cylinder
                if x in (8, 9) and y < rib2:
                    idx = min(5, idx + 1)
                # Horizontal drum corrugation ribs
                if y == rib1 - 1 or y == rib2 - 1:
                    idx = min(5, idx + 1)
                elif y == rib1 or y == rib2:
                    idx = max(0, idx - 1)
                # Rolled bottom steel-blue chime lip
                if y == y_bot - 1 and 6 <= x <= 24:
                    idx = min(5, base_idx + (1 if x < 15 else 0))
                if x >= 25 and y > rib1:
                    idx = max(0, idx - 1)
                col = blue[idx]
            c.px(x, y, col)

    # 3. Three low feet (left, front-center, right)
    # Left low foot
    left_foot = [
        ".00.",
        "0430",
        "0530",
        "0420",
    ]
    c.stamp(4, 26, left_foot, {"0": steel[0], "2": steel[2], "3": steel[3], "4": steel[4], "5": steel[5]})

    # Right low foot
    right_foot = [
        ".00.",
        "0310",
        "0320",
        "0210",
    ]
    c.stamp(24, 26, right_foot, {"0": steel[0], "1": steel[1], "2": steel[2], "3": steel[3]})

    # Front-center low foot
    center_foot = [
        "0000",
        "0430",
        "0520",
        "0310",
        ".00.",
    ]
    c.stamp(14, 26, center_foot, {"0": steel[0], "1": steel[1], "2": steel[2], "3": steel[3], "4": steel[4], "5": steel[5]})

    # 4. Silver playing surface top plane (cx=15.5, cy=8.8, rx=11.6, ry=5.2 -> y=4..14)
    cy_top = 8.8
    ry_top = 5.2
    in_top = set()
    for y in range(3, 16):
        for x in range(3, 29):
            nx = (x - cx) / rx
            ny = (y - cy_top) / ry_top
            if nx * nx + ny * ny <= 1.0:
                in_top.add((x, y))

    for (x, y) in in_top:
        is_edge = any((x + dx, y + dy) not in in_top for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - cx) / rx
        ny = (y - cy_top) / ry_top
        r2 = nx * nx + ny * ny

        if is_edge:
            c.px(x, y, steel[0])
        elif r2 >= 0.72:
            # Raised rolled silver drum rim (convex: lit top-left, shaded bottom-right)
            light = -nx - ny
            if light > 0.45:
                c.px(x, y, cw[5])
            elif light > 0.0:
                c.px(x, y, steel[5])
            elif light > -0.5:
                c.px(x, y, steel[4])
            else:
                c.px(x, y, steel[2])
        else:
            # Sunken playing dish (concave: shaded upper-left slope, bright lower-right slope)
            pan_light = nx * 0.55 + ny * 0.85
            if pan_light < -0.35:
                c.px(x, y, steel[2])
            elif pan_light < 0.05:
                c.px(x, y, steel[3])
            elif pan_light < 0.38:
                c.px(x, y, steel[4])
            else:
                c.px(x, y, steel[5])

    # Inner dark groove inside the silver rolled rim
    for (x, y) in in_top:
        nx = (x - cx) / rx
        ny = (y - cy_top) / ry_top
        r2 = nx * nx + ny * ny
        if 0.60 <= r2 < 0.72 and ny < 0.15:
            c.px(x, y, steel[1] if nx < 0 else steel[2])

    # 5. Shallow hollowed playing bowls (steelpan note dishes)
    bowl_small = [
        ".12.",
        "1356",
        ".36.",
    ]
    bowl_map = {
        "1": steel[1],
        "2": steel[2],
        "3": steel[3],
        "5": steel[5],
        "6": cw[5],
    }
    c.stamp(14, 5, bowl_small, bowl_map)
    c.stamp(8, 7, bowl_small, bowl_map)
    c.stamp(20, 7, bowl_small, bowl_map)
    c.stamp(10, 10, bowl_small, bowl_map)
    c.stamp(18, 10, bowl_small, bowl_map)

    # Central bass shallow bowl
    bowl_center = [
        ".122.",
        "1346.",
        ".356.",
    ]
    c.stamp(13, 8, bowl_center, {"1": steel[1], "2": steel[2], "3": steel[3], "4": steel[4], "5": steel[6], "6": cw[5]})

    # 6. Front rim crusted with white barnacles
    # Cast shadow under barnacle clusters onto blue front face
    shadow_pts = [
        (6, 13), (7, 14), (8, 15), (9, 15), (10, 16), (11, 16), (12, 16),
        (13, 17), (14, 17), (15, 16), (16, 17), (17, 17), (18, 16),
        (19, 16), (20, 15), (21, 16), (22, 15), (23, 14), (24, 14), (25, 13),
    ]
    for sx, sy in shadow_pts:
        c.px(sx, sy, blue[0])

    b_large = [
        ".56.",
        "5042",
        "3421",
    ]
    b_med = [
        "652",
        "401",
        "21.",
    ]
    b_tiny = [
        "64",
        "31",
    ]
    b_map = {
        "0": stone[0],
        "1": white[0],
        "2": white[2],
        "3": white[3],
        "4": white[4],
        "5": white[5],
        "6": white[6],
    }

    # Overlapping calcareous barnacles clinging across front rim
    c.stamp(6, 11, b_tiny, b_map)
    c.stamp(8, 12, b_large, b_map)
    c.stamp(11, 13, b_med, b_map)
    c.stamp(13, 14, b_large, b_map)
    c.stamp(16, 13, b_large, b_map)
    c.stamp(19, 13, b_med, b_map)
    c.stamp(21, 12, b_large, b_map)
    c.stamp(24, 11, b_tiny, b_map)
    # Extra secondary barnacle buds on the cluster
    c.stamp(10, 14, b_tiny, b_map)
    c.stamp(15, 13, b_tiny, b_map)
    c.stamp(18, 14, b_tiny, b_map)

    return c.img


def build_pirate_sash_hamper():
    c = SpriteCanvas(32, 32)
    kuro = PAL["kuro"]
    red = PAL["red"]
    maple = PAL["maple"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under hamper and spilled sash tail
    c.hline(6, 25, 26, ink[0])
    c.hline(5, 26, 27, ink[0])
    c.hline(6, 25, 28, asphalt[0])
    # Contact shadow under forked sash on deck
    for sx in range(8, 21):
        c.px(sx, 29, asphalt[0])
    for sx in (8, 9, 10, 18, 19, 20):
        c.px(sx, 30, ink[0])

    # 2. Wide black wicker hamper body (front face y=14..26, x=4..27 tapering to 5..26)
    for y in range(14, 27):
        x_left = 4 if y < 21 else 5
        x_right = 27 if y < 21 else 26
        if y == 26:
            x_left, x_right = 6, 25

        for x in range(x_left, x_right + 1):
            if x in (x_left, x_right) or y == 26:
                c.px(x, y, kuro[0])
            elif y == 25:
                # Braided bottom base rim
                braid = (x % 3)
                if x < 14:
                    col = kuro[3] if braid == 0 else (kuro[2] if braid == 1 else kuro[1])
                else:
                    col = kuro[2] if braid == 0 else (kuro[1] if braid == 1 else kuro[0])
                c.px(x, y, col)
            elif y == 14:
                c.px(x, y, kuro[0])
            else:
                # Woven black wicker texture (2px courses, brick-staggered)
                course = (y - 15) // 2
                phase = (x + (course % 2) * 2) % 4
                is_upper = ((y - 15) % 2 == 0)

                if x < 12:
                    hi, mid, lo, gap = kuro[4], kuro[3], kuro[2], kuro[1]
                    if is_upper and phase == 1 and x in (6, 7, 8, 9):
                        hi = kuro[5]
                elif x < 20:
                    hi, mid, lo, gap = kuro[3], kuro[2], kuro[1], kuro[0]
                else:
                    hi, mid, lo, gap = kuro[2], kuro[1], kuro[1], kuro[0]

                if y == 15:
                    # Cast shadow directly under top braided rim
                    col = gap if phase == 0 else lo
                else:
                    if phase == 0:
                        col = gap
                    elif phase == 1:
                        col = hi if is_upper else mid
                    elif phase == 2:
                        col = mid if is_upper else lo
                    else:
                        col = lo
                c.px(x, y, col)

    # Side braided wicker handles
    left_handle = [
        ".00",
        "043",
        "031",
        "031",
        "020",
        ".00",
    ]
    right_handle = [
        "00.",
        "220",
        "120",
        "110",
        "010",
        "00.",
    ]
    c.stamp(2, 9, left_handle, {"0": kuro[0], "1": kuro[1], "2": kuro[2], "3": kuro[3], "4": kuro[4]})
    c.stamp(27, 9, right_handle, {"0": kuro[0], "1": kuro[1], "2": kuro[2]})

    # 3. Top plane of hamper (wide rounded basket opening: x=3..28, y=4..14)
    corners_out = {
        (3, 4), (4, 4), (3, 5),
        (27, 4), (28, 4), (28, 5),
        (3, 13), (3, 14), (4, 14),
        (27, 14), (28, 13), (28, 14),
    }
    top_set = {
        (x, y)
        for y in range(4, 15)
        for x in range(3, 29)
        if (x, y) not in corners_out
    }

    for (x, y) in top_set:
        is_outer = any((x + dx, y + dy) not in top_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            c.px(x, y, kuro[0])
        elif 5 <= x <= 26 and 6 <= y <= 12 and (x, y) not in {(5, 6), (26, 6), (5, 12), (26, 12)}:
            # Interior recess filled dark before placing scarlet sash rolls
            c.px(x, y, maple[0])
        else:
            # Braided wicker top rim
            twist = (x + y) % 3
            if y <= 6 or x <= 5:
                col = kuro[5] if twist == 0 else (kuro[4] if twist == 1 else kuro[3])
            elif y >= 13 and x < 18:
                col = kuro[4] if twist == 0 else (kuro[3] if twist == 1 else kuro[2])
            else:
                col = kuro[3] if twist == 0 else (kuro[2] if twist == 1 else kuro[1])
            c.px(x, y, col)

    # Inner dark rim outline around cloth cavity
    c.hline(6, 25, 5, kuro[1])
    c.px(5, 6, kuro[1])
    c.px(26, 6, kuro[0])

    # 4. Rolls of scarlet sash cloth packed inside the hamper
    rmap = {
        "0": maple[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
        "m": maple[2],
    }

    # Back-left coiled sash roll
    roll_bl = [
        ".454.",
        "43023",
        "32431",
        ".121.",
    ]
    c.stamp(5, 6, roll_bl, rmap)

    # Back-center coiled sash roll
    roll_bc = [
        ".4554.",
        "430143",
        "34321m",
        ".1221.",
    ]
    c.stamp(11, 6, roll_bc, rmap)

    # Back-right coiled sash roll
    roll_br = [
        ".3443.",
        "320132",
        "232110",
        ".0110.",
    ]
    c.stamp(17, 6, roll_br, rmap)

    # Far-right tucked vertical roll
    roll_fr = [
        ".34.",
        "3021",
        "3231",
        "2110",
        ".00.",
    ]
    c.stamp(22, 7, roll_fr, rmap)

    # Front-left plump sash roll
    roll_fl = [
        ".4554.",
        "430243",
        "323321",
    ]
    c.stamp(6, 9, roll_fl, rmap)

    # Front-right plump sash roll
    roll_fright = [
        ".3443.",
        "320132",
        "223210",
    ]
    c.stamp(18, 9, roll_fright, rmap)

    # Center-front roll feeding the spilling sash
    roll_feed = [
        ".45543.",
        "4301432",
        "4543431",
    ]
    c.stamp(11, 9, roll_feed, rmap)

    # 5. Broad forked end spilling over the front rim onto the deck
    # Cast shadow of hanging sash onto black wicker front face
    for y in range(15, 26):
        c.px(19, y, kuro[0])
        if y >= 21:
            c.px(20, y, kuro[0])
    for y in range(15, 25):
        c.px(9, y, kuro[0])

    sash_spill = [
        # y=12..14: cresting up and over the front wicker rim (bright top-left light)
        ".04554430...",  # y=12
        ".055545420..",  # y=13
        ".045434420..",  # y=14
        # y=15..23: draping down the front of the hamper with vertical cloth pleats
        ".044323410..",  # y=15
        ".044323310..",  # y=16
        ".043223410..",  # y=17
        ".043223310..",  # y=18
        ".044323310..",  # y=19
        ".044323210..",  # y=20
        ".043323310..",  # y=21
        "04432133210.",  # y=22
        "04432234210.",  # y=23
        # y=24..25: hitting deck floor and flaring forward (catching upward light)
        "04543234320.",  # y=24
        "055430344310",  # y=25
        # y=26..30: broad swallowtail forked end splayed onto the deck
        "045420034320",  # y=26
        "04530..03420",  # y=27
        "04420..02320",  # y=28
        "0340....0320",  # y=29
        ".00......00.",  # y=30
    ]
    sash_map = {
        "0": red[0],
        "1": maple[2],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
    }
    c.stamp(9, 12, sash_spill, sash_map)

    return c.img


def build_ships_biscuit_tin_stove():
    c = SpriteCanvas(32, 32)
    blue = PAL["blue"]
    tile = PAL["tile"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the deck (leaving y=27 air gap under suspended tin)
    c.hline(7, 24, 28, ink[0])
    c.hline(5, 26, 29, ink[0])
    c.px(4, 29, asphalt[0])
    c.px(27, 29, asphalt[0])
    c.hline(6, 25, 30, asphalt[0])

    # 2. Rear bent iron feet peeking at back corners (3/4 perspective)
    back_left_foot = [
        ".0",
        "03",
        "02",
        "00",
    ]
    back_right_foot = [
        "0.",
        "20",
        "10",
        "00",
    ]
    c.stamp(4, 22, back_left_foot, {"0": kuro[0], "2": kuro[2], "3": kuro[3]})
    c.stamp(26, 22, back_right_foot, {"0": kuro[0], "1": kuro[1], "2": kuro[2]})

    # 3. Square blue biscuit tin top plane (foreshortened square lid: x=6..25, y=8..14)
    for y in range(8, 15):
        for x in range(6, 26):
            if (x, y) in {(6, 8), (25, 8)}:
                continue
            if y == 8 or x in (6, 25):
                c.px(x, y, blue[0])
            elif y == 14:
                # Overhanging rolled biscuit-tin lid front lip
                if x in (7, 24):
                    c.px(x, y, steel[5] if x == 7 else steel[3])
                elif x < 17:
                    c.px(x, y, blue[5])
                else:
                    c.px(x, y, blue[4])
            elif x == 7:
                c.px(x, y, blue[5])
            elif x == 24:
                c.px(x, y, blue[2])
            elif y == 9:
                c.px(x, y, blue[4] if x < 17 else blue[3])
            else:
                # Sunken pressed lid panel (y=10..13, x=8..23)
                if y == 10 or x == 8:
                    c.px(x, y, blue[2])
                elif x >= 18 and y in (10, 11, 12):
                    # Cast shadow and heat soot under elbow flue
                    c.px(x, y, tile[1] if y <= 11 else blue[2])
                elif x < 15:
                    c.px(x, y, blue[4])
                else:
                    c.px(x, y, blue[3])

    # 4. Square blue biscuit tin front face (x=6..25, y=15..26)
    for y in range(15, 27):
        for x in range(6, 26):
            if x in (6, 25) or y == 26:
                c.px(x, y, blue[0])
            elif y == 15:
                # Shadow directly beneath overhanging tin lid
                c.px(x, y, blue[2] if x in (7, 8) else blue[1])
            elif x == 7:
                # Left vertical folded tin corner highlight
                c.px(x, y, steel[4] if y in (17, 18) else (blue[4] if y < 22 else blue[3]))
            elif x == 24:
                # Right vertical shaded corner
                c.px(x, y, blue[0] if y > 22 else blue[1])
            else:
                # Main blue biscuit tin sheet metal
                if x < 13:
                    col = blue[3] if y < 21 else blue[2]
                elif x < 21:
                    col = blue[2]
                else:
                    col = blue[1]
                c.px(x, y, col)

    # Stamped biscuit-tin recessed frame lines on front face
    c.hline(9, 17, 16, blue[4])
    c.hline(18, 22, 16, blue[3])
    c.vline(8, 17, 24, blue[4])
    c.vline(9, 17, 23, blue[1])
    c.vline(22, 17, 24, blue[0])
    c.vline(23, 17, 24, blue[2])

    # 5. Glowing half-round fire opening cut into the front (x=10..21, y=17..25)
    fire_hole = [
        # x=10..21 (width 12), y=17..25 (height 9)
        "....0000....",  # y=17 scorched upper arch cut
        "..00122100..",  # y=18 upper arch interior
        ".012343221s.",  # y=19 flame tip licking up
        ".023454332s.",  # y=20 bright fire core
        "01345665432s",  # y=21 white-hot heart
        "02356665443s",  # y=22 blazing fire
        "02456666543s",  # y=23 hot ember bed
        "0d34665543ds",  # y=24 coals + charred chunks at corners
        ".w45555544w.",  # y=25 cut bottom tin sill glowing with reflected firelight
    ]
    fire_map = {
        "0": tile[0],
        "1": red[1],
        "2": red[3],
        "3": orange[2],
        "4": orange[3],
        "5": orange[4],
        "6": yellow[5],
        "d": darkwood[0],
        "s": steel[4],
        "w": orange[2],
    }
    c.stamp(10, 17, fire_hole, fire_map)
    # Extra yellow[4] transition pixels inside flames and warm reflection on sill
    c.px(15, 20, yellow[4])
    c.px(13, 22, yellow[4])
    c.px(18, 22, yellow[4])
    c.px(14, 25, yellow[4])
    c.px(17, 25, yellow[4])

    # 6. Squat elbow flue on top (mounted at x=12..19, y=10..12; bending right at y=2..8)
    elbow_flue = [
        # x=12..23 (width 12), y=2..12 (height 11)
        "..00000000..",  # y=2 top outline of squat elbow
        ".0566554030.",  # y=3 lit upper bend + exhaust flange top
        ".054434301i0",  # y=4 elbow bend + dark soot mouth
        ".054314301i0",  # y=5 crimped elbow joint + dark soot mouth
        ".054321201i0",  # y=6 lower pipe + dark soot mouth
        ".0543211020.",  # y=7 shaded underside of horizontal arm
        ".054320000..",  # y=8 bottom outline of horizontal arm (overhanging blue lid!)
        ".054320.....",  # y=9 vertical pipe neck
        "04543210....",  # y=10 riveted base collar flange
        "0343210.....",  # y=11 base collar front
        ".00000......",  # y=12 collar seam on blue tin lid
    ]
    flue_map = {
        "0": kuro[0],
        "1": kuro[1],
        "2": kuro[2],
        "3": kuro[3],
        "4": kuro[4],
        "5": kuro[5],
        "6": steel[5],
        "i": ink[0],
    }
    c.stamp(12, 2, elbow_flue, flue_map)

    # 7. Front bent iron feet bolted onto lower front corners (splaying to y=29)
    front_left_foot = [
        "..000",  # y=24 strap top on tin corner
        ".04r0",  # y=25 riveted iron bracket
        ".0530",  # y=26 outward knee bend
        "0530.",  # y=27 angled leg
        "0420.",  # y=28 ankle bend
        "04320",  # y=29 flat foot pad on deck
    ]
    front_right_foot = [
        "000..",  # y=24
        "0r20.",  # y=25
        "0320.",  # y=26
        ".0310",  # y=27
        ".0210",  # y=28
        "03210",  # y=29
    ]
    foot_map = {
        "0": kuro[0],
        "1": kuro[1],
        "2": kuro[2],
        "3": kuro[3],
        "4": kuro[4],
        "5": steel[4],
        "r": steel[5],
    }
    c.stamp(4, 24, front_left_foot, foot_map)
    c.stamp(23, 24, front_right_foot, foot_map)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-barnacle-barrel-drum": build_barnacle_barrel_drum(),
        "fa-pirate-sash-hamper": build_pirate_sash_hamper(),
        "fa-ships-biscuit-tin-stove": build_ships_biscuit_tin_stove(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()