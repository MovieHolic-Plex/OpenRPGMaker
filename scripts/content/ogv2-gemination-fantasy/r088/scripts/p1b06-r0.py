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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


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
        self.px = self.img.load()

    def set_px(self, x: int, y: int, color_hex: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(color_hex)

    def set_px_if_empty(self, x: int, y: int, color_hex: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if self.px[x, y][3] == 0:
                self.px[x, y] = hex_to_rgba(color_hex)

    def hline(self, x1: int, x2: int, y: int, color_hex: str) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, color_hex)

    def vline(self, x: int, y1: int, y2: int, color_hex: str) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, color_hex)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color_hex: str) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=hex_to_rgba(color_hex))


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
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
            raise ValueError(
                f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
            )


def build_willow_lap_desk() -> Image.Image:
    c = PixelCanvas(32, 32)
    w = PALETTE["cedar"]
    cr = PALETTE["cream"]
    gr = PALETTE["green"]
    sh_dark = PALETTE["ink"][0]
    sh_soft = PALETTE["pavement"][0]

    # 1. Ground contact shadows under the two resting bent-willow floor loops
    c.hline(2, 10, 28, sh_soft)
    c.hline(3, 9, 28, sh_dark)
    c.hline(4, 8, 29, sh_soft)
    c.hline(5, 7, 29, sh_dark)

    c.hline(21, 29, 28, sh_soft)
    c.hline(22, 28, 28, sh_dark)
    c.hline(23, 27, 29, sh_soft)
    c.hline(24, 26, 29, sh_dark)

    # 2. Recessed arched willow under-apron spanning between the two side loops
    c.hline(9, 22, 20, w[2])
    c.hline(14, 22, 20, w[1])
    c.hline(9, 11, 21, w[1])
    c.hline(20, 22, 21, w[1])
    c.hline(12, 19, 21, w[0])
    c.hline(9, 11, 22, w[0])
    c.hline(20, 22, 22, w[0])

    # 3. Left thick bent-willow loop (with open hollow loop window at x=5..6, y=20..24)
    c.hline(5, 7, 4, w[0])
    c.set_px(4, 5, w[0])
    c.set_px(5, 5, w[6])
    c.set_px(6, 5, w[5])
    c.set_px(7, 5, w[0])

    c.set_px(3, 6, w[0])
    c.set_px(4, 6, w[6])
    c.set_px(5, 6, w[5])
    c.set_px(6, 6, w[0])

    for y in (7, 8, 9):
        c.set_px(2, y, w[0])
        c.set_px(3, y, w[6])
        c.set_px(4, y, w[4])

    for y in range(10, 23):
        c.set_px(1, y, w[0])
        c.set_px(2, y, w[6] if y < 15 else w[5])
        c.set_px(3, y, w[5] if y < 15 else w[4])
        c.set_px(4, y, w[0])

    # Inner return post of left loop rising from floor runner to desk underside
    for y in range(20, 25):
        c.set_px(7, y, w[0])
        c.set_px(8, y, w[3] if y < 23 else w[2])
        c.set_px(9, y, w[0])

    # Bottom curve of left loop resting on floor
    c.set_px(2, 23, w[0])
    c.set_px(3, 23, w[5])
    c.set_px(4, 23, w[4])
    c.set_px(5, 23, w[0])

    c.set_px(2, 24, w[0])
    c.set_px(3, 24, w[4])
    c.set_px(4, 24, w[3])
    c.set_px(5, 24, w[0])

    c.set_px(2, 25, w[0])
    c.set_px(3, 25, w[4])
    c.set_px(4, 25, w[4])
    c.hline(5, 6, 25, w[0])
    c.set_px(7, 25, w[3])
    c.set_px(8, 25, w[2])
    c.set_px(9, 25, w[0])

    c.set_px(2, 26, w[0])
    c.set_px(3, 26, w[4])
    c.set_px(4, 26, w[4])
    c.set_px(5, 26, w[3])
    c.set_px(6, 26, w[3])
    c.set_px(7, 26, w[2])
    c.set_px(8, 26, w[2])
    c.set_px(9, 26, w[0])

    c.set_px(3, 27, w[0])
    c.set_px(4, 27, w[3])
    c.set_px(5, 27, w[2])
    c.set_px(6, 27, w[2])
    c.set_px(7, 27, w[1])
    c.set_px(8, 27, w[0])

    c.hline(4, 7, 28, w[0])

    # 4. Right thick bent-willow loop (mirrored, shaded darker on right/bottom)
    c.hline(24, 26, 4, w[0])
    c.set_px(24, 5, w[0])
    c.set_px(25, 5, w[5])
    c.set_px(26, 5, w[4])
    c.set_px(27, 5, w[0])

    c.set_px(25, 6, w[0])
    c.set_px(26, 6, w[5])
    c.set_px(27, 6, w[3])
    c.set_px(28, 6, w[0])

    for y in (7, 8, 9):
        c.set_px(27, y, w[4])
        c.set_px(28, y, w[3])
        c.set_px(29, y, w[0])

    for y in range(10, 23):
        c.set_px(27, y, w[0])
        c.set_px(28, y, w[4] if y < 16 else w[3])
        c.set_px(29, y, w[3] if y < 16 else w[2])
        c.set_px(30, y, w[0])

    # Inner return post of right loop
    for y in range(20, 25):
        c.set_px(22, y, w[0])
        c.set_px(23, y, w[2] if y < 23 else w[1])
        c.set_px(24, y, w[0])

    # Bottom curve of right loop resting on floor
    c.set_px(26, 23, w[0])
    c.set_px(27, 23, w[3])
    c.set_px(28, 23, w[2])
    c.set_px(29, 23, w[0])

    c.set_px(26, 24, w[0])
    c.set_px(27, 24, w[3])
    c.set_px(28, 24, w[2])
    c.set_px(29, 24, w[0])

    c.set_px(22, 25, w[0])
    c.set_px(23, 25, w[2])
    c.set_px(24, 25, w[2])
    c.hline(25, 26, 25, w[0])
    c.set_px(27, 25, w[3])
    c.set_px(28, 25, w[2])
    c.set_px(29, 25, w[0])

    c.set_px(22, 26, w[0])
    c.set_px(23, 26, w[3])
    c.set_px(24, 26, w[2])
    c.set_px(25, 26, w[2])
    c.set_px(26, 26, w[2])
    c.set_px(27, 26, w[2])
    c.set_px(28, 26, w[1])
    c.set_px(29, 26, w[0])

    c.set_px(23, 27, w[0])
    c.set_px(24, 27, w[2])
    c.set_px(25, 27, w[2])
    c.set_px(26, 27, w[1])
    c.set_px(27, 27, w[1])
    c.set_px(28, 27, w[0])

    c.hline(24, 27, 28, w[0])

    # 5. Sloped cream writing board spanning the two bent-willow loops (y=4..14)
    c.hline(6, 25, 4, cr[0])
    c.set_px(5, 5, cr[0])
    c.set_px(26, 5, cr[0])
    for y in range(6, 15):
        c.set_px(4, y, cr[0])
        c.set_px(27, y, cr[0])

    for y in range(5, 15):
        x_start = 6 if y == 5 else 5
        x_end = 25 if y == 5 else 26
        for x in range(x_start, x_end + 1):
            diag = (x - 5) + (y - 5) * 2
            if diag < 10:
                col = cr[6]
            elif diag < 22:
                col = cr[5]
            elif diag < 32:
                col = cr[4]
            else:
                col = cr[3]
            if y == 14:
                col = cr[2] if x > 14 else cr[3]
            c.set_px(x, y, col)

    # Subtle inlaid elven writing frame on the cream board
    c.hline(7, 24, 7, cr[4])
    c.hline(7, 15, 7, cr[5])
    c.hline(7, 24, 12, cr[3])
    c.vline(7, 7, 12, cr[4])
    c.vline(24, 7, 12, cr[3])
    c.set_px(8, 8, cr[6])
    c.set_px(23, 8, cr[4])
    c.set_px(8, 11, cr[4])
    c.set_px(23, 11, cr[2])

    # 6. Shallow green book ledge along the lower edge (y=15..19, x=3..28)
    c.hline(4, 27, 15, gr[0])

    # Bright raised top rim of the shallow book ledge
    c.set_px(3, 16, gr[0])
    c.hline(4, 13, 16, gr[5])
    c.hline(14, 22, 16, gr[4])
    c.hline(23, 27, 16, gr[3])
    c.set_px(28, 16, gr[0])

    # Front vertical face of the green book ledge (2px high + bottom outline)
    c.set_px(3, 17, gr[0])
    c.hline(4, 14, 17, gr[3])
    c.hline(15, 23, 17, gr[2])
    c.hline(24, 27, 17, gr[1])
    c.set_px(28, 17, gr[0])
    # Delicate elven carved dot accents along ledge front
    for ax, acol in ((7, gr[4]), (11, gr[4]), (15, gr[3]), (20, gr[3]), (24, gr[2])):
        c.set_px(ax, 17, acol)

    c.set_px(3, 18, gr[0])
    c.hline(4, 11, 18, gr[2])
    c.hline(12, 27, 18, gr[1])
    c.set_px(28, 18, gr[0])

    c.hline(4, 27, 19, gr[0])

    return c.img


