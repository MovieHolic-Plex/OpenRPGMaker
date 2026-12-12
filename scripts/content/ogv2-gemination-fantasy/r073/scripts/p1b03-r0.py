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


RGBA_PALETTE: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in RGBA_PALETTE.values()
    for rgba in ramp
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RGBA_PALETTE[ramp][idx]


class Layer:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, fill)
        if outline is not None:
            self.hline(x1, x2, y1, outline)
            self.hline(x1, x2, y2, outline)
            self.vline(x1, y1, y2, outline)
            self.vline(x2, y1, y2, outline)

    def poly(self, pts: list[tuple[int, int]], fill: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=fill)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int], width: int = 1) -> None:
        self.draw.line([(x1, y1), (x2, y2)], fill=c, width=width)

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            dy = (y - cy) / ry
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def stroke_outside(self, outline_col: tuple[int, int, int, int]) -> None:
        opaque = {
            (x, y)
            for y in range(self.h)
            for x in range(self.w)
            if self.px[x, y][3] == 255
        }
        to_stroke = []
        for x, y in opaque:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in opaque:
                    to_stroke.append((nx, ny))
        for nx, ny in to_stroke:
            self.px[nx, ny] = outline_col

    def paste_onto(self, target: "Layer") -> None:
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[x, y]
                if c[3] == 255:
                    target.set(x, y, c)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x},{y}) not in palette"
            )


