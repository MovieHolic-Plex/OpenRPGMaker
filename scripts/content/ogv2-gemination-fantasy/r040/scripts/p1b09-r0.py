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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, col)


def draw_wizards_inkcap_desk() -> Image.Image:
    c = PixelCanvas(48, 32)
    ink = PAL["ink"]
    conc = PAL["concrete"]
    pave = PAL["pavement"]
    wht = PAL["white"]
    crm = PAL["cream"]
    ced = PAL["cedar"]
    roof = PAL["rooftile"]
    navy = PAL["navy"]

    # 1. Opaque soft contact shadow under the square inkwell pedestal
    c.hline(10, 37, 27, pave[1])
    c.rect(8, 28, 39, 29, pave[1])
    c.rect(10, 28, 37, 29, pave[0])
    c.hline(10, 37, 30, pave[1])
    c.hline(12, 35, 30, pave[0])

    # 2. Square violet glass inkwell pedestal (x=10..37, y=18..29)
    # Stepped heavy glass base foot
    c.hline(11, 36, 29, ink[0])
    c.set(10, 28, ink[0])
    c.set(37, 28, ink[0])
    c.hline(11, 16, 28, wht[1])
    c.hline(17, 26, 28, wht[0])
    c.hline(27, 33, 28, conc[1])
    c.hline(34, 36, 28, ink[2])

    # Square glass walls (x=11..36, y=20..27)
    for y in range(20, 28):
        c.set(11, y, ink[0])
        c.set(36, y, ink[0])

        # Left thick violet glass wall catching top-left light
        c.set(12, y, wht[1] if 21 <= y <= 26 else wht[0])
        c.set(13, y, wht[4] if 21 <= y <= 24 else (wht[2] if y <= 26 else conc[1]))
        c.set(14, y, conc[1] if 21 <= y <= 26 else ink[2])

        # Right shaded violet glass wall
        c.set(33, y, ink[2])
        c.set(34, y, conc[1] if 22 <= y <= 25 else conc[0])
        c.set(35, y, ink[1])

    # Deep violet ink reservoir inside the glass chamber (x=15..32, y=20..27)
    c.hline(15, 32, 20, ink[1])
    # Liquid meniscus at y=21
    c.hline(15, 17, 21, wht[3])
    c.hline(18, 23, 21, navy[4])
    c.hline(24, 28, 21, roof[1])
    c.hline(29, 32, 21, ink[2])

    for y in range(22, 27):
        for x in range(15, 33):
            d = (x - 15) + (y - 22) * 2
            if d < 7:
                col = roof[1]
            elif d < 14:
                col = ink[2]
            elif d < 21:
                col = ink[1]
            else:
                col = ink[0]
            c.set(x, y, col)

    # Sculpted square glass facet embossed on front face (x=20..27, y=22..26)
    c.hline(21, 26, 22, wht[0])
    c.vline(20, 23, 25, wht[0])
    c.hline(21, 26, 26, ink[0])
    c.vline(27, 23, 25, ink[0])
    c.set(21, 23, wht[2])
    c.set(22, 23, navy[4])
    c.set(21, 24, navy[4])

    # Thick glass bottom refraction at y=27
    c.hline(15, 21, 27, conc[1])
    c.hline(22, 28, 27, ink[2])
    c.hline(29, 32, 27, ink[1])

    # Wide square glass neck collar gripping the cork (y=19, x=9..38)
    c.set(9, 19, ink[0])
    c.set(38, 19, ink[0])
    c.hline(10, 15, 19, wht[3])
    c.hline(16, 24, 19, wht[1])
    c.hline(25, 32, 19, conc[1])
    c.hline(33, 37, 19, ink[2])
    c.set(10, 20, ink[0])
    c.set(37, 20, ink[0])

    # 3. Broad pale cork tabletop forming the writing desk (x=4..43, y=5..18)
    # Rear outline & 3/4 top plane (y=5..14, 10px tall = 40% of object height)
    c.hline(6, 41, 5, ced[0])
    c.set(5, 6, ced[0])
    c.set(42, 6, ced[0])
    c.hline(6, 30, 6, crm[6])
    c.hline(31, 41, 6, crm[5])

    for y in range(7, 14):
        c.set(4, y, ced[0])
        c.set(43, y, ced[0])
        c.set(5, y, crm[6])
        c.set(42, y, crm[3])
        for x in range(6, 42):
            val = x + (y - 7) * 2
            if val < 24:
                col = crm[5]
            elif val < 44:
                col = crm[4]
            else:
                col = crm[3]
            c.set(x, y, col)

    # Front tabletop bevel highlight at y=14
    c.set(4, 14, ced[0])
    c.set(43, 14, ced[0])
    c.hline(5, 24, 14, crm[6])
    c.hline(25, 37, 14, crm[5])
    c.hline(38, 42, 14, crm[4])

    # Tapered thick cork front face plugging into the inkwell collar (y=15..18)
    c.set(4, 15, ced[0])
    c.set(43, 15, ced[0])
    c.hline(5, 15, 15, crm[3])
    c.hline(16, 31, 15, crm[2])
    c.hline(32, 42, 15, crm[1])

    c.set(5, 16, ced[0])
    c.set(42, 16, ced[0])
    c.hline(6, 16, 16, crm[3])
    c.hline(17, 30, 16, crm[2])
    c.hline(31, 38, 16, crm[1])
    c.hline(39, 41, 16, ced[2])

    c.set(6, 17, ced[0])
    c.set(41, 17, ced[0])
    c.hline(7, 16, 17, crm[2])
    c.hline(17, 29, 17, crm[1])
    c.hline(30, 37, 17, ced[2])
    c.hline(38, 40, 17, ced[1])

    c.hline(7, 40, 18, ced[0])

    # Cork lenticel pores on tabletop and tapered front face
    top_pores = [
        (7, 8, crm[3]), (8, 8, crm[4]), (9, 12, crm[3]), (27, 8, crm[3]),
        (28, 8, crm[2]), (31, 10, crm[3]), (39, 11, crm[2]), (40, 11, crm[2]),
        (29, 13, crm[3]), (7, 10, crm[4]),
    ]
    for px_x, px_y, pcol in top_pores:
        c.set(px_x, px_y, pcol)

    front_pores = [
        (8, 15, crm[1]), (9, 15, crm[2]), (13, 16, crm[1]), (14, 16, crm[4]),
        (20, 15, crm[1]), (21, 15, ced[2]), (25, 16, ced[2]), (26, 16, crm[3]),
        (33, 15, ced[2]), (34, 15, ced[1]), (36, 16, ced[1]), (18, 17, ced[2]),
        (28, 17, ced[1]),
    ]
    for px_x, px_y, pcol in front_pores:
        c.set(px_x, px_y, pcol)

    # Writing desk details on tabletop: pale parchment sheet with violet ink lines + pen groove
    c.rect(11, 8, 24, 11, wht[6])
    c.hline(11, 24, 11, wht[5])
    c.vline(24, 8, 11, wht[5])
    c.hline(12, 25, 12, crm[2])
    c.vline(25, 9, 12, crm[2])
    for wx in (13, 14, 15, 17, 18, 19, 21, 22):
        c.set(wx, 9, conc[1])
    for wx in (13, 14, 16, 17, 19, 20):
        c.set(wx, 10, ink[2])

    # Carved pen rest groove on front-right of cork desk
    c.hline(28, 35, 12, crm[1])
    c.hline(28, 35, 13, crm[6])

    # Violet inkwell dip hole bored into rear-right corner of cork tabletop (x=35..39, y=7..9)
    c.hline(36, 38, 7, ink[0])
    c.hline(35, 39, 8, ink[0])
    c.hline(36, 38, 9, ink[0])
    c.set(36, 8, roof[1])
    c.set(37, 8, ink[2])
    c.set(38, 8, ink[1])

    # 4. White quill rising from the rear-right corner (x=36..45, y=1..8)
    quill_rows = {
        1: [(41, wht[0]), (42, wht[0]), (43, wht[0]), (44, wht[0])],
        2: [(39, wht[0]), (40, wht[0]), (41, wht[6]), (42, wht[6]), (43, wht[5]), (44, wht[3]), (45, wht[0])],
        3: [(38, wht[0]), (39, wht[6]), (40, wht[6]), (41, wht[6]), (42, wht[5]), (43, wht[4]), (44, wht[2]), (45, wht[0])],
        4: [(37, wht[0]), (38, wht[6]), (39, wht[6]), (40, wht[6]), (41, wht[4]), (42, wht[3]), (43, wht[2]), (44, wht[0])],
        5: [(37, wht[0]), (38, wht[6]), (39, wht[6]), (40, wht[4]), (41, wht[0]), (42, wht[0])],
        6: [(36, wht[0]), (37, wht[6]), (38, wht[6]), (39, wht[4]), (40, wht[2]), (41, wht[0])],
        7: [(36, wht[0]), (37, wht[6]), (38, wht[3]), (39, wht[0])],
        8: [(37, crm[5])],
    }
    for qy, pts in quill_rows.items():
        for qx, qcol in pts:
            c.set(qx, qy, qcol)

    return c.img


