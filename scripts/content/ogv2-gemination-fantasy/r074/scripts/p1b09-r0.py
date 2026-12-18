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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hspan(self, y, x0, x1, color):
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def paint_outlined_pixels(self, core_dict, outline_color):
        for (x, y) in list(core_dict.keys()):
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in core_dict:
                    self.set(nx, ny, outline_color)
        for (x, y), col in core_dict.items():
            self.set(x, y, col)


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_compass_rose_table():
    c = SpriteCanvas(32, 32)
    W = PAL["wood"]
    N = PAL["navy"]
    B = PAL["yellow"]
    SH0 = PAL["ink"][0]
    SH1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow beneath crossed feet and pedestal
    c.hspan(27, 6, 12, SH1)
    c.hspan(27, 7, 11, SH0)
    c.hspan(27, 18, 24, SH1)
    c.hspan(27, 19, 23, SH0)
    c.hspan(28, 10, 20, SH1)
    c.hspan(28, 12, 18, SH0)
    c.hspan(29, 7, 13, SH1)
    c.hspan(29, 8, 12, SH0)
    c.hspan(29, 17, 23, SH1)
    c.hspan(29, 18, 22, SH0)
    c.hspan(30, 7, 11, SH1)
    c.hspan(30, 8, 10, SH0)
    c.hspan(30, 19, 23, SH1)
    c.hspan(30, 20, 22, SH0)

    # 2. Back-left and back-right crossed teak feet
    c.hspan(23, 9, 12, W[0])
    c.set(7, 24, W[0]); c.set(8, 24, W[5]); c.set(9, 24, W[5]); c.set(10, 24, W[4]); c.set(11, 24, W[3])
    c.set(6, 25, W[0]); c.set(7, 25, W[4]); c.set(8, 25, W[3]); c.set(9, 25, W[3]); c.set(10, 25, W[2])
    c.hspan(26, 6, 10, W[0])

    c.hspan(23, 18, 21, W[0])
    c.set(19, 24, W[3]); c.set(20, 24, W[3]); c.set(21, 24, W[4]); c.set(22, 24, W[3]); c.set(23, 24, W[0])
    c.set(20, 25, W[2]); c.set(21, 25, W[2]); c.set(22, 25, W[1]); c.set(23, 25, W[1]); c.set(24, 25, W[0])
    c.hspan(26, 20, 24, W[0])

    # 3. Squat turned teak central pedestal and cross-joint hub
    for y, row in (
        (18, [W[0], W[1], W[1], W[1], W[1], W[1], W[0]]),
        (19, [W[0], W[2], W[3], W[2], W[1], W[1], W[0]]),
        (20, [W[0], W[4], W[5], W[4], W[3], W[2], W[0]]),
    ):
        for i, col in enumerate(row):
            c.set(12 + i, y, col)

    for y, row in (
        (21, [W[0], W[5], W[6], W[5], W[4], W[3], W[2], W[1], W[0]]),
        (22, [W[0], W[4], W[5], W[4], W[3], W[2], W[2], W[1], W[0]]),
    ):
        for i, col in enumerate(row):
            c.set(11 + i, y, col)

    for i, col in enumerate([W[0], W[3], W[4], W[3], W[2], W[1], W[0]]):
        c.set(12 + i, 23, col)

    for y, row in (
        (24, [W[4], W[5], W[4], W[3], W[2]]),
        (25, [W[3], W[4], W[3], W[2], W[1]]),
        (26, [W[2], W[3], W[2], W[1], W[1]]),
        (27, [W[0], W[0], W[0], W[0], W[0]]),
    ):
        for i, col in enumerate(row):
            c.set(13 + i, y, col)

    # 4. Front-left and front-right crossed teak feet
    fl_pixels = {
        (12, 24): W[5],
        (11, 25): W[5], (12, 25): W[6],
        (9, 26): W[5], (10, 26): W[6], (11, 26): W[4], (12, 26): W[3],
        (8, 27): W[5], (9, 27): W[4], (10, 27): W[3], (11, 27): W[2],
        (8, 28): W[3], (9, 28): W[3], (10, 28): W[2],
    }
    c.paint_outlined_pixels(fl_pixels, W[0])
    # Re-blend junction with center pedestal
    c.set(13, 24, W[4]); c.set(13, 25, W[3]); c.set(13, 26, W[2])

    fr_pixels = {
        (18, 24): W[3],
        (18, 25): W[3], (19, 25): W[4],
        (18, 26): W[2], (19, 26): W[3], (20, 26): W[4], (21, 26): W[3],
        (19, 27): W[2], (20, 27): W[3], (21, 27): W[2], (22, 27): W[1],
        (20, 28): W[1], (21, 28): W[2], (22, 28): W[1],
    }
    c.paint_outlined_pixels(fr_pixels, W[0])
    c.set(17, 24, W[2]); c.set(17, 25, W[1]); c.set(17, 26, W[1])

    # 5. Octagonal navy tabletop (3/4 foreshortened top plane y=6..14 + 3px front bevel apron y=15..17)
    oct_spans = {
        6: (11, 19),
        7: (9, 21),
        8: (8, 22),
        9: (6, 24),
        10: (6, 24),
        11: (6, 24),
        12: (8, 22),
        13: (9, 21),
        14: (11, 19),
    }
    y_front = {}
    for y, (x0, x1) in oct_spans.items():
        for x in range(x0, x1 + 1):
            y_front[x] = max(y_front.get(x, y), y)

    # Front thickness / bevel faces (3px deep)
    for x, yf in y_front.items():
        if x in (6, 24):
            c.set(x, yf + 1, N[0])
            c.set(x, yf + 2, N[0])
            c.set(x, yf + 3, N[0])
        elif x < 11:
            c.set(x, yf + 1, N[3])
            c.set(x, yf + 2, N[2])
            c.set(x, yf + 3, N[0])
        elif x <= 19:
            top_c = N[2] if x < 19 else N[1]
            bot_c = N[1]
            if x == 11:
                top_c = N[3]
            c.set(x, yf + 1, top_c)
            c.set(x, yf + 2, bot_c)
            c.set(x, yf + 3, N[0])
        else:
            c.set(x, yf + 1, N[1])
            c.set(x, yf + 2, N[1])
            c.set(x, yf + 3, N[0])

    # Top plane shading & outer dark navy outline
    for y, (x0, x1) in oct_spans.items():
        for x in range(x0, x1 + 1):
            is_top_edge = (y == 6) or (y < 10 and (x == x0 or x == x1))
            is_side_edge = (9 <= y <= 11) and (x == 6 or x == 24)
            if is_top_edge or is_side_edge:
                c.set(x, y, N[0])
            elif y == y_front[x]:
                if x < 12:
                    c.set(x, y, N[4])
                elif x <= 18:
                    c.set(x, y, N[3])
                else:
                    c.set(x, y, N[2])
            else:
                s = (x - 6) + (y - 6)
                if y == 7 and 11 <= x <= 16:
                    c.set(x, y, N[5])
                elif s <= 8:
                    c.set(x, y, N[4])
                elif s <= 15:
                    c.set(x, y, N[3])
                else:
                    c.set(x, y, N[2])

    # Subtle inlaid brass compass ring & secondary diagonal points (NW, NE, SW, SE)
    for rx, ry, col in (
        (11, 8, B[3]), (10, 9, B[3]), (10, 11, B[2]), (11, 12, B[2]),
        (19, 8, B[2]), (20, 9, B[2]), (20, 11, B[1]), (19, 12, B[1]),
        (13, 8, B[4]), (12, 7, B[5]),
        (17, 8, B[3]), (18, 7, B[3]),
        (13, 12, B[3]), (12, 13, B[3]),
        (17, 12, B[2]), (18, 13, B[1]),
    ):
        c.set(rx, ry, col)

    # 6. Four long brass points projecting well beyond the octagonal tabletop
    # North point (projects beyond y=6 up to y=1)
    c.set(15, 1, B[0])
    c.set(14, 2, B[0]); c.set(15, 2, B[5]); c.set(16, 2, B[0])
    c.set(14, 3, B[0]); c.set(15, 3, B[4]); c.set(16, 3, B[0])
    for y in (4, 5):
        c.set(13, y, B[0]); c.set(14, y, B[5]); c.set(15, y, B[4]); c.set(16, y, B[2]); c.set(17, y, B[0])
    for y in (6, 7, 8, 9):
        c.set(14, y, B[5]); c.set(15, y, B[4]); c.set(16, y, B[2])

    # West point (projects beyond x=6 out to x=1, with 3D underside thickness)
    c.set(1, 10, B[0]); c.set(1, 11, B[0])
    for x in (2, 3):
        c.set(x, 9, B[0]); c.set(x, 10, B[5]); c.set(x, 11, B[2]); c.set(x, 12, B[0])
    for x in (4, 5):
        c.set(x, 8, B[0]); c.set(x, 9, B[5]); c.set(x, 10, B[4]); c.set(x, 11, B[2]); c.set(x, 12, B[1]); c.set(x, 13, B[0])
    c.set(6, 9, B[5]); c.set(6, 10, B[4]); c.set(6, 11, B[2]); c.set(6, 12, B[1])
    for x in range(7, 14):
        c.set(x, 9, B[5]); c.set(x, 10, B[4]); c.set(x, 11, B[2])

    # East point (projects beyond x=24 out to x=29, with 3D underside thickness)
    for x in range(17, 24):
        c.set(x, 9, B[4]); c.set(x, 10, B[3]); c.set(x, 11, B[1])
    c.set(24, 9, B[4]); c.set(24, 10, B[3]); c.set(24, 11, B[2]); c.set(24, 12, B[1])
    for x in (25, 26):
        c.set(x, 8, B[0]); c.set(x, 9, B[4]); c.set(x, 10, B[3]); c.set(x, 11, B[2]); c.set(x, 12, B[1]); c.set(x, 13, B[0])
    for x in (27, 28):
        c.set(x, 9, B[0]); c.set(x, 10, B[4]); c.set(x, 11, B[1]); c.set(x, 12, B[0])
    c.set(29, 10, B[0]); c.set(29, 11, B[0])

    # South point (projects forward past y=14 and overhangs front apron down to y=21)
    for y in range(11, 15):
        c.set(14, y, B[5]); c.set(15, y, B[3]); c.set(16, y, B[2])
    for y in (15, 16, 17):
        c.set(13, y, B[0]); c.set(14, y, B[4]); c.set(15, y, B[3]); c.set(16, y, B[2] if y < 17 else B[1]); c.set(17, y, B[0])
    c.set(13, 18, B[0]); c.set(14, 18, B[2]); c.set(15, 18, B[4]); c.set(16, 18, B[1]); c.set(17, 18, B[0])
    c.set(14, 19, B[0]); c.set(15, 19, B[3]); c.set(16, 19, B[0])
    c.set(14, 20, B[0]); c.set(15, 20, B[1]); c.set(16, 20, B[0])
    c.set(15, 21, B[0])

    # Center compass rose boss
    c.set(14, 9, B[5]); c.set(15, 9, B[4]); c.set(16, 9, B[3])
    c.set(14, 10, B[4]); c.set(15, 10, N[5]); c.set(16, 10, B[2])
    c.set(14, 11, B[3]); c.set(15, 11, B[2]); c.set(16, 11, B[1])

    return c.img


