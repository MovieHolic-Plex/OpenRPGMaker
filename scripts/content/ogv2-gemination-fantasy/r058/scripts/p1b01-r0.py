import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x, y, ramp, idx):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = hex_to_rgba(PALETTE[ramp][idx])

    def hline(self, x1, x2, y, ramp, idx):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, ramp, idx)

    def vline(self, x, y1, y2, ramp, idx):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, ramp, idx)

    def rect(self, x1, y1, x2, y2, ramp, idx):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, ramp, idx)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at pixel index {idx}")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def draw_hammerhead_letterbox():
    # 32x48 px: Broad horizontal iron hammerhead letterbox on a short oak post,
    # raised copper lid, cream envelope showing through front slot.
    c = PixelCanvas(32, 48)

    # 1. Soft opaque contact shadow
    c.hline(7, 24, 43, "ink", 0)
    c.hline(5, 26, 44, "ink", 0)
    c.hline(8, 23, 44, "kuro", 0)
    c.hline(6, 25, 45, "ink", 0)
    c.hline(9, 22, 45, "kuro", 0)
    c.hline(9, 22, 46, "ink", 0)

    # 2. Short sturdy oak post (x=11..20, y=28..42)
    c.rect(11, 28, 20, 42, "wood", 0)
    post_shades = [5, 6, 5, 5, 4, 4, 3, 2]  # x=12..19
    for i, s in enumerate(post_shades):
        x = 12 + i
        c.vline(x, 29, 41, "wood", s)
    # Shadow cast under hammerhead onto post top
    c.hline(12, 19, 29, "wood", 1)
    c.hline(12, 15, 30, "wood", 3)
    c.hline(16, 19, 30, "wood", 2)
    # Oak grain lines and knot
    c.vline(13, 35, 39, "wood", 5)
    c.vline(14, 31, 35, "wood", 4)
    c.vline(16, 36, 40, "wood", 3)
    c.vline(18, 32, 37, "wood", 2)
    c.px(15, 35, "wood", 2)
    c.px(15, 34, "wood", 6)

    # 3. Forged iron post base collar (x=9..22, y=41..44)
    c.hline(10, 21, 41, "kuro", 0)
    c.rect(9, 42, 22, 43, "kuro", 0)
    c.hline(10, 21, 44, "kuro", 0)
    c.hline(10, 14, 41, "kuro", 4)
    c.hline(15, 18, 41, "kuro", 3)
    c.hline(19, 21, 41, "kuro", 2)
    c.px(10, 41, "kuro", 0)
    c.px(21, 41, "kuro", 0)
    for y in (42, 43):
        c.hline(10, 13, y, "kuro", 3 if y == 42 else 2)
        c.hline(14, 17, y, "kuro", 2)
        c.hline(18, 21, y, "kuro", 1)
    c.px(11, 42, "kuro", 6)
    c.px(20, 42, "kuro", 4)

    # 4. Iron neck socket collar under hammerhead (x=10..21, y=26..28)
    c.rect(10, 26, 21, 28, "steel", 0)
    c.hline(11, 14, 27, "steel", 4)
    c.hline(15, 18, 27, "steel", 3)
    c.hline(19, 20, 27, "steel", 2)
    c.px(12, 27, "steel", 5)
    c.px(19, 27, "steel", 4)

    # 5. Broad horizontal iron hammerhead
    # 5a. Central mail chamber (x=7..23, y=10..26)
    c.rect(7, 10, 23, 26, "steel", 0)
    # Top plane of chamber (y=11..16)
    c.rect(8, 11, 22, 15, "steel", 4)
    c.rect(8, 11, 11, 15, "steel", 5)
    c.rect(19, 11, 22, 15, "steel", 3)
    # Bright front top bevel at y=16
    c.hline(8, 14, 16, "steel", 6)
    c.hline(15, 19, 16, "steel", 5)
    c.hline(20, 22, 16, "steel", 4)
    # Front face of chamber (y=17..25)
    for y in range(17, 26):
        c.hline(8, 12, y, "steel", 4 if y < 22 else 3)
        c.hline(13, 18, y, "steel", 3 if y < 23 else 2)
        c.hline(19, 22, y, "steel", 2 if y < 24 else 1)
    c.hline(8, 22, 25, "steel", 1)
    # Corner rivets on chamber front
    c.px(8, 17, "steel", 5)
    c.px(22, 17, "steel", 4)
    c.px(8, 24, "steel", 4)
    c.px(22, 24, "steel", 2)

    # 5b. Left hammerhead neck (x=6, y=11..25) & heavy chamfered maul face (x=1..5, y=9..27)
    c.vline(6, 11, 25, "steel", 0)
    c.vline(6, 12, 15, "steel", 4)
    c.px(6, 16, "steel", 5)
    c.vline(6, 17, 24, "steel", 2)

    # Left striking block (octagonal/chamfered silhouette x=1..5, y=9..27)
    c.hline(2, 5, 9, "steel", 0)
    c.rect(1, 10, 5, 26, "steel", 0)
    c.hline(2, 5, 27, "steel", 0)
    # Top plane of striking block (y=10..15)
    c.rect(2, 10, 4, 14, "steel", 5)
    c.hline(2, 4, 10, "steel", 6)
    c.px(2, 11, "steel", 6)
    c.hline(2, 4, 15, "steel", 6)
    c.vline(5, 10, 15, "steel", 3)
    # Front face of striking block (y=16..26)
    for y in range(16, 27):
        sh = 4 if y < 20 else (3 if y < 24 else 2)
        c.hline(2, 4, y, "steel", sh)
    c.vline(2, 16, 22, "steel", 5)
    c.vline(5, 16, 25, "steel", 1)
    c.hline(2, 4, 26, "steel", 1)
    # Forged dwarven groove across maul block
    c.hline(2, 4, 21, "steel", 2)

    # 5c. Right hammer peen collar & tapered blunt wedge (x=23..30, y=10..26)
    # Collar band at x=23..24
    c.rect(23, 10, 24, 26, "steel", 0)
    c.rect(23, 11, 24, 15, "steel", 4)
    c.hline(23, 24, 16, "steel", 5)
    c.rect(23, 17, 24, 22, "steel", 3)
    c.rect(23, 23, 24, 25, "steel", 2)
    c.px(23, 18, "steel", 5)
    c.px(23, 24, "steel", 4)
    # Tapered peen wedge (x=25..30)
    peen_bounds = [
        (25, 11, 16, 25),
        (26, 11, 16, 25),
        (27, 12, 17, 24),
        (28, 12, 17, 24),
        (29, 13, 17, 23),
        (30, 14, 18, 22),
    ]
    for x, yt, ym, yb in peen_bounds:
        c.vline(x, yt, yb, "steel", 0)
        if x < 30:
            top_sh = 4 if x < 27 else 3
            c.vline(x, yt + 1, ym - 1, "steel", top_sh)
            c.px(x, ym, "steel", 5 if x < 27 else 4)
            front_sh = 2 if x < 28 else 1
            c.vline(x, ym + 1, yb - 1, "steel", front_sh)

    # 6. Open throat under raised copper lid (x=9..21, y=11..14)
    c.rect(9, 11, 21, 14, "steel", 0)
    c.rect(10, 12, 20, 14, "kuro", 0)
    c.hline(10, 18, 12, "kuro", 1)
    # Corner of inner letters visible inside chamber
    c.hline(11, 16, 13, "cream", 3)
    c.hline(12, 15, 14, "cream", 2)
    # Copper prop-rod holding lid up on right
    c.vline(19, 11, 14, "orange", 3)
    c.px(20, 12, "orange", 1)

    # 7. Raised copper lid (x=8..22, y=4..11)
    c.hline(9, 21, 4, "orange", 0)
    c.rect(8, 5, 22, 11, "orange", 0)
    # Copper top surface tilted open toward top-left light
    for y in range(5, 11):
        for x in range(9, 22):
            if x <= 14 and y <= 7:
                sh = 4
            elif x <= 17 and y <= 9:
                sh = 3
            elif x <= 19:
                sh = 2
            else:
                sh = 1
            c.px(x, y, "orange", sh)
    # Bright specular highlight along top-left dome & front lip
    c.hline(10, 15, 5, "orange", 5)
    c.hline(9, 13, 6, "orange", 5)
    c.hline(9, 16, 10, "orange", 4)
    c.hline(10, 13, 10, "orange", 5)
    c.hline(17, 21, 10, "orange", 3)
    # Riveted copper strap bands on lid
    c.vline(11, 5, 10, "orange", 4)
    c.vline(12, 5, 9, "orange", 2)
    c.px(11, 6, "orange", 5)
    c.px(11, 9, "orange", 5)
    c.vline(19, 5, 10, "orange", 3)
    c.vline(20, 5, 9, "orange", 1)
    c.px(19, 6, "orange", 4)
    c.px(19, 9, "orange", 4)
    # Front copper lift tab (x=14..16, y=11..12)
    c.rect(14, 11, 16, 12, "orange", 0)
    c.hline(14, 16, 11, "orange", 5)
    c.px(16, 11, "orange", 4)

    # 8. Front mail slot & cream envelope peeking out
    # Recessed horizontal slot (x=9..21, y=18..20)
    c.hline(10, 20, 18, "steel", 1)
    c.rect(9, 19, 21, 20, "steel", 0)
    c.rect(10, 19, 20, 20, "kuro", 0)
    c.px(10, 21, "steel", 5)
    c.px(20, 21, "steel", 4)

    # Cream envelope jutting out of slot (x=11..19, y=19..24)
    c.rect(11, 19, 19, 24, "cream", 0)
    for y in range(19, 24):
        for x in range(12, 19):
            if x <= 15 and y <= 21:
                sh = 6
            elif x <= 17 and y <= 22:
                sh = 5
            else:
                sh = 4
            c.px(x, y, "cream", sh)
    # Envelope triangular V-flap folds
    c.px(12, 19, "cream", 2)
    c.px(13, 20, "cream", 2)
    c.px(14, 21, "cream", 2)
    c.px(18, 19, "cream", 2)
    c.px(17, 20, "cream", 2)
    c.px(16, 21, "cream", 2)
    # Dwarven red wax seal at flap vertex
    c.px(15, 21, "red", 4)
    c.px(15, 22, "red", 2)
    c.px(14, 22, "cream", 3)

    return c.img