def build_pearwood_lyre_case() -> Image.Image:
    c = PixelCanvas(32, 32)
    pw = PALETTE["floorwood"]
    gr = PALETTE["green"]
    au = PALETTE["yellow"]
    cr = PALETTE["cream"]
    sh_dark = PALETTE["ink"][0]
    sh_soft = PALETTE["pavement"][0]

    # 1. Green-lined pearwood lid tipped backward in a matching deep U contour (x=3..27, y=2..15)
    lid_top = {
        3: 6, 4: 4, 5: 3, 6: 2, 7: 2, 8: 2, 9: 3, 10: 3,
        11: 4, 12: 5, 13: 6, 14: 6, 15: 6, 16: 6, 17: 6,
        18: 5, 19: 4, 20: 3, 21: 3, 22: 2, 23: 2, 24: 2,
        25: 3, 26: 4, 27: 6,
    }
    for x, yt in lid_top.items():
        for y in range(yt, 16):
            if x in (3, 27) or y == yt:
                c.set_px(x, y, pw[0])
            elif x in (4, 26) or y == yt + 1:
                if x < 12:
                    c.set_px(x, y, pw[5] if y == yt + 1 else pw[4])
                elif x < 20:
                    c.set_px(x, y, pw[4])
                else:
                    c.set_px(x, y, pw[3] if y == yt + 1 else pw[2])
            elif y == yt + 2 or x in (5, 25):
                c.set_px(x, y, gr[0] if y == yt + 2 and x > 18 else gr[2])
            else:
                # Lush green velvet lid interior
                if y <= yt + 4 and x < 12:
                    col = gr[4]
                elif y <= 10 and x < 21:
                    col = gr[3]
                elif y <= 13:
                    col = gr[2]
                else:
                    col = gr[1]
                c.set_px(x, y, col)

    # Smooth inner outline corners on the lid's U-contour
    for x in (4, 26):
        c.set_px(x, lid_top[x] + 1, pw[4] if x == 4 else pw[2])
    c.set_px(5, 5, gr[4])
    c.set_px(6, 4, gr[4])
    c.set_px(7, 4, gr[5])
    c.set_px(22, 4, gr[3])
    c.set_px(23, 4, gr[3])

    # 2. Flat open pearwood base lying in a deep U shape (x=2..28, y=14..29)
    base_top_y = {
        2: 16, 3: 15, 4: 14, 5: 14, 6: 14, 7: 14, 8: 14, 9: 14, 10: 15,
        11: 16, 12: 17, 13: 18, 14: 18, 15: 18, 16: 18, 17: 18, 18: 17, 19: 16,
        20: 15, 21: 14, 22: 14, 23: 14, 24: 14, 25: 14, 26: 14, 27: 15, 28: 16,
    }
    base_front_top_y = {
        2: 21, 3: 22, 4: 23, 5: 24, 6: 24, 7: 25, 8: 25, 9: 25, 10: 25,
        11: 25, 12: 25, 13: 25, 14: 25, 15: 25, 16: 25, 17: 25, 18: 25, 19: 25,
        20: 25, 21: 25, 22: 25, 23: 25, 24: 24, 25: 24, 26: 23, 27: 22, 28: 21,
    }

    # Contact shadow underneath flat U-shaped base
    for x, yf in base_front_top_y.items():
        yb = yf + 4
        c.set_px(x, yb + 1, sh_dark if 6 <= x <= 24 else sh_soft)
    c.set_px(4, 28, sh_soft)
    c.set_px(26, 28, sh_soft)

    # Top plane of flat U-shaped pearwood base (pearwood flat rim + green velvet U-well)
    for x in range(2, 29):
        yt = base_top_y[x]
        yf = base_front_top_y[x]
        for y in range(yt, yf + 1):
            if x in (2, 28) or y == yt:
                c.set_px(x, y, pw[0])
            elif x in (3, 4, 26, 27) or y == yt + 1 or y >= yf - 1:
                if y == yf:
                    # Front bevel separating horizontal lip from vertical front wall
                    c.set_px(x, y, pw[5] if x < 12 else (pw[4] if x < 21 else pw[3]))
                else:
                    c.set_px(x, y, pw[5] if x < 10 else (pw[4] if x < 20 else pw[3]))
            else:
                # Deep U-shaped green-lined interior well
                if y == yt + 2 or x == 5:
                    c.set_px(x, y, gr[0])
                elif x < 11 and y < 22:
                    c.set_px(x, y, gr[3])
                elif x > 20 and y < 22:
                    c.set_px(x, y, gr[2])
                else:
                    c.set_px(x, y, gr[1])

    # Vertical front pearwood wall showing depth and wood grain (3px face + bottom outline)
    for x in range(2, 29):
        yf = base_front_top_y[x]
        for dy in range(1, 4):
            y = yf + dy
            if x in (2, 28):
                c.set_px(x, y, pw[0])
            else:
                if x < 9:
                    col = pw[4] if dy == 1 else pw[3]
                elif x < 18:
                    col = pw[3] if dy < 3 else pw[2]
                elif x < 24:
                    col = pw[2] if dy < 3 else pw[1]
                else:
                    col = pw[1]
                c.set_px(x, y, col)
        c.set_px(x, yf + 4, pw[0])

    # Subtle wood grain streaks on front pearwood wall
    c.hline(7, 10, 27, pw[4])
    c.hline(18, 21, 27, pw[1])

    # Small gold clasp centered on front of pearwood case
    c.rect(13, 26, 17, 28, au[0])
    c.set_px(14, 26, au[5])
    c.set_px(15, 26, au[4])
    c.set_px(16, 26, au[3])
    c.set_px(14, 27, au[4])
    c.set_px(15, 27, au[3])
    c.set_px(16, 27, au[2])

    # 3. Gold lyre with two thick curling arms resting in the open case in front of the green lid
    # Deep velvet shadow cushion immediately under soundbox
    c.hline(10, 20, 23, gr[0])

    # Golden crossbar (yoke) connecting the upper arms (y=10..12, x=10..20)
    c.hline(10, 20, 10, au[0])
    c.hline(10, 14, 11, au[5])
    c.hline(15, 18, 11, au[4])
    c.hline(19, 20, 11, au[3])
    c.hline(10, 20, 12, au[0])

    # Three crisp vertical strings against the dark green lining behind
    for y in range(13, 19):
        c.set_px(12, y, gr[1])
        c.set_px(14, y, gr[1])
        c.set_px(16, y, gr[1])
        c.set_px(18, y, gr[1])
        c.set_px(13, y, cr[5] if y < 17 else cr[4])
        c.set_px(15, y, cr[5] if y < 17 else cr[4])
        c.set_px(17, y, cr[4] if y < 17 else cr[3])

    # Left thick curling arm & volute scroll (x=5..11, y=8..19)
    c.hline(6, 9, 8, au[0])
    c.set_px(5, 9, au[0])
    c.set_px(6, 9, au[5])
    c.set_px(7, 9, au[5])
    c.set_px(8, 9, au[4])
    c.set_px(9, 9, au[4])
    c.set_px(10, 9, au[0])

    c.set_px(5, 10, au[0])
    c.set_px(6, 10, au[5])
    c.set_px(7, 10, au[0])  # Spiral eye
    c.set_px(8, 10, au[5])
    c.set_px(9, 10, au[4])
    c.set_px(10, 10, au[0])

    c.set_px(5, 11, au[0])
    c.set_px(6, 11, au[4])
    c.set_px(7, 11, au[3])
    c.set_px(8, 11, au[0])
    c.set_px(9, 11, au[5])
    c.set_px(10, 11, au[4])

    c.hline(6, 7, 12, au[0])
    c.set_px(8, 12, au[5])
    c.set_px(9, 12, au[4])
    c.set_px(10, 12, au[3])
    c.set_px(11, 12, au[0])

    for y in (13, 14, 15, 16):
        c.set_px(7, y, au[0])
        c.set_px(8, y, au[5] if y < 15 else au[4])
        c.set_px(9, y, au[4] if y < 16 else au[3])
        c.set_px(10, y, au[0])

    for y in (17, 18):
        c.set_px(8, y, au[0])
        c.set_px(9, y, au[4])
        c.set_px(10, y, au[3])
        c.set_px(11, y, au[0])

    # Right thick curling arm & volute scroll (x=19..25, y=8..19)
    c.hline(21, 24, 8, au[0])
    c.set_px(20, 9, au[0])
    c.set_px(21, 9, au[4])
    c.set_px(22, 9, au[4])
    c.set_px(23, 9, au[5])
    c.set_px(24, 9, au[3])
    c.set_px(25, 9, au[0])

    c.set_px(20, 10, au[0])
    c.set_px(21, 10, au[4])
    c.set_px(22, 10, au[3])
    c.set_px(23, 10, au[0])  # Spiral eye
    c.set_px(24, 10, au[3])
    c.set_px(25, 10, au[0])

    c.set_px(20, 11, au[3])
    c.set_px(21, 11, au[4])
    c.set_px(22, 11, au[0])
    c.set_px(23, 11, au[3])
    c.set_px(24, 11, au[2])
    c.set_px(25, 11, au[0])

    c.set_px(19, 12, au[0])
    c.set_px(20, 12, au[3])
    c.set_px(21, 12, au[4])
    c.set_px(22, 12, au[3])
    c.hline(23, 24, 12, au[0])

    for y in (13, 14, 15, 16):
        c.set_px(20, y, au[0])
        c.set_px(21, y, au[4] if y < 15 else au[3])
        c.set_px(22, y, au[3] if y < 15 else au[2])
        c.set_px(23, y, au[0])

    for y in (17, 18):
        c.set_px(19, y, au[0])
        c.set_px(20, y, au[3])
        c.set_px(21, y, au[2])
        c.set_px(22, y, au[0])

    # Golden rounded soundbox body at base of lyre (x=9..21, y=19..22)
    c.set_px(9, 19, au[0])
    c.set_px(10, 19, au[5])
    c.set_px(11, 19, au[4])
    c.hline(12, 18, 19, au[0])
    c.set_px(19, 19, au[3])
    c.set_px(20, 19, au[2])
    c.set_px(21, 19, au[0])

    c.set_px(9, 20, au[0])
    c.hline(10, 13, 20, au[5])
    c.hline(14, 17, 20, au[4])
    c.hline(18, 20, 20, au[3])
    c.set_px(21, 20, au[0])

    c.set_px(10, 21, au[0])
    c.hline(11, 12, 21, au[4])
    c.hline(13, 17, 21, au[1])  # Tailpiece / bridge detail
    c.hline(18, 19, 21, au[2])
    c.set_px(20, 21, au[0])

    c.set_px(11, 22, au[0])
    c.hline(12, 15, 22, au[3])
    c.hline(16, 18, 22, au[2])
    c.set_px(19, 22, au[0])

    c.hline(12, 18, 23, au[0])

    return c.img