def draw_pirate_earthenware_flask():
    c = SpriteCanvas(32, 32)
    T = PAL["teal"]
    C = PAL["cedar"]
    R = PAL["straw"]
    SH0 = PAL["ink"][0]
    SH1 = PAL["pavement"][0]

    # 1. Ground contact shadow beneath the broad standing edge
    c.hspan(28, 3, 23, SH1)
    c.hspan(29, 3, 24, SH1)
    c.hspan(29, 5, 22, SH0)
    c.hspan(30, 6, 21, SH1)
    c.hspan(30, 8, 19, SH0)

    # 2. Squat triangular sea-green pottery body (cx = 13, standing on broad base)
    body_spans = {
        10: (10, 16),
        11: (9, 17),
        12: (8, 18),
        13: (7, 19),
        14: (6, 20),
        15: (6, 20),
        16: (5, 21),
        17: (4, 22),
        18: (4, 22),
        19: (3, 23),
        20: (3, 23),
        21: (2, 24),
        22: (2, 24),
        23: (2, 24),
        24: (2, 24),
        25: (2, 24),
        26: (3, 23),
        27: (4, 22),
        28: (5, 21),
    }

    body_mask = set()
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            body_mask.add((x, y))
    # Pottery lug on lower right shoulder for rope attachment
    for lx in (24, 25):
        for ly in (20, 21, 22):
            body_mask.add((lx, ly))

    for (x, y) in body_mask:
        is_edge = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.set(x, y, T[0])
            continue

        # 3/4 top-down ridge separating wide sloping top shoulder planes from front triangular face
        y_ridge = 15 + abs(x - 13)
        if y < y_ridge:
            # Visible top-facing shoulder planes (~35% height)
            if x <= 13:
                col = T[4]
                if y == y_ridge - 1 and 5 <= x <= 12:
                    col = T[5]
                elif 8 <= x <= 11 and 13 <= y <= 15:
                    col = T[5]
            else:
                col = T[3] if x <= 19 else T[2]
                if y == y_ridge - 1 and 14 <= x <= 17:
                    col = T[4]
            c.set(x, y, col)
        elif y == y_ridge:
            # Rounded ceramic ridge catchlight
            if x <= 12:
                c.set(x, y, T[5] if x >= 5 else T[4])
            elif x <= 17:
                c.set(x, y, T[4])
            else:
                c.set(x, y, T[3] if x <= 20 else T[2])
        else:
            # Broad triangular front face standing on its broad bottom edge
            if y >= 26:
                col = T[2] if x <= 10 else T[1]
            elif y == 25:
                # Wheel-thrown potter's groove near broad base
                col = T[1] if x >= 9 else T[2]
            else:
                if x <= 9:
                    col = T[3]
                elif x <= 17:
                    col = T[2]
                else:
                    col = T[1]
            c.set(x, y, col)

    # Glaze bead highlight above base groove + stamped pirate earthenware triangle emblem on front face
    for x in range(6, 13):
        c.set(x, 24, T[3] if x >= 10 else T[4])
    emblem = [
        (13, 18, T[1]),
        (12, 19, T[1]), (14, 19, T[1]),
        (11, 20, T[1]), (13, 20, T[3]), (15, 20, T[1]),
        (10, 21, T[1]), (12, 21, T[4]), (13, 21, T[3]), (16, 21, T[1]),
        (10, 22, T[1]), (11, 22, T[1]), (12, 22, T[1]), (13, 22, T[1]), (14, 22, T[1]), (15, 22, T[1]), (16, 22, T[1]),
        (11, 23, T[4]), (12, 23, T[4]), (13, 23, T[3]), (14, 23, T[3]), (15, 23, T[2]),
    ]
    for ex, ey, ecol in emblem:
        c.set(ex, ey, ecol)

    # Lug shading
    c.set(24, 21, T[2]); c.set(24, 22, T[1])

    # 3. Flared sea-green pottery mouth rim (elliptical 3/4 top plane y=5..8)
    rim_core = {
        (10, 6): T[5], (11, 6): T[5], (12, 6): T[4], (13, 6): T[4], (14, 6): T[3], (15, 6): T[3], (16, 6): T[2],
        (10, 7): T[4], (11, 7): T[4], (12, 7): T[3], (13, 7): T[3], (14, 7): T[2], (15, 7): T[2], (16, 7): T[1],
        (11, 8): T[3], (12, 8): T[2], (13, 8): T[2], (14, 8): T[1], (15, 8): T[1],
    }
    c.paint_outlined_pixels(rim_core, T[0])

    # 4. Cork stopper at the peak (elliptical top plane y=3..4 + front cylinder y=5..6)
    c.hspan(2, 12, 14, C[0])
    c.set(11, 3, C[0]); c.set(12, 3, C[6]); c.set(13, 3, C[5]); c.set(14, 3, C[4]); c.set(15, 3, C[0])
    c.set(11, 4, C[0]); c.set(12, 4, C[5]); c.set(13, 4, C[4]); c.set(14, 4, C[3]); c.set(15, 4, C[0])
    c.set(11, 5, C[0]); c.set(12, 5, C[4]); c.set(13, 5, C[3]); c.set(14, 5, C[2]); c.set(15, 5, C[0])
    c.set(12, 6, C[2]); c.set(13, 6, C[1]); c.set(14, 6, C[1])

    # 5. Thick twisted rope neck-collar and looping side handle (with transparent inner window)
    rope_core = {}
    # Neck collar (y=9..10, x=10..17)
    for x in range(10, 18):
        rope_core[(x, 9)] = R[5] if (x % 2 == 0 and x <= 13) else (R[4] if x <= 14 else R[3])
        rope_core[(x, 10)] = R[3] if (x % 2 == 1 and x <= 14) else (R[2] if x <= 15 else R[1])

    # Thick arched rope handle looping down the right side
    loop_rows = [
        (9, 18, 20),
        (10, 20, 23),
        (11, 23, 25),
        (12, 25, 26),
        (13, 26, 27),
        (14, 27, 28),
        (15, 27, 28),
        (16, 27, 28),
        (17, 27, 28),
        (18, 26, 27),
        (19, 25, 27),
        (20, 24, 26),
    ]
    for y, x0, x1 in loop_rows:
        for x in range(x0, x1 + 1):
            twist = (x + y) % 2
            if x == x0 and y <= 16:
                col = R[5] if twist == 0 else R[4]
            elif x == x0:
                col = R[4] if twist == 0 else R[3]
            else:
                col = R[3] if (twist == 0 and y <= 15) else (R[2] if y <= 18 else R[1])
            rope_core[(x, y)] = col

    c.paint_outlined_pixels(rope_core, R[0])

    return c.img


