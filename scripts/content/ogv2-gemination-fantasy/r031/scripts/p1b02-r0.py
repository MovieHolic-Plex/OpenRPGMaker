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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w: int = 32, h: int = 32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Disallowed RGB ({r}, {g}, {b}) at ({x}, {y})")


def draw_royal_quilt_chest() -> Image.Image:
    random.seed(101)
    c = SpriteCanvas(32, 32)
    cr = PAL["cream"]
    bl = PAL["blue"]
    yl = PAL["yellow"]
    kn = PAL["kinari"]
    wh = PAL["white"]
    pk = PAL["pink"]
    pv = PAL["pavement"]
    ik = PAL["ink"]

    # 1. Soft opaque contact shadow
    c.hline(4, 27, 29, pv[1])
    c.hline(5, 26, 29, pv[0])
    c.hline(6, 25, 30, pv[1])
    c.hline(8, 23, 30, pv[0])
    c.hline(5, 26, 28, ik[1])
    c.hline(8, 23, 27, ik[0])

    # 2. Short blue bracket feet (left brighter, right shaded)
    # Left foot (x=4..8, y=26..29)
    c.vline(4, 26, 28, bl[0])
    c.hline(5, 7, 29, bl[0])
    c.vline(8, 27, 28, bl[0])
    c.px(5, 27, bl[5])
    c.px(5, 28, bl[4])
    c.px(6, 27, bl[4])
    c.px(6, 28, bl[3])
    c.px(7, 27, bl[3])
    c.px(7, 28, bl[2])
    # Left bracket apron extension
    c.px(9, 27, bl[3])
    c.px(9, 28, bl[0])
    c.px(10, 27, bl[0])

    # Right foot (x=23..27, y=26..29)
    c.vline(27, 26, 28, bl[0])
    c.hline(24, 26, 29, bl[0])
    c.vline(23, 27, 28, bl[0])
    c.px(24, 27, bl[3])
    c.px(24, 28, bl[2])
    c.px(25, 27, bl[2])
    c.px(25, 28, bl[1])
    c.px(26, 27, bl[1])
    c.px(26, 28, bl[1])
    # Right bracket apron extension
    c.px(22, 27, bl[2])
    c.px(22, 28, bl[0])
    c.px(21, 27, bl[0])

    # 3. Upright shell-shaped lid (x=4..27, y=1..11)
    shell_top = {
        4: 6, 5: 5, 6: 6, 7: 4, 8: 3, 9: 4,
        10: 3, 11: 2, 12: 2, 13: 3, 14: 2, 15: 1,
        16: 1, 17: 2, 18: 3, 19: 2, 20: 2, 21: 3,
        22: 4, 23: 3, 24: 4, 25: 6, 26: 5, 27: 6,
    }
    for x in range(4, 28):
        ty = shell_top[x]
        c.px(x, ty, cr[0])
        if x in (4, 27):
            c.vline(x, ty, 11, cr[0])
            continue
        # Seal 2px step transitions against transparent background
        if shell_top.get(x - 1, 99) > ty + 1 or shell_top.get(x + 1, 99) > ty + 1:
            c.px(x, ty + 1, cr[0])
            rim_y = ty + 2
        else:
            rim_y = ty + 1

        # Top thickness rim of scalloped shell lid
        rim_col = cr[6] if x <= 17 else (cr[5] if x <= 23 else cr[4])
        c.px(x, rim_y, rim_col)

        # Inner concave shell face shaded top-left to bottom-right
        for y in range(rim_y + 1, 12):
            if x <= 11:
                col = cr[5] if y <= 7 else cr[4]
            elif x <= 19:
                col = cr[4] if y <= 8 else cr[3]
            else:
                col = cr[3] if y <= 7 else cr[2]
            c.px(x, y, col)

    # Radiating shell flutes converging toward central shell hinge
    flutes = [
        [(6, 7), (8, 8), (10, 9), (12, 10)],
        [(9, 5), (10, 6), (11, 7), (12, 8), (13, 9)],
        [(13, 4), (13, 5), (14, 6), (14, 7), (14, 8)],
        [(18, 4), (18, 5), (17, 6), (17, 7), (17, 8)],
        [(22, 5), (21, 6), (20, 7), (19, 8), (18, 9)],
        [(25, 7), (23, 8), (21, 9), (19, 10)],
    ]
    for pts in flutes:
        for fx, fy in pts:
            c.px(fx, fy, cr[2])
            if fx + 1 <= 25 and fx < 16:
                c.px(fx + 1, fy, cr[6])
            elif fx - 1 >= 6 and fx > 16:
                c.px(fx - 1, fy, cr[5])

    # Small royal blue-and-gold pearl emblem at base of shell lid
    c.rect(14, 8, 17, 10, fill=bl[3])
    c.px(14, 8, bl[4])
    c.px(15, 8, yl[5])
    c.px(16, 8, yl[4])
    c.px(15, 9, bl[5])
    c.px(16, 9, bl[4])

    # 4. Open chest top plane & Folded Quilt inside (x=3..28, y=10..17)
    c.vline(3, 11, 25, cr[0])
    c.vline(28, 11, 25, cr[0])
    # Left & right open chest side-wall rims
    c.vline(4, 11, 17, cr[6])
    c.px(4, 11, cr[0])
    c.vline(27, 11, 17, cr[3])
    c.px(27, 11, cr[0])
    c.hline(5, 26, 11, cr[1])

    # Back folded puff roll of quilt (x=6..25, y=10..13)
    c.hline(7, 24, 10, kn[0])
    c.px(6, 11, kn[0])
    c.px(25, 11, kn[0])
    for x in range(7, 25):
        c.px(x, 11, wh[6] if x <= 16 else kn[5])
        patch = pk[4] if ((x // 3) % 2 == 0) else bl[4]
        c.px(x, 12, patch if (x % 3 == 1) else (kn[4] if x <= 18 else kn[3]))
    c.hline(6, 25, 13, kn[1])

    # Front folded puff layer of quilt (x=5..26, y=13..16)
    c.hline(6, 25, 13, kn[0])
    for x in range(5, 27):
        c.px(x, 14, wh[6] if x <= 15 else (kn[5] if x <= 22 else kn[4]))
        is_stitch = (x % 4 == 0)
        if is_stitch:
            c.px(x, 15, pk[3] if (x // 4) % 2 == 0 else bl[3])
        else:
            c.px(x, 15, kn[4] if x <= 16 else kn[3])
        c.px(x, 16, kn[3] if x <= 14 else kn[2])

    # Inner front lip crease
    c.hline(5, 26, 17, cr[0])

    # 5. Cream bridal chest front face (x=3..28, y=18..26)
    c.hline(4, 27, 26, cr[0])
    # Top front rim rail (y=18)
    for x in range(4, 28):
        c.px(x, 18, cr[6] if x <= 14 else (cr[5] if x <= 22 else cr[4]))

    # Main front body fill with top-left lighting
    for y in range(19, 26):
        for x in range(4, 28):
            if x == 4:
                col = cr[6] if y <= 22 else cr[5]
            elif x == 5:
                col = cr[5] if y <= 23 else cr[4]
            elif x == 26:
                col = cr[3] if y <= 21 else cr[2]
            elif x == 27:
                col = cr[2] if y <= 20 else cr[1]
            elif y == 25:
                col = cr[3] if x <= 15 else cr[2]
            else:
                if x <= 13 and y <= 21:
                    col = cr[5]
                elif x <= 19 and y <= 23:
                    col = cr[4]
                elif x <= 23:
                    col = cr[3]
                else:
                    col = cr[2]
            c.px(x, y, col)

    # Left carved bridal recessed panel (x=7..13, y=20..24)
    c.hline(7, 13, 20, cr[2])
    c.vline(7, 20, 24, cr[2])
    c.hline(8, 13, 24, cr[5])
    c.vline(13, 21, 24, cr[5])
    # Delicate painted blue-and-gold floral motif inside left panel
    c.px(9, 22, bl[4])
    c.px(11, 22, bl[3])
    c.px(10, 21, bl[4])
    c.px(10, 23, bl[3])
    c.px(10, 22, yl[4])

    # Right carved recessed panel (x=18..24, y=20..24), partially behind draped gold corner
    c.hline(18, 24, 20, cr[2])
    c.vline(18, 20, 24, cr[2])
    c.hline(19, 24, 24, cr[4])
    c.vline(24, 21, 24, cr[4])
    c.px(22, 22, bl[3])

    # Center keyhole plate on chest rail
    c.px(14, 19, yl[4])
    c.px(14, 20, yl[2])

    # 6. One gold corner of the quilt draped forward over the front rim
    # Top-plane anchor fold of the gold corner (y=14..16, x=15..23)
    c.hline(16, 22, 14, yl[0])
    c.px(15, 15, yl[0])
    c.hline(16, 20, 15, yl[4])
    c.hline(21, 22, 15, yl[3])
    c.px(23, 15, yl[0])

    c.px(15, 16, yl[0])
    c.hline(16, 19, 16, yl[5])
    c.hline(20, 22, 16, yl[4])
    c.px(23, 16, yl[0])

    # Crest bending over front rim (y=17..18)
    for y in (17, 18):
        c.px(15, y, yl[0])
        for x in range(16, 23):
            c.px(x, y, yl[5] if x <= 19 else yl[4])
        c.px(23, y, yl[0])

    # Triangular gold corner hanging down front face (y=19..24)
    drape_rows = [
        (19, 15, 23),
        (20, 16, 22),
        (21, 17, 21),
        (22, 18, 20),
    ]
    for y, x1, x2 in drape_rows:
        c.px(x1, y, yl[0])
        c.px(x2, y, yl[0])
        for x in range(x1 + 1, x2):
            if x == x1 + 1:
                col = yl[5] if y <= 20 else yl[4]
            elif x == x2 - 1:
                col = yl[2]
            else:
                col = yl[4] if (x + y) % 2 == 0 else yl[3]
            c.px(x, y, col)
        # Drop shadow cast onto cream chest to the right
        c.px(x2 + 1, y + 1, cr[1])

    # Quilt stitch accent & bottom gold tip tassel
    c.px(18, 19, yl[2])
    c.px(20, 19, yl[2])
    c.px(19, 21, yl[5])
    c.px(19, 23, yl[0])
    c.px(19, 24, yl[4])
    c.px(20, 24, cr[1])

    return c.img


def draw_palace_music_box() -> Image.Image:
    random.seed(202)
    c = SpriteCanvas(32, 32)
    bl = PAL["blue"]
    yl = PAL["yellow"]
    wd = PAL["wood"]
    st = PAL["steel"]
    cr = PAL["cream"]
    rd = PAL["red"]
    pv = PAL["pavement"]
    ik = PAL["ink"]

    # 1. Soft opaque contact shadow under box & bun feet
    c.hline(2, 21, 29, pv[1])
    c.hline(3, 20, 29, pv[0])
    c.hline(4, 19, 30, pv[1])
    c.hline(6, 17, 30, pv[0])
    c.hline(3, 20, 28, ik[1])
    c.hline(7, 16, 27, ik[0])

    # 2. Turned wood bun feet (squat rounded spheres)
    # Left bun foot (x=2..6, y=26..29)
    c.hline(2, 6, 26, wd[0])
    c.px(2, 27, wd[0])
    c.px(3, 27, wd[6])
    c.px(4, 27, wd[5])
    c.px(5, 27, wd[3])
    c.px(6, 27, wd[0])
    c.px(2, 28, wd[0])
    c.px(3, 28, wd[4])
    c.px(4, 28, wd[3])
    c.px(5, 28, wd[2])
    c.px(6, 28, wd[0])
    c.hline(3, 5, 29, wd[0])

    # Right bun foot (x=17..21, y=26..29)
    c.hline(17, 21, 26, wd[0])
    c.px(17, 27, wd[0])
    c.px(18, 27, wd[5])
    c.px(19, 27, wd[4])
    c.px(20, 27, wd[2])
    c.px(21, 27, wd[0])
    c.px(17, 28, wd[0])
    c.px(18, 28, wd[3])
    c.px(19, 28, wd[2])
    c.px(20, 28, wd[1])
    c.px(21, 28, wd[0])
    c.hline(18, 20, 29, wd[0])

    # 3. Scalloped blue lacquer open lid (x=1..22, y=1..10)
    lid_top = {
        1: 5, 2: 3, 3: 2, 4: 2, 5: 2, 6: 4,
        7: 2, 8: 1, 9: 1, 10: 2, 11: 3,
        12: 3, 13: 2, 14: 1, 15: 1, 16: 2,
        17: 4, 18: 2, 19: 2, 20: 2, 21: 3, 22: 5,
    }
    for x in range(1, 23):
        ty = lid_top[x]
        c.px(x, ty, bl[0])
        if x in (1, 22):
            c.vline(x, ty, 10, bl[0])
            continue
        if lid_top.get(x - 1, 99) > ty + 1 or lid_top.get(x + 1, 99) > ty + 1:
            c.px(x, ty + 1, bl[0])
            rim_y = ty + 2
        else:
            rim_y = ty + 1

        c.px(x, rim_y, bl[5] if x <= 13 else bl[4])
        for y in range(rim_y + 1, 10):
            c.px(x, y, bl[4] if x <= 8 else (bl[3] if x <= 16 else bl[2]))

    # Recessed cream silk & gold filigree liner inside open lid (x=4..19, y=5..8)
    c.rect(4, 5, 19, 8, fill=cr[4], outline=yl[2])
    c.hline(5, 13, 6, cr[6])
    c.hline(14, 18, 6, cr[5])
    c.hline(5, 12, 7, cr[5])
    c.px(9, 6, yl[4])
    c.px(10, 7, yl[3])
    c.px(11, 6, yl[5])
    c.px(12, 6, yl[4])
    c.px(13, 7, yl[3])
    c.px(14, 6, yl[3])

    # Hinge rail at y=10
    c.hline(1, 22, 10, bl[0])
    c.hline(5, 6, 10, yl[4])
    c.hline(17, 18, 10, yl[3])

    # 4. Open top plane with velvet compartment, steel comb & brass toothed cylinder (x=1..22, y=11..18)
    c.vline(1, 11, 25, bl[0])
    c.vline(22, 11, 25, bl[0])
    # Top-plane lacquer rim walls
    c.vline(2, 11, 18, bl[5])
    c.vline(21, 11, 18, bl[3])

    # Recessed interior floor (x=3..20, y=11..17)
    c.rect(3, 11, 20, 17, fill=wd[1])
    c.hline(3, 20, 11, wd[0])

    # Left crimson velvet ring-roll bay (x=3..6, y=12..17)
    for y in range(12, 18):
        row_col = rd[4] if y in (13, 16) else (rd[3] if y in (12, 15) else rd[1])
        c.hline(3, 6, y, row_col)
        c.px(3, y, rd[2] if y % 2 == 0 else rd[1])

    # Brass partition wall at x=7
    c.vline(7, 11, 17, yl[2])
    c.px(7, 12, yl[4])
    c.px(7, 13, yl[3])

    # Mechanical bay dark wood bed (x=8..20, y=12..17)
    c.rect(8, 12, 20, 17, fill=wd[0])
    c.rect(9, 12, 19, 16, fill=wd[1])

    # Brass toothed cylinder inside (x=9..18, y=12..15) + end gears at x=8, 19
    c.vline(8, 12, 15, st[3])
    c.px(8, 13, st[5])
    c.vline(19, 12, 15, st[2])
    c.px(19, 13, st[4])

    for x in range(9, 19):
        c.px(x, 12, yl[3] if x <= 14 else yl[2])
        c.px(x, 13, yl[5] if x <= 15 else yl[4])
        c.px(x, 14, yl[4] if x <= 12 else yl[3])
        c.px(x, 15, yl[1])

    # Distinct music-box pins / teeth dotting the rotating brass cylinder
    for px_x, px_y, col in [
        (10, 12, yl[5]), (12, 14, yl[5]), (14, 12, yl[5]), (16, 14, yl[5]), (18, 13, yl[2]),
        (11, 15, yl[4]), (13, 13, yl[2]), (15, 15, yl[4]), (17, 12, yl[4]), (17, 15, yl[3]),
    ]:
        c.px(px_x, px_y, col)

    # Tuned steel comb parallel to cylinder (x=9..18, y=16..17)
    for x in range(9, 19):
        c.px(x, 16, st[6] if x % 2 == 1 else st[1])
        c.px(x, 17, st[5] if x <= 13 else st[4])
    c.px(9, 17, yl[4])
    c.px(18, 17, yl[3])

    # 5. Blue lacquer front face (x=1..22, y=18..26)
    c.hline(2, 21, 18, bl[0])
    c.hline(2, 21, 26, bl[0])
    for x in range(2, 22):
        c.px(x, 19, bl[5] if x <= 11 else (bl[4] if x <= 17 else bl[3]))

    for y in range(20, 26):
        for x in range(2, 22):
            if x == 2:
                col = bl[5] if y <= 22 else bl[4]
            elif x == 21:
                col = bl[1]
            elif x <= 9:
                col = bl[4] if y <= 23 else bl[3]
            elif x <= 16:
                col = bl[3] if y <= 22 else bl[2]
            else:
                col = bl[2] if y <= 21 else bl[1]
            c.px(x, y, col)

    # Glossy diagonal lacquer reflection streak on left front
    for sx, sy in [(4, 20), (5, 20), (4, 21), (6, 21), (5, 22), (4, 23)]:
        c.px(sx, sy, bl[5])

    # Fine gold inlay molding line along front lower panel
    for x in range(4, 20):
        c.px(x, 24, yl[4] if x <= 10 else (yl[3] if x <= 16 else yl[2]))

    # Ornate brass front lock escutcheon (x=10..13, y=18..21)
    c.rect(10, 18, 13, 21, fill=yl[3], outline=yl[0])
    c.px(10, 18, yl[4])
    c.px(11, 18, yl[5])
    c.px(12, 18, yl[4])
    c.px(11, 19, yl[5])
    c.px(12, 19, yl[4])
    c.px(11, 20, yl[0])
    c.px(12, 20, yl[3])

    # 6. Large ornate brass winding key on right side (x=23..30, y=13..27)
    # Side bushing & shaft (x=23..28, y=18..22)
    c.hline(23, 24, 18, yl[0])
    c.hline(23, 24, 22, yl[0])
    c.hline(23, 28, 19, yl[0])
    c.px(25, 19, yl[5])
    c.px(26, 19, yl[4])
    c.px(27, 19, yl[3])
    c.px(23, 20, yl[4])
    c.px(24, 20, yl[5])
    c.px(25, 20, yl[4])
    c.px(26, 20, yl[3])
    c.px(27, 20, yl[2])
    c.px(28, 20, yl[0])
    c.hline(23, 28, 21, yl[0])
    c.px(23, 21, yl[2])
    c.px(25, 21, yl[3])
    c.px(26, 21, yl[2])

    # Upper open butterfly loop of key (x=24..30, y=13..18), hole at (27,16)
    c.hline(25, 29, 13, yl[0])
    c.px(24, 14, yl[0])
    c.hline(25, 27, 14, yl[5])
    c.hline(28, 29, 14, yl[4])
    c.px(30, 14, yl[0])

    c.px(24, 15, yl[0])
    c.px(25, 15, yl[5])
    c.hline(26, 28, 15, yl[0])
    c.px(29, 15, yl[3])
    c.px(30, 15, yl[0])

    c.px(24, 16, yl[0])
    c.px(25, 16, yl[4])
    c.px(26, 16, yl[0])
    # (27, 16) stays transparent (open key bow hole)
    c.px(28, 16, yl[0])
    c.px(29, 16, yl[3])
    c.px(30, 16, yl[0])

    c.px(24, 17, yl[0])
    c.px(25, 17, yl[4])
    c.hline(26, 28, 17, yl[0])
    c.px(29, 17, yl[2])
    c.px(30, 17, yl[0])

    c.px(25, 18, yl[0])
    c.px(26, 18, yl[4])
    c.px(27, 18, yl[3])
    c.px(28, 18, yl[2])
    c.px(29, 18, yl[0])

    # Lower open butterfly loop of key (x=24..30, y=22..27), hole at (27,24)
    c.px(25, 22, yl[0])
    c.px(26, 22, yl[4])
    c.px(27, 22, yl[3])
    c.px(28, 22, yl[2])
    c.px(29, 22, yl[0])

    c.px(24, 23, yl[0])
    c.px(25, 23, yl[4])
    c.hline(26, 28, 23, yl[0])
    c.px(29, 23, yl[2])
    c.px(30, 23, yl[0])

    c.px(24, 24, yl[0])
    c.px(25, 24, yl[3])
    c.px(26, 24, yl[0])
    # (27, 24) stays transparent (open key bow hole)
    c.px(28, 24, yl[0])
    c.px(29, 24, yl[2])
    c.px(30, 24, yl[0])

    c.px(24, 25, yl[0])
    c.px(25, 25, yl[3])
    c.hline(26, 28, 25, yl[0])
    c.px(29, 25, yl[1])
    c.px(30, 25, yl[0])

    c.px(24, 26, yl[0])
    c.hline(25, 26, 26, yl[3])
    c.hline(27, 28, 26, yl[2])
    c.px(29, 26, yl[1])
    c.px(30, 26, yl[0])
    c.hline(25, 29, 27, yl[0])

    return c.img


def draw_palace_parade_drum() -> Image.Image:
    random.seed(303)
    c = SpriteCanvas(32, 32)
    cr = PAL["cream"]
    bl = PAL["blue"]
    nv = PAL["navy"]
    yl = PAL["yellow"]
    rd = PAL["red"]
    pv = PAL["pavement"]
    ik = PAL["ink"]

    # Smooth pixel-art elliptical curvature across x=4..27 (24px wide cylinder)
    y_top = {
        4: 6, 5: 5, 6: 4, 7: 4, 8: 3, 9: 3,
        10: 2, 11: 2, 12: 2, 13: 1, 14: 1, 15: 1,
        16: 1, 17: 1, 18: 1, 19: 2, 20: 2, 21: 2,
        22: 3, 23: 3, 24: 4, 25: 4, 26: 5, 27: 6,
    }
    y_bot = {
        4: 7, 5: 8, 6: 9, 7: 9, 8: 10, 9: 10,
        10: 11, 11: 11, 12: 11, 13: 12, 14: 12, 15: 12,
        16: 12, 17: 12, 18: 12, 19: 11, 20: 11, 21: 11,
        22: 10, 23: 10, 24: 9, 25: 9, 26: 8, 27: 7,
    }
    curve = {x: y_bot[x] - 7 for x in range(4, 28)}

    # 1. Curved soft opaque contact shadow beneath lower brass hoop
    for x in range(5, 27):
        yb = 24 + curve[x]
        if yb + 1 <= 30:
            c.px(x, yb + 1, ik[1] if 8 <= x <= 23 else pv[1])
        if yb + 2 <= 30 and 7 <= x <= 24:
            c.px(x, yb + 2, pv[0] if 10 <= x <= 21 else pv[1])

    # 2. Cream drumhead top plane (x=4..27, y=y_top[x]..y_bot[x])
    for x in range(4, 28):
        yt = y_top[x]
        yb = y_bot[x]
        c.px(x, yt, cr[0])
        if x in (4, 27):
            c.vline(x, yt, yb, yl[0])
            continue
        for y in range(yt + 1, yb):
            if y == yt + 1 and x >= 16:
                col = cr[3]
            elif x <= 14 and y <= 7:
                col = cr[6]
            elif x <= 19 and y <= 9:
                col = cr[5]
            else:
                col = cr[4]
            c.px(x, y, col)

    # 3. Upper counterhoop front lip (2px tall curved brass rim: y_bot[x]..y_bot[x]+1)
    for x in range(4, 28):
        yb = y_bot[x]
        if x in (4, 27):
            c.vline(x, yb, yb + 1, yl[0])
            continue
        c.px(x, yb, yl[0] if x >= 23 else yl[2])
        if 7 <= x <= 12:
            lip_col = yl[5]
        elif 13 <= x <= 18:
            lip_col = yl[4]
        elif 5 <= x <= 6 or 19 <= x <= 22:
            lip_col = yl[3]
        else:
            lip_col = yl[1]
        c.px(x, yb + 1, lip_col)

    # 4. Deep cylindrical drum shell with bold blue-and-gold rope diamonds (12px height v=0..11)
    for x in range(4, 28):
        ys_top = 9 + curve[x]
        if x in (4, 27):
            c.vline(x, ys_top, ys_top + 11, bl[0])
            continue
        for v in range(12):
            y = ys_top + v
            rope_a = (x - v) in (-5, -4, 5, 6, 15, 16, 25, 26)
            rope_b = (x + v) in (5, 6, 15, 16, 25, 26, 35, 36)

            if rope_a or rope_b:
                # Cylindrical metallic gold rope shading + bright leather rope-slide knots
                is_knot = (v in (5, 6)) and (x in (10, 11, 20, 21))
                is_upper_strand = ((x - v) in (-4, 6, 16, 26)) or ((x + v) in (5, 15, 25, 35))
                if is_knot:
                    col = yl[5] if x <= 15 else yl[4]
                elif x <= 11:
                    col = yl[5] if is_upper_strand else yl[4]
                elif x <= 19:
                    col = yl[4] if is_upper_strand else yl[3]
                elif x <= 23:
                    col = yl[3] if is_upper_strand else yl[2]
                else:
                    col = yl[2] if is_upper_strand else yl[1]
                c.px(x, y, col)
            else:
                # Bold harlequin royal-blue diamonds shaded across cylinder
                in_center_tier = (
                    ((x - v) > 6 and (x - v) < 15 and (x + v) > 16 and (x + v) < 25)
                    or ((x - v) < 5 and (x + v) > 6 and (x + v) < 15)
                    or ((x - v) > 16 and (x + v) > 26 and (x + v) < 35)
                )
                if in_center_tier:
                    if 7 <= x <= 10:
                        col = bl[5] if v <= 5 else bl[4]
                    elif 5 <= x <= 6 or 11 <= x <= 16:
                        col = bl[4] if v <= 6 else bl[3]
                    elif 17 <= x <= 21:
                        col = bl[3] if v <= 5 else bl[2]
                    else:
                        col = bl[2] if x == 26 else bl[1]
                else:
                    # Upper/lower contrasting deep cobalt/navy triangles
                    if x <= 11:
                        col = bl[3]
                    elif x <= 18:
                        col = bl[2]
                    else:
                        col = nv[2] if x <= 23 else bl[1]
                c.px(x, y, col)

    # 5. Lower brass hoop resting on ground (4px curved metallic hoop: y=21+curve..24+curve)
    for x in range(4, 28):
        yh = 21 + curve[x]
        if x in (4, 27):
            c.vline(x, yh, yh + 3, yl[0])
            continue
        # Top seam of lower hoop with bright brass rope-anchor hooks at x=5..6, 15..16, 25..26
        if x in (5, 6, 15, 16, 25, 26):
            c.px(x, yh, yl[5] if x <= 16 else yl[3])
        else:
            c.px(x, yh, yl[0])

        if 7 <= x <= 11:
            r1, r2 = yl[5], yl[4]
        elif 5 <= x <= 6 or 12 <= x <= 17:
            r1, r2 = yl[4], yl[3]
        elif 18 <= x <= 22:
            r1, r2 = yl[3], yl[2]
        elif x == 26:
            r1, r2 = yl[2], yl[2]
        else:
            r1, r2 = yl[2], yl[1]
        c.px(x, yh + 1, r1)
        c.px(x, yh + 2, r2)
        c.px(x, yh + 3, yl[0])

    # 6. Red carrying sash folded across the top cream drumhead and draping over right rim
    for sx, sy in [(10, 4), (11, 5), (12, 6), (13, 7), (14, 8), (15, 9), (16, 10), (17, 11)]:
        c.px(sx, sy, cr[2])

    sash_pixels = {
        1: [(11, rd[0]), (12, rd[0]), (13, rd[0])],
        2: [(10, rd[0]), (11, rd[5]), (12, rd[4]), (13, rd[3]), (14, rd[0])],
        3: [(10, rd[0]), (11, rd[5]), (12, rd[4]), (13, rd[1]), (14, rd[4]), (15, rd[0])],
        4: [(11, rd[0]), (12, rd[4]), (13, rd[3]), (14, rd[1]), (15, rd[5]), (16, rd[4]), (17, rd[0])],
        5: [(12, rd[0]), (13, rd[4]), (14, rd[3]), (15, rd[1]), (16, rd[5]), (17, rd[4]), (18, rd[0])],
        6: [(13, rd[0]), (14, rd[3]), (15, rd[2]), (16, rd[1]), (17, rd[5]), (18, rd[4]), (19, rd[0])],
        7: [(14, rd[0]), (15, rd[3]), (16, rd[2]), (17, rd[1]), (18, rd[4]), (19, rd[3]), (20, rd[0])],
        8: [(15, rd[0]), (16, rd[3]), (17, rd[2]), (18, rd[1]), (19, rd[4]), (20, rd[3]), (21, rd[0])],
        9: [(16, rd[0]), (17, rd[3]), (18, rd[1]), (19, rd[5]), (20, rd[4]), (21, rd[3]), (22, rd[0])],
        10: [(17, rd[0]), (18, rd[4]), (19, rd[5]), (20, rd[4]), (21, rd[3]), (22, rd[0])],
        11: [(18, rd[0]), (19, rd[5]), (20, rd[4]), (21, rd[2]), (22, rd[0])],
        12: [(18, rd[0]), (19, rd[4]), (20, rd[3]), (21, rd[2]), (22, rd[0])],
        13: [(18, rd[0]), (19, rd[3]), (20, rd[1]), (21, rd[3]), (22, rd[0])],
        14: [(18, rd[0]), (19, rd[3]), (20, rd[2]), (21, rd[1]), (22, rd[0])],
        15: [(19, rd[0]), (20, rd[2]), (21, rd[0])],
    }
    for y, row in sash_pixels.items():
        for x, col in row:
            c.px(x, y, col)

    # Gold fringe tip on the sash end
    c.px(19, 16, yl[4])
    c.px(20, 16, yl[5])
    c.px(21, 16, yl[3])

    return c.img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-royal-quilt-chest": draw_royal_quilt_chest(),
        "fa-palace-music-box": draw_palace_music_box(),
        "fa-palace-parade-drum": draw_palace_parade_drum(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()