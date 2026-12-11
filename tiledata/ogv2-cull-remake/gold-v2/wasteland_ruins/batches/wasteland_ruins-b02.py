#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for wasteland_ruins-b02 (8 items).

Strict rules:
- Zero shared box34 / framed_rect templates; every item has bespoke pixel geometry.
- Strictly orthographic 3/4 projection (vertical left/right sides on stalls/frames — zero trapezoid).
- 100% locked to harness/object-gen-v2/palettes/wasteland-ruins.json (pv=0).
- Binary alpha {0, 255} only (av=0), zero pure black #000000.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = Path(__file__).resolve().parent / "wasteland_ruins-b02_out"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for k, cols in data["ramps"].items():
        ramps[k] = [hex_to_rgba(c) for c in cols]
    return ramps


R = load_ramps()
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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, pts: list[tuple[int, int]], c: tuple[int, int, int, int]) -> None:
        if not pts:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            cy = y + 0.5
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= cy < y1) or (y1 <= cy < y0):
                    t = (cy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, c)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        img.putdata(flat)
        img.save(path)


# ---------------------------------------------------------------------------
# 1. wl-rubble-pile (32x32) — 콘크리트·벽돌 잔해 더미, 철근이 솟는다
# ---------------------------------------------------------------------------
def build_rubble_pile() -> Canvas:
    cv = Canvas(32, 32)
    ink = R["ink"]
    conc = R["concrete"]
    pave = R["pavement"]
    asph = R["asphalt"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    soil = R["soil"]
    stl = R["steel"]
    kin = R["kinari"]
    kuro = R["kuro"]

    # Grounded contact shadow & gritty rubble skirt
    cv.ellipse_fill(16.5, 25.5, 13.5, 4.8, ink[0])
    cv.ellipse_fill(18.0, 26.5, 12.0, 3.8, ink[0])
    cv.ellipse_fill(15.5, 24.0, 12.6, 4.6, asph[1])
    cv.ellipse_fill(15.0, 23.0, 11.2, 4.2, soil[1])

    # Dust & gravel clusters around the base
    for gx, gy, gc in [
        (3, 25, soil[2]), (4, 24, pave[2]), (5, 26, conc[2]), (6, 27, soil[3]),
        (27, 24, pave[2]), (28, 25, soil[2]), (26, 27, conc[1]), (24, 28, soil[2]),
        (11, 28, soil[2]), (14, 29, pave[1]), (19, 28, brk[1]), (22, 28, conc[2]),
        (7, 22, soil[3]), (25, 21, soil[2]),
    ]:
        cv.px(gx, gy, gc)

    # Jutting bent rebar rods (behind & emerging from fractured concrete)
    # 1) Tall upper-left bent rebar hook
    cv.line(11, 13, 9, 5, cha[1])
    cv.line(10, 13, 8, 5, cha[4])
    cv.line(8, 5, 5, 3, cha[4])
    cv.line(8, 6, 5, 4, cha[1])
    cv.px(7, 4, stl[4])
    cv.px(9, 8, cha[5])

    # 2) Center-right tall jagged rebar pair
    cv.line(18, 12, 20, 2, cha[1])
    cv.line(17, 12, 19, 2, cha[4])
    cv.px(19, 3, stl[5])
    cv.px(18, 6, cha[5])
    # Crossed rebar curving right
    cv.line(20, 13, 24, 6, cha[3])
    cv.line(21, 13, 25, 6, cha[1])
    cv.line(24, 6, 27, 7, cha[4])
    cv.px(25, 6, stl[4])

    # 3) Low left horizontal rebar spike
    cv.line(8, 17, 2, 15, cha[4])
    cv.line(8, 18, 3, 16, cha[1])
    cv.px(3, 15, stl[4])

    # Back-center dark rubble core
    cv.poly([(7, 15), (15, 9), (24, 11), (26, 19), (6, 21)], kuro[0])

    # Back-right broken red masonry chunk behind Slab B (3/4 top + front)
    cv.poly([(18, 10), (24, 9), (26, 11), (20, 13)], aka[4])
    cv.hline(19, 23, 9, brk[0])
    cv.hline(19, 23, 10, aka[5])
    cv.poly([(20, 12), (26, 11), (26, 14), (20, 15)], brk[1])
    cv.vline(26, 10, 14, brk[0])

    # Slab A: Large fractured concrete slab on upper-left (tilted 3/4 top + thick broken front)
    cv.poly([(6, 13), (14, 9), (19, 12), (12, 16)], conc[4])
    cv.poly([(7, 13), (14, 9), (16, 10), (10, 14)], conc[5])
    cv.px(13, 10, conc[6])
    cv.px(14, 10, conc[6])
    # Hairline fracture on Slab A top
    cv.line(11, 11, 15, 13, conc[2])
    cv.px(13, 12, conc[1])
    # Slab A 1px front lip + 4px jagged cross-section
    cv.line(6, 14, 12, 16, conc[5])
    cv.line(12, 16, 19, 13, conc[3])
    cv.poly([(6, 15), (12, 17), (19, 14), (19, 17), (12, 20), (6, 18)], conc[1])
    cv.poly([(6, 15), (12, 17), (12, 19), (6, 17)], conc[2])
    cv.line(6, 18, 12, 20, ink[0])
    cv.line(12, 20, 19, 17, ink[0])
    # Crisp dark material outline of Slab A
    cv.line(5, 13, 14, 8, conc[0])
    cv.line(14, 8, 19, 11, conc[0])
    cv.vline(5, 13, 18, conc[0])

    # Slab B: Heavy bunker concrete chunk on right-mid (overlapping Slab A with clear dark seam)
    cv.line(14, 16, 22, 12, kuro[0])
    cv.line(22, 12, 28, 15, kuro[0])
    cv.poly([(15, 16), (22, 13), (28, 16), (22, 20)], pave[4])
    cv.poly([(16, 16), (22, 13), (25, 15), (19, 18)], conc[5])
    cv.px(21, 14, conc[6])
    cv.px(22, 14, conc[6])
    # Rebar hole & crack on Slab B
    cv.px(20, 16, pave[1])
    cv.px(21, 17, pave[2])
    cv.px(24, 16, pave[3])
    # Slab B jagged broken front thickness
    cv.poly([(15, 17), (22, 20), (28, 17), (28, 21), (22, 24), (15, 21)], pave[2])
    cv.poly([(22, 20), (28, 17), (28, 21), (22, 24)], pave[1])
    cv.line(16, 17, 22, 20, conc[5])
    cv.vline(14, 16, 21, kuro[0])
    cv.vline(28, 16, 21, kuro[0])
    cv.line(15, 21, 22, 24, ink[0])
    cv.line(22, 24, 28, 21, ink[0])
    # Exposed short rebar stub sticking out of Slab B front face
    cv.px(24, 21, cha[4])
    cv.px(25, 22, cha[5])
    cv.px(26, 22, cha[2])

    # Front-left fallen masonry bricks (crisp 3/4 rectangular brick geometry + dark seams)
    # Brick 1 (x=5..11, y=19..24)
    cv.hline(5, 10, 19, brk[0])
    cv.hline(5, 10, 20, aka[5])
    cv.hline(5, 10, 21, aka[4])
    cv.px(8, 20, kin[4])  # mortar patch
    cv.px(9, 20, kin[3])
    cv.hline(5, 10, 22, brk[2])
    cv.hline(5, 10, 23, brk[1])
    cv.hline(5, 10, 24, ink[0])
    cv.vline(4, 20, 23, brk[0])

    # Brick 2 (x=8..15, y=22..27, overlapping Brick 1 front)
    cv.hline(8, 14, 22, brk[0])
    cv.hline(8, 14, 23, brk[5])
    cv.hline(8, 14, 24, aka[4])
    cv.hline(8, 14, 25, brk[2])
    cv.hline(8, 14, 26, brk[1])
    cv.hline(8, 14, 27, ink[0])
    cv.vline(15, 23, 26, brk[0])

    # Slab C: Shattered pale concrete block wedge at front-center (x=15..22, y=21..28)
    cv.poly([(15, 22), (19, 20), (22, 22), (18, 24)], conc[4])
    cv.hline(16, 19, 21, conc[5])
    cv.poly([(15, 23), (18, 25), (22, 23), (22, 26), (18, 28), (15, 26)], conc[2])
    cv.poly([(18, 25), (22, 23), (22, 26), (18, 28)], conc[1])
    cv.line(15, 27, 18, 28, ink[0])
    cv.line(18, 28, 22, 26, ink[0])

    # Front-right loose half-brick & concrete cobbles
    cv.hline(23, 27, 22, brk[0])
    cv.hline(23, 27, 23, aka[5])
    cv.hline(23, 27, 24, brk[4])
    cv.hline(23, 27, 25, brk[2])
    cv.hline(23, 27, 26, ink[0])
    cv.px(20, 27, conc[4])
    cv.px(21, 27, conc[2])
    cv.px(6, 26, conc[4])
    cv.px(7, 26, conc[2])

    return cv


# ---------------------------------------------------------------------------
# 2. wl-scrap-heap (48x32) — 휜 함석·파이프·타이어·차 부품을 쌓은 고철 더미
# ---------------------------------------------------------------------------
def build_scrap_heap() -> Canvas:
    cv = Canvas(48, 32)
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kuro = R["kuro"]
    asph = R["asphalt"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    tile = R["tile"]
    blu = R["blue"]
    soil = R["soil"]
    cw = R["coolwhite"]

    # Grounded irregular contact shadow
    cv.ellipse_fill(24.0, 26.0, 21.5, 4.5, ink[0])
    cv.ellipse_fill(26.0, 27.0, 19.5, 3.8, ink[0])
    cv.ellipse_fill(23.5, 24.5, 20.0, 4.4, asph[1])

    # Upper-right jutting rusted steel exhaust pipe (cylindrical + hollow dark mouth)
    cv.poly([(28, 12), (41, 6), (43, 10), (30, 16)], cha[2])
    cv.line(28, 10, 41, 4, kuro[0])
    cv.line(28, 11, 41, 5, stl[4])
    cv.line(28, 12, 41, 6, cha[4])
    cv.line(29, 13, 42, 7, cha[3])
    cv.line(30, 15, 43, 9, cha[1])
    cv.line(30, 16, 43, 10, kuro[0])
    # Crisp elliptical pipe rim & dark hollow bore at (41..44, 5..9)
    for py in range(5, 10):
        cv.px(41, py, stl[4])
        cv.px(44, py, kuro[0])
    for py in range(6, 9):
        cv.px(42, py, ink[0])
        cv.px(43, py, ink[0])
    cv.px(42, 5, stl[5])
    cv.px(43, 5, stl[3])
    cv.px(42, 9, stl[2])
    cv.px(43, 9, kuro[1])

    # Back-left bent corrugated galvanized iron sheet (clean 3/4 ribbed metal panel x=4..19, y=8..20)
    cv.hline(5, 18, 7, kuro[0])
    for y in range(8, 19):
        shift = (y - 8) // 3
        xl = 4 + (1 if y < 10 else 0)
        xr = 19 - shift
        cv.px(xl - 1, y, kuro[1])
        for x in range(xl, xr + 1):
            rib = (x + (y // 2)) % 3
            if rib == 0:
                c = stl[5] if y < 14 else stl[4]
            elif rib == 1:
                c = ibu[3]
            else:
                c = stl[2]
            # Rust corrosion patches on tin sheet
            if (9 <= x <= 13 and 10 <= y <= 13) or (5 <= x <= 7 and 14 <= y <= 16):
                c = cha[4] if rib == 0 else cha[2]
            cv.px(x, y, c)
        cv.px(xr + 1, y, kuro[0])
    # Bolt holes & 2px jagged corrugated front lip (y=18..19)
    cv.px(7, 10, ink[0])
    cv.px(15, 9, ink[0])
    for x in range(4, 16):
        cv.px(x, 18, stl[5] if x % 3 == 0 else stl[3])
        cv.px(x, 19, kuro[0])

    # Center-top salvaged dented blue car hood / fender panel (x=17..35, y=5..17)
    cv.poly([(17, 10), (25, 5), (35, 8), (33, 14), (20, 15)], tile[3])
    cv.poly([(18, 10), (25, 6), (32, 8), (24, 12)], blu[4])
    cv.hline(23, 29, 7, tile[5])
    cv.hline(25, 28, 6, cw[4])  # sun specular scratch on car paint
    # Rust blister & dent on car hood
    cv.px(28, 9, cha[3])
    cv.px(29, 9, cha[4])
    cv.px(29, 10, cha[2])
    cv.px(22, 11, tile[1])
    # Car fender front wheel-arch lip & crumpled thickness (y=13..17)
    cv.poly([(18, 13), (33, 12), (34, 16), (19, 17)], tile[1])
    cv.hline(19, 32, 13, tile[5])
    cv.hline(22, 30, 15, kuro[0])
    cv.hline(23, 29, 16, ink[0])
    cv.line(17, 9, 25, 4, kuro[0])
    cv.line(25, 4, 35, 7, kuro[0])

    # Front-left protruding rusted steel pipe with crisp hollow oval mouth (x=3..14, y=20..27)
    cv.poly([(4, 20), (14, 18), (15, 23), (5, 26)], ibu[2])
    cv.line(4, 19, 14, 17, kuro[0])
    cv.line(4, 20, 14, 18, stl[5])
    cv.line(5, 21, 14, 19, ibu[4])
    cv.line(5, 24, 15, 22, cha[2])
    cv.line(5, 25, 15, 23, ink[0])
    # Crisp 3x5 oval pipe mouth on left end (x=3..5, y=20..25)
    cv.vline(3, 21, 24, stl[4])
    cv.vline(6, 21, 24, stl[2])
    cv.px(4, 20, stl[5])
    cv.px(5, 20, stl[4])
    cv.px(4, 25, kuro[1])
    cv.px(5, 25, kuro[1])
    for py in range(21, 25):
        cv.px(4, py, ink[0])
        cv.px(5, py, ink[0])

    # Smaller rusty copper/iron pipe below it (x=7..16, y=25..28)
    cv.hline(8, 15, 25, cha[5])
    cv.hline(8, 15, 26, cha[3])
    cv.hline(8, 15, 27, cha[1])
    cv.hline(8, 15, 28, ink[0])
    cv.px(7, 26, ink[0])
    cv.px(7, 27, ink[0])
    cv.px(6, 26, cha[4])

    # Center-left hazard-striped yellow machine housing (orthographic 3/4 box x=13..24, y=15..25)
    cv.hline(13, 24, 14, kuro[0])
    # 4px 3/4 Top plane (y=15..18)
    cv.hline(13, 24, 15, yel[4])
    cv.hline(13, 24, 16, yel[3])
    cv.hline(13, 24, 17, yel[3])
    cv.hline(13, 24, 18, yel[5])  # front 1px lip highlight
    cv.px(15, 16, kuro[2])        # bolt hatch on top
    cv.px(16, 16, kuro[2])
    cv.px(21, 16, cha[3])         # rust stain on top
    # Front face (y=19..24) with diagonal dark hazard stripes
    for hy in range(19, 25):
        for hx in range(13, 25):
            stripe = (hx + hy) % 4 in (0, 1)
            if hy == 19:
                c = kuro[0] if stripe else yel[2]
            else:
                c = kuro[1] if stripe else yel[3]
            cv.px(hx, hy, c)
    cv.vline(12, 15, 24, kuro[0])
    cv.vline(25, 15, 20, kuro[0])
    cv.hline(12, 24, 25, ink[0])

    # Front-center crushed red oil canister + coiled copper wire (x=22..30, y=19..28)
    cv.hline(23, 29, 19, kuro[0])
    cv.hline(22, 29, 20, red[4])
    cv.hline(22, 30, 21, red[3])
    cv.hline(22, 30, 22, red[5])  # front lip
    cv.px(27, 20, yel[5])         # brass screw cap
    cv.hline(24, 25, 19, stl[4])  # small handle
    for hy in range(23, 28):
        for hx in range(22, 31):
            if hx == 22 or hx == 30:
                c = red[0]
            elif hx <= 24:
                c = red[4]
            elif hx <= 27:
                c = red[2]
            else:
                c = red[1]
            cv.px(hx, hy, c)
    cv.px(26, 25, cha[2])  # dent/rust
    cv.px(27, 25, red[0])
    cv.hline(22, 30, 28, ink[0])

    # Coiled copper wire loops beside can (x=17..21, y=24..28)
    for wx, wy in [(17, 26), (18, 25), (19, 24), (20, 24), (21, 25), (21, 27), (19, 27), (18, 27)]:
        cv.px(wx, wy, cha[5])
    cv.px(19, 25, cha[6])
    cv.px(19, 26, ink[0])
    cv.px(20, 26, ink[0])

    # Front-right leaning old rubber car tyre with steel hub (x=31..44, y=13..28)
    cv.ellipse_fill(37.5, 20.5, 6.8, 7.2, kuro[0])
    cv.ellipse_fill(37.3, 20.3, 5.8, 6.2, asph[2])
    cv.ellipse_fill(36.3, 18.8, 4.8, 5.0, asph[4])
    cv.ellipse_fill(37.7, 20.8, 4.8, 5.2, asph[2])
    for tx, ty in [(32, 16), (34, 14), (36, 14), (38, 14), (31, 18), (31, 21), (32, 24)]:
        cv.px(tx, ty, kuro[5])
        cv.px(tx + 1, ty + 1, asph[1])
    # Recessed rusted steel wheel rim inside tyre
    cv.ellipse_fill(38.0, 21.0, 3.2, 3.6, kuro[0])
    cv.ellipse_fill(38.1, 21.0, 2.5, 2.8, stl[3])
    cv.px(37, 19, stl[5])
    cv.px(38, 19, stl[4])
    cv.px(38, 21, ink[0])
    cv.px(37, 22, cha[3])
    cv.px(39, 22, cha[2])
    cv.hline(34, 41, 27, soil[2])
    cv.hline(33, 42, 28, ink[0])

    return cv


# ---------------------------------------------------------------------------
# 3. wl-sign-blank (16x32) — 글자가 지워진 녹슨 표지판
# ---------------------------------------------------------------------------
def build_sign_blank() -> Canvas:
    cv = Canvas(16, 32)
    ink = R["ink"]
    conc = R["concrete"]
    stn = R["stone"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kuro = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    crm = R["cream"]
    yel = R["yellow"]
    kin = R["kinari"]

    # Grounded lower-right contact shadow
    cv.hline(4, 14, 29, ink[0])
    cv.hline(5, 13, 30, ink[0])
    cv.px(14, 28, ink[0])

    # Chipped concrete roadblock base (x=3..12, y=23..29)
    # 4px 3/4 Top plane (y=23..26)
    cv.hline(4, 11, 23, conc[0])
    cv.hline(4, 11, 24, conc[5])
    cv.hline(3, 12, 25, conc[4])
    cv.hline(3, 12, 26, conc[4])
    cv.px(4, 25, conc[6])
    cv.px(5, 24, conc[6])
    cv.px(11, 25, conc[3])
    cv.px(12, 26, conc[2])
    cv.px(5, 26, conc[2])
    cv.px(6, 25, conc[2])
    # Front face of concrete base (y=27..28)
    cv.hline(3, 12, 27, conc[2])
    cv.hline(3, 12, 28, stn[1])
    cv.px(3, 27, stn[0])
    cv.px(12, 27, stn[0])
    cv.px(10, 27, stn[1])

    # Rusted iron base flange collar (x=6..9, y=24..25)
    cv.hline(6, 9, 24, cha[4])
    cv.hline(6, 9, 25, cha[2])
    cv.px(9, 25, kuro[0])

    # Cylindrical steel post (x=7..9, y=1..24)
    cv.hline(7, 9, 1, kuro[1])
    cv.px(7, 2, stl[5])
    cv.px(8, 2, stl[3])
    cv.px(9, 2, stl[1])
    for y in range(16, 24):
        cv.px(7, y, stl[4])
        cv.px(8, y, stl[3])
        cv.px(9, y, stl[1])
    # Drop shadow cast by sign onto post + rust spot
    cv.hline(7, 9, 16, ink[0])
    cv.hline(7, 9, 17, stl[0])
    cv.px(8, 20, cha[3])
    cv.px(8, 21, cha[2])

    # Weathered blank metal sign plate (x=2..13, y=3..15)
    # Complete dark material contour with upper-right dog-ear bend & rust notches
    cv.hline(3, 10, 3, kuro[1])
    for y in range(4, 15):
        for x in range(3, 13):
            if x >= 11 and y <= 5:
                continue
            if y == 4:
                c = crm[6]  # 1px upper metal bevel highlight
            elif x + y < 14:
                c = crm[5]
            elif x + y < 19:
                c = yel[4]
            else:
                c = kin[3]
            cv.px(x, y, c)

    # Faded, broken inner border line 1px inside plate (proves erased road sign, zero text!)
    cv.hline(4, 9, 5, yel[2])
    cv.vline(4, 6, 12, yel[2])
    cv.vline(11, 7, 12, kin[2])
    cv.hline(5, 10, 13, kin[2])
    # Erase chunks of border where paint peeled away
    cv.px(4, 8, crm[5])
    cv.px(4, 9, yel[4])
    cv.px(7, 5, crm[5])
    cv.px(8, 13, kin[3])

    # Outer left/right/bottom dark material outlines + rust notches
    for y in range(4, 15):
        if y != 10:
            cv.px(2, y, kuro[1])
        else:
            cv.px(2, y, CLEAR)
            cv.px(3, y, cha[1])
    for y in range(6, 15):
        cv.px(13, y, kuro[0])
    cv.hline(3, 12, 15, kuro[0])
    cv.px(10, 15, CLEAR)
    cv.px(10, 14, cha[1])

    # Bent-forward dog-ear flap at upper-right (x=10..12, y=4..6)
    cv.px(11, 4, kuro[1])
    cv.px(12, 5, kuro[1])
    cv.px(10, 4, cha[4])
    cv.px(11, 5, cha[3])
    cv.px(10, 5, aka[5])
    cv.px(11, 6, cha[2])
    cv.px(12, 6, cha[1])
    cv.px(10, 6, ibu[1])

    # Bare-steel diagonal scratch across blank face
    cv.line(5, 11, 7, 9, stl[4])
    cv.px(6, 9, crm[6])

    # Two center mounting bolts + vertical rust drip streaks
    cv.px(8, 6, kuro[1])
    cv.px(8, 7, cha[4])
    cv.px(8, 8, cha[5])
    cv.px(8, 11, kuro[1])
    cv.px(8, 12, cha[3])
    cv.px(8, 13, cha[4])

    # Creeping edge rust corrosion
    for rx, ry, rc in [
        (3, 13, cha[3]), (3, 14, cha[2]), (4, 14, cha[4]), (5, 14, aka[4]),
        (11, 13, cha[4]), (12, 13, cha[2]), (12, 14, cha[1]), (11, 14, cha[3]),
        (3, 5, cha[3]),
    ]:
        cv.px(rx, ry, rc)

    return cv


# ---------------------------------------------------------------------------
# 4. wl-solar-scrap (32x16) — 주워 온 태양광판을 고철 틀에 비스듬히 얹었다
# ---------------------------------------------------------------------------
def build_solar_scrap() -> Canvas:
    cv = Canvas(32, 16)
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kuro = R["kuro"]
    cha = R["cha"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    brk = R["brick"]
    aka = R["aka"]
    soil = R["soil"]
    cw = R["coolwhite"]

    # Grounded contact shadow under tilted rack, legs, brick ballast, and junction box
    cv.hline(3, 30, 14, ink[0])
    cv.hline(4, 28, 13, ink[0])

    # Rear upper A-frame scrap angle-iron tips peeking above panel (y=0..1)
    cv.hline(6, 7, 0, kuro[1])
    cv.px(6, 1, cha[4])
    cv.px(7, 1, cha[2])
    cv.hline(21, 22, 0, kuro[1])
    cv.px(21, 1, stl[4])
    cv.px(22, 1, cha[2])

    # Left rear diagonal iron brace leg (tightly integrated at x=2, y=8..13)
    cv.vline(2, 9, 13, cha[2])
    cv.px(2, 8, kuro[1])
    cv.px(1, 13, cha[3])

    # Right-side salvaged junction box & snaking battery cables (x=26..30, y=8..13)
    cv.hline(26, 29, 7, kuro[1])
    cv.hline(26, 29, 8, ibu[5])
    cv.hline(26, 29, 9, ibu[4])
    cv.hline(26, 29, 10, ibu[2])
    cv.hline(26, 29, 11, kuro[1])
    cv.vline(30, 8, 11, kuro[0])
    cv.px(27, 9, red[4])
    # Snaking red + dark power cables
    cv.px(28, 12, red[4])
    cv.px(29, 12, red[5])
    cv.px(30, 12, red[3])
    cv.px(29, 13, kuro[1])
    cv.px(30, 13, red[2])

    # Orthographic 3/4 Tilted Solar Panel Frame (x=3..25, y=1..12)
    # Dark outer contour around top/left/right
    cv.hline(4, 24, 1, kuro[1])
    cv.vline(3, 2, 12, kuro[1])
    cv.vline(25, 2, 12, kuro[0])

    # Inner aluminum/rusted frame bezel (top y=2, sides x=4 and x=24, bottom lip y=10)
    cv.hline(4, 24, 2, stl[5])
    cv.hline(5, 12, 2, stl[6])
    cv.hline(13, 15, 2, cha[4])  # rusted top clamp
    for y in range(3, 10):
        cv.px(4, y, stl[5] if y < 7 else cha[4])
        cv.px(24, y, stl[3])

    # Active Photovoltaic Cell Matrix (x=5..23, y=3..9 -> 19x7 px, 4x2 cells)
    cv.hline(5, 23, 3, nav[0])  # recessed bezel shadow
    for y in range(4, 10):
        for x in range(5, 24):
            d = (x - 5) + (y - 4) * 2
            if d < 7:
                c = gls[3]
            elif d < 14:
                c = blu[2]
            elif d < 20:
                c = blu[1]
            else:
                c = nav[1]
            cv.px(x, y, c)

    # Crisp silver/cyan busbar grid dividers (vertical x=9, 14, 19; horizontal y=6)
    for bx in (9, 14, 19):
        cv.vline(bx, 4, 9, gls[4])
    cv.hline(5, 23, 6, blu[3])
    for bx in (9, 14, 19):
        cv.px(bx, 6, cw[4])

    # Diagonal sky specular reflection sheen across cells 1-3
    for sx, sy, sc in [
        (6, 4, gls[6]), (7, 4, gls[5]), (5, 5, gls[5]), (6, 5, gls[4]),
        (11, 4, gls[5]), (10, 5, gls[4]), (8, 7, gls[4]), (7, 8, gls[3]),
        (15, 5, gls[4]), (16, 4, gls[5]),
    ]:
        cv.px(sx, sy, sc)

    # Wasteland damage: Spiderweb glass crack in rightmost cell + dust corner
    cv.line(20, 4, 23, 7, gls[5])
    cv.px(21, 5, cw[5])
    cv.px(22, 4, gls[4])
    cv.px(20, 7, gls[4])
    cv.px(5, 9, soil[3])
    cv.px(6, 9, soil[2])
    cv.px(23, 9, soil[3])

    # Panel front lower rail (y=10) + 2px 3/4 front bezel thickness (y=11..12)
    cv.hline(4, 24, 10, stl[5])
    cv.hline(5, 11, 10, stl[6])
    cv.hline(17, 19, 10, cha[4])
    cv.hline(4, 24, 11, stl[2])
    cv.hline(3, 25, 12, kuro[0])

    # Front support feet & red brick ballast chock (y=12..13)
    cv.hline(5, 6, 12, cha[4])
    cv.hline(5, 6, 13, cha[2])
    # Red brick weight holding down left foot
    cv.hline(7, 10, 12, aka[5])
    cv.hline(7, 10, 13, brk[2])
    # Right steel angle-iron foot
    cv.hline(21, 22, 12, stl[4])
    cv.hline(21, 22, 13, stl[2])
    cv.px(23, 13, cha[2])

    return cv


# ---------------------------------------------------------------------------
# 5. wl-stall-a (48x48) — 고물 노점 A (방수포 지붕 + 상자 계산대 + 통조림·병)
# ---------------------------------------------------------------------------
def build_stall_a() -> Canvas:
    cv = Canvas(48, 48)
    ink = R["ink"]
    asph = R["asphalt"]
    wd = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    yel = R["yellow"]
    strw = R["straw"]
    mid = R["midori"]
    org = R["orange"]
    aka = R["aka"]
    rt = R["rooftile"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    fol = R["foliage"]
    gls = R["glass"]
    teal = R["teal"]
    kuro = R["kuro"]
    wht = R["white"]

    # Grounded contact shadow under counter & poles
    cv.hline(4, 44, 45, ink[0])
    cv.hline(5, 45, 46, ink[0])
    cv.hline(6, 43, 44, asph[0])

    # Dark back interior recess under canopy (x=7..40, y=19..28)
    for y in range(19, 29):
        for x in range(7, 41):
            cv.px(x, y, ink[0] if y < 23 else dwd[0])

    # Rear wooden poles (x=8..9 and x=38..39, set deeper/darker)
    for y in range(19, 28):
        cv.px(8, y, dwd[3])
        cv.px(9, y, dwd[1])
        cv.px(38, y, dwd[3])
        cv.px(39, y, dwd[1])

    # Back interior details:
    # 1) Warm glowing hanging salvage lantern at back-left (x=12..14, y=20..25)
    cv.px(13, 20, stl[3])
    cv.hline(12, 14, 21, cha[3])
    for ly in range(22, 25):
        cv.px(12, ly, org[4])
        cv.px(13, ly, yel[5])
        cv.px(14, ly, aka[5])
    cv.hline(12, 14, 25, cha[2])
    # 2) Back reserve shelf crate (x=25..36, y=21..27)
    for y in range(22, 27):
        cv.hline(25, 36, y, dwd[2] if y % 2 == 0 else dwd[3])
    cv.hline(25, 36, 21, wd[3])
    for cx in (27, 30, 33):
        cv.hline(cx, cx + 1, 19, stl[3])
        cv.hline(cx, cx + 1, 20, red[2] if cx != 30 else mid[3])

    # Front timber support poles (strictly vertical x=5..6 and x=41..42, y=18..44)
    for y in range(18, 45):
        cv.px(4, y, dwd[0])
        cv.px(5, y, ced[4] if y > 22 else dwd[2])
        cv.px(6, y, wd[2] if y > 22 else ink[0])
        cv.px(41, y, ced[3] if y > 22 else dwd[2])
        cv.px(42, y, wd[1] if y > 22 else ink[0])
        cv.px(43, y, dwd[0])
    cv.hline(5, 6, 24, cha[5])
    cv.hline(41, 42, 24, cha[5])

    # --- Orthographic 3/4 Canopy Roof (strictly vertical left/right edges x=4..43, y=3..21) ---
    # Zero 1-point trapezoid! Parallel left/right borders at x=4 and x=43.
    cv.hline(4, 43, 3, yel[0])
    for y in range(4, 17):
        cv.px(4, y, yel[0])
        cv.px(43, y, yel[0])
        for x in range(5, 43):
            sag = abs(((x - 5) % 13) - 6)
            shade = 4 if (y < 8 or sag >= 4) else (3 if y < 13 else 2)
            if x > 35 and y > 11:
                shade = max(1, shade - 1)
            c = yel[shade] if (x + y) % 5 != 0 else strw[shade]
            cv.px(x, y, c)
    cv.hline(5, 39, 4, yel[5])

    # Horizontal wooden cross-pole ends poking out 2px at top & front corners (non-boxy craft!)
    for py0 in (4, 16):
        cv.hline(2, 3, py0, ced[4])
        cv.hline(2, 3, py0 + 1, dwd[1])
        cv.hline(44, 45, py0, ced[3])
        cv.hline(44, 45, py0 + 1, dwd[0])

    # Stitched Olive Military Canvas Patch (x=25..37, y=5..11)
    for y in range(5, 12):
        for x in range(25, 38):
            c = mid[4] if (x + y) < 38 else mid[3]
            if x in (25, 37) or y in (5, 11):
                c = mid[2]
            cv.px(x, y, c)
    for sx in (27, 30, 33, 36):
        cv.px(sx, 5, strw[4])
        cv.px(sx, 11, strw[4])
    for sy in (7, 9):
        cv.px(25, sy, strw[4])
        cv.px(37, sy, strw[4])

    # Faded Rust-Orange Tarp Patch (x=8..16, y=9..14)
    for y in range(9, 15):
        for x in range(8, 17):
            cv.px(x, y, org[4] if y < 12 else org[3])
    cv.hline(8, 16, 14, org[1])
    cv.px(9, 9, strw[4])
    cv.px(14, 9, strw[4])
    cv.px(11, 14, strw[4])

    # Rafter rib highlights & corner rope lashings
    cv.vline(18, 4, 16, yel[5])
    cv.vline(19, 4, 16, yel[2])
    cv.vline(31, 4, 16, mid[5])
    cv.hline(4, 6, 16, cha[5])
    cv.hline(41, 43, 16, cha[5])

    # Front Valance / Ragged Hanging Tarp Skirt (x=4..43, y=17..21)
    cv.hline(4, 43, 17, yel[5])
    for x in range(4, 44):
        if x in (4, 43):
            cv.vline(x, 17, 20, yel[0])
            continue
        if x in (17, 30):
            max_y = 18
        elif x % 7 in (0, 3):
            max_y = 21
        elif x % 4 == 0:
            max_y = 19
        else:
            max_y = 20
        for y in range(18, max_y + 1):
            base = org[2] if 8 <= x <= 15 else (mid[2] if 26 <= x <= 36 else yel[2])
            if y == max_y:
                base = yel[0] if base == yel[2] else dwd[1]
            cv.px(x, y, base)

    # --- 3-Crate Salvage Counter (x=6..41, y=27..44) ---
    # 1) Left Wooden Shipping Crate (x=6..18, y=27..44)
    for y in range(27, 33):
        cv.hline(6, 18, y, ced[4] if y % 2 == 0 else fwd[4])
    cv.hline(6, 18, 27, dwd[2])
    cv.hline(7, 17, 28, ced[5])
    cv.hline(6, 18, 32, ced[5])
    cv.hline(6, 18, 33, dwd[1])
    for y in range(34, 45):
        for x in range(6, 19):
            if x in (6, 18) or y in (34, 44):
                cv.px(x, y, wd[2])
            elif x in (7, 17) or y in (35, 43):
                cv.px(x, y, fwd[3])
            else:
                cv.px(x, y, wd[3] if (x - 6) % 3 != 0 else wd[2])
    cv.line(8, 36, 16, 42, fwd[4])
    cv.line(8, 37, 16, 43, wd[1])

    # 2) Center Wide Dark-Wood Crate + Red-Brown Burlap Runner Cloth (x=19..32, y=28..44)
    for y in range(28, 34):
        cv.hline(19, 32, y, wd[4] if y < 32 else wd[5])
    cv.hline(19, 32, 28, dwd[2])
    for y in range(28, 34):
        cv.hline(21, 30, y, rt[4] if y < 31 else rt[3])
    cv.hline(21, 30, 33, aka[5])
    for x in range(21, 31):
        h_cloth = 36 if x % 3 != 0 else 35
        for y in range(34, h_cloth + 1):
            cv.px(x, y, rt[2] if y < h_cloth else rt[1])
        cv.px(x, h_cloth + 1, dwd[0])
    for y in range(34, 45):
        for x in range(19, 33):
            if cv.get(x, y) != CLEAR and y <= 37 and 21 <= x <= 30:
                continue
            if y in (34, 38, 41, 44):
                cv.px(x, y, dwd[1])
            else:
                cv.px(x, y, wd[3] if y % 3 == 0 else dwd[3])

    # 3) Right Corrugated Rusted Metal Ammo Crate (x=33..41, y=28..44)
    for y in range(28, 34):
        cv.hline(33, 41, y, stl[4] if y < 32 else stl[5])
    cv.hline(33, 41, 28, kuro[1])
    cv.px(38, 30, cha[3])
    cv.px(39, 30, cha[4])
    cv.hline(33, 41, 34, kuro[0])
    for y in range(35, 45):
        c_row = stl[1] if y % 2 == 0 else stl[3]
        for x in range(33, 42):
            c = c_row
            if x >= 39:
                c = stl[1] if c_row == stl[3] else kuro[1]
            cv.px(x, y, c)
    cv.hline(35, 37, 37, yel[4])
    cv.px(35, 38, yel[3])
    cv.px(39, 42, cha[3])
    cv.px(40, 43, cha[2])
    cv.px(34, 43, cha[3])
    cv.hline(5, 42, 44, dwd[0])

    # --- Scavenged Provisions Display on Countertop (planted solidly on tabletop!) ---
    def draw_can(cx: int, cy: int, label_ramp: list[tuple[int, int, int, int]]) -> None:
        cv.hline(cx, cx + 2, cy, stl[6])
        cv.px(cx + 2, cy, stl[4])
        cv.px(cx, cy + 1, label_ramp[4])
        cv.px(cx + 1, cy + 1, label_ramp[3])
        cv.px(cx + 2, cy + 1, label_ramp[1])
        cv.px(cx, cy + 2, label_ramp[3])
        cv.px(cx + 1, cy + 2, wht[4])
        cv.px(cx + 2, cy + 2, label_ramp[1])
        cv.hline(cx, cx + 2, cy + 3, dwd[1])

    # Left crate cans (sitting cleanly on y=28..31 tabletop with 1 stacked top can)
    draw_can(7, 27, red)
    draw_can(11, 28, mid)
    draw_can(15, 27, red)
    draw_can(9, 24, org)

    # Center burlap cloth: Cluster of 3 distinct glass bottles + ration tin
    # Tall green glass bottle (x=22..24, y=23..31)
    cv.px(23, 23, wht[5])
    cv.px(23, 24, fol[5])
    cv.px(23, 25, fol[4])
    for by in range(26, 31):
        cv.px(22, by, fol[5] if by < 29 else fol[4])
        cv.px(23, by, fol[3])
        cv.px(24, by, fol[1])
    cv.px(22, 27, wht[6])
    cv.hline(22, 24, 31, dwd[0])

    # Squat amber bottle (x=26..28, y=25..31)
    cv.px(27, 25, yel[5])
    cv.px(27, 26, cha[5])
    for by in range(27, 31):
        cv.px(26, by, cha[6])
        cv.px(27, by, cha[4])
        cv.px(28, by, cha[2])
    cv.px(26, 28, wht[5])
    cv.hline(26, 28, 31, dwd[0])

    # Clear-blue water bottle (x=20..21, y=26..31)
    cv.px(20, 26, red[4])
    for by in range(27, 31):
        cv.px(20, by, gls[6])
        cv.px(21, by, gls[3])
    cv.hline(20, 21, 31, dwd[0])

    # Flat teal sardine/ration tin (x=28..30, y=30..32)
    cv.hline(28, 30, 30, stl[5])
    cv.hline(28, 30, 31, teal[3])
    cv.hline(28, 30, 32, dwd[0])

    # Right metal crate: Wooden tray with ration cans (x=34..40, y=26..32)
    cv.hline(34, 40, 29, cha[4])
    cv.hline(34, 40, 30, cha[3])
    cv.hline(34, 40, 31, cha[1])
    draw_can(34, 26, yel)
    draw_can(38, 26, red)

    return cv


# ---------------------------------------------------------------------------
# 6. wl-stall-b (48x48) — 고물 노점 B (기운 파란 방수포 + 고철·통조림·병·전선·녹슨 통)
# ---------------------------------------------------------------------------
def build_stall_b() -> Canvas:
    cv = Canvas(48, 48)
    ink = R["ink"]
    asph = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kuro = R["kuro"]
    conc = R["concrete"]
    blu = R["blue"]
    nav = R["navy"]
    tile = R["tile"]
    kin = R["kinari"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    teal = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded contact shadow under cinderblock workbench + right round oil drum
    cv.hline(4, 34, 45, ink[0])
    cv.hline(5, 35, 46, ink[0])
    cv.ellipse_fill(40.5, 44.5, 5.5, 2.2, ink[0])

    # Dark back interior recess under canopy (x=6..41, y=19..29)
    for y in range(19, 30):
        for x in range(6, 42):
            cv.px(x, y, ink[0] if y < 23 else asph[0])

    # Back interior rusted mesh rack with hanging wrenches & cog (x=10..26, y=20..27)
    for y in range(20, 27):
        for x in range(10, 27):
            if (x + y) % 2 == 0:
                cv.px(x, y, stl[1])
    cv.vline(13, 21, 25, stl[4])
    cv.px(12, 21, stl[5])
    cv.px(14, 21, stl[4])
    cv.vline(17, 21, 24, stl[4])
    cv.ellipse_fill(22.0, 23.0, 2.0, 2.0, cha[3])
    cv.px(22, 23, ink[0])

    # Iron pipe support frame poles (strictly vertical front-left x=4..5; right pipe behind drum x=42..43)
    for y in range(18, 45):
        cv.px(3, y, kuro[0])
        cv.px(4, y, stl[4] if y > 21 else stl[1])
        cv.px(5, y, stl[2] if y > 21 else ink[0])
        if y % 6 == 0:
            cv.px(4, y, cha[4])
    for y in range(18, 27):
        cv.px(42, y, cha[3])
        cv.px(43, y, cha[1])
        cv.px(44, y, kuro[0])

    # Hanging coil of copper/red wire from right eave hook (x=37..41, y=19..24 — clear gap above drum!)
    cv.px(39, 18, stl[4])
    for wx, wy, wc in [
        (38, 19, cha[5]), (40, 19, cha[4]), (37, 20, cha[6]), (41, 20, cha[3]),
        (37, 21, cha[5]), (41, 21, red[3]), (38, 22, red[4]), (40, 22, cha[4]),
        (39, 22, red[4]),
    ]:
        cv.px(wx, wy, wc)

    # --- Asymmetric Patched Blue Tarp + Corrugated Tin Roof (strictly orthographic vertical sides!) ---
    # Section 1 (Left-Center x=3..31, y=3..17): Patched blue poly-tarp 3/4 top plane
    cv.hline(3, 31, 3, nav[0])
    for y in range(4, 17):
        cv.px(3, y, nav[0])
        for x in range(4, 32):
            wave = (x + y * 2) % 7
            if wave in (0, 1) and y < 14:
                c = blu[4]
            elif wave == 2:
                c = blu[5] if y < 9 else blu[3]
            elif wave in (5, 6):
                c = blu[2]
            else:
                c = blu[3]
            cv.px(x, y, c)

    # Weathered darker navy/slate tarpaulin patch (x=8..17, y=6..11) + stitched grey tape border
    for y in range(6, 12):
        for x in range(8, 18):
            if x in (8, 17) or y in (6, 11):
                c = tile[4] if (x + y) % 2 == 0 else nav[2]  # stitched seam
            else:
                c = tile[3] if y < 9 else tile[2]
            cv.px(x, y, c)
    # Small duct-tape repair strip over a tear at (x=21..25, y=10..12)
    cv.hline(21, 25, 10, kin[4])
    cv.hline(21, 25, 11, kin[3])

    # Blue tarp ragged front valance (x=3..30, y=17..21) — rolled/tied up around x=19..24
    cv.hline(3, 30, 17, blu[5])
    for x in range(3, 31):
        if x == 3:
            cv.vline(3, 17, 20, nav[0])
            continue
        if 19 <= x <= 24:
            max_y = 18
        elif x % 5 == 0:
            max_y = 21
        else:
            max_y = 20
        for y in range(18, max_y + 1):
            cv.px(x, y, blu[2] if y < max_y else nav[0])
    cv.vline(19, 16, 19, aka[5])
    cv.vline(24, 16, 19, aka[5])

    # Section 2 (Right Overlap x=30..44, y=4..18): Rusted corrugated tin roof sheet (orthographic!)
    cv.hline(30, 44, 4, kuro[0])
    for y in range(5, 18):
        cv.px(30, y, kuro[1])
        cv.px(44, y, kuro[0])
        for x in range(31, 44):
            rib = (x - 31) % 3
            if rib == 0:
                c = stl[5] if y < 12 else stl[4]
            elif rib == 1:
                c = ibu[3]
            else:
                c = stl[2]
            if (x * 3 + y * 5) % 11 in (0, 1) or (x > 38 and y > 11):
                c = cha[4] if rib == 0 else cha[2]
            cv.px(x, y, c)
    # Jagged toothed corrugated front eave (y=18..19)
    for x in range(30, 45):
        rib = (x - 30) % 3
        cv.px(x, 18, stl[5] if rib == 0 else cha[2])
        if rib != 2:
            cv.px(x, 19, kuro[0])

    # --- Left-Center Heavy Scrap-Door Workbench on Cinderblocks (x=4..34, y=28..44) ---
    for y in range(28, 34):
        for x in range(4, 35):
            c = ibu[4] if (x + y) < 42 else ibu[3]
            if y == 28:
                c = kuro[1]
            elif y == 29:
                c = stl[5]
            cv.px(x, y, c)
    # Hazard yellow/black front edge trim along workbench lip (y=34)
    for x in range(4, 35):
        cv.px(x, 34, yel[4] if (x // 2) % 2 == 0 else kuro[1])
    cv.hline(4, 34, 35, ink[0])

    # Left & Right Cinderblock Pillars (x=5..11 and x=28..34, y=36..44)
    for px0 in (5, 28):
        for y in range(36, 45):
            for x in range(px0, px0 + 7):
                c = conc[3] if x < px0 + 4 else conc[2]
                if y in (36, 40, 44):
                    c = conc[1]
                cv.px(x, y, c)
        for hy in (38, 42):
            cv.px(px0 + 2, hy, ink[0])
            cv.px(px0 + 4, hy, ink[0])

    # Open under-counter middle bay (x=12..27, y=36..44) stuffed with salvage crate & wheel
    for y in range(36, 45):
        cv.hline(12, 27, y, ink[0] if y < 38 else asph[0])
    for y in range(39, 45):
        for x in range(13, 23):
            cv.px(x, y, teal[2] if (x in (13, 22) or y in (39, 44)) else teal[1])
    cv.hline(14, 21, 38, cha[4])
    cv.px(16, 37, stl[4])
    cv.px(19, 37, cha[5])
    cv.ellipse_fill(25.0, 41.0, 2.2, 2.8, asph[3])
    cv.px(25, 41, stl[4])

    # --- Right Rusted 55-Gallon Oil Drum (x=35..45, y=26..44) ---
    # 5px 3/4 Elliptical Barrel Top Cap (y=26..30) — clean & unobstructed!
    cv.ellipse_fill(40.0, 28.0, 5.2, 2.4, kuro[0])
    cv.ellipse_fill(40.0, 28.0, 4.4, 1.8, cha[4])
    cv.hline(37, 43, 27, aka[4])
    cv.hline(37, 42, 28, cha[2])
    cv.px(38, 28, stl[6])         # crisp shiny bung plug
    cv.px(42, 28, ink[0])         # small dark oil vent hole
    cv.hline(37, 43, 30, aka[5])  # front elliptical rim highlight

    # Cylindrical Barrel Body (x=35..45, y=30..44)
    for y in range(30, 45):
        xl, xr = (36, 44) if y == 44 else (35, 45)
        for x in range(xl, xr + 1):
            dx = x - 35
            if dx == 0:
                c = kuro[0]
            elif dx in (1, 2):
                c = aka[4]
            elif dx in (3, 4):
                c = cha[4]
            elif dx in (5, 6, 7):
                c = cha[3]
            elif dx in (8, 9):
                c = cha[1]
            else:
                c = kuro[0]
            if 35 <= y <= 38 and 0 < dx < 10:
                c = yel[4] if dx in (1, 2, 3) else (yel[3] if dx < 7 else yel[1])
                if (x + y) % 4 == 0:
                    c = cha[3]
            if y in (34, 39) and 0 < dx < 10:
                c = aka[5] if dx < 5 else cha[2]
            cv.px(x, y, c)
    cv.hline(36, 44, 44, kuro[0])

    # --- Scrap Parts, Cans, Bottles & Draping Wires on Workbench ---
    # 1) Car battery on left (x=6..11, y=25..31)
    cv.hline(6, 11, 26, kuro[4])
    cv.hline(6, 11, 27, kuro[3])
    cv.px(7, 25, red[4])
    cv.px(10, 25, blu[4])
    for y in range(28, 32):
        cv.hline(6, 11, y, kuro[1] if y < 31 else ink[0])
    cv.hline(7, 10, 29, yel[4])

    # 2) Red metal toolbox beside battery (x=12..17, y=26..31)
    cv.hline(12, 17, 26, red[4])
    cv.hline(12, 17, 27, red[5])
    cv.hline(14, 15, 25, stl[4])
    for y in range(28, 31):
        cv.hline(12, 17, y, red[2])
    cv.hline(12, 17, 31, ink[0])
    cv.px(14, 29, yel[5])

    # 3) Salvaged steel gear + tin cans + glass bottles (x=18..33)
    cv.hline(19, 22, 30, stl[5])
    cv.hline(18, 23, 31, stl[4])
    cv.px(20, 31, ink[0])
    cv.hline(19, 22, 32, kuro[1])

    for cx, cy, cr in [(20, 25, red), (23, 26, aka)]:
        cv.hline(cx, cx + 2, cy, stl[6])
        cv.hline(cx, cx + 2, cy + 1, cr[4])
        cv.hline(cx, cx + 2, cy + 2, cr[2])
        cv.px(cx + 1, cy + 1, yel[5])

    # Tall teal bottle + small glass jar
    cv.px(30, 24, wht[5])
    cv.px(30, 25, teal[4])
    for by in range(26, 31):
        cv.px(29, by, teal[5])
        cv.px(30, by, teal[3])
        cv.px(31, by, teal[1])
    cv.px(29, 27, wht[6])
    cv.hline(29, 31, 31, ink[0])

    cv.hline(32, 33, 27, stl[5])
    for by in range(28, 31):
        cv.px(32, by, gls[6])
        cv.px(33, by, gls[3])
    cv.hline(32, 33, 31, ink[0])

    # 4) Coiled blue & copper wires draping over workbench front edge (x=24..28, y=31..38)
    for wx, wy, wc in [
        (25, 31, cha[5]), (26, 31, blu[4]), (27, 32, cha[6]), (25, 32, blu[4]),
        (24, 33, cha[5]), (26, 33, cha[5]), (27, 34, blu[4]),
        (24, 35, cha[4]), (25, 36, cha[5]), (26, 37, cha[4]), (27, 36, blu[3]), (27, 35, blu[4]),
    ]:
        cv.px(wx, wy, wc)

    return cv


# ---------------------------------------------------------------------------
# 7. wl-tyres (16x16) — 쌓인 타이어 (헌 타이어 더미)
# ---------------------------------------------------------------------------
def build_tyres() -> Canvas:
    cv = Canvas(16, 16)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    pave = R["pavement"]
    soil = R["soil"]

    # Grounded lower-right contact shadow
    cv.hline(3, 14, 14, ink[0])
    cv.hline(5, 13, 15, ink[0])
    cv.px(15, 13, ink[0])

    # Tyre 1 (Bottom tyre: x=2..14, y=10..14)
    for y in range(11, 14):
        xl = 3 if y == 13 else 2
        xr = 13 if y == 13 else 14
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                c = kuro[0]
            elif x <= 5:
                c = kuro[4] if x % 2 == 0 else asph[3]
            elif x <= 10:
                c = asph[3] if x % 2 == 0 else asph[1]
            else:
                c = kuro[1]
            cv.px(x, y, c)
    cv.px(4, 13, soil[3])
    cv.px(5, 13, soil[2])
    cv.hline(2, 13, 10, ink[0])  # crisp horizontal separation groove above bottom tyre!

    # Tyre 2 (Middle tyre shifted 1px left: x=1..13, y=7..10)
    for y in range(7, 10):
        xl, xr = (2, 12) if y == 7 else (1, 13)
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                c = kuro[0]
            elif x <= 4:
                c = pave[3] if y == 8 else kuro[4]
            elif x <= 9:
                c = asph[3] if x % 2 == 1 else kuro[2]
            else:
                c = asph[1]
            cv.px(x, y, c)

    # Tyre 3 (Top tyre: x=2..14, y=1..8 — 8px tall 3/4 elliptical rubber donut!)
    for y in range(1, 9):
        for x in range(2, 15):
            nx = (x - 8.0) / 6.2
            ny = (y - 4.4) / 3.6
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            inx = (x - 8.0) / 2.8
            iny = (y - 4.2) / 1.4
            ir2 = inx * inx + iny * iny
            if ir2 <= 1.0:
                cv.px(x, y, asph[2] if (y == 5 and 7 <= x <= 9) else ink[0])
            elif r2 > 0.75:
                if y >= 7:
                    cv.px(x, y, ink[0])  # crisp shadow groove separating top tyre from middle tyre
                elif x <= 4 and y <= 4:
                    cv.px(x, y, kuro[1])
                else:
                    cv.px(x, y, kuro[0])
            else:
                rib = (x + y) % 3 == 0
                if x + y <= 10:
                    c = kuro[6] if not rib else kuro[4]
                elif x + y <= 14:
                    c = kuro[4] if not rib else asph[2]
                else:
                    c = asph[2] if not rib else kuro[1]
                cv.px(x, y, c)

    cv.px(5, 2, pave[4])
    cv.px(6, 2, kuro[6])
    cv.px(4, 3, kuro[6])
    cv.px(11, 5, soil[3])

    return cv


# ---------------------------------------------------------------------------
# 8. wl-wash-line (48x32) — 넝마 빨랫줄 (장대 둘 사이 처진 줄 + 바랜 넝마 + 양동이)
# ---------------------------------------------------------------------------
def build_wash_line() -> Canvas:
    cv = Canvas(48, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    wd = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stn = R["stone"]
    brk = R["brick"]
    strw = R["straw"]
    cha = R["cha"]
    aka = R["aka"]
    rt = R["rooftile"]
    mid = R["midori"]
    moss = R["moss"]
    tile = R["tile"]
    kaw = R["kawara"]
    kin = R["kinari"]
    crm = R["cream"]
    soil = R["soil"]
    stl = R["steel"]
    gls = R["glass"]
    kuro = R["kuro"]

    # Discontinuous 3/4 ground shadows anchoring posts, wash tub, and hanging rags
    cv.hline(2, 17, 28, ink[0])
    cv.hline(4, 16, 29, ink[0])
    cv.hline(11, 15, 27, asph[0])
    cv.hline(18, 25, 28, ink[0])
    cv.hline(28, 34, 28, ink[0])
    cv.hline(36, 39, 27, asph[0])
    cv.hline(39, 46, 28, ink[0])
    cv.hline(40, 45, 29, ink[0])

    # Left Pole Base Stones & Diagonal Timber Brace (x=2..8, y=14..27)
    cv.line(5, 14, 2, 27, wd[3])
    cv.line(5, 15, 3, 27, dwd[0])
    cv.hline(4, 8, 25, stn[4])
    cv.hline(3, 8, 26, stn[3])
    cv.hline(3, 8, 27, stn[1])

    # Left Timber Pole with Forked Top Cross-Peg (x=5..6, y=3..27)
    for y in range(3, 27):
        cv.px(4, y, dwd[0] if y > 5 else CLEAR)
        cv.px(5, y, ced[4] if y % 4 != 0 else ced[3])
        cv.px(6, y, wd[2])
        cv.px(7, y, dwd[0] if y > 5 and y < 25 else CLEAR)
    cv.hline(4, 7, 4, ced[5])
    cv.hline(4, 7, 5, wd[2])
    cv.px(5, 3, ced[5])
    cv.px(6, 3, dwd[1])

    # Galvanized Rusted Round Wash Tub on Ground beside Left Pole (x=8..16, y=21..28)
    # Round 4px 3/4 Elliptical Top showing soapy water inside metal rim (y=21..24)
    cv.hline(10, 14, 21, stl[5])
    cv.px(9, 22, stl[5])
    cv.hline(10, 14, 22, gls[5])
    cv.px(11, 22, gls[6])
    cv.px(15, 22, stl[3])
    cv.px(9, 23, stl[4])
    cv.hline(10, 14, 23, gls[3])
    cv.px(15, 23, stl[2])
    cv.hline(10, 14, 24, stl[6])  # curved front rim
    cv.px(8, 22, kuro[1])
    cv.px(8, 23, kuro[1])
    cv.px(16, 22, kuro[0])
    cv.px(16, 23, kuro[0])
    # Tapered round metal tub body (y=25..27)
    for y, xl, xr in [(25, 9, 15), (26, 9, 15), (27, 10, 14)]:
        cv.px(xl - 1, y, kuro[1])
        for x in range(xl, xr + 1):
            c = stl[4] if x == xl else (stl[3] if x <= xr - 2 else stl[1])
            if y == 26 and x == 13:
                c = cha[3]
            cv.px(x, y, c)
        cv.px(xr + 1, y, kuro[0])

    # Right Timber Pole + Outer Rope Guy-Line & Peg (x=39..46, y=3..28)
    cv.line(42, 6, 45, 25, strw[2])
    cv.vline(45, 24, 27, ced[4])
    cv.vline(46, 25, 27, dwd[0])
    cv.hline(39, 43, 25, stn[4])
    cv.hline(39, 41, 26, brk[4])
    cv.hline(39, 43, 27, stn[1])
    for y in range(4, 27):
        cv.px(40, y, dwd[0] if y > 6 and y < 25 else CLEAR)
        cv.px(41, y, ced[4])
        cv.px(42, y, wd[1])
        cv.px(43, y, dwd[0] if y > 6 and y < 25 else CLEAR)
    cv.hline(40, 43, 5, cha[5])
    cv.px(41, 3, ced[5])
    cv.px(42, 3, wd[2])

    # Sagging Catenary Clothesline Cord (x=6..41, y=5..9)
    def rope_y(x: int) -> int:
        u = (x - 23.5) / 17.5
        return int(round(9.0 - 4.0 * (u * u)))

    for x in range(6, 42):
        ry = rope_y(x)
        cv.px(x, ry, strw[4])
        if x % 6 == 0:
            cv.px(x, ry + 1, strw[1])

    # --- 4 Distinct Tattered Wasteland Garments Hanging on Line ---
    # Garment 1 (x=10..15, y=7..18): Faded terracotta/rust rag towel with crisp shadow edge
    for x in range(10, 16):
        top_y = rope_y(x)
        bot_y = [17, 18, 18, 16, 18, 17][x - 10]
        for y in range(top_y + 1, bot_y + 1):
            dx = x - 10
            if dx == 0:
                c = rt[4]
            elif dx in (1, 2):
                c = rt[5] if y < 13 else rt[4]
            elif dx == 3:
                c = rt[2]
            elif dx == 4:
                c = rt[3]
            else:
                c = rt[0]
            if y == bot_y:
                c = rt[0]
            cv.px(x, y, c)
    cv.px(12, 13, CLEAR)
    cv.px(11, rope_y(11) - 1, cha[6])
    cv.px(14, rope_y(14) - 1, cha[6])

    # Garment 2 (x=17..25, y=9..23): Bleached olive survivor tunic with sleeves & brown patch
    for x in range(17, 26):
        top_y = rope_y(x) + 1
        if x in (17, 18):
            sy0, sy1 = top_y + 1, 16 if x == 17 else 17
        elif x in (24, 25):
            sy0, sy1 = top_y + 1, 17 if x == 24 else 15
        else:
            sy0 = top_y + (1 if x == 21 else 0)
            sy1 = [22, 23, 21, 23, 22][x - 19]
        for y in range(sy0, sy1 + 1):
            if x <= 19:
                c = mid[5] if y < 16 else mid[4]
            elif x == 21:
                c = mid[2]
            elif x <= 23:
                c = mid[4] if y < 17 else mid[3]
            else:
                c = mid[2]
            if x == 17:
                c = mid[2]
            elif x == 25 or y == sy1:
                c = mid[0]
            cv.px(x, y, c)
    for py in range(14, 17):
        cv.px(22, py, cha[4])
        cv.px(23, py, cha[3])
    cv.px(20, 19, moss[2])
    cv.px(19, rope_y(19) - 1, aka[5])
    cv.px(23, rope_y(23) - 1, cha[6])

    # Garment 3 (x=27..33, y=9..24): Faded slate-blue patched trousers (split into 2 legs!)
    for x in range(27, 34):
        top_y = rope_y(x) + 1
        for y in range(top_y, 25):
            if x == 30 and y >= 15:
                continue
            max_leg_y = 24 if x in (28, 32) else (23 if x in (27, 29, 31) else 22)
            if y > max_leg_y:
                continue
            if x in (27, 31):
                c = tile[5] if y < 17 else tile[4]
            elif x in (28, 32):
                c = tile[4] if y < 19 else tile[3]
            else:
                c = tile[1] if x in (29, 33) else tile[2]
            if y == top_y:
                c = kaw[2]
            elif y == max_leg_y or x == 33:
                c = tile[0]
            cv.px(x, y, c)
    for py in range(17, 20):
        cv.px(28, py, kin[4])
        cv.px(29, py, kin[3])
    cv.px(28, rope_y(28) - 1, cha[6])
    cv.px(32, rope_y(32) - 1, cha[6])

    # Garment 4 (x=35..39, y=7..18): Dirty ash-white bandage/cloth strip swaying right
    for y in range(rope_y(36) + 1, 19):
        sway = 1 if y >= 14 else 0
        xl = 35 + sway
        xr = 38 + sway
        if y == 18:
            xr -= 1
        for x in range(xl, xr + 1):
            if x == xl:
                c = crm[5]
            elif x == xr or y == 18:
                c = kin[0]
            else:
                c = kin[4] if y < 13 else kin[3]
            cv.px(x, y, c)
    cv.px(37, 12, soil[3])
    cv.px(37, 13, soil[4])
    cv.px(36, rope_y(36) - 1, cha[6])
    cv.px(38, rope_y(38) - 1, aka[5])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "wl-rubble-pile": build_rubble_pile,
        "wl-scrap-heap": build_scrap_heap,
        "wl-sign-blank": build_sign_blank,
        "wl-solar-scrap": build_solar_scrap,
        "wl-stall-a": build_stall_a,
        "wl-stall-b": build_stall_b,
        "wl-tyres": build_tyres,
        "wl-wash-line": build_wash_line,
    }
    for name, fn in builders.items():
        cv = fn()
        out_path = OUT_DIR / f"{name}.png"
        cv.save(out_path)
        print(f"Generated {out_path.name} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
