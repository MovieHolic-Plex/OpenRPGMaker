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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


class PixelCanvas:
    def __init__(self, width: int = 32, height: int = 32) -> None:
        self.width = width
        self.height = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        for y in range(self.height):
            for x in range(self.width):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def point_in_tri(px: float, py: float, a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> bool:
    def edge(p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float]) -> float:
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])

    d1 = edge((px, py), a, b)
    d2 = edge((px, py), b, c)
    d3 = edge((px, py), c, a)
    eps = 1e-7
    has_neg = (d1 < -eps) or (d2 < -eps) or (d3 < -eps)
    has_pos = (d1 > eps) or (d2 > eps) or (d3 > eps)
    return not (has_neg and has_pos)


def draw_magic_carpetbag() -> Image.Image:
    c = PixelCanvas(32, 32)
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    aka = PAL["aka"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadow on the ground
    c.ellipse(15.0, 28.2, 13.0, 2.3, pavement[1])
    c.ellipse(15.0, 28.0, 10.8, 1.6, asphalt[0])

    # 2. Rear pair of brass feet peeking out at back-left and back-right corners
    for fx, is_left in ((2, True), (26, False)):
        c.rect(fx, 24, fx + 2, 26, yellow[0])
        if is_left:
            c.set(fx + 1, 25, yellow[4])
            c.set(fx + 2, 25, yellow[3])
            c.set(fx + 2, 24, yellow[2])
        else:
            c.set(fx, 25, yellow[1])
            c.set(fx + 1, 25, yellow[2])
            c.set(fx, 24, yellow[1])

    # 3. Stiff rear leather handle framing the top of the opening (hollow loop at y=4)
    c.hline(10, 20, 1, wood[0])
    c.set(9, 2, wood[0])
    c.hline(10, 15, 2, wood[5])
    c.hline(16, 20, 2, wood[4])
    c.set(21, 2, wood[0])

    c.set(9, 3, wood[0])
    c.set(10, 3, wood[4])
    c.hline(11, 19, 3, wood[0])
    c.set(20, 3, wood[3])
    c.set(21, 3, wood[0])

    c.set(9, 4, wood[0])
    c.set(10, 4, wood[4])
    c.set(11, 4, wood[0])
    c.set(19, 4, wood[0])
    c.set(20, 4, wood[2])
    c.set(21, 4, wood[0])

    # 4. Bulging plum carpetbag body with woven Victorian tapestry brocade
    row_spans = {
        6: (6, 24),
        7: (5, 25),
        8: (5, 25),
        9: (4, 26),
        10: (4, 26),
        11: (4, 26),
        12: (4, 26),
        13: (4, 26),
        14: (3, 27),
        15: (3, 27),
        16: (2, 28),
        17: (2, 28),
        18: (2, 28),
        19: (2, 28),
        20: (2, 28),
        21: (2, 28),
        22: (2, 28),
        23: (3, 27),
        24: (3, 27),
        25: (4, 26),
        26: (5, 25),
        27: (7, 23),
    }

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 27
                or (y == 26 and (x <= 6 or x >= 24))
                or (y == 25 and (x == 4 or x == 26))
                or (y == 24 and (x == 3 or x == 27))
                or (y == 22 and (x == 2 or x == 28))
                or (y == 15 and (x == 3 or x == 27))
                or (y == 13 and (x == 4 or x == 26))
            )
            if is_border:
                c.set(x, y, pink[0] if (x + y < 38) else rooftile[0])
                continue

            # Top-left directional lighting across the rounded carpetbag bulge
            dist = math.hypot((x - 9.5) * 0.85, (y - 16.0) * 1.05)
            if dist < 5.2:
                base = pink[3]
            elif dist < 9.5:
                base = pink[2]
            elif dist < 13.8:
                base = pink[1]
            else:
                base = rooftile[1] if x < 23 else aka[1]

            # Subtle woven tapestry diamond motif
            if y >= 13 and x0 + 2 <= x <= x1 - 2:
                mx = (x - 3) % 4
                my = (y - 13) % 4
                if (mx == 1 and my == 1) or (mx == 3 and my == 3):
                    if dist < 7.0:
                        base = pink[4]
                    elif dist < 12.0:
                        base = pink[3]
                    else:
                        base = pink[2]
                elif (mx == 2 and my == 0) or (mx == 0 and my == 2):
                    if 5.5 < dist < 13.5:
                        base = cream[2] if dist < 8.5 else rooftile[2]

            # Side gusset piping seams
            if y >= 13 and (x == x0 + 2 or x == x1 - 2):
                base = pink[1] if x < 15 else rooftile[1]

            c.set(x, y, base)

    # 5. Open brass hinged frame & deep midnight-blue magical opening (y=5..12)
    c.hline(7, 23, 5, yellow[0])
    # Rear handle brass D-ring mounts on back bar
    c.rect(9, 5, 11, 6, yellow[0])
    c.set(10, 5, yellow[5])
    c.set(10, 6, yellow[3])
    c.rect(19, 5, 21, 6, yellow[0])
    c.set(20, 5, yellow[3])
    c.set(20, 6, yellow[2])

    c.set(6, 6, yellow[0])
    for x in range(7, 24):
        if x not in (9, 10, 11, 19, 20, 21):
            c.set(x, 6, yellow[4] if x < 16 else yellow[3])
    c.set(24, 6, yellow[0])

    # Interior rows (y=7..10)
    for y in range(7, 11):
        xl = 6 if y == 7 else 5
        xr = 30 - xl
        c.set(xl, y, yellow[0])
        c.set(xl + 1, y, yellow[5] if y <= 8 else yellow[4])
        c.set(xr - 1, y, yellow[3] if y == 7 else yellow[2])
        c.set(xr, y, yellow[0])

        for x in range(xl + 2, xr - 1):
            if x == xl + 2 or x == xr - 2:
                c.set(x, y, navy[0])
            elif y == 7:
                c.set(x, y, navy[3] if 9 <= x <= 14 else (navy[2] if x < 19 else navy[1]))
            elif y == 8:
                c.set(x, y, blue[1] if x < 16 else navy[1])
            elif y == 9:
                c.set(x, y, blue[0] if 10 <= x <= 17 else navy[0])
            else:
                c.set(x, y, navy[0])

    # Subtle magical glints deep inside the midnight-blue interior
    c.set(11, 8, blue[5])
    c.set(12, 8, blue[3])
    c.set(18, 9, yellow[4])

    # Front brass rim (y=11..12)
    c.set(5, 11, yellow[0])
    c.hline(6, 14, 11, yellow[5])
    c.hline(15, 24, 11, yellow[3])
    c.set(25, 11, yellow[0])
    c.hline(6, 24, 12, yellow[0])

    # Center brass latch plate dropping behind the front handle to the star clasp
    for y in range(12, 17):
        c.set(14, y, yellow[0])
        c.set(15, y, yellow[3] if y != 15 else yellow[1])
        c.set(16, y, yellow[0])

    # 6. Front stiff handle leaning forward, framing the front of the opening
    # Brass D-ring mounts on front rim
    c.rect(8, 11, 10, 12, yellow[0])
    c.set(9, 11, yellow[5])
    c.set(9, 12, yellow[3])
    c.rect(20, 11, 22, 12, yellow[0])
    c.set(21, 11, yellow[3])
    c.set(21, 12, yellow[2])

    # Handle side posts and hollow gap at y=12..13
    c.set(8, 12, wood[0])
    c.set(9, 12, wood[4])
    c.set(10, 12, wood[0])
    c.set(20, 12, wood[0])
    c.set(21, 12, wood[2])
    c.set(22, 12, wood[0])

    c.set(8, 13, wood[0])
    c.set(9, 13, wood[5])
    c.set(10, 13, wood[4])
    c.hline(11, 19, 13, wood[0])
    c.set(20, 13, wood[3])
    c.set(21, 13, wood[2])
    c.set(22, 13, wood[0])

    # Thick forward grip bar at y=14, bottom outline at y=15
    c.set(9, 14, wood[0])
    c.hline(10, 15, 14, wood[5])
    c.hline(16, 20, 14, wood[4])
    c.set(21, 14, wood[0])
    c.hline(10, 20, 15, wood[0])

    # 7. Oversized 5-pointed faceted brass star clasp centered on bulging front (x=10..20, y=17..26)
    star_rows = {
        17: ".. ...0... ..",
        18: ".. ..050.. ..",
        19: ".. .05430. ..",
        20: "0000544320000",
        21: ".0554543210.",
        22: "..04434220..",
        23: ".0434222110.",
        24: ".0320.02110.",
        25: "0320...0210",
        26: "00.......00",
    }
    # Explicit symmetric 11px-wide star pattern centered at x=15
    star_grid = [
        (17, ".....0....."),
        (18, "....050...."),
        (19, "...05430..."),
        (20, "00054433000"),
        (21, ".054453220."),
        (22, "..0434320.."),
        (23, ".043302210."),
        (24, ".0320.0210."),
        (25, ".030...010."),
        (26, ".0.......0."),
    ]
    del star_rows
    for y, pat in star_grid:
        for i, ch in enumerate(pat):
            if ch != ".":
                c.set(10 + i, y, yellow[int(ch)])

    # 8. Front pair of sculpted brass claw/ball feet (y=27..29)
    # Front-left foot (x=5..8, y=27..29)
    c.rect(5, 27, 8, 29, yellow[0])
    c.set(6, 27, yellow[5])
    c.set(7, 27, yellow[4])
    c.set(6, 28, yellow[4])
    c.set(7, 28, yellow[3])

    # Front-right foot (x=22..25, y=27..29)
    c.rect(22, 27, 25, 29, yellow[0])
    c.set(23, 27, yellow[3])
    c.set(24, 27, yellow[2])
    c.set(23, 28, yellow[2])
    c.set(24, 28, yellow[1])

    return c.img


