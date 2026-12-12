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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def poly(self, pts, color):
        self.draw.polygon(pts, fill=color)

    def put_row(self, x_start, y, ramp, indices):
        for i, idx in enumerate(indices):
            if idx is not None:
                self.put(x_start + i, y, ramp[idx])


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in palette")
    if opaque_count == 0:
        raise ValueError("Image has no opaque pixels")


def draw_anchor_fluke_bookends():
    c = SpriteCanvas(32, 32)
    kuro = PAL["kuro"]
    teal = PAL["teal"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Ground contact shadow
    c.hline(4, 27, 29, pavement[0])
    c.hline(2, 29, 28, asphalt[1])
    c.hline(3, 28, 28, asphalt[0])
    c.hline(4, 27, 27, asphalt[0])

    # Helper to draw one thick teal book in 3/4 top-down view
    def draw_book(x0, y_top, y_bot, spine_top):
        # Back outline of cream page block & teal boards
        c.put(x0, y_top, teal[0])
        c.put(x0 + 5, y_top, teal[0])
        c.hline(x0 + 1, x0 + 4, y_top, cream[0])

        # 3/4 Top plane: left/right teal cover boards + cream page block
        for y in range(y_top + 1, spine_top):
            # Left cover board rim
            c.put(x0, y, teal[4] if y < spine_top - 1 else teal[3])
            # Right cover board rim
            c.put(x0 + 5, y, teal[2] if y < spine_top - 1 else teal[1])
            # Cream page block with fine front-to-back page striations
            c.put(x0 + 1, y, cream[6] if y <= y_top + 2 else cream[5])
            c.put(x0 + 2, y, cream[5] if y % 2 == 0 else cream[4])
            c.put(x0 + 3, y, cream[5] if y <= y_top + 2 else cream[4])
            c.put(x0 + 4, y, cream[3] if y % 2 == 0 else cream[2])

        # Headband crease right behind spine top rim
        c.hline(x0 + 1, x0 + 4, spine_top - 1, cream[2])
        c.put(x0 + 1, spine_top - 1, cream[4])

        # Top edge of rounded front teal spine
        c.put_row(x0, spine_top, teal, [1, 4, 5, 4, 3, 0])

        # Front vertical rounded teal spine
        for y in range(spine_top + 1, y_bot):
            c.put_row(x0, y, teal, [0, 3, 4, 2, 1, 0])

        # Raised horizontal bookbinding spine bands
        for by in (spine_top + 2, y_bot - 3):
            c.put_row(x0, by, teal, [0, 4, 5, 3, 2, 0])
            c.put_row(x0, by + 1, teal, [0, 2, 2, 1, 0, 0])

        # Gilt brass spine title stamp
        gy = spine_top + 5
        c.put(x0 + 2, gy, yellow[4])
        c.put(x0 + 3, gy, yellow[3])
        c.put(x0 + 2, gy + 1, yellow[3])
        c.put(x0 + 3, gy + 1, yellow[1])

        # Bottom outline of book
        c.hline(x0, x0 + 5, y_bot, teal[0])

    # Three thick teal books (center book 1px taller for natural volume)
    draw_book(7, 9, 27, 15)
    draw_book(13, 8, 27, 14)
    draw_book(19, 9, 27, 15)

    # Left black iron bookend vertical backing plate & heavy 3/4 plinth base
    c.vline(6, 13, 26, kuro[1])
    c.vline(7, 13, 26, teal[0])
    c.put(6, 12, kuro[0])
    c.put_row(3, 24, kuro, [0, 5, 4, 2])
    c.put_row(2, 25, kuro, [0, 5, 4, 3, 2])
    c.put_row(2, 26, kuro, [0, 2, 2, 1, 1])
    c.hline(2, 6, 27, kuro[0])

    # Left curved black iron anchor arm sweeping out & curling inward
    left_arm_rows = {
        23: (2, [0, 4, 3, 2, 0]),
        22: (1, [0, 5, 3, 2, 0]),
        21: (1, [0, 5, 3, 0]),
        20: (1, [0, 5, 3, 0]),
        19: (1, [0, 6, 3, 0]),
        18: (1, [0, 6, 4, 0]),
        17: (1, [0, 6, 4, 0]),
        16: (1, [0, 6, 4, 0]),
        15: (1, [0, 6, 3, 0]),
        14: (1, [0, 6, 4, 2, 0]),
        13: (2, [0, 6, 4, 0]),
        12: (2, [0, 6, 4, 2, 0]),
        11: (3, [0, 5, 3, 0]),
    }
    for y, (xs, row) in left_arm_rows.items():
        c.put_row(xs, y, kuro, row)

    # Left inward-curling triangular anchor fluke rising above cream page blocks
    left_fluke_rows = {
        2: (9, [0, 0]),
        3: (7, [0, 6, 7, 0]),
        4: (6, [0, 6, 7, 3, 0]),
        5: (4, [0, 5, 6, 4, 2, 0]),
        6: (3, [0, 5, 6, 4, 3, 2, 0]),
        7: (2, [0, 6, 5, 4, 3, 2, 0]),
        8: (2, [0, 0, 5, 4, 3, 2, 0]),
        9: (3, [0, 5, 4, 3, 2, 0]),
        10: (3, [0, 5, 3, 0, 2, 0]),
        11: (7, [0]),
    }
    for y, (xs, row) in left_fluke_rows.items():
        c.put_row(xs, y, kuro, row)
    # Soft shadow cast by overhanging left fluke tip onto Book 1 top edge
    c.put(8, 10, cream[3])
    c.put(8, 11, cream[4])

    # Right black iron bookend vertical backing plate & heavy 3/4 plinth base
    c.vline(25, 13, 26, kuro[1])
    c.put(25, 12, kuro[0])
    c.put_row(25, 24, kuro, [3, 4, 3, 0])
    c.put_row(25, 25, kuro, [2, 4, 3, 2, 0])
    c.put_row(25, 26, kuro, [1, 2, 1, 1, 0])
    c.hline(25, 29, 27, kuro[0])

    # Right curved black iron anchor arm (top-left lit on inner curve, shaded on right)
    right_arm_rows = {
        23: (25, [0, 3, 2, 1, 0]),
        22: (26, [0, 3, 2, 1, 0]),
        21: (27, [0, 4, 2, 0]),
        20: (27, [0, 4, 2, 0]),
        19: (27, [0, 4, 2, 0]),
        18: (27, [0, 5, 2, 0]),
        17: (27, [0, 5, 2, 0]),
        16: (27, [0, 5, 2, 0]),
        15: (27, [0, 4, 2, 0]),
        14: (26, [0, 4, 3, 1, 0]),
        13: (26, [0, 4, 2, 0]),
        12: (25, [0, 4, 3, 2, 0]),
        11: (25, [0, 4, 2, 0]),
    }
    for y, (xs, row) in right_arm_rows.items():
        c.put_row(xs, y, kuro, row)

    # Right inward-curling triangular anchor fluke rising above cream page blocks
    right_fluke_rows = {
        2: (21, [0, 0]),
        3: (21, [0, 6, 4, 0]),
        4: (21, [0, 5, 6, 3, 0]),
        5: (22, [0, 5, 5, 4, 2, 0]),
        6: (22, [0, 5, 4, 3, 3, 2, 0]),
        7: (23, [0, 5, 4, 3, 2, 2, 0]),
        8: (23, [0, 4, 3, 2, 2, 0, 0]),
        9: (23, [0, 4, 3, 2, 1, 0]),
        10: (23, [0, 3, 0, 3, 1, 0]),
        11: (24, [0]),
    }
    for y, (xs, row) in right_fluke_rows.items():
        c.put_row(xs, y, kuro, row)
    # Soft shadow under right fluke barb on Book 3 pages
    c.put(23, 10, cream[2])
    c.put(23, 11, cream[2])

    return c.img


def draw_captains_boot_umbrella_bin():
    c = SpriteCanvas(32, 48)
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Ground contact shadow under boot toe sole and broad brass heel
    c.hline(4, 27, 46, pavement[0])
    c.hline(3, 17, 45, asphalt[0])
    c.hline(17, 28, 45, asphalt[0])
    c.put(2, 45, asphalt[1])
    c.put(28, 45, asphalt[1])
    c.hline(15, 18, 44, asphalt[1])
    c.hline(16, 17, 43, asphalt[0])

    # Back rim & dark hollow interior of folded boot cuff (3/4 top-down ellipse)
    c.hline(11, 24, 15, kuro[0])
    c.put_row(10, 16, kuro, [0, 4, 5, 4, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 3, 0])
    for y in range(17, 21):
        c.hline(9, 26, y, kuro[0])
        c.hline(10, 25, y, kuro[1] if y == 17 else kuro[0])

    # --- Umbrella 1 (Left, taller, hooking left) ---
    # Curved wooden J-handle
    u1_handle = {
        2: (7, [0, 0, 0]),
        3: (6, [0, 6, 5, 4, 0]),
        4: (5, [0, 6, 3, 0, 5, 3, 0]),
        5: (5, [0, 5, 2, 0, 5, 2, 0]),
        6: (5, [0, 3, 0, None, 0, 5, 2, 0]),
        7: (10, [0, 5, 2, 0]),
    }
    for y, (xs, row) in u1_handle.items():
        c.put_row(xs, y, wood, row)
    # Brass ferrule collar
    c.put_row(10, 8, yellow, [0, 5, 3, 0])

    # Furled pleated red fabric canopy (plunging into boot opening)
    u1_canopy = {
        9: (10, [0, 4, 3, 1, 0]),
        10: (10, [0, 5, 3, 4, 1, 0]),
        11: (9, [0, 4, 5, 2, 3, 1, 0]),
        12: (9, [0, 4, 5, 2, 4, 1, 0]),
        13: (9, [0, 3, 4, 1, 3, 1, 0]),
        14: (10, [0, 4, 5, 4, 2, 0]),  # tight tie-strap band
        15: (9, [0, 4, 5, 2, 3, 1, 0]),
        16: (9, [0, 4, 5, 2, 4, 2, 1, 0]),
        17: (10, [0, 4, 5, 2, 3, 1, 0]),
        18: (10, [0, 4, 4, 2, 3, 1, 0]),
        19: (10, [0, 3, 4, 2, 2, 1, 0]),
        20: (10, [0, 3, 3, 1, 2, 1, 0]),
    }
    for y, (xs, row) in u1_canopy.items():
        c.put_row(xs, y, red, row)
    c.put(13, 14, yellow[5])  # brass snap button on tie strap

    # --- Umbrella 2 (Right, angled slightly right, hooking right) ---
    u2_handle = {
        4: (22, [0, 0, 0]),
        5: (21, [0, 6, 5, 4, 0]),
        6: (20, [0, 5, 3, 0, 5, 3, 0]),
        7: (20, [0, 5, 2, 0, 4, 2, 0]),
        8: (19, [0, 5, 2, 0, None, 0, 2, 0]),
        9: (19, [0, 5, 2, 0]),
    }
    for y, (xs, row) in u2_handle.items():
        c.put_row(xs, y, wood, row)
    # Brass collar
    c.put_row(19, 10, yellow, [0, 5, 3, 0])

    # Furled pleated red canopy
    u2_canopy = {
        11: (18, [0, 4, 3, 1, 0]),
        12: (18, [0, 5, 2, 3, 1, 0]),
        13: (17, [0, 4, 5, 2, 3, 1, 0]),
        14: (17, [0, 4, 4, 2, 3, 1, 0]),
        15: (17, [0, 4, 5, 4, 2, 0]),  # tight tie-strap band
        16: (17, [0, 4, 4, 2, 3, 1, 0]),
        17: (16, [0, 4, 5, 2, 3, 1, 0]),
        18: (16, [0, 3, 4, 2, 3, 1, 0]),
        19: (16, [0, 3, 4, 1, 2, 1, 0]),
        20: (16, [0, 2, 3, 1, 2, 1, 0]),
    }
    for y, (xs, row) in u2_canopy.items():
        c.put_row(xs, y, red, row)
    c.put(20, 15, yellow[4])  # brass snap button

    # --- Front Rim & Flared Folded Leather Cuff (overlaps front of umbrellas) ---
    # 3/4 top rim of front cuff lip
    c.put_row(9, 18, kuro, [0, 5])
    c.put_row(25, 18, kuro, [3, 0])
    c.put_row(8, 19, kuro, [0, 5, 6])
    c.put_row(24, 19, kuro, [3, 2, 0])
    c.put_row(8, 20, kuro, [0, 4, 5, 6, 6, 5, 0, 5, 5, 4, 4, 4, 3, 3, 2, 2, 1, 0])

    # Folded cuff body with captain's front split notch at x=14
    for y in range(21, 27):
        xL = 8
        xR = 26 if y < 24 else 27
        c.put(xL, y, kuro[0])
        c.put(xL + 1, y, kuro[4])
        c.put(xL + 2, y, kuro[5])
        c.put(xL + 3, y, kuro[6] if y <= 24 else kuro[5])
        c.put(xL + 4, y, kuro[5])
        c.put(xL + 5, y, kuro[4])
        # Front captain's cuff split seam
        c.put(14, y, kuro[1] if y < 25 else kuro[0])
        c.put(15, y, kuro[4] if y < 25 else kuro[0])
        c.put(16, y, kuro[3])
        c.put(17, y, kuro[3])
        c.put(18, y, kuro[3])
        c.put(19, y, kuro[2])
        c.put(20, y, kuro[2])
        c.put(21, y, kuro[2])
        c.put(22, y, kuro[1])
        c.put(23, y, kuro[1])
        c.put(24, y, kuro[1])
        c.put(25, y, kuro[1])
        if xR == 27:
            c.put(26, y, kuro[1])
        c.put(xR, y, kuro[0])

    # Overhanging folded cuff bottom outline (with V-notch at x=14..15)
    c.hline(8, 13, 27, kuro[0])
    c.hline(16, 27, 27, kuro[0])
    c.put(14, 26, kuro[0])
    c.put(15, 26, kuro[0])

    # --- Boot Ankle Shaft & Leather Strap (y=28..37) ---
    for y in range(28, 38):
        c.put(10, y, kuro[0])
        for x in range(11, 26):
            if y == 28:
                shade = 1  # shadow directly under overhanging folded cuff
            elif x <= 13:
                shade = 4
            elif x <= 17:
                shade = 3
            elif x <= 21:
                shade = 2
            else:
                shade = 1
            c.put(x, y, kuro[shade])
        c.put(26, y, kuro[0])

    # Horizontal ankle strap wrapping around shaft behind buckle
    c.hline(10, 26, 29, kuro[0])
    c.hline(17, 25, 30, kuro[3])
    c.hline(22, 25, 30, kuro[2])
    c.hline(17, 25, 31, kuro[2])
    c.hline(22, 25, 31, kuro[1])
    c.hline(17, 25, 32, kuro[1])
    c.hline(10, 26, 33, kuro[0])

    # --- Square Front Buckle (gleaming brass frame on front face below cuff) ---
    # Outer dark brass outline seat (x=9..17, y=28..35)
    c.rect(9, 28, 17, 35, yellow[0])
    # Square brass ring (x=10..16, y=29..34)
    c.put_row(10, 29, yellow, [5, 5, 5, 4, 4, 3, 3])
    c.put_row(10, 34, yellow, [4, 3, 3, 2, 2, 2, 1])
    for y in range(30, 34):
        c.put(10, y, yellow[5] if y <= 31 else yellow[4])
        c.put(16, y, yellow[3] if y <= 31 else yellow[2])
    # Inner window of square buckle showing dark leather strap + brass prong
    c.rect(11, 30, 15, 33, kuro[1])
    c.hline(11, 15, 30, kuro[0])
    c.vline(11, 30, 33, kuro[0])
    c.hline(12, 15, 31, yellow[5])
    c.hline(12, 15, 32, yellow[3])

    # --- 3/4 Top-Lit Leather Vamp, Bulbous Toe Box & Sole (x=3..18, y=35..44) ---
    vamp_rows = {
        35: (8, [0, 0, 4, 5, 4, 3, 3, 2, 2, 2, 1, 1]),
        36: (6, [0, 0, 5, 6, 6, 5, 4, 3, 3, 2, 2, 1, 1]),
        37: (4, [0, 0, 5, 6, 6, 6, 5, 4, 3, 3, 2, 2, 1, 1]),
        38: (3, [0, 4, 5, 6, 6, 5, 4, 4, 3, 2, 2, 1]),
        39: (3, [0, 4, 5, 5, 5, 4, 3, 3, 2, 2, 1, 1]),
        40: (3, [0, 3, 4, 4, 3, 3, 2, 2, 1, 1, 1, 0]),
        41: (3, [0, 2, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0]),
        42: (3, [0, 1, 2, 2, 1, 1, 1, 1, 1, 0]),
    }
    for y, (xs, row) in vamp_rows.items():
        c.put_row(xs, y, kuro, row)

    # Thick stitched dark sole welt under front toe box & arch
    c.put_row(3, 43, wood, [0, 2, 3, 3, 2, 2, 2, 1, 1, 1, 0])
    c.hline(4, 15, 44, wood[0])
    c.hline(14, 17, 42, wood[0])
    c.hline(16, 17, 41, wood[0])

    # --- Broad Brass Heel (x=18..27, y=38..44) ---
    # Top brass welt rim
    c.put_row(18, 38, yellow, [0, 5, 5, 4, 4, 3, 3, 2, 1, 0])
    # Solid chunky metallic brass heel block
    for y in range(39, 44):
        if y == 39:
            c.put_row(18, y, yellow, [0, 5, 4, 4, 3, 3, 2, 2, 1, 0])
        elif y <= 41:
            c.put_row(18, y, yellow, [0, 5, 4, 3, 3, 3, 2, 1, 1, 0])
        else:
            c.put_row(18, y, yellow, [0, 4, 3, 3, 2, 2, 2, 1, 1, 0])
    # Brass heel rivets & specular detail
    c.put(19, 39, yellow[5])
    c.put(21, 40, yellow[1])
    c.put(25, 40, yellow[0])
    # Bottom outline of broad brass heel
    c.hline(18, 27, 44, yellow[0])

    return c.img


def draw_island_cocoa_roasting_drum():
    c = SpriteCanvas(48, 32)
    orange = PAL["orange"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Ground contact shadow beneath feet and copper drum
    c.hline(3, 39, 29, pavement[0])
    c.hline(2, 10, 28, asphalt[0])
    c.hline(11, 30, 28, asphalt[1])
    c.hline(31, 39, 28, asphalt[0])
    c.hline(3, 9, 27, asphalt[0])
    c.hline(13, 29, 27, pavement[0])
    c.hline(31, 38, 27, asphalt[0])
    c.hline(35, 40, 26, asphalt[1])

    # --- Back Splayed Black Iron Feet (behind drum) ---
    # Left back foot & rear iron brace
    c.put_row(2, 23, kuro, [0, 3, 2, 0])
    c.put_row(2, 24, kuro, [0, 4, 3, 2, 0])
    c.hline(2, 6, 25, kuro[0])
    # Right back foot (kept cleanly at x=35..39, y=24..26 clear of bent crank)
    c.put_row(35, 23, kuro, [0, 3, 2, 0])
    c.put_row(35, 24, kuro, [0, 4, 3, 2, 0])
    c.put_row(35, 25, kuro, [0, 2, 1, 1, 0])
    c.hline(35, 39, 26, kuro[0])

    # --- Horizontal Copper Roasting Drum Body + Round End (y=5..24) ---
    yc = 14.5
    ry = 9.5

    def drum_dx(y, rx):
        dy = (y - yc) / ry
        if abs(dy) >= 1.0:
            return 0
        return int(round(rx * math.sqrt(1.0 - dy * dy)))

    # Fill horizontal cylinder body from left curved contour to right ellipse
    for y in range(5, 25):
        xl = 10 - drum_dx(y, 4.0)
        xr_barrel = 33 - drum_dx(y, 4.2)

        if y == 5 or y == 24:
            shade = 0
        elif y == 6:
            shade = 4
        elif y <= 10:
            shade = 5
        elif y <= 12:
            shade = 4
        elif y <= 16:
            shade = 3
        elif y <= 19:
            shade = 2
        elif y == 21:
            shade = 2  # subtle metallic bottom bounce light
        else:
            shade = 1

        for x in range(xl, xr_barrel + 1):
            px_shade = shade
            # Taper bright specular highlight slightly toward right end
            if px_shade == 5 and (x > 27 or x < xl + 2):
                px_shade = 4
            c.put(x, y, orange[px_shade])

        # Left contour dark copper outline
        c.put(xl, y, orange[0])
        if y in (6, 23) and xl + 1 <= xr_barrel:
            c.put(xl + 1, y, orange[0] if y == 23 else orange[3])

    # Riveted curved copper reinforcing hoops wrapping around drum
    for hoop_x in (12, 28):
        for y in range(6, 24):
            hx = hoop_x - drum_dx(y, 2.2)
            if y <= 11:
                c.put(hx, y, orange[5])
                c.put(hx + 1, y, orange[2])
            elif y <= 17:
                c.put(hx, y, orange[4])
                c.put(hx + 1, y, orange[1])
            else:
                c.put(hx, y, orange[2])
                c.put(hx + 1, y, orange[0])

    # --- Broad Loading Flap on Top Plane of Copper Drum (y=7..15) ---
    for y in range(7, 16):
        shift = drum_dx(y, 2.2)
        fx0 = 16 - shift
        fx1 = 27 - shift
        if y == 7 or y == 15:
            c.hline(fx0, fx1, y, orange[0])
        else:
            c.put(fx0, y, orange[0])
            c.put(fx1, y, orange[0])
            for x in range(fx0 + 1, fx1):
                if y == 8 or x == fx0 + 1:
                    fshade = 5
                elif y <= 11:
                    fshade = 4
                elif y <= 13:
                    fshade = 3
                else:
                    fshade = 2
                c.put(x, y, orange[fshade])
            c.put(fx1 - 1, y, orange[2] if y <= 11 else orange[1])

    # Corner rivets on broad loading flap
    c.put(16, 9, orange[2])
    c.put(24, 9, orange[1])
    c.put(15, 13, orange[1])
    c.put(23, 13, orange[1])

    # Two black iron strap hinges along back edge of loading flap
    for hx in (17, 23):
        c.rect(hx, 6, hx + 1, 9, kuro[0])
        c.put(hx, 7, kuro[5])
        c.put(hx, 8, kuro[3])

    # Black iron pull handle / latch on front lip of loading flap
    c.rect(17, 14, 21, 16, kuro[0])
    c.hline(18, 20, 15, kuro[5])
    c.hline(17, 21, 17, orange[1])  # tiny cast shadow under latch

    # --- Elliptical Copper Round End on Right (x=29..37, y=5..24) ---
    for y in range(5, 25):
        dx_out = drum_dx(y, 4.2)
        xe0 = 33 - dx_out
        xe1 = 33 + dx_out
        for x in range(xe0, xe1 + 1):
            # Normalized ellipse distance for recessed end-plate
            nx = (x - 33.2) / 3.1
            ny = (y - yc) / 7.6
            dist2 = nx * nx + ny * ny

            if y == 5 or y == 24 or x == xe1:
                c.put(x, y, orange[0])
            elif x == xe0:
                c.put(x, y, orange[1] if y < 16 else orange[0])
            elif x == xe0 + 1:
                # Raised copper chime bevel catching top-left light
                c.put(x, y, orange[5] if y <= 13 else (orange[4] if y <= 19 else orange[2]))
            elif dist2 <= 1.0:
                # Recessed flat circular end-plate shaded away from top-left light
                if y + (x - 33) <= 13:
                    c.put(x, y, orange[3])
                elif y + (x - 33) <= 18:
                    c.put(x, y, orange[2])
                else:
                    c.put(x, y, orange[1])
            else:
                c.put(x, y, orange[3] if y <= 14 else orange[1])

    # Rivets around the copper round end plate
    for rx_pt, ry_pt in ((33, 7), (31, 10), (35, 10), (31, 19), (35, 19), (33, 22)):
        c.put(rx_pt, ry_pt, orange[4] if ry_pt < 15 else orange[0])

    # --- Front Black Iron Feet & Axle Bearings ---
    # Left black iron axle bearing post & flanged front foot (x=3..9, y=13..28)
    c.rect(4, 13, 6, 16, kuro[0])
    c.put(5, 14, kuro[5])
    c.put(5, 15, kuro[3])
    for y in range(17, 26):
        c.put_row(4, y, kuro, [0, 4, 2, 0])
    c.put_row(3, 25, kuro, [0, 5, 4, 3, 2, 0])
    c.put_row(3, 26, kuro, [0, 5, 4, 3, 2, 1, 0])
    c.put_row(3, 27, kuro, [0, 2, 2, 1, 1, 1, 0])
    c.hline(3, 9, 28, kuro[0])

    # Right black iron central axle hub & splayed A-frame leg below hub
    # Back-right strut connecting hub down to back foot (x=35..38, y=17..23)
    for i, y in enumerate(range(17, 24)):
        bx = 34 + (i // 2)
        c.put_row(bx, y, kuro, [0, 3, 1, 0])

    # Front-right iron leg descending from central hub to flanged front foot
    for y in range(17, 26):
        fx = 33 if y < 21 else 32
        c.put_row(fx, y, kuro, [0, 4, 2, 0])
    c.put_row(31, 25, kuro, [0, 5, 4, 3, 2, 0])
    c.put_row(31, 26, kuro, [0, 5, 4, 3, 2, 1, 0])
    c.put_row(31, 27, kuro, [0, 2, 2, 1, 1, 1, 0])
    c.hline(31, 37, 28, kuro[0])

    # Central black iron axle bearing boss at center of round end (33..35, 13..16)
    c.rect(32, 13, 35, 16, kuro[0])
    c.put(33, 14, kuro[5])
    c.put(34, 14, kuro[4])
    c.put(33, 15, kuro[3])
    c.put(34, 15, kuro[2])

    # --- Bent Crank Extending Beyond the Round End (x=35..46, y=13..22) ---
    # 1. Horizontal iron axle shaft projecting right beyond round end (x=37) to x=41
    c.hline(35, 41, 13, kuro[0])
    c.hline(35, 40, 14, kuro[5])
    c.put(38, 14, kuro[6])
    c.put(39, 14, kuro[6])
    c.hline(35, 39, 15, kuro[2])
    c.hline(35, 39, 16, kuro[0])

    # 2. Vertical 90-degree bent iron crank throw arm (x=39..42, y=14..22)
    c.put(42, 14, kuro[0])
    for y in range(15, 22):
        if y >= 17:
            c.put(39, y, kuro[0])
        c.put(40, y, kuro[5] if y <= 18 else kuro[4])
        c.put(41, y, kuro[2])
        if y <= 18:
            c.put(42, y, kuro[0])
    c.hline(40, 41, 22, kuro[0])

    # 3. Turned wooden crank handle grip extending further right (x=42..46, y=19..22)
    c.hline(42, 45, 19, wood[0])
    c.put_row(42, 20, wood, [5, 6, 6, 5])
    c.put_row(42, 21, wood, [3, 4, 3, 2])
    c.hline(42, 45, 22, wood[0])
    # Iron end-nut cap on crank handle tip
    c.put(46, 19, kuro[0])
    c.put(46, 20, kuro[5])
    c.put(46, 21, kuro[2])
    c.put(46, 22, kuro[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-anchor-fluke-bookends", (32, 32), draw_anchor_fluke_bookends),
        ("fa-captains-boot-umbrella-bin", (32, 48), draw_captains_boot_umbrella_bin),
        ("fa-island-cocoa-roasting-drum", (48, 32), draw_island_cocoa_roasting_drum),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()