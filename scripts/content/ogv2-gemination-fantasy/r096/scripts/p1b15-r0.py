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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


class Layer32:
    def __init__(self, w: int = 32, h: int = 32) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def hspan(self, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.img.putpixel((x, y), col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=col)

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=col)

    def line(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int], width: int = 1) -> None:
        self.draw.line(pts, fill=col, width=width)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def outline_4conn(
        self,
        outline_col: tuple[int, int, int, int],
        skip_pred=None,
    ) -> None:
        to_set: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.img.getpixel((x, y))[3] == 0:
                    if skip_pred and skip_pred(x, y):
                        continue
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h:
                            if self.img.getpixel((nx, ny))[3] == 255:
                                to_set.append((x, y))
                                break
        for x, y in to_set:
            self.img.putpixel((x, y), outline_col)

    def composite_onto(self, target: "Layer32") -> None:
        for y in range(self.h):
            for x in range(self.w):
                c = self.img.getpixel((x, y))
                if c[3] == 255:
                    target.img.putpixel((x, y), c)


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
            raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def draw_bent_millet_head() -> Image.Image:
    random.seed(101)
    canvas = Layer32()
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    strw = PAL["straw"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadow (under root base & splayed leaves + under hanging millet head)
    canvas.poly([(3, 28), (7, 27), (17, 27), (21, 28), (19, 30), (5, 30)], pav[0])
    canvas.rect(8, 28, 15, 29, ink[0])
    canvas.poly([(22, 28), (28, 28), (29, 29), (27, 30), (22, 30), (21, 29)], pav[0])
    canvas.rect(23, 29, 27, 29, ink[0])

    # 2. Back leaf collar around culm base for 3/4 grounding
    collar = Layer32()
    collar.hspan(23, 9, 13, fol[3])
    collar.hspan(24, 8, 14, fol[2])
    collar.hspan(25, 9, 13, fol[1])
    collar.px(9, 23, fol[4])
    collar.outline_4conn(fol[0])
    collar.composite_onto(canvas)

    # 3. Right broad ground leaf (splaying outward right in 3/4 view)
    rleaf = Layer32()
    rleaf.hspan(22, 14, 18, fol[5])
    rleaf.hspan(23, 13, 20, fol[4])
    rleaf.hspan(24, 12, 21, fol[4])
    rleaf.hspan(25, 12, 16, fol[3])
    rleaf.hspan(25, 18, 21, fol[3])
    rleaf.hspan(26, 12, 14, fol[2])
    rleaf.hspan(26, 19, 21, fol[2])
    # Top-left lit plane & bright central midrib vein
    rleaf.hspan(22, 14, 17, fol[5])
    rleaf.hspan(23, 13, 16, fol[5])
    for vx, vy in ((13, 25), (14, 24), (16, 23), (18, 24), (20, 25)):
        rleaf.px(vx, vy, fol[6])
    # Shaded front/underside thickness
    for sx, sy in ((13, 26), (14, 26), (15, 25), (19, 26), (20, 26), (21, 26)):
        rleaf.px(sx, sy, fol[1])
    rleaf.outline_4conn(fol[0])
    rleaf.composite_onto(canvas)

    # 4. Thick green stalk bent into a smooth hook
    stalk = Layer32()
    stalk_rows = {
        3: [(15, 18)],
        4: [(13, 20)],
        5: [(11, 22)],
        6: [(10, 13), (19, 23)],
        7: [(9, 12), (21, 24)],
        8: [(9, 11), (22, 25)],
        9: [(8, 10), (23, 25)],
        10: [(8, 10), (23, 25)],
        11: [(8, 10)],
        12: [(8, 10)],
        13: [(8, 10)],
        14: [(8, 10)],
        15: [(8, 10)],
        16: [(8, 10)],
        17: [(9, 11)],
        18: [(9, 11)],
        19: [(9, 11)],
        20: [(9, 11)],
        21: [(9, 11)],
        22: [(10, 12)],
        23: [(10, 12)],
        24: [(10, 12)],
        25: [(10, 12)],
        26: [(10, 12)],
    }
    for y, segs in stalk_rows.items():
        for x0, x1 in segs:
            stalk.hspan(y, x0, x1, fol[4])
            # Cylindrical top-left highlight and inner/right shadow
            stalk.px(x0, y, fol[5])
            stalk.px(x1, y, fol[2])

    # Strong top plane highlight across the upper bent arch
    stalk.hspan(3, 15, 18, fol[6])
    stalk.hspan(4, 13, 16, fol[6])
    stalk.hspan(4, 17, 19, fol[5])
    stalk.px(11, 5, fol[6])
    stalk.px(12, 5, fol[6])
    stalk.px(10, 6, fol[6])
    stalk.px(9, 7, fol[6])
    stalk.px(9, 8, fol[6])
    for y in range(9, 14):
        stalk.px(8, y, fol[6])

    # Deep underside shadow beneath the hook arch
    stalk.hspan(5, 15, 19, fol[1])
    stalk.px(13, 6, fol[1])
    stalk.px(19, 6, fol[1])
    stalk.px(21, 7, fol[2])
    stalk.px(22, 8, fol[2])

    # Sturdy culm node rings
    stalk.px(8, 14, fol[6])
    stalk.px(9, 14, fol[5])
    stalk.px(10, 14, fol[3])
    stalk.hspan(15, 8, 10, fol[2])

    stalk.px(9, 20, fol[6])
    stalk.px(10, 20, fol[5])
    stalk.px(11, 20, fol[3])
    stalk.hspan(21, 9, 11, fol[2])

    stalk.outline_4conn(fol[0])
    stalk.composite_onto(canvas)

    # 5. Left broad ground leaf (clasping stalk front-left and splaying outward)
    lleaf = Layer32()
    lleaf.hspan(20, 5, 7, fol[5])
    lleaf.hspan(21, 4, 8, fol[5])
    lleaf.hspan(22, 3, 9, fol[4])
    lleaf.hspan(23, 2, 10, fol[4])
    lleaf.hspan(24, 2, 4, fol[3])
    lleaf.hspan(24, 7, 10, fol[3])
    lleaf.hspan(25, 2, 3, fol[2])
    lleaf.hspan(25, 8, 10, fol[2])
    lleaf.hspan(26, 9, 10, fol[1])
    # Top-left sunlit leaf blade & bright midrib
    lleaf.hspan(21, 4, 7, fol[5])
    lleaf.hspan(22, 3, 6, fol[5])
    for vx, vy in ((9, 24), (8, 23), (6, 22), (5, 22), (4, 23), (3, 24)):
        lleaf.px(vx, vy, fol[6])
    # Front-lower thickness shading
    for sx, sy in ((2, 25), (3, 25), (4, 24), (7, 24), (8, 25), (9, 25)):
        lleaf.px(sx, sy, fol[1])
    lleaf.outline_4conn(fol[0])
    lleaf.composite_onto(canvas)

    # 6. Heavy golden millet head (plump drooping panicle with bumpy seed clusters)
    head = Layer32()
    head_spans = {
        9: (22, 26),
        10: (21, 27),
        11: (20, 28),
        12: (20, 29),
        13: (21, 29),
        14: (20, 28),
        15: (20, 29),
        16: (20, 29),
        17: (21, 28),
        18: (20, 29),
        19: (20, 29),
        20: (21, 28),
        21: (21, 28),
        22: (22, 27),
        23: (23, 26),
        24: (24, 25),
    }
    for y, (x0, x1) in head_spans.items():
        w = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / w
            if y <= 13:
                # 3/4 top dome plane (~33% height) facing top-left sun
                if t < 0.45:
                    col = yel[4]
                elif t < 0.78:
                    col = yel[3]
                else:
                    col = yel[2]
            elif y <= 20:
                if t < 0.32:
                    col = yel[4]
                elif t < 0.65:
                    col = yel[3]
                elif t < 0.86:
                    col = yel[2]
                else:
                    col = yel[1]
            else:
                if t < 0.35:
                    col = yel[3]
                elif t < 0.7:
                    col = yel[2]
                else:
                    col = yel[1]
            head.px(x, y, col)

    # Explicit bumpy millet grain clusters (specular top-left grain dots + warm husk crevices)
    bright_clusters = [
        (22, 9), (23, 9), (21, 10), (22, 10), (25, 10),
        (20, 11), (21, 11), (24, 11), (21, 12), (24, 12),
        (21, 14), (22, 14), (24, 14), (20, 15), (23, 15),
        (21, 18), (23, 18), (20, 19),
    ]
    for gx, gy in bright_clusters:
        head.px(gx, gy, yel[5])

    mid_clusters = [
        (26, 11), (26, 14), (25, 16), (22, 17), (25, 18), (22, 20), (24, 20), (23, 22),
    ]
    for gx, gy in mid_clusters:
        head.px(gx, gy, yel[4])

    husk_accents = [
        (23, 11), (22, 13), (25, 13), (22, 16), (24, 17), (23, 19), (25, 21),
    ]
    for gx, gy in husk_accents:
        head.px(gx, gy, strw[4])

    crevices = [
        (24, 10), (23, 12), (26, 12), (27, 13), (23, 14), (25, 15), (27, 15),
        (21, 16), (24, 16), (27, 16), (23, 17), (26, 17), (22, 19), (25, 19),
        (27, 19), (23, 21), (26, 21), (24, 23), (25, 24),
    ]
    for cx, cy in crevices:
        head.px(cx, cy, yel[2] if cx < 25 and cy < 19 else yel[1])

    head.outline_4conn(yel[0])
    head.composite_onto(canvas)

    # 7. Small green calyx/bract cap clasping the top of the golden millet head
    calyx = Layer32()
    calyx.hspan(8, 23, 25, fol[4])
    calyx.px(23, 8, fol[5])
    calyx.px(22, 9, fol[5])
    calyx.px(24, 9, fol[4])
    calyx.px(26, 9, fol[2])
    calyx.px(24, 10, fol[3])
    calyx.outline_4conn(fol[0], skip_pred=lambda x, y: y >= 10)
    calyx.composite_onto(canvas)

    return canvas.img


def draw_rock_split_by_sapling() -> Image.Image:
    random.seed(202)
    canvas = Layer32()
    ibu = PAL["ibushi"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under both angular rock halves
    canvas.poly([(2, 28), (6, 27), (25, 27), (29, 28), (27, 30), (4, 30)], pav[0])
    canvas.rect(4, 28, 13, 29, ink[0])
    canvas.rect(18, 28, 27, 29, ink[0])
    canvas.rect(14, 28, 17, 29, ink[0])

    # 2. Deep shadow inside bottom vertex of the V-split
    cleft_bg = Layer32()
    cleft_bg.poly([(13, 21), (18, 21), (16, 28), (14, 28)], ibu[0])
    cleft_bg.line([(14, 22), (15, 26)], ibu[1])
    cleft_bg.composite_onto(canvas)

    # 3. Left angular stone half (3/4 top plane + faceted front + dark inner V-split cliff)
    lrock = Layer32()
    # Front-left facet
    lrock.poly([(2, 18), (6, 20), (6, 27), (2, 25)], ibu[4])
    lrock.line([(2, 25), (6, 27)], ibu[3])
    # Front-center facet
    lrock.poly([(6, 20), (12, 19), (13, 27), (6, 27)], ibu[3])
    lrock.poly([(6, 25), (13, 25), (13, 27), (6, 27)], ibu[2])
    # Inner V-split fracture wall (facing away from top-left light)
    lrock.poly([(11, 16), (12, 19), (14, 27), (13, 27)], ibu[1])
    lrock.line([(12, 18), (13, 23)], ibu[2])
    # Clear 3/4 top plane (~38% height) tilted slightly up-left
    lrock.poly([(3, 17), (7, 15), (11, 16), (12, 19), (6, 20), (2, 18)], ibu[5])
    lrock.poly([(4, 17), (7, 15), (10, 16), (9, 18), (5, 18)], ibu[6])
    # Crisp top-left & bevel highlights + fracture crack
    lrock.line([(3, 17), (7, 15)], ibu[7])
    lrock.line([(6, 20), (11, 19)], ibu[6])
    lrock.px(7, 15, ibu[7])
    lrock.px(8, 15, ibu[7])
    lrock.px(9, 22, ibu[1])
    lrock.px(10, 23, ibu[1])
    lrock.px(10, 24, ibu[4])
    lrock.outline_4conn(ibu[0])
    lrock.composite_onto(canvas)

    # 4. Right angular stone half (3/4 top plane + lit inner V-split wall + shaded right facet)
    rrock = Layer32()
    # Inner V-split fracture wall (catching angled top-left light inside the V!)
    rrock.poly([(20, 16), (19, 19), (17, 27), (16, 26), (18, 19)], ibu[4])
    rrock.line([(19, 16), (18, 19)], ibu[5])
    rrock.line([(16, 25), (17, 27)], ibu[2])
    # Front-center angular face
    rrock.poly([(19, 19), (24, 20), (23, 27), (17, 27)], ibu[3])
    rrock.poly([(17, 25), (23, 25), (23, 27), (17, 27)], ibu[2])
    # Front-right dark shaded face
    rrock.poly([(24, 20), (29, 17), (29, 25), (24, 27)], ibu[2])
    rrock.poly([(26, 22), (29, 20), (29, 25), (24, 27)], ibu[1])
    # Clear 3/4 top plane
    rrock.poly([(20, 16), (25, 15), (29, 17), (28, 19), (24, 20), (19, 19)], ibu[5])
    rrock.line([(20, 16), (25, 15)], ibu[7])
    rrock.line([(19, 19), (23, 20)], ibu[6])
    rrock.px(21, 17, ibu[6])
    rrock.px(22, 17, ibu[6])
    # Angular surface chip on front face
    rrock.px(21, 22, ibu[1])
    rrock.px(22, 23, ibu[1])
    rrock.px(21, 23, ibu[4])
    rrock.outline_4conn(ibu[0])
    rrock.composite_onto(canvas)

    # 5. Short woody fig sapling stem rising straight through the V-shaped split
    stem = Layer32()
    for y in range(11, 25):
        stem.px(15, y, wood[5])
        if y <= 22:
            stem.px(16, y, wood[3])
    # Highlight along left bark of sapling stem
    for y in range(12, 19):
        stem.px(15, y, wood[6])
    # Three short diverging petioles at crown
    stem.line([(15, 12), (12, 11)], wood[5])
    stem.line([(15, 11), (15, 9)], wood[5])
    stem.line([(16, 12), (19, 11)], wood[4])
    stem.outline_4conn(wood[0], skip_pred=lambda x, y: y >= 24)
    stem.composite_onto(canvas)

    # 6. Back-center broad 3-lobed fig leaf
    cleaf = Layer32()
    cleaf.hspan(2, 15, 16, fol[5])
    cleaf.hspan(3, 14, 17, fol[5])
    cleaf.hspan(4, 14, 17, fol[5])
    # Distinct 3-lobe notches at y=5 before broad lateral lobes at y=6..7
    cleaf.hspan(5, 11, 12, fol[5])
    cleaf.hspan(5, 14, 17, fol[4])
    cleaf.hspan(5, 19, 20, fol[4])
    cleaf.hspan(6, 11, 20, fol[4])
    cleaf.hspan(7, 11, 20, fol[4])
    cleaf.hspan(8, 12, 19, fol[3])
    cleaf.hspan(9, 14, 17, fol[2])
    # Sunlit left-top plane & palmate fig veins
    cleaf.hspan(6, 11, 15, fol[5])
    cleaf.hspan(7, 11, 14, fol[5])
    for vx, vy in ((15, 9), (15, 8), (15, 7), (15, 6), (15, 5), (15, 4), (15, 3),
                   (14, 7), (13, 6), (12, 6), (16, 7), (17, 6), (18, 6)):
        cleaf.px(vx, vy, fol[6])
    cleaf.outline_4conn(fol[0])
    cleaf.composite_onto(canvas)

    # 7. Left broad 3-lobed fig leaf spreading over the left rock half
    fleaf_l = Layer32()
    # Upper-back lobe
    fleaf_l.hspan(7, 6, 8, fol[5])
    fleaf_l.hspan(8, 5, 9, fol[5])
    # Broad central left lobe + palm
    fleaf_l.hspan(9, 3, 11, fol[5])
    fleaf_l.hspan(10, 2, 12, fol[4])
    fleaf_l.hspan(11, 2, 12, fol[4])
    fleaf_l.hspan(12, 3, 11, fol[4])
    # Lower-front lobe with 3/4 front-edge shading
    fleaf_l.hspan(13, 6, 10, fol[3])
    fleaf_l.hspan(14, 6, 9, fol[2])
    # Upper-left illumination & 3-pronged fig veins
    fleaf_l.hspan(10, 2, 7, fol[5])
    fleaf_l.hspan(11, 2, 5, fol[5])
    for vx, vy in ((11, 11), (10, 11), (9, 10), (8, 10), (7, 10), (6, 10), (5, 10), (4, 10),
                   (8, 9), (7, 8), (8, 11), (8, 12), (7, 13)):
        fleaf_l.px(vx, vy, fol[6])
    fleaf_l.px(3, 12, fol[2])
    fleaf_l.px(4, 12, fol[2])
    fleaf_l.hspan(14, 7, 9, fol[1])
    fleaf_l.outline_4conn(fol[0])
    fleaf_l.composite_onto(canvas)

    # 8. Right broad 3-lobed fig leaf spreading over the right rock half
    fleaf_r = Layer32()
    # Upper-back lobe
    fleaf_r.hspan(7, 23, 25, fol[5])
    fleaf_r.hspan(8, 22, 26, fol[4])
    # Broad central right lobe + palm
    fleaf_r.hspan(9, 20, 28, fol[4])
    fleaf_r.hspan(10, 19, 29, fol[4])
    fleaf_r.hspan(11, 19, 29, fol[3])
    fleaf_r.hspan(12, 20, 28, fol[3])
    # Lower-front lobe
    fleaf_r.hspan(13, 21, 25, fol[2])
    fleaf_r.hspan(14, 22, 25, fol[1])
    # Top-left lit inner palm & 3-pronged fig veins
    fleaf_r.hspan(9, 20, 24, fol[5])
    fleaf_r.hspan(10, 19, 23, fol[5])
    for vx, vy in ((20, 11), (21, 11), (22, 10), (23, 10), (24, 10), (25, 10), (26, 10), (27, 10),
                   (23, 9), (24, 8), (23, 11), (23, 12), (24, 13)):
        fleaf_r.px(vx, vy, fol[6] if vx <= 24 else fol[5])
    fleaf_r.px(28, 12, fol[2])
    fleaf_r.px(29, 11, fol[2])
    fleaf_r.outline_4conn(fol[0])
    fleaf_r.composite_onto(canvas)

    return canvas.img


def draw_palmate_red_leaf(cx: int, cy: int, shade_right: bool = False) -> Layer32:
    red = PAL["red"]
    mpl = PAL["maple"]
    leaf = Layer32()

    # 5-fingered hand-shaped (palmate) maple leaf interior coordinates relative to palm (cx, cy)
    # Finger 3 (tall central finger), Finger 2 (upper-left), Finger 4 (upper-right),
    # Finger 1 (lower-left), Finger 5 (lower-right) with clean open transparent V-notches
    rel_rows = {
        -7: [0],
        -6: [-4, 0, 4],
        -5: [-4, -3, -1, 0, 1, 3, 4],
        -4: [-3, -2, -1, 0, 1, 2, 3],
        -3: [-2, -1, 0, 1, 2],
        -2: [-2, -1, 0, 1, 2],
        -1: [-4, -3, -2, -1, 0, 1, 2, 3, 4],
        0: [-5, -4, -3, -1, 0, 1, 3, 4, 5],
        1: [-5, -1, 0, 5],
    }

    for dy, dxs in rel_rows.items():
        for dx in dxs:
            x, y = cx + dx, cy + dy
            # Top-left lighting across the 5 palmate lobes
            if dx <= -1 and dy <= -2:
                col = red[4]
            elif dx <= 1 and dy <= -4:
                col = red[4]
            elif dx >= 3 or (dy >= 0 and dx >= 1):
                col = mpl[2] if (shade_right and dx >= 4) else red[2]
            elif dy >= 1:
                col = mpl[2]
            else:
                col = red[3]
            leaf.px(x, y, col)

    # Bright sunlit finger tips & radiating 5-vein palmate structure
    highlights = [
        (0, -7), (0, -6), (0, -5), (0, -4), (0, -3), (0, -2), (0, -1),
        (-4, -6), (-3, -5), (-2, -4), (-1, -3),
        (-4, -1), (-3, -1), (-2, -2),
        (3, -5), (2, -4),
    ]
    for dx, dy in highlights:
        x, y = cx + dx, cy + dy
        if shade_right and dx > 0:
            leaf.px(x, y, red[4])
        else:
            leaf.px(x, y, red[5] if (dx <= 0 and dy <= -2) else red[4])

    # Deep 3/4 under-edge shadow on lower lobe tips
    leaf.px(cx - 5, cy + 1, red[2])
    leaf.px(cx + 5, cy + 1, mpl[1])
    leaf.px(cx, cy + 1, mpl[2])

    leaf.outline_4conn(mpl[0])
    return leaf


def draw_red_maple_stump_sprouts() -> Image.Image:
    random.seed(303)
    canvas = Layer32()
    ibu = PAL["ibushi"]
    crm = PAL["cream"]
    cha = PAL["cha"]
    red = PAL["red"]
    mpl = PAL["maple"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadow beneath flared stump roots
    canvas.poly([(5, 28), (9, 27), (22, 27), (26, 28), (24, 30), (7, 30)], pav[0])
    canvas.rect(8, 28, 23, 29, ink[0])

    # 2. Low gray maple stump with slanted pale broken wood top plane
    stump = Layer32()
    bark_pixels: set[tuple[int, int]] = set()
    pale_pixels: set[tuple[int, int]] = set()

    # Gray bark cylinder & 3 flared root toes (y=15..28)
    bark_spans = {
        15: [(9, 9)],
        16: [(9, 9)],
        17: [(9, 10)],
        18: [(9, 11), (22, 22)],
        19: [(9, 14), (21, 22)],
        20: [(9, 22)],
        21: [(9, 22)],
        22: [(9, 22)],
        23: [(9, 22)],
        24: [(9, 22)],
        25: [(8, 23)],
        26: [(8, 23)],
        27: [(8, 11), (13, 17), (20, 23)],
        28: [(8, 10), (14, 16), (21, 23)],
    }
    for y, segs in bark_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                if x <= 11:
                    col = ibu[5]
                elif x <= 15:
                    col = ibu[4]
                elif x <= 18:
                    col = ibu[3]
                elif x <= 20:
                    col = ibu[2]
                else:
                    col = ibu[1]
                stump.px(x, y, col)
                bark_pixels.add((x, y))

    # Top-left bark ridge highlights & vertical maple bark furrows
    for y in range(16, 25):
        stump.px(9, y, ibu[6])
    for y in range(21, 28):
        stump.px(14, y, ibu[5])
    for y in range(19, 27):
        stump.px(12, y, ibu[2])
    for y in range(20, 25):
        stump.px(16, y, ibu[2])
    for y in range(21, 27):
        stump.px(19, y, ibu[1])
    stump.px(8, 26, ibu[6])
    stump.px(20, 25, ibu[3])
    stump.px(20, 26, ibu[3])

    # Slanted pale wood break (3/4 top plane slanting from high upper-left y=13 to lower-right y=19)
    pale_spans = {
        13: (11, 12),
        14: (10, 15),
        15: (10, 17),
        16: (10, 19),
        17: (11, 21),
        18: (12, 21),
        19: (15, 20),
    }
    for y, (x0, x1) in pale_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 14:
                col = crm[5]
            elif x <= 18:
                col = crm[4]
            else:
                col = crm[3]
            stump.px(x, y, col)
            pale_pixels.add((x, y))
            bark_pixels.discard((x, y))

    # Jagged splinter highlights & broken heartwood grain lines across the slanted break
    splinter_highlights = [
        (11, 13), (12, 13), (10, 14), (11, 14), (14, 14),
        (10, 15), (13, 15), (16, 15), (12, 16), (15, 16),
    ]
    for sx, sy in splinter_highlights:
        stump.px(sx, sy, crm[6])

    grain_streaks = [
        (13, 16, crm[3]), (14, 17, crm[3]), (16, 17, crm[2]), (17, 17, crm[2]),
        (18, 18, crm[2]), (19, 18, crm[2]), (15, 15, crm[3]), (18, 16, crm[3]),
        (20, 17, crm[2]),
    ]
    for gx, gy, gcol in grain_streaks:
        stump.px(gx, gy, gcol)

    # Cambium inner bark border along the front lip of the slanted break
    cambium = [(10, 17), (11, 18), (12, 19), (13, 19), (14, 19), (15, 20), (16, 20), (17, 20), (18, 20), (19, 20), (20, 20), (21, 19)]
    for cx, cy in cambium:
        stump.px(cx, cy, crm[1])

    # Material-locked outline: cream[0] on exposed pale wood break, ibushi[0] on gray bark
    for y in range(32):
        for x in range(32):
            if stump.get(x, y)[3] == 0:
                adj_bark = False
                adj_pale = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if (nx, ny) in bark_pixels:
                        adj_bark = True
                    elif (nx, ny) in pale_pixels:
                        adj_pale = True
                if adj_bark:
                    stump.px(x, y, ibu[0])
                elif adj_pale:
                    stump.px(x, y, crm[0])

    stump.composite_onto(canvas)

    # 3. Two thick woody side shoots flanking the slanted pale break
    shoots = Layer32()
    # Left thick shoot curving out from lower-left stump (x=8, y=23..24) straight up (x=5..6)
    l_shoot = {
        11: (5, 6),
        12: (5, 6),
        13: (5, 6),
        14: (5, 6),
        15: (5, 6),
        16: (5, 6),
        17: (5, 6),
        18: (5, 6),
        19: (5, 6),
        20: (5, 7),
        21: (6, 8),
        22: (6, 8),
        23: (7, 9),
        24: (8, 9),
    }
    for y, (x0, x1) in l_shoot.items():
        for x in range(x0, x1 + 1):
            shoots.px(x, y, cha[5] if x == x0 else cha[3])
    # Right thick shoot curving out from lower-right stump (x=22, y=23..24) straight up (x=25..26)
    r_shoot = {
        12: (25, 26),
        13: (25, 26),
        14: (25, 26),
        15: (25, 26),
        16: (25, 26),
        17: (25, 26),
        18: (25, 26),
        19: (25, 26),
        20: (24, 26),
        21: (23, 25),
        22: (23, 25),
        23: (22, 24),
        24: (22, 23),
    }
    for y, (x0, x1) in r_shoot.items():
        for x in range(x0, x1 + 1):
            shoots.px(x, y, cha[4] if x == x0 else cha[2])

    shoots.outline_4conn(cha[0])
    shoots.composite_onto(canvas)

    # 4. Secondary smaller bright red sprout leaflets on outer nodes (plural leaves per shoot)
    sub_leaves = Layer32()
    # Left outer sprout leaflet (pointing out-left at y=14..17, clear of central stump break)
    sub_leaves.hspan(14, 2, 3, red[4])
    sub_leaves.hspan(15, 1, 4, red[3])
    sub_leaves.px(1, 15, red[5])
    sub_leaves.px(2, 15, red[4])
    sub_leaves.hspan(16, 2, 4, red[2])
    sub_leaves.px(2, 17, mpl[2])

    # Right outer sprout leaflet (pointing out-right at y=15..18)
    sub_leaves.hspan(15, 28, 29, red[4])
    sub_leaves.hspan(16, 27, 30, red[3])
    sub_leaves.px(28, 16, red[4])
    sub_leaves.hspan(17, 27, 29, red[2])
    sub_leaves.px(29, 18, mpl[2])

    sub_leaves.outline_4conn(mpl[0])
    sub_leaves.composite_onto(canvas)

    # 5. Hero bright red hand-shaped (5-lobed palmate) maple leaves capping each thick shoot
    left_maple = draw_palmate_red_leaf(cx=6, cy=10, shade_right=False)
    left_maple.composite_onto(canvas)

    right_maple = draw_palmate_red_leaf(cx=25, cy=11, shade_right=True)
    right_maple.composite_onto(canvas)

    return canvas.img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bent-millet-head": draw_bent_millet_head(),
        "fa-rock-split-by-sapling": draw_rock_split_by_sapling(),
        "fa-red-maple-stump-sprouts": draw_red_maple_stump_sprouts(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()