def draw_magicians_silk_hat() -> Image.Image:
    c = PixelCanvas(32, 32)
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    kawara = PAL["kawara"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    cream = PAL["cream"]

    stripes = [
        PAL["red"],
        PAL["orange"],
        PAL["yellow"],
        PAL["green"],
        PAL["blue"],
        PAL["navy"],
        PAL["pink"],
    ]
    floor_stripes = [
        PAL["red"],
        PAL["orange"],
        PAL["yellow"],
        PAL["green"],
        PAL["blue"],
        PAL["pink"],
    ]

    # 1. Opaque contact shadow under both the upturned crown base and the folded scarf
    c.ellipse(13.0, 25.5, 8.2, 2.3, pavement[1])
    c.ellipse(20.0, 28.0, 10.0, 2.4, pavement[1])
    c.ellipse(13.0, 25.5, 6.6, 1.6, asphalt[0])
    c.ellipse(19.5, 28.0, 8.2, 1.6, asphalt[0])

    # 2. Upturned black silk top hat cylinder standing on its flat crown (y=12..26)
    cx = 13.0
    for x in range(6, 21):
        # Slight upward flare from flat crown on floor (x=7..19) up to brim waist (x=6..20)
        y_bot = int(round(24.3 + 1.7 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 6.3) ** 2))))
        for y in range(12, y_bot + 1):
            half_w = 6.9 - 0.85 * ((y - 12) / 13.0)
            xl = int(round(cx - half_w))
            xr = int(round(cx + half_w))
            if x < xl or x > xr:
                continue

            if x == xl or x == xr or y == y_bot:
                c.set(x, y, kuro[0])
            elif y == y_bot - 1 and xl + 1 <= x <= xl + 5:
                # Crisp flat-crown bottom edge highlight resting on floor
                c.set(x, y, kuro[3])
            elif y in (13, 14):
                # Subtle satin grosgrain hatband right under the upturned brim
                if x in (xl + 2, xl + 3):
                    c.set(x, y, kawara[4])
                elif x <= xl + 5:
                    c.set(x, y, kawara[3])
                elif x <= cx + 2:
                    c.set(x, y, kawara[2])
                else:
                    c.set(x, y, kawara[1])
            else:
                # Glossy vertical black silk sheen (light from top-left)
                dx = x - xl
                if dx == 1:
                    col = kuro[2]
                elif dx in (2, 3):
                    col = kuro[5] if (16 <= y <= 22 and dx == 2) else kuro[4]
                elif dx == 4:
                    col = kuro[3]
                elif dx in (5, 6):
                    col = kuro[2]
                elif x >= xr - 2:
                    col = asphalt[0]
                else:
                    col = kuro[1]
                c.set(x, y, col)

    # 3. Wide upturned oval brim at the top (3/4 perspective) + hollow dark interior
    # Rolled under-brim curl thickness
    for y in range(4, 16):
        for x in range(1, 26):
            d_under = ((x - 13.0) / 12.1) ** 2 + ((y - 9.4) / 5.3) ** 2
            if d_under <= 1.0:
                d_inner = ((x - 13.0) / 10.9) ** 2 + ((y - 9.2) / 4.4) ** 2
                if d_inner > 1.0:
                    c.set(x, y, kuro[0])
                else:
                    c.set(x, y, kuro[2] if x < 11 else kuro[1])

    # Top plane of the oval silk brim (y=3..14)
    for y in range(3, 15):
        for x in range(1, 26):
            dx = (x - 13.0) / 12.0
            dy = (y - 8.4) / 5.1
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.80:
                    c.set(x, y, kuro[0])
                elif r2 >= 0.58:
                    # Curled brim lip catching top-left light
                    if x <= 11 and y <= 12:
                        c.set(x, y, kuro[5] if (x <= 7 and y <= 9) else kuro[4])
                    elif x <= 16:
                        c.set(x, y, kuro[3])
                    else:
                        c.set(x, y, kuro[2])
                else:
                    if x <= 10:
                        c.set(x, y, kuro[3])
                    elif x <= 17:
                        c.set(x, y, kuro[2])
                    else:
                        c.set(x, y, kuro[1])

    # Hollow interior opening of the upturned top hat
    for y in range(5, 13):
        for x in range(5, 22):
            dx = (x - 13.0) / 7.3
            dy = (y - 8.4) / 3.2
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.74:
                    c.set(x, y, kuro[0])
                else:
                    # Reversed interior cylinder lighting: left inner wall in shadow, right-back catches top-left light
                    if x < 12:
                        c.set(x, y, kuro[0] if x < 9 else ink[0])
                    elif x <= 15:
                        c.set(x, y, ink[1] if y <= 8 else kuro[1])
                    else:
                        c.set(x, y, kuro[3] if (y in (7, 8) and x in (16, 17)) else kuro[2])

    # 4. Broad rainbow scarf spilling over the oval brim and folding onto the floor in front
    # Part A: Under-fold tuck where vertical drape hits the floor and bends left-forward (y=22..27)
    for y in range(22, 28):
        shift = 11 - (y - 22) // 2
        sh = 2 if y <= 24 else 1
        c.set(shift, y, stripes[0][0])
        for s_idx, ramp in enumerate(stripes):
            c.set(shift + 1 + s_idx, y, ramp[sh])
        c.set(shift + 8, y, stripes[-1][0])

    # Part B: Emerging from inside hollow crown (y=8..10), cresting brim (y=11..14), cascading down front (y=15..23)
    for y in range(8, 24):
        if y == 8:
            x0 = 10
            c.hline(x0 + 1, x0 + 7, y, ink[0])
            for s_idx in range(1, 6):
                c.set(x0 + 1 + s_idx, y, stripes[s_idx][2])
            c.set(x0 + 1, y, stripes[0][0])
            c.set(x0 + 7, y, stripes[-1][0])
            continue

        x0 = 10 if y <= 11 else 11
        c.set(x0, y, stripes[0][0])
        for s_idx, ramp in enumerate(stripes):
            if y in (9, 10):
                sh = 3 if y == 10 else 2
            elif y == 11:
                sh = 4
            elif y in (12, 13):
                # Bright top-left lit crest rolling over the oval brim
                sh = 5 if s_idx <= 3 else 4
            elif y == 14:
                sh = 4 if s_idx <= 2 else 3
            elif y == 15:
                # 1px soft shadow tuck right beneath the rolled brim overhang
                sh = 2
            elif y <= 19:
                sh = 4 if s_idx <= 2 else 3
            elif y <= 21:
                sh = 3
            else:
                sh = 2
            c.set(x0 + 1 + s_idx, y, ramp[sh])
        c.set(x0 + 8, y, stripes[-1][0])

    # Part C: Broad overlapping fold lying across the floor in front (x=9..28, y=22..30)
    for x in range(9, 28):
        # Gentle silk wave across the floor plane
        wave = -1 if 17 <= x <= 22 else 0
        if x == 9:
            y_top = 25
            y_bot = 28
            for y in range(y_top, y_bot + 1):
                c.set(x, y, floor_stripes[0][0] if y < 27 else floor_stripes[-1][0])
            continue
        elif x == 10:
            y_top = 24
        else:
            y_top = 23 + wave

        # Top crease outline of the overlapping floor fold
        c.set(x, y_top, floor_stripes[0][0])

        for f_idx, ramp in enumerate(floor_stripes):
            yy = y_top + 1 + f_idx
            if x <= 12:
                # Rounded fold loop catching strong top-left highlight
                sh = 5 if f_idx <= 2 else 4
            elif 17 <= x <= 22:
                # Raised ripple ridge on the floor
                sh = 5 if f_idx <= 1 else 4
            elif x >= 25:
                sh = 3
            else:
                sh = 4 if f_idx <= 2 else 3
            c.set(x, yy, ramp[sh])

        # Bottom floor edge outline of the scarf
        c.set(x, y_top + 7, floor_stripes[-1][0])

    # Neat cream silk fringe tassels resting on the floor at the right end of the scarf (x=27..29)
    for idx_t, yy in enumerate(range(24, 30)):
        c.set(27, yy, cream[1])
        c.set(28, yy, cream[5] if idx_t % 2 == 0 else cream[4])
        if idx_t % 2 == 0:
            c.set(29, yy, cream[3])

    return c.img


