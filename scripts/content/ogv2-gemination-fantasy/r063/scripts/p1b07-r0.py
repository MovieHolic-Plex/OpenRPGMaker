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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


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

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def stamp_rows(self, x0, y0, rows, ramp):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.set(x0 + dx, y0 + dy, ramp[int(ch)])


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_cherrywood_puppet_chest():
    c = Canvas(32, 32)
    aka = PAL["aka"]
    dw = PAL["darkwood"]
    yel = PAL["yellow"]
    red = PAL["red"]
    fol = PAL["foliage"]
    crm = PAL["cream"]
    tel = PAL["teal"]
    pnk = PAL["pink"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the chest
    c.hline(3, 28, 29, ink[0])
    c.set(2, 29, ink[1])
    c.set(29, 29, ink[1])
    c.hline(4, 27, 30, ink[0])
    c.set(3, 30, ink[1])
    c.set(28, 30, ink[1])

    # 2. Propped-open cherrywood lid in 3/4 view (y=2..11, x=2..29)
    # Visible foreshortened top surface of tilted lid (y=2..7)
    c.hline(4, 27, 2, aka[0])
    c.set(3, 3, aka[0])
    c.set(28, 3, aka[0])
    c.hline(4, 18, 3, aka[6])
    c.hline(19, 27, 3, aka[5])

    for y in range(4, 8):
        c.set(2, y, aka[0])
        c.set(29, y, aka[0])
        # Left & right lid frame stiles
        c.set(3, y, aka[6] if y < 7 else aka[7])
        c.set(4, y, aka[5])
        c.set(27, y, aka[4])
        c.set(28, y, aka[3])

    # Recessed lid top wood panel (x=5..26, y=4..6)
    c.hline(5, 26, 4, aka[2])
    c.hline(5, 16, 5, aka[5])
    c.hline(17, 23, 5, aka[4])
    c.hline(24, 26, 5, aka[3])
    c.hline(7, 12, 5, aka[6])
    c.hline(5, 15, 6, aka[4])
    c.hline(16, 26, 6, aka[3])

    # Front rail top plane of tilted lid (y=7)
    c.hline(5, 12, 7, aka[7])
    c.hline(13, 20, 7, aka[6])
    c.hline(21, 26, 7, aka[5])

    # Thick front lip of raised lid (y=8..9)
    c.set(2, 8, aka[0])
    c.set(29, 8, aka[0])
    c.hline(3, 15, 8, aka[4])
    c.hline(16, 25, 8, aka[3])
    c.hline(26, 28, 8, aka[2])
    c.hline(3, 28, 9, aka[0])

    # Visible recessed underside of open lid sloping down to back hinge (y=10..11)
    for y in (10, 11):
        c.set(3, y, aka[0])
        c.set(28, y, aka[0])
        c.hline(4, 27, y, aka[1] if y == 10 else dw[1])

    # 3. Open chest lower box cavity & 3/4 rim (y=12..17)
    c.rect(5, 12, 26, 15, dw[0])
    c.hline(5, 26, 12, dw[2])
    c.hline(5, 26, 13, dw[1])

    # Small puppet peeking inside left side of open chest cavity (x=6..15, y=12..15)
    # Puppet wooden head
    c.rect(7, 12, 10, 15, crm[4])
    c.hline(7, 9, 12, crm[5])
    c.set(7, 13, crm[5])
    c.set(10, 14, crm[3])
    c.set(10, 15, crm[2])
    c.set(8, 13, ink[0])
    c.set(10, 13, ink[0])
    c.set(9, 14, red[3])
    # Pointed puppet cap & cloth collar
    c.set(11, 13, pnk[4])
    c.set(11, 14, pnk[3])
    c.set(11, 15, pnk[2])
    c.rect(12, 13, 14, 15, tel[3])
    c.hline(12, 13, 13, tel[4])
    c.set(14, 15, tel[2])
    c.set(15, 14, crm[5])

    # Left & right thick cherrywood box side walls (3/4 top rim plane)
    for y in range(12, 17):
        c.set(2, y, aka[0])
        c.set(3, y, aka[6])
        c.set(4, y, aka[5])
        c.set(27, y, aka[4])
        c.set(28, y, aka[3])
        c.set(29, y, aka[0])
    c.hline(3, 28, 12, aka[3])
    c.set(2, 12, aka[0])
    c.set(29, 12, aka[0])

    # Front rim top surface of chest box (y=16..17)
    c.set(2, 16, aka[0])
    c.set(29, 16, aka[0])
    c.hline(3, 16, 16, aka[6])
    c.hline(17, 28, 16, aka[5])
    c.set(2, 17, aka[0])
    c.set(29, 17, aka[0])
    c.hline(3, 15, 17, aka[4])
    c.hline(16, 28, 17, aka[3])

    # 4. Scalloped front face & corner feet (y=18..29)
    # Main front wood body fill
    for y in range(18, 27):
        c.set(2, y, aka[0])
        c.set(29, y, aka[0])
        c.set(3, y, aka[5])
        c.hline(4, 15, y, aka[4])
        c.hline(16, 26, y, aka[3])
        c.set(27, y, aka[2])
        c.set(28, y, aka[2])

    # Subtle cherrywood grain streaks on front panel
    c.hline(5, 11, 21, aka[5])
    c.hline(13, 18, 22, aka[5])
    c.hline(14, 21, 24, aka[2])
    c.hline(6, 12, 25, aka[3])

    # Carved scalloped upper frieze across front face (4 rounded scallops across x=4..27)
    for sx in (4, 10, 16, 22):
        lit = aka[6] if sx < 16 else aka[5]
        mid = aka[5] if sx < 16 else aka[4]
        c.hline(sx, sx + 5, 18, lit)
        c.hline(sx + 1, sx + 4, 19, mid)
        c.set(sx, 19, aka[1])
        c.set(sx + 5, 19, aka[1])
        c.hline(sx + 1, sx + 4, 20, aka[1])

    # Corner bun feet (left x=3..6, right x=25..28, y=26..29)
    # Left foot
    c.set(2, 27, aka[0])
    c.set(2, 28, aka[0])
    c.hline(3, 6, 27, aka[4])
    c.set(3, 27, aka[5])
    c.set(6, 27, aka[2])
    c.hline(3, 6, 28, aka[3])
    c.set(3, 28, aka[4])
    c.set(6, 28, aka[1])
    c.set(7, 28, aka[0])
    c.hline(3, 6, 29, aka[0])

    # Right foot
    c.set(29, 27, aka[0])
    c.set(29, 28, aka[0])
    c.hline(25, 28, 27, aka[2])
    c.set(25, 27, aka[3])
    c.hline(25, 28, 28, aka[1])
    c.set(25, 28, aka[2])
    c.set(24, 28, aka[0])
    c.hline(25, 28, 29, aka[0])

    # Scalloped bottom apron silhouette (3 rounded scallops across x=7..24, y=26..28)
    for sx in (7, 13, 19):
        sh = aka[4] if sx == 7 else (aka[3] if sx == 13 else aka[2])
        hi = aka[5] if sx == 7 else (aka[4] if sx == 13 else aka[3])
        # Cusp arches up at sx and sx+5
        c.set(sx, 26, aka[2])
        c.set(sx + 5, 26, aka[2])
        c.set(sx, 27, aka[0])
        c.set(sx + 5, 27, aka[0])
        # Scallop belly dips down at sx+1..sx+4
        c.hline(sx + 1, sx + 4, 26, hi)
        c.hline(sx + 1, sx + 4, 27, sh)
        c.hline(sx + 1, sx + 4, 28, aka[0])

    # 5. Thick wooden star propping open the lid on the right (x=16..27, y=7..16)
    star_rows = [
        ".....0......",
        "....0510....",
        "...054310...",
        "00055443300.",
        ".0544433210.",
        "..04433210..",
        "..043332210.",
        ".0432003210.",
        ".0320..02110",
        ".000....000.",
    ]
    c.stamp_rows(16, 7, star_rows, yel)
    # Small contact shadow under star tips on the wooden rim
    c.set(20, 16, aka[2])
    c.set(27, 16, aka[2])

    # 6. Two large red cherry pulls projecting from the scalloped front
    for cx in (7, 19):
        # Drop shadow cast onto cherrywood front to show projection
        for dy in range(1, 6):
            c.set(cx + 5, 20 + dy, aka[1])
            if 2 <= dy <= 4:
                c.set(cx + 6, 20 + dy, aka[1] if cx == 19 else aka[2])
        c.hline(cx + 2, cx + 4, 26, aka[0])

        # Green stem mount & tiny cherry leaf at top of pull
        c.set(cx + 2, 19, fol[1])
        c.set(cx + 3, 19, fol[4])
        c.set(cx + 4, 18, fol[5])
        c.set(cx + 4, 19, fol[3])
        c.set(cx + 5, 19, fol[1])

        # Large 6x6 glossy red cherry sphere (cx..cx+5, y=20..25)
        cherry_rows = [
            ".00.0.",
            "043230",
            "054320",
            "043320",
            "032210",
            ".0000.",
        ]
        c.stamp_rows(cx, 20, cherry_rows, red)
        # Stem cleft dimple & bright gloss dot
        c.set(cx + 3, 20, fol[2])
        c.set(cx + 1, 21, pnk[5])

    return c.img


def draw_hazelnut_sewing_cabinet():
    c = Canvas(32, 48)
    cha = PAL["cha"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    dw = PAL["darkwood"]
    stw = PAL["straw"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    pnk = PAL["pink"]
    crm = PAL["cream"]
    blu = PAL["blue"]
    yel = PAL["yellow"]
    tel = PAL["teal"]
    red = PAL["red"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under leafy foot and under swung-open shell door
    c.hline(5, 23, 46, ink[0])
    c.set(4, 46, ink[1])
    c.set(24, 46, ink[1])
    c.hline(3, 25, 45, ink[0])
    c.set(2, 45, ink[1])
    c.hline(25, 28, 44, ink[1])
    c.hline(26, 28, 45, ink[0])

    # 2. Sculpted leafy foot pedestal (y=37..45, x=2..25)
    # Back-left and back-right leaves
    for x in range(3, 9):
        c.set(x, 38, fol[0])
        c.set(x, 39, fol[4])
        c.set(x, 40, fol[3])
        c.set(x, 41, fol[0])
    c.set(2, 39, fol[0])
    c.set(2, 40, fol[0])
    c.set(4, 39, fol[5])

    for x in range(19, 25):
        c.set(x, 38, fol[0])
        c.set(x, 39, fol[3])
        c.set(x, 40, fol[2])
        c.set(x, 41, fol[0])
    c.set(25, 39, fol[0])
    c.set(25, 40, fol[0])

    # Broad front-left spreading hazelnut leaf (x=3..13, y=40..45)
    fl_rows = [
        "....0000000",
        "..005655440",
        ".0565454430",
        "06545443320",
        "0221221110.",
        ".000.0000..",
    ]
    c.stamp_rows(3, 40, fl_rows, fol)

    # Broad front-right spreading hazelnut leaf (x=14..24, y=40..45)
    fr_rows = [
        "0000000....",
        "044454300..",
        "0344353320.",
        "02332432210",
        ".0111211100",
        "..0000.000.",
    ]
    c.stamp_rows(14, 40, fr_rows, fol)

    # Center clasping bract tip cradling the nut point (x=11..16, y=39..44)
    ct_rows = [
        ".0000.",
        "045430",
        "045320",
        "034320",
        ".0320.",
        "..00..",
    ]
    c.stamp_rows(11, 39, ct_rows, mos)

    # 3. Tall hazelnut-shaped cabinet body (y=15..39, centered at cx=13.5)
    # Taper profile (x_left, x_right) per y
    shell_bounds = {}
    for y in range(15, 40):
        if y <= 21:
            xl, xr = 3, 24
        elif y <= 26:
            xl, xr = 4, 23
        elif y <= 30:
            xl, xr = 5, 22
        elif y <= 34:
            xl, xr = 6, 21
        elif y <= 36:
            xl, xr = 7, 20
        elif y <= 38:
            xl, xr = 8, 19
        else:
            xl, xr = 10, 17
        shell_bounds[y] = (xl, xr)
        c.set(xl, y, cha[0])
        c.set(xr, y, cha[0])
        for x in range(xl + 1, xr):
            # Smooth rounded hazelnut shell shading + vertical striations
            t = (x - xl) / max(1, (xr - xl))
            if t < 0.16:
                col = cha[6] if y < 27 else cha[5]
            elif t < 0.32:
                col = cha[7] if (y < 24 and x % 2 == 1) else cha[5]
            elif t < 0.55:
                col = cha[4] if x % 3 != 0 else cha[5]
            elif t < 0.78:
                col = cha[3]
            else:
                col = cha[2]
            c.set(x, y, col)

    c.hline(10, 17, 39, cha[0])
    c.hline(9, 18, 38, cha[1])
    c.set(8, 38, cha[0])
    c.set(19, 38, cha[0])

    # 4. Cabinet opening revealing broad shelves of folded cloth (y=16..36)
    for y in range(16, 37):
        xl, xr = shell_bounds[y]
        ox0 = 8 if y < 34 else 9
        ox1 = xr - 2
        if y == 16:
            c.hline(ox0, ox1, y, cha[1])
        elif y == 36:
            c.hline(ox0, ox1, y, ced[0])
        else:
            c.set(ox0 - 1, y, cha[2])
            c.set(ox0, y, dw[1])
            c.hline(ox0 + 1, ox1, y, dw[0])

    # Broad wooden shelves at y=22, y=29, y=35
    c.hline(8, 22, 22, ced[4])
    c.hline(17, 22, 22, ced[3])
    c.hline(9, 22, 23, dw[1])

    c.hline(8, 21, 29, ced[4])
    c.hline(16, 21, 29, ced[3])
    c.hline(9, 20, 30, dw[1])

    c.hline(9, 19, 35, ced[3])
    c.hline(15, 19, 35, ced[2])

    # Shelf 1 folded cloth stacks (y=18..21): Rose Pink (left) & Warm Cream (right)
    # Pink stack (x=9..14, y=18..21) - 3/4 top plane + horizontal U-fold
    c.hline(9, 14, 18, pnk[5])
    c.hline(9, 14, 19, pnk[4])
    c.hline(10, 13, 19, pnk[2])
    c.hline(9, 14, 20, pnk[4])
    c.set(14, 20, pnk[3])
    c.hline(9, 14, 21, pnk[2])
    c.set(9, 20, pnk[3])

    # Cream stack (x=15..21, y=18..21)
    c.hline(15, 20, 18, crm[6])
    c.set(21, 18, crm[4])
    c.hline(15, 21, 19, crm[5])
    c.hline(16, 20, 19, crm[3])
    c.hline(15, 21, 20, crm[5])
    c.set(21, 20, crm[3])
    c.hline(15, 21, 21, crm[3])

    # Shelf 2 folded cloth stacks (y=24..28): Broad Blue bolt (left) & Golden Yellow (right)
    # Blue folded cloth stack (x=9..15, y=24..28) + tiny corner drape at y=29
    c.hline(9, 15, 24, blu[5])
    c.hline(9, 15, 25, blu[4])
    c.hline(10, 14, 26, blu[2])
    c.set(9, 26, blu[4])
    c.set(15, 26, blu[3])
    c.hline(9, 15, 27, blu[4])
    c.hline(9, 15, 28, blu[2])
    c.set(11, 29, blu[3])
    c.set(12, 29, blu[2])

    # Golden yellow folded cloth stack (x=16..20, y=25..28)
    c.hline(16, 20, 25, yel[5])
    c.hline(16, 20, 26, yel[4])
    c.hline(17, 19, 27, yel[2])
    c.set(16, 27, yel[3])
    c.set(20, 27, yel[3])
    c.hline(16, 20, 28, yel[3])

    # Shelf 3 folded cloth stacks (y=31..34): Teal (left) & Coral Red (right)
    c.hline(9, 14, 31, tel[5])
    c.hline(9, 14, 32, tel[4])
    c.hline(10, 13, 33, tel[2])
    c.set(9, 33, tel[3])
    c.set(14, 33, tel[3])
    c.hline(9, 14, 34, tel[3])

    c.hline(15, 19, 31, red[5])
    c.hline(15, 19, 32, red[4])
    c.hline(16, 18, 33, red[2])
    c.set(15, 33, red[3])
    c.set(19, 33, red[3])
    c.hline(15, 19, 34, red[3])

    # 5. Swung-aside curved hazelnut shell door panel on the right (x=21..30, y=15..36)
    for y in range(15, 37):
        if y == 15:
            dx0, dx1 = 24, 27
        elif y == 16:
            dx0, dx1 = 23, 29
        elif y <= 24:
            dx0, dx1 = 22, 30
        elif y <= 29:
            dx0, dx1 = 21, 29
        elif y <= 33:
            dx0, dx1 = 20, 28
        elif y == 34:
            dx0, dx1 = 20, 27
        elif y == 35:
            dx0, dx1 = 20, 25
        else:
            dx0, dx1 = 21, 24

        c.set(dx0, y, cha[0])
        c.set(dx1, y, cha[0])
        if y in (15, 36):
            c.hline(dx0, dx1, y, cha[0])
        elif y == 16:
            # Visible 3/4 top rim thickness of the curved shell door
            c.hline(dx0 + 1, dx1 - 1, y, cha[6])
        else:
            for x in range(dx0 + 1, dx1):
                if x == dx1 - 1:
                    # Curved outer hazelnut shell rim
                    c.set(x, y, cha[3] if y < 27 else cha[2])
                elif x == dx0 + 1:
                    # Concave shadow near hinge
                    c.set(x, y, ced[2])
                elif x <= dx0 + 3:
                    c.set(x, y, ced[3])
                else:
                    c.set(x, y, ced[5] if y < 26 else ced[4])

    # Two small brass hinges & door latch knob
    c.set(22, 19, yel[4])
    c.set(22, 20, yel[2])
    c.set(20, 31, yel[4])
    c.set(20, 32, yel[2])
    c.set(30, 25, yel[4])
    c.set(30, 26, yel[1])

    # 6. Bumpy 3/4 top-down hazelnut cap (cupule) & stem (y=2..17, x=2..25)
    cap_spans = {
        4: (8, 19),
        5: (6, 21),
        6: (4, 23),
        7: (3, 24),
        8: (3, 24),
        9: (2, 25),
        10: (2, 25),
        11: (2, 25),
        12: (2, 25),
        13: (2, 25),
        14: (3, 24),
        15: (5, 22),
    }
    for y, (xl, xr) in cap_spans.items():
        c.set(xl, y, wd[0])
        c.set(xr, y, wd[0])
        if y == 4:
            c.hline(xl, xr, y, wd[0])
            continue
        for x in range(xl + 1, xr):
            # Top-left lit 3/4 dome shading with bumpy scale bracts
            d = (x - 8) * 0.8 + (y - 6) * 1.1
            bump = ((x * 3 + y * 5) % 4 == 0)
            crevice = ((x + y * 2) % 5 == 0)
            if d < 4.5:
                col = stw[4] if bump else (wd[5] if crevice else wd[6])
            elif d < 9.5:
                col = wd[6] if bump else (wd[3] if crevice else wd[5])
            elif d < 14.5:
                col = wd[5] if bump else (wd[2] if crevice else wd[4])
            else:
                col = wd[3] if bump else (wd[1] if crevice else wd[2])
            c.set(x, y, col)

    # Jagged leafy cupule fringe overlapping top of nut shell (y=14..17)
    fringe_tips = [4, 7, 11, 14, 18, 21, 23]
    for tx in fringe_tips:
        ty = 16 if 7 <= tx <= 20 else 15
        c.set(tx, ty - 1, wd[3] if tx < 16 else wd[2])
        c.set(tx, ty, wd[0])
        if 4 <= tx <= 22:
            c.set(tx, ty + 1, cha[1])
    c.hline(6, 21, 15, wd[2])
    for x in (6, 9, 13, 16, 20):
        c.set(x, 15, wd[0])
        c.set(x + 1, 15, wd[4] if x < 14 else wd[3])
        c.set(x + 1, 16, wd[0])

    # Recessed crown ring on the 3/4 cap dome & short woody stem (x=12..16, y=2..7)
    c.hline(12, 15, 7, wd[2])
    c.set(11, 6, wd[2])
    c.set(16, 6, wd[1])
    # Stem rising from (13..15, 6) to (14..16, 2)
    c.set(14, 2, dw[0])
    c.set(15, 2, dw[0])
    c.set(16, 2, dw[0])
    c.set(13, 3, dw[0])
    c.set(14, 3, stw[4])
    c.set(15, 3, wd[5])
    c.set(16, 3, dw[0])
    c.set(13, 4, dw[0])
    c.set(14, 4, wd[6])
    c.set(15, 4, wd[3])
    c.set(16, 4, dw[0])
    c.set(12, 5, dw[0])
    c.set(13, 5, wd[5])
    c.set(14, 5, wd[4])
    c.set(15, 5, wd[2])
    c.set(16, 5, dw[0])
    c.hline(13, 15, 6, wd[1])

    return c.img


def draw_ginkgo_floor_cushion_stack():
    c = Canvas(32, 16)
    yel = PAL["yellow"]
    fol = PAL["foliage"]
    crm = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on the floor
    c.set(1, 11, ink[1])
    c.hline(2, 5, 12, ink[0])
    c.set(6, 14, ink[1])
    c.set(18, 14, ink[0])
    c.set(29, 14, ink[1])
    c.hline(7, 28, 15, ink[0])
    c.set(5, 15, ink[1])
    c.set(6, 15, ink[1])
    c.set(29, 15, ink[1])

    # 2. Bottom cushion: thick Cream ginkgo fan staggered right & forward (x=5..30, y=6..14)
    cream_rows = [
        "......00055555544400......",
        "....005555555554434400....",
        "..0055555555555444344300..",
        ".055555555555555444344320.",
        "05555555555555554444343320",
        "04333344444333344554443320",
        "05665555555554555444443320",
        ".034444444332023333322210.",
        "..00000000000.0000000000..",
    ]
    c.stamp_rows(5, 6, cream_rows, crm)

    # 3. Middle cushion: thick Green ginkgo fan staggered left & middle (x=1..25, y=4..11)
    green_rows = [
        "......000554444443300....",
        "....0056554441114433300..",
        "..0066545444422244333320.",
        ".066554544444323443332220",
        "0565544444443434443333220",
        "0455555444344444443332210",
        "023344333202333332222110.",
        ".000000000.000000000000..",
    ]
    c.stamp_rows(1, 4, green_rows, fol)

    # 4. Top cushion: thick Golden ginkgo fan with prominent central cleft (x=5..25, y=0..8)
    gold_rows = [
        ".........000.........",
        ".......0054300.......",
        ".....00554433300.....",
        "...005544343433300...",
        ".0055434430344233300.",
        "0554444340.0333323220",
        "0455444330.0333332210",
        "023332220...022221110",
        ".0000000.....0000000.",
    ]
    c.stamp_rows(5, 0, gold_rows, yel)

    return c.img


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cherrywood-puppet-chest", (32, 32), draw_cherrywood_puppet_chest),
        ("fa-hazelnut-sewing-cabinet", (32, 48), draw_hazelnut_sewing_cabinet),
        ("fa-ginkgo-floor-cushion-stack", (32, 16), draw_ginkgo_floor_cushion_stack),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()