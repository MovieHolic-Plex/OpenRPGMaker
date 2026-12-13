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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.put(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.put(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=col)

    def line(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.put(x, y, col)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def stamp_grid(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        legend: dict[str, tuple[int, int, int, int]],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch in legend:
                    self.put(ox + dx, oy + dy, legend[ch])


def draw_split_reed_incense_box() -> Image.Image:
    """32x16: Thick green bamboo joint split lengthwise on two feet, lid tipped back above ochre incense sticks."""
    c = PixelCanvas(32, 16)
    fol = PAL["foliage"]
    strw = PAL["straw"]
    wd = PAL["wood"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    red = PAL["red"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground
    c.hline(3, 28, 14, asp[1])
    c.hline(5, 26, 14, asp[0])
    c.hline(5, 26, 15, asp[1])
    c.hline(4, 9, 15, asp[0])
    c.hline(22, 27, 15, asp[0])

    # 2. Two carved wooden feet beneath the bamboo joint
    # Left foot (x=5..8, y=13..15)
    c.vline(4, 13, 14, wd[0])
    c.vline(9, 13, 14, wd[0])
    c.hline(5, 8, 15, wd[0])
    c.put(5, 13, wd[5])
    c.put(6, 13, wd[4])
    c.put(7, 13, wd[3])
    c.put(8, 13, wd[2])
    c.put(5, 14, wd[4])
    c.put(6, 14, wd[3])
    c.put(7, 14, wd[2])
    c.put(8, 14, wd[1])

    # Right foot (x=23..26, y=13..15)
    c.vline(22, 13, 14, wd[0])
    c.vline(27, 13, 14, wd[0])
    c.hline(23, 26, 15, wd[0])
    c.put(23, 13, wd[4])
    c.put(24, 13, wd[3])
    c.put(25, 13, wd[2])
    c.put(26, 13, wd[1])
    c.put(23, 14, wd[3])
    c.put(24, 14, wd[2])
    c.put(25, 14, wd[1])
    c.put(26, 14, wd[1])

    # 3. Tipped-back half-round bamboo lid (top plane visible at y=0..5, x=2..29)
    c.hline(3, 28, 1, fol[0])
    c.vline(2, 2, 5, fol[0])
    c.vline(29, 2, 5, fol[0])

    for x in range(3, 29):
        c.put(x, 2, fol[5] if x <= 19 else fol[4])
        c.put(x, 3, fol[4] if x <= 21 else fol[3])
        # Cut split-bamboo edge along front lip of tipped lid
        c.put(x, 4, strw[4] if x <= 20 else strw[3])
        # Dark hinge recess between tipped lid and open trough
        c.put(x, 5, fol[0])

    # Raised bamboo nodes on tipped lid
    for nx in (4, 15, 26):
        c.put(nx, 0, fol[0])
        c.put(nx + 1, 0, fol[0])
        c.put(nx, 1, fol[6] if nx < 26 else fol[5])
        c.put(nx + 1, 1, fol[4] if nx < 26 else fol[3])
        c.put(nx, 2, fol[6] if nx < 26 else fol[5])
        c.put(nx, 3, fol[5] if nx < 26 else fol[4])
        c.put(nx + 1, 2, fol[3] if nx < 26 else fol[2])
        c.put(nx + 1, 3, fol[2] if nx < 26 else fol[1])

    # Two small brass hinge clasps joining lid to lower half
    for hx, hi in ((9, True), (21, False)):
        c.put(hx, 4, yel[4] if hi else yel[3])
        c.put(hx + 1, 4, yel[3] if hi else yel[2])
        c.put(hx, 5, yel[2])
        c.put(hx + 1, 5, yel[1])

    # 4. Open lower bamboo trough & bundle of ochre incense sticks (3/4 top interior y=6..9)
    c.vline(1, 7, 11, fol[0])
    c.vline(30, 7, 11, fol[0])
    c.put(2, 6, fol[0])
    c.put(29, 6, fol[0])
    c.put(2, 12, fol[0])
    c.put(29, 12, fol[0])
    c.hline(3, 28, 13, fol[0])

    # Bamboo node bulkheads closing left & right ends of trough
    c.put(2, 7, fol[4])
    c.put(2, 8, fol[3])
    c.put(2, 9, strw[5])
    c.put(3, 6, strw[3])
    c.put(3, 7, strw[5])
    c.put(3, 8, strw[4])
    c.put(3, 9, strw[5])

    c.put(28, 6, strw[2])
    c.put(28, 7, strw[3])
    c.put(28, 8, strw[2])
    c.put(28, 9, strw[4])
    c.put(29, 7, fol[2])
    c.put(29, 8, fol[1])
    c.put(29, 9, strw[3])

    # Deep interior shadow pocket around incense bundle
    c.hline(4, 27, 6, wd[1])
    c.hline(4, 27, 7, wd[1])
    c.hline(4, 27, 8, wd[0])

    # Bundle of ochre incense sticks lying lengthwise inside the hollow joint
    rng = random.Random(42)
    for x in range(5, 24):
        c.put(x, 6, yel[5] if (x % 3 == 0 and x < 18) else yel[4])
    for x in range(4, 25):
        c.put(x, 7, org[4] if (x + rng.randint(0, 1)) % 2 == 0 else yel[3])
    for x in range(5, 24):
        c.put(x, 8, yel[3] if x < 15 and x % 2 == 0 else org[3] if x < 20 else org[2])

    # Dipped crimson/ash incense tips at right end of bundle
    c.put(24, 6, red[4])
    c.put(25, 6, red[3])
    c.put(25, 7, red[5])
    c.put(26, 7, crm[5])
    c.put(24, 8, red[3])
    c.put(25, 8, red[2])

    # Crimson binding ribbon around the middle of the stick bundle
    c.put(13, 6, red[5])
    c.put(14, 6, red[3])
    c.put(13, 7, red[4])
    c.put(14, 7, red[2])
    c.put(13, 8, red[3])
    c.put(14, 8, red[1])

    # 5. Front split rim & curved green bamboo cylinder wall (y=9..12)
    for x in range(4, 28):
        c.put(x, 9, crm[5] if 5 <= x <= 11 else strw[5] if x <= 20 else strw[4])

    for x in range(2, 30):
        if x in (2, 29):
            c.put(x, 10, fol[3] if x == 2 else fol[1])
            c.put(x, 11, fol[2] if x == 2 else fol[1])
        else:
            c.put(x, 10, fol[5] if x <= 11 else fol[4] if x <= 21 else fol[3])
            c.put(x, 11, fol[4] if x <= 9 else fol[3] if x <= 20 else fol[2])
            c.put(x, 12, fol[2] if x <= 16 else fol[1])

    # Matching raised bamboo node rings on front cylinder face
    for nx in (3, 15, 26):
        c.put(nx, 9, crm[6] if nx < 26 else strw[5])
        c.put(nx, 10, fol[6] if nx < 26 else fol[4])
        c.put(nx, 11, fol[5] if nx < 26 else fol[3])
        c.put(nx, 12, fol[3] if nx < 26 else fol[2])
        c.put(nx + 1, 10, fol[2])
        c.put(nx + 1, 11, fol[1])
        c.put(nx + 1, 12, fol[0])

    return c.img


def draw_poppy_seed_rattle_drum() -> Image.Image:
    """32x32: Round ochre drum swelling like a poppy capsule beneath a scalloped bronze crown, cream hide forward face."""
    c = PixelCanvas(32, 32)
    yel = PAL["yellow"]
    org = PAL["orange"]
    strw = PAL["straw"]
    cha = PAL["cha"]
    crm = PAL["cream"]
    wd = PAL["wood"]
    red = PAL["red"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    for y in range(27, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 29.0) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 0.52:
                c.put(x, y, asp[0])
            elif d2 <= 1.0:
                c.put(x, y, asp[1])

    # 2. Low turned wood & bronze cradle collar under the swollen drum
    c.hline(11, 20, 29, wd[0])
    c.put(10, 28, wd[0])
    c.put(21, 28, wd[0])
    c.put(10, 27, wd[0])
    c.put(21, 27, wd[0])
    for x in range(11, 21):
        c.put(x, 27, strw[4] if x <= 14 else strw[3] if x <= 17 else strw[1])
        c.put(x, 28, wd[4] if x <= 13 else wd[3] if x <= 16 else wd[2] if x <= 18 else wd[1])

    # 3. Side rattle cords & bronze poppy-seed striker beads (left & right flanks)
    # Left rattle cord & bead
    c.put(4, 17, red[0])
    c.put(3, 17, red[4])
    c.put(2, 18, red[4])
    c.put(3, 18, red[1])
    c.put(2, 19, red[3])
    c.put(2, 20, red[1])
    # 3x3 left bead with material outline
    for bx, by in ((1, 20), (2, 20), (0, 21), (3, 21), (0, 22), (3, 22), (1, 23), (2, 23)):
        c.put(bx, by, strw[0])
    c.put(1, 21, yel[5])
    c.put(2, 21, strw[4])
    c.put(1, 22, strw[3])
    c.put(2, 22, strw[2])

    # Right rattle cord & bead
    c.put(27, 17, red[0])
    c.put(28, 17, red[3])
    c.put(29, 18, red[2])
    c.put(28, 18, red[0])
    c.put(29, 19, red[2])
    c.put(29, 20, red[0])
    for bx, by in ((29, 20), (30, 20), (28, 21), (31, 21), (28, 22), (31, 22), (29, 23), (30, 23)):
        c.put(bx, by, strw[0])
    c.put(29, 21, strw[4])
    c.put(30, 21, strw[2])
    c.put(29, 22, strw[2])
    c.put(30, 22, strw[1])

    # 4. Swollen round ochre poppy-capsule body (3/4 top dome visible at y=7..14 above front face)
    bcx, bcy = 15.5, 17.2
    brx, bry = 11.5, 10.2
    ochre_ramp = [org[1], org[2], yel[2], org[3], yel[3], yel[4], yel[5]]
    body_mask = set()

    for y in range(6, 29):
        for x in range(3, 29):
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            theta = math.atan2(y - 6.8, (x - bcx) * 0.85)
            # Subtle poppy-pod longitudinal rib swell
            rib_swell = 1.0 + 0.025 * math.cos(theta * 10.0)
            r2 = (nx * nx + ny * ny) / (rib_swell * rib_swell)
            if r2 <= 1.0:
                body_mask.add((x, y))

    for x, y in body_mask:
        is_border = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            c.put(x, y, yel[0] if (x + y < 31) else org[0])
        else:
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            # Top-left lighting + meridional poppy-capsule fluting
            theta = math.atan2(y - 6.8, (x - bcx) * 0.85)
            rib_light = 0.13 * math.sin(theta * 10.0)
            lit = (-0.54 * nx - 0.62 * ny + 0.57 * nz) + rib_light
            idx = int((lit + 0.55) / 1.50 * len(ochre_ramp))
            idx = max(0, min(len(ochre_ramp) - 1, idx))
            c.put(x, y, ochre_ramp[idx])

    # 5. Forward-facing drumhead with taut cream hide & studded bronze/wood hoop (y=13..26)
    hcx, hcy = 15.5, 20.1
    hrx, hry = 7.3, 6.5
    irx, iry = 5.7, 5.0

    for y in range(13, 28):
        for x in range(7, 25):
            dx = (x - hcx) / hrx
            dy = (y - hcy) / hry
            d_outer = dx * dx + dy * dy
            idx_in = ((x - hcx) / irx) ** 2 + ((y - hcy) / iry) ** 2

            if idx_in <= 1.0:
                # Stretched cream hide with top-left illumination & rim tension shading
                hx = (x - hcx) / irx
                hy = (y - hcy) / iry
                if idx_in > 0.76 and (hx < -0.15 or hy < -0.15):
                    # Subtle recessed tuck under upper-left rim
                    c.put(x, y, crm[3])
                else:
                    hlit = -0.55 * hx - 0.55 * hy + 0.45 * (1.0 - 0.35 * idx_in)
                    if hlit > 0.62:
                        c.put(x, y, crm[6])
                    elif hlit > 0.32:
                        c.put(x, y, crm[5])
                    elif hlit > 0.02:
                        c.put(x, y, crm[4])
                    elif hlit > -0.28:
                        c.put(x, y, crm[3])
                    else:
                        c.put(x, y, crm[2])
            elif d_outer <= 1.0:
                # Framed drumhead rim collar
                if d_outer > 0.84:
                    c.put(x, y, cha[0] if (x + y > 35) else cha[1])
                elif idx_in < 1.24:
                    c.put(x, y, crm[0] if (x + y > 35) else crm[1])
                else:
                    lit_r = -(x - hcx) / hrx - (y - hcy) / hry
                    c.put(x, y, cha[5] if lit_r > 0.5 else cha[4] if lit_r > -0.1 else cha[2])

    # Bronze tack studs around the drumhead rim
    for i in range(10):
        ang = (2.0 * math.pi * i) / 10.0 + 0.15
        tx = int(round(hcx + 6.4 * math.cos(ang)))
        ty = int(round(hcy + 5.7 * math.sin(ang)))
        c.put(tx, ty, yel[5] if (tx + ty < 34) else strw[4] if (tx + ty < 39) else strw[2])

    # Subtle painted poppy-seed ring motif in center of cream hide
    for px, py, pcol in (
        (15, 19, org[3]),
        (16, 19, org[2]),
        (14, 20, org[3]),
        (17, 20, crm[2]),
        (15, 21, crm[2]),
        (16, 21, org[2]),
        (15, 20, red[3]),
        (16, 20, crm[5]),
    ):
        c.put(px, py, pcol)

    # 6. Scalloped bronze crown atop the poppy capsule (clear 3/4 top plane at y=2..9)
    ccx, ccy = 15.5, 5.2
    crx, cry = 8.4, 3.0
    crown_top = set()

    for y in range(1, 10):
        for x in range(5, 27):
            dx = (x - ccx) / crx
            dy = (y - ccy) / cry
            dist = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            # 8 distinct rounded scallop lobes around perimeter
            lobe_r = 1.0 + 0.16 * math.cos(8.0 * theta)
            if dist <= lobe_r:
                crown_top.add((x, y))

    # Cast shadow of overhanging scalloped crown onto upper ochre capsule dome
    for x, y in crown_top:
        if y >= 5 and (x, y + 2) in body_mask:
            c.put(x, y + 2, org[0] if x > 14 else org[1])

    # 1px vertical front rim thickness of scalloped bronze crown
    for x, y in sorted(crown_top, key=lambda p: p[1]):
        if y >= 4 and (x, y + 1) not in crown_top:
            c.put(x, y + 1, strw[0] if (x > 19 or (x, y + 2) not in crown_top) else strw[1])

    # Top plane of scalloped bronze crown with radiating poppy-stigma grooves
    for x, y in crown_top:
        is_edge = any((x + dx, y + dy) not in crown_top for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, strw[0])
        else:
            dx = (x - ccx) / crx
            dy = (y - ccy) / cry
            theta = math.atan2(dy, dx)
            # Radiating dark bronze grooves aligned with the 8 scallop notches
            notch_align = math.cos(8.0 * theta)
            dist = math.hypot(dx, dy)
            if notch_align < -0.62 and dist > 0.28:
                c.put(x, y, strw[1])
            else:
                clit = -0.55 * dx - 0.65 * dy + 0.12 * notch_align
                if clit > 0.35:
                    c.put(x, y, strw[5])
                elif clit > 0.05:
                    c.put(x, y, strw[4])
                elif clit > -0.28:
                    c.put(x, y, strw[3])
                else:
                    c.put(x, y, strw[2])

    # Central raised bronze finial button on top of the poppy crown
    c.put(15, 4, yel[5])
    c.put(16, 4, strw[4])
    c.put(15, 5, strw[4])
    c.put(16, 5, strw[1])

    return c.img


def draw_folded_hands_lily_planter() -> Image.Image:
    """32x48: Two cupped terracotta hands form a footed planter, 3 white lily trumpets above fingertips, both wrists at base."""
    c = PixelCanvas(32, 48)
    brk = PAL["brick"]
    aka = PAL["aka"]
    sol = PAL["soil"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    wht = PAL["white"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under footed base
    for y in range(44, 47):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            dy = (y - 45.3) / 1.6
            d2 = dx * dx + dy * dy
            if d2 <= 0.55:
                c.put(x, y, asp[0])
            elif d2 <= 1.0:
                c.put(x, y, asp[1])

    # 2. Molded terracotta foot plinth at base (y=42..45, x=6..25)
    c.hline(7, 24, 45, brk[0])
    c.vline(6, 43, 44, brk[0])
    c.vline(25, 43, 44, brk[0])
    c.put(7, 42, brk[0])
    c.put(24, 42, brk[0])
    for x in range(8, 24):
        c.put(x, 42, brk[5] if x <= 12 else brk[3] if x <= 18 else brk[2])
    c.put(15, 42, brk[0])
    c.put(16, 42, brk[0])

    for x in range(7, 25):
        c.put(x, 43, aka[7] if x <= 9 else brk[6] if x <= 13 else brk[4] if x <= 18 else brk[3] if x <= 22 else brk[1])
        c.put(x, 44, brk[5] if x <= 11 else brk[4] if x <= 16 else brk[2] if x <= 21 else brk[1])
    # Subtle center indentation on plinth matching wrist separation above
    c.put(15, 43, brk[2])
    c.put(16, 43, brk[1])
    c.put(15, 44, brk[1])
    c.put(16, 44, brk[1])

    # 3. Both cylindrical terracotta wrists clearly separated at base (y=36..41)
    # Left wrist (x=8..14) and Right wrist (x=17..23) with a clean 2px gap at x=15..16
    for y in range(36, 42):
        # Left wrist
        c.put(8, y, brk[0])
        c.put(9, y, brk[5])
        c.put(10, y, brk[6])
        c.put(11, y, brk[5])
        c.put(12, y, brk[4])
        c.put(13, y, brk[2])
        c.put(14, y, brk[0])
        # Right wrist
        c.put(17, y, brk[0])
        c.put(18, y, brk[4])
        c.put(19, y, brk[5])
        c.put(20, y, brk[3])
        c.put(21, y, brk[2])
        c.put(22, y, brk[1])
        c.put(23, y, brk[0])

    # Subtle carved wrist tendon/cuff crease at y=39
    for x, col in ((9, brk[4]), (10, brk[5]), (11, brk[4]), (12, brk[3]), (13, brk[1])):
        c.put(x, 39, col)
    for x, col in ((18, brk[3]), (19, brk[4]), (20, brk[2]), (21, brk[1]), (22, brk[1])):
        c.put(x, 39, col)

    # Arch bridge where the heels of both palms meet at y=36
    c.put(15, 36, brk[0])
    c.put(16, 36, brk[0])

    # 4. 3/4 Top plane of planter cavity: back palm rims & dark potting soil (y=17..23)
    for y in range(18, 24):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.0
            dy = (y - 20.6) / 2.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78 and y <= 20:
                    c.put(x, y, brk[0] if y == 18 else brk[3])
                else:
                    c.put(x, y, sol[3] if (x < 12 and (x + y) % 3 == 0) else sol[2] if x < 15 else sol[1] if x < 20 else sol[0])

    # Bits of green temple moss on the soil surface
    for mx, my, mcol in ((8, 20, mos[3]), (9, 20, mos[2]), (10, 21, mos[2]), (21, 20, mos[1]), (22, 21, mos[1])):
        c.put(mx, my, mcol)

    # 5. Arching green lily leaves & central stems rising out of the cupped soil
    # Far-left arching leaf (stays above left thumb tip)
    left_leaf = [
        "..oooo....",
        ".o5543oo..",
        "o6532211o.",
        "o4o.oo211o",
        ".o....oo1o",
    ]
    leaf_legend = {
        "o": fol[0],
        "1": fol[1],
        "2": fol[2],
        "3": fol[3],
        "4": fol[4],
        "5": fol[5],
        "6": fol[6],
    }
    c.stamp_grid(0, 16, left_leaf, leaf_legend)

    # Far-right arching leaf (stays above right thumb tip)
    right_leaf = [
        "....oooo..",
        "..oo4432o.",
        ".o3322112o",
        "o21oo.o11o",
        "o1oo....o.",
    ]
    c.stamp_grid(22, 17, right_leaf, leaf_legend)

    # Central stems & inner foliage crown behind the three lily trumpets
    for y in range(9, 21):
        for x in range(9, 23):
            dx = abs(x - 15.5)
            if dx <= 5.5 - (20 - y) * 0.25:
                c.put(x, y, fol[1] if x > 17 else fol[2] if x > 13 else fol[3])

    # High pointed leaf tips peeking out behind the top-center lily
    for lx, ly, lcol in (
        (7, 4, fol[0]), (8, 4, fol[0]), (8, 5, fol[5]), (9, 5, fol[4]), (8, 6, fol[0]), (9, 6, fol[3]),
        (23, 4, fol[0]), (24, 4, fol[0]), (22, 5, fol[3]), (23, 5, fol[4]), (22, 6, fol[2]), (23, 6, fol[0]),
        (14, 12, fol[4]), (15, 13, fol[4]), (15, 14, fol[3]), (15, 15, fol[3]), (15, 16, fol[4]), (15, 17, fol[3]),
        (16, 13, fol[2]), (16, 14, fol[2]), (16, 15, fol[2]), (16, 16, fol[2]), (16, 17, fol[1]),
    ):
        c.put(lx, ly, lcol)

    # 6. Two sculpted cupped terracotta hands & 8 distinct fingers (y=19..35, x=4..27)
    # Lower palms tapering smoothly from knuckles (y=28, x=4..27) down to both wrists (y=35, x=8..23)
    palm_spans = {
        28: (4, 15, 16, 27),
        29: (4, 15, 16, 27),
        30: (4, 15, 16, 27),
        31: (5, 15, 16, 26),
        32: (5, 15, 16, 26),
        33: (6, 15, 16, 25),
        34: (7, 15, 16, 24),
        35: (8, 14, 17, 23),
    }
    for y, (l0, l1, r0, r1) in palm_spans.items():
        # Left palm
        c.put(l0, y, brk[0])
        for x in range(l0 + 1, l1 + 1):
            rel = (x - l0) / max(1, (l1 - l0))
            if x == l1:
                c.put(x, y, brk[1] if y >= 32 else brk[2])
            elif rel < 0.28:
                c.put(x, y, brk[6])
            elif rel < 0.58:
                c.put(x, y, brk[5])
            elif rel < 0.82:
                c.put(x, y, brk[4])
            else:
                c.put(x, y, brk[3])

        # Right palm
        c.put(r1, y, brk[0])
        for x in range(r0, r1):
            rel = (x - r0) / max(1, (r1 - r0))
            if x == r0:
                c.put(x, y, brk[0] if y >= 31 else brk[1])
            elif rel < 0.30:
                c.put(x, y, brk[4])
            elif rel < 0.58:
                c.put(x, y, brk[3])
            elif rel < 0.82:
                c.put(x, y, brk[2])
            else:
                c.put(x, y, brk[1])

        if y == 35:
            c.put(15, y, brk[0])
            c.put(16, y, brk[0])

    # Four cupped fingers on Left Hand (x=4..6, 7..9, 10..12, 13..15)
    left_fingers = [
        (4, 22, True),   # Outer left thumb/finger
        (7, 20, False),  # Left index/middle
        (10, 19, False), # Left tall middle/ring
        (13, 21, False), # Left inner pinky
    ]
    for x0, y_top, is_outer in left_fingers:
        # Rounded fingertip outline
        c.put(x0 + 1, y_top, brk[0])
        c.put(x0, y_top + 1, brk[0])
        c.put(x0 + 2, y_top + 1, brk[0] if x0 == 13 else brk[1])

        for y in range(y_top + 1, 29):
            # Left column of finger
            if is_outer:
                c.put(x0, y, brk[0])
            elif y > y_top + 1:
                c.put(x0, y, brk[6] if y < 26 else brk[5])

            # Center ridge + pale clay fingernail accent + subtle knuckle dip
            if y == y_top + 1:
                c.put(x0 + 1, y, aka[7])
            elif y == 25:
                c.put(x0 + 1, y, brk[4])
            else:
                c.put(x0 + 1, y, brk[6] if x0 < 13 else brk[5])

            # Right groove between fingers
            if y > y_top + 1:
                c.put(x0 + 2, y, brk[1] if x0 == 13 else brk[2])

    # Four cupped fingers on Right Hand (x=16..18, 19..21, 22..24, 25..27)
    right_fingers = [
        (16, 21, False), # Right inner pinky
        (19, 19, False), # Right tall ring/middle
        (22, 20, False), # Right middle/index
        (25, 22, True),  # Outer right thumb/finger
    ]
    for x0, y_top, is_outer in right_fingers:
        c.put(x0 + 1, y_top, brk[0])
        c.put(x0, y_top + 1, brk[0] if x0 == 16 else brk[1])
        c.put(x0 + 2, y_top + 1, brk[0])

        for y in range(y_top + 1, 29):
            # Left edge of finger
            if y > y_top + 1:
                c.put(x0, y, brk[0] if (x0 == 16 and y >= 25) else brk[1] if x0 == 16 else brk[4])

            # Center ridge + nail highlight + knuckle shading
            if y == y_top + 1:
                c.put(x0 + 1, y, brk[6] if x0 < 25 else brk[5])
            elif y == 25:
                c.put(x0 + 1, y, brk[2])
            else:
                c.put(x0 + 1, y, brk[4] if x0 < 25 else brk[3])

            # Right column / outer outline
            if is_outer:
                c.put(x0 + 2, y, brk[0])
            elif y > y_top + 1:
                c.put(x0 + 2, y, brk[1])

    # 7. Three broad white lily trumpets rising above the fingertips (y=1..18)
    lily_legend = {
        "o": wht[0],
        "1": wht[1],
        "2": wht[2],
        "3": wht[3],
        "4": wht[4],
        "5": wht[5],
        "6": wht[6],
        "g": mos[4],
        "G": mos[5],
        "y": yel[5],
        "a": org[4],
        "A": org[3],
        "f": fol[3],
        "F": fol[1],
    }

    # Lily 1: Tall top-center broad white lily trumpet (13x12 at x=9, y=1)
    lily_top = [
        "..oo..o..oo..",
        ".o66oo6oo54o.",
        ".o655654543o.",
        "oo556G5G432oo",
        "o665gaAag442o",
        "o544gGyag331o",
        "oo354gGg431oo",
        ".o654o4o432o.",
        ".oo5o432o2oo.",
        "...o43221o...",
        "....o321o....",
        ".....fFF.....",
    ]
    c.stamp_grid(9, 1, lily_top, lily_legend)

    # Lily 2: Left broad white lily trumpet angled 3/4 top-left (12x11 at x=1, y=8)
    lily_left = [
        "...oo..oo...",
        "..o66oo65o..",
        ".o66556544o.",
        "oo65Gga543oo",
        "o655gaAy432o",
        "oo544gGg321o",
        ".o65443332oo",
        ".oo4o432321o",
        "....oo34321o",
        "......o321fo",
        ".......ofFo.",
    ]
    c.stamp_grid(1, 8, lily_left, lily_legend)

    # Lily 3: Right broad white lily trumpet angled 3/4 top-right (12x11 at x=19, y=8)
    lily_right = [
        "...oo..oo...",
        "..o65oo53o..",
        ".o65445432o.",
        "oo54agG432oo",
        "o543yAag321o",
        "o443gGg321oo",
        "oo43333321o.",
        "o432323o2oo.",
        "o43221oo....",
        "of321o......",
        ".ofFo.......",
    ]
    c.stamp_grid(19, 8, lily_right, lily_legend)

    return c.img


def verify_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-split-reed-incense-box", (32, 16), draw_split_reed_incense_box),
        ("fa-temple-poppy-seed-rattle-drum", (32, 32), draw_poppy_seed_rattle_drum),
        ("fa-temple-folded-hands-lily-planter", (32, 48), draw_folded_hands_lily_planter),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        verify_sprite(img, sprite_id, expected_size)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()