def draw_star_cut_paper_lantern() -> Image.Image:
    c = PixelCanvas(32, 32)
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    red = PAL["red"]
    brick = PAL["brick"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadow under the walnut foot
    c.ellipse(15.0, 28.4, 12.2, 2.1, pavement[1])
    c.ellipse(15.0, 28.3, 9.8, 1.4, asphalt[0])

    # 2. Rear rim & top surface of the 3/4-view walnut foot (drawn before lower star points slot in)
    c.hline(6, 24, 22, darkwood[0])
    for y in range(23, 26):
        x0 = 5 if y == 23 else 4
        x1 = 30 - x0
        c.set(x0, y, darkwood[0])
        c.set(x1, y, darkwood[0])
        for x in range(x0 + 1, x1):
            # Carved dark sockets on left (x=5..9) and right (x=21..25) for the star's two lower points
            if (5 <= x <= 9) or (21 <= x <= 25):
                c.set(x, y, darkwood[1] if y <= 24 else darkwood[2])
            else:
                # Warm backlit walnut saddle bridge between the two points
                c.set(x, y, wood[5] if (y == 24 and 12 <= x <= 17) else (wood[4] if x <= 17 else wood[3]))

    # 3. 3D Folded Saffron Paper Star Lantern (strict 3/4 top-down geometry centered at x=15)
    # Key 2D projected vertices:
    # Back/top crown & wing pleats (forming broad top planes y=2..12)
    t_top_b = (15.0, 2.0)
    v_ul_b = (11.0, 7.5)
    v_ur_b = (19.0, 7.5)
    arm_l_b = (2.5, 10.5)
    arm_r_b = (27.5, 10.5)

    # Front star perimeter & proud central hub C=(15, 16)
    f_top = (15.0, 6.0)
    v_ul = (10.0, 11.0)
    v_ur = (20.0, 11.0)
    f_left = (2.0, 12.0)
    f_right = (28.0, 12.0)
    v_ll = (8.0, 18.0)
    v_lr = (22.0, 18.0)
    f_bl = (6.0, 25.0)
    f_br = (24.0, 25.0)
    v_bot = (15.0, 21.0)
    hub = (15.0, 16.0)

    # Outer leg 3D thickness gussets
    leg_l_b = (5.0, 23.5)
    leg_r_b = (25.0, 23.5)
    hip_l_b = (7.5, 16.5)
    hip_r_b = (22.5, 16.5)

    # Facet list: (triangles, material_type, base_color_fn)
    # Material types: "saffron" (outlined in orange[0]) or "rust" (outlined in brick[0]/red[0])
    mat_map: dict[tuple[int, int], str] = {}

    def fill_tri(
        a: tuple[float, float],
        b: tuple[float, float],
        d: tuple[float, float],
        mat: str,
        shade_fn,
    ) -> None:
        min_x = max(0, int(math.floor(min(a[0], b[0], d[0]))) - 1)
        max_x = min(31, int(math.ceil(max(a[0], b[0], d[0]))) + 1)
        min_y = max(0, int(math.floor(min(a[1], b[1], d[1]))) - 1)
        max_y = min(31, int(math.ceil(max(a[1], b[1], d[1]))) + 1)
        for py in range(min_y, max_y + 1):
            for px in range(min_x, max_x + 1):
                if point_in_tri(float(px), float(py), a, b, d):
                    c.set(px, py, shade_fn(px, py))
                    mat_map[(px, py)] = mat

    def fill_quad(
        a: tuple[float, float],
        b: tuple[float, float],
        d: tuple[float, float],
        e: tuple[float, float],
        mat: str,
        shade_fn,
    ) -> None:
        fill_tri(a, b, d, mat, shade_fn)
        fill_tri(a, d, e, mat, shade_fn)

    # Top folded saffron paper gussets (3/4 top planes across crown, arms, and outer legs)
    fill_quad(
        t_top_b,
        v_ul_b,
        v_ul,
        f_top,
        "saffron",
        lambda x, y: orange[3] if (x + y) % 3 == 0 else (yellow[5] if y <= 6 else yellow[4]),
    )
    fill_quad(
        t_top_b,
        f_top,
        v_ur,
        v_ur_b,
        "saffron",
        lambda x, y: orange[2] if (30 - x + y) % 3 == 0 else (orange[5] if y <= 6 else orange[4]),
    )
    fill_quad(
        v_ul_b,
        arm_l_b,
        f_left,
        v_ul,
        "saffron",
        lambda x, y: orange[3] if x % 3 == 1 else (yellow[5] if x <= 7 else yellow[4]),
    )
    fill_quad(
        v_ur_b,
        v_ur,
        f_right,
        arm_r_b,
        "saffron",
        lambda x, y: orange[2] if (30 - x) % 3 == 1 else (orange[4] if x <= 24 else orange[3]),
    )
    fill_quad(
        hip_l_b,
        leg_l_b,
        f_bl,
        v_ll,
        "saffron",
        lambda x, y: orange[4] if y <= 21 else orange[3],
    )
    fill_quad(
        hip_r_b,
        v_lr,
        f_br,
        leg_r_b,
        "saffron",
        lambda x, y: orange[2] if y <= 21 else orange[1],
    )

    # Upward-tilted upper arm facets on front face (folded saffron paper catching top light)
    fill_tri(
        f_left,
        v_ul,
        hub,
        "saffron",
        lambda x, y: orange[3] if (x - y) % 4 == 0 else (yellow[4] if x + y < 24 else orange[4]),
    )
    fill_tri(
        f_right,
        hub,
        v_ur,
        "saffron",
        lambda x, y: orange[2] if ((30 - x) - y) % 4 == 0 else (orange[4] if y <= 12 else orange[3]),
    )

    # Steep & downward-angled rust-red front facets surrounding the proud central ridge
    fill_tri(
        f_top,
        v_ul,
        hub,
        "rust",
        lambda x, y: red[4] if y <= 11 else red[3],
    )
    fill_tri(
        f_top,
        hub,
        v_ur,
        "rust",
        lambda x, y: red[3] if y <= 10 else brick[3],
    )
    fill_tri(
        f_left,
        v_ll,
        hub,
        "rust",
        lambda x, y: red[4] if x <= 6 else (red[3] if y <= 15 else brick[3]),
    )
    fill_tri(
        f_right,
        hub,
        v_lr,
        "rust",
        lambda x, y: brick[3] if y <= 15 else red[2],
    )
    fill_tri(
        v_ll,
        f_bl,
        hub,
        "rust",
        lambda x, y: red[4] if x <= 7 else red[3],
    )
    fill_tri(
        f_bl,
        v_bot,
        hub,
        "rust",
        lambda x, y: brick[3] if x <= 11 else red[2],
    )
    fill_tri(
        v_bot,
        f_br,
        hub,
        "rust",
        lambda x, y: brick[2] if x <= 19 else red[1],
    )
    fill_tri(
        v_lr,
        hub,
        f_br,
        "rust",
        lambda x, y: red[2] if y <= 21 else brick[2],
    )

    # Material-matched outer contour outline of the star lantern
    star_pixels = set(mat_map.keys())
    for (px, py), mat in list(mat_map.items()):
        is_edge = False
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx, ny) not in star_pixels:
                is_edge = True
                break
        if is_edge and py <= 24:
            c.set(px, py, orange[0] if mat == "saffron" else brick[0])

    # Ensure crisp, unbroken 5 star tips
    c.set(15, 2, orange[0])
    c.set(15, 3, yellow[5])
    c.set(2, 11, orange[0])
    c.set(2, 12, orange[0])
    c.set(3, 11, yellow[5])
    c.set(3, 12, red[4])
    c.set(28, 11, orange[0])
    c.set(28, 12, brick[0])
    c.set(27, 11, orange[4])
    c.set(27, 12, brick[3])

    # Crisp internal origami crease lines & glowing secondary saffron creases
    c.line(11, 8, 10, 11, orange[2])
    c.line(19, 8, 20, 11, orange[1])
    c.line(3, 12, 14, 16, orange[4])
    c.line(27, 12, 16, 16, orange[3])
    c.line(7, 24, 14, 17, red[4])
    c.line(23, 24, 16, 17, brick[4])

    # Tiny glowing star-cut pinholes punched in the rust-red front facets
    for sx, sy in ((11, 14), (19, 14), (9, 16), (21, 16), (10, 20), (20, 20)):
        c.set(sx, sy, yellow[5])

    # Bright central ridge standing proud of the rust-red front facets (y=4..21, x=14..16)
    c.vline(15, 3, 6, yellow[5])
    for y in range(7, 21):
        c.set(15, y, yellow[5])
        if 9 <= y <= 19:
            c.set(14, y, yellow[4] if y <= 16 else orange[4])
            c.set(16, y, orange[4] if y <= 15 else orange[3])
    # Extra proud apex glint at the central hub (15, 15..16)
    c.set(14, 15, yellow[5])
    c.set(15, 15, yellow[5])
    c.set(15, 16, yellow[5])
    c.set(16, 15, orange[5])

    # 4. Front apron & carved bracket base of the walnut foot overlapping the two lower points (y=25..29)
    # Front top bevel of walnut cradle (y=25)
    c.set(4, 25, darkwood[0])
    c.hline(5, 15, 25, wood[5])
    c.hline(16, 25, 25, wood[4])
    c.set(26, 25, darkwood[0])

    # Main carved walnut front face (y=26..27)
    for y in range(26, 28):
        c.set(4, y, darkwood[0])
        for x in range(5, 26):
            if x <= 10:
                col = wood[4] if y == 26 else wood[3]
            elif x <= 18:
                col = wood[3] if y == 26 else wood[2]
            else:
                col = darkwood[4] if y == 26 else darkwood[3]
            # Subtle horizontal walnut woodgrain streak
            if y == 27 and x in (7, 8, 14, 15, 16, 22):
                col = darkwood[2]
            c.set(x, y, col)
        c.set(26, y, darkwood[0])

    # Carved bracket feet at bottom of walnut stand (y=28..29) with center recessed arch
    c.hline(4, 26, 28, darkwood[0])
    for x in range(5, 9):
        c.set(x, 28, wood[3] if x <= 7 else wood[2])
    for x in range(22, 26):
        c.set(x, 28, darkwood[2])
    c.hline(4, 9, 29, darkwood[0])
    c.hline(21, 26, 29, darkwood[0])

    return c.img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Keep ImageDraw & pathlib referenced cleanly per contract imports
    _ = ImageDraw
    out_base = pathlib.Path(out_dir)

    sprites = {
        "fa-magic-carpetbag": draw_magic_carpetbag(),
        "fa-magicians-silk-hat": draw_magicians_silk_hat(),
        "fa-star-cut-paper-lantern": draw_star_cut_paper_lantern(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        save_path = os.path.join(str(out_base), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()