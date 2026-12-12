import math
import os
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
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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


def poly_mask(width: int, height: int, pts: list[tuple[int, int]]) -> set[tuple[int, int]]:
    m = Image.new("L", (width, height), 0)
    d = ImageDraw.Draw(m)
    d.polygon(pts, fill=255, outline=255)
    mp = m.load()
    out: set[tuple[int, int]] = set()
    for y in range(height):
        for x in range(width):
            if mp[x, y] > 0:
                out.add((x, y))
    return out


def is_border4(pt: tuple[int, int], region: set[tuple[int, int]]) -> bool:
    x, y = pt
    return (
        (x - 1, y) not in region
        or (x + 1, y) not in region
        or (x, y - 1) not in region
        or (x, y + 1) not in region
    )


def draw_plump_cherry(c: PixelCanvas, x0: int, y0: int, socket_side: str) -> None:
    """Draws an 11x12 plump 3/4 top-down crimson cherry at (x0..x0+10, y0..y0+11)."""
    maple = PAL["maple"]
    red = PAL["red"]
    pink = PAL["pink"]

    # Build heart-shouldered plump cherry mask in local coords (lx: 0..10, ly: 0..11)
    spans = {
        0: [(2, 4), (6, 8)],
        1: [(1, 9)],
        2: [(0, 10)],
        3: [(0, 10)],
        4: [(0, 10)],
        5: [(0, 10)],
        6: [(0, 10)],
        7: [(0, 10)],
        8: [(0, 10)],
        9: [(0, 10)],
        10: [(1, 9)],
        11: [(2, 8)],
    }
    mask: set[tuple[int, int]] = set()
    for ly, segs in spans.items():
        for sx, ex in segs:
            for lx in range(sx, ex + 1):
                mask.add((lx, ly))

    for lx, ly in mask:
        gx, gy = x0 + lx, y0 + ly
        if is_border4((lx, ly), mask):
            c.set(gx, gy, maple[0])
            continue

        # 3/4 top plane (ly 1..5) vs plump front belly (ly 5..10)
        if ly <= 4:
            # Top dome lit from top-left
            if lx <= 5:
                col = red[3]
            elif lx <= 7:
                col = maple[4]
            else:
                col = maple[3]
        elif ly <= 7:
            if lx <= 3:
                col = maple[4]
            elif lx <= 6:
                col = maple[3]
            elif lx <= 8:
                col = maple[2]
            else:
                col = maple[1]
        else:
            # Lower belly with subtle warm reflected rim on bottom-left
            if ly == 10 and 2 <= lx <= 5:
                col = maple[2]
            elif lx <= 4 and ly == 8:
                col = maple[3]
            elif lx <= 6 and ly <= 9:
                col = maple[2]
            else:
                col = maple[1]
        c.set(gx, gy, col)

    # Top cleft notch & 3/4 stem-dimple hollow on top plane
    c.set(x0 + 5, y0 + 1, maple[0])
    c.set(x0 + 5, y0 + 2, maple[1])
    c.set(x0 + 4, y0 + 3, maple[2])
    c.set(x0 + 5, y0 + 3, maple[1])
    c.set(x0 + 6, y0 + 3, maple[1])
    c.set(x0 + 5, y0 + 4, red[3])

    # Crisp glossy top-left specular highlight
    c.set(x0 + 2, y0 + 1, red[4])
    c.set(x0 + 3, y0 + 1, red[5])
    c.set(x0 + 1, y0 + 2, red[4])
    c.set(x0 + 2, y0 + 2, pink[5])
    c.set(x0 + 3, y0 + 2, red[5])
    c.set(x0 + 1, y0 + 3, red[4])
    c.set(x0 + 2, y0 + 3, red[5])
    c.set(x0 + 3, y0 + 3, red[4])
    c.set(x0 + 2, y0 + 4, red[4])
    # Secondary soft sheen on right upper lobe
    c.set(x0 + 7, y0 + 2, red[4])
    c.set(x0 + 8, y0 + 2, red[3])

    # Indented side socket where the barbell twig skewers the cherry
    if socket_side == "right":
        for sy in range(4, 9):
            c.set(x0 + 9, y0 + sy, maple[1])
    elif socket_side == "left":
        for sy in range(4, 9):
            c.set(x0 + 1, y0 + sy, maple[1])


