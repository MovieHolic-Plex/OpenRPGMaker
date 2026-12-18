import math
import os
import pathlib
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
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
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r,g,b)} at ({x},{y})")


def draw_cape_bench():
    """fa-lodge-trail-cape-bench: 48x32 px."""
    c = Canvas(48, 32)
    W = PAL["wood"]
    F = PAL["foliage"]
    S = PAL["straw"]
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath bench ends and hanging cape pockets
    c.hline(3, 9, 30, ASP[1])
    c.hline(38, 44, 30, ASP[1])
    c.hline(12, 35, 29, ASP[1])
    c.rect(2, 28, 10, 29, INK[0])
    c.rect(37, 28, 45, 29, INK[0])
    c.set(2, 29, ASP[1])
    c.set(10, 29, ASP[1])
    c.set(37, 29, ASP[1])
    c.set(45, 29, ASP[1])
    c.hline(10, 37, 28, INK[0])
    c.hline(11, 36, 27, ASP[1])
    c.rect(13, 27, 21, 28, INK[0])
    c.rect(26, 27, 34, 28, INK[0])

    # 2. Lower oak stretcher rail connecting bench ends in shadow
    c.hline(9, 38, 24, W[0])
    c.hline(9, 38, 25, W[2])
    c.hline(13, 22, 25, W[1])
    c.hline(25, 34, 25, W[1])
    c.hline(9, 38, 26, W[0])

    # 3. Back oak rail, exposed 3/4 oak seat slats, and front oak rail
    c.hline(8, 39, 9, W[0])
    c.hline(8, 23, 10, W[5])
    c.hline(24, 39, 10, W[4])
    c.hline(8, 39, 11, W[3])

    for y in (12, 13):
        c.hline(8, 23, y, W[5])
        c.hline(24, 39, y, W[4])
    c.set(9, 12, W[6])
    c.set(10, 12, W[6])
    c.hline(8, 39, 14, W[1])
    for y in (15, 16):
        c.hline(8, 23, y, W[5])
        c.hline(24, 36, y, W[4])
        c.hline(37, 39, y, W[3])
    c.hline(8, 39, 17, W[1])
    c.hline(8, 23, 18, W[4])
    c.hline(24, 39, 18, W[3])

    # Front rail
    c.hline(8, 15, 19, W[5])
    c.hline(16, 39, 19, W[4])
    c.set(9, 19, W[6])
    c.set(10, 19, W[6])
    c.hline(8, 21, 20, W[4])
    c.hline(22, 39, 20, W[3])
    c.hline(8, 39, 21, W[2])
    c.hline(8, 39, 22, W[0])

    # 4. Left low oak bench end (x=2..9, y=7..28) in 3/4 view
    c.hline(3, 7, 7, W[0])
    c.vline(2, 8, 27, W[0])
    c.vline(9, 9, 27, W[0])
    c.set(8, 8, W[0])
    # 3/4 top cap plane
    c.hline(3, 5, 8, W[6])
    c.hline(6, 7, 8, W[5])
    for y in (9, 10):
        c.hline(3, 6, y, W[5])
        c.set(7, y, W[4])
        c.set(8, y, W[3])
    c.set(4, 9, W[6])
    c.hline(3, 5, 11, W[6])
    c.hline(6, 7, 11, W[5])
    c.set(8, 11, W[2])
    c.hline(3, 8, 12, W[2])

    # Left bench end front face & inner thickness
    for y in range(13, 28):
        c.set(3, y, W[5])
        c.set(4, y, W[4])
        c.set(5, y, W[4])
        c.set(6, y, W[3])
        c.set(7, y, W[3])
        c.set(8, y, W[2])
    c.vline(4, 15, 17, W[3])
    c.vline(6, 14, 17, W[2])
    c.vline(5, 22, 25, W[3])
    c.vline(7, 21, 25, W[2])
    # Tenon peg
    c.set(4, 19, W[6])
    c.set(5, 19, W[2])
    c.set(4, 20, W[2])
    c.set(5, 20, W[1])
    # Carved arch foot notch
    c.hline(2, 3, 28, W[0])
    c.hline(7, 9, 28, W[0])
    c.hline(4, 6, 26, W[0])
    c.set(3, 27, W[3])
    c.set(4, 27, W[0])
    c.set(5, 27, INK[0])
    c.set(6, 27, W[0])
    c.set(7, 27, W[2])
    c.hline(4, 6, 28, INK[0])

    # 5. Right low oak bench end (x=38..45, y=7..28) in 3/4 view
    c.hline(40, 44, 7, W[0])
    c.vline(38, 9, 27, W[0])
    c.vline(45, 8, 27, W[0])
    c.set(39, 8, W[0])
    # 3/4 top cap plane
    c.hline(40, 42, 8, W[5])
    c.hline(43, 44, 8, W[4])
    for y in (9, 10):
        c.set(39, y, W[3])
        c.hline(40, 43, y, W[4])
        c.set(44, y, W[3])
    c.set(41, 9, W[5])
    c.set(39, 11, W[2])
    c.hline(40, 42, 11, W[5])
    c.hline(43, 44, 11, W[4])
    c.hline(39, 44, 12, W[2])

    # Right bench end front face & inner thickness
    for y in range(13, 28):
        c.set(39, y, W[3] if y <= 18 else W[2])
        c.set(40, y, W[4])
        c.set(41, y, W[3])
        c.set(42, y, W[3])
        c.set(43, y, W[2])
        c.set(44, y, W[2])
    c.vline(41, 14, 17, W[4])
    c.vline(43, 15, 18, W[1])
    c.vline(42, 22, 25, W[2])
    c.vline(44, 21, 25, W[1])
    # Tenon peg
    c.set(42, 19, W[5])
    c.set(43, 19, W[1])
    c.set(42, 20, W[1])
    c.set(43, 20, W[0])
    # Carved arch foot notch
    c.hline(38, 40, 28, W[0])
    c.hline(44, 45, 28, W[0])
    c.hline(41, 43, 26, W[0])
    c.set(40, 27, W[3])
    c.set(41, 27, W[0])
    c.set(42, 27, INK[0])
    c.set(43, 27, W[0])
    c.set(44, 27, W[1])
    c.hline(41, 43, 28, INK[0])

    # 6. Broad green wool cape stretched between the two oak bench ends
    # Corner wool tabs & toggle pegs anchored to both bench ends
    c.hline(8, 11, 9, F[0])
    c.rect(8, 10, 11, 11, F[4])
    c.hline(8, 11, 12, F[0])
    c.set(8, 10, F[0])
    c.set(8, 11, F[0])
    c.set(9, 10, S[5])
    c.set(9, 11, S[3])

    c.hline(36, 39, 9, F[0])
    c.rect(36, 10, 39, 11, F[3])
    c.hline(36, 39, 12, F[0])
    c.set(39, 10, F[0])
    c.set(39, 11, F[0])
    c.set(38, 10, S[4])
    c.set(38, 11, S[2])

    c.hline(8, 11, 17, F[0])
    c.rect(8, 18, 11, 19, F[4])
    c.hline(8, 11, 20, F[0])
    c.set(8, 18, F[0])
    c.set(8, 19, F[0])
    c.set(9, 18, S[5])
    c.set(9, 19, S[3])

    c.hline(36, 39, 17, F[0])
    c.rect(36, 18, 39, 19, F[3])
    c.hline(36, 39, 20, F[0])
    c.set(39, 18, F[0])
    c.set(39, 19, F[0])
    c.set(38, 18, S[4])
    c.set(38, 19, S[2])

    # Main stretched wool top plane (x=11..36, y=9..19)
    c.hline(11, 36, 9, F[0])
    for y in range(10, 19):
        lx = 12 if 13 <= y <= 16 else 11
        rx = 35 if 13 <= y <= 16 else 36
        c.set(lx, y, F[0])
        c.set(rx, y, F[0])
        for x in range(lx + 1, rx):
            if x <= 26:
                col = F[4]
            elif x <= 32:
                col = F[3]
            else:
                col = F[2]
            c.set(x, y, col)

    # Taut hammock tension folds & rail-roll highlight across the wool seat
    c.hline(17, 30, 11, F[2])
    c.hline(19, 28, 12, F[3])
    for dx in range(5):
        c.set(12 + dx, 11 + (dx // 2), F[5])
        c.set(35 - dx, 11 + (dx // 2), F[3])
    c.hline(15, 22, 14, F[5])
    c.hline(16, 25, 15, F[3])
    c.hline(26, 33, 14, F[2])
    c.hline(14, 24, 16, F[4])
    c.hline(16, 21, 16, F[5])
    # Rounded front-rail bend highlight at y=18
    c.hline(12, 26, 18, F[5])
    c.hline(27, 35, 18, F[4])

    # 7. Raised wool hood forming a plump headrest at top-center (x=17..30, y=2..10)
    c.hline(21, 26, 2, F[0])
    c.set(19, 3, F[0])
    c.set(20, 3, F[0])
    c.hline(21, 24, 3, F[5])
    c.hline(25, 26, 3, F[4])
    c.set(27, 3, F[0])
    c.set(28, 3, F[0])

    c.set(18, 4, F[0])
    c.hline(19, 23, 4, F[5])
    c.hline(24, 27, 4, F[4])
    c.set(28, 4, F[3])
    c.set(29, 4, F[0])

    c.set(17, 5, F[0])
    c.set(18, 5, F[5])
    c.set(19, 5, F[5])
    c.hline(20, 27, 5, F[2])
    c.set(28, 5, F[4])
    c.set(29, 5, F[3])
    c.set(30, 5, F[0])

    for y in (6, 7, 8):
        c.set(17, y, F[0])
        c.set(18, y, F[5] if y < 8 else F[4])
        c.set(19, y, F[4])
        c.set(20, y, F[1])
        c.set(27, y, F[1])
        c.set(28, y, F[3])
        c.set(29, y, F[2])
        c.set(30, y, F[0])
    # Cushioned folded hood interior cavity
    c.hline(21, 26, 6, F[2])
    c.hline(21, 23, 7, F[4])
    c.hline(24, 26, 7, F[3])
    c.hline(21, 24, 8, F[3])
    c.hline(25, 26, 8, F[2])

    c.set(17, 9, F[0])
    c.set(18, 9, F[4])
    c.set(19, 9, F[3])
    c.hline(20, 27, 9, F[1])
    c.set(28, 9, F[2])
    c.set(29, 9, F[2])
    c.set(30, 9, F[0])

    c.set(18, 10, F[0])
    c.hline(19, 28, 10, F[2])
    c.set(29, 10, F[0])
    # Hood throat clasp
    c.set(23, 10, S[5])
    c.set(24, 10, S[3])
    c.set(23, 11, S[2])
    c.set(24, 11, F[1])

    # 8. Front cape drape & two square pockets hanging over the front rail
    # Outer cape side hems
    c.vline(11, 19, 23, F[0])
    c.vline(12, 19, 22, F[3])
    c.set(12, 23, F[0])

    c.vline(36, 19, 23, F[0])
    c.vline(35, 19, 22, F[2])
    c.set(35, 23, F[0])

    # Center split cape hem between the two square pockets (x=22..25)
    c.hline(22, 25, 19, F[3])
    for y in range(20, 23):
        c.set(22, y, F[3])
        c.set(23, y, F[0])
        c.set(24, y, F[2])
        c.set(25, y, F[2])
    c.hline(22, 25, 23, F[0])

    # Left square pocket (x=13..21, y=18..26 -> 9x9 px)
    c.hline(13, 21, 18, F[2])
    c.vline(13, 18, 26, F[0])
    c.vline(21, 18, 26, F[0])
    c.hline(13, 21, 26, F[0])
    # Pocket flap
    c.hline(14, 18, 19, F[5])
    c.hline(19, 20, 19, F[4])
    c.hline(14, 19, 20, F[4])
    c.set(20, 20, F[3])
    c.hline(14, 20, 21, F[1])
    # Pocket body
    c.rect(14, 22, 20, 25, F[3])
    c.vline(14, 22, 24, F[4])
    c.set(15, 22, F[4])
    c.set(15, 23, F[4])
    c.vline(20, 22, 25, F[2])
    c.hline(15, 20, 25, F[2])
    c.set(20, 25, F[1])
    # Button
    c.set(17, 20, S[5])
    c.set(17, 21, S[3])

    # Right square pocket (x=26..34, y=18..26 -> 9x9 px)
    c.hline(26, 34, 18, F[2])
    c.vline(26, 18, 26, F[0])
    c.vline(34, 18, 26, F[0])
    c.hline(26, 34, 26, F[0])
    # Pocket flap
    c.hline(27, 29, 19, F[5])
    c.hline(30, 33, 19, F[4])
    c.hline(27, 30, 20, F[4])
    c.hline(31, 33, 20, F[3])
    c.hline(27, 33, 21, F[1])
    # Pocket body
    c.rect(27, 22, 33, 25, F[3])
    c.vline(27, 22, 24, F[4])
    c.rect(32, 22, 33, 25, F[2])
    c.hline(28, 33, 25, F[2])
    c.set(33, 24, F[1])
    c.set(33, 25, F[1])
    # Button
    c.set(30, 20, S[4])
    c.set(30, 21, S[2])

    return c.img


def draw_berry_hod():
    """fa-rabbit-ear-berry-hod: 32x32 px."""
    c = Canvas(32, 32)
    C = PAL["cedar"]
    N = PAL["navy"]
    B = PAL["blue"]
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath basket base
    c.hline(6, 25, 29, ASP[1])
    c.hline(8, 23, 29, INK[0])
    c.hline(8, 23, 30, ASP[1])
    c.hline(10, 21, 30, INK[0])

    # 2. Two tall separate rabbit-ear loop handles (y=2..14)
    # Left loop handle (x=6..13, y=2..14), hollow interior hole x=9..10, y=5..10
    c.hline(8, 11, 2, C[0])
    c.set(7, 3, C[0])
    c.set(8, 3, C[6])
    c.set(9, 3, C[6])
    c.set(10, 3, C[5])
    c.set(11, 3, C[4])
    c.set(12, 3, C[0])

    c.set(6, 4, C[0])
    c.set(7, 4, C[6])
    c.set(8, 4, C[5])
    c.set(9, 4, C[0])
    c.set(10, 4, C[0])
    c.set(11, 4, C[4])
    c.set(12, 4, C[3])
    c.set(13, 4, C[0])

    for y in range(5, 11):
        c.set(6, y, C[0])
        c.set(7, y, C[6] if y <= 7 else C[5])
        c.set(8, y, C[0])
        # x=9, 10 remain transparent loop hole
        c.set(11, y, C[0])
        c.set(12, y, C[4] if y <= 8 else C[3])
        c.set(13, y, C[0])

    for y in range(11, 15):
        c.set(6, y, C[0])
        c.set(7, y, C[5])
        c.set(8, y, C[4])
        c.set(9, 11, C[0])
        c.set(10, 11, C[0])
        c.set(11, y, C[3])
        c.set(12, y, C[2])
        c.set(13, y, C[0])

    # Right loop handle (x=18..25, y=2..14), hollow interior hole x=21..22, y=5..10
    c.hline(20, 23, 2, C[0])
    c.set(19, 3, C[0])
    c.set(20, 3, C[5])
    c.set(21, 3, C[5])
    c.set(22, 3, C[4])
    c.set(23, 3, C[3])
    c.set(24, 3, C[0])

    c.set(18, 4, C[0])
    c.set(19, 4, C[5])
    c.set(20, 4, C[4])
    c.set(21, 4, C[0])
    c.set(22, 4, C[0])
    c.set(23, 4, C[3])
    c.set(24, 4, C[2])
    c.set(25, 4, C[0])

    for y in range(5, 11):
        c.set(18, y, C[0])
        c.set(19, y, C[5] if y <= 6 else C[4])
        c.set(20, y, C[0])
        # x=21, 22 remain transparent loop hole
        c.set(23, y, C[0])
        c.set(24, y, C[3] if y <= 8 else C[2])
        c.set(25, y, C[0])

    for y in range(11, 15):
        c.set(18, y, C[0])
        c.set(19, y, C[4])
        c.set(20, y, C[3])
        c.set(21, 11, C[0])
        c.set(22, 11, C[0])
        c.set(23, y, C[2])
        c.set(24, y, C[2])
        c.set(25, y, C[0])

    # 3. Back basket rim behind the berry mound
    c.hline(7, 24, 11, C[0])
    c.hline(7, 17, 12, C[4])
    c.hline(18, 24, 12, C[3])

    # 4. Dark blue berries visible between the tall handles and filling the 3/4 top plane
    # Deep berry bed under-fill
    c.rect(12, 11, 19, 14, N[0])
    c.rect(5, 13, 26, 20, N[0])

    def draw_berry(cx, cy, big=False, bright=False):
        if big:
            # 4x4 plump berry
            c.hline(cx - 1, cx, cy - 2, N[0])
            c.hline(cx - 1, cx, cy + 1, N[0])
            c.vline(cx - 2, cy - 1, cy, N[0])
            c.vline(cx + 1, cy - 1, cy, N[0])
            c.set(cx - 1, cy - 1, B[5] if bright else B[4])
            c.set(cx, cy - 1, B[3])
            c.set(cx - 1, cy, B[2])
            c.set(cx, cy, N[1])
        else:
            # 3x3 round berry
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if abs(dx) + abs(dy) == 2:
                        c.set(cx + dx, cy + dy, N[0])
            c.set(cx, cy - 1, B[3])
            c.set(cx - 1, cy, B[3])
            c.set(cx, cy, B[2])
            c.set(cx + 1, cy, N[2])
            c.set(cx, cy + 1, N[1])
            c.set(cx - 1, cy - 1, B[5] if bright else B[4])

    # Back & side berry layer
    berry_layout = [
        (7, 14, False, False),
        (10, 13, False, True),
        (21, 13, False, False),
        (24, 14, False, False),
        # Berries mounded prominently right BETWEEN the two loop handles (x=13..18, y=10..13)
        (14, 11, True, True),
        (17, 11, True, True),
        (16, 13, True, True),
        # Mid & front berry clusters across the scooped opening
        (6, 16, False, False),
        (9, 15, True, True),
        (13, 14, True, True),
        (19, 14, True, False),
        (23, 15, True, False),
        (25, 16, False, False),
        (8, 17, False, True),
        (11, 17, True, True),
        (15, 16, True, True),
        (18, 17, True, False),
        (21, 17, False, True),
        (13, 19, True, True),
        (17, 19, True, True),
        (15, 19, False, True),
    ]
    for bx, by, big, br in berry_layout:
        draw_berry(bx, by, big=big, bright=br)

    # 5. Low split-oak basket walls & scooped-down front rim
    # Basket horizontal span per row y=13..28
    span = {
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (6, 25),
        28: (7, 24),
    }

    # Scooped-down front rim curve (high at sides y=13..14, scooping deeply to y=20 in center)
    rim_y = {}
    for x in range(3, 29):
        dist = min(abs(x - 15), abs(x - 16))
        if dist >= 11:
            rim_y[x] = 13
        elif dist >= 9:
            rim_y[x] = 14
        elif dist >= 7:
            rim_y[x] = 16
        elif dist >= 5:
            rim_y[x] = 18
        elif dist >= 3:
            rim_y[x] = 19
        else:
            rim_y[x] = 20

    # Fill woven split-oak basket face below the scooped rim
    for y in range(13, 28):
        lx, rx = span[y]
        for x in range(lx, rx + 1):
            ry = rim_y[x]
            if y < ry:
                continue
            if x == lx or x == rx:
                c.set(x, y, C[0])
                continue
            if y == ry:
                c.set(x, y, C[0])
            elif y == ry + 1:
                # Lit bent-oak rim top bevel with lashing wraps
                wrap = (x in (7, 11, 15, 19, 23))
                if x <= 12:
                    c.set(x, y, C[4] if wrap else C[6])
                elif x <= 20:
                    c.set(x, y, C[3] if wrap else C[5])
                else:
                    c.set(x, y, C[2] if wrap else C[4])
            elif y == ry + 2:
                wrap = (x in (8, 12, 16, 20, 24))
                if x <= 12:
                    c.set(x, y, C[3] if wrap else C[5])
                elif x <= 20:
                    c.set(x, y, C[2] if wrap else C[4])
                else:
                    c.set(x, y, C[1] if wrap else C[3])
            elif y == ry + 3:
                c.set(x, y, C[1] if x <= 21 else C[0])
            elif y == 27:
                # Sturdy split-oak bottom base hoop
                if x <= 12:
                    c.set(x, y, C[4])
                elif x <= 19:
                    c.set(x, y, C[3])
                else:
                    c.set(x, y, C[2])
            else:
                # Alternating split-oak checkerboard weave with 1px splint crevices
                hb = (y - 16) // 2
                vb = (x - 4) // 3
                is_crevice = ((y - 16) % 2 == 1 and (hb + vb) % 2 == 0) or (
                    (x - 4) % 3 == 2 and (hb + vb) % 2 == 1
                )
                if x <= 10:
                    col = C[2] if is_crevice else (C[5] if (hb + vb) % 2 == 0 else C[4])
                elif x <= 20:
                    col = C[1] if is_crevice else (C[4] if (hb + vb) % 2 == 0 else C[3])
                else:
                    col = C[1] if is_crevice else (C[3] if (hb + vb) % 2 == 0 else C[2])
                c.set(x, y, col)

    # Ensure crisp continuous outer & bottom basket outline
    for y in range(13, 28):
        lx, rx = span[y]
        if y >= rim_y[lx]:
            c.set(lx, y, C[0])
        if y >= rim_y[rx]:
            c.set(rx, y, C[0])
        if y < 27:
            nlx, nrx = span[y + 1]
            if nlx > lx:
                c.set(lx, y, C[0])
            if nrx < rx:
                c.set(rx, y, C[0])
    c.hline(7, 24, 28, C[0])

    return c.img


def draw_pinecone_cabinet():
    """fa-pinecone-pantry-cabinet: 32x48 px."""
    c = Canvas(32, 48)
    C = PAL["cedar"]
    W = PAL["wood"]
    CR = PAL["cream"]
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath cabinet feet and bottom cubby
    c.hline(3, 9, 46, ASP[1])
    c.hline(22, 28, 46, ASP[1])
    c.hline(9, 22, 46, ASP[1])
    c.rect(4, 45, 8, 46, INK[0])
    c.rect(23, 45, 27, 46, INK[0])
    c.hline(8, 23, 45, INK[0])
    c.hline(9, 22, 44, INK[0])

    # 2. Broad bottom cubby (x=3..28, y=27..45)
    # Outer left & right pine frame posts
    c.vline(3, 27, 44, C[0])
    c.vline(28, 27, 44, C[0])
    for y in range(28, 44):
        # Left pine pillar
        c.set(4, y, C[6] if y <= 33 else C[5])
        c.set(5, y, C[4])
        c.set(6, y, C[2])
        # Right pine pillar
        c.set(25, y, C[4])
        c.set(26, y, C[3])
        c.set(27, y, C[2])
    # Subtle pine grain on posts
    c.vline(5, 32, 36, C[3])
    c.vline(26, 33, 38, C[2])

    # Deep recessed cubby interior (x=7..24, y=27..40)
    c.rect(7, 27, 24, 30, W[0])
    for y in range(31, 36):
        for x in range(7, 25):
            if x in (10, 15, 20):
                c.set(x, y, W[1])
            elif x <= 15:
                c.set(x, y, W[3] if y >= 33 else W[2])
            else:
                c.set(x, y, W[2] if y >= 33 else W[1])
    c.hline(7, 24, 36, W[1])

    # 3/4 interior cubby floor plane (x=7..24, y=37..40)
    for y in range(37, 41):
        for x in range(7, 25):
            if x <= 14:
                col = C[4] if y >= 39 else C[3]
            elif x <= 19:
                col = C[3] if y >= 39 else C[2]
            else:
                col = C[2] if y >= 39 else W[2]
            c.set(x, y, col)
    # Crock contact shadow on cubby floor
    c.hline(10, 21, 39, W[1])
    c.hline(11, 20, 40, W[0])

    # Cubby front floor lip, base apron, and corner bracket feet
    c.hline(6, 16, 41, C[5])
    c.hline(17, 25, 41, C[4])
    c.hline(4, 16, 42, C[4])
    c.hline(17, 27, 42, C[3])
    c.hline(4, 15, 43, C[3])
    c.hline(16, 27, 43, C[2])
    c.hline(9, 22, 44, C[0])
    # Left & right feet
    c.hline(4, 7, 44, C[3])
    c.set(8, 44, C[0])
    c.hline(3, 8, 45, C[0])
    c.set(23, 44, C[0])
    c.hline(24, 27, 44, C[2])
    c.hline(23, 28, 45, C[0])

    # 3. Single cream crock inside the broad bottom cubby (x=10..21, y=30..40)
    # Lid knob
    c.hline(15, 16, 30, CR[0])
    c.set(14, 31, CR[0])
    c.set(15, 31, CR[6])
    c.set(16, 31, CR[4])
    c.set(17, 31, CR[0])
    # 3/4 elliptical lid top plane & rolled collar rim
    c.set(12, 32, CR[0])
    c.set(13, 32, CR[5])
    c.set(14, 32, CR[6])
    c.set(15, 32, CR[4])
    c.set(16, 32, CR[3])
    c.set(17, 32, CR[4])
    c.set(18, 32, CR[3])
    c.set(19, 32, CR[0])

    c.set(11, 33, CR[0])
    c.set(12, 33, CR[5])
    c.set(13, 33, CR[6])
    c.hline(14, 16, 33, CR[5])
    c.hline(17, 18, 33, CR[4])
    c.set(19, 33, CR[2])
    c.set(20, 33, CR[0])

    c.set(11, 34, CR[0])
    c.set(12, 34, CR[4])
    c.hline(13, 14, 34, CR[6])
    c.hline(15, 17, 34, CR[5])
    c.set(18, 34, CR[3])
    c.set(19, 34, CR[1])
    c.set(20, 34, CR[0])

    # Neck groove
    c.set(11, 35, CR[0])
    c.set(12, 35, CR[3])
    c.hline(13, 15, 35, CR[4])
    c.hline(16, 18, 35, CR[2])
    c.set(19, 35, CR[1])
    c.set(20, 35, CR[0])

    # Plump stoneware body
    for y in range(36, 39):
        c.set(11, y, CR[0])
        c.set(12, y, CR[4])
        c.set(13, y, CR[6])
        c.set(14, y, CR[5])
        c.set(15, y, CR[5])
        c.set(16, y, CR[4])
        c.set(17, y, CR[4])
        c.set(18, y, CR[3] if y == 36 else CR[2])
        c.set(19, y, CR[1])
        c.set(20, y, CR[0])
    # Stoneware accent stripe on crock shoulder
    c.set(12, 37, CR[3])
    c.set(13, 37, CR[5])
    c.hline(14, 15, 37, CR[3])
    c.hline(16, 17, 37, CR[2])
    c.set(18, 37, CR[1])

    # Side lug handles on crock
    c.set(10, 35, CR[0])
    c.set(9, 36, CR[0])
    c.set(10, 36, CR[5])
    c.set(9, 37, CR[0])
    c.set(10, 37, CR[3])
    c.set(10, 38, CR[0])

    c.set(21, 35, CR[0])
    c.set(21, 36, CR[2])
    c.set(22, 36, CR[0])
    c.set(21, 37, CR[1])
    c.set(22, 37, CR[0])
    c.set(21, 38, CR[0])

    # Rounded crock bottom resting on cubby floor
    c.set(12, 39, CR[0])
    c.set(13, 39, CR[4])
    c.hline(14, 15, 39, CR[5])
    c.hline(16, 17, 39, CR[3])
    c.set(18, 39, CR[1])
    c.set(19, 39, CR[0])
    c.hline(13, 18, 40, CR[0])

    # Helper to draw a single rounded pinecone-scale scallop with top-left light
    def draw_scallop(x1, x2, y_top, y_bot, tone_offset=0):
        # tone_offset: +1 left/bright, 0 center, -1 right/shaded
        hi = C[min(6, 5 + tone_offset)]
        mid = C[max(2, min(5, 4 + tone_offset))]
        sh = C[max(1, min(4, 3 + tone_offset))]
        c.hline(x1 + 1, x2 - 1, y_top, hi)
        for y in range(y_top, y_bot - 1):
            c.set(x1, y, C[0])
            c.set(x2, y, C[0])
            for x in range(x1 + 1, x2):
                if x == x1 + 1 and y == y_top:
                    c.set(x, y, hi)
                elif x <= (x1 + x2) // 2:
                    c.set(x, y, hi if y == y_top else mid)
                else:
                    c.set(x, y, mid if y == y_top else sh)
        # Rounded U-bottom of pinecone scallop
        y_m = y_bot - 1
        c.set(x1, y_m, C[0])
        c.set(x1 + 1, y_m, C[0])
        c.set(x2 - 1, y_m, C[0])
        c.set(x2, y_m, C[0])
        for x in range(x1 + 2, x2 - 1):
            c.set(x, y_m, mid if x <= (x1 + x2) // 2 else sh)
        if x2 - x1 >= 4:
            c.hline(x1 + 2, x2 - 2, y_bot, C[0])
        else:
            c.hline(x1 + 1, x2 - 1, y_bot, C[0])

    # Helper to draw a curved 3/4 shelf top plane before its overlapping scalloped apron
    def draw_shelf_top(x1, x2, y_back, y_front_side, y_front_mid):
        mid_l = (x1 + x2) // 2 - (x2 - x1) // 4
        mid_r = (x1 + x2) // 2 + (x2 - x1) // 4
        c.hline(x1 + 1, x2 - 1, y_back, C[0])
        for x in range(x1, x2 + 1):
            yf = y_front_mid if (mid_l <= x <= mid_r) else y_front_side
            if x == x1 or x == x2:
                c.vline(x, y_back + 1, yf, C[0])
                continue
            ratio = (x - x1) / max(1, (x2 - x1))
            for y in range(y_back + 1, yf):
                if ratio < 0.42:
                    col = C[5]
                elif ratio < 0.72:
                    col = C[4]
                else:
                    col = C[3]
                c.set(x, y, col)
            # Crisp 3/4 shelf front lip highlight
            if ratio < 0.48:
                c.set(x, yf, C[6])
            elif ratio < 0.78:
                c.set(x, yf, C[5])
            else:
                c.set(x, yf, C[4])

    # 4. Shelf 3 (lowest & broadest overlapping scalloped shelf: x=2..29, y=20..28)
    draw_shelf_top(2, 29, 20, 23, 24)
    # 5 overlapping scallops painted outer -> mid -> center for true overlapping scale edges
    draw_scallop(2, 7, 24, 27, tone_offset=1)
    draw_scallop(24, 29, 24, 27, tone_offset=-1)
    draw_scallop(7, 13, 25, 28, tone_offset=1)
    draw_scallop(18, 24, 25, 28, tone_offset=-1)
    draw_scallop(12, 19, 25, 28, tone_offset=0)

    # Tapered pine cabinet cheeks & cast shadow from Shelf 2 onto back of Shelf 3
    c.hline(6, 25, 21, C[1])
    c.hline(8, 23, 22, C[2])
    c.set(4, 19, C[0])
    c.set(4, 20, C[0])
    c.set(5, 20, C[4])
    c.set(27, 19, C[0])
    c.set(27, 20, C[0])
    c.set(26, 20, C[2])

    # 5. Shelf 2 (middle overlapping scalloped shelf: x=5..26, y=13..21)
    draw_shelf_top(5, 26, 13, 16, 17)
    # 4 overlapping scallops
    draw_scallop(5, 10, 17, 20, tone_offset=1)
    draw_scallop(21, 26, 17, 20, tone_offset=-1)
    draw_scallop(15, 21, 18, 21, tone_offset=0)
    draw_scallop(10, 16, 18, 21, tone_offset=1)

    # Tapered pine cheeks & cast shadow from Shelf 1 onto back of Shelf 2
    c.hline(9, 22, 14, C[1])
    c.hline(10, 21, 15, C[2])
    c.set(7, 12, C[0])
    c.set(7, 13, C[0])
    c.set(8, 13, C[4])
    c.set(24, 12, C[0])
    c.set(24, 13, C[0])
    c.set(23, 13, C[2])

    # 6. Shelf 1 (upper overlapping scalloped shelf: x=8..23, y=7..14)
    draw_shelf_top(8, 23, 7, 9, 10)
    # 3 overlapping scallops
    draw_scallop(8, 13, 10, 13, tone_offset=1)
    draw_scallop(18, 23, 10, 13, tone_offset=-1)
    draw_scallop(12, 19, 11, 14, tone_offset=0)

    # Shadow from Cone Tip onto Shelf 1's 3/4 top surface
    c.hline(11, 20, 8, C[2])

    # 7. Narrowing Cone Tip finial (x=11..20 narrowing to apex x=15..16 at y=1)
    draw_scallop(11, 15, 5, 8, tone_offset=1)
    draw_scallop(16, 20, 5, 8, tone_offset=-1)
    draw_scallop(13, 18, 5, 8, tone_offset=0)

    # Upper cone taper (y=1..4)
    c.set(12, 4, C[0])
    c.set(13, 4, C[6])
    c.set(14, 4, C[5])
    c.set(15, 4, C[5])
    c.set(16, 4, C[4])
    c.set(17, 4, C[3])
    c.set(18, 4, C[2])
    c.set(19, 4, C[0])

    c.set(13, 3, C[0])
    c.set(14, 3, C[6])
    c.set(15, 3, C[5])
    c.set(16, 3, C[4])
    c.set(17, 3, C[3])
    c.set(18, 3, C[0])

    c.set(14, 2, C[0])
    c.set(15, 2, C[6])
    c.set(16, 2, C[4])
    c.set(17, 2, C[0])

    c.hline(15, 16, 1, C[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-trail-cape-bench", (48, 32), draw_cape_bench),
        ("fa-rabbit-ear-berry-hod", (32, 32), draw_berry_hod),
        ("fa-pinecone-pantry-cabinet", (32, 48), draw_pinecone_cabinet),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()