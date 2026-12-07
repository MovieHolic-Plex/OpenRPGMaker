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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), c)

    def hline(self, x1, x2, y, c):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x, y1, y2, c):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        if fill is not None:
            self.draw.rectangle([x1, y1, x2, y2], fill=fill)
        if outline is not None:
            self.draw.rectangle([x1, y1, x2, y2], outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_jousting_saddle():
    c = SpriteCanvas(32, 32)
    wood = P["wood"]
    dwood = P["darkwood"]
    red = P["red"]
    maple = P["maple"]
    gilt = P["yellow"]
    ink = P["ink"]
    asph = P["asphalt"]

    # 1. Opaque floor contact shadow
    c.hline(3, 9, 28, asph[1])
    c.hline(2, 10, 29, asph[1])
    c.hline(3, 8, 30, asph[1])
    c.hline(3, 6, 29, ink[0])
    c.hline(5, 8, 28, ink[0])

    c.hline(22, 28, 28, asph[1])
    c.hline(21, 29, 29, asph[1])
    c.hline(23, 28, 30, asph[1])
    c.hline(25, 28, 29, ink[0])
    c.hline(23, 26, 28, ink[0])

    c.hline(10, 21, 29, asph[1])
    c.hline(12, 19, 28, asph[1])

    # 2. Recessed back trestle legs
    for dy in range(11):
        y = 17 + dy
        lx = 7 - (dy // 5)
        c.px(lx, y, dwood[0])
        c.px(lx + 1, y, dwood[3])
        c.px(lx + 2, y, dwood[2])
        c.px(lx + 3, y, dwood[0])

        rx = 21 + (dy // 5)
        c.px(rx, y, dwood[0])
        c.px(rx + 1, y, dwood[2])
        c.px(rx + 2, y, dwood[1])
        c.px(rx + 3, y, dwood[0])
    c.hline(5, 8, 27, dwood[0])
    c.hline(23, 26, 27, dwood[0])

    # 3. Low trestle horizontal stretcher (3/4 top edge + front face)
    c.hline(5, 26, 23, dwood[0])
    c.hline(5, 16, 24, wood[4])
    c.hline(17, 26, 24, wood[3])
    c.hline(5, 16, 25, wood[2])
    c.hline(17, 26, 25, dwood[3])
    c.hline(5, 26, 26, dwood[0])

    # 4. Horizontal trestle ridge beam (protruding left and right under saddle)
    c.hline(3, 28, 13, wood[0])
    c.hline(3, 9, 14, wood[6])
    c.hline(3, 9, 15, wood[5])
    c.hline(3, 9, 16, wood[4])
    c.hline(3, 9, 17, wood[3])
    c.hline(22, 28, 14, wood[5])
    c.hline(22, 28, 15, wood[4])
    c.hline(22, 28, 16, wood[3])
    c.hline(22, 28, 17, wood[2])
    c.hline(3, 28, 18, dwood[0])
    # End caps
    c.vline(2, 14, 17, wood[0])
    c.vline(3, 14, 17, wood[5])
    c.px(3, 17, wood[3])
    c.vline(29, 14, 17, dwood[0])
    c.vline(28, 14, 17, dwood[3])
    c.px(28, 14, wood[3])

    # 5. Front splayed trestle legs
    for dy in range(12):
        y = 17 + dy
        lx = 5 - (dy // 4)
        c.px(lx, y, wood[0])
        c.px(lx + 1, y, wood[5])
        c.px(lx + 2, y, wood[3])
        c.px(lx + 3, y, dwood[0])

        rx = 23 + (dy // 4)
        c.px(rx, y, dwood[0])
        c.px(rx + 1, y, wood[3])
        c.px(rx + 2, y, wood[2])
        c.px(rx + 3, y, dwood[0])
    c.hline(3, 6, 29, dwood[0])
    c.hline(25, 28, 29, dwood[0])
    # Joinery pegs
    c.px(6, 18, gilt[3])
    c.px(25, 18, gilt[2])

    # 6. Saddle seat (3/4 top plane between pommel and cantle)
    c.hline(10, 20, 8, maple[0])
    c.hline(10, 15, 9, red[4])
    c.hline(16, 20, 9, red[3])
    c.rect(10, 10, 20, 12, fill=red[3])
    c.rect(11, 10, 14, 11, fill=red[4])
    c.rect(16, 11, 19, 12, fill=red[2])
    c.px(18, 12, red[1])
    # Quilted seat tufts
    c.px(13, 11, red[2])
    c.px(12, 10, red[5])
    c.px(16, 11, red[1])
    # Rolled thigh bolster between seat and near flap
    c.hline(9, 15, 13, red[5])
    c.hline(16, 21, 13, red[3])

    # 7. Broad near red saddle flap
    c.poly([(8, 14), (23, 14), (23, 19), (21, 22), (10, 22), (8, 19)], fill=red[2])
    # Top-left leather volume and shading
    c.rect(9, 14, 14, 17, fill=red[4])
    c.rect(9, 18, 13, 19, fill=red[3])
    c.rect(15, 14, 18, 16, fill=red[3])
    c.rect(19, 17, 22, 20, fill=red[1])
    # Subtle quilted diagonal texture
    c.px(11, 16, red[3])
    c.px(11, 15, red[5])
    c.px(20, 16, red[2])
    c.px(20, 18, red[1])
    # Flap dark leather outline & gilt lower border trim
    c.vline(8, 14, 19, red[0])
    c.px(9, 20, red[0])
    c.vline(23, 14, 19, maple[0])
    c.px(22, 20, maple[0])
    c.hline(10, 13, 21, gilt[4])
    c.hline(14, 17, 21, gilt[3])
    c.hline(18, 21, 21, gilt[2])
    c.px(9, 21, gilt[0])
    c.px(22, 21, gilt[0])
    c.hline(10, 21, 22, gilt[0])

    # 8. High-backed red & gilt cantle rising on the right
    # Concave red quilted inner backrest
    c.poly([(19, 5), (22, 3), (24, 4), (24, 12), (20, 13), (19, 10)], fill=red[2])
    c.vline(19, 5, 9, maple[0])
    c.px(20, 4, maple[0])
    c.rect(20, 5, 22, 7, fill=red[4])
    c.px(21, 5, red[5])
    c.rect(20, 8, 22, 10, fill=red[3])
    c.rect(20, 11, 22, 12, fill=red[1])
    # Sweeping gilt cantle crest and armoured outer backplate
    c.hline(21, 25, 2, gilt[0])
    c.px(20, 3, gilt[0])
    c.hline(21, 23, 3, gilt[5])
    c.hline(24, 25, 3, gilt[4])
    c.px(26, 3, gilt[0])
    for y in range(4, 13):
        c.px(23, y, gilt[4] if y < 8 else gilt[3])
        c.px(24, y, gilt[4] if y < 7 else (gilt[3] if y < 10 else gilt[2]))
        c.px(25, y, gilt[3] if y < 8 else (gilt[2] if y < 11 else gilt[1]))
        c.px(26, y, gilt[2] if y < 9 else gilt[1])
        c.px(27, y, gilt[0])
    c.px(27, 4, TRANSPARENT)
    c.px(26, 4, gilt[0])
    c.px(27, 12, TRANSPARENT)
    c.px(26, 12, gilt[0])
    c.hline(22, 25, 13, gilt[2])
    c.px(22, 13, gilt[3])
    c.px(26, 13, gilt[0])
    c.hline(22, 25, 14, gilt[0])
    # Embossed gilt studs on cantle
    c.px(24, 5, gilt[5])
    c.px(25, 8, gilt[4])
    c.px(24, 11, gilt[4])

    # 9. Tall gilt pommel (vanguard plate) rising on the left
    # Red leather backing behind gilt arch
    c.vline(10, 5, 12, red[3])
    c.vline(11, 6, 11, red[2])
    c.px(11, 5, maple[0])
    # Gilt pommel horn & armoured front thigh plate
    c.hline(7, 9, 3, gilt[0])
    c.px(6, 4, gilt[0])
    c.hline(7, 8, 4, gilt[5])
    c.px(9, 4, gilt[4])
    c.px(10, 4, gilt[0])
    for y in range(5, 14):
        c.px(5, y, gilt[0])
        c.px(6, y, gilt[5] if y < 9 else gilt[4])
        c.px(7, y, gilt[4] if y < 10 else gilt[3])
        c.px(8, y, gilt[3] if y < 11 else gilt[2])
        c.px(9, y, gilt[2] if y < 9 else gilt[0])
    c.px(5, 5, TRANSPARENT)
    c.px(6, 5, gilt[0])
    c.px(7, 5, gilt[5])
    c.px(8, 5, gilt[4])
    c.px(9, 5, gilt[3])
    c.px(10, 5, gilt[0])
    c.hline(6, 8, 14, gilt[2])
    c.px(5, 14, TRANSPARENT)
    c.px(6, 14, gilt[0])
    c.px(9, 14, gilt[0])
    c.hline(6, 8, 15, gilt[0])
    # Specular crest highlight
    c.px(7, 6, gilt[5])
    c.px(7, 7, gilt[5])

    # 10. Broad brass stirrup & strap against near flap
    # Cast shadow on red near flap
    c.vline(16, 14, 17, red[0])
    c.vline(18, 19, 22, maple[0])
    c.px(17, 18, maple[0])
    # Stirrup leather strap
    c.vline(14, 13, 17, red[0])
    c.vline(15, 13, 17, wood[4])
    c.px(15, 14, gilt[4])  # small brass buckle
    # Broad arched brass stirrup
    c.hline(14, 16, 17, gilt[0])
    c.px(13, 18, gilt[0])
    c.px(14, 18, gilt[5])
    c.px(15, 18, gilt[4])
    c.px(16, 18, gilt[3])
    c.px(17, 18, gilt[0])

    # Left & right broad brass side bars with hollow window showing red flap
    for y, l_in, r_in in [(19, gilt[4], gilt[3]), (20, gilt[3], gilt[2]), (21, gilt[3], gilt[2])]:
        c.px(12, y, gilt[0])
        c.px(13, y, gilt[5] if y < 21 else gilt[4])
        c.px(14, y, l_in)
        c.px(15, y, red[1])
        c.px(16, y, maple[0])
        c.px(17, y, r_in)
        c.px(18, y, gilt[0])
    c.px(15, 19, gilt[3])

    # 3/4 oval stirrup tread (top footplate + front rim + outline)
    c.px(12, 22, gilt[0])
    c.px(13, 22, gilt[4])
    c.px(14, 22, gilt[5])
    c.px(15, 22, gilt[4])
    c.px(16, 22, gilt[3])
    c.px(17, 22, gilt[2])
    c.px(18, 22, gilt[0])

    c.px(12, 23, gilt[0])
    c.px(13, 23, gilt[3])
    c.px(14, 23, gilt[3])
    c.px(15, 23, gilt[2])
    c.px(16, 23, gilt[2])
    c.px(17, 23, gilt[1])
    c.px(18, 23, gilt[0])

    c.hline(13, 17, 24, gilt[0])

    return c.img


def draw_court_music_stand():
    c = SpriteCanvas(32, 32)
    wood = P["wood"]
    dwood = P["darkwood"]
    brass = P["yellow"]
    cream = P["cream"]
    white = P["white"]
    red = P["red"]
    ink = P["ink"]
    asph = P["asphalt"]

    # 1. Contact shadow beneath three-footed base
    c.hline(5, 11, 28, asph[1])
    c.hline(6, 10, 29, asph[1])
    c.hline(6, 9, 28, ink[0])

    c.hline(20, 26, 28, asph[1])
    c.hline(21, 25, 29, asph[1])
    c.hline(22, 25, 28, ink[0])

    c.hline(12, 19, 28, asph[1])
    c.hline(13, 18, 29, asph[1])
    c.hline(13, 18, 30, asph[1])
    c.hline(14, 17, 30, ink[0])

    # 2. Three-footed turned walnut stem
    # Under-desk support block
    c.hline(13, 18, 18, dwood[2])
    c.px(13, 18, dwood[0])
    c.px(14, 18, wood[3])
    c.px(18, 18, dwood[0])

    # Turned vertical stem
    for y in range(19, 25):
        c.px(14, y, dwood[0])
        c.px(15, y, wood[5] if y in (22, 23) else wood[4])
        c.px(16, y, wood[2] if y in (22, 23) else dwood[3])
        c.px(17, y, dwood[0])
    # Brass height collar
    c.px(14, 20, brass[0])
    c.px(15, 20, brass[5])
    c.px(16, 20, brass[3])
    c.px(17, 20, brass[0])
    c.px(14, 21, brass[0])
    c.px(15, 21, brass[3])
    c.px(16, 21, brass[1])
    c.px(17, 21, brass[0])

    # Central tripod hub
    c.hline(13, 18, 24, dwood[3])
    c.px(13, 24, dwood[0])
    c.px(14, 24, wood[5])
    c.px(15, 24, wood[4])
    c.px(16, 24, wood[2])
    c.px(18, 24, dwood[0])

    # Left splayed foot
    c.hline(10, 13, 25, wood[4])
    c.px(10, 25, dwood[0])
    c.px(11, 25, wood[5])
    c.px(13, 25, wood[3])

    c.hline(8, 12, 26, wood[3])
    c.px(8, 26, dwood[0])
    c.px(9, 26, wood[5])
    c.px(12, 26, dwood[0])

    c.hline(6, 10, 27, wood[3])
    c.px(6, 27, dwood[0])
    c.px(7, 27, wood[5])
    c.px(8, 27, wood[4])
    c.px(10, 27, dwood[0])
    c.hline(6, 9, 28, dwood[0])

    # Right splayed foot
    c.hline(18, 21, 25, wood[3])
    c.px(18, 25, wood[2])
    c.px(21, 25, dwood[0])

    c.hline(19, 23, 26, dwood[3])
    c.px(19, 26, dwood[0])
    c.px(21, 26, wood[3])
    c.px(23, 26, dwood[0])

    c.hline(21, 25, 27, dwood[3])
    c.px(21, 27, dwood[0])
    c.px(23, 27, wood[3])
    c.px(24, 27, dwood[2])
    c.px(25, 27, dwood[0])
    c.hline(22, 25, 28, dwood[0])

    # Center-front splayed foot
    for y in range(25, 29):
        c.px(14, y, dwood[0])
        c.px(15, y, wood[5] if y < 28 else wood[4])
        c.px(16, y, wood[3] if y < 28 else dwood[3])
        c.px(17, y, dwood[0])
    c.hline(14, 17, 29, dwood[0])

    # 3. Broad tilted walnut music desk with scalloped lyre-shaped top
    # Row spans defining scalloped lyre wings + central lyre horns
    row_spans = {
        4: (4, 27),
        5: (3, 28),
        6: (3, 28),
        7: (5, 26),   # scalloped waist indent
        8: (5, 26),   # scalloped waist indent
        9: (4, 27),
        10: (3, 28),  # flared lower lyre lobe
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (4, 27),
    }
    for y, (x1, x2) in row_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2:
                c.px(x, y, dwood[0])
            elif x == x1 + 1:
                c.px(x, y, wood[6] if y <= 6 else wood[5])
            elif x == x2 - 1:
                c.px(x, y, wood[3] if y <= 6 else dwood[3])
            else:
                if x + y < 20:
                    c.px(x, y, wood[4])
                elif x < 18:
                    c.px(x, y, wood[3])
                else:
                    c.px(x, y, wood[2])

    # Top scalloped wing caps & twin scrolled lyre horns (y=1..4)
    c.hline(10, 12, 1, dwood[0])
    c.hline(19, 21, 1, dwood[0])

    c.px(9, 2, dwood[0])
    c.hline(10, 12, 2, wood[6])
    c.px(13, 2, dwood[0])
    c.hline(14, 17, 2, dwood[0])
    c.px(18, 2, dwood[0])
    c.hline(19, 21, 2, wood[5])
    c.px(22, 2, dwood[0])

    # Scalloped upper edge across y=3 (dips at x=8 and x=23)
    c.hline(5, 7, 3, dwood[0])
    c.px(8, 3, TRANSPARENT)
    c.px(8, 4, dwood[0])
    c.px(9, 3, dwood[0])
    c.hline(10, 13, 3, wood[5])
    c.hline(14, 17, 3, wood[6])
    c.hline(18, 21, 3, wood[4])
    c.px(22, 3, dwood[0])
    c.px(23, 3, TRANSPARENT)
    c.px(23, 4, dwood[0])
    c.hline(24, 26, 3, dwood[0])

    # Top bevel highlight on upper wing lobes
    c.hline(5, 7, 4, wood[6])
    c.hline(24, 26, 4, wood[4])
    # Scallop contour outlines at waist transitions
    c.px(4, 7, dwood[0])
    c.px(27, 7, dwood[0])
    c.px(4, 8, TRANSPARENT)
    c.px(27, 8, TRANSPARENT)

    # Open pierced lyre window in upper center (x=14..17, y=4..6) with golden lyre strings
    c.hline(14, 17, 3, dwood[0])
    for y in (4, 5):
        c.px(13, y, dwood[0])
        c.px(14, y, TRANSPARENT)
        c.px(15, y, brass[4])
        c.px(16, y, brass[3])
        c.px(17, y, TRANSPARENT)
        c.px(18, y, wood[5])
    c.hline(14, 17, 6, wood[5])
    # Continuation of brass lyre inlay strings down center spine between folios
    for y in range(6, 15):
        c.px(15, y, brass[3])
        c.px(16, y, brass[2])

    # Subtle walnut woodgrain streaks on exposed wings
    c.px(5, 11, wood[4])
    c.px(6, 12, wood[4])
    c.px(26, 11, dwood[3])
    c.px(25, 12, dwood[3])

    # 4. Two pale closed folios tucked side-by-side behind the brass front lip
    # Left closed folio (x=7..13, y=7..14)
    c.rect(7, 7, 13, 14, fill=cream[5], outline=cream[0])
    c.vline(8, 8, 14, cream[3])  # bound spine
    c.px(8, 9, cream[5])
    c.px(8, 12, cream[5])
    c.px(8, 10, cream[1])
    c.px(8, 13, cream[1])
    c.rect(9, 8, 10, 10, fill=cream[6])  # top-left parchment highlight
    c.rect(10, 12, 11, 14, fill=cream[4])
    c.px(10, 10, brass[4])  # small gilt folio emblem
    c.px(10, 11, brass[3])
    c.vline(12, 8, 11, white[6])  # closed page-block fore-edge
    c.vline(12, 12, 14, white[5])
    c.vline(14, 8, 14, dwood[1])  # folio drop shadow on desk

    # Right closed folio (x=18..24, y=7..14)
    c.rect(18, 7, 24, 14, fill=cream[4], outline=cream[0])
    c.vline(19, 8, 14, cream[2])  # bound spine
    c.px(19, 9, cream[4])
    c.px(19, 12, cream[4])
    c.px(19, 10, cream[1])
    c.px(19, 13, cream[1])
    c.rect(20, 8, 21, 10, fill=cream[5])
    c.rect(21, 12, 22, 14, fill=cream[3])
    c.px(21, 10, red[3])    # crimson/gilt court ribbon seal
    c.px(21, 11, brass[3])
    c.vline(23, 8, 11, white[5])  # closed page-block fore-edge
    c.vline(23, 12, 14, white[4])
    c.vline(25, 8, 14, dwood[1])  # folio drop shadow on desk

    # 5. Broad brass front lip holding the tucked folios (x=3..28, y=15..17)
    # Scrolled upturned brass end ears
    c.px(3, 14, brass[0])
    c.px(4, 14, brass[5])
    c.px(27, 14, brass[3])
    c.px(28, 14, brass[0])

    # Lip 3/4 top edge (y=15)
    c.px(3, 15, brass[0])
    c.hline(4, 11, 15, brass[5])
    c.hline(12, 20, 15, brass[4])
    c.hline(21, 27, 15, brass[3])
    c.px(28, 15, brass[0])

    # Lip vertical front molding (y=16)
    c.px(3, 16, brass[0])
    c.hline(4, 10, 16, brass[4])
    c.hline(11, 19, 16, brass[3])
    c.hline(20, 27, 16, brass[2])
    c.px(28, 16, brass[0])
    # Specular molding rivets
    c.px(7, 16, brass[5])
    c.px(15, 16, brass[4])
    c.px(24, 16, brass[3])

    # Lip dark bronze bottom outline (y=17)
    c.hline(4, 27, 17, brass[0])

    return c.img


def draw_tourney_ballot():
    c = SpriteCanvas(32, 16)
    wood = P["wood"]
    dwood = P["darkwood"]
    brass = P["yellow"]
    white = P["white"]
    kuro = P["kuro"]
    ink = P["ink"]
    asph = P["asphalt"]

    # 1. Contact shadow under squat walnut box and projecting front scoops
    c.hline(2, 29, 14, asph[1])
    c.hline(3, 28, 14, ink[0])
    c.hline(3, 28, 15, asph[1])
    c.hline(6, 13, 15, ink[0])
    c.hline(18, 25, 15, ink[0])

    # 2. Sloped walnut lid (3/4 top plane: y=1..7, x=3..28)
    c.hline(4, 27, 1, dwood[0])
    # Flat rear top crest catching top-left light
    c.px(3, 2, dwood[0])
    c.hline(4, 15, 2, wood[6])
    c.hline(16, 27, 2, wood[5])
    c.px(28, 2, dwood[0])

    # Sloped lid body (y=3..6)
    for y in range(3, 7):
        c.px(3, y, dwood[0])
        c.px(4, y, wood[5])  # lit left side cheek
        for x in range(5, 27):
            if x < 15:
                c.px(x, y, wood[4] if y < 5 else wood[3])
            elif x == 15:
                c.px(x, y, wood[5])  # central lid ridge highlight
            elif x == 16:
                c.px(x, y, wood[2])  # central lid ridge shade
            else:
                c.px(x, y, wood[3] if y < 5 else wood[2])
        c.px(27, y, wood[3])  # shaded right side cheek
        c.px(28, y, dwood[0])

    # Two deep round openings in the sloped lid
    # Left deep round opening (centered at x=10, y=3..6)
    c.hline(8, 12, 3, dwood[0])
    c.px(7, 4, dwood[0])
    c.px(8, 4, dwood[1])
    c.hline(9, 11, 4, ink[0])
    c.px(12, 4, dwood[1])
    c.px(13, 4, dwood[0])

    c.px(7, 5, dwood[1])
    c.hline(8, 11, 5, ink[0])
    c.px(12, 5, wood[3])
    c.px(13, 5, wood[5])
    c.hline(8, 10, 6, wood[6])
    c.hline(11, 12, 6, wood[5])

    # Right deep round opening (centered at x=21, y=3..6)
    c.hline(19, 23, 3, dwood[0])
    c.px(18, 4, dwood[0])
    c.px(19, 4, dwood[1])
    c.hline(20, 22, 4, ink[0])
    c.px(23, 4, dwood[1])
    c.px(24, 4, dwood[0])

    c.px(18, 5, dwood[1])
    c.hline(19, 22, 5, ink[0])
    c.px(23, 5, wood[3])
    c.px(24, 5, wood[4])
    c.hline(19, 21, 6, wood[5])
    c.hline(22, 23, 6, wood[4])

    # Front edge of sloped lid + small central brass clasp (y=7)
    c.px(3, 7, dwood[0])
    c.hline(4, 14, 7, wood[5])
    c.px(15, 7, brass[5])
    c.px(16, 7, brass[3])
    c.hline(17, 27, 7, wood[4])
    c.px(28, 7, dwood[0])

    # 3. Squat walnut front face & matching front scoops (y=8..14)
    # Overhang shadow beneath sloped lid (y=8)
    c.px(3, 8, dwood[0])
    c.hline(4, 27, 8, dwood[1])
    c.px(15, 8, brass[3])
    c.px(16, 8, brass[2])
    c.px(28, 8, dwood[0])

    # Front walnut pillars (left x=3..5, center x=15..16, right x=26..28)
    for y in range(9, 13):
        c.px(3, y, dwood[0])
        c.px(4, y, wood[4])
        c.px(5, y, wood[3])

        c.px(15, y, wood[3])
        c.px(16, y, dwood[3])

        c.px(26, y, dwood[3])
        c.px(27, y, dwood[2])
        c.px(28, y, dwood[0])
    c.hline(3, 5, 13, dwood[0])
    c.hline(15, 16, 13, dwood[0])
    c.hline(26, 28, 13, dwood[0])

    # Central brass keyhole escutcheon
    c.px(15, 9, brass[4])
    c.px(16, 9, brass[2])
    c.px(15, 10, dwood[0])
    c.px(16, 10, brass[1])

    # Left front scoop (x=6..14, y=9..14)
    c.rect(7, 9, 13, 12, fill=dwood[1])  # concave dark scoop pocket
    c.px(6, 9, dwood[0])
    c.vline(6, 10, 12, wood[5])
    c.px(6, 13, dwood[0])
    c.px(14, 9, dwood[0])
    c.vline(14, 10, 12, wood[2])
    c.px(14, 13, dwood[0])

    # White ball seated in left scoop (x=8..12, y=9..12)
    c.px(9, 9, white[1])
    c.px(10, 9, white[2])
    c.px(11, 9, white[0])

    c.px(8, 10, white[1])
    c.px(9, 10, white[6])
    c.px(10, 10, white[5])
    c.px(11, 10, white[3])
    c.px(12, 10, white[0])

    c.px(8, 11, white[0])
    c.px(9, 11, white[5])
    c.px(10, 11, white[4])
    c.px(11, 11, white[2])
    c.px(12, 11, white[0])

    c.px(8, 12, white[0])
    c.px(9, 12, white[3])
    c.px(10, 12, white[2])
    c.px(11, 12, white[1])
    c.px(12, 12, white[0])

    # Curved front walnut lip of left scoop cradling the white ball
    c.px(7, 13, wood[4])
    c.hline(8, 10, 13, wood[5])
    c.hline(11, 12, 13, wood[4])
    c.px(13, 13, wood[3])
    c.hline(7, 13, 14, dwood[0])

    # Right front scoop (x=17..25, y=9..14)
    c.rect(18, 9, 24, 12, fill=wood[1])  # warm dark walnut pocket contrasting black ball
    c.px(17, 9, dwood[0])
    c.vline(17, 10, 12, wood[4])
    c.px(17, 13, dwood[0])
    c.px(25, 9, dwood[0])
    c.vline(25, 10, 12, dwood[3])
    c.px(25, 13, dwood[0])

    # Black ball seated in right scoop (x=19..23, y=9..12)
    c.px(20, 9, kuro[1])
    c.px(21, 9, kuro[1])
    c.px(22, 9, kuro[0])

    c.px(19, 10, kuro[0])
    c.px(20, 10, kuro[7])  # crisp specular glint on polished black sphere
    c.px(21, 10, kuro[4])
    c.px(22, 10, kuro[2])
    c.px(23, 10, kuro[0])

    c.px(19, 11, kuro[0])
    c.px(20, 11, kuro[3])
    c.px(21, 11, kuro[2])
    c.px(22, 11, kuro[1])
    c.px(23, 11, kuro[0])

    c.px(19, 12, kuro[0])
    c.px(20, 12, kuro[2])
    c.px(21, 12, kuro[1])
    c.px(22, 12, kuro[0])
    c.px(23, 12, kuro[0])

    # Curved front walnut lip of right scoop cradling the black ball
    c.px(18, 13, wood[3])
    c.hline(19, 21, 13, wood[4])
    c.hline(22, 23, 13, wood[3])
    c.px(24, 13, dwood[3])
    c.hline(18, 24, 14, dwood[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-jousting-saddle", (32, 32), draw_jousting_saddle()),
        ("fa-court-music-stand", (32, 32), draw_court_music_stand()),
        ("fa-tourney-ballot", (32, 16), draw_tourney_ballot()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()