def draw_pineapple_cheese_dish():
    c = SpriteCanvas(32, 32)
    N = PAL["navy"]
    P = PAL["cream"]
    Y = PAL["yellow"]
    F = PAL["foliage"]
    SH0 = PAL["ink"][0]
    SH1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow beneath the navy platter
    c.hspan(28, 3, 25, SH1)
    c.hspan(29, 3, 26, SH1)
    c.hspan(29, 5, 23, SH0)
    c.hspan(30, 6, 22, SH1)
    c.hspan(30, 8, 20, SH0)

    # 2. Broad 3/4 top-down navy platter (x=1..27, top plane y=15..26, front wall y=27..29)
    cx_p, cy_p = 14.0, 20.5
    rx_p, ry_p = 13.2, 5.7
    top_platter = set()
    y_bot = {}
    for y in range(15, 27):
        for x in range(1, 28):
            d = ((x - cx_p) / rx_p) ** 2 + ((y - cy_p) / ry_p) ** 2
            if d <= 1.0:
                top_platter.add((x, y))
                y_bot[x] = max(y_bot.get(x, y), y)

    # Platter 3px front rim depth
    for x, yb in y_bot.items():
        if x in (1, 27):
            c.set(x, yb + 1, N[0])
            c.set(x, yb + 2, N[0])
        else:
            c1 = N[3] if x <= 12 else (N[2] if x <= 19 else N[1])
            c2 = N[2] if x <= 13 else N[1]
            c.set(x, yb + 1, c1)
            c.set(x, yb + 2, c2)
            c.set(x, yb + 3, N[0])

    # Platter top rim and recessed navy well
    for (x, y) in top_platter:
        is_outer = any((x + dx, y + dy) not in top_platter for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            if y == y_bot[x] and 3 <= x <= 25:
                c.set(x, y, N[4] if x <= 14 else (N[3] if x <= 20 else N[2]))
            else:
                c.set(x, y, N[0])
            continue

        dwell = ((x - cx_p) / 10.2) ** 2 + ((y - cy_p) / 3.6) ** 2
        if dwell > 1.0:
            # Glazed platter border rim
            if y <= 17 and 5 <= x <= 13:
                c.set(x, y, N[5])
            elif x <= 15 and y <= 22:
                c.set(x, y, N[4])
            elif x <= 20:
                c.set(x, y, N[3])
            else:
                c.set(x, y, N[2])
        else:
            # Recessed platter floor (darker shadow on right under askew cover)
            if y <= 18 or x >= 15:
                c.set(x, y, N[1])
            else:
                c.set(x, y, N[2])

    # 3. Exposed 3/4 square pat on left side of platter well (x=5..13, y=16..24)
    c.hspan(25, 6, 13, N[0])
    c.hspan(16, 5, 13, P[0])
    c.hspan(24, 5, 13, P[0])
    for y in range(17, 24):
        c.set(5, y, P[0])
        c.set(13, y, P[0])

    # Square pat top plane (7x4 foreshortened square: x=6..12, y=17..20)
    for y in range(17, 21):
        for x in range(6, 13):
            if y == 20 and x <= 10:
                c.set(x, y, P[6])
            elif x + y <= 26:
                c.set(x, y, P[6])
            elif x == 12 and y == 19:
                c.set(x, y, P[4])
            else:
                c.set(x, y, P[5])

    # Square pat front vertical slab face (7x3 depth: x=6..12, y=21..23)
    for y in range(21, 24):
        for x in range(6, 13):
            if x <= 8 and y <= 22:
                c.set(x, y, P[4])
            elif x <= 11 and y <= 22:
                c.set(x, y, P[3])
            else:
                c.set(x, y, P[2])

    # 4. Yellow pineapple-shaped ceramic butter cover sitting askew (tilted 42 deg right)
    ang = math.radians(42.0)
    ux, uy = math.sin(ang), -math.cos(ang)   # Base-to-crown axis (up-right)
    vx, vy = math.cos(ang), math.sin(ang)    # Cross-dome axis (down-right)
    cx_d, cy_d = 19.6, 14.3

    dome_mask = set()
    dome_uv = {}
    for y in range(4, 25):
        for x in range(11, 28):
            dx, dy = x - cx_d, y - cy_d
            u = dx * ux + dy * uy
            v = dx * vx + dy * vy
            if -5.0 <= u <= 5.8:
                # Plump pineapple profile tapering toward crown and flaring slightly at base rim
                if u < -3.6:
                    half_w = 5.6
                else:
                    t = (u + 3.6) / 9.4
                    half_w = 5.4 * math.sqrt(max(0.0, 1.0 - (t ** 1.85) * 0.88))
                if abs(v) <= half_w:
                    dome_mask.add((x, y))
                    dome_uv[(x, y)] = (u, v)

    for (x, y) in dome_mask:
        is_edge = any((x + dx, y + dy) not in dome_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.set(x, y, Y[0])
            continue

        u, v = dome_uv[(x, y)]
        # Flared ceramic bottom lip of the askew cover
        if u < -3.7:
            if v < -1.5:
                col = Y[5]
            elif v < 1.5:
                col = Y[4]
            elif v < 3.5:
                col = Y[3]
            else:
                col = Y[2]
            c.set(x, y, col)
            continue

        # Base 3/4 top-left lighting across the curved pineapple dome
        if v < -1.0 and u > -1.5:
            base_idx = 4
        elif v < 1.8:
            base_idx = 3
        elif v < 3.6:
            base_idx = 2
        else:
            base_idx = 1

        # Crisscross pineapple ceramic scale diamond texture
        g1 = int(math.floor(u + v + 10.0)) % 3
        g2 = int(math.floor(u - v + 10.0)) % 3
        if g1 == 0 or g2 == 0:
            idx = max(1, base_idx - 1)
        elif g1 == 1 and g2 == 1 and base_idx >= 3:
            idx = min(5, base_idx + 1)
        else:
            idx = base_idx
        c.set(x, y, Y[idx])

    # Cast shadow on platter just below the askew pineapple rim
    for sx, sy in ((15, 19), (16, 20), (17, 21), (18, 22), (19, 22), (20, 23)):
        if (sx, sy) not in dome_mask:
            c.set(sx, sy, N[0])

    # 5. Sculpted ceramic leafy knob tipping sideways to the right (x=22..30, y=3..14)
    leaf_core = {
        # Crown collar bud
        (22, 8): F[5], (23, 8): F[5],
        (22, 9): F[4], (23, 9): F[5], (24, 9): F[4],
        (22, 10): F[3], (23, 10): F[4], (24, 10): F[3],
        (23, 11): F[2],
        # Leaf 1: upper leaf arching up-right
        (23, 7): F[5], (24, 7): F[4],
        (24, 6): F[6], (25, 6): F[4],
        (25, 5): F[6], (26, 5): F[5],
        (26, 4): F[5], (27, 4): F[4],
        # Leaf 2: long upper-sideways leaf tipping right
        (24, 8): F[5], (25, 8): F[4],
        (25, 7): F[6], (26, 7): F[5], (27, 7): F[4],
        (27, 6): F[6], (28, 6): F[5], (29, 6): F[4],
        # Leaf 3: main sideways leaf pointing right
        (25, 9): F[5], (26, 9): F[5], (27, 9): F[4],
        (25, 10): F[3], (26, 10): F[4], (27, 10): F[4], (28, 10): F[5], (29, 10): F[3],
        # Leaf 4: lower sideways drooping leaf
        (24, 11): F[3], (25, 11): F[3],
        (24, 12): F[2], (25, 12): F[4], (26, 12): F[3],
        (26, 13): F[3], (27, 13): F[2],
    }
    c.paint_outlined_pixels(leaf_core, F[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-compass-rose-table": draw_compass_rose_table(),
        "fa-pirate-earthenware-flask": draw_pirate_earthenware_flask(),
        "fa-pineapple-cheese-dish": draw_pineapple_cheese_dish(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()