def make_fairy_cherry_dumbbell() -> Image.Image:
    """32x16 px: Two plump crimson cherries joined by a thick pale twig with a single green leaf at one end."""
    c = PixelCanvas(32, 16)
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    foliage = PAL["foliage"]

    # 1. Opaque floor contact shadow
    c.hline(2, 12, 14, asphalt[1])
    c.hline(3, 11, 14, ink[0])
    c.hline(4, 10, 15, asphalt[1])

    c.hline(19, 29, 14, asphalt[1])
    c.hline(20, 28, 14, ink[0])
    c.hline(21, 27, 15, asphalt[1])

    # Subtle floor shadow beneath elevated central twig bar
    c.hline(13, 18, 14, asphalt[1])

    # 2. Left protruding pale twig barbell collar/stub (x=0..2, y=6..10)
    c.hline(1, 2, 6, cream[0])
    c.set(0, 7, cream[0])
    c.set(1, 7, cream[5])
    c.set(2, 7, cream[6])
    c.set(0, 8, cream[0])
    c.set(1, 8, cream[3])
    c.set(2, 8, cream[4])
    c.set(0, 9, cream[0])
    c.set(1, 9, cream[1])
    c.set(2, 9, cream[2])
    c.hline(1, 2, 10, cream[0])

    # 3. Plump left & right crimson cherry weights (11x12 each)
    draw_plump_cherry(c, 2, 2, socket_side="right")
    draw_plump_cherry(c, 19, 2, socket_side="left")

    # 4. Central thick pale twig bar (x=11..20, y=6..10) skewering both cherries
    c.set(11, 5, maple[0])
    c.set(20, 5, maple[0])
    c.hline(11, 20, 6, cream[0])
    # Top plane of cylindrical twig (y=7)
    for x in range(11, 21):
        c.set(x, 7, cream[5])
    c.set(12, 7, cream[6])
    c.set(13, 7, cream[6])
    c.set(14, 7, cream[6])
    c.set(16, 7, cream[4])
    c.set(18, 7, cream[6])
    c.set(20, 7, cream[4])
    # Front-upper wood grain face (y=8)
    for x in range(11, 21):
        c.set(x, 8, cream[4])
    c.set(11, 8, cream[3])
    c.set(15, 8, cream[3])
    c.set(16, 8, cream[2])
    c.set(19, 8, cream[3])
    c.set(20, 8, cream[2])
    # Shaded lower cylindrical face (y=9)
    for x in range(11, 21):
        c.set(x, 9, cream[2])
    c.set(11, 9, cream[1])
    c.set(15, 9, cream[1])
    c.set(19, 9, cream[1])
    c.set(20, 9, cream[1])
    c.hline(11, 20, 10, cream[0])
    c.set(11, 11, maple[0])
    c.set(20, 11, maple[0])

    # 5. Right protruding pale twig barbell end (x=29..31, y=6..10)
    c.hline(29, 30, 6, cream[0])
    c.set(29, 7, cream[5])
    c.set(30, 7, cream[4])
    c.set(31, 7, cream[0])
    c.set(29, 8, cream[4])
    c.set(30, 8, cream[3])
    c.set(31, 8, cream[0])
    c.set(29, 9, cream[2])
    c.set(30, 9, cream[1])
    c.set(31, 9, cream[0])
    c.hline(29, 30, 10, cream[0])

    # 6. Single crisp green leaf sprouting from the right twig end (x=25..31, y=0..6)
    leaf_pixels = {
        (25, 0): foliage[0],
        (26, 0): foliage[0],
        (27, 0): foliage[0],
        (25, 1): foliage[0],
        (26, 1): foliage[6],
        (27, 1): foliage[5],
        (28, 1): foliage[4],
        (29, 1): foliage[0],
        (25, 2): foliage[0],
        (26, 2): foliage[5],
        (27, 2): foliage[6],
        (28, 2): foliage[5],
        (29, 2): foliage[4],
        (30, 2): foliage[0],
        (26, 3): foliage[0],
        (27, 3): foliage[4],
        (28, 3): foliage[6],
        (29, 3): foliage[4],
        (30, 3): foliage[3],
        (31, 3): foliage[0],
        (27, 4): foliage[0],
        (28, 4): foliage[2],
        (29, 4): foliage[5],
        (30, 4): foliage[2],
        (31, 4): foliage[0],
        (28, 5): foliage[0],
        (29, 5): foliage[3],
        (30, 5): foliage[0],
        (29, 6): foliage[1],
    }
    for (lx, ly), col in leaf_pixels.items():
        c.set(lx, ly, col)

    return c.img