def draw_statue() -> Image.Image:
    """fa-dwarven-cask-rocking-horse-statue: 48x32 px."""
    w, h = 48, 32
    base = Layer(w, h)

    # Basalt ramp (kuro)
    K = [col("kuro", i) for i in range(8)]
    # Bronze ramps (floorwood + yellow)
    B0 = col("floorwood", 0)  # darkest bronze outline
    B1 = col("yellow", 0)
    B2 = col("yellow", 1)
    B3 = col("yellow", 2)
    B4 = col("yellow", 3)
    B5 = col("yellow", 4)
    B6 = col("yellow", 5)
    C1 = col("floorwood", 1)
    C2 = col("floorwood", 2)
    C3 = col("floorwood", 3)
    SH0 = col("ink", 0)
    SH1 = col("pavement", 0)

    # 1. Contact shadow beneath basalt plinth (shifted slightly down-right)
    base.hline(4, 44, 30, SH0)
    base.set(3, 30, SH1)
    base.set(45, 30, SH1)
    base.vline(45, 20, 29, SH0)
    base.vline(46, 22, 28, SH1)

    # 2. Thick basalt plinth (3/4 top plane y=16..21, bright beveled front edge y=22..23, front face y=24..28)
    plinth = Layer(w, h)
    # Top plane fill
    for y in range(16, 22):
        xL = 4 if y == 16 else 3
        xR = 42 if y == 16 else 43
        for x in range(xL, xR + 1):
            if x < 20 and y < 19:
                plinth.set(x, y, K[4])
            elif x > 37:
                plinth.set(x, y, K[2])
            else:
                plinth.set(x, y, K[3])
    # Top plane edge highlights and carved masonry joints
    plinth.hline(4, 29, 16, K[4])
    plinth.vline(3, 17, 21, K[5])
    for jx in (15, 30):
        plinth.vline(jx, 16, 21, K[2])
        plinth.vline(jx + 1, 16, 21, K[4])

    # Cast shadows of sled & pony on plinth top plane
    plinth.rect(6, 18, 20, 20, K[1])
    plinth.hline(7, 19, 17, K[2])
    plinth.rect(22, 18, 41, 20, K[1])
    plinth.hline(23, 40, 17, K[2])

    # Bright beveled front edge (y=22..23)
    for x in range(3, 44):
        if x <= 19:
            plinth.set(x, 22, K[7])
            plinth.set(x, 23, K[5])
        elif x <= 34:
            plinth.set(x, 22, K[6])
            plinth.set(x, 23, K[4])
        else:
            plinth.set(x, 22, K[5])
            plinth.set(x, 23, K[3])

    # Front vertical basalt face (y=24..28)
    for y in range(24, 29):
        shade = K[2] if y <= 26 else K[1]
        plinth.hline(3, 43, y, shade)
    plinth.vline(3, 23, 27, K[5])
    plinth.vline(43, 24, 28, K[1])

    # Carved dwarven recessed panels on front face
    for px1, px2 in ((6, 18), (28, 40)):
        plinth.rect(px1, 25, px2, 27, K[1])
        plinth.hline(px1, px2, 27, K[3])
        for rx in range(px1 + 2, px2, 3):
            plinth.set(rx, 26, K[4] if px1 < 20 else K[3])

    # Small cast bronze center plaque on plinth front
    plinth.rect(20, 25, 26, 27, B1)
    plinth.hline(21, 25, 25, B4)
    plinth.hline(21, 25, 26, B3)
    plinth.set(21, 25, B5)

    plinth.stroke_outside(K[0])
    plinth.paste_onto(base)

    # 3. Tiny bronze barrel sled on left half of plinth (x=5..21, y=7..20)
    sled = Layer(w, h)
    # Rear sled runner peek
    sled.hline(7, 18, 17, B2)
    # Front sled runner + curled horn
    sled.hline(6, 19, 19, B4)
    sled.set(8, 18, B3)
    sled.set(15, 18, B3)
    sled.set(19, 18, B4)
    sled.set(20, 18, B4)
    sled.set(20, 17, B5)
    sled.set(20, 16, B4)

    # Horizontal 3/4 dwarven cask resting on sled
    for y in range(8, 17):
        x1 = 7 if y in (8, 16) else 6
        x2 = 16 if y in (8, 16) else 17
        if y <= 9:
            c = B5
        elif y <= 11:
            c = B4
        elif y <= 13:
            c = B3
        elif y <= 15:
            c = B2
        else:
            c = B1
        sled.hline(x1, x2, y, c)

    # Specular highlight on upper barrel staves + stave seams
    sled.hline(8, 14, 9, B6)
    sled.hline(8, 16, 11, B3)
    sled.hline(8, 16, 14, B1)

    # 3/4 left circular barrel head
    sled.vline(6, 9, 15, B4)
    sled.vline(7, 9, 15, C2)
    sled.vline(8, 9, 15, B2)
    sled.vline(8, 9, 12, B4)
    sled.set(7, 12, B3)  # cask tap plug

    # Two raised bronze hoops around barrel
    for hx in (10, 14):
        sled.set(hx, 8, B5)
        sled.set(hx, 9, B6)
        sled.set(hx, 10, B5)
        sled.vline(hx, 11, 13, B4)
        sled.vline(hx, 14, 15, B2)
        sled.set(hx, 16, B1)
        sled.vline(hx + 1, 9, 15, C2)
    # Top bung
    sled.set(12, 8, C3)

    sled.stroke_outside(B0)
    sled.paste_onto(base)

    # 4. Solid bronze pit pony leaning forward on cast rocker rail (x=20..44, y=2..20)
    # 4a. Far legs + cast bronze rocker rail
    far_pony = Layer(w, h)
    # Curved cast bronze rocker rail along plinth top
    far_pony.set(22, 17, B4)
    far_pony.set(23, 18, B4)
    far_pony.hline(24, 39, 19, B3)
    far_pony.hline(26, 36, 18, B4)
    far_pony.set(40, 18, B4)
    far_pony.set(41, 17, B5)
    far_pony.set(42, 16, B5)
    # Far hind leg (braced back)
    far_pony.line(28, 13, 26, 18, B2, width=2)
    # Far foreleg (planted)
    far_pony.line(34, 13, 35, 18, B2, width=2)
    far_pony.stroke_outside(B0)
    far_pony.paste_onto(base)

    # 4b. Main pit pony body, tail, leaning neck, mane & head
    pony = Layer(w, h)
    # Braided stocky tail
    pony.poly([(23, 8), (21, 10), (21, 14), (22, 14), (24, 10)], B3)
    pony.set(22, 9, B5)
    pony.set(21, 11, C2)
    pony.set(21, 13, B2)

    # Muscular croup, back & barrel chest (3/4 top plane clearly visible)
    pony.fill_ellipse(27.0, 10.5, 4.2, 3.6, B3)  # hindquarters
    pony.fill_ellipse(31.5, 10.5, 4.5, 3.5, B3)  # barrel torso
    pony.fill_ellipse(35.0, 9.8, 3.3, 3.6, B4)   # muscular shoulder

    # Top-left lit 3/4 back & croup plane
    pony.hline(25, 35, 7, B5)
    pony.hline(24, 36, 8, B5)
    pony.hline(24, 36, 9, B4)
    pony.hline(25, 28, 7, B6)  # croup specular gleam
    pony.hline(33, 35, 7, B6)  # shoulder gleam
    # Belly shading
    pony.hline(25, 36, 12, B2)
    pony.hline(26, 35, 13, B1)

    # Thick forward-leaning neck & hogged mane
    pony.poly([(33, 7), (36, 3), (40, 5), (38, 11), (34, 11)], B4)
    # Hogged mane ridge along top-left crest
    for mx, my in ((34, 5), (35, 4), (36, 3), (37, 3), (38, 3)):
        pony.set(mx, my, B6)
        pony.set(mx, my + 1, B5)
    pony.set(35, 5, C2)
    pony.set(37, 4, C2)
    # Throat shadow
    pony.line(37, 11, 40, 8, B2, width=1)

    # Two pointed pony ears (3/4 pair)
    pony.set(38, 2, B3)
    pony.set(40, 2, B5)
    pony.set(40, 3, B5)

    # Forward-leaning head & square pit-pony muzzle
    pony.poly([(38, 4), (41, 4), (43, 7), (43, 9), (41, 9), (38, 8)], B4)
    # Forehead & nasal bridge top plane (bright top-left light)
    pony.line(39, 4, 43, 7, B6, width=1)
    pony.line(39, 5, 42, 7, B5, width=1)
    # Cheek & muzzle shading
    pony.hline(41, 43, 9, B2)
    pony.set(42, 8, B1)

    # Near hind leg (pushing forward from rocker)
    pony.poly([(24, 11), (27, 11), (25, 15), (25, 18), (23, 18), (23, 14)], B4)
    pony.vline(24, 12, 17, B5)
    pony.vline(25, 15, 18, B2)

    # Near foreleg (leaning forward, knee bent into pull)
    pony.poly([(35, 11), (37, 11), (39, 14), (39, 18), (37, 18), (37, 15)], B4)
    pony.line(36, 11, 38, 14, B5, width=1)
    pony.vline(39, 15, 18, B2)

    pony.stroke_outside(B0)
    pony.paste_onto(base)

    # 4c. Crisp bronze surface details: eye, nostril, bridle, hauling collar & trace strap to sled
    base.set(40, 5, B0)  # eye
    base.set(43, 8, B0)  # nostril
    base.set(41, 8, B5)  # bit ring
    base.line(39, 6, 41, 8, C1, width=1)  # bridle strap

    # Heavy dwarven hauling collar over shoulders
    for cy in range(6, 13):
        cx = 34 if cy < 9 else 35
        base.set(cx, cy, C2)
        base.set(cx + 1, cy, C3)
    base.set(35, 7, B6)
    base.set(36, 10, B6)

    # Cast bronze hauling trace linking collar to barrel sled
    base.hline(18, 34, 11, B5)
    base.hline(18, 34, 12, C2)
    base.hline(18, 23, 10, B0)
    base.hline(18, 23, 13, B0)

    return base.img