def draw_inverted_bell_goblet(c: PixelCanvas, cx: int, ty: int) -> None:
    wh = PALETTE["white"]

    # Upturned circular goblet foot in 3/4 perspective (ty+0 .. ty+2)
    c.hline(cx - 2, cx + 2, ty, wh[0])

    c.set_px(cx - 3, ty + 1, wh[0])
    c.set_px(cx - 2, ty + 1, wh[6])
    c.set_px(cx - 1, ty + 1, wh[6])
    c.set_px(cx, ty + 1, wh[5])
    c.set_px(cx + 1, ty + 1, wh[4])
    c.set_px(cx + 2, ty + 1, wh[3])
    c.set_px(cx + 3, ty + 1, wh[0])

    c.set_px(cx - 2, ty + 2, wh[0])
    c.set_px(cx - 1, ty + 2, wh[3])
    c.set_px(cx, ty + 2, wh[2])
    c.set_px(cx + 1, ty + 2, wh[1])
    c.set_px(cx + 2, ty + 2, wh[0])

    # Short goblet stem (ty+3)
    c.set_px(cx - 1, ty + 3, wh[0])
    c.set_px(cx, ty + 3, wh[5])
    c.set_px(cx + 1, ty + 3, wh[0])

    # Rounded dome of the inverted white bell bowl (ty+4 .. ty+7)
    c.set_px(cx - 3, ty + 4, wh[0])
    c.set_px(cx - 2, ty + 4, wh[6])
    c.set_px(cx - 1, ty + 4, wh[6])
    c.set_px(cx, ty + 4, wh[5])
    c.set_px(cx + 1, ty + 4, wh[4])
    c.set_px(cx + 2, ty + 4, wh[3])
    c.set_px(cx + 3, ty + 4, wh[0])

    c.set_px(cx - 4, ty + 5, wh[0])
    c.set_px(cx - 3, ty + 5, wh[6])
    c.set_px(cx - 2, ty + 5, wh[6])
    c.set_px(cx - 1, ty + 5, wh[5])
    c.set_px(cx, ty + 5, wh[5])
    c.set_px(cx + 1, ty + 5, wh[4])
    c.set_px(cx + 2, ty + 5, wh[3])
    c.set_px(cx + 3, ty + 5, wh[2])
    c.set_px(cx + 4, ty + 5, wh[0])

    c.set_px(cx - 4, ty + 6, wh[0])
    c.set_px(cx - 3, ty + 6, wh[6])
    c.set_px(cx - 2, ty + 6, wh[5])
    c.set_px(cx - 1, ty + 6, wh[5])
    c.set_px(cx, ty + 6, wh[4])
    c.set_px(cx + 1, ty + 6, wh[4])
    c.set_px(cx + 2, ty + 6, wh[3])
    c.set_px(cx + 3, ty + 6, wh[2])
    c.set_px(cx + 4, ty + 6, wh[0])

    # Subtle vertical lily-bell fluting before the flared petal mouth
    c.set_px(cx - 4, ty + 7, wh[0])
    c.set_px(cx - 3, ty + 7, wh[5])
    c.set_px(cx - 2, ty + 7, wh[6])
    c.set_px(cx - 1, ty + 7, wh[4])
    c.set_px(cx, ty + 7, wh[5])
    c.set_px(cx + 1, ty + 7, wh[3])
    c.set_px(cx + 2, ty + 7, wh[4])
    c.set_px(cx + 3, ty + 7, wh[2])
    c.set_px(cx + 4, ty + 7, wh[0])

    # Flared scalloped bell-flower rim (ty+8 .. ty+10)
    c.set_px(cx - 5, ty + 8, wh[0])
    c.set_px(cx - 4, ty + 8, wh[6])
    c.set_px(cx - 3, ty + 8, wh[5])
    c.set_px(cx - 2, ty + 8, wh[4])
    c.set_px(cx - 1, ty + 8, wh[5])
    c.set_px(cx, ty + 8, wh[5])
    c.set_px(cx + 1, ty + 8, wh[4])
    c.set_px(cx + 2, ty + 8, wh[3])
    c.set_px(cx + 3, ty + 8, wh[3])
    c.set_px(cx + 4, ty + 8, wh[2])
    c.set_px(cx + 5, ty + 8, wh[0])

    c.set_px(cx - 5, ty + 9, wh[0])
    c.set_px(cx - 4, ty + 9, wh[5])
    c.set_px(cx - 3, ty + 9, wh[4])
    c.set_px(cx - 2, ty + 9, wh[0])
    c.set_px(cx - 1, ty + 9, wh[5])
    c.set_px(cx, ty + 9, wh[4])
    c.set_px(cx + 1, ty + 9, wh[3])
    c.set_px(cx + 2, ty + 9, wh[0])
    c.set_px(cx + 3, ty + 9, wh[3])
    c.set_px(cx + 4, ty + 9, wh[1])
    c.set_px(cx + 5, ty + 9, wh[0])

    c.hline(cx - 4, cx - 3, ty + 10, wh[0])
    c.hline(cx - 1, cx + 1, ty + 10, wh[0])
    c.hline(cx + 3, cx + 4, ty + 10, wh[0])


