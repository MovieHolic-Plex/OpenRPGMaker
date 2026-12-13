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
TRANSPARENT = (0, 0, 0, 0)


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.put(x, y, color)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.put(x, y, color)


def build_giants_belt_pulley() -> Image.Image:
    c = PixelCanvas(32, 32)
    cha = PAL["cha"]
    steel = PAL["steel"]
    ibushi = PAL["ibushi"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows (opaque dark ramp pixels)
    c.fill_ellipse(22.2, 21.0, 7.2, 2.5, asphalt[0])
    c.fill_ellipse(22.2, 21.0, 5.6, 1.6, kuro[0])
    c.rect(4, 25, 22, 28, asphalt[0])
    c.hline(6, 20, 29, asphalt[0])
    c.rect(3, 23, 8, 26, asphalt[0])
    c.rect(5, 26, 20, 28, kuro[0])
    c.rect(4, 24, 7, 26, kuro[0])

    # 2. Incoming massive leather suspender tail (top-left entering pulley throat)
    for x in range(2, 19):
        y0 = 3 + (x - 2) // 5
        c.put(x, y0, cha[0])  # top outline
        # 3/4 top leather plane (5px wide)
        stitch_hi = cha[7] if (4 <= x <= 16 and x % 2 == 0) else cha[5]
        c.put(x, y0 + 1, stitch_hi)
        c.put(x, y0 + 2, cha[6] if x < 11 else cha[5])
        c.put(x, y0 + 3, cha[5] if x < 13 else cha[4])
        stitch_lo = cha[6] if (4 <= x <= 16 and x % 2 == 0) else cha[4]
        c.put(x, y0 + 4, stitch_lo)
        c.put(x, y0 + 5, cha[5] if x < 10 else cha[3])  # front-top ridge
        # Front vertical leather thickness (2px)
        c.put(x, y0 + 6, cha[2])
        c.put(x, y0 + 7, cha[1])
        c.put(x, y0 + 8, cha[0])  # bottom outline

    # Left cut end of incoming strap
    c.vline(2, 3, 11, cha[0])
    c.vline(3, 4, 8, cha[5])
    c.vline(3, 9, 10, cha[2])
    # Punched belt holes on incoming strap
    for hx, hy in ((6, 6), (11, 7)):
        c.put(hx, hy, cha[0])
        c.put(hx + 1, hy, cha[0])
        c.put(hx, hy + 1, cha[1])
        c.put(hx + 1, hy + 1, cha[6])

    # 3. Squat iron pulley lying on its side (x: 15..30, y: 3..22)
    # Iron swivel mooring ring & bracket on back-right
    ring_mask = set()
    for y in range(2, 10):
        for x in range(24, 31):
            d_out = ((x - 27.3) / 3.1) ** 2 + ((y - 5.6) / 2.6) ** 2
            d_in = ((x - 27.7) / 1.1) ** 2 + ((y - 5.6) / 0.85) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                ring_mask.add((x, y))
    for x, y in ring_mask:
        is_edge = any((x + dx, y + dy) not in ring_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, steel[0])
        else:
            c.put(x, y, steel[5] if (x + y < 33) else steel[3])
    c.put(27, 4, steel[6])

    # Bottom iron cheek plate rim of squat pulley
    bot_plate = set()
    for y in range(13, 23):
        for x in range(15, 30):
            if ((x - 22.0) / 7.2) ** 2 + ((y - 17.2) / 4.4) ** 2 <= 1.0:
                bot_plate.add((x, y))
    for x, y in bot_plate:
        is_edge = any((x + dx, y + dy) not in bot_plate for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, steel[0])
        elif y >= 20:
            c.put(x, y, steel[3] if x < 23 else steel[2])
        else:
            c.put(x, y, steel[1])

    # Recessed grooved iron sheave wheel inside pulley housing
    for y in range(12, 20):
        for x in range(17, 28):
            if ((x - 22.4) / 5.3) ** 2 + ((y - 15.3) / 3.4) ** 2 <= 1.0:
                if y == 16:
                    c.put(x, y, kuro[0])  # deep sheave groove
                elif y == 15:
                    c.put(x, y, ibushi[3] if x < 24 else ibushi[2])
                elif y == 17:
                    c.put(x, y, ibushi[4] if x < 24 else ibushi[2])
                else:
                    c.put(x, y, ibushi[2])
    # Right housing spacer post
    c.vline(27, 13, 19, steel[2])
    c.vline(28, 13, 19, steel[0])

    # Leather strap curving around the grooved wheel inside the pulley throat
    for y in range(12, 20):
        for x in range(14, 23):
            if ((x - 19.2) / 4.4) ** 2 + ((y - 15.5) / 3.6) ** 2 <= 1.0:
                if y == 12 or x == 22:
                    c.put(x, y, cha[0])
                elif y <= 15:
                    c.put(x, y, cha[3] if x > 18 else cha[4])
                elif y <= 17:
                    c.put(x, y, cha[4] if x < 19 else cha[2])
                else:
                    c.put(x, y, cha[2])

    # Top iron cheek plate of pulley (3/4 top horizontal plane + 1px front lip)
    top_ellipse = set()
    for y in range(5, 16):
        for x in range(15, 30):
            if ((x - 22.0) / 7.2) ** 2 + ((y - 10.0) / 4.3) ** 2 <= 1.0:
                top_ellipse.add((x, y))
    top_plate_full = set(top_ellipse) | {(x, y + 1) for (x, y) in top_ellipse}

    for x, y in top_plate_full:
        is_outer = any((x + dx, y + dy) not in top_plate_full for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            c.put(x, y, steel[0])
        elif (x, y) not in top_ellipse:
            c.put(x, y, steel[2] if x < 22 else steel[1])
        else:
            # 3/4 top iron face shading from top-left light
            score = (22.0 - x) * 0.55 + (10.0 - y) * 1.1
            if (x, y + 1) not in top_ellipse and x < 24:
                c.put(x, y, steel[5])  # crisp front-top bevel highlight
            elif score > 3.2:
                c.put(x, y, steel[6])
            elif score > 1.2:
                c.put(x, y, steel[5])
            elif score > -1.4:
                c.put(x, y, steel[4])
            else:
                c.put(x, y, steel[3])

    # Raised central axle hub bolt on top cheek plate
    c.rect(20, 9, 24, 11, steel[0])
    c.hline(21, 23, 8, steel[0])
    c.hline(21, 23, 12, steel[0])
    c.put(21, 9, steel[6])
    c.put(22, 9, steel[5])
    c.put(23, 9, steel[4])
    c.put(21, 10, steel[5])
    c.put(22, 10, steel[4])
    c.put(23, 10, steel[2])
    c.put(21, 11, steel[3])
    c.put(22, 11, steel[2])
    c.put(23, 11, steel[1])

    # Cheek plate rivets
    for rx, ry in ((17, 10), (22, 7), (26, 9), (18, 12), (26, 11)):
        c.put(rx, ry, steel[6])
        c.put(rx + 1, ry, steel[2])

    # 4. Lower strap emerging from pulley & thick 3D U-fold on front-left
    # Under-layer running from pulley throat (x=19) to left fold (x=4)
    for x in range(4, 20):
        y_top = 14 + max(0, (14 - x) // 5)
        c.put(x, y_top, cha[0])
        shade_top = cha[2] if x >= 16 else (cha[4] if x >= 11 else cha[5])
        c.put(x, y_top + 1, shade_top)
        c.put(x, y_top + 2, cha[3] if x >= 15 else cha[4])
        c.put(x, y_top + 3, cha[2] if x >= 14 else cha[3])

    # Rounded 180-degree thick leather fold on front-left (x: 2..8, y: 15..26)
    c.vline(2, 17, 23, cha[0])
    c.put(3, 15, cha[0])
    c.put(3, 16, cha[0])
    c.put(3, 24, cha[0])
    c.put(3, 25, cha[0])
    c.hline(4, 6, 15, cha[0])
    c.hline(4, 6, 26, cha[0])

    # Lit curved leather outer bend
    c.rect(3, 17, 6, 19, cha[6])
    c.put(4, 16, cha[7])
    c.put(5, 16, cha[7])
    c.put(3, 18, cha[7])
    c.put(4, 17, cha[7])
    c.rect(3, 20, 6, 22, cha[4])
    c.rect(3, 23, 6, 24, cha[3])
    c.hline(4, 6, 25, cha[2])
    # Dark compressed inner fold crease separating under-strap and folded-back strap
    c.hline(5, 9, 18, cha[0])
    c.hline(6, 9, 19, cha[1])

    # Folded-back broad front strap (x: 6..23, y: 17..27)
    for x in range(6, 24):
        c.put(x, 17, cha[0])  # back top outline of folded layer
        st = cha[7] if (x % 2 == 1 and x < 22) else cha[5]
        c.put(x, 18, cha[6] if x < 14 else cha[5])  # 3/4 top plane of folded strap
        c.put(x, 19, st)
        c.put(x, 20, cha[5] if x < 14 else cha[4])  # top-front ridge
        # Broad front-facing leather face
        c.put(x, 21, cha[4] if x < 18 else cha[3])
        c.put(x, 22, cha[4] if x < 16 else cha[3])
        c.put(x, 23, cha[3])
        c.put(x, 24, cha[3] if x < 16 else cha[2])
        c.put(x, 25, cha[2])
        c.put(x, 26, cha[1])
        c.put(x, 27, cha[0])  # bottom outline

    # Right beveled tip of the folded-back strap sticking past the clasp (x: 21..24)
    c.put(23, 17, TRANSPARENT)
    c.put(23, 27, TRANSPARENT)
    c.put(23, 18, cha[0])
    c.put(23, 26, cha[0])
    c.vline(24, 19, 25, cha[0])
    c.put(22, 23, cha[0])  # extra punched hole near tip

    # Vertical leather keeper loop clamping the folded strap (x: 7..9, y: 17..27)
    c.vline(6, 18, 26, cha[1])
    c.vline(10, 18, 26, cha[0])
    c.rect(7, 17, 9, 17, cha[0])
    c.rect(7, 18, 9, 19, cha[6])
    c.put(8, 18, cha[7])
    c.rect(7, 20, 9, 24, cha[5])
    c.vline(9, 20, 25, cha[3])
    c.rect(7, 25, 9, 26, cha[2])
    c.rect(7, 27, 9, 27, cha[0])

    # 5. Square brass clasp facing forward (x: 11..20, y: 18..28)
    c.rect(11, 18, 20, 28, yellow[0])
    # Top 3/4 bevel & front bar of square brass frame
    c.hline(12, 16, 19, yellow[5])
    c.hline(17, 19, 19, yellow[4])
    c.hline(12, 17, 20, yellow[4])
    c.hline(18, 19, 20, yellow[3])
    # Left vertical brass bar
    c.vline(12, 19, 26, yellow[4])
    c.put(12, 19, yellow[5])
    c.put(12, 20, yellow[5])
    c.vline(13, 20, 26, yellow[3])
    # Right vertical brass bar
    c.vline(18, 21, 25, yellow[1])
    c.vline(19, 20, 26, yellow[3])
    c.put(19, 26, yellow[2])
    # Bottom horizontal brass bar
    c.hline(12, 18, 26, yellow[3])
    c.hline(12, 19, 27, yellow[1])
    c.hline(13, 16, 27, yellow[2])

    # Recessed leather window & brass prong inside square clasp (x: 14..17, y: 21..25)
    c.rect(14, 21, 17, 25, cha[3])
    c.hline(14, 17, 21, cha[0])  # cast shadow under top brass bar
    c.hline(14, 17, 25, cha[2])
    # Punched hole & locking brass clasp prong
    c.rect(16, 22, 17, 24, cha[0])
    c.hline(13, 16, 23, yellow[5])
    c.put(16, 23, yellow[4])
    c.hline(14, 16, 24, yellow[1])

    return c.img


def build_cave_expedition_sediment_jar() -> Image.Image:
    c = PixelCanvas(32, 32)
    glass = PAL["glass"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    rooftile = PAL["rooftile"]
    floorwood = PAL["floorwood"]
    pavement = PAL["pavement"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under bottle & both wooden chocks
    c.rect(2, 28, 29, 29, asphalt[0])
    c.hline(5, 26, 30, asphalt[0])
    c.rect(3, 28, 28, 29, kuro[0])

    # 2. Squat square glass bottle silhouette & dark cave-tinted interior
    c.rect(10, 8, 21, 10, glass[1])
    c.rect(9, 9, 22, 10, glass[1])
    c.rect(8, 10, 23, 27, glass[1])
    c.rect(7, 11, 24, 27, glass[1])
    # Slightly lighter upper-left back glass refraction
    c.rect(9, 11, 16, 16, glass[2])

    # 3. Three sharply sloping layers of cave sand visible through the front (x: 9..22, y: 11..26)
    for x in range(9, 23):
        dx = x - 9
        y1 = 13 + (dx * 6) // 13  # Top silt slope: 13 -> 19
        y2 = 17 + (dx * 6) // 13  # Middle ochre sand slope: 17 -> 23
        y3 = 21 + (dx * 5) // 13  # Bottom dark mineral sediment slope: 21 -> 26

        # 3/4 receding top surface of the uppermost sand layer seen through glass shoulder
        y_back = max(12, y1 - 2)
        for yt in range(y_back, y1):
            c.put(x, yt, cream[5] if x < 16 else cream[4])

        # Front cross-section strata
        for y in range(y1, 27):
            grain = (x * 7 + y * 13) % 7
            if y < y2:
                # Layer 1: fine pale limestone cave silt
                if y == y1:
                    col = cream[6] if x < 16 else cream[5]
                elif y == y2 - 1 and x >= 16:
                    col = cream[2]
                else:
                    if x <= 13:
                        col = cream[4] if grain == 0 else cream[5]
                    elif x <= 18:
                        col = cream[5] if grain == 1 else (cream[3] if grain == 2 else cream[4])
                    else:
                        col = cream[2] if grain == 0 else cream[3]
                c.put(x, y, col)
            elif y < y3:
                # Layer 2: rust-ochre cave sand
                if y == y2:
                    col = rooftile[5] if x < 16 else rooftile[4]
                elif y == y3 - 1:
                    col = floorwood[1] if x >= 17 else rooftile[2]
                else:
                    if x <= 13:
                        col = rooftile[5] if grain == 0 else rooftile[4]
                    elif x <= 18:
                        col = rooftile[4] if grain == 1 else rooftile[3]
                    else:
                        col = floorwood[1] if grain == 2 else floorwood[2]
                c.put(x, y, col)
            else:
                # Layer 3: coarse dark slate/basalt cave grit
                if y == y3:
                    col = pavement[4] if x < 16 else pavement[3]
                else:
                    if x <= 13:
                        col = pavement[4] if grain == 0 else pavement[3]
                    elif x <= 18:
                        col = pavement[3] if grain == 1 else pavement[2]
                    else:
                        col = pavement[0] if grain == 2 else pavement[1]
                c.put(x, y, col)

    # Small mineral pebbles in bottom dark layer
    c.put(11, 24, pavement[5])
    c.put(12, 24, pavement[1])
    c.put(15, 25, pavement[4])
    c.put(10, 26, pavement[1])

    # 4. Bottle 3/4 top square shoulder, walls, thick glass base & specular highlights
    # 3/4 Top shoulder plane (y: 8..12)
    c.hline(9, 16, 9, glass[4])
    c.hline(17, 22, 9, glass[3])
    c.hline(8, 16, 10, glass[5])
    c.hline(17, 23, 10, glass[3])
    c.hline(8, 15, 11, glass[5])
    c.hline(16, 20, 11, glass[4])
    c.hline(21, 23, 11, glass[2])
    c.put(9, 10, glass[6])
    c.put(10, 10, glass[6])
    # Crisp horizontal square-shoulder front ridge at y = 12
    c.hline(8, 16, 12, glass[6])
    c.hline(17, 21, 12, glass[5])
    c.hline(22, 23, 12, glass[3])

    # Left & right thick glass vertical walls
    c.vline(8, 12, 20, glass[5])
    c.vline(8, 21, 26, glass[4])
    c.put(8, 12, glass[6])
    c.put(8, 13, glass[6])
    c.vline(23, 12, 18, glass[3])
    c.vline(23, 19, 25, glass[2])
    c.vline(23, 26, 27, glass[1])

    # Heavy refracted square glass base (y = 27)
    c.hline(8, 14, 27, glass[5])
    c.hline(15, 19, 27, glass[4])
    c.hline(20, 22, 27, glass[2])
    c.put(9, 27, glass[6])
    c.put(10, 27, glass[6])

    # Bottle dark glass outer contour
    c.put(9, 8, glass[0])
    c.put(22, 8, glass[0])
    c.put(8, 9, glass[0])
    c.put(23, 9, glass[0])
    c.vline(7, 10, 27, glass[0])
    c.vline(24, 10, 27, glass[0])
    c.hline(8, 23, 28, glass[0])

    # Front glass specular shine streak crossing over air & sloping sand layers
    c.put(10, 13, coolwhite[5])
    c.put(10, 14, coolwhite[5])
    c.put(11, 13, glass[6])
    c.put(10, 15, cream[6])
    c.put(10, 16, cream[6])
    c.put(10, 17, rooftile[6])
    c.put(10, 18, rooftile[5])
    c.put(10, 21, glass[5])
    c.put(10, 22, glass[5])
    c.put(10, 23, glass[4])
    # Upper-right inner glass reflection on empty airspace
    c.vline(21, 14, 17, glass[4])
    c.put(20, 14, glass[3])

    # 5. Wide glass mouth collar & flat cork on top (x: 9..22, y: 3..9)
    # Submerged cork base visible through glass neck at y = 9
    c.hline(11, 16, 9, straw[3])
    c.hline(17, 20, 9, straw[2])
    # Glass mouth rim lip at y = 7..8
    c.put(9, 7, glass[0])
    c.put(22, 7, glass[0])
    c.hline(10, 16, 8, glass[6])
    c.hline(17, 20, 8, glass[5])
    c.put(21, 8, glass[3])

    # Flat cork stopper sitting in mouth (x: 10..21, y: 3..7)
    c.hline(11, 20, 3, cedar[0])
    c.vline(10, 4, 7, cedar[0])
    c.vline(21, 4, 7, cedar[0])
    # 3/4 flat top plane of cork (y: 4..5)
    c.hline(11, 16, 4, cedar[6])
    c.hline(17, 20, 4, cedar[5])
    c.hline(11, 15, 5, cedar[5])
    c.hline(16, 20, 5, cedar[4])
    # Porous cork texture pits on top
    c.put(13, 4, cedar[4])
    c.put(18, 4, cedar[3])
    c.put(15, 5, cedar[3])
    # Short vertical front edge of flat cork (y: 6..7)
    c.hline(11, 14, 6, cedar[4])
    c.hline(15, 18, 6, cedar[3])
    c.hline(19, 20, 6, cedar[2])
    c.hline(11, 15, 7, cedar[2])
    c.hline(16, 20, 7, cedar[1])

    # 6. Two 3D wooden chocks wedging the lower left & right flanks of the bottle
    # Left wooden chock (x: 1..7, y: 17..28)
    c.vline(7, 17, 28, wood[0])
    c.vline(1, 22, 27, wood[0])
    c.hline(1, 7, 28, wood[0])
    c.hline(5, 6, 17, wood[0])
    for x in range(2, 7):
        y_back = 21 - (x - 2)   # 21 down to 17
        y_front = 24 - (x - 2)  # 24 down to 20
        c.put(x, y_back, wood[0])
        # 3/4 sloping top wedge plane
        for y in range(y_back + 1, y_front):
            c.put(x, y, wood[6] if x <= 4 else wood[5])
        c.put(x, y_front, wood[6])  # lit front-top wedge bevel
        # Vertical front wedge face
        for y in range(y_front + 1, 28):
            if y == 27:
                c.put(x, y, wood[2])
            elif y == 25 and x >= 4:
                c.put(x, y, wood[3])  # wood grain line
            else:
                c.put(x, y, wood[4] if x <= 4 else wood[3])

    # Right wooden chock (x: 24..30, y: 17..28)
    c.vline(24, 17, 28, wood[0])
    c.vline(30, 22, 27, wood[0])
    c.hline(24, 30, 28, wood[0])
    c.hline(25, 26, 17, wood[0])
    for x in range(25, 30):
        dx = x - 25
        y_back = 17 + dx   # 17 down to 21
        y_front = 20 + dx  # 20 down to 24
        c.put(x, y_back, wood[0])
        # 3/4 sloping top wedge plane (shaded slightly away from top-left light)
        for y in range(y_back + 1, y_front):
            c.put(x, y, wood[4] if dx < 3 else wood[3])
        c.put(x, y_front, wood[5] if dx < 3 else wood[4])  # front-top wedge bevel
        # Shaded vertical front wedge face
        for y in range(y_front + 1, 28):
            if y == 27 or x == 29:
                c.put(x, y, wood[1])
            elif y == 25 and x <= 27:
                c.put(x, y, wood[1])  # wood grain line
            else:
                c.put(x, y, wood[3] if dx <= 1 else wood[2])

    return c.img


def build_upended_shield_litter() -> Image.Image:
    c = PixelCanvas(48, 32)
    steel = PAL["steel"]
    white = PAL["white"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    red = PAL["red"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under projecting poles & wedged blanket
    c.rect(8, 25, 15, 29, asphalt[0])
    c.hline(9, 14, 30, asphalt[0])
    c.rect(9, 26, 14, 29, kuro[0])

    c.rect(33, 25, 40, 29, asphalt[0])
    c.hline(34, 39, 30, asphalt[0])
    c.rect(34, 26, 39, 29, kuro[0])

    c.rect(14, 25, 33, 28, asphalt[0])
    c.rect(16, 26, 31, 27, kuro[0])

    # 2. Rear ends of the two low carrying poles peeking behind the shield (y: 2..8)
    for px0 in (9, 33):
        c.hline(px0 + 1, px0 + 4, 2, cedar[0])
        c.vline(px0, 3, 8, cedar[0])
        c.vline(px0 + 5, 3, 8, cedar[0])
        for y in range(3, 9):
            c.put(px0 + 1, y, cedar[5])
            c.put(px0 + 2, y, cedar[6] if px0 == 9 else cedar[5])
            c.put(px0 + 3, y, cedar[4])
            c.put(px0 + 4, y, cedar[2])
        c.hline(px0 + 1, px0 + 3, 3, cedar[6] if px0 == 9 else cedar[5])

    # 3. Rolled red blanket wedged underneath the shield between the poles (x: 14..33, y: 20..27)
    c.hline(15, 32, 27, red[0])
    c.vline(14, 21, 26, red[0])
    c.vline(33, 21, 26, red[0])
    c.put(15, 20, red[0])
    c.put(32, 20, red[0])

    # Cylindrical rolled wool blanket body (x: 19..32, y: 20..26)
    for x in range(19, 33):
        c.put(x, 20, maple[0])
        c.put(x, 21, red[1])  # deep shadow under shield rim
        c.put(x, 22, red[3] if x < 29 else red[2])
        c.put(x, 23, red[4] if x < 30 else red[3])
        c.put(x, 24, red[4] if x < 28 else red[3])
        c.put(x, 25, red[2] if x < 29 else red[1])
        c.put(x, 26, red[1] if x < 27 else maple[1])

    # Soft wool highlights & fold creases on blanket belly
    c.hline(21, 23, 23, red[5])
    c.hline(26, 28, 23, red[5])
    c.put(22, 22, red[2])
    c.put(21, 24, red[3])
    c.put(21, 25, red[1])

    # Two curved cream camp-blanket stripes showing cylindrical roll volume
    for sx in (24, 29):
        c.put(sx, 21, cream[1])
        c.put(sx + 1, 22, cream[3])
        c.put(sx + 1, 23, cream[5] if sx == 24 else cream[4])
        c.put(sx + 1, 24, cream[4] if sx == 24 else cream[3])
        c.put(sx, 25, cream[2])
        c.put(sx, 26, cream[0])

    # Rolled spiral end on the front-left of the blanket (x: 15..19, y: 21..26)
    c.rect(15, 21, 19, 26, red[3])
    c.hline(15, 18, 21, red[4])
    c.vline(19, 22, 25, red[1])  # seam where spiral tuck meets cylinder
    # Spiral wool swirl
    for sx, sy in ((16, 22), (17, 22), (18, 23), (18, 24), (17, 25), (16, 25), (15, 24)):
        c.put(sx, sy, red[1])
    c.put(16, 23, red[5])
    c.put(17, 23, red[5])
    c.put(17, 24, red[4])
    c.put(16, 24, red[0])

    # 4. Two front carrying pole ends projecting toward the viewer (x: 9..14 and x: 33..38, y: 18..29)
    for idx, px0 in enumerate((9, 33)):
        c.vline(px0, 18, 28, cedar[0])
        c.vline(px0 + 5, 18, 28, cedar[0])
        c.hline(px0 + 1, px0 + 4, 29, cedar[0])

        # Cast shadow under shield rim (y: 18..19)
        c.rect(px0 + 1, 18, px0 + 4, 19, cedar[1])

        # Rope lashing binding shield & blanket to pole (y = 20)
        c.put(px0, 20, straw[0])
        c.put(px0 + 1, 20, straw[4])
        c.put(px0 + 2, 20, straw[5])
        c.put(px0 + 3, 20, straw[3])
        c.put(px0 + 4, 20, straw[2])
        c.put(px0 + 5, 20, straw[0])

        # 3/4 Top cylindrical handle plane of pole projecting forward (y: 21..24)
        for y in range(21, 25):
            c.put(px0 + 1, y, cedar[5])
            c.put(px0 + 2, y, cedar[6] if idx == 0 else cedar[5])
            c.put(px0 + 3, y, cedar[4])
            c.put(px0 + 4, y, cedar[2])

        # Circular cut front end-grain face projecting toward viewer (y: 25..28)
        c.put(px0, 25, cedar[0])
        c.put(px0 + 5, 25, cedar[0])
        c.hline(px0 + 1, px0 + 3, 25, cedar[6] if idx == 0 else cedar[5])
        c.put(px0 + 4, 25, cedar[4] if idx == 0 else cedar[3])

        # End-grain wood rings & heartwood center
        c.put(px0 + 1, 26, cedar[5] if idx == 0 else cedar[4])
        c.put(px0 + 2, 26, cedar[4] if idx == 0 else cedar[3])
        c.put(px0 + 3, 26, cedar[4] if idx == 0 else cedar[3])
        c.put(px0 + 4, 26, cedar[3] if idx == 0 else cedar[2])

        c.put(px0 + 1, 27, cedar[4] if idx == 0 else cedar[3])
        c.put(px0 + 2, 27, cedar[2] if idx == 0 else cedar[1])  # heartwood pith
        c.put(px0 + 3, 27, cedar[3])
        c.put(px0 + 4, 27, cedar[2])

        c.put(px0 + 1, 28, cedar[3] if idx == 0 else cedar[2])
        c.put(px0 + 2, 28, cedar[3] if idx == 0 else cedar[2])
        c.put(px0 + 3, 28, cedar[2])
        c.put(px0 + 4, 28, cedar[1])

    # 5. Broad round shield lying boss-up across the two poles (x: 4..43, y: 3..21)
    cx, cy = 23.5, 11.0
    rx, ry = 19.6, 8.2

    top_shield = set()
    for y in range(2, 22):
        for x in range(3, 45):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                top_shield.add((x, y))

    # Extrude 2px downward for the thick front-facing iron-bound shield rim
    full_shield = set(top_shield) | {(x, y + 1) for (x, y) in top_shield} | {(x, y + 2) for (x, y) in top_shield}

    for x, y in full_shield:
        is_silhouette = any((x + dx, y + dy) not in full_shield for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_silhouette:
            c.put(x, y, steel[0])
            continue

        if (x, y) not in top_shield:
            # Front vertical thickness of the shield rim
            if x < 18:
                c.put(x, y, steel[3])
            elif x <= 29:
                c.put(x, y, steel[2])
            else:
                c.put(x, y, steel[1])
            continue

        d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
        light = -((x - cx) / rx) * 0.65 - ((y - cy) / ry) * 0.75

        if d >= 0.78:
            # Broad outer riveted steel rim band on 3/4 top plane
            if (x, y + 1) not in top_shield:
                c.put(x, y, steel[5] if x < 28 else steel[4])  # front-top rim bevel
            elif light > 0.42:
                c.put(x, y, steel[6])
            elif light > 0.05:
                c.put(x, y, steel[5])
            elif light > -0.35:
                c.put(x, y, steel[4])
            else:
                c.put(x, y, steel[3])
        elif d >= 0.73:
            # Inner steel rim step / recessed wood shadow
            c.put(x, y, wood[0] if light > 0.0 else darkwood[3])
        else:
            # Seasoned oak planked shield face
            dx_b = abs(x - cx)
            dy_b = abs(y - cy)
            # Four diagonal iron reinforcement straps radiating from boss to rim
            if abs(dx_b - 2.2 * dy_b) < 0.95 and d > 0.28:
                c.put(x, y, steel[4] if light > 0.0 else steel[2])
            elif y in (7, 11, 15):
                c.put(x, y, darkwood[1])  # horizontal oak plank seam
            elif y in (8, 12, 16) and light > -0.1:
                c.put(x, y, floorwood[4] if light > 0.25 else wood[5])  # lit plank edge
            else:
                grain = (x * 5 + y * 3) % 9
                if light > 0.30:
                    c.put(x, y, floorwood[4] if grain == 0 else wood[5])
                elif light > -0.05:
                    c.put(x, y, wood[3] if grain == 1 else wood[4])
                elif light > -0.35:
                    c.put(x, y, wood[2] if grain == 0 else wood[3])
                else:
                    c.put(x, y, darkwood[2] if grain == 1 else wood[2])

    # Rivets studded along the top steel rim and front vertical rim wall
    top_rivets = ((8, 8), (15, 5), (24, 4), (32, 5), (39, 8), (39, 14), (32, 17), (15, 17), (8, 14))
    for rx_p, ry_p in top_rivets:
        c.put(rx_p, ry_p, steel[6])
        c.put(rx_p + 1, ry_p, steel[2])
    for fx_p, fy_p in ((11, 18), (17, 20), (24, 20), (30, 20), (36, 18)):
        c.put(fx_p, fy_p, steel[5])

    # 6. Prominent raised central steel boss ("lies boss-up")
    # Drop shadow cast by boss onto lower-right shield planks
    for y in range(9, 16):
        for x in range(19, 31):
            if ((x - 24.8) / 5.6) ** 2 + ((y - 12.0) / 3.1) ** 2 <= 1.0:
                c.put(x, y, darkwood[0])

    # Riveted circular steel boss flange resting flat on shield center
    flange = set()
    for y in range(8, 15):
        for x in range(18, 30):
            if ((x - 23.5) / 5.5) ** 2 + ((y - 11.2) / 3.0) ** 2 <= 1.0:
                flange.add((x, y))
    for x, y in flange:
        is_edge = any((x + dx, y + dy) not in flange for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, steel[0])
        else:
            c.put(x, y, steel[4] if x < 24 else steel[2])
    for fx, fy in ((19, 11), (28, 11), (23, 13)):
        c.put(fx, fy, steel[6])

    # High hemispherical steel dome protruding upward (x: 19..28, y: 5..13)
    dome = set()
    for y in range(5, 14):
        for x in range(19, 29):
            nx = (x - 23.5) / 4.5
            if abs(nx) <= 1.0:
                y_base = 11.2 + 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
                y_arch = 9.4 - 4.3 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y_arch <= y <= y_base:
                    dome.add((x, y))

    for x, y in dome:
        is_edge = any((x + dx, y + dy) not in dome for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Keep bottom-front seam soft dark steel against flange, crisp outline elsewhere
            if y >= 12 and (x, y + 1) in flange:
                c.put(x, y, steel[1])
            else:
                c.put(x, y, steel[0])
        else:
            dist = math.hypot(x - 21.6, (y - 7.3) * 1.15)
            if dist < 1.25:
                c.put(x, y, white[6])
            elif dist < 2.2:
                c.put(x, y, steel[6])
            elif dist < 3.4:
                c.put(x, y, steel[5])
            elif dist < 4.6:
                c.put(x, y, steel[4])
            elif dist < 5.7:
                c.put(x, y, steel[3])
            else:
                c.put(x, y, steel[2])

    return c.img


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_w
                y = idx // expected_w
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )

    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-belt-pulley", 32, 32, build_giants_belt_pulley()),
        ("fa-cave-expedition-sediment-jar", 32, 32, build_cave_expedition_sediment_jar()),
        ("fa-upended-shield-litter", 48, 32, build_upended_shield_litter()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()