def make_walnut_treadle_pump() -> Image.Image:
    """32x32 px: Ridged walnut shell anchoring a stout green pump with downturned spout and broad leaf lever."""
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    green = PAL["green"]
    foliage = PAL["foliage"]
    cream = PAL["cream"]
    glass = PAL["glass"]

    # 1. Ground contact shadow under walnut shell & right treadle overhang
    for y in range(28, 31):
        for x in range(4, 28):
            dx = (x - 14.5) / 10.5
            dy = (y - 28.8) / 1.8
            d = dx * dx + dy * dy
            if d <= 0.62:
                c.set(x, y, ink[0])
            elif d <= 1.0:
                c.set(x, y, asphalt[1])
    c.hline(23, 28, 28, asphalt[1])
    c.hline(24, 27, 29, asphalt[1])

    # 2. Ridged half-walnut shell base (x=5..24, y=17..29)
    shell_spans = {
        17: (9, 20),
        18: (7, 22),
        19: (6, 23),
        20: (6, 23),
        21: (5, 24),
        22: (5, 24),
        23: (5, 24),
        24: (5, 24),
        25: (5, 24),
        26: (5, 24),
        27: (6, 23),
        28: (6, 23),
        29: (8, 21),
    }
    shell_mask: set[tuple[int, int]] = set()
    for y, (sx, ex) in shell_spans.items():
        for x in range(sx, ex + 1):
            shell_mask.add((x, y))

    for x, y in shell_mask:
        if is_border4((x, y), shell_mask):
            c.set(x, y, wood[0])
            continue
        # 3/4 top-left lit dome shading
        if y <= 20:
            col = wood[6] if x <= 13 else (wood[4] if x <= 18 else wood[3])
        elif y <= 24:
            if x <= 10:
                col = wood[5]
            elif x <= 14:
                col = wood[4]
            elif x <= 19:
                col = wood[3]
            else:
                col = wood[2]
        else:
            if x <= 10:
                col = wood[4]
            elif x <= 15:
                col = wood[3]
            else:
                col = wood[2]
        c.set(x, y, col)

    # Raised central walnut suture seam (x=14..15, y=20..28)
    for y in range(20, 29):
        c.set(13, y, wood[2] if y < 25 else wood[1])
        c.set(14, y, cedar[5] if y <= 23 else wood[6])
        c.set(15, y, wood[4] if y <= 24 else wood[3])
        c.set(16, y, wood[1])

    # Sculpted curved longitudinal ridges & deep walnut pits
    left_furrows = [(8, 21), (8, 22), (7, 23), (7, 24), (8, 25), (8, 26),
                    (11, 20), (10, 21), (10, 22), (10, 23), (11, 24), (11, 25), (11, 26), (11, 27)]
    left_ridges = [(9, 20), (9, 21), (9, 22), (9, 23), (9, 24), (9, 25),
                   (12, 20), (12, 21), (12, 22), (12, 23), (12, 24),
                   (6, 21), (6, 22), (7, 19), (7, 20)]
    right_furrows = [(18, 21), (19, 22), (19, 23), (19, 24), (18, 25), (18, 26), (18, 27),
                     (21, 21), (22, 22), (22, 23), (22, 24), (21, 25), (21, 26)]
    right_ridges = [(17, 20), (17, 21), (17, 22), (17, 23), (17, 24),
                    (20, 20), (20, 21), (20, 22), (20, 23), (20, 24)]

    for fx, fy in left_furrows:
        c.set(fx, fy, wood[2] if fy <= 22 else wood[1])
    for rx, ry in left_ridges:
        c.set(rx, ry, cedar[5] if ry <= 22 else wood[6])
    for fx, fy in right_furrows:
        c.set(fx, fy, wood[1])
    for rx, ry in right_ridges:
        c.set(rx, ry, wood[4] if ry <= 22 else wood[3])

    # Recessed collar rim where pump seats into walnut shell (y=18..20)
    c.hline(8, 21, 20, wood[0])
    c.set(8, 19, wood[0])
    c.set(21, 19, wood[0])

    # 3. Stout green pump cylinder (x=9..20, y=5..19)
    # Base flange ring (x=8..21, y=17..19)
    c.hline(9, 20, 17, green[0])
    c.set(8, 18, green[0])
    for x, shade in zip(range(9, 21), [3, 4, 5, 4, 3, 3, 2, 2, 1, 1, 1, 0]):
        c.set(x, 18, green[shade])
    c.set(21, 18, green[0])
    c.hline(9, 20, 19, green[0])

    # Main vertical cylinder body (x=9..20, y=9..17)
    col_shades = [0, 3, 5, 4, 3, 3, 2, 2, 1, 1, 1, 0]
    for y in range(9, 18):
        for idx, x in enumerate(range(9, 21)):
            c.set(x, y, green[col_shades[idx]])

    # Mid-barrel reinforcing rib (y=13..14)
    c.set(8, 13, green[0])
    c.set(21, 13, green[0])
    for idx, x in enumerate(range(9, 21)):
        s = min(5, col_shades[idx] + 1) if 0 < idx < 11 else 0
        c.set(x, 13, green[s])
    for idx, x in enumerate(range(9, 21)):
        s = max(1, col_shades[idx] - 1) if 0 < idx < 11 else 0
        c.set(x, 14, green[s])
    c.set(8, 14, green[0])
    c.set(21, 14, green[0])

    # 3/4 top-down elliptical pump cap (x=8..21, y=5..9)
    c.hline(11, 18, 5, green[0])
    c.hline(9, 10, 6, green[0])
    c.hline(11, 15, 6, green[5])
    c.hline(16, 18, 6, green[4])
    c.hline(19, 20, 6, green[0])

    c.set(8, 7, green[0])
    c.hline(9, 12, 7, green[5])
    c.hline(13, 16, 7, green[1])  # Central gland socket for piston rod
    c.hline(17, 19, 7, green[3])
    c.set(20, 7, green[2])
    c.set(21, 7, green[0])

    c.set(8, 8, green[0])
    c.hline(9, 11, 8, green[4])
    c.hline(12, 16, 8, green[3])
    c.hline(17, 19, 8, green[2])
    c.set(20, 8, green[1])
    c.set(21, 8, green[0])

    c.set(9, 9, green[0])
    c.hline(10, 19, 9, green[1])
    c.set(11, 9, green[2])
    c.set(12, 9, green[2])
    c.set(20, 9, green[0])

    # 4. Downturned green spout on the left side (x=1..9, y=10..17) + water droplet
    c.hline(4, 9, 10, green[0])
    c.set(3, 11, green[0])
    c.hline(4, 8, 11, green[5])
    c.set(9, 11, green[4])

    c.set(2, 12, green[0])
    c.hline(3, 5, 12, green[5])
    c.hline(6, 8, 12, green[4])
    c.set(9, 12, green[3])

    c.set(1, 13, green[0])
    c.hline(2, 3, 13, green[4])
    c.hline(4, 6, 13, green[3])
    c.hline(7, 9, 13, green[2])

    c.set(1, 14, green[0])
    c.set(2, 14, green[4])
    c.set(3, 14, green[3])
    c.set(4, 14, green[2])
    c.hline(5, 9, 14, green[0])

    # Vertical downturned nozzle mouth
    c.set(1, 15, green[0])
    c.set(2, 15, green[4])
    c.set(3, 15, green[3])
    c.set(4, 15, green[1])
    c.set(5, 15, green[0])

    c.set(1, 16, green[0])
    c.set(2, 16, green[5])
    c.set(3, 16, green[3])
    c.set(4, 16, green[1])
    c.set(5, 16, green[0])

    c.hline(1, 5, 17, green[0])
    c.set(3, 17, green[1])

    # Sparkling water droplet emerging below nozzle (x=2..4, y=19..22)
    c.set(3, 19, glass[0])
    c.set(2, 20, glass[0])
    c.set(3, 20, glass[6])
    c.set(4, 20, glass[0])
    c.set(2, 21, glass[0])
    c.set(3, 21, glass[4])
    c.set(4, 21, glass[0])
    c.set(3, 22, glass[0])

    # 5. Vertical pale wooden piston plunger & right fulcrum clevis (y=1..7)
    c.hline(14, 15, 1, cream[0])
    for y in range(2, 7):
        c.set(13, y, cream[0])
        c.set(14, y, cream[5])
        c.set(15, y, cream[3])
        c.set(16, y, cream[0])
    c.set(14, 7, cream[4])
    c.set(15, 7, cream[2])

    # Fulcrum post on right side of pump cap (x=18..20, y=4..6)
    c.hline(19, 20, 4, green[0])
    c.set(18, 5, green[0])
    c.set(19, 5, green[4])
    c.set(20, 5, green[2])
    c.set(21, 5, green[0])
    c.set(19, 6, green[3])
    c.set(20, 6, green[2])

    # 6. Broad leaf lever & linkage stem on the right side (x=14..30, y=2..21)
    # Leaf stem linking top plunger (14,2) across fulcrum (19,5) into leaf blade (21,8)
    stem_pts = [
        (14, 2), (16, 2), (22, 7), (21, 9), (14, 4)
    ]
    stem_mask = poly_mask(32, 32, stem_pts)
    for sx, sy in stem_mask:
        if is_border4((sx, sy), stem_mask):
            c.set(sx, sy, foliage[0])
        else:
            c.set(sx, sy, foliage[5])
    # Bright linkage pivot pins
    c.set(15, 3, cream[6])
    c.set(19, 5, cream[6])

    # Broad leaf pedal/lever blade (x=19..30, y=8..20) with 3/4 underside thickness
    leaf_pts = [
        (20, 8),
        (25, 8),
        (29, 11),
        (30, 15),
        (29, 19),
        (24, 19),
        (20, 16),
        (19, 12),
    ]
    top_leaf = poly_mask(32, 32, leaf_pts)
    thick_leaf: set[tuple[int, int]] = set()
    for lx, ly in top_leaf:
        thick_leaf.add((lx, ly + 1))
        thick_leaf.add((lx, ly + 2))
    all_leaf = top_leaf | thick_leaf

    # Draw underside thickness first
    for lx, ly in thick_leaf - top_leaf:
        if is_border4((lx, ly), all_leaf):
            c.set(lx, ly, foliage[0])
        else:
            c.set(lx, ly, foliage[1])

    # Draw broad top leaf surface
    for lx, ly in top_leaf:
        if is_border4((lx, ly), top_leaf) and (lx, ly + 1) not in (thick_leaf - top_leaf):
            c.set(lx, ly, foliage[0])
        elif (lx - 1, ly) not in top_leaf or (lx + 1, ly) not in top_leaf or (lx, ly - 1) not in top_leaf:
            c.set(lx, ly, foliage[0])
        else:
            # Lit upper-left blade vs shaded concave dip
            if (lx - 20) + (ly - 8) <= 8:
                c.set(lx, ly, foliage[5])
            elif lx >= 27 or ly >= 17:
                c.set(lx, ly, foliage[3])
            else:
                c.set(lx, ly, foliage[4])

    # Central midrib & branching lateral veins in bright foliage[6]
    midrib = [(21, 9), (22, 10), (23, 11), (24, 12), (25, 13), (26, 15), (27, 16), (28, 18)]
    for vx, vy in midrib:
        c.set(vx, vy, foliage[6])
    side_veins = [
        (24, 10), (25, 10), (26, 10),
        (26, 13), (27, 13), (28, 13),
        (21, 12), (22, 13),
        (22, 15), (23, 15), (24, 15),
    ]
    for vx, vy in side_veins:
        if (vx, vy) in top_leaf:
            c.set(vx, vy, foliage[5] if vx < 24 else foliage[6])

    # Crisp bottom-most leaf apex outline pixel
    c.set(29, 20, foliage[0])

    return c.img