def build_lily_goblet_rack() -> Image.Image:
    c = PixelCanvas(32, 48)
    st = PALETTE["steel"]
    sh_dark = PALETTE["ink"][0]
    sh_soft = PALETTE["pavement"][0]

    # 1. Broad leaf-shaped silver foot in 3/4 top-down perspective (y=34..45, x=3..29)
    leaf_rows = {
        35: (9, 19),
        36: (6, 22),
        37: (4, 25),
        38: (3, 28),
        39: (3, 29),  # Pointed leaf apex on right
        40: (4, 26),
        41: (6, 23),
        42: (9, 19),
    }

    # Compute per-column top/bottom y bounds of the leaf top surface
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y, (xl, xr) in leaf_rows.items():
        for x in range(xl, xr + 1):
            col_top[x] = min(col_top.get(x, 99), y)
            col_bot[x] = max(col_bot.get(x, -1), y)

    # Soft floor contact shadow under leaf-shaped foot
    for x, yb in col_bot.items():
        thick = 1 if x >= 27 else 2
        y_outline = yb + thick + 1
        c.set_px(x, y_outline + 1, sh_dark if 6 <= x <= 24 else sh_soft)
    c.set_px(5, 45, sh_soft)
    c.set_px(26, 44, sh_soft)

    # Top outline, top surface, front bevel face, and bottom outline of silver leaf foot
    for x in sorted(col_top.keys()):
        yt = col_top[x]
        yb = col_bot[x]
        thick = 1 if x >= 27 else 2

        c.set_px(x, yt - 1, st[0])
        for y in range(yt, yb + 1):
            if x in (3, 29):
                c.set_px(x, y, st[5] if x == 3 else st[3])
            else:
                diag = (x - 3) + (y - 35) * 2
                if diag < 11:
                    col = st[6]
                elif diag < 21:
                    col = st[5]
                elif diag < 30:
                    col = st[4]
                else:
                    col = st[3]
                c.set_px(x, y, col)

        # Vertical front rim thickness of silver leaf foot
        for dy in range(1, thick + 1):
            fy = yb + dy
            if x < 10:
                fcol = st[4] if dy == 1 else st[3]
            elif x < 19:
                fcol = st[3] if dy == 1 else st[2]
            elif x < 25:
                fcol = st[2] if dy == 1 else st[1]
            else:
                fcol = st[1]
            c.set_px(x, fy, fcol)

        c.set_px(x, yb + thick + 1, st[0])

    # Left and right end outline caps of leaf foot
    for y in range(38, 42):
        c.set_px(2, y, st[0])
    c.set_px(30, 39, st[0])
    c.set_px(30, 40, st[0])

    # Engraved curved lily-of-the-valley leaf veins across the top plane
    for vx, vy in ((7, 38), (9, 38), (11, 38), (17, 38), (19, 38), (21, 38), (23, 39), (25, 39), (27, 39)):
        c.set_px(vx, vy, st[2])
        c.set_px(vx, vy - 1, st[6])
    for vx, vy in ((10, 36), (12, 36), (17, 36), (19, 36), (21, 37), (23, 37)):
        c.set_px(vx, vy, st[3])
    for vx, vy in ((10, 40), (12, 40), (17, 40), (19, 40), (21, 40)):
        c.set_px(vx, vy, st[3])

    # Sculpted silver stem socket collar on the leaf foot
    c.rect(13, 37, 16, 39, st[0])
    c.set_px(13, 38, st[5])
    c.set_px(14, 38, st[6])
    c.set_px(15, 38, st[4])
    c.set_px(16, 38, st[2])
    c.hline(14, 15, 39, st[3])

    # 2. Forked silver stand and three upturned J-pegs (2-pass crisp 4-neighbor outline + shaded silver core)
    silver_pixels: list[tuple[int, int, str]] = []

    # Central rising trunk (x=14..15, y=21..37)
    for y in range(21, 38):
        silver_pixels.append((14, y, st[6]))
        silver_pixels.append((15, y, st[4] if y < 32 else st[3]))

    # Fork 3 (lower-left branch arching out and hooking UPWARD into Goblet 3 at cx=6, bottom y=27)
    branch_left = [
        (13, 28, st[5]), (12, 29, st[5]), (11, 30, st[5]), (10, 30, st[4]),
        (9, 31, st[5]), (8, 31, st[5]), (7, 31, st[6]), (6, 31, st[6]),
        (6, 30, st[6]), (6, 29, st[6]), (6, 28, st[5]),
    ]
    silver_pixels.extend(branch_left)

    # Fork 2 (middle-right branch arching out and hooking UPWARD into Goblet 2 at cx=25, bottom y=20)
    branch_right = [
        (16, 22, st[5]), (17, 22, st[5]), (18, 23, st[5]), (19, 23, st[4]),
        (20, 24, st[5]), (21, 24, st[4]), (22, 24, st[4]), (23, 24, st[5]),
        (24, 24, st[5]), (25, 24, st[4]),
        (25, 23, st[6]), (25, 22, st[6]), (25, 21, st[5]),
    ]
    silver_pixels.extend(branch_right)

    # Fork 1 (upper stem curving gently right then hooking UPWARD into Goblet 1 at cx=13, bottom y=12)
    branch_top = [
        (15, 20, st[6]), (16, 20, st[4]),
        (16, 19, st[6]), (17, 19, st[4]),
        (17, 18, st[6]), (17, 17, st[5]), (17, 16, st[5]),
        (16, 16, st[5]), (15, 16, st[5]), (14, 16, st[6]), (13, 16, st[6]),
        (13, 15, st[6]), (13, 14, st[6]), (13, 13, st[5]),
        # Tiny elven silver curl tip on upper fork shoulder
        (18, 15, st[6]),
    ]
    silver_pixels.extend(branch_top)

    # Pass 1: 4-connected dark silver outline around all stand & peg pixels
    for sx, sy, _ in silver_pixels:
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = sx + dx, sy + dy
            if ny <= 37:
                c.set_px(nx, ny, st[0])

    # Pass 2: Shaded metallic silver core
    for sx, sy, scol in silver_pixels:
        c.set_px(sx, sy, scol)

    # 3. Three inverted white goblets seated on the upturned pegs like lily-of-the-valley bell flowers
    draw_inverted_bell_goblet(c, cx=13, ty=2)   # Top goblet
    draw_inverted_bell_goblet(c, cx=25, ty=10)  # Mid-right goblet
    draw_inverted_bell_goblet(c, cx=6, ty=17)   # Lower-left goblet

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-willow-lap-desk", (32, 32), build_willow_lap_desk()),
        ("fa-elven-pearwood-lyre-case", (32, 32), build_pearwood_lyre_case()),
        ("fa-elven-lily-of-valley-goblet-rack", (32, 48), build_lily_goblet_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()