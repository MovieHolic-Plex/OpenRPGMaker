#!/usr/bin/env python3
"""Bespoke gold-standard pixel-art generator for micro-batch sf_station-b06 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (locked, pv=0, av=0, pure_black=0).
Each sprite is individually crafted with custom silhouette, 3/4 orthographic top-down depth,
upper-left directional lighting, rich sci-fi surface detail, and grounded contact shadows.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "sf_station-b06_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            v = h.lstrip("#")
            cols.append((int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255))
        ramps[name] = cols
    return ramps


class Canvas:
    """Thin pixel-accurate drawing helper (no generic box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. sf-shower-pod (16x32) — Hygiene capsule shower pod with overhead diffuser,
#    frosted glass door, smooth cascading water streams, and grated drain pan
# ---------------------------------------------------------------------------
def draw_sf_shower_pod(R: dict) -> Canvas:
    c = Canvas(16, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    GL = R["glass"]
    TL = R["teal"]
    KR = R["kuro"]
    RD = R["red"]
    BL = R["blue"]

    # Ground contact shadow (shifted right-bottom)
    c.hline(3, 14, 30, KR[0])
    c.hline(12, 14, 29, KR[0])

    # Rounded capsule top dome (y=1..7, 6px deep visible 3/4 top surface)
    c.hline(5, 10, 1, ST[1])
    c.hline(3, 12, 2, ST[1])
    c.hline(4, 11, 2, W[5])
    c.hline(5, 8, 2, W[6])

    for y in range(3, 7):
        c.set(2, y, ST[1])
        c.set(3, y, W[6] if y <= 4 else W[5])
        c.hline(4, 9, y, W[5] if y <= 4 else CW[4])
        c.hline(10, 11, y, CW[3])
        c.set(12, y, CW[2])
        c.set(13, y, ST[0])

    # Recessed overhead rain-shower head / diffuser disc on top plane (x=5..10, y=3..5)
    c.hline(6, 9, 3, ST[2])
    c.hline(5, 10, 4, ST[1])
    c.hline(6, 9, 4, TL[3])
    c.set(6, 4, TL[5])
    c.set(7, 4, W[6])
    c.hline(6, 9, 5, ST[3])
    c.set(11, 6, TL[5])  # status LED

    # Curved front dome lip (y=7) & overhang shadow (y=8)
    c.set(2, 7, ST[1])
    c.hline(3, 8, 7, W[6])
    c.hline(9, 11, 7, CW[4])
    c.set(12, 7, CW[2])
    c.set(13, 7, ST[0])

    c.set(2, 8, ST[1])
    c.hline(3, 12, 8, ST[1])
    c.hline(4, 11, 8, GL[0])
    c.set(13, 8, ST[0])

    # Vertical chamber body (y=9..24): left/right curved alloy pillars + frosted glass bay
    for y in range(9, 25):
        c.set(2, y, ST[1])
        c.set(3, y, W[5] if y < 19 else CW[4])
        c.set(12, y, CW[2] if y < 19 else CW[1])
        c.set(13, y, ST[0])
        # Smooth semi-transparent glass chamber gradient
        c.set(4, y, GL[3] if y < 18 else GL[2])
        c.hline(5, 8, y, GL[2])
        c.hline(9, 10, y, GL[1])
        c.set(11, y, GL[0])

    # Internal ceiling shower nozzle head (y=9..10)
    c.hline(6, 9, 9, ST[4])
    c.hline(7, 8, 9, ST[6])
    c.hline(6, 9, 10, ST[3])

    # Clean, graceful vertical water spray lines & soft mist behind glass
    for y in range(11, 23):
        if y % 3 != 2:
            c.set(6, y, GL[5] if y % 2 == 0 else GL[4])
        if (y + 1) % 3 != 2:
            c.set(8, y, GL[5] if y % 3 == 0 else GL[4])
        if (y + 2) % 4 != 0:
            c.set(9, y, GL[3])
    # Selective crisp water droplet glints (not noisy)
    for gx, gy in ((6, 12), (8, 14), (7, 18), (6, 21), (9, 19)):
        c.set(gx, gy, GL[6])
    c.set(7, 11, W[6])
    c.set(6, 15, W[6])

    # Frosted horizontal glass seal band & chrome vertical door handle
    c.hline(4, 11, 16, GL[3])
    c.set(4, 16, GL[5])
    c.set(10, 15, ST[5])
    c.set(10, 16, W[6])
    c.set(10, 17, ST[4])

    # Soft steam/splash condensation at bottom of glass door (y=23..24)
    c.hline(4, 10, 23, GL[3])
    c.hline(4, 11, 24, GL[4])
    c.set(6, 24, GL[6])
    c.set(8, 23, GL[5])

    # Exterior mixer control panel on right pillar (x=12, y=13..16)
    c.set(12, 13, KR[1])
    c.set(12, 14, RD[4])  # hot
    c.set(12, 15, BL[4])  # cold
    c.set(12, 16, KR[1])

    # Flared drainage pan & grated drain base (y=25..29)
    c.set(2, 25, ST[1])
    c.hline(3, 12, 25, CW[4])
    c.set(13, 25, ST[0])
    for gx in range(5, 11):
        c.set(gx, 25, ST[0] if gx % 2 == 1 else ST[3])

    c.set(1, 27, ST[1])
    c.set(1, 28, ST[1])
    c.set(2, 26, ST[1])
    c.hline(3, 9, 26, W[5])
    c.hline(10, 12, 26, CW[3])
    c.set(13, 26, ST[0])

    c.hline(2, 8, 27, CW[3])
    c.hline(9, 12, 27, CW[2])
    c.set(13, 27, ST[0])

    c.hline(2, 12, 28, ST[2])
    c.set(4, 28, TL[4])
    c.set(9, 28, ST[0])
    c.set(10, 28, ST[0])
    c.set(13, 28, ST[0])

    c.hline(2, 12, 29, ST[0])
    return c


# ---------------------------------------------------------------------------
# 2. sf-shuttle (80x64) — Landed 3/4 space shuttle with streamlined nose-to-
#    canopy profile, swept far & near delta wings, dorsal EVA ring & radiators,
#    tail fin, twin plasma thruster pods, and 3 hydraulic landing gears
# ---------------------------------------------------------------------------
def draw_sf_shuttle(R: dict) -> Canvas:
    c = Canvas(80, 64)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    GL = R["glass"]
    TL = R["teal"]
    OR = R["orange"]
    RD = R["red"]
    KR = R["kuro"]

    # 1) Shaped aerodynamic ground drop shadow (y=48..58)
    shadow_spans = [
        (48, 60, 74),
        (49, 16, 75),
        (50, 10, 74),
        (51, 8, 72),
        (52, 9, 70),
        (53, 12, 68),
        (54, 15, 66),
        (55, 28, 65),
        (56, 34, 63),
        (57, 40, 60),
        (58, 45, 56),
    ]
    for sy, x0, x1 in shadow_spans:
        c.hline(x0, x1, sy, KR[0])

    # 2) Far/Port swept delta wing peeking behind dorsal spine (x=34..52, y=10..16)
    for y in range(10, 17):
        t = (y - 10) / 6.0
        lx = int(round(46 - 12 * t))
        rx = int(round(50 + 2 * t))
        c.set(lx, y, KR[1])
        c.set(lx + 1, y, KR[2])
        for wx in range(lx + 2, rx):
            c.set(wx, y, CW[4] if y < 13 else CW[3])
        c.set(rx, y, ST[1])
    c.hline(46, 50, 10, KR[1])
    c.hline(45, 49, 12, OR[3])
    c.set(47, 10, RD[4])  # port wingtip red strobe

    # 3) Swept vertical dorsal tail stabilizer fin (x=54..72, y=4..20)
    for y in range(4, 20):
        t = (y - 4) / 15.0
        lx = int(round(62 - 8 * t))
        rx = int(round(69 + 3 * t))
        c.set(lx, y, KR[1])
        c.set(lx + 1, y, KR[2])
        for x in range(lx + 2, rx):
            col = W[6] if x < lx + 5 else (W[5] if x < rx - 3 else CW[3])
            c.set(x, y, col)
        c.set(rx, y, ST[1])
        if y >= 7:
            c.set(rx - 3, y, ST[2])
    c.hline(62, 69, 4, KR[1])
    for y, x0, x1 in [(8, 61, 67), (9, 60, 67), (10, 60, 68), (11, 59, 64)]:
        c.hline(x0, x1, y, OR[4] if y < 10 else OR[3])
    c.set(68, 5, TL[5])

    # 4) Twin rear orbital engine pods & thruster bells (x=64..77, y=19..41)
    for y in range(19, 29):
        c.hline(66, 71, y, ST[4] if y < 23 else ST[2])
        c.hline(72, 75, y, KR[2] if y < 24 else KR[1])
        c.set(76, y, KR[0])
    c.hline(67, 75, 19, ST[1])
    c.vline(73, 20, 27, ST[4])
    c.vline(75, 21, 26, TL[3])
    c.set(75, 23, TL[5])

    for y in range(26, 42):
        bell_r = 77 if 29 <= y <= 39 else 76
        c.hline(64, 70, y, CW[4] if y < 31 else (CW[2] if y < 37 else ST[1]))
        c.hline(71, bell_r - 1, y, ST[4] if y < 31 else (ST[2] if y < 37 else KR[1]))
        c.set(bell_r, y, KR[0])
    c.hline(65, 76, 26, ST[1])
    c.hline(65, 76, 41, KR[0])
    c.vline(72, 27, 40, ST[5])
    c.vline(74, 28, 39, KR[2])
    c.vline(76, 30, 38, TL[3])
    c.vline(76, 32, 36, TL[5])

    # 5) Main Fuselage with smooth continuous nose-to-cockpit-to-dorsal spine (x=3..67)
    def nose_top(x: int) -> int:
        if x <= 4:
            return 33
        if x <= 7:
            return 30 - (x - 5)  # 30, 29, 28
        if x <= 19:
            # Smooth convex curve from (8,27) up to dorsal brow (20,17)
            t = (x - 8) / 12.0
            return int(round(27 - 10 * (t ** 0.85)))
        if x < 62:
            return 17
        return int(round(17 + 2 * ((x - 62) / 5.0)))

    def nose_bot(x: int) -> int:
        if x <= 5:
            return 36 + (x - 3)  # 36..38
        if x < 18:
            t = (x - 6) / 12.0
            return int(round(39 + 5 * (t ** 0.8)))
        if x < 62:
            return 44
        return int(round(44 - 2 * ((x - 62) / 5.0)))

    for x in range(3, 68):
        y_top = nose_top(x)
        y_bot = nose_bot(x)
        c.set(x, y_top, ST[1] if x >= 9 else KR[0])
        span = max(1, y_bot - y_top)
        for y in range(y_top + 1, y_bot):
            rel = (y - y_top) / span
            if x < 9:
                col = KR[3] if rel < 0.35 else (KR[2] if rel < 0.7 else KR[1])
            elif rel < 0.16:
                col = W[5]
            elif rel < 0.38:
                col = W[6]
            elif rel < 0.48:
                col = CW[4]
            elif rel < 0.53:
                col = W[6]
            elif rel < 0.72:
                col = CW[3]
            elif rel < 0.85:
                col = CW[2]
            else:
                col = KR[2] if (x + y) % 3 != 0 else KR[1]
            c.set(x, y, col)
        if 4 <= x <= 7:
            c.set(x, y_top + 2, ST[4])
        c.set(x, y_bot, KR[0])

    # Dorsal structural hull seams, circular EVA docking hatch, & radiator bays
    for sx in (29, 40, 51, 61):
        c.vline(sx, 18, 28, CW[2])
        c.vline(sx, 30, 39, CW[1])

    c.hline(33, 37, 19, ST[3])
    c.hline(32, 38, 20, ST[2])
    c.hline(33, 37, 20, CW[5])
    c.hline(32, 38, 21, ST[2])
    c.hline(33, 37, 21, ST[4])
    c.set(35, 21, TL[4])
    c.hline(32, 38, 22, ST[3])
    c.hline(33, 37, 22, CW[3])
    c.hline(33, 37, 23, ST[1])

    for rx0, rx1 in ((42, 49), (53, 59)):
        c.fill(rx0, 19, rx1, 23, ST[1])
        for ry in (20, 22):
            c.hline(rx0 + 1, rx1 - 1, ry, ST[3])
        c.hline(rx0, rx1, 24, W[6])

    # 6) Streamlined Flush-Fit 3/4 Armored Cockpit Canopy (strictly inside hull contour!)
    for x in range(11, 27):
        yt = max(nose_top(x) + 2, 20)
        yb = 29 if x < 24 else (28 if x < 26 else 26)
        if yt > yb:
            continue
        c.set(x, yt - 1, KR[1])
        c.set(x, yb + 1, KR[1])
        for y in range(yt, yb + 1):
            col = GL[3] if x < 15 else (GL[2] if x < 21 else GL[1])
            c.set(x, y, col)
    c.vline(10, 26, 28, KR[1])
    c.vline(27, 21, 26, KR[1])
    # Canopy armor mullions & crisp reflections
    c.line(16, 22, 15, 29, KR[1])
    c.line(21, 20, 21, 29, KR[1])
    c.line(13, 27, 17, 23, GL[6])
    c.line(14, 27, 18, 23, W[6])
    c.line(22, 24, 25, 21, GL[5])
    c.set(18, 28, TL[4])
    c.set(19, 28, OR[4])

    # Side fuselage orange stripe, RCS thruster pods, & crew airlock door
    c.hline(25, 62, 31, OR[4])
    c.hline(25, 62, 32, OR[3])
    c.set(10, 34, KR[0])
    c.set(12, 34, KR[0])
    c.set(11, 35, ST[2])

    c.fill(28, 29, 35, 39, ST[1])
    c.fill(29, 30, 34, 38, CW[4])
    c.fill(30, 31, 33, 34, GL[2])
    c.set(30, 31, GL[5])
    c.set(31, 31, W[6])
    c.set(33, 36, OR[4])

    # 7) Near Starboard Swept Delta Wing (x=34..66, y=36..48)
    for y in range(36, 49):
        t = (y - 36) / 12.0
        lx = int(round(34 + 13 * t))
        rx = int(round(63 + 2 * (1.0 - abs(t - 0.5))))
        if y <= 46:
            c.set(lx, y, KR[1])
            c.set(lx + 1, y, KR[2])
            for wx in range(lx + 2, rx):
                col = W[6] if y < 40 else (W[5] if y < 44 else CW[4])
                c.set(wx, y, col)
            c.set(rx, y, ST[2])
        elif y == 47:
            c.hline(lx, rx, y, KR[2])
            c.hline(lx + 3, rx - 2, y, ST[3])
        else:
            c.hline(lx + 1, rx - 1, y, KR[0])

    c.hline(48, 62, 43, CW[2])
    c.vline(53, 38, 45, CW[2])
    c.vline(59, 38, 45, CW[2])
    c.hline(45, 51, 41, OR[4])
    c.hline(47, 52, 42, OR[3])
    c.set(49, 46, TL[5])
    c.set(50, 46, W[6])

    # 8) Three Deployed Hydraulic Landing Gear Struts, Shock Collars, & Skid Pads
    # Nose gear (x=13..20, y=42..52)
    c.fill(14, 42, 19, 44, KR[0])  # wheel well recess
    c.fill(15, 44, 18, 46, ST[3])  # upper shock cylinder
    c.vline(16, 44, 50, ST[6])
    c.vline(17, 44, 50, ST[3])
    c.set(15, 48, ST[4])
    c.hline(13, 20, 50, CW[4])
    c.hline(12, 20, 51, KR[2])
    c.hline(12, 20, 52, KR[0])

    # Mid-forward main gear (x=35..45, y=44..55)
    c.fill(38, 45, 42, 47, ST[2])
    c.vline(39, 45, 53, ST[6])
    c.vline(40, 45, 53, ST[3])
    c.vline(41, 46, 53, ST[1])
    c.line(37, 46, 39, 50, ST[4])
    c.hline(36, 44, 53, CW[4])
    c.hline(35, 45, 54, KR[2])
    c.hline(35, 45, 55, KR[0])

    # Rear main gear (x=54..63, y=46..54)
    c.fill(57, 46, 61, 48, ST[2])
    c.vline(58, 46, 52, ST[6])
    c.vline(59, 46, 52, ST[3])
    c.vline(60, 47, 52, ST[1])
    c.hline(55, 63, 52, CW[4])
    c.hline(54, 63, 53, KR[2])
    c.hline(54, 63, 54, KR[0])

    return c


# ---------------------------------------------------------------------------
# 3. sf-sign-chunky (16x32) — Heavy armored warning bollard with deep 3/4 cap,
#    embedded amber strobe, crystal-clear orange warning triangle (!), base
# ---------------------------------------------------------------------------
def draw_sf_sign_chunky(R: dict) -> Canvas:
    c = Canvas(16, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    OR = R["orange"]
    KR = R["kuro"]

    # Ground contact shadow
    c.hline(3, 14, 30, KR[0])
    c.set(14, 29, KR[0])

    # Deep 3/4 chamfered top cap (y=3..9, 7px deep!)
    c.hline(4, 11, 3, ST[1])
    c.set(3, 4, ST[1])
    c.hline(4, 9, 4, CW[5])
    c.hline(10, 11, 4, CW[4])
    c.set(12, 4, ST[1])

    for y in range(5, 9):
        c.set(2, y, ST[1])
        c.set(3, y, W[5] if y < 7 else CW[4])
        c.hline(4, 10, y, CW[4] if y < 8 else CW[3])
        c.set(11, y, CW[3] if y < 7 else ST[4])
        c.set(12, y, ST[3])
        c.set(13, y, ST[0])

    # Recessed amber warning beacon bar embedded in top plane (x=5..10, y=5..7)
    c.hline(5, 10, 5, KR[1])
    c.hline(5, 10, 6, OR[4])
    c.hline(6, 8, 6, OR[5])
    c.hline(5, 10, 7, OR[2])

    # Crisp front top bevel (y=9) & 1px under-eave shadow (y=10)
    c.set(2, 9, ST[1])
    c.hline(3, 9, 9, W[6])
    c.hline(10, 12, 9, CW[4])
    c.set(13, 9, ST[0])

    c.hline(2, 13, 10, KR[0])

    # Armored front display body (y=11..23)
    for y in range(11, 24):
        c.set(1, y, ST[1])
        c.set(2, y, CW[4] if y < 19 else CW[3])  # left chamfered bumper
        c.hline(3, 12, y, KR[1])                  # 10px wide dark recessed display face
        c.set(13, y, ST[3] if y < 19 else ST[2])  # right shaded bumper
        c.set(14, y, ST[0])

    c.hline(2, 13, 11, ST[2])
    c.hline(2, 13, 23, ST[3])

    # Bold orange warning triangle (y=12..21, base x=3..12 = 10px wide!)
    tri_rows = [
        (12, 7, 8),
        (13, 7, 8),
        (14, 6, 9),
        (15, 5, 10),
        (16, 5, 10),
        (17, 4, 11),
        (18, 4, 11),
        (19, 4, 11),
        (20, 3, 12),
        (21, 3, 12),
    ]
    for ty, x0, x1 in tri_rows:
        for tx in range(x0, x1 + 1):
            col = OR[5] if tx <= (x0 + x1) // 2 and ty <= 18 else (OR[4] if ty <= 20 else OR[3])
            c.set(tx, ty, col)
    # Crisp exclamation mark (!) surrounded by generous 2px+ orange border
    for ey in (15, 16, 17):
        c.set(7, ey, KR[0])
        c.set(8, ey, KR[0])
    c.set(7, 19, KR[0])
    c.set(8, 19, KR[0])

    # Recessed hazard chevron neck (y=24..25, indented at x=3..12)
    for y in (24, 25):
        c.set(3, y, ST[0])
        for x in range(4, 12):
            stripe = ((x + y) // 2) % 2 == 0
            c.set(x, y, OR[4] if stripe else KR[1])
        c.set(12, y, ST[0])

    # Wide bolted steel pedestal base (x=1..14, y=26..29)
    c.set(1, 26, ST[1])
    c.hline(2, 10, 26, CW[4])
    c.hline(11, 13, 26, ST[4])
    c.set(14, 26, ST[0])

    for y in (27, 28):
        c.set(1, y, ST[1])
        c.hline(2, 9, y, ST[3])
        c.hline(10, 13, y, ST[2])
        c.set(14, y, ST[0])
    c.set(3, 27, W[5])
    c.set(12, 27, ST[5])

    c.hline(1, 14, 29, ST[0])
    return c


# ---------------------------------------------------------------------------
# 4. sf-sink-unit (16x16) — Compact sci-fi vanity sink with white 3/4 counter,
#    recessed oval basin, overhanging chrome sensor faucet, twin lower doors
# ---------------------------------------------------------------------------
def draw_sf_sink_unit(R: dict) -> Canvas:
    c = Canvas(16, 16)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    GL = R["glass"]
    TL = R["teal"]
    KR = R["kuro"]

    # Contact shadow
    c.hline(3, 14, 15, KR[0])
    c.set(14, 14, KR[0])

    # Full-width backsplash rim (y=1) + raised chrome faucet crown (x=6..9, y=0..1)
    c.hline(2, 13, 1, ST[1])
    c.hline(6, 9, 0, ST[1])
    c.hline(7, 8, 1, W[6])
    c.set(6, 1, ST[4])
    c.set(9, 1, ST[3])

    # Deep 3/4 white countertop (y=2..7, 6px deep!)
    for y in range(2, 7):
        c.set(2, y, ST[1])
        c.hline(3, 10, y, W[6] if y in (2, 6) else W[5])
        c.hline(11, 12, y, CW[4])
        c.set(13, y, ST[0])

    # Recessed oval washbasin pressed into countertop (x=4..11, y=3..6)
    c.hline(5, 10, 3, CW[1])
    c.hline(4, 11, 4, CW[2])
    c.hline(5, 10, 4, GL[4])
    c.hline(4, 11, 5, CW[3])
    c.hline(5, 10, 5, GL[6])
    c.set(5, 4, W[6])
    c.set(8, 5, ST[1])        # dark drain opening
    c.hline(5, 10, 6, CW[4])

    # Overhanging chrome sensor tap spout projecting over basin (x=7..8, y=2..3)
    c.set(7, 2, ST[6])
    c.set(8, 2, ST[4])
    c.set(7, 3, W[6])         # spout tip overhanging dark basin back wall!
    c.set(9, 2, TL[5])        # auto-water sensor dot

    # Front counter lip (y=7) & 1px overhang shadow (y=8)
    c.set(2, 7, ST[1])
    c.hline(3, 9, 7, W[6])
    c.hline(10, 12, 7, CW[4])
    c.set(13, 7, ST[0])

    c.hline(2, 13, 8, ST[1])

    # Lower cabinet doors (y=9..13) + recessed toe-kick (y=14)
    for y in range(9, 14):
        c.set(2, y, ST[1])
        c.hline(3, 7, y, CW[4] if y < 12 else CW[3])
        c.set(8, y, ST[2])
        c.hline(9, 12, y, CW[3] if y < 12 else CW[2])
        c.set(13, y, ST[0])

    c.hline(5, 6, 10, ST[5])
    c.hline(9, 10, 10, ST[4])
    c.set(4, 12, TL[4])

    c.hline(2, 13, 14, ST[0])
    c.hline(3, 12, 14, KR[1])
    return c


# ---------------------------------------------------------------------------
# 5. sf-solar-array (48x32) — 3-module tilted colony solar collector wing
#    with 3/4 rear torque-beam rail, foreshortened cell grid, & inverter base
# ---------------------------------------------------------------------------
def draw_sf_solar_array(R: dict) -> Canvas:
    c = Canvas(48, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    BL = R["blue"]
    NV = R["navy"]
    GL = R["glass"]
    TL = R["teal"]
    OR = R["orange"]
    KR = R["kuro"]

    # Ground contact shadow
    c.hline(5, 43, 29, KR[0])
    c.hline(14, 34, 30, KR[0])

    # Support legs & skids under tilted collector wing (y=19..28)
    for sx in (6, 37):
        c.fill(sx + 1, 19, sx + 3, 25, ST[2])
        c.vline(sx + 1, 19, 25, ST[4])
        c.vline(sx + 4, 19, 25, ST[0])
        c.hline(sx, sx + 5, 26, CW[4])
        c.hline(sx, sx + 5, 27, ST[3])
        c.set(sx + 1, 27, W[5])
        c.hline(sx, sx + 5, 28, ST[0])
        c.set(sx, 26, ST[1])
        c.set(sx + 5, 26, ST[0])

    # Orange high-voltage conduits
    c.hline(11, 15, 23, OR[3])
    c.hline(11, 15, 24, KR[1])
    c.hline(32, 37, 23, OR[3])
    c.hline(32, 37, 24, KR[1])

    # Central armored power-conditioning inverter box (x=15..32, y=19..28)
    c.hline(15, 32, 19, ST[1])
    c.set(15, 20, ST[1])
    c.hline(16, 28, 20, CW[4])
    c.hline(29, 31, 20, ST[4])
    c.set(32, 20, ST[0])
    for y in range(21, 28):
        c.set(15, y, ST[1])
        c.set(16, y, CW[3])
        c.hline(17, 30, y, ST[2] if y < 26 else ST[1])
        c.set(31, y, ST[2])
        c.set(32, y, ST[0])
    c.fill(18, 22, 23, 26, KR[1])
    c.hline(19, 22, 23, TL[5])
    c.hline(19, 21, 24, TL[4])
    c.hline(19, 20, 25, TL[3])
    for vy in (22, 24, 26):
        c.hline(25, 29, vy, KR[0])
    c.fill(26, 22, 28, 23, OR[4])
    c.hline(15, 32, 28, ST[0])

    # 3/4 Upper Torque-Tube Mounting Rail behind top edge of tilted panel (x=5..42, y=1..3)
    c.hline(6, 41, 1, ST[1])
    c.hline(5, 42, 2, ST[4])
    c.hline(6, 34, 2, CW[5])
    # Raised clamp brackets gripping top frame at x=8..9, 23..24, 38..39
    for cx in (8, 23, 38):
        c.fill(cx, 1, cx + 1, 3, ST[2])
        c.set(cx, 2, W[6])

    # Tilted Solar Collector Plate (x=3..44, y=3..19 — foreshortened vertical depth!)
    for ly in (6, 7, 13, 14):
        c.set(2, ly, ST[3])
        c.set(1, ly, ST[1])
        c.set(45, ly, ST[2])
        c.set(46, ly, ST[0])

    c.hline(3, 44, 3, ST[1])
    c.set(3, 4, W[6])
    c.hline(4, 35, 4, W[6])
    c.hline(36, 43, 4, CW[4])
    c.set(44, 4, ST[2])

    for y in range(5, 17):
        c.set(3, y, W[5] if y < 12 else CW[4])
        c.set(4, y, ST[2])
        c.set(43, y, ST[2])
        c.set(44, y, ST[0])

    # 3 Photovoltaic cell banks with 4 foreshortened rows (3px high x 5px wide cells!)
    panels = [(5, 15), (18, 29), (32, 42)]
    for px0, px1 in panels:
        for y in range(5, 17):
            for x in range(px0, px1 + 1):
                g = (x - px0) + (y - 5)
                col = BL[2] if g < 7 else (NV[2] if g < 14 else NV[1])
                c.set(x, y, col)
        # Foreshortened horizontal wafer grid lines every 3px (y=8, 11, 14)
        for gy in (8, 11, 14):
            c.hline(px0, px1, gy, BL[3])
        mid_x = (px0 + px1) // 2
        for y in range(5, 17):
            if y not in (8, 11, 14):
                c.set(mid_x, y, NV[3])

    for rx in (16, 30):
        c.vline(rx, 4, 16, CW[5])
        c.vline(rx + 1, 4, 16, ST[3])

    # Crisp diagonal specular sky reflections
    sheen_lines = [
        (6, 14, 14, 6, BL[5]),
        (7, 14, 14, 7, GL[6]),
        (20, 15, 28, 7, BL[5]),
        (21, 15, 28, 8, GL[6]),
        (34, 14, 41, 7, BL[5]),
        (35, 14, 41, 8, BL[4]),
    ]
    for x0, y0, x1, y1, col in sheen_lines:
        c.line(x0, y0, x1, y1, col)
    c.set(10, 10, W[6])
    c.set(24, 11, W[6])

    # Lower frame lip (y=17) + 2px physical slab front thickness (y=18..19)
    c.set(3, 17, CW[4])
    c.hline(4, 35, 17, W[5])
    c.hline(36, 43, 17, CW[3])
    c.set(44, 17, ST[1])

    c.hline(3, 44, 18, ST[2])
    c.hline(4, 30, 18, ST[3])
    c.set(6, 18, OR[4])
    c.set(41, 18, OR[4])
    c.hline(3, 44, 19, ST[0])

    return c


# ---------------------------------------------------------------------------
# 6. sf-solar-array-l (80x32) — Heavy dual-wing colony solar collector with
#    top torque-beam rails, foreshortened 4x4 cell matrices, & twin transformers
# ---------------------------------------------------------------------------
def draw_sf_solar_array_l(R: dict) -> Canvas:
    c = Canvas(80, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    BL = R["blue"]
    NV = R["navy"]
    GL = R["glass"]
    TL = R["teal"]
    OR = R["orange"]
    KR = R["kuro"]

    # Ground contact shadows
    c.hline(4, 32, 29, KR[0])
    c.hline(11, 30, 30, KR[0])
    c.hline(37, 44, 29, KR[0])
    c.hline(48, 77, 29, KR[0])
    c.hline(51, 70, 30, KR[0])

    # Outer stabilizer outrigger legs (x=4..8 and x=71..75, y=19..28)
    for ox in (4, 71):
        c.vline(ox + 1, 19, 26, ST[4])
        c.vline(ox + 2, 19, 26, ST[2])
        c.vline(ox + 3, 19, 26, ST[0])
        c.hline(ox, ox + 4, 26, CW[4])
        c.hline(ox, ox + 4, 27, ST[3])
        c.hline(ox, ox + 4, 28, ST[0])

    # TWO heavy power-transformer ballast boxes (x=11..28 and x=51..68, y=19..28)
    for bx0, bx1 in ((11, 28), (51, 68)):
        c.hline(bx0, bx1, 19, ST[1])
        c.set(bx0, 20, ST[1])
        c.hline(bx0 + 1, bx1 - 3, 20, CW[4])
        c.hline(bx1 - 2, bx1 - 1, 20, ST[4])
        c.set(bx1, 20, ST[0])
        for y in range(21, 28):
            c.set(bx0, y, ST[1])
            c.set(bx0 + 1, y, CW[3])
            c.hline(bx0 + 2, bx1 - 2, y, ST[2] if y < 26 else ST[1])
            c.set(bx1 - 1, y, ST[1])
            c.set(bx1, y, ST[0])
        c.fill(bx0 + 3, 22, bx0 + 8, 26, KR[1])
        c.hline(bx0 + 4, bx0 + 7, 23, TL[5])
        c.hline(bx0 + 4, bx0 + 6, 24, TL[4])
        c.hline(bx0 + 4, bx0 + 7, 25, TL[3])
        for vy in (22, 24, 26):
            c.hline(bx0 + 10, bx1 - 3, vy, KR[0])
        c.hline(bx0 + 11, bx0 + 13, 21, OR[4])
        c.hline(bx0, bx1, 28, ST[0])

    # Central sun-tracking gimbal column & orange power bus conduits
    c.hline(29, 37, 24, OR[4])
    c.hline(29, 37, 25, KR[1])
    c.hline(42, 50, 24, OR[3])
    c.hline(42, 50, 25, KR[1])

    for y in range(6, 28):
        c.set(37, y, ST[1])
        c.set(38, y, CW[4] if 8 <= y <= 14 else ST[4])
        c.set(39, y, W[5] if 8 <= y <= 13 else ST[5])
        c.set(40, y, ST[3])
        c.set(41, y, ST[2])
        c.set(42, y, ST[0])
    c.hline(38, 41, 6, ST[1])
    c.hline(37, 42, 11, ST[1])
    c.set(39, 16, TL[5])
    c.hline(36, 43, 27, ST[3])
    c.hline(36, 43, 28, ST[0])

    # TWO Large Tilted Solar Collector Wings: Left (x=2..37) & Right (x=42..77)
    for wx0, wx1 in ((2, 37), (42, 77)):
        # Upper 3/4 torque-tube mounting header behind top bezel (y=1..3)
        c.hline(wx0 + 3, wx1 - 3, 1, ST[1])
        c.hline(wx0 + 2, wx1 - 2, 2, CW[4])
        for cx in (wx0 + 6, wx0 + 17, wx0 + 28):
            c.fill(cx, 1, cx + 1, 3, ST[2])
            c.set(cx, 2, W[6])

        edge_x = 1 if wx0 == 2 else 78
        for ly in (7, 8, 14, 15):
            c.set(edge_x, ly, ST[2] if wx0 == 2 else ST[0])

        c.hline(wx0, wx1, 3, ST[1])
        c.set(wx0, 4, W[6])
        c.hline(wx0 + 1, wx1 - 6, 4, W[6])
        c.hline(wx1 - 5, wx1 - 1, 4, CW[4])
        c.set(wx1, 4, ST[1])

        for y in range(5, 17):
            c.set(wx0, y, W[5] if y < 12 else CW[4])
            c.set(wx0 + 1, y, ST[2])
            c.set(wx1 - 1, y, ST[2])
            c.set(wx1, y, ST[0])

        cx0, cx1 = wx0 + 2, wx1 - 2
        for y in range(5, 17):
            for x in range(cx0, cx1 + 1):
                g = ((x - cx0) // 2) + (y - 5)
                col = BL[2] if g < 8 else (NV[2] if g < 17 else NV[1])
                c.set(x, y, col)

        # Foreshortened horizontal wafer grid lines every 3px (y=8, 11, 14)
        for gy in (8, 11, 14):
            c.hline(cx0, cx1, gy, BL[3])
        for off in (7, 15, 23):
            bx = cx0 + off
            c.vline(bx, 5, 16, CW[4])
            c.vline(bx + 1, 5, 16, ST[3])

        # Diagonal glass reflections across each wing
        c.line(cx0 + 2, 15, cx0 + 11, 6, BL[5])
        c.line(cx0 + 3, 15, cx0 + 12, 6, GL[6])
        c.line(cx0 + 17, 15, cx0 + 26, 6, BL[5])
        c.line(cx0 + 18, 15, cx0 + 26, 7, BL[4])
        c.set(cx0 + 7, 10, W[6])
        c.set(cx0 + 22, 10, W[6])

        # Lower bezel (y=17) & 2px physical slab thickness (y=18..19)
        c.hline(wx0, wx1 - 1, 17, W[5])
        c.hline(wx1 - 6, wx1 - 1, 17, CW[3])
        c.set(wx1, 17, ST[1])

        c.hline(wx0, wx1, 18, ST[2])
        c.hline(wx0 + 2, wx1 - 8, 18, ST[3])
        c.set(wx0 + 3, 18, OR[4])
        c.set(wx1 - 4, 18, OR[4])
        c.hline(wx0, wx1, 19, ST[0])

    return c


# ---------------------------------------------------------------------------
# 7. sf-specimen-tank (16x32) — Bio-lab cylindrical specimen vat with visible
#    3/4 open green solution meniscus oval, metal rim, bubbles, suspended core
# ---------------------------------------------------------------------------
def draw_sf_specimen_tank(R: dict) -> Canvas:
    c = Canvas(16, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    FL = R["foliage"]
    GR = R["green"]
    TL = R["teal"]
    OR = R["orange"]
    PK = R["pink"]
    KR = R["kuro"]

    # Rounded ground contact shadow
    c.hline(3, 14, 30, KR[0])
    c.hline(12, 14, 29, KR[0])

    # 1) Top 3/4 Elliptical Metal Collar + Open Bio-Solution Liquid Oval (y=1..8)
    c.hline(5, 10, 1, ST[1])
    c.hline(3, 12, 2, ST[1])
    c.hline(4, 9, 2, CW[5])
    c.hline(10, 11, 2, ST[4])

    rim_rows = [
        (3, 2, 13, 4, 11),
        (4, 2, 13, 4, 11),
        (5, 2, 13, 4, 11),
        (6, 2, 13, 5, 10),
    ]
    for y, rx0, rx1, lx0, lx1 in rim_rows:
        c.set(rx0, y, ST[1])
        c.set(rx0 + 1, y, W[5] if y <= 4 else ST[5])
        c.set(rx1 - 1, y, ST[3])
        c.set(rx1, y, ST[0])
        for lx in range(lx0, lx1 + 1):
            col = GR[4] if y in (4, 5) else FL[4]
            c.set(lx, y, col)

    c.set(1, 4, ST[2])
    c.set(14, 4, ST[0])

    # Liquid meniscus ripple highlight on open solution surface
    c.hline(5, 9, 4, GR[5])
    c.set(6, 4, W[6])
    c.hline(6, 9, 5, TL[4])
    c.hline(5, 10, 3, FL[2])

    # Front curved metal collar lip (y=7..8)
    c.set(2, 7, ST[1])
    c.set(3, 7, ST[4])
    c.hline(4, 9, 7, CW[5])
    c.hline(10, 11, 7, ST[4])
    c.set(12, 7, ST[2])
    c.set(13, 7, ST[0])

    c.hline(3, 12, 8, ST[1])
    c.hline(5, 10, 8, ST[2])

    # 2) Cylindrical Green Glass Vat Body (y=9..23, x=2..13)
    for y in range(9, 24):
        c.set(2, y, FL[1])
        c.set(3, y, FL[4])
        c.set(4, y, GR[4])
        c.hline(5, 8, y, FL[3])
        c.hline(9, 10, y, FL[2])
        c.hline(11, 12, y, FL[1])
        c.set(13, y, FL[0])

    for gy in (10, 11, 12, 13, 15, 16, 17, 19, 20, 21):
        c.set(4, gy, GR[5] if gy > 13 else W[6])

    # Suspended bioluminescent specimen pod floating mid-tank (x=6..9, y=12..18)
    c.hline(7, 8, 12, TL[4])
    c.hline(6, 9, 13, PK[3])
    c.hline(6, 9, 14, OR[5])
    c.set(7, 14, W[6])
    c.hline(6, 9, 15, OR[4])
    c.hline(6, 8, 16, PK[3])
    c.set(7, 17, PK[2])
    c.set(9, 17, FL[1])
    c.set(6, 18, TL[4])

    # Rising oxygen bubbles
    c.set(5, 21, GR[5])
    c.set(10, 20, TL[5])
    c.set(9, 15, GR[5])
    c.set(5, 14, W[6])
    c.set(10, 11, GR[5])
    c.set(7, 10, W[6])

    # 3) Curved Elliptical Bottom Collar & Octagonal Pedestal Base (y=23..29)
    c.set(2, 23, ST[1])
    c.set(3, 23, CW[4])
    c.set(12, 23, ST[2])
    c.set(13, 23, ST[0])
    c.hline(3, 12, 24, CW[5])
    c.hline(9, 12, 24, ST[4])

    c.set(1, 26, ST[2])
    c.set(1, 27, OR[3])
    c.set(14, 26, ST[0])
    c.set(14, 27, ST[0])

    for y in range(25, 29):
        c.set(2, y, ST[1])
        c.set(3, y, CW[4] if y == 25 else ST[4])
        c.hline(4, 11, y, ST[1] if y == 25 else ST[2])
        c.set(12, y, ST[2] if y == 25 else ST[1])
        c.set(13, y, ST[0])

    c.fill(5, 26, 10, 27, KR[1])
    c.set(6, 26, TL[5])
    c.set(7, 26, GR[5])
    c.set(9, 27, OR[4])

    c.hline(2, 13, 29, ST[0])
    return c


# ---------------------------------------------------------------------------
# 8. sf-stool (16x16) — Futuristic round stool with smooth 3/4 elliptical cyan
#    cushion, sculpted hourglass white polymer column, chrome footrest ring
# ---------------------------------------------------------------------------
def draw_sf_stool(R: dict) -> Canvas:
    c = Canvas(16, 16)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    TL = R["teal"]
    GL = R["glass"]
    KR = R["kuro"]

    # Rounded contact shadow
    c.hline(4, 13, 14, KR[0])
    c.hline(5, 12, 15, KR[0])

    # Smooth 3/4 elliptical cyan seat cushion (y=1..7, 7px tall ellipse!)
    c.hline(5, 10, 1, TL[1])
    c.set(3, 2, TL[1])
    c.hline(4, 8, 2, GL[6])
    c.hline(9, 11, 2, TL[4])
    c.set(12, 2, TL[1])

    for y in (3, 4, 5):
        c.set(2, y, TL[1])
        c.set(3, y, TL[5] if y < 5 else TL[4])
        c.hline(4, 8, y, GL[6] if y == 3 else TL[5])
        c.hline(9, 11, y, TL[4] if y < 5 else TL[3])
        c.set(12, y, TL[2])
        c.set(13, y, TL[0])
    c.set(5, 3, W[6])
    c.set(6, 3, W[6])

    # Cushion front thickness welt (y=6) & under-seat shadow seam (y=7)
    c.set(3, 6, TL[1])
    c.hline(4, 8, 6, TL[3])
    c.hline(9, 11, 6, TL[2])
    c.set(12, 6, TL[0])

    c.hline(4, 11, 7, ST[1])

    # White sculpted upper seat cup (y=8..9)
    c.set(3, 8, ST[1])
    c.hline(4, 7, 8, W[6])
    c.hline(8, 10, 8, CW[4])
    c.set(11, 8, CW[2])
    c.set(12, 8, ST[0])

    c.set(4, 9, ST[1])
    c.hline(5, 7, 9, W[5])
    c.hline(8, 10, 9, CW[3])
    c.set(11, 9, ST[0])

    # Tapered central white column (y=10) + chrome footrest halo (y=11)
    c.set(5, 10, ST[1])
    c.set(6, 10, W[5])
    c.set(7, 10, CW[4])
    c.set(8, 10, CW[3])
    c.set(9, 10, CW[1])
    c.set(10, 10, ST[0])

    c.set(3, 11, ST[2])
    c.hline(4, 7, 11, ST[6])
    c.hline(8, 11, 11, ST[4])
    c.set(12, 11, ST[0])

    # Flared round white disc base (y=12..13)
    c.set(3, 12, ST[1])
    c.hline(4, 8, 12, W[5])
    c.hline(9, 11, 12, CW[3])
    c.set(12, 12, ST[0])

    c.set(3, 13, ST[0])
    c.hline(4, 9, 13, CW[2])
    c.hline(10, 11, 13, ST[2])
    c.set(12, 13, ST[0])

    return c


# ---------------------------------------------------------------------------
# Shared helper for the exact horizontal corridor cross-section (y=4..24) and
# heavy ribbed docking collar (y=3..25) so sf-tube-cross and sf-tube-h connect
# pixel-for-pixel when placed side by side on the 16px tile grid.
# ---------------------------------------------------------------------------
def _paint_tube_slice(c: Canvas, x: int, R: dict) -> None:
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    OR = R["orange"]

    c.set(x, 4, ST[1])
    c.set(x, 5, CW[4])
    c.set(x, 6, OR[4] if (x // 2) % 3 != 0 else CW[5])
    c.set(x, 7, W[6])
    c.set(x, 8, W[6])
    c.set(x, 9, W[5])
    c.set(x, 10, W[5])
    c.set(x, 11, CW[4])
    c.set(x, 12, CW[3])
    c.set(x, 13, W[6])
    c.set(x, 14, ST[1])
    for y in range(15, 21):
        c.set(x, y, CW[3] if y < 18 else CW[2])
    c.set(x, 21, CW[4])
    c.set(x, 22, CW[2])
    c.set(x, 23, CW[1])
    c.set(x, 24, ST[0])


def _paint_rib_collar(c: Canvas, x0: int, x1: int, R: dict) -> None:
    ST = R["steel"]
    CW = R["coolwhite"]
    W = R["white"]
    OR = R["orange"]
    for x in range(x0, x1 + 1):
        is_edge = x in (x0, x1)
        c.set(x, 3, ST[1])
        for y in range(4, 25):
            if is_edge:
                col = ST[2] if y < 14 else ST[1]
            else:
                if y < 6:
                    col = CW[4]
                elif y < 10:
                    col = W[5]
                elif y < 14:
                    col = ST[5]
                elif y == 14:
                    col = ST[1]
                elif y < 20:
                    col = ST[4]
                else:
                    col = ST[2]
            c.set(x, y, col)
        c.set(x, 25, ST[0])
    mid = (x0 + x1) // 2
    c.set(mid, 12, OR[4])
    c.set(mid, 21, ST[1])


# ---------------------------------------------------------------------------
# 9. sf-tube-cross (32x32) — 4-way pressurized corridor junction hub (+)
#    with cruciform silhouette, circular roof EVA hatch, and south airlock
# ---------------------------------------------------------------------------
def draw_sf_tube_cross(R: dict) -> Canvas:
    c = Canvas(32, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    GL = R["glass"]
    TL = R["teal"]
    OR = R["orange"]
    KR = R["kuro"]

    # Cruciform ground shadow
    c.hline(0, 31, 28, KR[0])
    c.hline(1, 31, 29, KR[0])
    c.hline(6, 26, 30, KR[0])
    c.hline(7, 25, 31, KR[0])

    # 1) West (x=0..5) and East (x=26..31) arms + docking collars
    for x in range(3, 6):
        _paint_tube_slice(c, x, R)
    for x in range(26, 29):
        _paint_tube_slice(c, x, R)
    _paint_rib_collar(c, 0, 2, R)
    _paint_rib_collar(c, 29, 31, R)

    for wx in (4, 27):
        c.vline(wx, 16, 19, GL[3])
        c.set(wx, 16, GL[6])

    for sx in (3, 27):
        c.vline(sx, 25, 28, ST[3])
        c.vline(sx + 1, 25, 28, ST[1])

    # 2) North corridor arm & heavy ribbed north docking collar (x=7..24, y=0..3)
    c.hline(7, 24, 0, ST[1])
    c.set(7, 1, ST[1])
    c.hline(8, 19, 1, CW[5])
    c.hline(20, 23, 1, ST[4])
    c.set(24, 1, ST[0])

    c.set(7, 2, ST[1])
    c.hline(8, 23, 2, ST[3])
    for rx in (10, 14, 17, 21):
        c.set(rx, 1, ST[2])
        c.set(rx, 2, ST[5])
    c.set(24, 2, ST[0])

    # 3) Central Octagonal Raised Pressure-Node Dome Roof (x=5..26, y=3..17)
    for y in range(3, 18):
        inset = 2 if y in (3, 17) else (1 if y in (4, 16) else 0)
        lx, rx = 5 + inset, 26 - inset
        c.set(lx, y, ST[1])
        c.set(rx, y, ST[0])
        for x in range(lx + 1, rx):
            if y < 6:
                col = W[5]
            elif y < 12:
                col = W[6] if x < 20 else W[5]
            elif y < 16:
                col = CW[4] if x < 20 else CW[3]
            else:
                col = W[6]
            c.set(x, y, col)

    # 4-way cardinal orange utility line markers converging on the roof hatch
    c.hline(6, 9, 9, OR[4])
    c.hline(22, 25, 9, OR[3])
    c.vline(15, 3, 4, OR[4])
    c.vline(16, 3, 4, OR[4])
    c.vline(15, 14, 15, OR[4])
    c.vline(16, 14, 15, OR[4])

    c.line(7, 5, 10, 7, CW[3])
    c.line(24, 5, 21, 7, CW[2])
    c.line(7, 14, 10, 12, CW[2])
    c.line(24, 14, 21, 12, CW[2])

    # Prominent 3/4 Circular Roof EVA Airlock Hatch (x=10..21, y=5..13)
    hatch_rows = [
        (5, 13, 18),
        (6, 11, 20),
        (7, 10, 21),
        (8, 10, 21),
        (9, 10, 21),
        (10, 10, 21),
        (11, 10, 21),
        (12, 11, 20),
        (13, 13, 18),
    ]
    for hy, x0, x1 in hatch_rows:
        for hx in range(x0, x1 + 1):
            is_rim = hx in (x0, x1) or hy in (5, 13) or (hy in (6, 12) and hx in (x0 + 1, x1 - 1))
            if is_rim:
                col = ST[2] if (hx > 16 or hy > 10) else ST[4]
            else:
                col = CW[5] if hy < 9 else CW[3]
            c.set(hx, hy, col)
    c.hline(14, 17, 9, ST[2])
    c.vline(15, 7, 11, ST[2])
    c.vline(16, 7, 11, ST[5])
    c.set(15, 9, W[6])
    c.set(10, 9, OR[4])
    c.set(21, 9, OR[4])
    c.set(19, 14, TL[5])

    # 4) South Projecting Portal Frame & Double Airlock Viewport Door (x=6..25, y=17..30)
    c.hline(7, 24, 17, ST[1])

    for y in range(18, 30):
        c.set(6, y, ST[1])
        c.set(7, y, CW[4] if y < 23 else ST[4])
        c.set(8, y, ST[3])
        c.set(23, y, ST[3])
        c.set(24, y, ST[2])
        c.set(25, y, ST[0])
    c.hline(7, 24, 18, W[5])
    c.hline(8, 23, 19, ST[2])

    for y in range(20, 29):
        for x in range(9, 23):
            if x in (15, 16):
                col = KR[1]
            else:
                col = CW[3] if x < 15 else CW[2]
            c.set(x, y, col)

    for gx0, gx1 in ((10, 13), (18, 21)):
        c.fill(gx0, 21, gx1, 25, GL[2])
        c.vline(gx1, 21, 25, GL[1])
        c.line(gx0, 23, gx0 + 2, 21, GL[6])
        c.set(gx0, 21, W[6])

    c.set(15, 18, TL[5])
    c.set(16, 18, TL[4])
    for tx in range(9, 23):
        c.set(tx, 28, OR[4] if (tx // 2) % 2 == 0 else KR[1])
    c.hline(6, 25, 29, ST[0])

    return c


# ---------------------------------------------------------------------------
# 10. sf-tube-h (64x32) — Horizontal pressurized corridor tube with 3 panoramic
#     glass window bays, ribbed coupling collars, dorsal conduit, & cradles
# ---------------------------------------------------------------------------
def draw_sf_tube_h(R: dict) -> Canvas:
    c = Canvas(64, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    GL = R["glass"]
    TL = R["teal"]
    KR = R["kuro"]

    # Continuous ground shadow beneath elevated cylindrical corridor
    c.hline(0, 63, 29, KR[0])
    for sx0, sx1 in ((3, 12), (27, 37), (51, 61)):
        c.hline(sx0, sx1, 30, KR[0])

    # 1) Paint pressurized cylindrical hull across full 64px width (y=4..24)
    for x in range(64):
        _paint_tube_slice(c, x, R)

    for x in range(3, 61):
        c.set(x, 5, ST[3] if x % 8 == 0 else W[5])
    for sx in (11, 31, 52):
        c.vline(sx, 7, 12, CW[3])

    # 2) Three panoramic armored glass window bays along front wall (y=15..20)
    bays = [(5, 16), (24, 39), (47, 58)]
    for bx0, bx1 in bays:
        c.hline(bx0 - 1, bx1 + 1, 15, ST[1])
        c.hline(bx0 - 1, bx1 + 1, 20, CW[5])
        c.vline(bx0 - 1, 15, 20, ST[2])
        c.vline(bx1 + 1, 15, 20, ST[1])

        for y in range(16, 20):
            for x in range(bx0, bx1 + 1):
                if y == 16:
                    col = GL[1]
                elif y == 19:
                    col = TL[2] if (x % 4 != 0) else CW[3]
                else:
                    col = GL[2] if (x - bx0) < (bx1 - bx0) // 2 else GL[1]
                c.set(x, y, col)

        if bx1 - bx0 > 12:
            mid = (bx0 + bx1) // 2
            c.vline(mid, 16, 19, ST[2])

        c.line(bx0 + 1, 19, bx0 + 4, 16, GL[5])
        c.line(bx0 + 2, 19, bx0 + 5, 16, GL[6])
        c.set(bx0 + 4, 16, W[6])
        if bx1 - bx0 > 12:
            c.line(bx0 + 10, 19, bx0 + 13, 16, GL[5])
            c.set(bx0 + 13, 16, GL[6])

    for lx in (10, 31, 53):
        c.set(lx, 22, TL[5])
        c.set(lx + 1, 22, ST[1])

    # 3) Heavy ribbed structural coupling collars at ends & 2 intermediate joints
    for rx0, rx1 in ((0, 2), (19, 21), (42, 44), (61, 63)):
        _paint_rib_collar(c, rx0, rx1, R)
    c.set(20, 3, TL[5])
    c.set(43, 3, TL[5])

    # 4) Three heavy A-frame steel landing cradles under the suspended tube
    for cx0, cx1 in ((4, 10), (28, 35), (53, 59)):
        c.hline(cx0 + 1, cx1 - 1, 25, ST[1])
        c.vline(cx0 + 1, 25, 28, ST[4])
        c.vline(cx0 + 2, 25, 28, ST[2])
        c.vline(cx1 - 2, 25, 28, ST[3])
        c.vline(cx1 - 1, 25, 28, ST[1])
        c.hline(cx0, cx1, 28, CW[3])
        c.set(cx0, 28, ST[1])
        c.set(cx1, 28, ST[0])
        c.hline(cx0, cx1, 29, ST[0])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps()

    builders = {
        "sf-shower-pod": draw_sf_shower_pod,
        "sf-shuttle": draw_sf_shuttle,
        "sf-sign-chunky": draw_sf_sign_chunky,
        "sf-sink-unit": draw_sf_sink_unit,
        "sf-solar-array": draw_sf_solar_array,
        "sf-solar-array-l": draw_sf_solar_array_l,
        "sf-specimen-tank": draw_sf_specimen_tank,
        "sf-stool": draw_sf_stool,
        "sf-tube-cross": draw_sf_tube_cross,
        "sf-tube-h": draw_sf_tube_h,
    }

    for item_id, fn in builders.items():
        canvas = fn(R)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
