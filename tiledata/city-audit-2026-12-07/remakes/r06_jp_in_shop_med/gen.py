#!/usr/bin/env python3
"""Carbon Medium 1-pass pixel-art generator for r06_jp_in_shop_med (6 objects).

Generates 6 Gold-standard 3/4 top-down jp_city indoor/commercial/medical/school/construction
sprites strictly locked to harness/object-gen-v2/palettes/fable-city.json with binary
alpha (0/255) and zero pure black (#000000 == 0px).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = _load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def rot_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        deg: float,
        c: tuple[int, int, int, int],
    ) -> None:
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        pad = max(rx, ry) + 2
        x0 = max(0, int(math.floor(cx - pad)))
        x1 = min(self.w - 1, int(math.ceil(cx + pad)))
        y0 = max(0, int(math.floor(cy - pad)))
        y1 = min(self.h - 1, int(math.ceil(cy + pad)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                ux = (x - cx) * ca + (y - cy) * sa
                uy = -(x - cx) * sa + (y - cy) * ca
                if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] + 0.5))
                self.hline(xa, xb, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, "PNG")


def draw_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, deg: float = 0.0) -> None:
    c.rot_ellipse(cx, cy, rx, ry, deg, R["pavement"][0])
    c.rot_ellipse(cx + 0.5, cy, max(1.0, rx - 1.2), max(1.0, ry - 0.6), deg, R["asphalt"][0])


# ---------------------------------------------------------------------------
# 1. jp-ogv2-in-fr-soup-bar.png (16x32) — Family restaurant soup bar
# ---------------------------------------------------------------------------
def gen_soup_bar() -> None:
    c = Canvas(16, 32)
    wd = R["cedar"]
    dwd = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]

    # Bottom-right ground shadow
    c.rect(2, 29, 14, 30, R["pavement"][0])
    c.hline(3, 15, 30, R["asphalt"][0])
    c.hline(4, 14, 31, R["pavement"][0])

    # Recessed dark kickplate at base (y=28..29)
    c.rect(1, 28, 12, 29, kr[1])
    c.hline(2, 11, 28, kr[0])
    c.px(13, 27, kr[0])
    c.px(13, 28, kr[1])

    # 3/4 Right side cabinet panel receding up-right (x=12..14, y=13..27)
    c.poly([(12, 16), (14, 13), (14, 26), (12, 28)], dwd[2])
    c.vline(13, 15, 27, wd[1])
    c.vline(14, 13, 26, dwd[0])

    # Front wood cabinet face (x=1..12, y=17..27)
    c.rect(1, 17, 12, 27, dwd[1])
    c.rect(2, 18, 11, 26, wd[3])
    # Warm sunlit top-left cabinet gradient & vertical wood slats
    c.hline(2, 11, 18, wd[5])
    c.hline(2, 11, 19, wd[4])
    for sx in (4, 7, 10):
        c.vline(sx, 19, 26, wd[2])
        c.vline(sx - 1, 19, 25, wd[4])
    # Recessed lower door frame & brushed steel handle
    c.hline(2, 11, 26, wd[1])
    c.hline(5, 8, 20, st[5])
    c.px(9, 20, st[2])
    # Left & bottom wood sel-out
    c.vline(1, 17, 28, dwd[0])
    c.hline(1, 12, 27, dwd[0])

    # 3/4 Stainless steel countertop (top surface y=10..15, front lip y=16..17)
    c.poly([(1, 15), (3, 10), (14, 10), (12, 15)], st[5])
    c.hline(3, 13, 10, st[1])
    c.hline(3, 13, 11, st[6])
    c.hline(2, 12, 15, st[6])
    # Right edge bevel of top deck
    c.line(12, 15, 14, 10, st[2])
    c.line(12, 16, 14, 12, st[1])
    # Front stainless lip
    c.hline(1, 12, 16, st[3])
    c.hline(2, 11, 16, st[4])
    c.hline(1, 12, 17, st[1])
    c.line(1, 15, 3, 10, st[1])

    # Embedded soup warmer pot (left-center of countertop, cx=6, cy=13)
    c.ellipse(6.0, 13.0, 3.7, 2.2, kr[0])
    c.ellipse(6.0, 12.8, 3.3, 1.9, st[2])
    c.ellipse(6.0, 12.9, 2.7, 1.4, og[3])
    # Rich golden corn/minestrone soup surface
    c.hline(4, 8, 13, yl[4])
    c.hline(5, 7, 12, yl[5])
    c.px(7, 13, og[4])
    c.px(5, 13, R["foliage"][4])  # parsley speck
    # Pot collar top highlight
    c.hline(4, 7, 11, st[6])
    c.px(3, 12, st[5])

    # Stainless soup ladle sticking out up-left from pot
    c.line(5, 12, 2, 7, st[1])
    c.line(5, 11, 3, 7, st[6])
    c.px(2, 6, kr[1])
    c.px(3, 6, kr[2])

    # Stacked white ceramic soup cups on right of counter (x=10..13, y=9..14)
    # Bottom cup
    c.rect(10, 12, 12, 14, wh[2])
    c.vline(10, 12, 14, wh[5])
    c.px(11, 14, wh[3])
    # Upper nested cup + rim
    c.rect(10, 10, 12, 12, wh[4])
    c.vline(10, 10, 12, wh[6])
    c.hline(10, 12, 9, wh[6])
    c.px(11, 10, wh[2])  # cup interior hollow
    c.px(13, 11, wh[4])  # tiny cup handle
    c.px(9, 10, wh[0])
    c.px(9, 13, wh[0])

    # Upper glass sneeze guard canopy & chrome posts (y=2..10)
    # Back/side chrome support posts
    c.vline(2, 4, 11, st[2])
    c.vline(13, 3, 10, st[1])
    c.px(2, 5, st[5])
    c.px(13, 4, st[4])

    # Slanted glass canopy roof (y=2..7, x=2..13)
    c.poly([(1, 7), (3, 3), (14, 3), (12, 7)], gl[3])
    # Top chrome mounting bar
    c.hline(3, 14, 2, st[1])
    c.hline(3, 13, 3, st[6])
    # Diagonal bright specular sheen across sneeze guard glass
    c.line(4, 6, 7, 4, gl[6])
    c.line(5, 6, 8, 4, wh[6])
    c.line(9, 6, 11, 4, gl[5])
    # Crisp bottom-front glass lip highlight
    c.hline(1, 12, 7, gl[6])
    c.px(1, 6, gl[2])
    c.px(12, 7, gl[4])
    c.line(12, 7, 14, 3, gl[1])

    c.save(OUT_DIR / "jp-ogv2-in-fr-soup-bar.png")


# ---------------------------------------------------------------------------
# 2. jp-ogv2-in-fr-gyu-pot.png (16x32) — Gyudon shop large beef simmering pot
#    Strict orthographic 3/4 view:
#    - Large circular pot mouth oval >= 6px tall (y=3..8) with beef/onion stew
#    - Parallel rectangular stainless stove top >= 6px (y=12..17) + 1px front
#      edge highlight (y=17) + 1px eave shadow (y=18) + orthographic front burner
#    - Zero receding east/west diagonal side faces
# ---------------------------------------------------------------------------
def gen_gyu_pot() -> None:
    c = Canvas(16, 32)
    st = R["steel"]
    ib = R["ibushi"]
    kr = R["kuro"]
    ch = R["cha"]
    cr = R["cream"]
    wd = R["wood"]
    dwd = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Symmetric orthographic ground contact shadow pads under range legs
    c.hline(1, 4, 30, R["asphalt"][0])
    c.hline(11, 14, 30, R["asphalt"][0])
    c.px(2, 31, R["pavement"][0])
    c.px(13, 31, R["pavement"][0])

    # Open 4-leg commercial stainless range stand (x=1..14, y=25..29)
    # Recessed shorter back legs inside open base (y=25..27)
    c.vline(4, 25, 27, st[1])
    c.px(4, 27, kr[0])
    c.vline(11, 25, 27, st[1])
    c.px(11, 27, kr[0])
    # Front vertical stainless legs (left x=1..2, right x=13..14, y=25..29)
    c.vline(1, 25, 29, st[0])
    c.vline(2, 25, 28, st[4])
    c.vline(3, 25, 28, st[1])
    c.hline(1, 3, 29, kr[1])
    c.vline(12, 25, 28, st[1])
    c.vline(13, 25, 28, st[3])
    c.vline(14, 25, 29, st[0])
    c.hline(12, 14, 29, kr[1])

    # Orthographic Front Burner Box & Control Apron (x=1..14, y=18..24)
    # 1px crisp dark eave shadow right below countertop front edge (y=18)
    c.hline(1, 14, 18, st[0])
    c.hline(2, 13, 18, kr[0])

    # Stainless front housing (y=19..24, strictly vertical left/right edges x=1, 14)
    c.rect(1, 19, 14, 24, st[0])
    c.rect(2, 19, 13, 23, st[3])
    c.vline(2, 19, 23, st[5])
    c.vline(13, 19, 23, st[2])
    c.hline(2, 13, 19, st[4])
    c.hline(2, 13, 24, st[1])

    # Recessed dark commercial burner & gas control bay (x=3..12, y=20..22)
    c.rect(3, 20, 12, 22, kr[1])
    c.hline(3, 12, 23, st[2])
    # Front burner flame sight window in center (x=6..9, y=20..21)
    c.rect(6, 20, 9, 21, kr[0])
    c.px(6, 21, R["glass"][5])
    c.px(7, 21, R["blue"][4])
    c.px(8, 21, R["orange"][4])
    c.px(9, 21, R["glass"][5])
    c.px(7, 20, R["glass"][6])
    # Left heavy gas ignition knob & red flame indicator
    c.px(4, 21, st[6])
    c.px(4, 22, R["red"][4])
    c.px(5, 21, st[2])
    # Right simmer control dial
    c.px(11, 21, st[5])
    c.px(11, 22, kr[3])
    c.px(10, 21, st[2])

    # Parallel Rectangular Stainless Countertop Top Plane (x=1..14, y=12..17 = 6px!)
    c.rect(1, 12, 14, 17, st[1])
    c.hline(2, 13, 13, st[4])
    c.hline(2, 13, 14, st[4])
    c.hline(2, 5, 14, st[5])
    c.hline(2, 13, 15, st[5])
    c.hline(11, 13, 15, st[4])
    c.hline(2, 13, 16, st[5])
    c.hline(2, 6, 16, st[6])
    # 1px crisp bright front-edge highlight line of countertop (y=17)
    c.hline(2, 13, 17, st[6])
    c.px(1, 17, st[2])
    c.px(14, 17, st[2])

    # Cast-iron burner trivet spokes & blue gas flame ring under pot (y=13..14)
    c.px(3, 13, kr[1])
    c.px(12, 13, kr[1])
    c.px(4, 14, kr[0])
    c.px(11, 14, kr[0])
    c.px(6, 14, kr[0])
    c.px(9, 14, kr[0])
    c.px(5, 14, R["glass"][5])
    c.px(7, 14, R["blue"][4])
    c.px(8, 14, R["glass"][6])
    c.px(10, 14, R["blue"][4])

    # Large Cylindrical Gyudon Simmering Pot (x=2..13, y=3..13)
    # Shaded heavy metal cylinder body (y=6..13)
    for y in range(6, 14):
        x0, x1 = (3, 12) if y == 13 else (2, 13)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 13:
                col = ib[0]
            elif x == 3:
                col = ib[3]
            elif x in (4, 5):
                col = ib[6]  # vertical metallic specular band
            elif x in (6, 7):
                col = ib[4]
            elif x in (8, 9):
                col = ib[3]
            elif x == 10:
                col = ib[2]
            else:
                col = ib[1]
            c.px(x, y, col)
    # Subtle rounded bottom highlight above dark bottom edge
    c.hline(5, 8, 12, ib[3])
    c.px(4, 12, ib[5])

    # Sturdy side loop handles (left x=1, right x=14, y=8..10)
    c.px(1, 8, ib[4])
    c.px(1, 9, ib[1])
    c.px(1, 10, ib[0])
    c.px(14, 8, ib[3])
    c.px(14, 9, ib[1])
    c.px(14, 10, ib[0])

    # Large Circular 3/4 Pot Mouth Oval (y=3..8 = 6px tall! >= 5px!)
    # Row y=3 (back rim, width 6: x=5..10)
    c.hline(5, 10, 3, ib[5])
    c.px(5, 3, ib[1])
    c.px(10, 3, ib[1])
    c.hline(6, 8, 3, ib[7])
    # Row y=4 (widening to width 10: x=3..12)
    c.px(3, 4, ib[0])
    c.px(4, 4, ib[6])
    c.hline(5, 10, 4, dwd[1])  # inner upper pot wall & tare broth shadow
    c.px(6, 4, ch[3])
    c.px(8, 4, cr[4])
    c.px(11, 4, ib[4])
    c.px(12, 4, ib[0])
    # Rows y=5..6 (full oval width 12: x=2..13, rich beef & onion stew)
    for y in (5, 6):
        c.px(2, y, ib[0])
        c.px(3, y, ib[6] if y == 5 else ib[5])
        c.hline(4, 11, y, wd[2])
        c.px(12, y, ib[3])
        c.px(13, y, ib[0])
    # Soy-braised beef ribbons & caramelized onions inside oval mouth (y=4..7)
    stew_pixels = [
        (5, 4, ch[3]), (7, 4, wd[3]), (9, 4, ch[2]),
        (4, 5, ch[4]), (5, 5, cr[5]), (6, 5, R["brick"][4]), (7, 5, cr[6]),
        (8, 5, ch[3]), (9, 5, R["straw"][4]), (10, 5, ch[4]), (11, 5, wd[2]),
        (4, 6, R["straw"][4]), (5, 6, ch[3]), (6, 6, cr[4]), (7, 6, ch[4]),
        (8, 6, cr[5]), (9, 6, R["brick"][3]), (10, 6, cr[4]), (11, 6, ch[3]),
        (5, 7, ch[4]), (6, 7, cr[5]), (7, 7, R["brick"][4]), (8, 7, wd[3]),
        (9, 7, cr[4]), (10, 7, ch[3]),
    ]
    for sx, sy, col in stew_pixels:
        c.px(sx, sy, col)
    # Row y=7 (narrowing front stew + inner front rim: width 10, x=3..12)
    c.px(3, 7, ib[1])
    c.px(4, 7, ib[6])
    c.px(11, 7, ib[4])
    c.px(12, 7, ib[0])
    # Row y=8 (front outer oval rim lip: x=4..11, completing 6px oval y=3..8)
    c.px(3, 8, ib[0])
    c.px(4, 8, ib[5])
    c.hline(5, 8, 8, ib[7])
    c.hline(9, 10, 8, ib[5])
    c.px(11, 8, ib[3])
    c.px(12, 8, ib[0])
    # Crisp dark elliptical under-rim contour (y=9) separating mouth rim from belly
    c.px(4, 9, ib[0])
    c.hline(5, 10, 9, ib[1])
    c.px(11, 9, ib[0])

    # Delicate savory steam wisps rising above pot (y=0..1, separated from y=3 rim)
    c.px(5, 1, cw[3])
    c.px(6, 0, cw[4])
    c.px(10, 1, cw[2])
    c.px(9, 0, cw[4])

    c.save(OUT_DIR / "jp-ogv2-in-fr-gyu-pot.png")


# ---------------------------------------------------------------------------
# 3. jp-ogv2-in-hs-ultrasound.png (16x32) — Hospital ultrasound cart
#    Strict orthographic 3/4 view:
#    - Upper monitor housing top surface = 5px parallel rectangle (y=1..5)
#      + 1px bright front-edge line (y=5) + 1px eave shadow (y=6)
#    - Slanted trackball console top surface = 5px parallel rectangle (y=14..18)
#      + 1px bright front-edge line (y=18) + 1px front lip/eave shadow (y=19..20)
#    - Orthographic vertical cart front & caster wheels, zero side faces
# ---------------------------------------------------------------------------
def gen_ultrasound() -> None:
    c = Canvas(16, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    kw = R["kawara"]
    tl = R["teal"]

    # Orthographic ground shadow
    c.hline(3, 12, 30, R["asphalt"][0])
    c.hline(4, 11, 31, R["pavement"][0])

    # Twin medical caster wheels at front-left (x=3..4) & front-right (x=11..12)
    for wx in (3, 11):
        c.rect(wx, 29, wx + 1, 30, kr[1])
        c.px(wx, 29, cw[3])
        c.px(wx + 1, 30, kr[0])

    # Lower Orthographic Medical Cart Body (x=3..12, y=20..28, strictly vertical sides)
    c.rect(3, 20, 12, 28, cw[0])
    # 1px deep under-console eave shadow (y=20)
    c.hline(4, 11, 20, kw[1])
    # Cart front housing (y=21..26)
    c.rect(4, 21, 11, 26, cw[4])
    c.vline(4, 21, 26, wh[5])
    c.vline(11, 21, 26, cw[3])
    # Status LEDs & recessed transducer connector bay
    c.px(5, 21, R["green"][4])
    c.px(6, 21, tl[4])
    c.rect(5, 22, 10, 25, cw[2])
    # Dual transducer port sockets & cooling louver
    c.px(6, 23, kw[1])
    c.px(7, 23, cw[5])
    c.px(9, 23, kw[1])
    c.px(10, 23, cw[5])
    c.hline(5, 10, 25, cw[1])
    # Hospital teal protective base bumper (y=27) & bottom edge (y=28)
    c.hline(3, 12, 27, tl[3])
    c.hline(4, 9, 27, tl[4])
    c.hline(3, 12, 28, cw[0])

    # Protruding Slanted Trackball Console Top Plane (x=1..14, y=14..18 = 5px!)
    c.rect(1, 14, 14, 18, cw[1])
    c.hline(2, 13, 15, cw[4])
    c.hline(2, 13, 16, wh[5])
    c.hline(2, 13, 17, wh[5])
    # Console TGC sliders, soft keys, freeze button & glowing teal trackball
    c.px(3, 15, kw[3])
    c.px(4, 15, kw[3])
    c.px(5, 15, kw[3])
    c.px(7, 15, R["blue"][4])
    c.hline(3, 6, 16, cw[2])
    c.px(4, 17, tl[3])
    c.px(6, 17, cw[3])
    # Ergonomic glowing teal trackball dome (x=8..9, y=16..17)
    c.px(8, 16, tl[5])
    c.px(9, 16, tl[4])
    c.px(8, 17, tl[3])
    c.px(9, 17, cw[2])
    # Docked handheld ultrasound probe resting on right side of console deck
    c.px(12, 15, wh[6])
    c.px(12, 16, tl[4])
    c.px(11, 16, cw[2])
    # 1px crisp bright front-edge line / front ergonomic handle bar (y=18)
    c.hline(2, 13, 18, wh[6])
    c.px(1, 18, cw[2])
    c.px(14, 18, cw[2])
    # 1px console front thickness lip & dark bevel (y=19)
    c.hline(1, 14, 19, cw[1])
    c.hline(2, 13, 19, cw[2])
    c.px(1, 19, cw[0])
    c.px(14, 19, cw[0])

    # Articulated monitor support neck (x=6..9, y=13)
    c.hline(6, 9, 13, kw[1])
    c.px(7, 13, cw[3])
    c.px(8, 13, cw[2])

    # Upper Medical Monitor Housing (x=2..13, y=1..12)
    # Parallel Rectangular Monitor Top Surface (y=1..5 = 5px! >= 4px!)
    c.rect(2, 1, 13, 5, cw[1])
    c.hline(3, 12, 2, cw[3])
    # Top rear cooling vent slots on monitor top plane
    for vx in (5, 7, 9, 11):
        c.px(vx, 2, cw[2])
    c.hline(3, 12, 3, cw[4])
    c.hline(3, 6, 3, cw[5])
    c.hline(3, 12, 4, wh[5])
    # 1px crisp bright front-edge highlight line of monitor top (y=5)
    c.hline(3, 12, 5, wh[6])
    c.px(2, 5, cw[2])
    c.px(13, 5, cw[2])

    # 1px dark eave shadow separating monitor top from front bezel (y=6)
    c.hline(2, 13, 6, cw[0])
    c.hline(3, 12, 6, kw[2])

    # Vertical Orthographic Monitor Front Bezel & Ultrasound Screen (x=2..13, y=7..12)
    c.rect(2, 7, 13, 12, cw[0])
    c.vline(3, 7, 11, cw[5])
    c.vline(12, 7, 11, cw[3])
    c.hline(3, 12, 12, cw[3])
    c.px(11, 12, R["green"][4])  # monitor power LED

    # Dark ultrasound display screen (x=4..11, y=7..11)
    c.rect(4, 7, 11, 11, kr[0])
    # Fan-shaped sector ultrasound acoustic cone (grayscale echoes)
    c.px(7, 7, kw[6])
    c.px(8, 7, kw[5])
    c.hline(6, 9, 8, kw[3])
    c.px(7, 8, kw[5])
    c.hline(5, 10, 9, kw[4])
    c.px(7, 9, wh[5])  # bright fetal/organ echo contour
    c.px(8, 9, kw[6])
    c.hline(5, 10, 10, kw[3])
    c.px(6, 10, kw[5])
    c.px(9, 10, kw[4])
    c.hline(5, 10, 11, kw[2])
    # Tiny teal vitals readout dot at top-right of screen
    c.px(11, 7, tl[4])

    c.save(OUT_DIR / "jp-ogv2-in-hs-ultrasound.png")


# ---------------------------------------------------------------------------
# 4. jp-ogv2-in-sx-xylophone.png (32x32) — Music room concert stand xylophone
# ---------------------------------------------------------------------------
def gen_xylophone() -> None:
    c = Canvas(32, 32)
    kr = R["kuro"]
    wd = R["wood"]
    dwd = R["darkwood"]
    mp = R["maple"]
    bk = R["brick"]
    st = R["steel"]
    cr = R["cream"]
    sw = R["straw"]
    yl = R["yellow"]

    # Ground shadow spanning between left & right wheeled stand legs
    c.rot_ellipse(16.5, 29.0, 13.0, 2.2, 0.0, R["pavement"][0])
    c.rot_ellipse(17.0, 29.2, 10.5, 1.4, 0.0, R["asphalt"][0])

    # 3/4 Concert Stand Legs & Caster Wheels
    # Back-left & back-right casters (higher Y for 3/4 depth)
    for wx, wy in ((7, 26), (27, 26)):
        c.rect(wx, wy, wx + 1, wy + 1, kr[0])
        c.px(wx, wy, kr[3])
    # Front-left & front-right casters (lower Y)
    for wx, wy in ((3, 29), (24, 29)):
        c.rect(wx, wy, wx + 1, wy + 1, kr[0])
        c.px(wx, wy, kr[3])
        c.px(wx, wy - 1, st[4])

    # Left & Right 3/4 A-frame / T-leg assemblies
    # Left stand leg: ground base bar connecting front-left (3,28) to back-left (7,25)
    c.line(3, 28, 7, 25, kr[1])
    c.line(4, 28, 8, 25, kr[0])
    # Left vertical/angled post rising to bass frame
    c.rect(4, 15, 5, 28, kr[1])
    c.vline(4, 15, 27, kr[3])
    c.vline(6, 13, 25, kr[0])

    # Right stand leg: ground base bar connecting front-right (24,28) to back-right (27,25)
    c.line(24, 28, 27, 25, kr[1])
    c.line(25, 28, 28, 25, kr[0])
    # Right vertical/angled post rising to treble frame
    c.rect(25, 15, 26, 28, kr[1])
    c.vline(25, 15, 27, kr[3])
    c.vline(27, 13, 25, kr[0])

    # Lower horizontal stabilizer crossbar connecting left & right legs
    c.hline(5, 25, 24, kr[3])
    c.hline(5, 25, 25, kr[0])

    # Graduated Metallic Resonator Pipes (x=6..24, sweeping arch from long bass on left to short treble on right)
    # 7 visible resonator tubes (2px wide + 1px dark gap)
    pipe_specs = [
        (6, 24),   # bass longest
        (9, 23),
        (12, 22),
        (15, 20),
        (18, 19),
        (21, 18),
        (23, 17),  # treble shortest
    ]
    for px0, y_bot in pipe_specs:
        for y in range(14, y_bot + 1):
            c.px(px0, y, sw[4] if y < y_bot else sw[1])
            c.px(px0 + 1, y, sw[2] if y < y_bot else dwd[0])
        # Pipe bottom rounded cap & dark shadow separator
        c.px(px0, y_bot, sw[2])
        c.px(px0 + 1, y_bot, dwd[0])
        if px0 + 2 <= 24:
            c.vline(px0 + 2, 14, min(y_bot, 23), kr[0])

    # 3/4 Trapezoidal Wooden Xylophone Frame (wider on left bass end, tapering toward right treble end!)
    # Top-plane keybed dark felt/interior cavity:
    # Bass left: y=5..14 (9px deep), Treble right: y=7..13 (6px deep)
    frame_pts = [(2, 14), (5, 5), (29, 7), (27, 13)]
    c.poly(frame_pts, dwd[0])
    inner_pts = [(3, 13), (6, 6), (28, 8), (26, 12)]
    c.poly(inner_pts, dwd[1])

    # Back wooden rail (top edge of 3/4 trapezoid)
    c.line(5, 5, 29, 7, dwd[0])
    c.line(5, 6, 28, 8, wd[5])

    # Rosewood Tone Bars (reddish rosewood: maple + brick ramps)
    # 8 natural bars across lower/front row + grouped accidental bars on upper/back row
    bar_xs = [5, 8, 11, 14, 17, 20, 23, 25]
    accidental_slots = {0, 1, 3, 4, 5, 7}  # 2-3 grouping like xylophone sharps/flats
    for idx, bx in enumerate(bar_xs):
        t = idx / 7.0
        # Top & bottom Y taper smoothly from left (bass) to right (treble)
        y_back = int(round(6 + t * 2.0))
        y_mid = int(round(9 + t * 1.2))
        y_front = int(round(13 - t * 0.8))

        # Back accidental bar (raised slightly with bright rosewood top)
        if idx in accidental_slots:
            for y in range(y_back, y_mid + 1):
                c.px(bx + 1, y, mp[5] if y == y_back else bk[4])
                c.px(bx + 2, y, mp[3] if y < y_mid else mp[1])
            c.px(bx + 1, y_back + 1, st[5])  # silver cord pin

        # Front natural rosewood bar
        for y in range(y_mid, y_front + 1):
            c.px(bx, y, bk[5] if y == y_mid else mp[4])
            c.px(bx + 1, y, mp[3] if y < y_front else mp[1])
        # Front bar 1px thickness lip & cord pin
        c.px(bx, y_mid + 1, st[5])
        c.px(bx - 1, y_mid + 1, dwd[0])

    # Left Wooden End-Cheek (bass side x=1..4, y=6..16)
    c.poly([(1, 14), (4, 5), (5, 5), (3, 15), (1, 15)], wd[4])
    c.line(1, 14, 4, 5, dwd[0])
    c.line(2, 14, 4, 6, wd[6])

    # Right Wooden End-Cheek (treble side x=27..30, y=7..15, 3/4 side depth)
    c.poly([(27, 13), (29, 7), (30, 8), (28, 15), (27, 15)], wd[2])
    c.line(29, 8, 28, 15, dwd[0])

    # Front Wooden Rail with warm bevel & 3D thickness (y=13..16)
    c.line(2, 14, 27, 13, wd[6])
    c.line(2, 15, 27, 14, wd[4])
    c.line(2, 16, 27, 15, dwd[0])
    c.px(1, 15, dwd[0])

    # Two Xylophone Mallets resting diagonally on the upper-right bars
    # Mallet 1
    c.line(15, 11, 21, 4, cr[5])
    c.ellipse(14.5, 11.2, 1.3, 1.1, yl[4])
    c.px(14, 11, yl[5])
    # Mallet 2
    c.line(18, 11, 24, 4, cr[6])
    c.ellipse(17.5, 11.2, 1.3, 1.1, R["orange"][4])
    c.px(17, 11, yl[5])

    c.save(OUT_DIR / "jp-ogv2-in-sx-xylophone.png")


# ---------------------------------------------------------------------------
# 5. jp-ogv2-in-wh-shop-window.png (32x32) — Dark shopfront display window
# ---------------------------------------------------------------------------
def gen_shop_window() -> None:
    c = Canvas(32, 32)
    dwd = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    nv = R["navy"]
    gl = R["glass"]
    kw = R["kawara"]
    wh = R["white"]
    ak = R["aka"]

    # Bottom-right ground shadow
    c.rect(3, 29, 30, 30, R["pavement"][0])
    c.hline(4, 31, 30, R["asphalt"][0])
    c.hline(5, 29, 31, R["pavement"][0])

    # 3/4 Top Roof / Cornice Ledge of Shop Display Box (y=2..8, ~25% top plane!)
    # Top horizontal walnut/bronze slab receding up-right: front (1,7)..(27,7), back (4,2)..(30,2)
    c.poly([(1, 7), (4, 2), (30, 2), (27, 7)], dwd[4])
    c.hline(4, 30, 2, dwd[0])
    c.hline(4, 29, 3, wd[4])
    c.hline(3, 28, 5, dwd[5])
    c.hline(2, 27, 6, cd[4])  # sunlit front-top cornice edge
    c.line(1, 7, 4, 2, dwd[0])
    c.line(27, 7, 30, 2, dwd[1])

    # Front Cornice Fascia & Bronze Trim Molding (y=7..9, x=1..27)
    c.rect(1, 7, 27, 9, dwd[2])
    c.hline(2, 26, 7, wd[5])
    c.hline(2, 26, 8, sw[3])  # warm antique bronze trim line
    c.hline(1, 27, 9, dwd[0])

    # 3/4 Right Side Return Pillar & Side Glass Wall (x=27..30, y=3..29)
    c.poly([(27, 7), (30, 2), (30, 26), (27, 29)], dwd[1])
    # Narrow side return glass strip on right face
    c.poly([(28, 9), (29, 7), (29, 22), (28, 24)], nv[0])
    c.vline(28, 10, 16, gl[2])
    c.vline(30, 2, 26, dwd[0])
    c.line(27, 29, 30, 26, dwd[0])

    # Front Left & Right Vertical Dark-Wood / Bronze Pilasters (y=8..29)
    c.rect(1, 7, 2, 29, dwd[2])
    c.vline(1, 7, 29, dwd[0])
    c.vline(2, 8, 28, wd[3])
    c.rect(26, 7, 27, 29, dwd[1])
    c.vline(26, 8, 28, wd[2])

    # Lower Wainscot / Kickplate Base Panel (y=25..29, x=1..27)
    c.rect(1, 25, 27, 29, dwd[1])
    c.hline(2, 26, 25, sw[3])  # bronze window sill trim
    c.rect(3, 26, 13, 28, dwd[3])
    c.hline(3, 13, 26, wd[3])
    c.rect(15, 26, 25, 28, dwd[3])
    c.hline(15, 25, 26, wd[3])
    c.hline(1, 27, 29, dwd[0])

    # Dark Navy Show-Window Glass Interior (x=3..25, y=10..24)
    c.rect(3, 10, 25, 24, nv[0])
    # Subtle interior 3/4 display stage floor inside vitrine (y=21..24)
    c.poly([(3, 24), (6, 21), (25, 21), (25, 24)], nv[1])
    c.hline(6, 25, 21, kw[2])
    # Top recessed spotlight glow hints inside window ceiling
    c.hline(7, 10, 10, nv[2])
    c.hline(17, 21, 10, nv[2])

    # Interior Silhouette 1 (Left pane): Tailored Boutique Mannequin on Stand (x=6..11, y=11..23)
    # Stand base & pole
    c.hline(7, 10, 23, kw[2])
    c.vline(8, 19, 23, kw[2])
    c.vline(9, 19, 22, kw[1])
    # Mannequin torso / coat silhouette behind dark glass
    c.rect(7, 13, 10, 18, nv[2])
    c.vline(7, 13, 18, kw[3])
    c.vline(8, 14, 18, kw[4])
    c.px(8, 11, kw[3])  # neck/head knob
    c.px(9, 11, nv[2])
    c.px(6, 14, kw[3])  # left shoulder
    c.px(11, 14, nv[2])  # right shoulder
    # Muted crimson scarf/lapel accent inside glass
    c.px(8, 13, ak[3])
    c.px(9, 14, ak[2])

    # Interior Silhouette 2 (Right pane): Stepped Display Pedestals & Merchandise (x=16..23, y=15..23)
    # Tall back display cube
    c.rect(17, 17, 20, 22, nv[2])
    c.hline(17, 20, 17, kw[3])
    c.vline(17, 17, 22, kw[3])
    # Featured leather handbag / display box on cube
    c.rect(18, 15, 20, 16, R["cha"][3])
    c.px(18, 15, R["cha"][5])
    c.px(19, 14, sw[3])  # bag handle arch
    # Smaller front-right display block
    c.rect(21, 19, 23, 23, kw[2])
    c.hline(21, 23, 19, kw[4])
    c.px(22, 18, sw[4])  # small perfume/jewelry display item

    # Slender Center Bronze Mullion Dividing Glass (x=14, y=10..24)
    c.vline(14, 10, 24, dwd[1])
    c.vline(13, 10, 24, nv[0])
    c.px(14, 11, sw[2])
    c.px(14, 23, sw[2])

    # Crisp Diagonal Specular Glass Reflections Overlaid Across Both Panes
    # Left pane broad + thin diagonal sheen streaks
    for k in range(11):
        gx, gy = 4 + k, 21 - k
        if gx != 14 and 3 <= gx <= 25 and 10 <= gy <= 24:
            c.px(gx, gy, gl[5])
        if gx + 1 != 14 and 3 <= gx + 1 <= 25 and 10 <= gy <= 24:
            c.px(gx + 1, gy, gl[6] if 2 <= k <= 8 else gl[4])
    for k in range(7):
        gx, gy = 4 + k, 17 - k
        if gx != 14 and 3 <= gx <= 25 and 10 <= gy <= 24:
            c.px(gx, gy, wh[6] if 2 <= k <= 5 else gl[5])

    # Right pane secondary diagonal glass reflection
    for k in range(10):
        gx, gy = 16 + k, 23 - k
        if 15 <= gx <= 25 and 10 <= gy <= 24:
            c.px(gx, gy, gl[5] if k % 2 == 0 else gl[6])
    for k in range(6):
        gx, gy = 16 + k, 19 - k
        if 15 <= gx <= 25 and 10 <= gy <= 24:
            c.px(gx, gy, wh[6] if 1 <= k <= 4 else gl[4])

    # Inner glass frame shadow & sill catchlight
    c.hline(3, 13, 24, gl[3])
    c.hline(15, 25, 24, gl[3])

    c.save(OUT_DIR / "jp-ogv2-in-wh-shop-window.png")


# ---------------------------------------------------------------------------
# 6. jp-ogv2-in-cs-scaffold.png (16x32) — Construction steel pipe frame scaffold
#    Strict orthographic 3/4 view:
#    - Top perforated steel work plank (アンチ / 踏板) = 6px parallel rectangle
#      (y=2..7, >= 5px!) + 1px crisp front-edge line (y=7) + 1px front skirt (y=8)
#      + 1px dark under-plank eave shadow (y=9)
#    - Orthographic vertical galvanized steel H-frame posts + crisp X-brace below
#    - Zero diagonal/isometric side skew or uncapped vertical top posts
# ---------------------------------------------------------------------------
def gen_scaffold() -> None:
    c = Canvas(16, 32)
    st = R["steel"]
    kw = R["kawara"]
    yl = R["yellow"]
    og = R["orange"]

    # Separate ground contact shadow pads beneath left & right H-frame base jacks
    c.hline(1, 4, 30, R["asphalt"][0])
    c.hline(11, 14, 30, R["asphalt"][0])
    c.px(2, 31, R["pavement"][0])
    c.px(13, 31, R["pavement"][0])

    # Recessed back H-frame steel posts visible inside bay (orthographic depth, y=10..24)
    c.vline(3, 10, 24, kw[2])
    c.vline(12, 10, 24, kw[1])
    # Recessed back base jack plates at y=24..25
    c.hline(3, 4, 24, kw[2])
    c.hline(11, 12, 24, kw[1])
    c.hline(3, 4, 25, kw[0])
    c.hline(11, 12, 25, kw[0])

    # Front H-Frame Galvanized Vertical Pipe Posts: Left (x=1..2) & Right (x=13..14), y=10..29
    # Left front post
    c.vline(1, 10, 28, st[0])
    c.vline(2, 10, 28, st[5])
    # Right front post
    c.vline(13, 10, 28, st[4])
    c.vline(14, 10, 28, st[0])

    # Safety orange coupler collars under plank & mid-height H-frame lock pins
    c.px(2, 10, og[4])
    c.px(13, 10, og[4])
    c.px(2, 18, og[3])
    c.px(13, 18, og[3])

    # Threaded yellow leveling screw jacks & steel base footplates (y=27..29)
    c.px(2, 27, yl[4])
    c.px(2, 28, yl[2])
    c.px(13, 27, yl[4])
    c.px(13, 28, yl[2])
    c.hline(1, 3, 29, st[3])
    c.px(1, 29, st[0])
    c.hline(12, 14, 29, st[3])
    c.px(14, 29, st[0])

    # Crisp Galvanized Front X-Brace (교차가새, x=3..12, y=11..26)
    # Shadow pass first for crisp bar separation
    c.line(3, 12, 12, 27, st[1])
    c.line(12, 12, 3, 27, st[1])
    # Lit galvanized steel diagonal bars
    c.line(3, 11, 12, 26, st[5])
    c.line(12, 11, 3, 26, st[6])
    # Central X-brace gravity-lock pivot bolt
    c.px(7, 18, yl[5])
    c.px(8, 19, st[0])

    # Top Perforated Steel Work Plank (アンチ / 踏板)
    # Parallel horizontal rectangle top surface: x=1..14, y=2..7 (6px tall! >= 5px!)
    c.rect(1, 2, 14, 7, st[1])
    c.hline(2, 13, 3, st[5])
    c.hline(2, 13, 4, st[4])
    c.hline(2, 13, 5, st[5])
    c.hline(2, 6, 5, st[6])
    c.hline(2, 13, 6, st[4])

    # Staggered anti-slip perforated punch holes on steel plank top (y=4 and y=6)
    for hx in (4, 7, 10):
        c.px(hx, 4, st[1])
        c.px(hx + 1, 4, st[6])
    for hx in (5, 8, 11):
        c.px(hx, 6, st[1])
        c.px(hx + 1, 6, st[6])

    # Safety yellow plank end-clamp hooks at back (y=2) & front corners (y=7)
    c.px(2, 2, yl[3])
    c.px(13, 2, yl[3])

    # 1px crisp bright front-edge highlight line of work plank (y=7)
    c.hline(2, 13, 7, st[6])
    c.px(1, 7, st[2])
    c.px(14, 7, st[2])
    c.px(2, 7, yl[4])
    c.px(13, 7, yl[4])

    # 1px steel plank front lip / horizontal H-frame top ledger (y=8)
    c.hline(1, 14, 8, st[2])
    c.px(1, 8, st[0])
    c.px(14, 8, st[0])
    c.px(2, 8, yl[3])
    c.px(13, 8, yl[3])

    # 1px dark under-plank eave shadow separating plank from H-frame & X-brace (y=9)
    c.hline(1, 14, 9, st[0])

    c.save(OUT_DIR / "jp-ogv2-in-cs-scaffold.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gen_soup_bar()
    gen_gyu_pot()
    gen_ultrasound()
    gen_xylophone()
    gen_shop_window()
    gen_scaffold()
    print(f"Generated 6 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
