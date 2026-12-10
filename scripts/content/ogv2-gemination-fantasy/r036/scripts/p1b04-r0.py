import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, color_hex: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), hex_to_rgba(color_hex))

    def hline(self, x1: int, x2: int, y: int, color_hex: str) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color_hex)

    def vline(self, x: int, y1: int, y2: int, color_hex: str) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color_hex)

    def rect(self, x1: int, y1: int, x2: int, y2: int, fill_hex: str, outline_hex: str | None = None) -> None:
        self.draw.rectangle(
            [x1, y1, x2, y2],
            fill=hex_to_rgba(fill_hex),
            outline=hex_to_rgba(outline_hex) if outline_hex else None,
        )

    def poly(self, pts: list[tuple[int, int]], fill_hex: str, outline_hex: str | None = None) -> None:
        self.draw.polygon(
            pts,
            fill=hex_to_rgba(fill_hex),
            outline=hex_to_rgba(outline_hex) if outline_hex else None,
        )

    def line(self, x1: int, y1: int, x2: int, y2: int, color_hex: str) -> None:
        self.draw.line([(x1, y1), (x2, y2)], fill=hex_to_rgba(color_hex), width=1)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_bellows_cart() -> Image.Image:
    c = PixelCanvas(48, 32)
    W = PALETTE["wood"]
    R = PALETTE["red"]
    Y = PALETTE["yellow"]
    S = PALETTE["steel"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under cart, near wheel, rear strut, and front treadle
    c.hline(11, 41, 25, PAV[0])
    c.hline(9, 42, 26, PAV[0])
    c.hline(11, 40, 26, INK[0])
    c.hline(10, 42, 27, PAV[0])
    c.hline(12, 40, 27, INK[0])
    c.hline(12, 25, 28, PAV[0])
    c.hline(13, 24, 28, INK[0])
    c.hline(28, 41, 28, PAV[0])
    c.hline(29, 40, 28, INK[0])
    c.hline(13, 23, 29, PAV[0])
    c.hline(15, 21, 29, INK[0])
    c.hline(29, 41, 29, PAV[0])
    c.hline(31, 39, 29, INK[0])
    c.hline(15, 21, 30, PAV[0])
    c.hline(31, 39, 30, PAV[0])

    # 2. Far-side wheel peeking above the cart bed (top-center)
    c.hline(19, 23, 2, S[0])
    c.hline(17, 18, 3, S[0])
    c.hline(19, 22, 3, S[3])
    c.px(23, 3, S[2])
    c.hline(24, 25, 3, S[0])
    c.px(16, 4, S[0])
    c.hline(17, 18, 4, S[3])
    c.hline(19, 23, 4, W[4])
    c.hline(24, 25, 4, S[2])
    c.px(26, 4, S[0])
    c.px(16, 5, S[2])
    c.hline(17, 18, 5, W[4])
    c.hline(19, 23, 5, W[1])
    c.hline(24, 25, 5, W[3])
    c.px(26, 5, S[0])
    c.px(16, 6, S[0])
    c.px(17, 6, W[3])
    c.px(18, 6, INK[0])
    c.px(19, 6, W[3])
    c.hline(20, 21, 6, INK[0])
    c.px(22, 6, W[3])
    c.hline(23, 24, 6, INK[0])
    c.px(25, 6, W[2])
    c.px(26, 6, S[0])

    # 3. Oak cart push-handles (right) & rear support leg
    # Far handle
    c.hline(39, 45, 10, W[0])
    c.hline(39, 44, 11, W[5])
    c.px(45, 11, W[6])
    c.px(46, 11, W[0])
    c.hline(39, 45, 12, W[3])
    c.px(46, 12, W[0])
    c.hline(39, 45, 13, W[0])

    # Near handle
    c.hline(40, 45, 16, W[0])
    c.hline(40, 44, 17, W[6])
    c.px(45, 17, W[5])
    c.px(46, 17, W[0])
    c.hline(40, 45, 18, W[3])
    c.px(46, 18, W[0])
    c.hline(40, 45, 19, W[0])

    # Rear support leg
    for y in range(21, 26):
        c.px(38, y, W[0])
        c.px(39, y, W[3] if y < 24 else W[2])
        c.px(40, y, W[1])
        c.px(41, y, W[0])
    c.hline(38, 41, 26, W[0])

    # Oak cart bed (3/4 top deck + front beam face)
    c.hline(9, 41, 13, W[0])
    for y in range(14, 18):
        c.px(9, y, W[0])
        for x in range(10, 41):
            c.px(x, y, W[5] if x < 26 else W[4])
        c.px(41, y, W[0])
    c.hline(10, 40, 16, W[3])  # plank seam

    # Front rail thickness of cart bed
    c.px(9, 18, W[0])
    c.hline(10, 26, 18, W[6])
    c.hline(27, 40, 18, W[5])
    c.px(41, 18, W[0])

    c.px(9, 19, W[0])
    c.hline(10, 27, 19, W[4])
    c.hline(28, 39, 19, W[3])
    c.px(40, 19, W[2])
    c.px(41, 19, W[0])
    for rx in (11, 26, 39):
        c.px(rx, 19, S[3])  # iron frame bolts

    c.px(9, 20, W[0])
    c.hline(10, 25, 20, W[3])
    c.hline(26, 39, 20, W[2])
    c.px(40, 20, W[1])
    c.px(41, 20, W[0])
    c.hline(9, 41, 21, W[0])

    # 4. Brass snout projecting left (X=1..11)
    # Collar flange at X=9..11
    c.hline(9, 11, 10, Y[0])
    c.px(9, 11, Y[0])
    c.px(10, 11, Y[5])
    c.px(11, 11, Y[4])
    c.hline(9, 11, 12, Y[4])
    c.px(10, 12, Y[5])
    c.hline(9, 11, 13, Y[3])
    c.hline(9, 11, 14, Y[2])
    c.px(9, 15, Y[0])
    c.hline(10, 11, 15, Y[1])
    c.hline(9, 11, 16, Y[0])

    # Mid tapered brass cone X=5..8
    c.hline(5, 8, 11, Y[0])
    c.hline(5, 7, 12, Y[5])
    c.px(8, 12, Y[4])
    c.hline(5, 8, 13, Y[3])
    c.hline(5, 8, 14, Y[1])
    c.hline(5, 8, 15, Y[0])

    # Narrow neck X=3..4 and flared brass nozzle bead X=1..2
    c.hline(3, 4, 12, Y[0])
    c.hline(3, 4, 13, Y[5])
    c.hline(3, 4, 14, Y[2])
    c.hline(3, 4, 15, Y[0])

    c.px(2, 11, Y[0])
    c.px(2, 12, Y[5])
    c.px(2, 13, Y[4])
    c.px(2, 14, Y[2])
    c.px(2, 15, Y[0])
    c.px(1, 12, Y[0])
    c.px(1, 13, INK[0])
    c.px(1, 14, Y[0])

    # 5. Red leather bellows lying lengthwise (X=11..39)
    bellows_cols = {
        11: (10, 14, 16),
        12: (9, 14, 17),
        13: (9, 14, 17),
        14: (8, 14, 17),
        15: (8, 14, 17),
        16: (7, 14, 18),
        17: (7, 14, 18),
        18: (6, 14, 18),
        19: (6, 14, 18),
        20: (5, 14, 18),
        21: (5, 14, 18),
        22: (4, 14, 18),
        23: (4, 14, 18),
        24: (4, 14, 18),
        25: (3, 14, 18),
        26: (3, 14, 18),
        27: (3, 14, 18),
        28: (3, 14, 18),
        29: (3, 14, 18),
        30: (3, 14, 18),
        31: (3, 14, 18),
        32: (3, 14, 18),
        33: (4, 13, 18),
        34: (4, 13, 18),
        35: (4, 13, 18),
        36: (5, 13, 17),
        37: (6, 12, 17),
        38: (7, 12, 16),
        39: (8, 11, 15),
    }

    # Accordion front pleated leather gusset
    for x, (y_top, y_mid, y_bot) in bellows_cols.items():
        for y in range(y_mid + 1, y_bot + 1):
            if y == y_bot or x in (11, 39):
                c.px(x, y, R[0])
            elif y == 15:
                c.px(x, y, R[4] if x < 31 else (R[3] if x < 36 else R[2]))
            elif y == 16:
                c.px(x, y, R[0] if 14 <= x <= 36 else R[1])
            elif y == 17:
                c.px(x, y, R[3] if x < 31 else R[2])
            else:
                c.px(x, y, R[2] if x < 32 else R[1])
    # Zig-zag accordion teeth silhouette on right belly
    c.px(38, 13, R[2])
    c.px(39, 13, R[0])
    c.px(37, 14, R[0])
    c.px(38, 15, R[2])
    c.px(39, 15, R[0])
    c.px(37, 16, R[0])

    # Top pear-shaped red leather leaf (3/4 top plane)
    for x, (y_top, y_mid, _) in bellows_cols.items():
        prev_top, prev_mid = bellows_cols.get(x - 1, (y_top + 1, y_mid - 1, 0))[:2]
        next_top, next_mid = bellows_cols.get(x + 1, (y_top + 1, y_mid - 1, 0))[:2]
        for y in range(y_top, y_mid + 1):
            is_edge = (
                y == y_top
                or y == y_mid
                or x in (11, 39)
                or y < prev_top
                or y > prev_mid
                or y < next_top
                or y > next_mid
            )
            if is_edge:
                c.px(x, y, R[0])
            else:
                if 22 <= x <= 29 and y_top + 1 <= y <= y_top + 2:
                    c.px(x, y, R[5])
                elif 17 <= x <= 32 and y <= y_top + 4 and y < y_mid - 2:
                    c.px(x, y, R[4])
                elif x >= 36 or y == y_mid - 1:
                    c.px(x, y, R[2] if x < 36 else R[1])
                else:
                    c.px(x, y, R[3])

    # Brass perimeter studs along top red leather leaf
    for tx in (16, 20, 24, 28, 32, 35):
        yt, ym, _ = bellows_cols[tx]
        c.px(tx, yt + 1, Y[4])
        c.px(tx, ym - 1, Y[3])

    # Central oak air-valve clapper on top plane of bellows
    c.rect(26, 7, 30, 10, W[4], W[0])
    c.hline(27, 29, 8, W[5])
    c.hline(27, 28, 9, R[0])

    # Oak nose binding block (left of bellows) & tail hinge clevis (right of bellows)
    c.rect(11, 10, 13, 15, W[4], W[0])
    c.px(12, 11, W[6])
    c.px(12, 14, W[2])

    c.rect(38, 8, 41, 11, W[4], W[0])
    c.px(39, 9, W[5])
    c.px(40, 10, S[4])

    # 6. Iron linkage rod from bellows tail clevis down to broad treadle
    c.line(40, 11, 37, 21, S[3])
    c.line(41, 11, 38, 21, S[0])

    # 7. Near-side spoked cart wheel (X=13..23, Y=19..29)
    wheel_rows = [
        "...SSSSS...",
        "..SiiimsS..",
        ".SiWWwwdsS.",
        "SiW.w.w.dsS",
        "SiWwHhw.dsS",
        "SiwHPhdwdsS",
        "Smw.hh.wdsS",
        "Ssd.w.w.DsS",
        ".SsdddDDsS.",
        "..SsssssS..",
        "...SSSSS...",
    ]
    w_map = {
        "S": S[0],
        "i": S[4],
        "m": S[3],
        "s": S[1],
        "W": W[5],
        "w": W[4],
        "d": W[2],
        "D": W[1],
        "H": W[6],
        "P": S[5],
        "h": S[1],
        ".": INK[0],
    }
    for dy, row in enumerate(wheel_rows):
        for dx, ch in enumerate(row):
            if ch == "." and (dx in (0, 1, 9, 10) or dy in (0, 1, 9, 10)):
                continue
            if (dx, dy) in ((1, 2), (9, 2), (1, 8), (9, 8)):
                if ch == ".":
                    continue
            c.px(13 + dx, 19 + dy, w_map[ch])

    # 8. Broad oak treadle tipped toward the viewer (X=27..41, Y=20..29)
    for ry in range(7):
        y = 20 + ry
        xl = 27 + (ry // 2)
        xr = 36 + (ry // 2)
        if ry == 0:
            c.hline(xl, xr, y, W[0])
            c.px(xl + 1, y, S[3])
            c.px(xr - 2, y, S[3])
        else:
            c.px(xl, y, W[0])
            c.px(xl + 1, y, W[6])
            for x in range(xl + 2, xr):
                if ry in (2, 4):
                    c.px(x, y, W[6] if x < xr - 2 else W[5])
                elif ry in (3, 5):
                    c.px(x, y, W[3])
                else:
                    c.px(x, y, W[5] if x < xl + 5 else W[4])
            c.px(xr, y, W[3])
            c.px(xr + 1, y, W[0])

    # Front lip & thickness of the tipped treadle
    c.px(30, 27, W[0])
    c.hline(31, 35, 27, W[6])
    c.hline(36, 39, 27, W[5])
    c.px(40, 27, W[2])
    c.px(41, 27, W[0])

    c.px(30, 28, W[0])
    c.hline(31, 36, 28, W[3])
    c.hline(37, 40, 28, W[2])
    c.px(41, 28, W[0])

    c.hline(30, 41, 29, W[0])

    return c.img


def draw_steel_cuirass_stack() -> Image.Image:
    c = PixelCanvas(32, 32)
    T = PALETTE["tile"]
    CW = PALETTE["coolwhite"]
    W = PALETTE["wood"]
    Y = PALETTE["yellow"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Ground contact shadow
    c.hline(4, 27, 26, PAV[0])
    c.hline(3, 28, 27, PAV[0])
    c.hline(5, 26, 27, INK[0])
    c.hline(3, 28, 28, PAV[0])
    c.hline(4, 27, 28, INK[0])
    c.hline(3, 10, 29, PAV[0])
    c.hline(4, 9, 29, INK[0])
    c.hline(21, 28, 29, PAV[0])
    c.hline(22, 27, 29, INK[0])
    c.hline(4, 9, 30, PAV[0])
    c.hline(22, 27, 30, PAV[0])

    # 2. Back & side rails of low oak cradle
    for y in range(15, 22):
        # Left cradle side arm
        c.px(3, y, W[0])
        c.px(4, y, W[6] if y < 18 else W[5])
        c.px(5, y, W[4])
        c.px(6, y, W[0])
        # Right cradle side arm
        c.px(25, y, W[0])
        c.px(26, y, W[5] if y < 18 else W[4])
        c.px(27, y, W[2])
        c.px(28, y, W[0])
    c.hline(3, 6, 15, W[0])
    c.hline(25, 28, 15, W[0])

    # 3. Rearmost (3rd) Blue-Steel Cuirass (Y=2..11, X=6..23, staggered left)
    c.hline(7, 9, 2, T[0])
    c.hline(20, 22, 2, T[0])

    c.px(6, 3, T[0])
    c.hline(7, 9, 3, T[6])
    c.px(10, 3, T[0])
    c.px(19, 3, T[0])
    c.hline(20, 22, 3, T[4])
    c.px(23, 3, T[0])

    c.px(6, 4, T[0])
    c.hline(7, 9, 4, T[4])
    c.hline(10, 19, 4, T[0])  # neck scoop rim
    c.hline(20, 22, 4, T[3])
    c.px(23, 4, T[0])

    c.px(7, 5, T[0])
    c.hline(8, 15, 5, T[5])  # lit rolled collar & upper dome separating from plate 2
    c.hline(16, 21, 5, T[4])
    c.px(22, 5, T[0])

    for y in range(6, 11):
        c.px(7, y, T[0])
        c.hline(8, 15, y, T[4])
        c.hline(16, 21, y, T[3])
        c.px(22, y, T[0])

    # 4. Middle (2nd) Blue-Steel Cuirass (Y=5..16, X=8..25, staggered right)
    c.hline(8, 11, 5, T[0])
    c.hline(22, 24, 5, T[0])

    c.px(8, 6, T[0])
    c.hline(9, 10, 6, T[6])
    c.px(11, 6, T[5])
    c.px(12, 6, T[0])
    c.px(21, 6, T[0])
    c.hline(22, 24, 6, T[4])
    c.px(25, 6, T[0])

    c.px(8, 7, T[0])
    c.hline(9, 11, 7, T[5])
    c.hline(12, 20, 7, T[0])  # middle neck scoop rim
    c.hline(21, 24, 7, T[3])
    c.px(25, 7, T[0])

    c.px(8, 8, T[0])
    c.hline(9, 16, 8, T[6])
    c.hline(17, 23, 8, T[4])
    c.px(24, 8, T[3])
    c.px(25, 8, T[0])

    for y in range(9, 16):
        c.px(8, y, T[0])
        c.hline(9, 15, y, T[5])
        c.px(16, y, CW[4])  # glimpse of middle plate ridge
        c.hline(17, 23, y, T[3])
        c.px(24, y, T[2])
        c.px(25, y, T[0])

    # 5. Foremost (1st) Blue-Steel Cuirass (Y=8..24, X=6..24, centered at X=15)
    # Shoulder peaks
    c.hline(7, 9, 8, T[0])
    c.hline(21, 23, 8, T[0])

    c.px(6, 9, T[0])
    c.hline(7, 8, 9, CW[4])
    c.px(9, 9, T[5])
    c.px(10, 9, T[0])
    c.px(20, 9, T[0])
    c.hline(21, 22, 9, T[5])
    c.px(23, 9, T[3])
    c.px(24, 9, T[0])

    c.px(6, 10, T[0])
    c.hline(7, 9, 10, T[5])
    c.px(10, 10, T[6])
    c.hline(11, 12, 10, T[0])
    c.hline(18, 19, 10, T[0])
    c.px(20, 10, T[4])
    c.hline(21, 23, 10, T[3])
    c.px(24, 10, T[0])

    # Gorget collar & brass shoulder strap rivets
    c.px(6, 11, T[0])
    c.px(7, 11, T[6])
    c.px(8, 11, Y[4])
    c.hline(9, 10, 11, T[5])
    c.hline(11, 12, 11, T[6])
    c.hline(13, 17, 11, T[0])
    c.hline(18, 19, 11, T[4])
    c.hline(20, 21, 11, T[3])
    c.px(22, 11, Y[3])
    c.px(23, 11, T[2])
    c.px(24, 11, T[0])

    # Rolled collar bevel & start of bright central ridge (X=15)
    c.px(7, 12, T[0])
    c.px(8, 12, T[6])
    c.hline(9, 12, 12, T[5])
    c.hline(13, 14, 12, CW[4])
    c.px(15, 12, CW[5])
    c.hline(16, 17, 12, T[4])
    c.hline(18, 21, 12, T[3])
    c.px(22, 12, T[4])
    c.px(23, 12, T[0])

    # Armhole cutouts (Y=13..15, X=7..23)
    for y in range(13, 16):
        c.px(7, y, T[0])
        c.px(8, y, T[6])  # rolled left armhole rim
        for x in range(9, 15):
            if 10 <= x <= 13 and y <= 14:
                c.px(x, y, T[6])
            elif x == 14:
                c.px(x, y, T[6])
            else:
                c.px(x, y, T[5])
        c.px(15, y, CW[5])  # bright central ridge
        c.px(16, y, T[2])   # sharp shadow drop
        c.hline(17, 19, y, T[3] if y == 13 else T[2])
        c.hline(20, 21, y, T[1])
        c.px(22, y, T[3])   # rolled right armhole rim
        c.px(23, y, T[0])

    # Broad domed chest (Y=16..20, X=6..24 tapering to 7..23)
    for y in range(16, 21):
        xl = 6 if y < 20 else 7
        xr = 24 if y < 20 else 23
        c.px(xl, y, T[0])
        c.px(xl + 1, y, T[5])
        for x in range(xl + 2, 15):
            if x == 14:
                c.px(x, y, T[6] if y < 19 else T[5])
            else:
                c.px(x, y, T[5] if y < 18 else T[4])
        c.px(15, y, CW[5] if y < 20 else CW[4])  # bright central ridge
        c.px(16, y, T[2] if y < 19 else T[1])
        for x in range(17, xr - 1):
            c.px(x, y, T[2] if x < 19 and y < 18 else T[1])
        c.px(xr - 1, y, T[3] if y < 19 else T[2])  # reflected rim light
        c.px(xr, y, T[0])

    # Peascod pointed waist & flanged lower rim (Y=21..24)
    waist_spans = [
        (21, 8, 22),
        (22, 9, 21),
        (23, 11, 19),
    ]
    for y, xl, xr in waist_spans:
        c.px(xl, y, T[0])
        for x in range(xl + 1, 15):
            c.px(x, y, T[5] if y == 23 or x == 14 else T[4])
        c.px(15, y, CW[4] if y < 23 else T[6])
        c.px(16, y, T[1] if y < 23 else T[2])
        for x in range(17, xr):
            c.px(x, y, T[2] if y == 23 else T[1])
        c.px(xr, y, T[0])
    c.hline(12, 18, 24, T[0])

    # 6. Front of low oak cradle (notched center so full central ridge stays visible)
    # Left corner post & skid foot
    c.hline(3, 8, 20, W[0])
    c.px(3, 21, W[0])
    c.hline(4, 7, 21, W[6])
    c.px(8, 21, W[0])
    c.px(3, 22, W[0])
    c.hline(4, 7, 22, W[5])
    c.px(8, 22, W[0])
    for y in range(23, 28):
        c.px(3, y, W[0])
        c.hline(4, 5, y, W[4])
        c.hline(6, 7, y, W[3])
        if y == 23:
            c.px(8, y, W[0])
    c.px(5, 24, W[6])  # oak joinery peg
    c.hline(3, 9, 28, W[0])

    # Right corner post & skid foot
    c.hline(23, 28, 20, W[0])
    c.px(23, 21, W[0])
    c.hline(24, 27, 21, W[5])
    c.px(28, 21, W[0])
    c.px(23, 22, W[0])
    c.hline(24, 27, 22, W[4])
    c.px(28, 22, W[0])
    for y in range(23, 28):
        if y == 23:
            c.px(23, y, W[0])
        c.hline(24, 25, y, W[3])
        c.hline(26, 27, y, W[2])
        c.px(28, y, W[0])
    c.px(26, 24, W[5])  # oak joinery peg
    c.hline(22, 28, 28, W[0])

    # Low front oak crossbar spanning between corner posts (Y=24..27)
    c.hline(8, 12, 24, W[0])
    c.hline(18, 23, 24, W[0])
    c.hline(8, 15, 25, W[5])
    c.hline(16, 23, 25, W[4])
    c.hline(8, 15, 26, W[3])
    c.hline(16, 23, 26, W[2])
    c.hline(10, 12, 26, W[4])
    c.hline(8, 9, 27, W[2])
    c.hline(10, 21, 27, W[0])
    c.hline(22, 23, 27, W[1])

    return c.img


def draw_copper_cowbells() -> Image.Image:
    c = PixelCanvas(32, 32)
    O = PALETTE["orange"]
    S = PALETTE["steel"]
    INK = PALETTE["ink"]
    PAV = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under the cluster of 3 cowbells
    c.hline(3, 15, 21, PAV[0])
    c.hline(2, 29, 22, PAV[0])
    c.hline(4, 14, 22, INK[0])
    c.hline(3, 30, 23, PAV[0])
    c.hline(5, 28, 23, INK[0])
    c.hline(18, 29, 24, PAV[0])
    c.hline(20, 27, 24, INK[0])
    c.hline(19, 26, 25, PAV[0])
    c.hline(6, 22, 27, PAV[0])
    c.hline(6, 21, 28, PAV[0])
    c.hline(7, 19, 28, INK[0])
    c.hline(6, 19, 29, PAV[0])
    c.hline(8, 17, 29, INK[0])
    c.hline(8, 17, 30, PAV[0])

    # 2. Bell 1 (Back-left upright, standing on flared square mouth, rotated slightly left)
    # Strap handle loop
    c.hline(7, 10, 2, O[0])
    c.px(6, 3, O[0])
    c.hline(7, 8, 3, O[5])
    c.hline(9, 10, 3, O[4])
    c.px(11, 3, O[0])
    c.px(6, 4, O[0])
    c.px(7, 4, O[4])
    c.hline(8, 9, 4, O[0])
    c.px(10, 4, O[2])
    c.px(11, 4, O[0])

    # 3/4 Top crown plane
    c.hline(5, 12, 5, O[0])
    c.px(4, 6, O[0])
    c.hline(5, 8, 6, O[5])
    c.hline(9, 11, 6, O[4])
    c.px(12, 6, O[3])
    c.px(13, 6, O[0])

    c.px(4, 7, O[0])
    c.hline(5, 7, 7, O[5])
    c.hline(8, 10, 7, O[4])
    c.hline(11, 12, 7, O[3])
    c.px(13, 7, O[0])

    c.px(4, 8, O[0])
    c.hline(5, 9, 8, O[4])
    c.px(10, 8, O[5])
    c.hline(11, 12, 8, O[2])
    c.px(13, 8, O[0])

    # Folded copper body (Y=9..18)
    for y in range(9, 19):
        xl = 4 if y < 14 else 3
        xr = 13 if y < 14 else 14
        c.px(xl, y, O[0])
        for x in range(xl + 1, 10):
            if x <= xl + 2:
                c.px(x, y, O[5] if y < 15 else O[4])
            else:
                c.px(x, y, O[4] if y < 13 else O[3])
        c.px(10, y, O[4] if y < 15 else O[3])  # front-right corner fold
        for x in range(11, xr):
            c.px(x, y, O[2] if y < 14 else O[1])
        c.px(xr, y, O[0])
    # Hammered texture & side seam rivets on Bell 1
    c.px(7, 11, O[2])
    c.px(8, 15, O[2])
    c.px(5, 16, O[5])
    c.px(12, 11, O[3])
    c.px(13, 15, O[3])

    # Flared square mouth on ground (Y=19..22)
    c.px(2, 19, O[0])
    c.hline(3, 5, 19, O[5])
    c.hline(6, 10, 19, O[4])
    c.hline(11, 13, 19, O[2])
    c.px(14, 19, O[1])
    c.px(15, 19, O[0])

    c.px(2, 20, O[0])
    c.hline(3, 6, 20, O[4])
    c.hline(7, 10, 20, O[3])
    c.hline(11, 12, 20, O[1])
    c.hline(13, 14, 20, O[0])

    c.px(2, 21, O[0])
    c.hline(3, 6, 21, O[3])
    c.hline(7, 10, 21, O[2])
    c.hline(11, 12, 21, O[0])
    c.hline(3, 11, 22, O[0])

    # 3. Bell 2 (Back-right upright, standing on flared square mouth, rotated right)
    # Strap handle loop
    c.hline(22, 25, 3, O[0])
    c.px(21, 4, O[0])
    c.hline(22, 23, 4, O[5])
    c.hline(24, 25, 4, O[3])
    c.px(26, 4, O[0])
    c.px(21, 5, O[0])
    c.px(22, 5, O[4])
    c.hline(23, 24, 5, O[0])
    c.px(25, 5, O[2])
    c.px(26, 5, O[0])

    # 3/4 Top crown plane
    c.hline(20, 27, 6, O[0])
    c.px(19, 7, O[0])
    c.hline(20, 23, 7, O[5])
    c.hline(24, 26, 7, O[4])
    c.px(27, 7, O[3])
    c.px(28, 7, O[0])

    c.px(19, 8, O[0])
    c.hline(20, 22, 8, O[5])
    c.hline(23, 25, 8, O[4])
    c.hline(26, 27, 8, O[3])
    c.px(28, 8, O[0])

    c.px(18, 9, O[0])
    c.hline(19, 21, 9, O[5])
    c.hline(22, 26, 9, O[3])
    c.px(27, 9, O[2])
    c.px(28, 9, O[0])

    # Folded copper body (Y=10..19, narrow lit left face + wide shaded front-right face)
    for y in range(10, 20):
        xl = 18 if y < 15 else 17
        xr = 28 if y < 15 else 29
        c.px(xl, y, O[0])
        for x in range(xl + 1, 21):
            c.px(x, y, O[5] if x == xl + 1 else O[4])
        c.px(21, y, O[5] if y < 15 else O[4])  # bright corner crease
        for x in range(22, xr):
            if x <= 24:
                c.px(x, y, O[3])
            elif x <= 26:
                c.px(x, y, O[2])
            else:
                c.px(x, y, O[1])
        c.px(xr, y, O[0])
    # Hammered texture & left seam rivets on Bell 2
    c.px(19, 13, O[3])
    c.px(18, 17, O[3])
    c.px(24, 13, O[4])
    c.px(26, 16, O[1])
    c.px(23, 18, O[2])

    # Flared square mouth on ground (Y=20..24)
    c.px(16, 20, O[0])
    c.hline(17, 20, 20, O[5])
    c.px(21, 20, O[4])
    c.hline(22, 25, 20, O[3])
    c.hline(26, 28, 20, O[2])
    c.px(29, 20, O[1])
    c.px(30, 20, O[0])

    c.hline(16, 17, 21, O[0])
    c.hline(18, 20, 21, O[5])
    c.px(21, 21, O[4])
    c.hline(22, 25, 21, O[3])
    c.hline(26, 28, 21, O[1])
    c.hline(29, 30, 21, O[0])

    c.hline(18, 19, 22, O[0])
    c.hline(20, 21, 22, O[4])
    c.hline(22, 26, 22, O[2])
    c.hline(27, 28, 22, O[0])

    c.hline(19, 20, 23, O[0])
    c.hline(21, 24, 23, O[2])
    c.hline(25, 26, 23, O[0])
    c.hline(20, 24, 24, O[0])

    # 4. Bell 3 (Foreground center, tipped forward to show dark hollow mouth & dark clapper)
    # Back-right strap handle loop
    c.hline(20, 22, 14, O[0])
    c.px(19, 15, O[0])
    c.hline(20, 22, 15, O[5])
    c.px(23, 15, O[0])
    c.px(20, 16, O[4])
    c.hline(21, 22, 16, O[0])
    c.px(23, 16, O[3])
    c.px(24, 16, O[0])
    c.px(21, 17, O[0])
    c.hline(22, 23, 17, O[2])
    c.px(24, 17, O[0])
    c.hline(21, 23, 18, O[0])

    # Broad 3/4 upper body & right folded side of tipped bell
    c.hline(13, 19, 14, O[0])

    c.hline(11, 12, 15, O[0])
    c.hline(13, 17, 15, O[5])
    c.hline(18, 19, 15, O[4])
    c.px(20, 15, O[0])

    c.px(10, 16, O[0])
    c.hline(11, 16, 16, O[5])
    c.hline(17, 19, 16, O[4])
    c.px(20, 16, O[3])
    c.px(21, 16, O[0])

    c.px(9, 17, O[0])
    c.hline(10, 15, 17, O[5])
    c.hline(16, 18, 17, O[4])
    c.hline(19, 20, 17, O[3])
    c.px(21, 17, O[0])

    c.hline(7, 8, 18, O[0])
    c.hline(9, 16, 18, O[4])
    c.hline(17, 18, 18, O[3])
    c.hline(19, 21, 18, O[2])
    c.px(22, 18, O[0])

    # Right side wall tapering down to lower mouth corner
    right_wall = [
        (19, [O[3], O[3], O[2], O[2], O[0]]),
        (20, [O[3], O[2], O[2], O[1], O[0]]),
        (21, [O[2], O[3], O[1], O[1], O[0]]),
        (22, [O[2], O[2], O[1], O[0]]),
        (23, [O[2], O[3], O[0]]),
        (24, [O[1], O[0]]),
        (25, [O[0]]),
    ]
    for y, cols in right_wall:
        for idx, col_hex in enumerate(cols):
            c.px(18 + idx, y, col_hex)

    # Open flared square mouth facing forward-left (X=6..18, Y=19..29)
    c.px(7, 19, O[0])
    c.hline(8, 14, 19, O[5])
    c.hline(15, 16, 19, O[4])
    c.px(17, 19, O[3])

    c.px(6, 20, O[0])
    c.hline(7, 8, 20, O[5])
    c.hline(9, 15, 20, O[0])  # upper inner lip shadow overhang
    c.hline(16, 17, 20, O[3])
    c.px(18, 20, O[0])

    for y in range(21, 27):
        # Left flared rim
        c.px(6, y, O[0])
        c.px(7, y, O[5] if y < 25 else O[4])
        c.px(8, y, O[3])
        # Deep hollow interior cavity
        for x in range(9, 16):
            if y < 25 and x < 15:
                c.px(x, y, INK[0])
            elif y == 26 and x >= 13:
                c.px(x, y, O[1])
            else:
                c.px(x, y, O[0])
        # Right flared rim
        c.px(16, y, O[2])
        c.px(17, y, O[3])
        c.px(18, y, O[0])

    # Lower horizontal flared copper lip resting on ground
    c.px(6, 27, O[0])
    c.hline(7, 16, 27, O[4])
    c.px(17, 27, O[2])
    c.px(18, 27, O[0])

    c.px(6, 28, O[0])
    c.hline(7, 13, 28, O[4])
    c.hline(14, 17, 28, O[3])
    c.px(18, 28, O[0])

    c.hline(7, 17, 29, O[0])

    # Dark iron clapper emerging from cavity onto the bright lower copper lip
    c.px(14, 22, S[1])
    c.px(15, 22, S[0])
    c.px(13, 23, S[2])
    c.px(14, 23, S[1])

    c.hline(10, 12, 24, S[0])
    c.px(12, 24, S[2])

    c.px(9, 25, S[0])
    c.px(10, 25, S[4])  # metallic glint on dark clapper bulb
    c.px(11, 25, S[2])
    c.px(12, 25, S[1])
    c.px(13, 25, S[0])

    c.px(9, 26, S[0])
    c.hline(10, 11, 26, S[2])
    c.px(12, 26, S[1])
    c.px(13, 26, S[0])

    c.px(9, 27, S[0])
    c.px(10, 27, S[2])
    c.hline(11, 12, 27, S[1])
    c.px(13, 27, S[0])

    c.hline(10, 12, 28, S[0])

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bellows-cart", (48, 32), draw_bellows_cart()),
        ("fa-steel-cuirass-stack", (32, 32), draw_steel_cuirass_stack()),
        ("fa-copper-cowbells", (32, 32), draw_copper_cowbells()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()