def draw_wishing_well_teapot() -> Image.Image:
    c = PixelCanvas(32, 32)
    blue = PAL["blue"]
    navy = PAL["navy"]
    pave = PAL["pavement"]
    wht = PAL["white"]
    cwht = PAL["coolwhite"]
    red = PAL["red"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    grn = PAL["green"]
    teal = PAL["teal"]
    pink = PAL["pink"]

    # 1. Opaque contact shadow under the flat foot
    c.hline(10, 27, 29, pave[1])
    c.hline(12, 25, 29, pave[0])
    c.hline(12, 25, 30, pave[1])
    c.hline(14, 23, 30, pave[0])

    # 2. Deep blue teapot body (cx=18.5, x=9..28, y=12..27) + flat foot (x=12..25, y=27..29)
    body_mask = set()
    for y in range(12, 27):
        for x in range(9, 29):
            dx = (x - 18.5) / 9.2
            dy = (y - 19.6) / 7.5
            if dx * dx + dy * dy <= 1.0:
                body_mask.add((x, y))
    # Top 3/4 shoulder ellipse union
    for y in range(11, 17):
        for x in range(11, 27):
            dx = (x - 18.5) / 7.6
            dy = (y - 13.6) / 2.9
            if dx * dx + dy * dy <= 1.0:
                body_mask.add((x, y))

    # Outline teapot body
    for x, y in sorted(body_mask):
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in body_mask:
                is_edge = True
                break
        if is_edge:
            c.set(x, y, blue[0] if (x < 18 and y < 20) else navy[0])
        else:
            dist = math.hypot(x - 14.8, (y - 16.5) * 1.1)
            if dist < 2.4:
                col = blue[5]
            elif dist < 4.8:
                col = blue[4]
            elif dist < 7.5:
                col = blue[3]
            elif dist < 10.0:
                col = blue[2]
            elif dist < 12.2:
                col = blue[1]
            else:
                col = navy[1]

            # Subtle wishing-well horizontal masonry/glaze groove at y=22..23
            if y == 22 and col in (blue[4], blue[3], blue[2]):
                idx = blue.index(col)
                col = blue[max(1, idx - 1)]
            elif y == 23 and col in (blue[2], blue[3]) and x < 21:
                idx = blue.index(col)
                col = blue[min(5, idx + 1)]

            # Subtle bottom-right bounce light inside rim
            if x >= 25 and 21 <= y <= 24 and (x + 1, y) in body_mask:
                col = blue[2]
            c.set(x, y, col)

    # Glossy porcelain specular on top-left belly
    c.set(14, 17, cwht[5])
    c.set(14, 18, cwht[5])
    c.set(15, 17, blue[5])

    # Flat foot at bottom of teapot (x=12..25, y=27..29)
    c.hline(13, 24, 29, navy[0])
    c.set(12, 28, navy[0])
    c.set(25, 28, navy[0])
    c.hline(13, 15, 28, blue[4])
    c.hline(16, 19, 28, blue[3])
    c.hline(20, 22, 28, blue[2])
    c.hline(23, 24, 28, blue[1])

    c.set(12, 27, navy[0])
    c.set(25, 27, navy[0])
    c.hline(13, 17, 27, blue[1])
    c.hline(18, 24, 27, navy[1])

    # 3/4 Top plane shoulder highlight & recessed lid (x=13..24, y=10..16)
    for x in range(13, 25):
        for y in range(11, 17):
            dx = (x - 18.5) / 5.4
            dy = (y - 13.5) / 2.2
            d = dx * dx + dy * dy
            if 0.68 <= d <= 1.08:
                c.set(x, y, navy[0])
            elif d < 0.68:
                c.set(x, y, blue[5] if x < 17 else (blue[4] if x < 21 else blue[3]))

    # Front shoulder rim catchlight below lid
    c.hline(14, 18, 16, blue[5])
    c.hline(19, 22, 16, blue[4])

    # Round lid knob/finial at (17..20, 10..12)
    c.hline(18, 19, 10, navy[0])
    c.set(17, 11, navy[0])
    c.set(18, 11, blue[5])
    c.set(19, 11, blue[3])
    c.set(20, 11, navy[0])
    c.set(17, 12, navy[0])
    c.set(18, 12, blue[3])
    c.set(19, 12, blue[1])
    c.set(20, 12, navy[0])

    # 3. Spout & white cloud swelling around the spout (left side, x=1..11, y=8..23)
    # Upper/rear cloud puff behind spout tip
    back_cloud = set()
    for y in range(8, 14):
        for x in range(2, 10):
            if ((x - 5.3) / 3.2) ** 2 + ((y - 10.6) / 2.2) ** 2 <= 1.0:
                back_cloud.add((x, y))
    for x, y in back_cloud:
        is_edge = any((nx, ny) not in back_cloud for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            c.set(x, y, wht[0] if y <= 10 else cwht[0])
        else:
            c.set(x, y, wht[6] if (x + y < 16) else cwht[4])

    # Deep blue spout emerging from pot belly (x=8..11, y=18..23) up to mouth (x=4..7, y=11..14)
    spout_pts = [
        (8, 22, navy[0]), (9, 22, navy[0]), (10, 22, blue[1]),
        (7, 21, navy[0]), (8, 21, blue[2]), (9, 21, blue[2]), (10, 21, blue[3]),
        (6, 20, blue[0]), (7, 20, blue[3]), (8, 20, blue[3]), (9, 20, blue[4]),
        (5, 14, blue[0]), (6, 14, blue[3]), (7, 14, blue[2]), (8, 14, navy[0]),
        (4, 13, blue[0]), (5, 13, navy[0]), (6, 13, navy[0]), (7, 13, blue[4]), (8, 13, blue[0]),
        (4, 12, blue[0]), (5, 12, blue[5]), (6, 12, blue[5]), (7, 12, blue[0]),
        (5, 11, blue[0]), (6, 11, blue[0]),
    ]
    for sx, sy, scol in spout_pts:
        c.set(sx, sy, scol)

    # Swelling front cloud puffs wrapping around the middle of the spout (x=1..11, y=13..22)
    front_cloud = set()
    lobes = [
        (3.6, 16.5, 2.7, 2.8),
        (6.6, 18.2, 3.4, 2.8),
        (9.2, 17.2, 2.4, 2.3),
        (5.5, 15.4, 2.5, 1.9),
    ]
    for y in range(13, 23):
        for x in range(1, 12):
            for lcx, lcy, lrx, lry in lobes:
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    front_cloud.add((x, y))
                    break

    # Keep spout mouth at (4..7, 11..13) clearly visible peeking above the cloud wrap
    for sx, sy in ((4, 13), (5, 13), (6, 13), (7, 13), (5, 12), (6, 12)):
        front_cloud.discard((sx, sy))

    for x, y in front_cloud:
        is_edge = any((nx, ny) not in front_cloud for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            if (x, y - 1) in back_cloud and x in (2, 3):
                c.set(x, y, cwht[3])
            else:
                c.set(x, y, wht[0] if (y <= 16 and x <= 7) else cwht[0])
        else:
            if y <= 15 or (x <= 4 and y <= 17):
                col = wht[6]
            elif y <= 17:
                col = wht[5]
            elif y <= 19:
                col = cwht[4]
            else:
                col = cwht[3]
            # Soft internal puff crease for cloud volume
            if (x, y) in ((5, 17), (6, 17), (8, 18)):
                col = cwht[2]
            c.set(x, y, col)

    # 4. Thick rainbow handle rising high above the lid like a wishing-well arch (x=10..27, y=1..13)
    arch_interior = {}
    for y in range(1, 13):
        for x in range(9, 29):
            u = (x - 18.5) / 8.4
            v = (y - 12.5) / 11.2
            r = math.hypot(u, v)
            if 0.53 <= r <= 0.96:
                t = (r - 0.53) / (0.96 - 0.53)  # 0.0 inner -> 1.0 outer
                shade_right = x > 20
                if t >= 0.80:
                    col = red[3] if shade_right else red[4]
                    band = "red"
                elif t >= 0.60:
                    col = org[4] if shade_right else (yel[5] if x < 17 and y < 6 else yel[4])
                    band = "yel"
                elif t >= 0.40:
                    col = grn[3] if shade_right else grn[4]
                    band = "grn"
                elif t >= 0.20:
                    col = blue[4] if shade_right else teal[4]
                    band = "blue"
                else:
                    col = pink[3] if shade_right else pink[4]
                    band = "pink"
                arch_interior[(x, y)] = (col, band, r)

    # 1px dark ramp outline around the thick rainbow arch
    arch_outlines = {}
    for (x, y), (_, band, r) in arch_interior.items():
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if ny <= 12 and (nx, ny) not in arch_interior:
                if r > 0.74:
                    ocol = red[0] if nx <= 22 else PAL["maple"][0]
                elif band in ("yel", "grn"):
                    ocol = yel[0] if band == "yel" else grn[0]
                else:
                    ocol = pink[0] if r < 0.65 else blue[0]
                arch_outlines[(nx, ny)] = ocol

    for (ox, oy), ocol in arch_outlines.items():
        c.set(ox, oy, ocol)
    for (ax, ay), (acol, _, _) in arch_interior.items():
        c.set(ax, ay, acol)

    # Teapot handle socket lugs anchoring the rainbow arch to the shoulders (y=12..13)
    c.hline(10, 14, 13, navy[0])
    c.hline(11, 13, 12, blue[4])
    c.set(10, 12, navy[0])
    c.set(14, 12, navy[0])

    c.hline(23, 27, 13, navy[0])
    c.hline(24, 26, 12, blue[2])
    c.set(23, 12, navy[0])
    c.set(27, 12, navy[0])

    return c.img


def draw_wax_moon_lamp() -> Image.Image:
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    conc = PAL["concrete"]
    pave = PAL["pavement"]
    wht = PAL["white"]
    roof = PAL["rooftile"]
    pink = PAL["pink"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    dwood = PAL["darkwood"]

    # 1. Opaque soft contact shadow under the violet floor saucer
    for y in range(27, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.8) ** 2 + ((y - 28.4) / 2.1) ** 2
            if d <= 1.0:
                c.set(x, y, pave[0] if d < 0.55 else pave[1])

    # 2. Violet floor saucer in 3/4 top-down view (x=3..28, y=17..28)
    saucer_all = set()
    saucer_top = {}
    for y in range(17, 29):
        for x in range(3, 29):
            d_top = ((x - 15.5) / 12.4) ** 2 + ((y - 21.5) / 4.5) ** 2
            d_bot = ((x - 15.5) / 10.2) ** 2 + ((y - 24.4) / 3.8) ** 2
            if d_top <= 1.0 or (y >= 22 and d_bot <= 1.0):
                saucer_all.add((x, y))
                if d_top <= 1.0:
                    saucer_top[(x, y)] = d_top

    for x, y in saucer_all:
        is_edge = any((nx, ny) not in saucer_all for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            c.set(x, y, ink[0])
        elif (x, y) in saucer_top:
            dt = saucer_top[(x, y)]
            if dt >= 0.58:
                # Thick rolled violet rim
                if y <= 21 and x <= 17:
                    col = wht[2] if dt < 0.85 else wht[1]
                elif x <= 12:
                    col = wht[1]
                elif y >= 24 and x <= 18:
                    col = wht[0]
                elif x <= 22:
                    col = conc[1]
                else:
                    col = ink[2]
            else:
                # Recessed inner saucer basin catching warm candlelight on right
                if y <= 19 and x <= 16:
                    col = ink[1]
                elif x >= 19:
                    col = pink[2] if y >= 21 else pink[1]
                elif x >= 14:
                    col = roof[1]
                else:
                    col = ink[2]
            c.set(x, y, col)
        else:
            # Curved front outer wall of floor saucer
            if x <= 10:
                col = wht[0]
            elif x <= 15:
                col = conc[1]
            elif x <= 21:
                col = roof[1]
            else:
                col = ink[1]
            c.set(x, y, col)

    # 3. Thick crescent of golden wax standing in saucer + lower curve pooling over front rim
    wax_mask = set()
    # Upright thick crescent moon body
    for y in range(4, 25):
        for x in range(5, 27):
            d_out = math.hypot(x - 15.8, y - 13.8)
            d_in = math.hypot(x - 17.2, y - 10.5)
            if d_out <= 10.0 and d_in >= 5.4:
                # Clip right side to y >= 13 for the shorter right horn
                if x >= 18 and y < 13:
                    continue
                wax_mask.add((x, y))

    # Graceful rounded tip on the taller left horn (y=3..4)
    for tx, ty in ((14, 4), (15, 4), (16, 4), (15, 3), (16, 3)):
        wax_mask.add((tx, ty))

    # 3/4 elliptical candle plateau on top of the shorter right horn (x=21..25, y=12..14)
    horn_top = set()
    for y in range(12, 15):
        for x in range(21, 26):
            if ((x - 23.2) / 2.4) ** 2 + ((y - 13.0) / 1.2) ** 2 <= 1.0:
                wax_mask.add((x, y))
                horn_top.add((x, y))

    # Molten wax pool inside basin + 3 thick drip lobes pooling OVER the front violet rim (y=21..29)
    pool_lobes = [
        (16.2, 22.6, 5.8, 2.0),   # wide molten pool in saucer basin
        (16.5, 24.5, 4.8, 1.8),   # broad apron crossing over the front rim
        (13.2, 25.8, 1.5, 2.2),   # left rim-spillover lobe
        (16.5, 26.5, 1.9, 2.9),   # center deep rim-spillover lobe
        (19.8, 25.6, 1.5, 2.0),   # right rim-spillover lobe
    ]
    spill_zone = set()
    for y in range(21, 30):
        for x in range(10, 23):
            for lcx, lcy, lrx, lry in pool_lobes:
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    wax_mask.add((x, y))
                    if y >= 23:
                        spill_zone.add((x, y))
                    break

    # Shade and outline the golden wax crescent & rim spillover
    for x, y in wax_mask:
        is_edge = any((nx, ny) not in wax_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            c.set(x, y, yel[0])
            continue

        if (x, y) in horn_top:
            # Warm molten wax pool directly under the flame
            c.set(x, y, org[4] if (x == 23 and y == 13) else yel[5])
            continue

        # 3/4 top-down inner concave saddle plane & upper-left bevel catchlight
        above_empty = (x, y - 1) not in wax_mask or (x, y - 2) not in wax_mask
        left_empty = (x - 1, y) not in wax_mask or (x - 2, y) not in wax_mask

        if above_empty and y <= 19:
            col = yel[5]
        elif left_empty and x <= 14 and y <= 20:
            col = yel[5] if y <= 14 else yel[4]
        elif (x, y) in spill_zone:
            # Glossy pooled wax draping over the saucer's front rim
            if y <= 24:
                col = yel[4] if x <= 18 else yel[3]
            elif y <= 26:
                col = yel[3] if x <= 18 else yel[2]
            else:
                col = yel[2] if x <= 17 else yel[1]
        else:
            # Volumetric shading across thick golden crescent body + warm glow near right flame
            if x >= 21 and y <= 17:
                col = org[4] if x <= 23 else org[3]
            elif x + y < 25:
                col = yel[4]
            elif x + y < 33:
                col = yel[3]
            elif x + y < 39:
                col = yel[2]
            else:
                col = yel[1]
        c.set(x, y, col)

    # Sculpted drip creases & specular wax droplets on the spillover & shorter candle horn
    c.set(15, 26, yel[1])
    c.set(15, 27, yel[0])
    c.set(18, 26, yel[1])
    c.set(13, 25, yel[5])
    c.set(16, 25, yel[5])
    c.set(16, 26, yel[4])
    c.set(19, 25, yel[4])
    # Small wax drip down the front of the shorter horn below the flame
    c.set(22, 14, yel[5])
    c.set(22, 15, yel[5])
    c.set(22, 16, yel[4])

    # 4. Glowing candle flame on the shorter right horn (x=21..26, y=3..12)
    flame_rows = {
        3: [(23, org[0])],
        4: [(22, org[0]), (23, org[3]), (24, org[0])],
        5: [(22, org[0]), (23, org[4]), (24, org[3]), (25, org[0])],
        6: [(21, org[0]), (22, org[3]), (23, yel[4]), (24, org[4]), (25, org[0])],
        7: [(21, org[0]), (22, org[4]), (23, yel[5]), (24, yel[5]), (25, org[3]), (26, org[0])],
        8: [(21, org[0]), (22, yel[4]), (23, yel[5]), (24, yel[5]), (25, org[4]), (26, org[0])],
        9: [(21, org[0]), (22, yel[5]), (23, wht[6]), (24, wht[6]), (25, yel[4]), (26, org[0])],
        10: [(21, org[0]), (22, org[4]), (23, wht[6]), (24, wht[6]), (25, yel[5]), (26, org[0])],
        11: [(22, org[1]), (23, dwood[1]), (24, yel[5]), (25, org[1])],
        12: [(23, dwood[1])],
    }
    for fy, pts in flame_rows.items():
        for fx, fcol in pts:
            c.set(fx, fy, fcol)

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wizards-inkcap-desk", (48, 32), draw_wizards_inkcap_desk()),
        ("fa-wishing-well-teapot", (32, 32), draw_wishing_well_teapot()),
        ("fa-wax-moon-lamp", (32, 32), draw_wax_moon_lamp()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()