def draw_forge_apron_lounger():
    # 48x32 px: Broad russet smith's apron stretched between two angular iron
    # end frames as a reclining sling, square bib raised at left end,
    # folded pocket facing outward on the front apron drape.
    c = PixelCanvas(48, 32)

    # 1. Opaque ground contact shadow
    c.hline(3, 12, 27, "ink", 0)
    c.hline(35, 44, 27, "ink", 0)
    c.hline(2, 45, 28, "ink", 0)
    c.hline(4, 43, 28, "kuro", 0)
    c.hline(5, 42, 29, "ink", 0)

    # 2. Low under-frame forged iron stretcher rail (x=7..41, y=24..25)
    c.hline(7, 41, 24, "kuro", 0)
    c.hline(8, 39, 25, "kuro", 2)
    c.hline(7, 41, 26, "kuro", 0)

    # 3. Back structural elements of Left Angular Iron End Frame (x=3..8)
    # Tall back-left angular iron upright & finial
    c.rect(5, 3, 7, 22, "kuro", 0)
    c.vline(6, 4, 21, "kuro", 3)
    c.px(5, 3, "kuro", 5)
    c.px(6, 3, "kuro", 6)
    c.rect(4, 21, 8, 22, "kuro", 0)
    c.hline(5, 7, 21, "kuro", 3)
    # Angled iron head crossbar running forward-left from (5,4) to (3,14)
    for i in range(10):
        bx = 5 - (i // 5)
        by = 4 + i
        c.hline(bx - 1, bx + 2, by, "kuro", 0)
        c.px(bx, by, "kuro", 6 if i < 6 else 5)
        c.px(bx + 1, by, "kuro", 4)

    # 4. Back structural elements of Right Angular Iron End Frame (x=39..44)
    c.rect(39, 7, 41, 23, "kuro", 0)
    c.vline(40, 8, 22, "kuro", 3)
    c.px(40, 7, "kuro", 5)
    c.rect(38, 22, 42, 23, "kuro", 0)
    c.hline(39, 41, 22, "kuro", 2)
    # Angled iron foot crossbar running forward-right from (40,9) to (42,18)
    for i in range(10):
        bx = 40 + (i // 5)
        by = 9 + i
        c.hline(bx - 1, bx + 2, by, "kuro", 0)
        c.px(bx, by, "kuro", 5)
        c.px(bx + 1, by, "kuro", 3)

    # 5. Leather neck/head straps looping from left iron bar to raised square bib
    # Upper-back strap
    c.rect(5, 5, 8, 6, "cha", 0)
    c.hline(5, 7, 5, "cha", 5)
    c.hline(6, 7, 6, "cha", 3)
    # Lower-front strap
    c.rect(4, 12, 7, 13, "cha", 0)
    c.hline(4, 6, 12, "cha", 5)
    c.hline(5, 6, 13, "cha", 3)

    # 6. Raised Square Bib at left end (x=7..16, inclined upward)
    for x in range(7, 17):
        step = (x - 7) // 2
        yt = 5 + step
        yb = 13 + step
        # Outline top and front thick leather edge
        c.px(x, yt - 1, "aka", 0)
        c.px(x, yb + 1, "aka", 2)
        c.px(x, yb + 2, "aka", 0)
        for y in range(yt, yb + 1):
            if y == yt:
                sh = 7 if x <= 11 else 6
            elif y == yb:
                sh = 5
            elif x >= 15:
                sh = 3
            elif x <= 10 and y <= yt + 4:
                sh = 6
            elif x <= 13:
                sh = 5
            else:
                sh = 4
            c.px(x, y, "aka", sh)
        # Stitched inner seam on square bib
        if 9 <= x <= 14 and x % 2 == 1:
            c.px(x, yt + 1, "aka", 7)
            c.px(x, yb - 1, "aka", 3)
    # Left border outline of square bib
    c.vline(6, 5, 14, "aka", 0)
    # Brass corner grommets/rivets on square bib
    c.px(8, 6, "orange", 5)
    c.px(8, 12, "orange", 5)

    # 7. Broad Russet Smith's Apron Sling Body (x=17..39)
    # Flare step outline at x=16 where narrow bib widens into broad apron skirt
    c.vline(16, 6, 8, "aka", 0)
    c.vline(16, 18, 21, "aka", 0)

    for x in range(17, 40):
        if x <= 19:
            yt, yb = 6, 20
        elif x <= 22:
            yt, yb = 7, 21
        elif x <= 30:
            yt, yb = 8, 21
        elif x <= 34:
            yt, yb = 8, 20
        elif x <= 37:
            yt, yb = 9, 19
        else:
            yt, yb = 9, 18

        c.px(x, yt - 1, "aka", 0)
        for y in range(yt, yb + 1):
            # Concave reclining sling shading: bright back rim & front roll, shaded trough
            rel = y - yt
            depth = yb - yt
            if rel == 0:
                sh = 6 if x < 33 else 5
            elif rel <= 2:
                sh = 5 if x < 31 else 4
            elif rel <= 5:
                sh = 4 if x > 33 else 3
            elif rel <= depth - 3:
                sh = 2 if 19 <= x <= 28 else 3
            elif rel == depth - 2:
                sh = 4
            elif rel == depth - 1:
                sh = 6 if x < 33 else 5
            else:
                sh = 5 if x < 33 else 4
            c.px(x, y, "aka", sh)

        # Front apron skirt overhang below front roll
        drape_h = 3 if x < 34 else 2
        for dy in range(1, drape_h + 1):
            c.px(x, yb + dy, "aka", 3 if dy == 1 else 2)
        c.px(x, yb + drape_h + 1, "aka", 0)

        # Top edge stitch accents
        if x % 2 == 0 and x < 38:
            c.px(x, yt + 1, "aka", 6)

    # Waist-tie straps & brass rivets at apron flare corners
    c.px(17, 7, "orange", 5)
    c.px(17, 19, "orange", 5)
    c.vline(17, 21, 24, "cha", 3)
    c.px(17, 25, "cha", 0)

    # Right hem wrapped over right iron bar with brass rivets (x=39..41)
    for ry, osh in ((11, 5), (14, 5), (17, 4)):
        c.px(39, ry, "orange", osh)
        c.px(40, ry, "aka", 4)
        c.px(41, ry, "aka", 0)

    # 8. Outward-Facing Folded Pocket on front apron skirt (x=20..33, y=18..26)
    c.rect(20, 18, 33, 26, "aka", 0)
    # Folded-over top pocket flap/cuff (y=18..20)
    c.hline(21, 28, 18, "aka", 7)
    c.hline(29, 32, 18, "aka", 6)
    c.hline(21, 29, 19, "aka", 5)
    c.hline(30, 32, 19, "aka", 4)
    c.hline(21, 27, 20, "aka", 4)
    c.hline(28, 32, 20, "aka", 3)
    # Crisp dark shadow crease right beneath folded cuff (y=21)
    c.hline(21, 32, 21, "aka", 1)
    # Outward-facing lower pocket pouch (y=22..25)
    for y in range(22, 26):
        for x in range(21, 33):
            if x <= 25:
                sh = 5 if y <= 23 else 4
            elif x <= 29:
                sh = 4 if y <= 24 else 3
            else:
                sh = 3 if y <= 24 else 2
            c.px(x, y, "aka", sh)
    # Center vertical tool-pocket divider pleat & stitch
    c.vline(26, 22, 25, "aka", 2)
    c.vline(27, 22, 24, "aka", 5)
    # Brass corner rivets securing folded pocket
    c.px(21, 19, "orange", 5)
    c.px(32, 19, "orange", 4)

    # 9. Foreground Left Angular Iron End Frame (A-frame leg & brace, x=2..10, y=13..28)
    # Front-left angular post cap
    c.rect(3, 13, 6, 15, "kuro", 0)
    c.hline(4, 5, 13, "steel", 5)
    c.hline(4, 5, 14, "kuro", 5)
    # Outer slanted iron leg (from x=3..5, y=15 down to x=2..4, y=27)
    for dy in range(13):
        y = 15 + dy
        lx = 3 - (1 if dy >= 6 else 0)
        c.hline(lx, lx + 2, y, "kuro", 0)
        c.px(lx + 1, y, "kuro", 5 if dy < 7 else 4)
    # Inner angular iron brace (from x=5, y=16 down-right to x=8, y=27)
    for dy in range(12):
        y = 16 + dy
        rx = 5 + (dy // 3)
        c.hline(rx, rx + 2, y, "kuro", 0)
        c.px(rx + 1, y, "kuro", 3 if dy < 7 else 2)
    # Angular A-frame cross-bar & bolted iron floor shoes
    c.rect(3, 22, 8, 23, "kuro", 0)
    c.hline(4, 7, 22, "kuro", 4)
    c.rect(2, 26, 5, 28, "kuro", 0)
    c.hline(3, 4, 27, "kuro", 4)
    c.rect(7, 26, 10, 28, "kuro", 0)
    c.hline(8, 9, 27, "kuro", 3)

    # 10. Foreground Right Angular Iron End Frame (x=37..45, y=17..28)
    # Front-right angular post cap
    c.rect(41, 17, 44, 19, "kuro", 0)
    c.hline(42, 43, 17, "steel", 4)
    c.hline(42, 43, 18, "kuro", 4)
    # Outer slanted iron leg (from x=42, y=19 down to x=43, y=27)
    for dy in range(9):
        y = 19 + dy
        rx = 42 + (1 if dy >= 4 else 0)
        c.hline(rx, rx + 2, y, "kuro", 0)
        c.px(rx + 1, y, "kuro", 4 if dy < 5 else 3)
    # Inner angular iron brace (from x=40, y=19 down-left to x=37, y=27)
    for dy in range(9):
        y = 19 + dy
        lx = 40 - (dy // 3)
        c.hline(lx, lx + 2, y, "kuro", 0)
        c.px(lx + 1, y, "kuro", 3 if dy < 5 else 2)
    # Angular cross-tie & heavy iron floor shoes
    c.rect(39, 23, 44, 24, "kuro", 0)
    c.hline(40, 43, 23, "kuro", 3)
    c.rect(37, 26, 40, 28, "kuro", 0)
    c.hline(38, 39, 27, "kuro", 3)
    c.rect(42, 26, 45, 28, "kuro", 0)
    c.hline(43, 44, 27, "kuro", 2)

    return c.img


def draw_slate_toast_rack():
    # 32x32 px: Three thick rectangular rye loaves standing upright between
    # short slate dividers on a low iron foot, with the front loaf leaning
    # out to show its pale cut face.
    c = PixelCanvas(32, 32)

    # 1. Opaque ground contact shadow
    c.hline(4, 27, 28, "kuro", 0)
    c.hline(3, 28, 29, "ink", 0)
    c.hline(6, 25, 29, "kuro", 0)
    c.hline(5, 26, 30, "ink", 0)

    # 2. Low iron side channels & carry lugs (back/side hardware)
    c.rect(3, 18, 5, 26, "kuro", 0)
    c.vline(4, 19, 25, "kuro", 3)
    c.rect(26, 18, 28, 26, "kuro", 0)
    c.vline(27, 19, 25, "kuro", 2)
    # Forged side carry rings (x=2..3 and x=28..29, y=21..24)
    c.rect(2, 21, 3, 24, "kuro", 0)
    c.px(2, 22, "kuro", 5)
    c.px(3, 22, "kuro", 4)
    c.rect(28, 21, 29, 24, "kuro", 0)
    c.px(28, 22, "kuro", 3)
    c.px(29, 22, "kuro", 4)

    def draw_slate_divider(y_top, y_wing_bot, draw_center_face=False):
        # Chiseled short slate divider slab spanning x=4..27
        c.hline(5, 26, y_top, "kawara", 0)
        # Left slate wing (x=4..6)
        c.rect(4, y_top + 1, 6, y_wing_bot, "kawara", 0)
        c.hline(5, 6, y_top + 1, "kawara", 6)
        for wy in range(y_top + 2, y_wing_bot):
            c.hline(5, 6, wy, "kawara", 4 if wy < y_top + 4 else 3)
        # Right slate wing (x=25..27)
        c.rect(25, y_top + 1, 27, y_wing_bot, "kawara", 0)
        c.hline(25, 26, y_top + 1, "kawara", 5)
        for wy in range(y_top + 2, y_wing_bot):
            c.hline(25, 26, wy, "kawara", 2 if wy >= y_top + 3 else 3)
        # Center chiseled top bevel
        c.hline(7, 16, y_top + 1, "kawara", 6)
        c.hline(17, 24, y_top + 1, "kawara", 5)
        if draw_center_face:
            c.hline(7, 15, y_top + 2, "kawara", 2)
            c.hline(16, 24, y_top + 2, "kawara", 1)

    def draw_upright_loaf(y_top):
        # Thick rectangular upright rye loaf (x=7..24, 6px exposed height)
        c.hline(8, 23, y_top, "cha", 0)
        c.rect(7, y_top + 1, 24, y_top + 5, "cha", 0)
        # Top baked rye crust (3px deep)
        for dy in range(1, 4):
            y = y_top + dy
            c.hline(8, 13, y, "cha", 5 if dy < 3 else 6)
            c.hline(14, 19, y, "cha", 4 if dy < 3 else 5)
            c.hline(20, 23, y, "cha", 3 if dy < 3 else 4)
        # Diagonal rye flour/bake score slashes on top crust
        for sx in (10, 15, 20):
            c.px(sx, y_top + 1, "cha", 6)
            c.px(sx + 1, y_top + 2, "cha", 7)
        # Upper peek of cut face above next divider
        c.px(8, y_top + 4, "cha", 4)
        c.px(23, y_top + 4, "cha", 2)
        c.hline(9, 17, y_top + 4, "cream", 4)
        c.hline(18, 22, y_top + 4, "cream", 3)
        c.px(8, y_top + 5, "cha", 3)
        c.px(23, y_top + 5, "cha", 2)
        c.hline(9, 16, y_top + 5, "cream", 3)
        c.hline(17, 22, y_top + 5, "cream", 2)

    # 3. Back Short Slate Divider #1 (y=2..5)
    draw_slate_divider(2, 5, draw_center_face=False)

    # 4. Back Upright Rye Loaf #1 (y=2..7)
    draw_upright_loaf(2)

    # 5. Middle-Back Short Slate Divider #2 (y=7..11)
    draw_slate_divider(7, 11, draw_center_face=False)

    # 6. Middle Upright Rye Loaf #2 (y=8..13)
    draw_upright_loaf(8)

    # 7. Middle-Front Short Slate Divider #3 (y=13..18)
    # Visible across full width with shadow gap behind leaning front loaf
    draw_slate_divider(13, 18, draw_center_face=True)

    # 8. Front Short Slate Divider #4 (y=20..25)
    draw_slate_divider(20, 25, draw_center_face=False)
    # Continuous low front slate face supporting the leaning loaf's heel
    c.rect(5, 24, 26, 25, "kawara", 2)
    c.hline(5, 13, 25, "kawara", 3)
    c.hline(14, 26, 25, "kawara", 2)

    # 9. Front Rye Loaf #3 — Leaning forward out over Divider #4 to show pale cut face
    # Flared 1px wider at upper half (x=6..25 at y=16..20, x=7..24 at y=21..24) for forward tilt
    c.hline(7, 24, 15, "cha", 0)
    c.rect(6, 16, 25, 20, "cha", 0)
    c.rect(7, 21, 24, 24, "cha", 0)

    # Tilted top brown rye crust (y=16..17)
    c.hline(7, 13, 16, "cha", 6)
    c.hline(14, 19, 16, "cha", 5)
    c.hline(20, 24, 16, "cha", 4)
    c.hline(7, 14, 17, "cha", 5)
    c.hline(15, 20, 17, "cha", 4)
    c.hline(21, 24, 17, "cha", 3)
    # Diagonal bake slashes on leaning top crust
    for sx in (10, 15, 20):
        c.px(sx, 16, "cha", 7)
        c.px(sx + 1, 17, "cha", 6)

    # Side crust rind framing the pale cut face
    c.vline(7, 18, 20, "cha", 4)
    c.vline(24, 18, 20, "cha", 2)
    c.vline(8, 21, 23, "cha", 3)
    c.vline(23, 21, 23, "cha", 2)

    # Broad Pale Cut Face of the rye loaf (y=18..23)
    for y in range(18, 24):
        xl = 8 if y <= 20 else 9
        xr = 23 if y <= 20 else 22
        for x in range(xl, xr + 1):
            if x <= 14 and y <= 19:
                sh = 6
            elif x <= 18 and y <= 21:
                sh = 5
            elif x <= 20 and y <= 22:
                sh = 4
            else:
                sh = 3
            c.px(x, y, "cream", sh)

    # Subtle rye crumb pores / seed flecks on pale cut face
    flecks = [
        (10, 19, 4),
        (13, 20, 3),
        (17, 19, 3),
        (11, 22, 3),
        (15, 21, 2),
        (19, 21, 2),
        (16, 23, 2),
        (21, 19, 3),
    ]
    for fx, fy, fsh in flecks:
        c.px(fx, fy, "cream", fsh)

    # Bottom brown crust edge overhanging the front slate divider at y=24
    c.hline(8, 16, 24, "cha", 2)
    c.hline(17, 23, 24, "cha", 1)

    # 10. Low Forged Iron Foot across bottom front (x=3..28, y=26..29)
    c.rect(3, 26, 28, 27, "kuro", 0)
    c.hline(4, 11, 26, "steel", 4)
    c.hline(12, 20, 26, "kuro", 4)
    c.hline(21, 27, 26, "kuro", 3)
    c.px(6, 26, "steel", 5)
    c.px(25, 26, "kuro", 5)
    # Flared left & right low iron feet with arched gap in center
    c.rect(3, 27, 8, 29, "kuro", 0)
    c.hline(4, 7, 27, "kuro", 3)
    c.hline(4, 7, 28, "kuro", 4)
    c.rect(23, 27, 28, 29, "kuro", 0)
    c.hline(24, 27, 27, "kuro", 2)
    c.hline(24, 27, 28, "kuro", 3)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-hammerhead-letterbox", (32, 48), draw_hammerhead_letterbox()),
        ("fa-dwarven-forge-apron-lounger", (48, 32), draw_forge_apron_lounger()),
        ("fa-dwarven-slate-toast-rack", (32, 32), draw_slate_toast_rack()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()