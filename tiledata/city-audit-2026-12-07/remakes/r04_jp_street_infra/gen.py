#!/usr/bin/env python3
"""Carbon Medium 1-pass pixel-art generator for r04_jp_street_infra (7 objects).

Generates 7 Japanese street infrastructure & safety 3/4 top-down sprites strictly
locked to harness/object-gen-v2/palettes/fable-city.json with binary alpha (0/255)
and zero pure black (#000000 == 0px).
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
SH_OUT = R["pavement"][0]
SH_IN = R["asphalt"][0]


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


# ---------------------------------------------------------------------------
# 1. jp-ogv2-st-guard-mid (1x1 -> 16x16): Japanese white pipe guardrail
# ---------------------------------------------------------------------------
def gen_guard_mid() -> Canvas:
    c = Canvas(16, 16)
    w = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ora = R["orange"]
    red = R["red"]

    # Ground contact shadow at bottom (y=14..15)
    c.hline(1, 15, 14, SH_OUT)
    c.hline(2, 6, 15, SH_OUT)
    c.hline(10, 15, 15, SH_OUT)
    c.hline(3, 5, 15, SH_IN)
    c.hline(11, 13, 15, SH_IN)

    # Lower post legs anchoring into pavement (x=2..5 and x=10..13, y=14)
    for px0 in (2, 10):
        c.px(px0, 14, st[1])
        c.px(px0 + 1, 14, cw[4])
        c.px(px0 + 2, 14, cw[2])
        c.px(px0 + 3, 14, st[1])

    # Vertical steel posts visible through gap row (y=7, x=2..5 and x=10..13)
    for px0 in (2, 10):
        c.px(px0, 7, st[1])
        c.px(px0 + 1, 7, cw[3])
        c.px(px0 + 2, 7, cw[1])
        c.px(px0 + 3, 7, st[1])

    # Lower horizontal beam in strict 3/4 orthographic (y=8..13):
    # 3px parallel top surface (y=9..10 top plane + y=11 1px front edge) + eave shadow
    c.hline(0, 15, 8, st[1])      # 1px dark back outline
    for px0 in (2, 10):
        c.px(px0 + 1, 8, cw[2])   # Post-to-lower-rail rear junction
        c.px(px0 + 2, 8, cw[1])
    c.hline(0, 15, 9, cw[3])      # Top plane row 1 (back)
    c.hline(0, 15, 10, cw[4])     # Top plane row 2 (mid)
    for px0 in (2, 10):
        c.px(px0, 9, cw[2])
        c.px(px0 + 3, 9, cw[2])
        c.px(px0 + 1, 10, w[4])
        c.px(px0 + 2, 10, w[4])
    c.hline(0, 15, 11, w[6])      # 1px crisp bright front-top edge highlight
    c.hline(0, 15, 12, cw[1])     # 1px shaded front face / eave shadow
    c.hline(0, 15, 13, st[1])     # 1px dark underside shadow outline

    # Upper horizontal pipe beam & flush 3/4 post sleeve caps (y=0..6):
    # 3px parallel top plane (y=1..3) + 1px front edge (y=4) + front/eave shadow (y=5..6)
    c.hline(0, 15, 0, st[1])      # 1px dark back outline
    c.hline(0, 15, 1, cw[3])      # Top plane row 1 (back)
    c.hline(0, 15, 2, cw[4])      # Top plane row 2 (mid)
    c.hline(0, 15, 3, w[4])       # Top plane row 3 (front-mid)
    # Flush 3/4 post cap sleeve joints integrated across the full 4px top surface
    for px0 in (2, 10):
        for ty in (1, 2, 3):
            c.px(px0, ty, cw[2])
            c.px(px0 + 3, ty, cw[2])
        c.px(px0 + 1, 1, cw[4])
        c.px(px0 + 2, 1, cw[4])
        c.px(px0 + 1, 2, w[4])
        c.px(px0 + 2, 2, w[4])
        c.px(px0 + 1, 3, w[5])
        c.px(px0 + 2, 3, w[4])
    c.hline(0, 15, 4, w[6])       # 1px crisp bright front-top edge highlight
    c.hline(0, 15, 5, cw[1])      # 1px shaded front face / eave shadow
    # Roadside orange/red reflector badges on front face over the two posts
    for px0 in (2, 10):
        c.px(px0 + 1, 5, ora[4])
        c.px(px0 + 2, 5, red[3])
    c.hline(0, 15, 6, st[1])      # 1px dark underside shadow outline

    return c


# ---------------------------------------------------------------------------
# 2. jp-ogv2-st-net-g (1x2 -> 16x32): Green chain-link fence on concrete curb
# ---------------------------------------------------------------------------
def gen_net_g() -> Canvas:
    c = Canvas(16, 32)
    gr = R["green"]
    md = R["midori"]
    co = R["concrete"]
    st = R["steel"]

    # Opaque ground contact shadow (y=30..31)
    c.hline(1, 15, 30, SH_OUT)
    c.hline(2, 14, 30, SH_IN)
    c.hline(2, 15, 31, SH_OUT)

    # Strict 3/4 Orthographic Concrete Foundation Curb Block (y=19..29, x=0..15):
    # 4px parallel rectangular top plane (y=20..23) + 1px front edge (y=24) + 1px eave shadow (y=25)
    c.hline(0, 15, 19, co[0])     # 1px dark back outline
    c.hline(0, 15, 20, co[4])     # Concrete top plane row 1 (back)
    c.hline(0, 15, 21, co[5])     # Concrete top plane row 2
    c.hline(0, 15, 22, co[5])     # Concrete top plane row 3
    c.hline(0, 15, 23, co[5])     # Concrete top plane row 4 (in front of posts)
    c.hline(0, 15, 24, co[6])     # 1px crisp bright front-top edge line
    c.hline(0, 15, 25, co[1])     # 1px crisp dark eave / chamfer shadow
    c.hline(0, 15, 26, co[3])     # Vertical front concrete face upper
    c.hline(0, 15, 27, co[2])     # Vertical front concrete face mid
    c.hline(0, 15, 28, co[1])     # Vertical front concrete face lower
    c.hline(0, 15, 29, co[0])     # 1px dark bottom outline
    # Subtle block mortar seam at x=8 and aggregate texture
    c.vline(8, 20, 23, co[4])
    c.px(8, 24, co[5])
    c.vline(8, 25, 28, co[1])
    c.px(8, 28, co[0])
    c.px(4, 27, co[3])
    c.px(11, 26, co[2])
    c.px(14, 27, co[1])

    # Woven diamond chain-link wire mesh (y=8..18, x=0..15)
    for y in range(8, 19):
        for x in range(0, 16):
            if (x + y) % 2 == 0:
                if y == 8:
                    c.px(x, y, gr[1])     # Cast shadow under top frame rail
                elif (x - y) % 4 == 0:
                    c.px(x, y, gr[4] if y < 14 else md[5])
                else:
                    c.px(x, y, md[3] if y < 15 else gr[2])
    # Bottom tension wire just above concrete curb back edge
    for x in range(4, 12):
        c.px(x, 19, gr[2] if x % 2 == 0 else co[0])

    # Left & Right vertical tubular steel posts (x=1..3 and x=12..14, y=7..22)
    # Planted squarely in the middle of the 5px concrete top plane!
    for px0 in (1, 12):
        for y in range(7, 22):
            c.px(px0, y, gr[4] if y < 15 else gr[3])
            c.px(px0 + 1, y, gr[2])
            c.px(px0 + 2, y, gr[0])
        # Pipe shadow right under top header rail
        c.px(px0, 7, gr[2])
        c.px(px0 + 1, 7, gr[1])
        # Steel anchor flange embedded at y=22 on the concrete top slab
        c.px(px0, 22, st[5])
        c.px(px0 + 1, 22, st[3])
        c.px(px0 + 2, 22, st[1])
        c.px(px0 + 1, 23, co[4])
        c.px(px0 + 2, 23, co[3])

    # Top horizontal green steel header frame & flush post caps (y=1..7, x=0..15):
    # 3px parallel top plane (y=2..4) + 1px front edge (y=5) + front/eave shadow (y=6..7)
    c.hline(0, 15, 1, gr[0])      # 1px dark back outline
    c.hline(0, 15, 2, gr[3])      # Top plane row 1 (back)
    c.hline(0, 15, 3, gr[4])      # Top plane row 2 (mid)
    c.hline(0, 15, 4, gr[4])      # Top plane row 3 (front-mid)
    # Flush corner post cap joints at x=1..3 and x=12..14
    for px0 in (1, 12):
        c.hline(px0, px0 + 2, 2, gr[4])
    for sx in (4, 11):
        c.vline(sx, 2, 4, gr[3])
    c.hline(0, 15, 5, gr[5])      # 1px crisp bright front-top edge highlight
    c.hline(0, 15, 6, gr[2])      # 1px shaded front face
    c.hline(0, 15, 7, gr[0])      # 1px dark underside eave shadow

    return c


# ---------------------------------------------------------------------------
# 3. jp-ogv2-st-barrier (1x2 -> 16x32): Coin-parking automatic barrier gate
# ---------------------------------------------------------------------------
def gen_barrier() -> Canvas:
    c = Canvas(16, 32)
    yl = R["yellow"]
    ora = R["orange"]
    st = R["steel"]
    kr = R["kuro"]
    red = R["red"]
    w = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gr = R["green"]

    # Opaque ground contact shadow (cabinet base + raised boom arm shadow)
    c.rect(1, 30, 11, 30, SH_OUT)
    c.hline(2, 10, 30, SH_IN)
    c.hline(2, 11, 31, SH_OUT)
    c.hline(11, 15, 29, SH_OUT)
    c.hline(12, 15, 30, SH_OUT)

    # Strict 3/4 Orthographic Steel Mounting Base Plinth (x=0..10, y=26..29)
    c.rect(0, 26, 10, 29, st[0])
    c.hline(1, 9, 26, st[5])      # Bright front-top flange rim
    c.hline(1, 9, 27, st[3])      # Vertical base front upper
    c.px(2, 27, st[6])            # Left anchor bolt
    c.px(8, 27, st[6])            # Right anchor bolt
    c.hline(1, 9, 28, st[1])      # Vertical base front lower shade

    # Strict 3/4 Orthographic Yellow Control Cabinet (x=1..9, y=6..25):
    # Strictly vertical left/right edges (zero oblique side face)
    # 5px parallel rectangular top plane (y=7..11) + 1px front edge (y=12) + 1px eave shadow (y=13)
    c.rect(1, 6, 9, 21, yl[0])
    c.hline(2, 8, 7, yl[3])       # Top plane row 1 (back bevel)
    c.rect(2, 8, 8, 11, yl[4])    # Top plane rows 2..5 (sunlit yellow rectangle -> 5px total!)
    c.hline(2, 5, 8, yl[5])       # Subtle top-left daylight sheen on hood
    c.hline(2, 8, 12, yl[5])      # 1px crisp bright front-top edge line
    c.hline(2, 8, 13, yl[1])      # 1px crisp dark eave shadow (처마 그림자)

    # Vertical Front Yellow Face (x=2..8, y=14..19)
    c.rect(2, 14, 8, 19, yl[3])
    c.vline(2, 14, 19, yl[4])     # Left lit vertical front bevel
    c.vline(8, 14, 19, yl[2])     # Right shaded vertical front bevel

    # Recessed LED status & sensor display on front face (x=3..7, y=15..18)
    c.rect(3, 15, 7, 18, kr[0])
    c.rect(4, 16, 6, 17, kr[1])
    c.px(4, 16, gr[5])            # Glowing green "OK" LED
    c.px(5, 16, tl[5])            # Cyan sensor LED
    c.px(6, 17, ora[4])           # Amber status LED

    # Yellow & dark hazard chevron warning stripe band (x=2..8, y=20..21)
    for y in (20, 21):
        for x in range(2, 9):
            c.px(x, y, yl[4] if (x + y) % 2 == 0 else kr[1])

    # Lower grey steel maintenance panel (x=1..9, y=22..25)
    c.rect(1, 22, 9, 25, st[0])
    c.hline(2, 8, 22, st[1])      # Panel recess shadow seam
    c.rect(2, 23, 8, 25, st[3])
    c.vline(2, 23, 25, st[4])
    c.vline(8, 23, 25, st[2])
    c.px(6, 24, kr[1])            # Service lock keyhole

    # Side rotary mechanical pivot hub mounted at x=9..12, y=14..19 (below cabinet eave)
    c.rect(9, 14, 12, 19, st[0])
    c.hline(10, 11, 15, st[5])    # Hub 3/4 top surface
    c.hline(10, 11, 16, st[6])    # Hub 1px front-top edge
    c.px(10, 17, st[4])
    c.px(11, 17, red[4])          # Center pivot bolt cap
    c.hline(10, 11, 18, st[2])

    # Red & White Striped Barrier Boom Arm (x=10..15, y=2..15) emerging from hub
    # Kept strictly at x >= 10 so the cabinet's x=1..9 5px top rectangle stays 100% unobstructed!
    for y in range(2, 16):
        s = 15 - y
        xl = int(round(10.0 + s * (2.0 / 13.0)))
        band = (s // 3) % 2
        if band == 0:
            c.px(xl, y, red[0])
            c.px(xl + 1, y, red[5])
            c.px(xl + 2, y, red[3])
            c.px(xl + 3, y, red[0])
        else:
            c.px(xl, y, cw[0])
            c.px(xl + 1, y, w[6])
            c.px(xl + 2, y, cw[4])
            c.px(xl + 3, y, cw[0])

    # Rubber safety tip cap at top end of barrier arm (y=1..2, x=12..15)
    c.hline(13, 14, 1, kr[0])
    c.px(12, 2, kr[0])
    c.px(13, 2, kr[3])
    c.px(14, 2, kr[1])
    c.px(15, 2, kr[0])

    return c


# ---------------------------------------------------------------------------
# 4. jp-ogv2-st-cage (2x2 -> 32x32): Neighborhood garbage collection mesh cage
# ---------------------------------------------------------------------------
def gen_cage() -> Canvas:
    c = Canvas(32, 32)
    tl = R["teal"]
    yl = R["yellow"]
    w = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    asph = R["asphalt"]
    kr = R["kuro"]
    red = R["red"]
    bl = R["blue"]
    ora = R["orange"]
    pk = R["pink"]
    gr = R["green"]

    # Strict horizontal rectangular ground contact shadow (zero diagonal right skew!)
    c.rect(3, 29, 29, 30, SH_OUT)
    c.hline(4, 28, 30, SH_IN)
    c.hline(4, 29, 31, SH_OUT)

    # Short vertical rubber/steel corner feet (x=2..4 and x=27..29, y=29..30)
    for fx in (2, 27):
        c.rect(fx, 29, fx + 2, 30, kr[0])
        c.px(fx + 1, 29, kr[2])

    # Strict 3/4 Orthographic Cuboid Silhouette (x=2..29, y=3..28):
    # Left (x=2) and Right (x=29) edges are 100% vertical!
    c.rect(2, 3, 29, 28, tl[0])
    c.rect(4, 13, 27, 26, asph[1])    # Dark front interior cavity

    # 1) 7px Parallel Rectangular Top Wire-Mesh Lid (y=4..10) + 1px Front Edge (y=11) + Eave Shadow (y=12)
    # Top lid teal steel outer frame (y=4 back bar, x=3 left bar, x=28 right bar)
    c.hline(3, 28, 4, tl[4])
    c.hline(4, 14, 4, tl[5])
    for hx in (8, 22):
        c.px(hx, 4, st[5])
        c.px(hx + 1, 4, st[3])
    c.vline(3, 4, 9, tl[4])
    c.vline(28, 4, 9, tl[3])

    # Top lid mesh interior window (x=4..27, y=5..9) showing dark interior + bag tops beneath
    c.rect(4, 5, 27, 9, asph[1])
    c.ellipse(8.5, 7.6, 3.0, 1.4, cw[2])
    c.ellipse(15.5, 7.4, 3.2, 1.5, cw[3])
    c.ellipse(22.8, 7.6, 3.0, 1.4, cw[2])

    # Strictly horizontal & vertical wire-mesh lattice on the flat 3/4 top lid
    for hy in (6, 8):
        c.hline(4, 27, hy, tl[4])
    for vx in (6, 9, 12, 19, 22, 25):
        c.vline(vx, 5, 9, tl[3])
        c.px(vx, 6, tl[5])
        c.px(vx, 8, tl[5])
    # Center front-to-back lid stiffener rib (x=15..16, y=4..9)
    c.vline(15, 4, 9, tl[4])
    c.vline(16, 4, 9, tl[3])

    # 7th row of top plane (y=10): Yellow crow-guard front lid frame top surface
    c.hline(3, 28, 10, yl[4])
    c.rect(2, 9, 4, 10, yl[4])        # Left yellow corner bumper top
    c.px(2, 9, yl[0])
    c.px(2, 10, yl[0])
    c.rect(27, 9, 29, 10, yl[3])      # Right yellow corner bumper top
    c.px(29, 9, yl[0])
    c.px(29, 10, yl[0])

    # 1px Crisp Bright Front-Top Edge Line of Lid (y=11)
    c.hline(3, 28, 11, yl[5])
    c.hline(14, 17, 11, st[6])        # Galvanized center latch handle highlight

    # 1px Dark Eave Shadow directly beneath overhanging front lid lip (y=12)
    c.hline(2, 29, 12, tl[0])
    c.hline(4, 27, 12, asph[0])

    # 2) Plump Tied White/Translucent Garbage Bags inside Front Cavity (x=4..27, y=13..26)
    # Bag A (Center-back, behind center post)
    c.ellipse(15.5, 20.0, 4.5, 5.8, cw[2])
    c.ellipse(15.2, 19.6, 3.8, 5.1, cw[4])
    c.ellipse(14.5, 18.8, 2.5, 3.6, w[5])
    c.px(14, 21, gr[5])
    c.px(17, 20, yl[4])
    c.hline(14, 16, 14, red[3])
    c.px(14, 13, cw[3])
    c.px(16, 13, cw[3])

    # Bag B (Left-front)
    c.ellipse(8.2, 21.2, 4.2, 5.3, cw[1])
    c.ellipse(7.9, 20.8, 3.6, 4.7, cw[4])
    c.ellipse(7.2, 19.9, 2.4, 3.4, w[5])
    c.ellipse(6.7, 19.0, 1.3, 1.8, w[6])
    c.px(8, 22, ora[5])
    c.px(9, 23, pk[4])
    c.hline(7, 9, 15, bl[3])
    c.px(7, 14, w[5])
    c.px(9, 14, cw[4])

    # Bag C (Right-front)
    c.ellipse(22.8, 21.0, 4.3, 5.4, cw[1])
    c.ellipse(22.5, 20.6, 3.7, 4.8, cw[4])
    c.ellipse(21.8, 19.7, 2.5, 3.5, w[5])
    c.ellipse(21.2, 18.8, 1.3, 1.8, w[6])
    c.px(23, 21, yl[5])
    c.px(22, 23, ora[4])
    c.hline(21, 24, 15, red[3])
    c.px(21, 14, w[5])
    c.px(23, 14, cw[4])

    # Subtle lid cast shadow across very top of front cavity (y=13)
    for x in range(4, 28):
        if c.get(x, 13) != asph[1]:
            c.px(x, 13, cw[1])
        else:
            c.px(x, 13, asph[0])

    # 3) Front Vertical Wire-Mesh Grid Overlay (x=4..27, y=13..26)
    for vx in (6, 9, 12, 19, 22, 25):
        for y in range(13, 27):
            c.px(vx, y, tl[3] if y < 20 else tl[2])
    for hy in (15, 18, 21, 24):
        for x in range(4, 28):
            c.px(x, hy, tl[3] if x < 16 else tl[2])
            if x in (6, 9, 12, 19, 22, 25):
                c.px(x, hy, st[5])

    # Strictly Vertical Front Steel Frame Posts & Bottom Rail
    for y in range(13, 28):
        c.px(2, y, tl[0])             # Left outer vertical outline
        c.px(3, y, tl[4])             # Left vertical steel post
        c.px(15, y, tl[4])            # Center vertical divider post (lit)
        c.px(16, y, tl[1])            # Center vertical divider post (shade)
        c.px(28, y, tl[2])            # Right vertical steel post
        c.px(29, y, tl[0])            # Right outer vertical outline
    c.hline(3, 28, 27, tl[3])         # Bottom horizontal steel frame bar
    c.hline(3, 15, 27, tl[4])
    c.hline(2, 29, 28, tl[0])         # Bottom dark outline

    # Municipal yellow collection-day sign plate on left front mesh (x=6..12, y=16..21)
    c.rect(6, 16, 12, 21, yl[0])
    c.rect(7, 17, 11, 20, yl[5])
    c.hline(7, 11, 17, red[3])        # Red municipal header stripe
    c.px(8, 19, kr[1])
    c.px(10, 19, kr[1])
    c.hline(7, 11, 20, yl[3])

    return c


# ---------------------------------------------------------------------------
# 5. jp-ogv2-st-cones (1x1 -> 16x16): Red traffic safety cone
# ---------------------------------------------------------------------------
def gen_cones() -> Canvas:
    c = Canvas(16, 16)
    red = R["red"]
    w = R["white"]
    cw = R["coolwhite"]

    # Opaque bottom-right ground shadow
    c.rot_ellipse(9.6, 13.0, 4.8, 2.1, 8.0, SH_OUT)
    c.rot_ellipse(9.4, 12.9, 3.6, 1.4, 8.0, SH_IN)

    # 3/4 Square Flanged Base Plate (diamond-parallelogram centered around (7, 11.5))
    # 1px lower thickness edge first
    c.poly([(1, 12), (7, 10), (13, 12), (7, 14)], red[0])
    c.line(1, 12, 7, 14, red[1])
    # Sunlit 3/4 top surface of square base flange
    c.poly([(1, 11), (7, 9), (13, 11), (7, 13)], red[3])
    c.poly([(1, 11), (7, 9), (7, 13)], red[4])
    c.line(2, 11, 7, 9, red[5])   # Sunlit upper-left flange bevel
    # Crisp dark outline around base plate perimeter
    c.line(1, 11, 7, 9, red[0])
    c.line(7, 9, 13, 11, red[0])
    c.line(1, 12, 7, 14, red[0])
    c.line(7, 14, 13, 12, red[0])
    c.px(1, 11, red[0])
    c.px(13, 11, red[0])
    # Restore inner sunlit top bevel just inside outline
    c.line(2, 11, 7, 10, red[5])

    # 3/4 Truncated Cone Body (y=2..11, centered at cx=7.0)
    for y in range(2, 12):
        t = (y - 2) / 9.0
        hw = 1.4 + t * 2.4
        xl = int(math.floor(7.0 - hw))
        xr = int(math.ceil(7.0 + hw))
        for x in range(xl, xr + 1):
            # Downward 3/4 cylinder wrap curve (+1px in center columns)
            yb = y - (1 if 6 <= x <= 8 else 0)
            is_white_band = 5 <= yb <= 7
            is_edge = (x == xl or x == xr)
            rel = (x - xl) / max(1, xr - xl)
            if is_white_band:
                if is_edge:
                    col = cw[0]
                elif rel < 0.34:
                    col = w[6]
                elif rel < 0.66:
                    col = w[5]
                else:
                    col = cw[2]
            else:
                if is_edge:
                    col = red[0]
                elif rel < 0.30:
                    col = red[5]
                elif rel < 0.58:
                    col = red[4]
                elif rel < 0.80:
                    col = red[3]
                else:
                    col = red[1]
            # Smooth bottom merge onto the base plate (no dark box line across front of cone base)
            if y == 11 and is_edge:
                col = red[2] if x == xl else red[1]
            c.px(x, y, col)
    # Curved bottom front seam of cone meeting base plate
    c.hline(5, 9, 12, red[2])
    c.px(5, 12, red[4])
    c.px(9, 12, red[1])

    # 3/4 Circular Truncated Cone Top Rim (y=1..3)
    c.hline(6, 8, 1, red[0])
    c.px(5, 2, red[0])
    c.px(6, 2, red[5])
    c.px(7, 2, red[2])            # Molded top center hole
    c.px(8, 2, red[4])
    c.px(9, 2, red[0])
    c.hline(6, 8, 3, red[5])

    return c


# ---------------------------------------------------------------------------
# 6. jp-ogv2-st-heater (1x2 -> 16x32): Exterior wall-mounted gas water heater
# ---------------------------------------------------------------------------
def gen_heater() -> Canvas:
    c = Canvas(16, 32)
    cr = R["cream"]
    kn = R["kinari"]
    st = R["steel"]
    co = R["concrete"]
    kr = R["kuro"]
    ora = R["orange"]
    br = R["brick"]
    wd = R["wood"]
    yl = R["yellow"]
    bl = R["blue"]
    red = R["red"]

    # Opaque bottom-right ground shadow
    c.rect(3, 28, 14, 30, SH_OUT)
    c.rect(4, 28, 13, 29, SH_IN)
    c.hline(5, 15, 31, SH_OUT)

    # Rear pipe mounting bracket bar (y=24)
    c.hline(2, 12, 24, st[1])

    # 3 Lower Plumbing Pipes (y=20..29): Cold grey steel, Hot copper, Gas ivory/yellow
    # Floor flange sleeves
    for fx in (2, 6, 10):
        c.hline(fx, fx + 2, 28, co[4])
        c.hline(fx, fx + 2, 29, co[1])

    # Pipe 1 (Left: insulated grey water pipe, x=2..4)
    for y in range(20, 29):
        c.px(2, y, st[0])
        c.px(3, y, st[5])
        c.px(4, y, st[2])
    c.px(3, 21, yl[4])            # Brass union nut
    c.px(4, 21, yl[2])
    c.px(2, 23, bl[4])            # Blue water valve knob
    c.px(3, 23, bl[3])

    # Pipe 2 (Center: warm copper hot-water pipe, x=6..8)
    for y in range(20, 29):
        c.px(6, y, ora[4])
        c.px(7, y, br[4])
        c.px(8, y, wd[1])
    c.px(6, 22, yl[5])            # Brass fitting
    c.px(7, 22, yl[3])

    # Pipe 3 (Right: gas supply conduit with yellow gas shutoff cock, x=10..12)
    for y in range(20, 29):
        c.px(10, y, cr[4])
        c.px(11, y, cr[1])
        c.px(12, y, cr[0])
    c.px(10, 22, yl[5])           # Yellow gas shutoff valve
    c.px(11, 22, yl[4])
    c.px(11, 23, yl[2])

    # 3/4 Ivory Sheet-Metal Water Heater Housing (x=1..14, y=2..20)
    # Top wall-mounting bracket lip (y=2..3)
    c.hline(3, 13, 2, cr[0])
    c.hline(4, 12, 3, st[4])
    c.px(5, 3, st[6])
    c.px(11, 3, st[6])

    # 3/4 Top Surface of Heater Box (y=3..7, ~30% of cabinet height)
    c.poly([(3, 3), (13, 3), (11, 7), (1, 7)], cr[5])
    c.poly([(3, 4), (10, 4), (8, 7), (2, 7)], cr[6])
    c.line(3, 3, 1, 7, cr[0])
    c.line(13, 3, 11, 7, cr[2])
    c.px(14, 4, cr[0])
    c.hline(2, 11, 7, cr[6])      # Bright front-top bevel highlight

    # 3/4 Right Side Depth Panel (x=12..14, y=4..19)
    for y in range(4, 19):
        c.px(12, y, kn[2])
        c.px(13, y, kn[1])
        c.px(14, y, cr[0])
    c.px(12, 4, cr[4])
    c.px(13, 19, cr[0])
    # Side air intake slots
    for sy in (9, 11, 13):
        c.px(13, sy, cr[0])

    # Front Ivory Panel (x=1..11, y=8..20)
    c.rect(1, 8, 11, 20, cr[0])
    c.rect(2, 8, 11, 19, kn[4])
    c.rect(2, 8, 8, 13, kn[5])    # Upper-left sunlit ivory sheen
    c.rect(6, 15, 11, 19, kn[3])  # Lower-right subtle shade
    c.vline(11, 8, 19, kn[2])     # Corner seam between front and right face

    # Circular/Oval Stainless Exhaust Louver Vent Grill (x=3..9, y=9..14)
    c.rect(3, 9, 9, 14, st[2])
    c.px(3, 9, kn[5])
    c.px(9, 9, kn[4])
    c.px(3, 14, kn[3])
    c.px(9, 14, kn[3])
    c.hline(4, 8, 9, st[6])       # Sunlit top bezel rim
    c.vline(3, 10, 13, st[5])     # Sunlit left bezel rim
    c.rect(4, 10, 8, 13, kr[1])   # Dark flue opening
    c.hline(4, 8, 11, st[5])      # Louver slat 1
    c.hline(4, 8, 13, st[4])      # Louver slat 2

    # Manufacturer nameplate & safety inspection labels (y=16..18)
    c.px(3, 16, bl[3])            # Blue Rinnai/Noritz style badge
    c.px(4, 16, st[6])
    c.rect(7, 16, 9, 17, yl[4])   # Yellow gas safety label
    c.px(7, 16, red[3])
    # Panel corner screws
    for sx, sy in ((2, 8), (10, 8), (2, 19), (10, 19)):
        c.px(sx, sy, kn[2])

    return c


# ---------------------------------------------------------------------------
# 7. jp-ogv2-prop-swing-lg (3x3 -> 48x48): Park 2-seat A-frame swing set
# ---------------------------------------------------------------------------
def _thick_pipe(
    c: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    c_out: tuple[int, int, int, int],
    c_hi: tuple[int, int, int, int],
    c_mid: tuple[int, int, int, int],
    c_sh: tuple[int, int, int, int],
) -> None:
    """Draw a crisp 4px-wide 3/4 shaded tubular steel leg from (x0,y0) to (x1,y1)."""
    steps = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)) * 2)))
    for i in range(steps + 1):
        t = i / steps
        xf = x0 + (x1 - x0) * t
        yf = y0 + (y1 - y0) * t
        xi = int(round(xf))
        yi = int(round(yf))
        c.px(xi - 1, yi, c_out)
        c.px(xi, yi, c_hi)
        c.px(xi + 1, yi, c_mid)
        c.px(xi + 2, yi, c_out if i % 2 == 0 else c_sh)
        c.px(xi + 2, yi, c_sh)
        c.px(xi + 3, yi, c_out)


def _draw_footing(c: Canvas, cx: int, cy: int) -> None:
    """Strict 3/4 concrete foundation pad (3px top + 1px front edge + front shadow)."""
    co = R["concrete"]
    c.rect(cx - 2, cy - 3, cx + 3, cy + 2, co[0])
    c.hline(cx - 1, cx + 2, cy - 2, co[4])   # 3/4 top plane back
    c.hline(cx - 1, cx + 2, cy - 1, co[5])   # 3/4 top plane mid
    c.hline(cx - 1, cx + 2, cy, co[6])       # 1px crisp front-top edge (3px top!)
    c.hline(cx - 1, cx + 2, cy + 1, co[2])   # 1px shaded vertical front face


def gen_swing_lg() -> Canvas:
    c = Canvas(48, 48)
    tl = R["teal"]
    ora = R["orange"]
    yl = R["yellow"]
    red = R["red"]
    st = R["steel"]
    w = R["white"]

    # 1) Ground Shadows (sand/park ground cast shadows to right-bottom)
    c.line(4, 35, 9, 45, SH_OUT)
    c.line(5, 35, 10, 45, SH_OUT)
    c.line(37, 35, 43, 45, SH_OUT)
    c.line(38, 35, 44, 45, SH_OUT)
    # Footing cast shadows
    for fx, fy in ((4, 35), (8, 45), (38, 35), (42, 45)):
        c.ellipse(fx + 1.8, fy + 0.6, 3.6, 1.4, SH_OUT)
        c.ellipse(fx + 1.4, fy + 0.5, 2.4, 0.8, SH_IN)
    # Top crossbar ground shadow band
    c.hline(10, 41, 40, SH_OUT)
    c.hline(11, 40, 41, SH_OUT)
    # Two distinct suspended seat shadows on the ground below-right of the seats
    for sx in (18.5, 30.5):
        c.ellipse(sx, 40.5, 5.4, 2.0, SH_OUT)
        c.ellipse(sx, 40.5, 3.9, 1.3, SH_IN)

    # 2) Back A-Frame Legs & Footings (drawn behind chains and front legs)
    _draw_footing(c, 4, 33)
    _draw_footing(c, 38, 33)
    _thick_pipe(c, 9.0, 11.0, 3.5, 30.5, tl[0], tl[3], tl[2], tl[1])
    _thick_pipe(c, 37.5, 11.0, 37.0, 30.5, tl[0], tl[3], tl[2], tl[1])

    # 3) 3/4 Side A-Brace Crossbars connecting back legs forward to front legs
    # Left A-brace ((5, 20) -> (7, 25)) with clear 3/4 sunlit top + dark underside
    for i in range(6):
        bx = 5 + int(round(i * 0.4))
        by = 20 + i
        c.px(bx, by, tl[0])
        c.px(bx + 1, by, tl[4])
        c.px(bx + 2, by, tl[5])
        c.px(bx + 3, by, tl[1])
        c.px(bx + 4, by, tl[0])
    # Right A-brace ((37, 20) -> (39, 25))
    for i in range(6):
        bx = 37 + int(round(i * 0.4))
        by = 20 + i
        c.px(bx, by, tl[0])
        c.px(bx + 1, by, tl[4])
        c.px(bx + 2, by, tl[5])
        c.px(bx + 3, by, tl[1])
        c.px(bx + 4, by, tl[0])

    # 4) Hanging Galvanized Steel Chains & 2 Strict 3/4 Swing Seats (Red left, Yellow right)
    seat_specs = [
        # (sx0, sx1, seat_ramp, grip_ramp)
        (13, 23, red, red),
        (25, 35, yl, ora),
    ]
    for sx0, sx1, sr, gr_r in seat_specs:
        cl_x = sx0 + 1
        cr_x = sx1 - 2

        # Under-beam galvanized steel suspension shackles (y=12)
        for cx in (cl_x, cr_x):
            c.px(cx, 12, st[5])
            c.px(cx + 1, 12, st[2])
            # Hanging steel chains (y=13..18)
            for y in range(13, 19):
                if y % 2 == 0:
                    c.px(cx, y, st[6])
                    c.px(cx + 1, y, st[2])
                else:
                    c.px(cx, y, st[3])
                    c.px(cx + 1, y, st[0])
            # Sleek 2px vinyl hand-grip sleeves stopping cleanly above the seat back edge (y=19..23)
            for y in range(19, 24):
                c.px(cx, y, gr_r[5] if y < 22 else gr_r[4])
                c.px(cx + 1, y, gr_r[2])

        # Strict 3/4 Swing Seat Plank (y=24..34):
        # - y=24: 1px dark back outline
        # - y=25..30: 6px parallel rectangular sunlit top plane
        # - y=31: 1px crisp front-top edge highlight line
        # - y=32..33: 2px dark front face thickness
        # - y=34: 1px dark bottom outline
        c.rect(sx0, 24, sx1, 34, sr[0])
        c.rect(sx0 + 1, 25, sx1 - 1, 30, sr[4])    # 6px full sunlit rectangular top plane!
        c.hline(sx0 + 1, sx1 - 1, 31, sr[5])       # 1px crisp front-edge highlight line
        c.hline(sx0 + 1, sx1 - 1, 32, sr[2])       # Front face dark thickness row 1
        c.hline(sx0 + 1, sx1 - 1, 33, sr[1])       # Front face dark thickness row 2

        # Compact 1px side clevis pins tucked strictly on extreme side columns (y=24..26)
        # leaving 7x6 center rectangle + full 9x4 front-top slab 100% unobstructed!
        for pin_x in (sx0 + 1, sx1 - 1):
            c.px(pin_x, 24, st[3])
            c.px(pin_x, 25, st[6])
            c.px(pin_x, 26, st[2])

    # 5) Front A-Frame Legs & Front Concrete Footings (drawn in foreground)
    _draw_footing(c, 8, 43)
    _draw_footing(c, 42, 43)
    _thick_pipe(c, 9.0, 11.0, 7.0, 40.5, tl[0], tl[5], tl[3], tl[1])
    _thick_pipe(c, 38.0, 11.0, 41.5, 40.5, tl[0], tl[5], tl[3], tl[1])

    # 6) Strict 3/4 Top Horizontal Steel Crossbeam (y=2..11, x=5..42):
    # - y=2: 1px dark back outline
    # - y=3..7: 5px parallel sunlit rectangular top plane (>=4px requirement)
    # - y=8: 1px crisp bright front-edge highlight line
    # - y=9..10: 2px dark front face shading
    # - y=11: 1px dark bottom outline
    c.rect(5, 2, 42, 11, tl[0])
    c.rect(6, 3, 41, 7, tl[4])    # 5px full sunlit parallel top plane!
    c.hline(6, 41, 8, tl[5])      # 1px crisp bright front-top edge line
    c.hline(16, 20, 8, w[5])      # Specular front-edge gleam left span
    c.hline(28, 32, 8, w[5])      # Specular front-edge gleam right span
    c.hline(6, 41, 9, tl[2])      # Front face dark shading row 1
    c.hline(6, 41, 10, tl[1])     # Front face dark shading row 2

    # Orange/yellow end-caps on crossbar overhangs (x=4..6 and x=41..43, y=2..11)
    for ex0, ex1 in ((4, 6), (41, 43)):
        c.rect(ex0, 2, ex1, 11, ora[0])
        ix = ex0 + 1
        c.vline(ix, 3, 7, ora[4]) # 5px parallel top plane matching beam
        c.px(ix, 8, yl[5])        # 1px front-top edge highlight
        c.px(ix, 9, ora[2])       # Front shade row 1
        c.px(ix, 10, ora[1])      # Front shade row 2

    # Cast-iron 3-way A-frame apex gusset sockets (jx=7..12 and jx=35..40, y=1..12):
    # 6px parallel rectangular top plane (y=2..7) + 1px front edge (y=8) + 3px front collar (y=9..11)
    for jx in (7, 35):
        c.rect(jx, 1, jx + 5, 12, ora[0])
        c.rect(jx + 1, 2, jx + 4, 7, ora[4])    # 6px sunlit orange parallel top plane
        c.px(jx + 1, 3, ora[3])                 # Top recessed bolt left
        c.px(jx + 4, 3, ora[3])                 # Top recessed bolt right
        c.hline(jx + 1, jx + 4, 8, yl[5])       # 1px crisp bright front-top edge line
        c.hline(jx + 1, jx + 4, 9, ora[2])      # Front shading row 1 (eave step)
        c.hline(jx + 1, jx + 4, 10, ora[1])     # Front shading row 2
        c.hline(jx + 1, jx + 4, 11, ora[1])     # Lower socket collar shade

    return c


GENERATORS = {
    "jp-ogv2-st-guard-mid": gen_guard_mid,
    "jp-ogv2-st-net-g": gen_net_g,
    "jp-ogv2-st-barrier": gen_barrier,
    "jp-ogv2-st-cage": gen_cage,
    "jp-ogv2-st-cones": gen_cones,
    "jp-ogv2-st-heater": gen_heater,
    "jp-ogv2-prop-swing-lg": gen_swing_lg,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in GENERATORS.items():
        canvas = fn()
        out_path = OUT_DIR / f"{name}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