def draw_washstand() -> Image.Image:
    """fa-dwarven-ore-pan-washstand: 32x32 px."""
    w, h = 32, 32
    base = Layer(w, h)

    # Ramps
    S = [col("steel", i) for i in range(7)]
    W = [col("wood", i) for i in range(7)]
    P = [col("orange", i) for i in range(6)]
    SH0 = col("ink", 0)
    SH1 = col("pavement", 0)

    # 1. Soft contact shadows under tripod oak legs and copper pitcher
    base.rect(10, 24, 14, 25, SH1)
    base.hline(11, 13, 25, SH0)
    base.rect(2, 27, 8, 28, SH1)
    base.hline(3, 7, 28, SH0)
    base.rect(23, 27, 29, 28, SH1)
    base.hline(24, 28, 28, SH0)
    base.rect(12, 28, 22, 30, SH1)
    base.hline(13, 21, 29, SH0)

    # 2. Rear stubby oak leg & triangular oak stretcher frame
    rear_wood = Layer(w, h)
    # Third (rear) stubby oak leg positioned at x=11..13, y=15..24 so its full leg & foot read clearly
    rear_wood.rect(11, 15, 13, 24, W[2])
    rear_wood.vline(11, 16, 24, W[3])
    rear_wood.vline(13, 16, 24, W[1])
    # Horizontal oak cross-stretcher connecting the three legs
    rear_wood.hline(6, 25, 21, W[4])
    rear_wood.hline(6, 25, 22, W[2])
    rear_wood.stroke_outside(W[0])
    rear_wood.paste_onto(base)

    # 3. Front-left and front-right stubby splayed oak legs
    front_legs = Layer(w, h)
    # Left leg (splaying slightly down-left from y=13..27)
    for y in range(13, 28):
        dx = 0 if y < 20 else -1
        xL = 4 + dx
        front_legs.set(xL, y, W[5])
        front_legs.set(xL + 1, y, W[4])
        front_legs.set(xL + 2, y, W[2])
    front_legs.vline(4, 14, 18, W[6])
    # Right leg (splaying slightly down-right from y=13..27)
    for y in range(13, 28):
        dx = 0 if y < 20 else 1
        xL = 25 + dx
        front_legs.set(xL, y, W[4])
        front_legs.set(xL + 1, y, W[3])
        front_legs.set(xL + 2, y, W[1])
    front_legs.stroke_outside(W[0])
    front_legs.paste_onto(base)

    # Iron leg brackets/bolts at top of front oak legs
    base.set(5, 16, S[5])
    base.set(5, 17, S[1])
    base.set(26, 16, S[4])
    base.set(26, 17, S[1])

    # 4. Copper pitcher tucked beneath the front (x=12..23, y=18..29)
    pitcher = Layer(w, h)
    # 3/4 open mouth + pinched left pouring spout
    pitcher.hline(14, 18, 19, P[1])
    pitcher.hline(13, 18, 20, P[4])
    pitcher.set(13, 19, P[5])  # pinched spout highlight
    pitcher.hline(15, 17, 19, P[0])  # dark hollow opening
    # Neck
    pitcher.hline(14, 18, 21, P[3])
    pitcher.set(14, 21, P[4])
    pitcher.set(18, 21, P[1])
    # Round hammered copper belly
    for y in range(22, 29):
        x1 = 14 if y in (22, 28) else 13
        x2 = 19 if y in (22, 28) else 20
        for x in range(x1, x2 + 1):
            if x <= 14:
                c = P[4]
            elif x <= 16:
                c = P[3]
            elif x <= 18:
                c = P[2]
            else:
                c = P[1]
            pitcher.set(x, y, c)
    # Specular copper sheen & hammered waist band
    pitcher.vline(14, 23, 26, P[5])
    pitcher.set(15, 23, P[5])
    pitcher.hline(14, 19, 25, P[4])
    pitcher.set(18, 25, P[2])
    pitcher.set(19, 25, P[1])
    # D-shaped copper handle on right (with transparent inner loop)
    pitcher.set(20, 20, P[4])
    pitcher.set(21, 20, P[4])
    pitcher.vline(22, 21, 25, P[3])
    pitcher.set(22, 24, P[2])
    pitcher.set(22, 25, P[2])
    pitcher.set(21, 26, P[1])
    pitcher.set(20, 26, P[1])

    pitcher.stroke_outside(P[0])
    # Keep inner handle loop open
    pitcher.clear_px(21, 22)
    pitcher.clear_px(21, 23)
    pitcher.clear_px(21, 24)
    # Restore background behind handle hole by pasting pitcher
    pitcher.paste_onto(base)
    # Ensure crisp dark inner mouth pixel after outline
    base.hline(15, 17, 19, P[0])

    # 5. Broad iron gold pan with ridged inner slope (x=1..30, y=1..17)
    pan = Layer(w, h)

    # 5a. Shallow sloped exterior front wall of pan (visible below front rim, y=8..16)
    cx, cy_bot = 15.5, 9.6
    rx_bot, ry_bot = 12.6, 6.6
    for y in range(7, 17):
        for x in range(2, 30):
            dx = (x - cx) / rx_bot
            dy = (y - cy_bot) / ry_bot
            if dx * dx + dy * dy <= 1.0:
                if x < 9:
                    c = S[4]
                elif x < 16:
                    c = S[3]
                elif x < 23:
                    c = S[2]
                else:
                    c = S[1]
                if dy > 0.78:
                    c = S[1]
                pan.set(x, y, c)

    # Forged iron side lug handles
    pan.rect(2, 7, 3, 9, S[4])
    pan.set(2, 7, S[5])
    pan.rect(28, 7, 29, 9, S[2])
    pan.set(29, 7, S[3])

    # 5b. Broad 3/4 top rim & concentric ridged inner slope
    cy_top = 7.6
    rx_top, ry_top = 13.4, 6.2
    for y in range(1, 15):
        for x in range(2, 30):
            dx = (x - cx) / rx_top
            dy = (y - cy_top) / ry_top
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                # Wide rolled outer rim (0.82..1.0)
                if d >= 0.82:
                    if dx + dy < -0.35:
                        c = S[6]
                    elif dx + dy < 0.35:
                        c = S[5]
                    elif dx < 0.4:
                        c = S[4]
                    else:
                        c = S[3]
                    pan.set(x, y, c)

    # Stepped concentric gold-pan riffles sloping down to foreshortened inner bed
    # Concave lighting: top-left inner wall faces down-right (shadowed), bottom-right wall faces up-left (lit)
    rings = [
        # (cy_ring, rx_r, ry_r, is_groove)
        (7.9, 11.1, 5.0, True),
        (8.0, 10.3, 4.6, False),
        (8.3, 8.8, 3.9, True),
        (8.4, 8.0, 3.5, False),
        (8.7, 6.4, 2.8, True),
        (8.8, 5.6, 2.4, False),
    ]
    for cy_r, rx_r, ry_r, is_groove in rings:
        for y in range(2, 14):
            for x in range(4, 28):
                dx = (x - cx) / rx_r
                dy = (y - cy_r) / ry_r
                if dx * dx + dy * dy <= 1.0:
                    lit = dx * 0.45 + dy * 0.85  # positive on lower-right inner slope facing top-left light
                    if is_groove:
                        c = S[1] if lit < 0.1 else S[2]
                    else:
                        if lit < -0.25:
                            c = S[2]
                        elif lit < 0.2:
                            c = S[3]
                        elif lit < 0.55:
                            c = S[4]
                        else:
                            c = S[5]
                    pan.set(x, y, c)

    # Flat center floor of the gold pan
    for y in range(6, 13):
        for x in range(10, 22):
            dx = (x - cx) / 4.4
            dy = (y - 9.0) / 1.8
            if dx * dx + dy * dy <= 1.0:
                c = S[4] if (x + y) % 5 == 0 else S[3]
                if dx < -0.3 and dy < 0.0:
                    c = S[2]
                pan.set(x, y, c)

    # Crisp inner rim lip shadow under top-left overhang & bright front-inside rim glint
    pan.stroke_outside(S[0])
    pan.paste_onto(base)

    # Side handle rivets
    base.set(3, 8, S[6])
    base.set(28, 8, S[4])

    return base.img


