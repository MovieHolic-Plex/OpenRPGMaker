#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Gothic Manor Wave 4 Props (10 pieces).
Produces 10 1x PNGs in tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/ strictly locked
to harness/object-gen-v2/palettes/fable-city.json (0 palette violations, 0 alpha violations, 0 #000000).
"""

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps = {}
    allowed = set()
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            cols.append((*rgb, 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def shadow_under(self, x0: int, x1: int, y: int, inner=None, outer=None):
        inner = inner or c("ink", 0)
        outer = outer or c("asphalt", 0)
        for x in range(x0, x1 + 1):
            if self.get(x, y)[3] == 0:
                col = outer if (x == x0 or x == x1) else inner
                self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. gm-c-coffin-closed.png — 32x16 (2x1)
# 3/4 beveled dark-walnut hexagonal gothic coffin with raised lid panel,
# silver cross filigree, brass side handles & opaque ground shadow
# ---------------------------------------------------------------------------
def gen_coffin_closed() -> Image.Image:
    cv = Canvas(32, 16)

    # Hexagonal lid top bounds per x (x=2..28): head at left, wide shoulders at x=8..12, tapered foot at right
    lid_spans = {}
    for x in range(2, 29):
        if x == 2:
            yt, yb = 4, 6
        elif x in (3, 4):
            yt, yb = 3, 7
        elif x in (5, 6):
            yt, yb = 2, 7
        elif 7 <= x <= 14:
            yt, yb = 1, 8
        elif 15 <= x <= 19:
            yt, yb = 1, 7
        elif 20 <= x <= 24:
            yt, yb = 2, 7
        elif 25 <= x <= 27:
            yt, yb = 2, 6
        else:  # x == 28
            yt, yb = 3, 5
        lid_spans[x] = (yt, yb)

    # Ground shadow first (opaque)
    for x, (_, yb) in lid_spans.items():
        wall_b = yb + 5
        cv.shadow_under(x + 1, x + 2, min(15, wall_b + 1))
        if wall_b + 2 <= 15 and 6 <= x <= 26:
            cv.shadow_under(x + 2, x + 2, wall_b + 2, c("asphalt", 0), c("asphalt", 0))

    # 3/4 Front & angled hexagonal vertical side walls (5px deep below lid)
    for x, (yt, yb) in lid_spans.items():
        wall_t = yb + 1
        wall_b = min(14, yb + 5)
        for y in range(wall_t, wall_b + 1):
            if y == wall_b:
                # Base plinth shadow edge
                cv.set(x, y, c("darkwood", 0))
            elif y == wall_b - 1:
                # Stepped walnut plinth molding
                cv.set(x, y, c("darkwood", 3) if x < 25 else c("darkwood", 1))
            elif x <= 8:
                # Head-to-shoulder angled facet (catching warm side light)
                col = c("wood", 3) if (x + y) % 3 != 0 else c("darkwood", 4)
                if x == 2:
                    col = c("darkwood", 1)
                elif y == wall_t:
                    col = c("darkwood", 1)
                cv.set(x, y, col)
            elif x == 9:
                # Prominent vertical shoulder corner ridge
                cv.set(x, y, c("wood", 4) if y > wall_t else c("darkwood", 2))
            elif x <= 26:
                # Main long front facet with recessed panel molding
                if y == wall_t:
                    col = c("darkwood", 0)  # lid overhang shadow
                elif y == wall_t + 2 and 11 <= x <= 25:
                    col = c("darkwood", 1)  # recessed groove
                else:
                    col = c("darkwood", 3) if (x % 5 != 0) else c("darkwood", 2)
                cv.set(x, y, col)
            else:
                # Right foot end facet in deep 3/4 shade
                cv.set(x, y, c("darkwood", 1) if x == 27 else c("darkwood", 0))

    # Top hexagonal lid surface + bevels
    for x, (yt, yb) in lid_spans.items():
        for y in range(yt, yb + 1):
            if y == yt:
                col = c("darkwood", 1) if x < 24 else c("darkwood", 0)
            elif y == yb:
                col = c("darkwood", 2) if x <= 14 else c("darkwood", 1)
            elif y == yt + 1:
                # Sunlit north-west walnut bevel
                col = c("wood", 5) if x <= 14 else c("wood", 4)
            elif x in (2, 3):
                col = c("wood", 4)
            elif x in (27, 28):
                col = c("darkwood", 1)
            else:
                # Walnut woodgrain body
                col = c("darkwood", 4) if (x + y * 2) % 4 != 0 else c("wood", 3)
            cv.set(x, y, col)

    # Raised inner hexagonal lid panel (x=5..25, y=3..6)
    for x in range(5, 26):
        pt = 3 if (x <= 6 or x >= 21) else 2
        pb = 5 if x >= 22 else 6
        for y in range(pt, pb + 1):
            if y == pt:
                cv.set(x, y, c("cedar", 4) if x <= 16 else c("wood", 4))
            elif y == pb:
                cv.set(x, y, c("darkwood", 2))
            else:
                cv.set(x, y, c("wood", 3) if (x + y) % 3 == 0 else c("darkwood", 5))

    # Crisp silver gothic cross filigree on raised lid
    # Subtle 1px dark tuck underneath shaft
    cv.hline(8, 22, 5, c("darkwood", 1))
    # Horizontal shaft (head-to-foot) + crossbar at shoulders (x=11)
    cv.hline(7, 22, 4, c("steel", 5))
    cv.set(7, 4, c("ibushi", 6))
    cv.set(8, 3, c("steel", 4))
    cv.set(22, 4, c("steel", 4))
    cv.vline(11, 2, 6, c("steel", 5))
    cv.set(11, 2, c("ibushi", 7))
    cv.set(11, 4, c("white", 6))  # bright silver intersection glint
    cv.set(10, 4, c("ibushi", 6))
    cv.set(12, 4, c("ibushi", 6))
    cv.set(11, 6, c("steel", 3))

    # Three gleaming brass side handles along front vertical facets
    for hx, hy in [(5, 10), (14, 11), (21, 10)]:
        cv.set(hx, hy, c("yellow", 4))
        cv.set(hx + 1, hy, c("yellow", 2))
        cv.set(hx + 2, hy, c("yellow", 3))
        cv.set(hx, hy + 1, c("yellow", 3))
        cv.set(hx + 1, hy + 1, c("yellow", 4))
        cv.set(hx + 2, hy + 1, c("yellow", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 2. gm-c-coffin-open.png — 32x32 (2x2)
# 3/4 open dark-oak gothic coffin showing deep crimson tufted satin interior
# lining & crooked detached wooden lid leaning beside it
# ---------------------------------------------------------------------------
def gen_coffin_open() -> Image.Image:
    cv = Canvas(32, 32)

    # Upright hexagonal coffin rim profile (y=2..22) + 5px 3/4 front foot-wall (y=23..27)
    rim_spans = {}
    for y in range(2, 23):
        if y == 2:
            xl, xr = 6, 14
        elif y == 3:
            xl, xr = 5, 15
        elif y in (4, 5):
            xl, xr = 4, 16
        elif y in (6, 7):
            xl, xr = 3, 17
        elif 8 <= y <= 10:
            xl, xr = 2, 18
        elif 11 <= y <= 13:
            xl, xr = 3, 17
        elif 14 <= y <= 17:
            xl, xr = 4, 16
        else:  # 18..22
            xl, xr = 5, 15
        rim_spans[y] = (xl, xr)

    # Ground shadow under open coffin & crooked lid
    cv.rect(6, 27, 17, 29, c("ink", 0))
    cv.hline(5, 18, 28, c("ink", 0))
    cv.hline(7, 19, 30, c("asphalt", 0))
    cv.rect(20, 27, 30, 29, c("ink", 0))
    cv.hline(21, 30, 30, c("asphalt", 0))

    # Exterior 3/4 side & front oak walls of coffin box (extending 5px below rim!)
    for y in range(8, 23):
        xl, xr = rim_spans[y]
        for dy in range(1, 6):
            wy = y + dy
            if wy > 27:
                continue
            # Left tapered side wall
            cv.set(xl, wy, c("darkwood", 1) if xl == 2 else c("darkwood", 2))
            cv.set(xl + 1, wy, c("wood", 3) if wy < 26 else c("darkwood", 1))
            # Right tapered side wall
            cv.set(xr, wy, c("darkwood", 0))
            cv.set(xr - 1, wy, c("darkwood", 1))

    # Front foot vertical oak panel (x=5..15, y=22..27)
    for y in range(22, 28):
        for x in range(5, 16):
            if y == 27 or x in (5, 15):
                col = c("darkwood", 0) if (y == 27 or x == 15) else c("darkwood", 1)
            elif y == 26:
                col = c("darkwood", 3)  # base plinth lip
            elif y == 23 and 7 <= x <= 13:
                col = c("darkwood", 1)  # recessed panel top
            elif 7 <= x <= 13 and 24 <= y <= 25:
                col = c("darkwood", 3) if (x + y) % 2 == 0 else c("darkwood", 2)
            else:
                col = c("wood", 2)
            cv.set(x, y, col)

    # Brass bail handles on coffin exterior sides
    for hx, hy in [(1, 10), (2, 16), (9, 24)]:
        if hx == 9:
            # Front foot brass plate
            cv.hline(9, 11, 24, c("yellow", 4))
            cv.hline(9, 11, 25, c("yellow", 2))
        else:
            cv.vline(hx, hy, hy + 2, c("yellow", 3))
            cv.set(hx, hy, c("yellow", 4))

    # Coffin top rim & Deep Crimson Tufted Satin Interior
    tuft_pts = {(8, 12), (12, 12), (6, 15), (10, 15), (14, 15), (8, 18), (12, 18), (10, 20)}
    for y, (xl, xr) in rim_spans.items():
        for x in range(xl, xr + 1):
            # Outer 2px oak rim
            if y == 2:
                cv.set(x, y, c("darkwood", 1))
            elif y == 3:
                cv.set(x, y, c("cedar", 4) if x <= 11 else c("wood", 4))
            elif y == 22:
                cv.set(x, y, c("wood", 4) if x <= 12 else c("wood", 3))
            elif x == xl:
                cv.set(x, y, c("darkwood", 1))
            elif x == xl + 1:
                cv.set(x, y, c("wood", 4) if y <= 14 else c("wood", 3))
            elif x == xr:
                cv.set(x, y, c("darkwood", 0))
            elif x == xr - 1:
                cv.set(x, y, c("wood", 3) if y <= 10 else c("darkwood", 4))
            else:
                # Inside crimson satin chamber!
                if y == 4:
                    # Inner north rim shadow + pleated satin collar
                    cv.set(x, y, c("maple", 0) if x % 2 == 0 else c("maple", 1))
                elif 5 <= y <= 9 and 6 <= x <= 14:
                    # Plump crimson satin head pillow
                    if (x, y) in {(8, 7), (12, 7)}:
                        col = c("maple", 0)  # pillow tuft dimples
                    elif y == 5 or x == 6:
                        col = c("red", 3) if x <= 11 else c("maple", 3)
                    elif y == 9:
                        col = c("maple", 1)  # pillow underside tuck
                    else:
                        col = c("maple", 4) if (x + y) % 3 == 0 else c("red", 2)
                    cv.set(x, y, col)
                elif x == xl + 2:
                    # Gathered satin side pleat + cast shadow from left wall
                    cv.set(x, y, c("maple", 1) if y % 2 == 0 else c("maple", 0))
                elif x == xr - 2:
                    # Lit right inner satin bolster
                    cv.set(x, y, c("red", 2) if y % 2 == 0 else c("maple", 3))
                elif y == 21:
                    cv.set(x, y, c("maple", 1))
                else:
                    # Diamond-tufted crimson satin mattress bed
                    if (x, y) in tuft_pts:
                        col = c("maple", 0)
                    elif ((x - y) % 4 == 0) or ((x + y) % 4 == 0):
                        col = c("maple", 1)
                    elif (x + y) % 2 == 0:
                        col = c("red", 3) if x <= 11 else c("maple", 3)
                    else:
                        col = c("red", 2)
                    cv.set(x, y, col)

    # Crooked detached dark-oak lid leaning beside the coffin (x=16..30, y=4..28)
    # Tilted clockwise: center axis x_c(y) = 21.5 + (y - 4) * 0.18
    for y in range(4, 29):
        t = y - 4  # 0..24
        xc = 21.5 + t * 0.18
        if t == 0:
            hw = 3.0
        elif t <= 5:
            hw = 3.0 + t * 0.65  # widens to shoulder hw ~ 6.2 at y=9
        elif t <= 7:
            hw = 6.2
        elif t <= 22:
            hw = 6.2 - (t - 7) * 0.22  # tapers to foot hw ~ 2.9
        else:
            hw = 2.6 - (t - 22) * 0.6
        lx = int(round(xc - hw))
        rx = int(round(xc + hw))

        # 2px 3/4 wooden slab thickness on left side of leaning lid
        cv.set(lx - 1, y, c("darkwood", 0))
        cv.set(lx, y, c("darkwood", 2) if t > 1 else c("darkwood", 1))

        for x in range(lx + 1, rx + 1):
            if y == 4 or x == rx or y == 28:
                col = c("darkwood", 0) if (x == rx or y == 28) else c("darkwood", 1)
            elif y == 5 or x == lx + 1:
                # Sunlit NW bevel on leaning lid
                col = c("cedar", 4) if y <= 14 else c("wood", 4)
            elif x == rx - 1 or y == 27:
                col = c("darkwood", 2)
            elif lx + 3 <= x <= rx - 2 and 7 <= y <= 25:
                # Raised inner panel on lid
                if x == lx + 3 or y == 7:
                    col = c("wood", 5)
                elif x == rx - 2 or y == 25:
                    col = c("darkwood", 2)
                else:
                    col = c("darkwood", 4) if (x + y) % 3 != 0 else c("wood", 3)
            else:
                col = c("wood", 3) if (x + y) % 2 == 0 else c("darkwood", 4)
            cv.set(x, y, col)

    # Crooked tilted silver gothic cross on the leaning lid!
    for y in range(8, 24):
        cx = int(round(22.0 + (y - 4) * 0.18))
        cv.set(cx + 1, y, c("darkwood", 1))  # crisp tuck shadow
        cv.set(cx, y, c("steel", 5) if y > 9 else c("ibushi", 7))
    # Tilted crossbar around y=11..12
    cv.line(20, 12, 26, 11, c("steel", 5))
    cv.set(23, 11, c("white", 6))
    cv.set(20, 12, c("ibushi", 6))
    cv.set(26, 11, c("steel", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 3. gm-c-cart-wood.png — 32x32 (2x2)
# 3/4 weathered gothic wooden estate supply cart showing angled plank cargo bed
# (top surface clearly visible!), burlap sacks & iron-rimmed spoked wheels in 3/4 depth
# ---------------------------------------------------------------------------
def gen_cart_wood() -> Image.Image:
    cv = Canvas(32, 32)

    # Opaque ground shadow under cart chassis, foreground wheel & rest prop
    cv.rect(5, 26, 26, 29, c("ink", 0))
    cv.hline(4, 27, 28, c("ink", 0))
    cv.hline(6, 28, 30, c("asphalt", 0))

    # 1) Far (north) wheel upper arc peeking above north rail (proving 3/4 depth!)
    for x in range(10, 18):
        dy = 0 if 12 <= x <= 15 else 1
        cv.set(x, 2 + dy, c("kuro", 1))
        cv.set(x, 3 + dy, c("steel", 3) if x <= 14 else c("kuro", 2))
        cv.set(x, 4 + dy, c("wood", 3))
    cv.set(12, 5, c("darkwood", 3))
    cv.set(15, 5, c("darkwood", 3))

    # 2) North (far) side rail (x=3..23, y=4..7)
    cv.hline(3, 23, 4, c("darkwood", 1))
    cv.hline(3, 23, 5, c("wood", 4))
    cv.hline(4, 23, 6, c("darkwood", 3))
    for sx in (4, 9, 14, 19, 23):
        cv.vline(sx, 4, 7, c("darkwood", 2))

    # 3) Wide Angled Plank Cargo Bed TOP SURFACE (x=3..23, y=7..15 — 9px tall top plane!)
    # Slight 3/4 parallelogram shift from north to south so side thickness reads clearly
    for y in range(7, 16):
        shift = (y - 7) // 4  # subtle 3/4 yaw
        xl = 3 - shift
        xr = 23 - shift
        # Left tailboard 3/4 rim
        cv.set(xl, y, c("darkwood", 1))
        cv.set(xl + 1, y, c("wood", 4) if y < 13 else c("wood", 3))
        # Right front-gate 3/4 rim
        cv.set(xr, y, c("darkwood", 1))
        cv.set(xr - 1, y, c("wood", 3))
        # Horizontal weathered floorboards with dark plank seams & nail dots
        for x in range(xl + 2, xr - 1):
            if y in (9, 12):
                col = c("darkwood", 1)  # plank seam!
            elif y == 7:
                col = c("darkwood", 2)  # north rail cast shadow on bed
            else:
                plank_tone = (x + y * 3) % 5
                if plank_tone == 0:
                    col = c("earth", 2)
                elif plank_tone in (1, 2):
                    col = c("wood", 4)
                elif plank_tone == 3:
                    col = c("wood", 3)
                else:
                    col = c("darkwood", 4)
                if x in (6, 20) and y in (8, 11, 14):
                    col = c("kuro", 2)  # iron floorbolt
            cv.set(x, y, col)

    # 4) Two plump burlap grain sacks in the left half of the bed (leaving right half planks clearly visible!)
    # Back-left standing burlap sack (x=4..11, y=4..12)
    sack1 = [
        (6, 4, 9),
        (5, 5, 9),
        (6, 6, 9),  # cinched neck
        (5, 7, 10),
        (4, 8, 11),
        (4, 9, 11),
        (4, 10, 11),
        (5, 11, 10),
        (6, 12, 9),
    ]
    for x0, sy, x1 in sack1:
        for x in range(x0, x1 + 1):
            if sy == 6:
                col = c("red", 2) if x < x1 else c("maple", 1)  # crimson tie cord
            elif x == x0 or sy == 4:
                col = c("cream", 3) if sy <= 8 else c("straw", 3)
            elif x == x1 or sy >= 11:
                col = c("straw", 1) if x < x1 else c("earth", 0)
            else:
                col = c("straw", 4) if (x + sy) % 2 == 0 else c("straw", 3)
            cv.set(x, sy, col)

    # Second plump leaning burlap sack (x=9..16, y=7..14)
    sack2 = [
        (13, 7, 15),
        (12, 8, 15),
        (10, 9, 15),
        (9, 10, 16),
        (9, 11, 16),
        (9, 12, 16),
        (10, 13, 15),
        (11, 14, 14),
    ]
    for x0, sy, x1 in sack2:
        for x in range(x0, x1 + 1):
            if sy == 8 and 12 <= x <= 14:
                col = c("red", 2)  # twine tie
            elif x == x0 or sy == 7:
                col = c("straw", 4) if sy <= 11 else c("straw", 2)
            elif x == x1 or sy >= 13:
                col = c("earth", 0) if x == x1 else c("straw", 1)
            else:
                col = c("cream", 2) if (x + sy) % 3 == 0 else c("straw", 3)
            cv.set(x, sy, col)
    # Shadow cast by sack onto exposed floorboards to its right
    cv.vline(17, 10, 14, c("darkwood", 2))

    # 5) Twin wooden pulling shafts & front rest prop on right (x=22..30, y=11..26)
    # Far shaft (higher/receding)
    cv.line(23, 11, 29, 13, c("wood", 4))
    cv.line(23, 12, 29, 14, c("darkwood", 2))
    # Near shaft (lower/foreground)
    cv.line(22, 16, 30, 18, c("cedar", 4))
    cv.line(22, 17, 30, 19, c("wood", 3))
    cv.line(22, 18, 29, 20, c("darkwood", 1))
    # Crossbar & iron hitch ring
    cv.vline(28, 13, 18, c("wood", 3))
    cv.set(30, 18, c("steel", 4))
    cv.set(30, 19, c("kuro", 2))
    # Wooden support prop leg down to ground
    cv.vline(24, 19, 26, c("wood", 3))
    cv.vline(25, 19, 26, c("darkwood", 1))

    # 6) Near (south) vertical side plank wall & iron brackets (x=1..22, y=15..21)
    cv.hline(1, 22, 15, c("cedar", 4))  # bright sunlit top lip of near wall!
    for y in range(16, 22):
        for x in range(1, 23):
            if y == 21:
                col = c("darkwood", 0)  # heavy undercarriage shadow
            elif x in (1, 22):
                col = c("darkwood", 1) if x == 1 else c("darkwood", 0)
            elif y == 18:
                col = c("darkwood", 1)  # horizontal side plank seam
            else:
                col = c("wood", 3) if (x + y) % 4 != 0 else c("darkwood", 4)
                if y == 20:
                    col = c("darkwood", 2)
            cv.set(x, y, col)
    # Iron corner & stake straps with rivets
    for sx in (2, 8, 15, 21):
        cv.vline(sx, 15, 21, c("kuro", 2))
        cv.set(sx, 16, c("steel", 4))
        cv.set(sx, 19, c("steel", 3))

    # 7) Foreground Iron-Rimmed Spoked Wheel in 3/4 Depth (x=6..18, y=17..29)
    # Elliptical foreshortened wheel + 2px 3D iron tread cylinder on right/SE!
    cx, cy = 11.5, 23.0
    # Dark under-cart backing behind top half of wheel
    cv.rect(7, 21, 17, 25, c("ink", 0))

    # Spokes first (8 crisp wooden spokes inside felloe)
    spoke_targets = [(11, 18), (12, 28), (7, 23), (16, 23), (8, 19), (15, 27), (15, 19), (8, 27)]
    for tx, ty in spoke_targets:
        cv.line(11, 23, tx, ty, c("wood", 4) if tx <= 12 else c("darkwood", 4))

    # 3D tire tread thickness (shifted +1,+1 to right/SE in kuro[0..1]) & iron/wood rim ring
    for y in range(17, 30):
        for x in range(6, 19):
            # Shifted check for 3D cylindrical rim depth on right/bottom
            dx_t = (x - 1.2 - cx) / 5.2
            dy_t = (y - 0.5 - cy) / 5.8
            d_t = dx_t * dx_t + dy_t * dy_t

            dx = (x - cx) / 5.2
            dy = (y - cy) / 5.8
            d = dx * dx + dy * dy

            if 0.72 <= d <= 1.15:
                # Outer iron tire!
                cv.set(x, y, c("steel", 4) if (x + y <= 34) else c("kuro", 2))
            elif 0.46 <= d < 0.72:
                # Inner wooden felloe ring!
                cv.set(x, y, c("wood", 5) if (x + y <= 33) else c("wood", 3))
            elif d > 1.15 and 0.72 <= d_t <= 1.18 and x >= 12:
                # 3D cylindrical iron tread thickness visible in 3/4!
                cv.set(x, y, c("kuro", 0) if y >= 24 else c("kuro", 1))

    # Protruding 3/4 wooden & iron axle hubcap (sticks out slightly left-downward)
    cv.rect(10, 22, 13, 24, c("darkwood", 1))
    cv.rect(10, 22, 12, 24, c("wood", 4))
    cv.rect(10, 23, 11, 24, c("ibushi", 6))  # bright iron axle cap
    cv.set(12, 23, c("steel", 3))

    return cv.im


# ---------------------------------------------------------------------------
# 4. gm-c-hedgerow.png — 64x16 (4x1)
# 3/4 manicured dark-evergreen gothic estate boxwood hedgerow with rich leafy
# top crown, clustered foliage texture & small dark crimson rose buds
# ---------------------------------------------------------------------------
def gen_hedgerow() -> Image.Image:
    cv = Canvas(64, 16)

    # Non-repeating organic scalloped profile across full 64px span
    top_wave = [
        3, 2, 2, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 2, 1,
        1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 2, 2, 1, 1,
        1, 2, 1, 1, 1, 2, 1, 2, 1, 1, 1, 2, 1, 1, 2, 1,
        1, 1, 2, 1, 1, 2, 1, 1, 2, 1, 2, 2, 3, 4,
    ]  # len 62 for x=1..62
    ridge_wave = [
        8, 7, 7, 7, 8, 7, 6, 7, 8, 7, 7, 6, 7, 8, 7, 6,
        7, 8, 7, 7, 6, 7, 8, 7, 6, 7, 7, 8, 7, 6, 7, 8,
        7, 7, 6, 7, 8, 7, 6, 7, 7, 8, 7, 6, 7, 8, 7, 7,
        6, 7, 8, 7, 6, 7, 8, 7, 7, 7, 8, 8, 8, 9,
    ]

    # Opaque ground shadow (y=14..15)
    for x in range(2, 63):
        cv.set(x, 14, c("ink", 0))
        if (x * 7 + 3) % 5 != 0:
            cv.set(x, 15, c("asphalt", 0) if (x % 3 == 0) else c("ink", 0))

    # Base fill of 3/4 crown + vertical front foliage wall
    for i, x in enumerate(range(1, 63)):
        yt = top_wave[i]
        yr = ridge_wave[i]
        yb = 12 if (x in (1, 62)) else 13

        for y in range(yt, yb + 1):
            if y == yt:
                # Material-keyed dark evergreen top contour
                col = c("foliage", 1) if x < 55 else c("foliage", 0)
            elif y == yb:
                # Woody root/undercut shadow at hedge base
                col = c("darkwood", 1) if (x * 5) % 9 == 0 else c("foliage", 0)
            elif x <= 2:
                # Rounded sunlit west end
                col = c("foliage", 3) if y <= yr else c("foliage", 2)
            elif x >= 61:
                # Rounded shaded east end
                col = c("foliage", 0)
            elif y < yr:
                # Sunlit 3/4 top crown base
                col = c("foliage", 3) if (x + y) % 2 == 0 else c("green", 2)
            elif y == yr:
                # Scalloped 3/4 crown-to-front ridge transition
                col = c("foliage", 2) if (x % 2 == 0) else c("green", 1)
            else:
                # Shaded vertical front wall
                if y >= 12:
                    col = c("foliage", 0) if (x + y) % 2 == 0 else c("green", 0)
                else:
                    col = c("foliage", 1) if (x * 3 + y) % 3 != 0 else c("midori", 1)
            cv.set(x, y, col)

    # Stamp overlapping 3x2 / 4x3 evergreen leaf clusters across top crown & front wall
    # Non-periodic prime-stepped cluster coordinates so zero 16px cloning!
    crown_clusters = [
        (3, 3), (7, 2), (11, 4), (15, 2), (19, 3), (22, 5), (26, 2), (30, 4),
        (34, 2), (37, 4), (41, 2), (45, 3), (48, 5), (52, 2), (56, 3), (59, 4),
        (5, 5), (13, 5), (24, 3), (32, 5), (43, 5), (54, 4),
    ]
    for cx, cy in crown_clusters:
        # Sunlit NW leaf crest + mid body + dark SE tuck
        cv.set(cx, cy, c("foliage", 5) if (cx % 3 == 0) else c("foliage", 4))
        cv.set(cx + 1, cy, c("foliage", 4))
        cv.set(cx + 2, cy, c("green", 3))
        cv.set(cx, cy + 1, c("green", 3))
        cv.set(cx + 1, cy + 1, c("foliage", 3))
        cv.set(cx + 2, cy + 1, c("foliage", 2))
        cv.set(cx + 1, cy + 2, c("midori", 1))

    front_clusters = [
        (4, 8), (9, 9), (14, 8), (18, 10), (23, 8), (28, 9), (33, 8),
        (38, 10), (42, 8), (47, 9), (51, 8), (56, 9), (60, 10),
    ]
    for cx, cy in front_clusters:
        cv.set(cx, cy, c("foliage", 3))
        cv.set(cx + 1, cy, c("foliage", 2))
        cv.set(cx + 2, cy, c("green", 1))
        cv.set(cx, cy + 1, c("foliage", 2))
        cv.set(cx + 1, cy + 1, c("foliage", 1))
        cv.set(cx + 2, cy + 1, c("foliage", 0))

    # Small dark crimson gothic rose buds scattered organically across crown & front
    rose_buds = [
        (6, 4), (12, 7), (18, 3), (25, 8), (29, 4),
        (36, 6), (41, 9), (46, 3), (52, 7), (58, 5),
    ]
    for rx, ry in rose_buds:
        cv.set(rx, ry + 1, c("foliage", 0))      # dark calyx cradle
        cv.set(rx + 1, ry + 1, c("maple", 1))    # deep crimson base
        cv.set(rx + 1, ry, c("maple", 3))        # crimson petal cup
        cv.set(rx, ry, c("red", 3) if rx % 2 == 0 else c("maple", 4))  # velvet highlight tip

    return cv.im


# ---------------------------------------------------------------------------
# 5. gm-c-wardrobe.png — 32x48 (2x3)
# 3/4 towering carved mahogany gothic wardrobe with cornice top,
# recessed arched double doors, brass keyhole escutcheons & clawed feet
# ---------------------------------------------------------------------------
def gen_wardrobe() -> Image.Image:
    cv = Canvas(32, 48)

    # Opaque ground shadow (y=44..47)
    cv.rect(4, 44, 29, 46, c("ink", 0))
    cv.hline(5, 30, 47, c("asphalt", 0))
    cv.vline(30, 45, 47, c("asphalt", 0))

    # 1) 3/4 Cornice Top Surface (y=2..11, x=2..29 — deep visible roof + crown!)
    cv.hline(3, 28, 2, c("darkwood", 1))
    cv.rect(3, 3, 28, 9, c("cha", 3))
    # Sunlit outer crown rim on left & front
    cv.hline(3, 27, 3, c("cha", 5))
    cv.vline(3, 3, 9, c("cha", 5))
    cv.vline(28, 3, 9, c("darkwood", 1))
    # Recessed mahogany dust-top deck (x=5..26, y=4..8) proving 3/4 top plane!
    cv.rect(5, 4, 26, 8, c("cha", 2))
    cv.hline(5, 26, 4, c("darkwood", 1))  # inset shadow behind front/back rim
    cv.hline(5, 26, 6, c("brick", 1))     # top plank seam
    for x in range(6, 26):
        if x % 3 == 0:
            cv.set(x, 5, c("cha", 3))
            cv.set(x, 7, c("cha", 3))
    # Front cornice crown rail + carved central gothic pointed pediment (x=12..19, y=6..10)
    cv.hline(2, 29, 9, c("aka", 5))
    cv.hline(2, 29, 10, c("cha", 4))
    cv.set(2, 9, c("cha", 5))
    cv.set(29, 9, c("cha", 2))
    cv.set(29, 10, c("darkwood", 1))
    # Central gothic crest finial
    pediment_rows = [(15, 6, 16), (14, 7, 17), (13, 8, 18), (12, 9, 19)]
    for x0, py, x1 in pediment_rows:
        cv.hline(x0, x1, py, c("cha", 4))
        cv.set(x0, py, c("aka", 5))
        cv.set(x1, py, c("darkwood", 1))
    cv.set(15, 8, c("darkwood", 0))
    cv.set(16, 8, c("cha", 5))

    # Stepped cornice overhang shadow & gothic dentil frieze (y=11..13)
    cv.hline(3, 28, 11, c("darkwood", 0))
    for x in range(3, 29):
        cv.set(x, 12, c("cha", 3) if x % 2 == 0 else c("darkwood", 1))
    cv.hline(3, 28, 13, c("cha", 2))

    # 2) Main Mahogany Cabinet Body & Carved Pilasters (x=3..28, y=14..40)
    cv.rect(3, 14, 28, 40, c("cha", 2))
    # Left sunlit carved pilaster (x=3..5)
    cv.vline(3, 14, 40, c("darkwood", 1))
    cv.vline(4, 14, 40, c("cha", 4))
    cv.vline(5, 14, 40, c("cha", 2))
    for gy in range(16, 39, 4):
        cv.set(4, gy, c("cha", 5))
    # Right shaded carved pilaster (x=26..28)
    cv.vline(26, 14, 40, c("cha", 2))
    cv.vline(27, 14, 40, c("darkwood", 2))
    cv.vline(28, 14, 40, c("darkwood", 0))

    # Double doors frame (x=6..15 left door, x=16..25 right door, y=14..34)
    cv.rect(6, 14, 25, 34, c("cha", 3))
    cv.vline(15, 14, 34, c("darkwood", 0))  # center door seam
    cv.vline(16, 14, 34, c("cha", 4))       # center astragal bead

    # Recessed Gothic Pointed-Arch Panels on both doors!
    for dx0, dx1 in [(7, 13), (18, 24)]:
        mid = (dx0 + dx1) // 2  # 10 and 21
        for y in range(16, 33):
            if y == 16:
                ax0, ax1 = mid, mid
            elif y == 17:
                ax0, ax1 = mid - 1, mid + 1
            elif y == 18:
                ax0, ax1 = mid - 2, mid + 2
            else:
                ax0, ax1 = dx0, dx1
            for x in range(ax0, ax1 + 1):
                if x == ax0 or y <= 18 and x <= mid:
                    col = c("darkwood", 0)  # deep recessed top-left inset shadow
                elif x == ax1 or y == 32:
                    col = c("cha", 4)       # warm recessed right/bottom bevel catchlight
                else:
                    # Rich vertical mahogany grain inside recessed arch
                    col = c("brick", 1) if (x + y // 3) % 2 == 0 else c("cha", 1)
                cv.set(x, y, col)
        # Gothic trefoil cusp ornament in arch apex
        cv.set(mid, 19, c("cha", 3))
        cv.set(mid - 1, 20, c("darkwood", 0))
        cv.set(mid + 1, 20, c("darkwood", 0))

    # Brass keyhole escutcheons & door handles (y=24..28) + side hinges
    for kx in (14, 17):
        cv.vline(kx, 24, 28, c("yellow", 3))
        cv.set(kx, 24, c("yellow", 4))
        cv.set(kx, 25, c("yellow", 5))  # brass knob glint
        cv.set(kx, 27, c("darkwood", 0))  # tiny keyhole slot!
    for hy in (18, 30):
        cv.set(6, hy, c("yellow", 3))
        cv.set(25, hy, c("yellow", 2))

    # 3) Molded Waist Rail & Bottom Linen Drawer (y=35..40)
    cv.hline(4, 27, 35, c("cha", 5))
    cv.hline(4, 27, 36, c("darkwood", 0))
    cv.rect(6, 37, 25, 39, c("cha", 2))
    cv.hline(6, 25, 37, c("darkwood", 1))
    cv.hline(7, 24, 39, c("cha", 3))
    # Twin brass drawer drop-pulls
    for px in (10, 20):
        cv.set(px, 38, c("yellow", 4))
        cv.set(px + 1, 38, c("yellow", 3))
        cv.set(px, 39, c("yellow", 2))

    # 4) Scalloped Gothic Apron & Sculpted Clawed Feet (y=41..46)
    cv.hline(3, 28, 40, c("cha", 4))
    cv.hline(4, 27, 41, c("cha", 2))
    cv.hline(8, 23, 42, c("darkwood", 1))
    cv.rect(14, 42, 17, 43, c("cha", 3))  # central carved apron pendant

    # Left clawed foot (x=3..7, y=41..45) & Right clawed foot (x=24..28, y=41..45)
    for fx in (3, 24):
        lit = fx == 3
        cv.rect(fx, 41, fx + 4, 43, c("cha", 4) if lit else c("cha", 3))
        cv.vline(fx + 4, 41, 44, c("darkwood", 1))
        # Three distinct talons gripping ball!
        cv.set(fx, 44, c("cha", 5) if lit else c("cha", 4))
        cv.set(fx + 1, 44, c("darkwood", 0))
        cv.set(fx + 2, 44, c("cha", 5) if lit else c("cha", 4))
        cv.set(fx + 3, 44, c("darkwood", 0))
        cv.set(fx + 4, 44, c("cha", 3))
        cv.set(fx, 45, c("cha", 3))
        cv.set(fx + 2, 45, c("cha", 4))
        cv.set(fx + 4, 45, c("darkwood", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 6. gm-c-desk.png — 32x32 (2x2)
# 3/4 carved dark-oak gothic study desk with emerald leather writing blotter
# on top surface, open grimoire, white quill inkwell & small candle
# ---------------------------------------------------------------------------
def gen_desk() -> Image.Image:
    cv = Canvas(32, 32)

    # Opaque ground shadow (y=27..30)
    cv.rect(4, 27, 29, 29, c("ink", 0))
    cv.hline(5, 30, 30, c("asphalt", 0))
    cv.vline(30, 28, 30, c("asphalt", 0))

    # 1) Expansive 3/4 Dark-Oak Desktop Surface (x=2..29, y=4..15 — 12px tall top!)
    cv.rect(2, 4, 29, 15, c("wood", 3))
    cv.hline(2, 29, 4, c("darkwood", 1))    # north back edge
    cv.hline(3, 28, 5, c("cedar", 4))       # sunlit north inner bevel
    cv.vline(2, 5, 15, c("wood", 4))        # sunlit west bevel
    cv.vline(29, 5, 15, c("darkwood", 1))   # shaded east edge
    cv.hline(2, 28, 15, c("cedar", 4))      # sunlit front bullnose lip!
    for x in range(3, 29):
        if x % 4 == 0:
            cv.set(x, 14, c("darkwood", 4))

    # 2) Inset Emerald Leather Writing Blotter (x=6..25, y=6..13)
    cv.rect(6, 6, 25, 13, c("green", 1))
    cv.hline(6, 25, 6, c("green", 0))       # inset leather crease
    cv.vline(6, 6, 13, c("green", 0))
    for y in range(7, 13):
        for x in range(7, 25):
            if (x + y) % 5 == 0:
                cv.set(x, y, c("green", 3))
            elif (x + y) % 2 == 0:
                cv.set(x, y, c("green", 2))
    # Gold-tooled corner accents on blotter
    for gx, gy in [(7, 7), (24, 7), (7, 12), (24, 12)]:
        cv.set(gx, gy, c("yellow", 2))

    # 3) Open Grimoire on Blotter (x=9..18, y=7..13) + draping crimson ribbon
    cv.rect(9, 7, 18, 13, c("maple", 1))    # crimson-leather book cover
    cv.set(9, 7, c("yellow", 3))            # brass book corner
    cv.set(18, 7, c("yellow", 3))
    # Left & right parchment pages
    cv.rect(10, 7, 13, 12, c("cream", 5))
    cv.vline(13, 7, 12, c("cream", 2))      # center spine crease
    cv.rect(14, 7, 17, 12, c("cream", 4))
    # Illuminated crimson initial + arcane rune lines on pages
    cv.set(10, 8, c("red", 2))
    cv.set(11, 8, c("red", 3))
    cv.hline(10, 12, 10, c("ink", 2))
    cv.hline(11, 12, 11, c("cream", 1))
    # Pentagram/circle diagram on right page
    cv.box(15, 8, 16, 9, c("red", 2))
    cv.hline(15, 16, 11, c("ink", 2))
    # Page fore-edge thickness + crimson bookmark ribbon draping over desk lip
    cv.hline(10, 17, 12, c("cream", 3))
    cv.vline(13, 12, 15, c("red", 3))
    cv.set(12, 15, c("maple", 2))

    # 4) Inkwell & Sweeping White Feather Quill (x=20..27, y=3..12)
    cv.rect(20, 10, 22, 12, c("kuro", 1))   # dark glass inkpot
    cv.set(20, 10, c("glass", 4))           # glass glint
    cv.set(21, 9, c("yellow", 4))           # brass inkpot collar
    # Diagonal white feather quill arching up-right!
    cv.set(21, 9, c("yellow", 3))           # nib
    quill_pts = [
        (22, 8, c("white", 5)),
        (23, 7, c("white", 6)), (22, 7, c("white", 6)),
        (24, 6, c("white", 6)), (23, 6, c("white", 6)), (25, 6, c("coolwhite", 3)),
        (25, 5, c("white", 6)), (24, 5, c("white", 5)), (26, 5, c("coolwhite", 3)),
        (26, 4, c("white", 6)), (25, 4, c("white", 5)), (27, 4, c("coolwhite", 4)),
        (27, 3, c("white", 6)),
    ]
    for qx, qy, qcol in quill_pts:
        cv.set(qx, qy, qcol)

    # 5) Small Lit Candle in Brass Holder on Left Corner (x=3..6, y=2..10)
    cv.hline(3, 6, 10, c("yellow", 2))
    cv.hline(4, 5, 9, c("yellow", 4))
    cv.set(6, 9, c("yellow", 3))            # ring handle
    cv.rect(4, 6, 5, 8, c("cream", 5))      # wax candle body
    cv.vline(5, 6, 8, c("cream", 3))
    # Warm teardrop flame
    cv.set(4, 4, c("yellow", 5))
    cv.set(5, 4, c("orange", 4))
    cv.set(4, 3, c("yellow", 4))
    cv.set(5, 3, c("orange", 3))
    cv.set(4, 2, c("orange", 4))

    # 6) 3/4 Carved Dark-Oak Pedestal Base & Kneehole Recess (y=16..28, x=3..28)
    cv.hline(2, 29, 16, c("wood", 2))
    cv.hline(3, 28, 17, c("darkwood", 0))   # desktop overhang shadow

    # Deep recessed kneehole modesty back-wall (x=11..20, y=20..26)
    cv.rect(11, 20, 20, 26, c("darkwood", 0))
    cv.rect(12, 21, 19, 25, c("ink", 0))
    # Center kneehole pencil drawer + gothic spandrels (x=11..20, y=18..20)
    cv.rect(11, 18, 20, 19, c("darkwood", 3))
    cv.set(15, 18, c("yellow", 4))          # center brass keyhole
    cv.set(11, 20, c("darkwood", 2))
    cv.set(12, 20, c("darkwood", 2))
    cv.set(19, 20, c("darkwood", 2))
    cv.set(20, 20, c("darkwood", 2))

    # Left & Right carved oak drawer pedestals (x=3..10 and x=21..28, y=18..27)
    for px0, px1, lit in [(3, 10, True), (21, 28, False)]:
        cv.rect(px0, 18, px1, 27, c("darkwood", 3) if lit else c("darkwood", 2))
        cv.vline(px0, 18, 27, c("wood", 3) if lit else c("darkwood", 1))
        cv.vline(px1, 18, 27, c("darkwood", 1) if lit else c("darkwood", 0))
        # Two stacked recessed drawers per pedestal
        for dy0, dy1 in [(19, 21), (23, 25)]:
            cv.box(px0 + 1, dy0, px1 - 1, dy1, c("darkwood", 1))
            cv.hline(px0 + 2, px1 - 2, dy1, c("darkwood", 4) if lit else c("darkwood", 3))
            # Brass pull
            mx = (px0 + px1) // 2
            cv.set(mx, dy0 + 1, c("yellow", 4))
            cv.set(mx + 1, dy0 + 1, c("yellow", 3))
        # Carved bracket feet at bottom corners (y=27..28)
        cv.hline(px0, px1, 27, c("darkwood", 1))
        cv.rect(px0, 27, px0 + 2, 28, c("wood", 3) if lit else c("darkwood", 2))
        cv.rect(px1 - 2, 27, px1, 28, c("darkwood", 2) if lit else c("darkwood", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 7. gm-c-sofa.png — 48x32 (3x2)
# 3/4 tufted crimson-velvet gothic Chesterfield sofa with rolled arms,
# carved mahogany wood frame & 3 plump seat cushions
# ---------------------------------------------------------------------------
def gen_sofa() -> Image.Image:
    cv = Canvas(48, 32)

    # Opaque ground shadow (y=27..30, x=4..45)
    cv.rect(4, 27, 45, 29, c("ink", 0))
    cv.hline(5, 46, 30, c("asphalt", 0))
    cv.vline(46, 28, 30, c("asphalt", 0))

    # 1) Carved Mahogany Serpentine Gothic Crest Rail (x=6..41, y=2..7)
    for x in range(6, 42):
        if 20 <= x <= 27:
            yt = 2 if 22 <= x <= 25 else 3
        elif 10 <= x <= 37:
            yt = 4
        else:
            yt = 5
        cv.set(x, yt, c("darkwood", 1))
        cv.set(x, yt + 1, c("aka", 5) if x <= 32 else c("cha", 4))
        cv.set(x, yt + 2, c("cha", 3))
    # Central carved gothic trefoil medallion at x=23..24, y=3..4
    cv.set(23, 3, c("cha", 5))
    cv.set(24, 3, c("yellow", 3))
    cv.set(23, 4, c("darkwood", 0))
    cv.set(24, 4, c("cha", 4))

    # 2) Plush Diamond-Tufted Crimson-Velvet Backrest (x=7..40, y=6..15)
    tuft_buttons = set()
    for bx in range(10, 39, 6):
        tuft_buttons.add((bx, 9))
        tuft_buttons.add((bx, 13))
    for bx in range(13, 38, 6):
        tuft_buttons.add((bx, 11))

    for y in range(6, 16):
        for x in range(7, 41):
            if y == 6 and (x < 9 or x > 38):
                continue
            if y in (6, 7):
                # Plush rounded top velvet roll catching top-left light!
                col = c("red", 3) if (x + y) % 3 != 0 else c("maple", 4)
                if x > 35:
                    col = c("red", 2)
            elif (x, y) in tuft_buttons:
                col = c("maple", 0)  # deep recessed Chesterfield button!
            elif ((x - 10 + y - 9) % 6 == 0) or ((x - 10 - (y - 9)) % 6 == 0):
                col = c("maple", 1)  # diagonal diamond quilt fold
            elif y == 15:
                col = c("maple", 0)  # deep seat-to-backrest crease
            else:
                col = c("red", 2) if (x + y) % 2 == 0 else c("maple", 3)
                if y <= 10 and x % 3 == 0:
                    col = c("red", 3)
            cv.set(x, y, col)

    # 3) 3 Plump Crimson-Velvet Seat Cushions (x=9..38, y=15..23)
    # Cushion spans: [9..18], [19..28], [29..38]
    for cx0, cx1 in [(9, 18), (19, 28), (29, 38)]:
        for y in range(15, 24):
            for x in range(cx0, cx1 + 1):
                if x in (cx0, cx1):
                    # Crisp cushion seam
                    col = c("maple", 0) if y >= 16 else c("maple", 1)
                elif y == 15:
                    # Shadow tucked under tufted backrest
                    col = c("maple", 1)
                elif 16 <= y <= 18:
                    # 3/4 Top Seat Plane of plump cushion!
                    dist_c = abs(x - (cx0 + cx1) / 2.0)
                    if dist_c <= 2.5 and y in (17, 18):
                        col = c("red", 3)  # plush velvet crown sheen
                    else:
                        col = c("red", 2) if (x + y) % 2 == 0 else c("maple", 2)
                elif y == 19:
                    # Crisp crimson piping welt along front edge of cushion!
                    col = c("maple", 4) if x < cx1 - 1 else c("red", 3)
                elif y in (20, 21):
                    # Plump rounded front bullnose of cushion
                    col = c("red", 2) if y == 20 else c("maple", 2)
                elif y == 22:
                    col = c("maple", 1)
                else:  # y == 23
                    col = c("maple", 0)
                cv.set(x, y, col)

    # 4) Rolled Chesterfield Arms in 3/4 Perspective (Left x=2..9, Right x=38..45, y=9..23)
    for is_left in (True, False):
        ax0, ax1 = (2, 9) if is_left else (38, 45)
        # 3/4 Receding cylindrical velvet arm top roll (y=9..15)
        for y in range(9, 16):
            rx0 = ax0 + (1 if y == 9 else 0)
            rx1 = ax1 - (1 if y == 9 else 0)
            for x in range(rx0, rx1 + 1):
                if y == 9 or x == rx0:
                    col = c("darkwood", 1) if (y == 9 and not is_left) else c("maple", 1)
                    if is_left and x == rx0 and y > 9:
                        col = c("maple", 1)
                elif x == rx1 and not is_left:
                    col = c("maple", 0)
                elif y in (11, 13):
                    col = c("maple", 1) if (x + y) % 3 == 0 else c("red", 2)  # pleated arm folds
                else:
                    col = c("red", 3) if (x - ax0 <= 4) else c("maple", 2)
                cv.set(x, y, col)

        # Front Spiral Scroll Face with Carved Mahogany Show-Wood & Brass Studs (y=15..23)
        for y in range(15, 24):
            for x in range(ax0, ax1 + 1):
                dx = x - (ax0 + 3.5)
                dy = y - 18.5
                d = dx * dx + dy * dy
                if d > 17.5:
                    continue
                if d >= 11.0:
                    # Outer velvet + mahogany trim ring
                    col = c("maple", 0) if (x == ax1 or y >= 22) else c("cha", 3)
                    if (x + y) % 2 == 0 and y < 22:
                        col = c("yellow", 3)  # brass nailhead stud!
                elif d >= 5.0:
                    col = c("cha", 4) if y <= 18 else c("cha", 2)
                else:
                    # Inner spiral velvet button
                    col = c("maple", 0) if d < 1.5 else c("red", 2)
                cv.set(x, y, col)

    # 5) Carved Mahogany Base Apron & Four Claw/Bun Feet (y=24..28)
    cv.hline(4, 43, 24, c("cha", 4))
    for x in range(4, 44):
        cv.set(x, 25, c("yellow", 3) if x % 4 == 0 else c("cha", 2))
    cv.hline(5, 42, 26, c("darkwood", 1))

    for fx in (4, 16, 29, 40):
        cv.rect(fx, 26, fx + 3, 28, c("cha", 3))
        cv.vline(fx, 26, 28, c("cha", 5))
        cv.vline(fx + 3, 26, 28, c("darkwood", 0))
        cv.set(fx + 1, 28, c("darkwood", 0))  # carved claw cleft

    return cv.im


# ---------------------------------------------------------------------------
# 8. gm-c-table-round.png — 16x16 (1x1)
# 3/4 round dark-mahogany gothic parlor tea table with lace doily,
# silver teapot & teacup on top
# ---------------------------------------------------------------------------
def gen_table_round() -> Image.Image:
    cv = Canvas(16, 16)

    # Opaque ground shadow (y=13..15, x=4..13)
    cv.hline(4, 13, 14, c("ink", 0))
    cv.hline(5, 13, 15, c("asphalt", 0))
    cv.set(14, 14, c("asphalt", 0))

    # Turned gothic mahogany central column & 3 splayed tripod legs (y=9..14)
    cv.rect(7, 9, 8, 13, c("cha", 3))
    cv.vline(7, 10, 13, c("cha", 4))
    cv.vline(9, 10, 12, c("darkwood", 0))
    # Left leg
    cv.set(5, 12, c("cha", 4))
    cv.set(4, 13, c("cha", 4))
    cv.set(3, 14, c("cha", 3))
    cv.set(5, 13, c("darkwood", 1))
    # Right leg
    cv.set(10, 12, c("cha", 3))
    cv.set(11, 13, c("cha", 2))
    cv.set(12, 14, c("darkwood", 1))
    # Center-front foot
    cv.set(7, 14, c("cha", 4))
    cv.set(8, 14, c("darkwood", 1))

    # 3/4 Round Mahogany Tabletop (ellipse x=1..14, y=2..8 + front curved apron y=9..10)
    spans = {
        2: (5, 10),
        3: (3, 12),
        4: (2, 13),
        5: (1, 14),
        6: (1, 14),
        7: (2, 13),
        8: (3, 12),
    }
    # 2px 3/4 vertical curved apron thickness under south edge
    for y in (8, 9):
        xl, xr = spans[y - 1]
        for x in range(xl, xr + 1):
            cv.set(x, y + 1, c("darkwood", 0) if (y == 9 or x >= 11) else c("cha", 2))

    # Tabletop surface
    for y, (xl, xr) in spans.items():
        for x in range(xl, xr + 1):
            if y == 2 or x == xr:
                col = c("darkwood", 1) if y == 2 else c("darkwood", 0)
            elif x == xl or y == 3:
                col = c("cha", 5) if x <= 9 else c("cha", 4)
            elif y == 8:
                col = c("cha", 4) if x <= 10 else c("cha", 2)  # front rim bevel
            else:
                col = c("cha", 3) if (x + y) % 2 == 0 else c("brick", 2)
            cv.set(x, y, col)

    # Scalloped White Lace Doily on tabletop (x=4..11, y=4..7)
    doily_pts = [
        (5, 4), (7, 4), (9, 4),
        (4, 5), (5, 5), (6, 5), (7, 5), (8, 5), (9, 5), (10, 5), (11, 5),
        (4, 6), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6), (11, 6),
        (5, 7), (6, 7), (8, 7), (9, 7), (10, 7),
    ]
    for dx, dy in doily_pts:
        is_edge = dy in (4, 7) or dx in (4, 11)
        cv.set(dx, dy, c("coolwhite", 3) if is_edge else c("white", 5))

    # Plump Silver Teapot (x=4..9, y=1..6)
    cv.set(6, 1, c("ibushi", 7))        # silver lid finial
    cv.hline(5, 7, 2, c("steel", 5))    # domed lid
    cv.rect(5, 3, 8, 5, c("steel", 4))  # silver body
    cv.set(6, 3, c("white", 6))         # bright specular highlight
    cv.set(5, 3, c("ibushi", 6))
    cv.set(5, 4, c("steel", 5))
    cv.vline(8, 3, 5, c("steel", 2))    # right shadow
    cv.hline(5, 7, 6, c("kuro", 2))     # base tuck shadow on doily
    cv.set(4, 3, c("steel", 5))         # curved spout
    cv.set(4, 4, c("steel", 4))
    cv.set(9, 3, c("steel", 3))         # C-handle
    cv.set(9, 4, c("steel", 2))

    # Dainty Porcelain Teacup on Saucer (x=10..12, y=5..7)
    cv.hline(10, 12, 7, c("coolwhite", 3))  # saucer
    cv.hline(10, 12, 6, c("white", 5))      # cup body
    cv.set(10, 5, c("white", 6))            # cup rim
    cv.set(11, 5, c("brick", 2))            # warm tea inside cup!
    cv.set(12, 5, c("white", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 9. gm-c-wine-rack.png — 32x32 (2x2)
# 3/4 dark-oak gothic cellar wine rack filled with diamond-cubby
# emerald & amber wine bottles, cork ends & wooden top ledge
# ---------------------------------------------------------------------------
def gen_wine_rack() -> Image.Image:
    cv = Canvas(32, 32)

    # Opaque ground shadow (y=28..30, x=4..30)
    cv.rect(4, 28, 29, 29, c("ink", 0))
    cv.hline(5, 30, 30, c("asphalt", 0))
    cv.vline(30, 28, 30, c("asphalt", 0))

    # 1) 3/4 Dark-Oak Wooden Top Ledge (x=2..29, y=2..9 — 8px deep top surface!)
    cv.hline(2, 29, 2, c("darkwood", 1))
    cv.rect(2, 3, 29, 8, c("wood", 3))
    cv.hline(3, 28, 3, c("cedar", 4))     # sunlit NW top bevel
    cv.vline(2, 3, 8, c("wood", 4))       # sunlit W edge
    cv.vline(29, 3, 9, c("darkwood", 1))  # shaded E edge
    cv.hline(3, 28, 5, c("darkwood", 3))  # oak plank seam across top ledge
    for x in range(4, 28, 4):
        cv.set(x, 4, c("wood", 4))
        cv.set(x + 2, 7, c("darkwood", 4))
    # Overhanging front top ledge molding (y=8..9)
    cv.hline(2, 28, 8, c("cedar", 4))
    cv.hline(2, 29, 9, c("darkwood", 2))

    # Resting horizontal reserve emerald wine bottle on left of top ledge (x=5..14, y=3..6)
    cv.rect(5, 3, 11, 6, c("green", 1))
    cv.hline(6, 10, 3, c("green", 3))
    cv.set(7, 3, c("green", 4))           # glass specular highlight
    cv.rect(7, 4, 9, 5, c("cream", 4))    # vintage parchment label
    cv.set(8, 4, c("red", 2))             # crest on label
    cv.hline(12, 13, 4, c("green", 2))    # bottleneck
    cv.hline(12, 13, 5, c("green", 0))
    cv.set(13, 4, c("red", 3))            # red wax capsule
    cv.set(14, 4, c("cream", 3))          # cork tip
    cv.hline(5, 13, 6, c("darkwood", 1))  # bottle shadow on oak top ledge

    # 2) Heavy Dark-Oak Outer Frame & Deep Cellar Interior (x=3..28, y=10..27)
    cv.rect(3, 10, 28, 26, c("darkwood", 0))
    cv.hline(3, 28, 10, c("darkwood", 0))  # ledge overhang shadow
    # Left & Right oak uprights
    cv.rect(3, 10, 5, 27, c("darkwood", 3))
    cv.vline(3, 10, 27, c("darkwood", 1))
    cv.vline(4, 11, 26, c("wood", 4))
    cv.rect(26, 10, 28, 27, c("darkwood", 2))
    cv.vline(28, 10, 27, c("darkwood", 0))

    # 3) Crisp Diagonal Oak X-Lattice (mod 6 diamond grid inside x=6..25, y=11..25)
    for y in range(11, 26):
        for x in range(6, 26):
            u = x - 6
            v = y - 10
            d1 = (u + v) % 6 == 0
            d2 = (u - v) % 6 == 0
            if d1 and d2:
                cv.set(x, y, c("wood", 4))  # wooden join peg highlight
            elif d1:
                cv.set(x, y, c("wood", 3) if v < 14 else c("darkwood", 4))
            elif d2:
                cv.set(x, y, c("darkwood", 4) if u < 16 else c("darkwood", 3))

    # 4) Emerald & Amber Wine Bottles with Tan Cork Ends nestled inside the Diamond Cubbies!
    # Exact diamond centers on our mod-6 lattice:
    bottles = [
        (9, 13, "emerald"),
        (15, 13, "amber"),
        (21, 13, "emerald"),
        (12, 16, "amber"),
        # (18, 16) intentionally left empty dark cellar cubby for authentic rhythm!
        (9, 19, "amber"),
        (15, 19, "emerald"),
        (21, 19, "amber"),
        (12, 22, "emerald"),
        (18, 22, "emerald"),
    ]
    for cx, cy, kind in bottles:
        if kind == "emerald":
            b_dark = c("green", 1)
            b_mid = c("green", 2)
            b_glint = c("green", 4)
        else:
            b_dark = c("orange", 1)
            b_mid = c("yellow", 1)
            b_glint = c("yellow", 4)

        # Bottle shoulder filling the 3x3 diamond center
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cv.set(cx + dx, cy + dy, b_mid if (dx + dy <= 0) else b_dark)
        cv.set(cx - 1, cy - 1, b_glint)     # crisp NW glass shoulder glint!
        # Protruding round cork end in foreground center!
        cv.set(cx, cy, c("cream", 4))
        cv.set(cx + 1, cy, c("cream", 2))
        cv.set(cx, cy + 1, c("straw", 3))

    # 5) Sturdy Molded Plinth Base & Block Feet (y=26..29)
    cv.hline(3, 28, 26, c("wood", 4))
    cv.hline(3, 28, 27, c("darkwood", 2))
    # Left & right block feet
    cv.rect(3, 27, 7, 29, c("darkwood", 3))
    cv.vline(3, 27, 29, c("darkwood", 1))
    cv.set(4, 28, c("wood", 3))
    cv.rect(24, 27, 28, 29, c("darkwood", 2))
    cv.vline(28, 27, 29, c("darkwood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 10. gm-c-stove.png — 32x32 (2x2)
# 3/4 black-iron (slate/kuro, NO #000000!) Victorian gothic kitchen range with
# copper kettle, simmering stewpot on burners & warm glowing firebox grate
# ---------------------------------------------------------------------------
def gen_stove() -> Image.Image:
    cv = Canvas(32, 32)

    # Opaque ground shadow (y=28..30, x=4..30)
    cv.rect(4, 28, 29, 29, c("ink", 0))
    cv.hline(5, 30, 30, c("asphalt", 0))
    cv.vline(30, 28, 30, c("asphalt", 0))

    # 1) Rear Cast-Iron Flue Stovepipe (x=20..25, y=1..7) & Ornate Splashback (x=3..27, y=5..7)
    for y in range(1, 7):
        cv.set(20, y, c("kuro", 1))
        cv.set(21, y, c("steel", 3) if y != 4 else c("steel", 5))
        cv.set(22, y, c("kuro", 3) if y != 4 else c("kuro", 5))
        cv.set(23, y, c("kuro", 2) if y != 4 else c("kuro", 4))
        cv.set(24, y, c("kuro", 1))
        cv.set(25, y, c("kuro", 0))
    cv.hline(20, 25, 1, c("kuro", 2))

    # Low Victorian splashback rail
    cv.hline(4, 26, 5, c("kuro", 4))
    cv.rect(3, 6, 27, 7, c("kuro", 2))
    for x in range(5, 26, 3):
        cv.set(x, 6, c("kuro", 0))

    # 2) 3/4 Black-Iron Cooktop Surface (x=2..29, y=7..15 — 9px deep slate/kuro top!)
    cv.rect(2, 7, 29, 15, c("kuro", 2))
    cv.hline(2, 29, 7, c("kuro", 1))
    cv.vline(2, 8, 15, c("kuro", 4))       # lit left iron bevel
    cv.vline(29, 8, 15, c("kuro", 0))      # shaded right edge
    for y in range(8, 15):
        for x in range(3, 29):
            if (x + y) % 4 == 0:
                cv.set(x, y, c("kuro", 3))
    # Visible 3rd circular iron burner ring in front-center (x=13..16, y=12..14)
    cv.box(13, 12, 16, 14, c("kuro", 0))
    cv.hline(14, 15, 13, c("kuro", 3))
    # Polished steel/iron front bullnose lip of cooktop (y=15)
    cv.hline(2, 28, 15, c("steel", 4))
    cv.set(29, 15, c("kuro", 2))

    # 3) Simmering Cast-Iron Stewpot on Left Burner (x=4..14, y=2..13)
    # Pot shadow on burner
    cv.hline(5, 13, 13, c("kuro", 0))
    # Round dark-iron pot belly (x=5..13, y=6..12) + side loop handles (x=4, x=14)
    cv.set(4, 8, c("kuro", 3))
    cv.set(4, 9, c("kuro", 1))
    cv.set(14, 8, c("kuro", 2))
    cv.set(14, 9, c("kuro", 0))
    for y in range(7, 13):
        x0 = 6 if y == 12 else 5
        x1 = 12 if y == 12 else 13
        for x in range(x0, x1 + 1):
            if x == x0:
                col = c("kuro", 3)
            elif x in (x0 + 1, x0 + 2):
                col = c("steel", 3) if y <= 10 else c("kuro", 3)
            elif x == x1:
                col = c("kuro", 0)
            else:
                col = c("kuro", 2) if (x + y) % 2 == 0 else c("kuro", 1)
            cv.set(x, y, col)
    # Open pot rim + bubbling golden-crimson stew (x=5..13, y=6..9)
    cv.box(5, 6, 13, 9, c("steel", 4))
    cv.set(5, 6, c("kuro", 2))
    cv.set(13, 6, c("kuro", 1))
    cv.set(13, 9, c("kuro", 1))
    stew_cols = [
        [c("orange", 3), c("yellow", 4), c("orange", 4), c("red", 3), c("orange", 3), c("cream", 5), c("orange", 2)],
        [c("red", 3), c("orange", 4), c("cream", 5), c("orange", 3), c("yellow", 4), c("orange", 3), c("red", 2)],
    ]
    for ry in (7, 8):
        for idx, rx in enumerate(range(6, 13)):
            cv.set(rx, ry, stew_cols[ry - 7][idx])
    # Wooden stirring spoon handle resting out of stewpot!
    cv.set(12, 6, c("wood", 5))
    cv.set(13, 5, c("cedar", 5))
    # Delicate rising steam wisps above stewpot
    for sx, sy in [(7, 4), (8, 3), (10, 4), (10, 2), (11, 3)]:
        cv.set(sx, sy, c("white", 5) if sy <= 3 else c("coolwhite", 3))

    # 4) Gleaming Copper Kettle on Right Burner (x=16..27, y=5..14)
    cv.hline(17, 24, 14, c("kuro", 0))     # kettle base tuck
    # Arched black-iron overhead handle (y=5..7)
    cv.hline(19, 22, 5, c("kuro", 4))
    cv.set(18, 6, c("kuro", 3))
    cv.set(18, 7, c("kuro", 1))
    cv.set(23, 6, c("kuro", 1))
    cv.set(23, 7, c("kuro", 0))
    # Domed copper kettle body (x=17..24, y=8..13)
    for y in range(8, 14):
        kx0 = 18 if y in (8, 13) else 17
        kx1 = 23 if y in (8, 13) else 24
        for x in range(kx0, kx1 + 1):
            if x == kx0:
                col = c("aka", 5) if y <= 11 else c("brick", 3)
            elif x == kx1 or y == 13:
                col = c("brick", 1) if x == kx1 else c("brick", 2)
            elif x in (18, 19) and y in (9, 10):
                col = c("yellow", 5) if (x == 19 and y == 9) else c("orange", 5)  # bright copper specular!
            elif x <= 21:
                col = c("orange", 3) if (x + y) % 2 == 0 else c("aka", 5)
            else:
                col = c("orange", 2) if y <= 10 else c("brick", 3)
            cv.set(x, y, col)
    # Copper lid & brass knob
    cv.hline(19, 22, 8, c("orange", 4))
    cv.set(20, 7, c("yellow", 4))
    cv.set(21, 7, c("orange", 3))
    # Angled copper gooseneck spout + puff of white steam!
    cv.set(24, 10, c("orange", 3))
    cv.set(25, 9, c("orange", 4))
    cv.set(26, 8, c("orange", 5))
    cv.set(25, 10, c("brick", 2))
    cv.set(27, 6, c("white", 6))
    cv.set(27, 7, c("coolwhite", 4))

    # 5) 3/4 Front Cast-Iron Range Body: Glowing Firebox Grate + Gothic Oven Door (y=16..27)
    cv.rect(3, 16, 28, 27, c("kuro", 2))
    cv.hline(3, 28, 16, c("kuro", 0))      # under-lip shadow
    cv.vline(3, 16, 27, c("kuro", 3))
    cv.vline(28, 16, 27, c("kuro", 0))
    # Polished steel towel bar across front (y=17)
    cv.hline(5, 26, 17, c("steel", 5))
    cv.set(4, 17, c("kuro", 4))
    cv.set(27, 17, c("kuro", 3))

    # Left: Warm Glowing Firebox Grate (x=5..14, y=19..25)
    cv.box(5, 19, 14, 25, c("kuro", 0))
    # Blazing fire inside (x=6..13, y=20..24)
    for y in range(20, 25):
        for x in range(6, 14):
            if y == 20:
                col = c("red", 2) if x % 2 == 0 else c("orange", 2)
            elif y == 21:
                col = c("orange", 3) if (x + y) % 2 == 0 else c("red", 3)
            elif y in (22, 23):
                col = c("yellow", 5) if 8 <= x <= 11 else c("orange", 4)
            else:  # y == 24
                col = c("yellow", 4) if 7 <= x <= 12 else c("orange", 3)
            cv.set(x, y, col)
    # Cast-iron vertical firebox grate bars silhouetting against the fire!
    for gx in (7, 9, 11, 13):
        cv.vline(gx, 20, 24, c("kuro", 0) if gx >= 11 else c("kuro", 1))
    # Warm ember light spill onto iron ash-lip below firebox!
    cv.hline(6, 13, 25, c("orange", 2))
    cv.hline(8, 11, 25, c("orange", 3))

    # Right: Victorian Gothic Arched Oven Door (x=16..26, y=19..25)
    cv.box(16, 19, 26, 25, c("kuro", 0))
    cv.rect(17, 20, 25, 24, c("kuro", 1))
    # Raised gothic arch molding inside door
    cv.hline(19, 23, 20, c("kuro", 4))
    cv.vline(18, 21, 23, c("kuro", 4))
    cv.vline(24, 21, 23, c("kuro", 0))
    cv.hline(18, 24, 24, c("kuro", 3))
    # Brass latch & draft rosette
    cv.set(17, 22, c("yellow", 4))
    cv.set(21, 22, c("yellow", 3))
    cv.set(21, 23, c("kuro", 0))

    # 6) Heavy Cast-Iron Base Skirt & Corner Bracket Feet (y=26..29)
    cv.hline(3, 28, 26, c("kuro", 3))
    cv.hline(3, 28, 27, c("kuro", 1))
    # Left & right iron bracket feet
    cv.rect(3, 27, 6, 29, c("kuro", 3))
    cv.vline(3, 27, 29, c("kuro", 4))
    cv.set(6, 29, c("kuro", 0))
    cv.rect(25, 27, 28, 29, c("kuro", 2))
    cv.vline(28, 27, 29, c("kuro", 0))

    return cv.im


SPECS = [
    ("gm-c-coffin-closed.png", (32, 16), gen_coffin_closed),
    ("gm-c-coffin-open.png", (32, 32), gen_coffin_open),
    ("gm-c-cart-wood.png", (32, 32), gen_cart_wood),
    ("gm-c-hedgerow.png", (64, 16), gen_hedgerow),
    ("gm-c-wardrobe.png", (32, 48), gen_wardrobe),
    ("gm-c-desk.png", (32, 32), gen_desk),
    ("gm-c-sofa.png", (48, 32), gen_sofa),
    ("gm-c-table-round.png", (16, 16), gen_table_round),
    ("gm-c-wine-rack.png", (32, 32), gen_wine_rack),
    ("gm-c-stove.png", (32, 32), gen_stove),
]


def verify_png(path: Path, expected_size: tuple[int, int]) -> dict:
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            av += 1
        if a > 0:
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    ok = (w, h) == expected_size and pv == 0 and av == 0 and pb == 0 and opaque > 0
    return {
        "file": path.name,
        "size": f"{w}x{h}",
        "expected": f"{expected_size[0]}x{expected_size[1]}",
        "opaque_px": opaque,
        "palette_violations": pv,
        "alpha_violations": av,
        "pure_black": pb,
        "pass": ok,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    for fname, expected_size, fn in SPECS:
        out_path = OUT_DIR / fname
        im = fn()
        im.save(out_path, format="PNG")
        res = verify_png(out_path, expected_size)
        results.append(res)
        status = "PASS" if res["pass"] else "FAIL"
        print(
            f"[{status}] {res['file']:24s} size={res['size']:6s} "
            f"opaque={res['opaque_px']:4d} pv={res['palette_violations']} "
            f"av={res['alpha_violations']} pure_black={res['pure_black']}"
        )
    failed = [r for r in results if not r["pass"]]
    if failed:
        raise SystemExit(f"Verification failed on {len(failed)} file(s)!")


if __name__ == "__main__":
    main()