def draw_thick_twig(
    c: PixelCanvas,
    pts: list[tuple[int, int]],
    ramp: list[tuple[int, int, int, int]],
) -> None:
    """Draws a 3px-thick bark-shaded twig segment with material-matched outline."""
    mask = poly_mask(c.w, c.h, pts)
    for x, y in mask:
        if is_border4((x, y), mask):
            c.set(x, y, ramp[0])
        else:
            # Top-left bark highlight vs lower-right shade
            if (x, y - 1) not in mask or is_border4((x, y - 1), mask):
                c.set(x, y, ramp[5])
            else:
                c.set(x, y, ramp[3])


def make_maple_leaf_fiddle() -> Image.Image:
    """32x32 px: Violin with 5-pointed red maple body resting diagonally in a forked twig stand, pale neck above two upper lobes."""
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    maple = PAL["maple"]
    red = PAL["red"]
    cream = PAL["cream"]
    white = PAL["white"]

    # 1. Ground contact shadow under forked twig stand legs & lower fiddle
    c.hline(4, 28, 29, asphalt[1])
    c.hline(5, 27, 30, asphalt[1])
    c.hline(6, 12, 29, ink[0])
    c.hline(17, 26, 29, ink[0])
    c.hline(7, 11, 30, ink[0])
    c.hline(18, 25, 30, ink[0])

    # 2. Forked twig stand (back structure drawn behind violin body)
    # Left spreading ground root leg (x=4..18, y=27..29)
    draw_thick_twig(c, [(4, 28), (18, 26), (19, 28), (5, 30)], wood)
    # Right spreading ground root leg (x=18..28, y=26..29)
    draw_thick_twig(c, [(18, 26), (28, 28), (27, 30), (17, 28)], wood)
    # Little forked root spur at bottom-right (25..29, 26..28)
    c.line(25, 27, 28, 26, wood[0])
    c.set(26, 27, wood[4])
    c.set(27, 27, wood[5])

    # Main rear trunk rising behind lower-right scoop of violin (x=17..21, y=16..28)
    draw_thick_twig(c, [(16, 16), (19, 16), (21, 27), (18, 27)], wood)

    # Left Y-fork branch emerging cleanly inside left C-bout waist notch (x=4..16, y=12..17)
    draw_thick_twig(c, [(4, 13), (6, 12), (17, 16), (15, 18)], wood)
    # Right Y-fork branch emerging behind upper-right neck shoulder (x=16..23, y=7..16)
    draw_thick_twig(c, [(16, 15), (21, 7), (23, 8), (19, 16)], wood)
    # Bark texture knots on rear twig stand
    c.set(7, 28, wood[5])
    c.set(8, 28, wood[4])
    c.set(22, 28, wood[5])
    c.set(23, 28, wood[4])
    c.set(19, 24, wood[5])
    c.set(19, 25, wood[3])
    c.set(21, 9, wood[5])
    c.set(6, 13, wood[5])

    # 3. Five-pointed red maple violin body (3/4 top soundboard + 3D side ribs)
    maple_pts = [
        (15, 11),  # neck root left
        (13, 12),  # upper-left neck notch
        (7, 9),    # POINT 1: upper-left maple lobe
        (9, 15),   # left C-bout waist sinus
        (3, 18),   # POINT 2: lower-left maple lobe
        (9, 21),   # lower-left maple scoop
        (11, 26),  # POINT 3: bottom apex maple lobe
        (16, 22),  # lower-right maple scoop
        (24, 21),  # POINT 4: lower-right maple lobe
        (18, 16),  # right C-bout waist sinus
        (25, 11),  # POINT 5: upper-right maple lobe
        (18, 13),  # upper-right neck notch
        (17, 11),  # neck root right
    ]
    top_plate = poly_mask(32, 32, maple_pts)

    # 3D side ribs shifted downward (+1..+3 y) to show 3/4 soundbox depth
    rib_region: set[tuple[int, int]] = set()
    for mx, my in top_plate:
        rib_region.add((mx, my + 1))
        rib_region.add((mx, my + 2))
        rib_region.add((mx, my + 3))
    full_body = top_plate | rib_region
    only_ribs = rib_region - top_plate

    # Render 3D side ribs below the top plate
    for rx, ry in only_ribs:
        if is_border4((rx, ry), full_body):
            c.set(rx, ry, maple[0])
        else:
            # Left-facing ribs slightly warmer than shaded right-facing ribs
            c.set(rx, ry, maple[2] if rx < 12 else maple[1])

    # Render 5-pointed crimson maple top soundboard
    for mx, my in top_plate:
        # Outer upper/side silhouette outline in maple[0]
        if (
            (mx - 1, my) not in top_plate
            or (mx + 1, my) not in top_plate
            or (mx, my - 1) not in top_plate
        ):
            c.set(mx, my, maple[0])
            continue

        # Lower bevel edge meeting the vertical 3D ribs
        if (mx, my + 1) not in top_plate:
            c.set(mx, my, maple[4] if mx <= 11 else maple[3])
            continue

        # Rich 3/4 top-left lit crimson maple wood shading across the soundboard
        light_val = (mx - 7) * 0.65 + (my - 10) * 0.85
        if light_val < 4.5:
            col = red[4]
        elif light_val < 8.5:
            col = red[3]
        elif light_val < 13.0:
            col = maple[4]
        elif light_val < 17.5:
            col = maple[3]
        else:
            col = maple[2]
        c.set(mx, my, col)

    # Sharpen & illuminate all 5 maple points so every lobe tip reads crisply at 1x
    c.set(7, 9, maple[0])
    c.set(8, 10, red[5])
    c.set(9, 11, red[4])

    c.set(3, 18, maple[0])
    c.set(4, 18, red[5])
    c.set(5, 18, red[4])
    c.set(5, 17, red[4])

    c.set(11, 26, maple[0])
    c.set(11, 25, maple[4])
    c.set(11, 24, maple[3])

    c.set(24, 21, maple[0])
    c.set(23, 21, maple[4])
    c.set(22, 20, maple[4])

    c.set(25, 11, maple[0])
    c.set(24, 12, maple[4])
    c.set(23, 12, red[3])

    # Specular lacquer highlight arc on upper-left maple bout
    c.set(8, 11, red[5])
    c.set(9, 12, red[5])
    c.set(6, 17, red[5])

    # 4. Violin details on the red maple soundboard: tailpiece, f-holes, bridge
    # Darkwood tailpiece anchored near bottom lobe (11,25) tapering toward (13,21)
    c.set(11, 25, darkwood[0])
    c.set(11, 24, darkwood[2])
    c.set(12, 24, darkwood[1])
    c.set(11, 23, darkwood[3])
    c.set(12, 23, darkwood[2])
    c.set(12, 22, darkwood[4])
    c.set(13, 22, darkwood[1])

    # Classic dark f-holes flanking the bridge
    for fx, fy in [(10, 16), (10, 17), (9, 18), (9, 19)]:
        c.set(fx, fy, maple[0])
    for fx, fy in [(17, 18), (17, 19), (16, 20), (16, 21)]:
        c.set(fx, fy, maple[0])

    # Pale maple bridge & 1px cast shadow
    for bx, by in [(12, 18), (13, 18), (14, 19), (15, 19)]:
        c.set(bx, by, cream[6])
        c.set(bx, by + 1, maple[1])

    # 5. Pale neck & fingerboard rising diagonally above the two upper lobes (y=1..15)
    # Fingerboard overlapping upper body (13..16, 11..15) up to pegbox (19..22, 4..5)
    neck_pts = [(13, 15), (15, 16), (22, 4), (19, 3)]
    neck_mask = poly_mask(32, 32, neck_pts)
    for nx, ny in neck_mask:
        if (nx - 1, ny) not in neck_mask or (nx, ny - 1) not in neck_mask:
            c.set(nx, ny, cream[0])
        elif (nx + 1, ny) not in neck_mask:
            c.set(nx, ny, cream[0])
        else:
            c.set(nx, ny, cream[5])

    # Ensure uninterrupted pale wood core & 3/4 side depth along the diagonal neck
    neck_core = [
        (14, 15), (15, 14), (15, 13), (16, 12), (16, 11),
        (17, 10), (18, 9), (18, 8), (19, 7), (19, 6), (20, 5), (21, 4),
    ]
    for nx, ny in neck_core:
        c.set(nx - 1, ny, cream[0])
        c.set(nx, ny, cream[6] if ny <= 10 else cream[5])
        c.set(nx + 1, ny, cream[3])
        c.set(nx + 2, ny, cream[0])
    # Clean square end of fingerboard over crimson body
    c.set(13, 15, cream[0])
    c.set(14, 16, cream[0])
    c.set(15, 16, cream[0])

    # Carved spiral scroll & tuning pegs at top-right (x=18..25, y=1..6)
    scroll_pixels = {
        (21, 1): cream[0], (22, 1): cream[0], (23, 1): cream[0],
        (20, 2): cream[0], (21, 2): cream[6], (22, 2): cream[6], (23, 2): cream[4], (24, 2): cream[0],
        (20, 3): cream[0], (21, 3): cream[5], (22, 3): cream[1], (23, 3): cream[5], (24, 3): cream[0],
        (21, 4): cream[5], (22, 4): cream[3], (23, 4): cream[0],
    }
    for (sx, sy), col in scroll_pixels.items():
        c.set(sx, sy, col)

    # Four lateral tuning pegs flanking pegbox
    c.set(18, 3, cream[0])
    c.set(19, 4, cream[5])
    c.set(17, 5, cream[0])
    c.set(18, 6, cream[5])
    c.set(24, 5, cream[4])
    c.set(25, 5, cream[0])
    c.set(23, 7, cream[4])
    c.set(24, 7, cream[0])

    # Fine bright strings running from tailpiece -> bridge -> pale fingerboard
    string_pts = [(12, 21), (13, 20), (13, 19), (14, 17), (14, 16), (15, 14), (16, 12), (17, 10), (18, 8), (19, 6)]
    for sx, sy in string_pts:
        c.set(sx, sy, white[6] if sy >= 17 else cream[6])

    # 6. Foreground twig stand cradle hooks overlapping rim to hold the fiddle securely
    # Left waist twig hook at (8..9, 14..16)
    c.set(8, 14, wood[0])
    c.set(8, 15, wood[5])
    c.set(9, 15, wood[4])
    c.set(9, 16, wood[0])
    c.set(8, 16, wood[0])

    # Lower-right cradle rest peg catching under the lower-right scoop (15..17, 24..27)
    c.set(15, 24, wood[0])
    c.set(16, 24, wood[0])
    c.set(15, 25, wood[5])
    c.set(16, 25, wood[4])
    c.set(17, 25, wood[0])
    c.set(15, 26, wood[0])
    c.set(16, 26, wood[4])
    c.set(17, 26, wood[3])
    c.set(16, 27, wood[0])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-fairy-cherry-dumbbell", (32, 16), make_fairy_cherry_dumbbell()),
        ("fa-walnut-treadle-pump", (32, 32), make_walnut_treadle_pump()),
        ("fa-maple-leaf-fiddle", (32, 32), make_maple_leaf_fiddle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()