def draw_highchair() -> Image.Image:
    """fa-dwarven-hammerhead-highchair: 32x48 px."""
    w, h = 32, 48
    base = Layer(w, h)

    W = [col("wood", i) for i in range(7)]
    CD5 = col("cedar", 5)
    P = [col("orange", i) for i in range(6)]
    R = [col("red", i) for i in range(6)]
    SH0 = col("ink", 0)
    SH1 = col("pavement", 0)

    # 1. Soft floor contact shadows under four splayed legs
    base.rect(2, 40, 7, 42, SH1)
    base.hline(3, 6, 41, SH0)
    base.rect(24, 40, 29, 42, SH1)
    base.hline(25, 28, 41, SH0)
    base.rect(4, 44, 10, 46, SH1)
    base.hline(5, 9, 45, SH0)
    base.rect(21, 44, 27, 46, SH1)
    base.hline(22, 26, 45, SH0)
    base.hline(8, 23, 42, SH1)

    # 2. Rear splayed stout legs (ending at y=41) + rear & side stretchers
    rear = Layer(w, h)
    # Rear-left stout leg (x=4..6 at y=28 splaying to x=3..5 at y=40)
    for y in range(28, 41):
        xL = 4 if y < 34 else 3
        rear.set(xL, y, W[3])
        rear.set(xL + 1, y, W[2])
        rear.set(xL + 2, y, W[1])
    # Rear-right stout leg (x=25..27 at y=28 splaying to x=26..28 at y=40)
    for y in range(28, 41):
        xL = 25 if y < 34 else 26
        rear.set(xL, y, W[2])
        rear.set(xL + 1, y, W[1])
        rear.set(xL + 2, y, W[1])
    # Rear cross-stretcher
    rear.hline(6, 25, 33, W[2])
    rear.hline(6, 25, 34, W[1])
    # Left & right side stretchers linking rear legs forward to front legs
    rear.line(5, 34, 8, 37, W[4], width=2)
    rear.line(26, 34, 23, 37, W[2], width=2)
    rear.stroke_outside(W[0])
    rear.paste_onto(base)

    # 3. Under-seat frame & front stout splayed legs (ending at y=45)
    front_legs = Layer(w, h)
    # Stout wooden seat apron
    front_legs.hline(8, 23, 29, W[4])
    front_legs.hline(8, 23, 30, W[2])

    # Front-left stout leg (3px core + 1px outline = 5px stout leg)
    for y in range(29, 45):
        xL = 7 if y < 36 else 6
        front_legs.set(xL, y, W[5])
        front_legs.set(xL + 1, y, W[4])
        front_legs.set(xL + 2, y, W[3])
    front_legs.vline(7, 30, 34, CD5)
    front_legs.hline(6, 8, 43, W[5])

    # Front-right stout leg
    for y in range(29, 45):
        xL = 22 if y < 36 else 23
        front_legs.set(xL, y, W[4])
        front_legs.set(xL + 1, y, W[3])
        front_legs.set(xL + 2, y, W[2])
    front_legs.hline(23, 25, 43, W[4])

    front_legs.stroke_outside(W[0])
    front_legs.paste_onto(base)

    # 4. Front footrest spanning across the front legs (x=6..25, y=35..40)
    footrest = Layer(w, h)
    # 3/4 top step plane (y=36..38)
    footrest.rect(7, 36, 24, 38, W[5])
    footrest.hline(7, 19, 36, W[6])
    footrest.hline(7, 18, 38, CD5)  # bright front bevel
    # Anti-slip tread grooves
    for gx in range(9, 23, 2):
        footrest.set(gx, 37, W[3])
    # Front thickness of footrest (y=39)
    footrest.hline(7, 17, 39, W[3])
    footrest.hline(18, 24, 39, W[2])
    footrest.stroke_outside(W[0])
    footrest.paste_onto(base)
    # Copper mounting pins on footrest
    base.set(8, 39, P[4])
    base.set(23, 39, P[3])

    # 5. Red padded seat (lower cushion + upper backrest cushion) & wooden side armrests/stiles
    # 5a. Wooden side skirts / armrests & backrest stiles
    frame = Layer(w, h)
    frame.rect(6, 21, 7, 28, W[4])
    frame.vline(6, 21, 27, W[5])
    frame.rect(24, 21, 25, 28, W[2])
    frame.vline(24, 21, 27, W[3])
    # Backrest stiles supporting hammerhead
    frame.rect(8, 13, 9, 18, W[4])
    frame.vline(8, 13, 17, W[5])
    frame.rect(22, 13, 23, 18, W[2])
    frame.stroke_outside(W[0])
    frame.paste_onto(base)

    # 5b. Red seat cushion (prominently visible below copper tray y=23..28 and behind tray cutout y=13..17)
    seat = Layer(w, h)
    # Upper backrest / inner seat well cushion
    seat.rect(10, 13, 21, 17, R[3])
    seat.hline(10, 17, 14, R[4])
    seat.hline(11, 15, 13, R[5])
    seat.hline(10, 21, 16, R[2])
    seat.hline(10, 21, 17, R[1])

    # Lower thick red seat cushion protruding under the feeding tray
    seat.rect(8, 23, 23, 28, R[3])
    seat.hline(8, 23, 23, R[1])  # cast shadow directly beneath overhanging copper tray
    seat.hline(8, 18, 24, R[4])  # 3/4 top cushion roll catching light
    seat.hline(9, 15, 24, R[5])
    seat.hline(19, 23, 24, R[3])
    seat.hline(18, 23, 26, R[2])
    seat.hline(18, 23, 27, R[2])
    seat.hline(8, 23, 28, R[1])
    # Tufted upholstery buttons
    seat.set(12, 26, R[1])
    seat.set(12, 27, R[4])
    seat.set(19, 26, R[1])
    seat.set(19, 27, R[3])

    seat.stroke_outside(R[0])
    seat.paste_onto(base)

    # 6. Copper feeding tray above the red seat (x=4..27, y=15..23)
    tray = Layer(w, h)
    # Wrap-around wings resting on armrests
    tray.rect(5, 16, 9, 20, P[4])
    tray.rect(22, 16, 26, 20, P[3])
    # Broad front feeding tray top plane (y=17..20)
    tray.rect(5, 17, 26, 20, P[4])
    # Top-left rim specular highlights
    tray.hline(5, 9, 16, P[5])
    tray.vline(5, 16, 20, P[5])
    tray.hline(5, 19, 20, P[5])
    tray.hline(20, 26, 20, P[4])
    tray.vline(26, 16, 20, P[2])

    # Recessed inner feeding tray well (x=7..24, y=18..19)
    tray.hline(7, 24, 18, P[2])
    tray.hline(7, 14, 18, P[1])  # inner rim shadow
    tray.hline(7, 24, 19, P[3])
    tray.hline(10, 21, 19, P[4])  # polished copper basin sheen

    # Front hammered apron of copper tray (y=21..22)
    for x in range(5, 27):
        if x <= 10:
            c = P[4]
        elif x <= 19:
            c = P[3]
        else:
            c = P[2]
        tray.set(x, 21, c)
        tray.set(x, 22, P[2] if x <= 18 else P[1])

    tray.stroke_outside(P[0])
    tray.paste_onto(base)
    # Tiny copper rivets on tray front lip
    base.set(7, 21, P[5])
    base.set(15, 21, P[5])
    base.set(24, 21, P[4])

    # 7. Broad wooden hammerhead capping the backrest (x=2..29, y=1..14)
    hammer = Layer(w, h)
    # Stepped dwarven warhammer head silhouette:
    # Left striking poll (x=3..8, y=3..13), left neck (x=9..10, y=4..12),
    # Central eye block (x=11..20, y=2..13), right neck (x=21..22, y=4..12),
    # Right striking poll (x=23..28, y=3..13)

    # 7a. 3/4 Top plane of hammerhead (y=2..6)
    hammer.rect(11, 2, 20, 6, W[5])
    hammer.hline(11, 18, 2, W[6])
    hammer.rect(3, 3, 8, 6, W[5])
    hammer.hline(3, 8, 3, W[6])
    hammer.rect(23, 3, 28, 6, W[4])
    hammer.hline(23, 27, 3, W[5])
    hammer.rect(9, 4, 10, 6, W[4])
    hammer.rect(21, 4, 22, 6, W[3])

    # Bright beveled top-front edge across hammerhead blocks (y=6)
    hammer.hline(3, 8, 6, CD5)
    hammer.hline(9, 10, 6, W[5])
    hammer.hline(11, 20, 6, CD5)
    hammer.hline(21, 22, 6, W[4])
    hammer.hline(23, 27, 6, W[6])

    # Protruding hammer haft eye tenon on top center (x=14..17, y=3..4)
    hammer.rect(13, 3, 18, 5, W[3])
    hammer.rect(14, 3, 17, 4, CD5)
    hammer.hline(14, 17, 4, W[5])

    # 7b. Front face of hammerhead (y=7..13)
    # Left striking poll block
    hammer.rect(3, 7, 8, 13, W[4])
    hammer.vline(3, 4, 12, CD5)  # lit left striking chamfer
    hammer.vline(4, 7, 12, W[5])
    hammer.vline(8, 7, 13, W[3])
    hammer.hline(3, 8, 13, W[2])

    # Recessed waist necks
    hammer.rect(9, 7, 10, 12, W[2])
    hammer.hline(9, 10, 12, W[1])
    hammer.rect(21, 7, 22, 12, W[1])

    # Central hammer hub block with carved dwarven diamond boss
    hammer.rect(11, 7, 20, 13, W[3])
    hammer.vline(11, 7, 12, W[4])
    hammer.hline(11, 20, 13, W[2])
    # Carved diamond/anvil emblem
    hammer.rect(13, 8, 18, 12, W[2])
    hammer.hline(14, 17, 9, W[5])
    hammer.set(14, 9, CD5)
    hammer.set(15, 9, CD5)
    hammer.hline(14, 17, 10, W[4])
    hammer.hline(14, 17, 11, W[3])
    hammer.set(17, 11, W[1])

    # Right striking poll block (shaded away from top-left light)
    hammer.rect(23, 7, 28, 13, W[3])
    hammer.vline(23, 7, 12, W[4])
    hammer.vline(27, 4, 13, W[2])
    hammer.vline(28, 4, 13, W[1])  # foreshortened dark right striking face
    hammer.hline(23, 28, 13, W[1])

    hammer.stroke_outside(W[0])
    hammer.paste_onto(base)

    return base.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-dwarven-cask-rocking-horse-statue", (48, 32), draw_statue()),
        ("fa-dwarven-ore-pan-washstand", (32, 32), draw_washstand()),
        ("fa-dwarven-hammerhead-highchair", (32, 48), draw_highchair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()