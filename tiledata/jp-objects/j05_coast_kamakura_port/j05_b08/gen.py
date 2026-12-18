#!/usr/bin/env python3
"""
J05_B08 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Batch j05_b08: 섬마을 페리 선착장·해안 인프라·등대 시설 10종

Pure 1-Pass Carbon Medium (object-gen-v2) generator.
Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv = 0)
- Binary alpha only: 0 or 255 (av = 0)
- Pure black #000000 = 0px
- Zero baked-in people
- True 3/4 top-down orthographic perspective per Form-Class A / B / C
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb != (0, 0, 0) and rgb in ALLOWED_RGB, f"Invalid color {col}"
                self.px[x, y] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if rx > 0 and ry > 0:
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                    if d <= 1.0:
                        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                            self.set(x, y, col)

    def shadow_rounded(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. jp-j05-ferry-ticket-hut (48x48, 3x3, Class A)
# Charming white-and-navy Japanese island ferry terminal ticket kiosk with
# blue departure timetable board, lifebuoy, and sloped roof (no baked-in person)
# ---------------------------------------------------------------------------
def gen_ferry_ticket_hut() -> Image.Image:
    c = Canvas(48, 48)
    nv = R["navy"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    cd = R["cedar"]
    wd = R["wood"]
    cn = R["concrete"]
    pv = R["pavement"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    st = R["steel"]
    tl = R["teal"]
    fl = R["foliage"]
    cr = R["cream"]

    # Concrete plinth base (x=4..42, y=40..44)
    c.rect(4, 40, 42, 43, cn[3])
    c.hline(5, 41, 40, cn[5])
    c.hline(5, 22, 40, cn[6])
    c.hline(4, 42, 41, cn[4])
    c.hline(4, 42, 42, cn[2])
    c.hline(4, 42, 43, cn[0])
    c.vline(4, 41, 43, cn[2])
    c.vline(42, 41, 43, cn[0])
    # Damp harbor salt spots on concrete curb
    for sx in (8, 9, 19, 27, 36, 37):
        c.set(sx, 42, cn[1])

    # Main kiosk cabin walls (strictly vertical left/right x=6..40, y=16..40 -> zero trapezoid!)
    # Upper white clapboard wall (y=16..31)
    for y in range(16, 32):
        for x in range(6, 41):
            if y <= 17:
                col = cw[1]  # deep eave shadow
            elif y == 18:
                col = cw[2]
            elif (y - 18) % 3 == 0:
                col = cw[3]  # subtle horizontal lap-siding groove
            else:
                col = wh[6] if x <= 14 else (wh[5] if x <= 32 else cw[4])
            c.set(x, y, col)
    # Corner vertical trim posts on kiosk
    c.vline(6, 16, 31, cw[1])
    c.vline(7, 18, 31, wh[6])
    c.vline(39, 18, 31, cw[3])
    c.vline(40, 16, 31, nv[0])

    # Lower navy wainscot wall (y=32..40) with gold maritime pin-stripe
    c.hline(6, 40, 31, wh[6])
    c.hline(6, 40, 32, yl[4])
    c.set(6, 32, yl[2])
    c.set(40, 32, nv[0])
    for y in range(33, 41):
        for x in range(6, 41):
            if y == 40:
                col = nv[0]
            elif x == 6:
                col = nv[1]
            elif x == 40:
                col = nv[0]
            elif y == 33:
                col = nv[3] if x < 26 else nv[2]
            else:
                # Subtle vertical tongue-and-groove navy paneling
                col = nv[2] if (x % 4 != 0) else nv[1]
                if x < 15 and (x % 4 != 0) and y < 38:
                    col = nv[3]
            c.set(x, y, col)

    # Sloped corrugated metal roof (Class A: parallel 12px deep rectangular 3/4 plane y=4..15, x=3..43)
    for y in range(4, 15):
        for x in range(3, 44):
            if x in (3, 43):
                c.set(x, y, nv[0])
                continue
            if y == 4:
                c.set(x, y, nv[1])
                continue
            rib = (x - 4) % 3
            upper_sheet = y < 9
            if y == 9:
                # Horizontal overlapping roof sheet seam
                col = nv[1] if rib == 2 else bl[2]
            elif rib == 0:
                # Sunlit corrugated crest
                col = bl[4] if (x < 24 and upper_sheet) else (bl[3] if x < 34 else bl[2])
                if y == 5 and x < 28:
                    col = bl[5]
            elif rib == 1:
                col = bl[3] if x < 22 else bl[2]
            else:
                # Corrugated trough
                col = nv[2] if y < 12 else nv[1]
            c.set(x, y, col)

    # Front roof drip edge & white-and-navy fascia (y=14..16)
    c.hline(3, 43, 14, wh[6])
    for x in range(4, 43, 3):
        c.set(x, 14, cw[4])
    c.hline(3, 43, 15, nv[2])
    c.hline(4, 24, 15, bl[3])
    c.hline(3, 43, 16, nv[0])
    c.vline(3, 4, 16, nv[1])
    c.vline(43, 4, 16, nv[0])

    # Downspout gutter pipe on right side (x=40..41, y=16..40)
    c.vline(40, 17, 40, cw[4])
    c.vline(41, 16, 40, cw[1])
    for gy in (21, 29, 36):
        c.hline(39, 41, gy, st[3])

    # Roof-top island ferry signboard ("FERRY / 乗船券", x=14..33, y=1..5)
    c.rect(14, 1, 33, 5, nv[1])
    c.hline(15, 32, 1, nv[3])
    c.rect(15, 2, 32, 4, wh[6])
    # Miniature blue anchor/ferry icon & pixel kanji ticks on roof sign
    c.rect(16, 2, 19, 4, bl[3])
    c.set(17, 3, wh[6])
    c.set(18, 3, yl[4])
    for tx in (21, 22, 24, 25, 27, 29, 30, 31):
        c.set(tx, 3, nv[1])
    c.set(27, 2, rd[3])

    # Roof-top harbor loudspeaker horn on left (x=6..11, y=1..5)
    c.rect(7, 2, 10, 4, cw[4])
    c.hline(7, 10, 1, wh[6])
    c.vline(6, 1, 4, st[1])
    c.vline(7, 2, 3, st[0])
    c.set(10, 4, st[3])
    c.set(10, 5, st[2])

    # Ticket window & counter (x=8..23, y=19..33) — strictly NO person inside!
    c.rect(9, 19, 22, 30, nv[1])
    c.rect(10, 20, 21, 29, gl[1])
    # Cozy inanimate interior details: warm lamp glow on back wall + ticket rack/clock
    c.rect(11, 21, 20, 23, gl[0])
    c.rect(11, 22, 13, 25, og[2])
    c.set(12, 22, yl[3])  # tiny desk lamp shade (inanimate!)
    c.rect(18, 21, 20, 24, bl[2])  # wall schedule chart inside
    c.set(19, 22, wh[5])
    # Crisp diagonal glass reflection streaks
    c.line(11, 26, 16, 21, gl[4])
    c.line(12, 26, 17, 21, gl[5])
    c.set(15, 22, gl[6])
    c.line(16, 28, 20, 24, gl[3])
    # Arched brass/steel ticket pass-through slot at bottom of glass
    c.hline(14, 17, 26, st[4])
    c.vline(13, 27, 29, st[3])
    c.vline(18, 27, 29, st[2])
    c.rect(14, 27, 17, 29, gl[0])
    # Protruding cedar ticket shelf counter (3/4 top + front lip + shadow)
    c.hline(8, 23, 30, cd[5])
    c.hline(8, 23, 31, cd[4])
    c.hline(8, 23, 32, wd[2])
    c.hline(9, 23, 33, nv[0])  # counter cast shadow
    # Tiny service bell & blue ticket tray on counter ledge
    c.set(10, 29, yl[5])
    c.set(10, 30, yl[3])
    c.hline(19, 21, 30, bl[4])

    # Blue departure timetable board (x=25..38, y=19..30)
    c.rect(25, 19, 38, 30, st[2])
    c.hline(25, 37, 19, cw[5])
    c.vline(25, 19, 29, cw[4])
    # Header bar
    c.rect(26, 20, 37, 22, nv[2])
    c.set(27, 21, yl[4])  # clock icon
    for tx in (29, 30, 32, 33, 35, 36):
        c.set(tx, 21, wh[6])
    # Schedule grid rows
    c.rect(26, 23, 37, 29, wh[5])
    for ry, accent in ((24, bl[3]), (26, rd[3]), (28, bl[3])):
        c.hline(26, 37, ry - 1, cw[4])
        c.set(27, ry, accent)
        c.set(28, ry, accent)
        for tx in (30, 31, 33, 35, 36):
            c.set(tx, ry, nv[1])

    # Classic red/orange & white ring lifebuoy mounted below counter (x=11..18, y=33..40)
    buoy_pts = [
        (13, 33, wh[6]), (14, 33, wh[6]), (15, 33, og[4]), (16, 33, rd[3]),
        (12, 34, wh[5]), (13, 34, rd[3]), (16, 34, og[4]), (17, 34, wh[6]),
        (11, 35, rd[3]), (12, 35, og[4]), (17, 35, wh[5]), (18, 35, wh[4]),
        (11, 36, rd[3]), (12, 36, rd[4]), (17, 36, og[4]), (18, 36, rd[3]),
        (11, 37, wh[6]), (12, 37, wh[5]), (17, 37, rd[3]), (18, 37, rd[2]),
        (12, 38, wh[4]), (13, 38, wh[5]), (16, 38, wh[5]), (17, 38, wh[4]),
        (13, 39, rd[3]), (14, 39, og[3]), (15, 39, wh[4]), (16, 39, rd[2]),
    ]
    # Hanging bracket & shadow first
    c.set(14, 32, st[5])
    c.set(15, 32, st[3])
    for bx, by, bcol in buoy_pts:
        if by + 1 <= 40:
            c.set(bx + 1, by + 1, nv[0])
    for bx, by, bcol in buoy_pts:
        c.set(bx, by, bcol)
    # Grab-rope flecks around buoy
    for rx, ry in ((11, 34), (18, 34), (11, 38), (18, 38)):
        c.set(rx, ry, cr[4])

    # Framed island ferry route map plaque on lower-right navy wall (x=27..36, y=34..38)
    c.rect(27, 34, 36, 38, cw[3])
    c.rect(28, 35, 35, 37, tl[3])
    c.set(29, 36, fl[4])
    c.set(30, 36, fl[5])
    c.set(34, 35, fl[4])
    c.line(31, 36, 33, 35, wh[6])  # dotted ferry sea route!

    # Cast ground shadow to bottom-right
    c.shadow_rounded(6, 43, 45, 46, pv[0])
    c.shadow_rounded(42, 39, 45, 45, pv[0])
    return c.img


# ---------------------------------------------------------------------------
# 2. jp-j05-ferry-gangplank (48x32, 3x2, Class A)
# Weathered blue-and-yellow Japanese ferry boarding ramp with non-slip cleats
# and tubular safety handrails
# ---------------------------------------------------------------------------
def gen_ferry_gangplank() -> Image.Image:
    c = Canvas(48, 32)
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    st = R["steel"]
    cd = R["cedar"]
    wd = R["wood"]
    ap = R["asphalt"]
    pv = R["pavement"]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["tile"]
    bk = R["brick"]

    # Back tubular yellow safety handrail (y=3..12, x=7..40) — dark/recessed for 3/4 depth
    c.hline(7, 40, 3, yl[4])
    c.hline(7, 40, 4, yl[1])
    c.set(6, 4, yl[2])
    c.set(41, 4, yl[1])
    # Slim 1px back mid-rail so blue deck stays open & readable
    c.hline(7, 40, 7, yl[2])
    # Back vertical stanchions
    for sx in (7, 15, 23, 31, 40):
        c.vline(sx, 4, 11, yl[2])
        c.set(sx + 1, 4, yl[0])
        c.set(sx + 1, 10, nv[0])
        c.set(sx, 3, yl[4])
    for cx in (12, 27, 36):
        c.set(cx, 3, st[4])

    # Main 3/4 boarding ramp deck (Class A thick top plane y=11..20 + front girder y=21..24)
    # Left & right hinged hazard-striped transition aprons (x=2..6 and x=41..45, y=12..23)
    for y in range(12, 24):
        for x in range(2, 7):
            stripe = ((x + y) % 4) < 2
            col = yl[4] if stripe else ap[1]
            if y == 12:
                col = yl[5] if stripe else st[3]
            elif y >= 22:
                col = yl[2] if stripe else ap[0]
            if x == 2 and (y == 12 or y == 23):
                continue
            c.set(x, y, col)
        for x in range(41, 46):
            stripe = ((x + y) % 4) < 2
            col = yl[3] if stripe else ap[1]
            if y == 12:
                col = yl[4] if stripe else st[3]
            elif y >= 22:
                col = yl[1] if stripe else ap[0]
            if x == 45 and (y == 12 or y == 23):
                continue
            c.set(x, y, col)
    # Hinge pins between main ramp & end flaps
    c.vline(6, 11, 23, st[4])
    c.vline(41, 11, 23, st[2])

    # Deck top surface (x=7..40, y=11..20 — 10px visible 3/4 harbor-blue steel walkway plane!)
    c.hline(7, 40, 11, nv[1])  # back curb edge
    c.hline(7, 40, 12, bl[4])  # crisp yellow/light-blue back deck inner kerb
    for y in range(13, 21):
        for x in range(7, 41):
            if 15 <= y <= 17 and ((x + y) % 5 == 0):
                col = bl[4]  # light salt-scuffed steel tread sheen
            elif y <= 18:
                col = bl[3] if x < 31 else bl[2]
            else:
                col = bl[2]
            c.set(x, y, col)

    # Raised non-slip transverse steel/rubber cleats across the blue deck (every 4px, crisp 1px + shadow)
    for cx in (10, 14, 18, 22, 26, 30, 34, 38):
        for y in range(13, 20):
            c.set(cx, y, cw[4] if y < 17 else tl[5])
            c.set(cx + 1, y, nv[1])  # crisp 1px drop shadow on blue deck

    # Front structural steel I-beam side girder (x=6..41, y=21..24)
    c.hline(6, 41, 21, bl[5])  # bright 3/4 front deck edge
    c.hline(28, 41, 21, bl[4])
    c.hline(6, 41, 22, bl[2])
    c.hline(6, 41, 23, nv[2])
    c.hline(6, 41, 24, nv[0])
    # Girder rivets, rust touch, and white safety load stencil
    for rx in range(9, 40, 6):
        c.set(rx, 22, cw[4])
    for wx in (19, 20, 22, 24, 25, 27):
        c.set(wx, 22, wh[5])
    for rust_x in (13, 33, 34):
        c.set(rust_x, 23, bk[3])

    # Heavy dock rollers underneath ends (x=7..10 and x=37..40, y=25..26)
    for rx0 in (7, 37):
        c.rect(rx0, 25, rx0 + 3, 26, ap[1])
        c.set(rx0 + 1, 25, st[4])
        c.set(rx0 + 2, 26, ap[0])

    # Foreground tubular yellow safety handrail (y=9..21, slim 1-2px pipe leaving blue deck clearly visible!)
    c.hline(7, 40, 9, yl[5])
    c.hline(7, 40, 10, yl[3])
    c.set(6, 10, yl[4])
    c.set(41, 10, yl[2])
    # Slim 1px knee-rail at y=15 so blue deck & cleats shine through above and below
    c.hline(7, 40, 15, yl[4])
    # Foreground vertical stanchions bolted to front girder
    for sx in (7, 15, 23, 31, 40):
        c.vline(sx, 10, 20, yl[5])
        c.set(sx + 1, 10, yl[2])
        c.set(sx + 1, 15, yl[2])
        c.set(sx + 1, 19, yl[2])
        c.set(sx + 1, 20, yl[2])
        c.set(sx, 21, st[5])
        c.set(sx + 1, 21, st[3])
    c.set(19, 9, st[5])
    c.set(34, 9, st[4])

    # Opaque ground cast shadow
    c.shadow_rounded(3, 24, 46, 28, pv[0])
    return c.img


# ---------------------------------------------------------------------------
# 3. jp-j05-harbor-lamp-tall (16x64, 1x4, Class C)
# Tall salt-weathered white steel Japanese harbor pier floodlight pole glowing
# warm golden coastal night light
# ---------------------------------------------------------------------------
def gen_harbor_lamp_tall() -> Image.Image:
    c = Canvas(16, 64)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    cn = R["concrete"]
    pv = R["pavement"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    bk = R["brick"]

    # Octagonal concrete pier pedestal (x=3..12, y=53..60)
    # 3px 3/4 top surface (y=53..55)
    c.hline(4, 11, 53, cn[4])
    c.hline(3, 12, 54, cn[5])
    c.hline(4, 8, 54, cn[6])
    c.hline(3, 12, 55, cn[5])
    # 4 steel anchor bolts on pedestal top
    for bx, by in ((4, 54), (11, 54), (4, 55), (11, 55)):
        c.set(bx, by, st[2])
    # Front beveled concrete facets (y=56..59)
    for y in range(56, 60):
        c.set(3, y, cn[2])
        c.set(4, y, cn[4])
        c.set(5, y, cn[4])
        for x in range(6, 10):
            c.set(x, y, cn[3])
        c.set(10, y, cn[2])
        c.set(11, y, cn[1])
        c.set(12, y, cn[0])
    c.hline(4, 11, 60, cn[0])
    c.set(9, 57, bk[4])  # tiny rust stain drip
    c.set(9, 58, bk[3])

    # Flanged steel pole boot (x=5..10, y=49..54)
    c.rect(6, 49, 9, 54, cw[3])
    c.vline(5, 51, 54, st[3])
    c.vline(10, 51, 54, st[1])
    c.vline(7, 49, 54, wh[5])
    c.hline(5, 10, 54, st[2])

    # Tall cylindrical white-painted steel shaft (x=6..9, y=13..48)
    for y in range(13, 49):
        c.set(6, y, cw[2])
        c.set(7, y, wh[6] if y > 17 else yl[4])  # warm lamp spill near top!
        c.set(8, y, cw[4] if y > 16 else og[5])
        c.set(9, y, cw[1])
    # Pole joint collars & light salt-rust flecks
    for jy in (24, 36):
        c.hline(5, 10, jy, st[4])
        c.hline(5, 10, jy + 1, st[2])
        c.set(6, jy, wh[5])
        c.set(9, jy + 2, bk[4])
    c.set(8, 31, bk[5])
    # Maintenance climbing pegs alternating along upper shaft
    for py, px_side in ((17, 5), (21, 10), (28, 5), (32, 10)):
        c.set(px_side, py, st[3] if px_side == 5 else st[2])

    # Waterproof pier junction box mounted on lower shaft (x=5..10, y=41..47)
    c.hline(5, 10, 41, cw[5])  # 1px 3/4 box top
    c.rect(5, 42, 10, 47, cw[3])
    c.vline(5, 42, 47, cw[4])
    c.vline(10, 42, 47, st[1])
    c.hline(5, 10, 47, st[1])
    c.set(7, 44, yl[4])  # high-voltage warning badge
    c.set(8, 44, og[3])

    # Top twin sodium harbor floodlight assembly (x=1..14, y=1..14)
    # Tiny red maritime obstruction light pip at apex (y=1..2)
    c.set(7, 1, rd[5])
    c.set(8, 1, rd[3])
    c.hline(7, 8, 2, st[3])

    # Upper mounting yoke & angled white aluminum floodlight hoods (y=3..7, 4px 3/4 top!)
    c.hline(3, 12, 3, cw[4])
    c.hline(2, 13, 4, wh[6])
    c.hline(2, 13, 5, cw[4])
    c.hline(1, 14, 6, st[3])
    # Center divider between twin floodlight chambers
    c.vline(7, 3, 12, st[2])
    c.vline(8, 3, 12, st[1])
    # Cooling fin ribs on top hood
    for fx in (4, 6, 9, 11):
        c.set(fx, 4, cw[3])

    # Glowing warm golden-amber sodium floodlight faces (y=7..11, left x=2..6, right x=9..13)
    for lx0, lx1 in ((2, 6), (9, 13)):
        c.rect(lx0, 7, lx1, 11, og[3])
        c.rect(lx0, 7, lx1, 10, og[4])
        c.rect(lx0 + 1, 8, lx1 - 1, 10, yl[4])
        c.hline(lx0 + 1, lx1 - 1, 8, yl[5])
        c.set(lx0 + 2, 9, yl[5])
        # Dark protective visor side walls
        c.vline(lx0 - 1, 6, 11, st[1])
        c.vline(lx1 + 1, 6, 11, st[0])
        c.hline(lx0, lx1, 11, og[4])
        c.hline(lx0, lx1, 12, st[2])

    # Under-yoke steel struts illuminated by golden coastal light (y=12..14)
    c.set(5, 12, og[3])
    c.set(10, 12, og[2])
    c.set(6, 13, yl[3])
    c.set(9, 13, og[3])

    # Cast ground shadow
    c.shadow_rounded(5, 59, 14, 62, pv[0])
    return c.img


# ---------------------------------------------------------------------------
# 4. jp-j05-tide-clock-board (32x48, 2x3, Class B)
# Coastal Japanese fishing-harbor information post showing tide-chart dial,
# weather flags, and spinning anemometer cups on top
# ---------------------------------------------------------------------------
def gen_tide_clock_board() -> Image.Image:
    c = Canvas(32, 48)
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    cd = R["cedar"]
    wd = R["wood"]
    cn = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    ms = R["moss"]

    # Sturdy 3/4 concrete pier plinth (x=4..27, y=38..44: 3px top + 3px front)
    c.hline(5, 26, 38, cn[4])
    c.hline(4, 27, 39, cn[5])
    c.hline(5, 16, 39, cn[6])
    c.hline(4, 27, 40, cn[5])
    for y in range(41, 44):
        for x in range(4, 28):
            col = cn[3] if x < 20 else cn[2]
            if x == 4:
                col = cn[4]
            elif x == 27:
                col = cn[1]
            c.set(x, y, col)
    c.hline(4, 27, 44, cn[0])
    # Touch of coastal harbor moss on lower concrete corner
    c.set(6, 43, ms[2])
    c.set(7, 43, ms[1])
    c.set(24, 43, ms[1])

    # Twin heavy support posts (x=6..8 and x=23..25, y=34..39)
    for px0 in (6, 23):
        c.vline(px0, 34, 39, nv[3])
        c.vline(px0 + 1, 34, 39, nv[2])
        c.vline(px0 + 2, 34, 39, nv[0])
        c.hline(px0 - 1, px0 + 3, 39, st[3])  # steel anchor plate

    # Spinning 3-cup anemometer on left-center mast (y=1..11)
    c.vline(11, 3, 11, st[5])
    c.vline(12, 3, 11, st[2])
    # Horizontal cross arms
    c.hline(6, 17, 4, st[4])
    c.set(11, 2, st[5])
    # Left cup (hollow scoop facing viewer)
    c.rect(4, 3, 6, 5, cw[5])
    c.set(5, 4, st[1])
    c.set(4, 4, wh[6])
    # Right cup (convex shell)
    c.rect(16, 3, 18, 5, cw[4])
    c.set(17, 3, wh[6])
    c.set(18, 5, st[2])
    # Front-center safety orange wind cup!
    c.rect(10, 1, 12, 3, og[4])
    c.set(10, 1, og[5])
    c.set(12, 2, rd[3])

    # Coastal weather flag / wind-pennant mast on right (x=22..30, y=2..11)
    c.vline(22, 2, 11, st[4])
    c.set(22, 1, yl[4])  # brass finial
    # Fluttering maritime warning flags (top orange/white wind pennant + small blue tide flag)
    for fx, fy, fcol in (
        (23, 2, og[5]), (24, 2, og[4]), (25, 3, wh[6]), (26, 3, wh[5]),
        (27, 3, og[4]), (28, 4, og[3]), (29, 4, rd[3]),
        (23, 3, og[4]), (24, 3, og[3]), (25, 4, wh[5]), (26, 4, og[4]), (27, 4, og[3]),
        (23, 4, rd[3]),
        # Lower small blue high-tide pennant
        (23, 6, bl[4]), (24, 6, bl[3]), (25, 7, bl[4]), (26, 7, wh[6]), (27, 7, bl[3]),
        (23, 7, bl[2]), (24, 7, bl[2]),
    ):
        c.set(fx, fy, fcol)

    # Protective 3/4 metal hood roof above cabinet (x=3..28, y=11..16 -> 5px deep top plane)
    c.hline(4, 27, 11, nv[1])
    for y in range(12, 15):
        for x in range(3, 29):
            if x in (3, 28):
                c.set(x, y, nv[0])
            else:
                seam = (x % 5 == 0)
                col = nv[2] if seam else (bl[3] if (x < 18 and y == 12) else nv[3])
                c.set(x, y, col)
    c.hline(3, 28, 15, bl[4])  # bright front drip edge
    c.hline(4, 27, 16, nv[0])  # under-eave shadow

    # Main harbor info cabinet (Class B slim 2px varnished cedar frame, x=4..27, y=16..34)
    c.rect(4, 16, 27, 34, cd[3])
    c.vline(4, 16, 34, cd[4])
    c.vline(5, 17, 33, cd[5])
    c.vline(27, 16, 34, wd[1])
    c.hline(4, 27, 34, wd[1])
    c.hline(5, 26, 33, cd[4])
    # Brass corner reinforces
    for bx, by in ((4, 17), (26, 17), (4, 33), (26, 33)):
        c.set(bx, by, yl[4])

    # Dark recessed instrument face (x=6..25, y=17..32)
    c.rect(6, 17, 25, 32, nv[0])

    # Left: Circular Tide-Chart Dial (潮汐時計, x=7..15, y=18..26, 9x9 round dial)
    cx_d, cy_d = 11, 22
    for y in range(18, 27):
        for x in range(7, 16):
            d2 = (x - cx_d) ** 2 + (y - cy_d) ** 2
            if d2 <= 18:
                if d2 >= 13:
                    c.set(x, y, yl[3] if x <= cx_d else yl[2])  # brass bezel
                else:
                    # Upper half cream sky, lower half blue ocean tide wave!
                    wave_y = cy_d + (1 if (x % 2 == 0) else 0)
                    if y >= wave_y:
                        c.set(x, y, bl[3] if y > wave_y else tl[4])
                    else:
                        c.set(x, y, wh[6])
    # Sun dot & dark navy tide clock hands
    c.set(10, 19, yl[4])
    c.set(11, 22, nv[0])
    c.set(11, 20, nv[0])
    c.set(11, 21, nv[0])
    c.set(13, 22, rd[3])  # red tide pointer hand

    # Right: Sine-wave Tide Graph & Warning Screen (x=17..24, y=18..26)
    c.rect(17, 18, 24, 26, gl[0])
    c.hline(17, 24, 18, st[3])
    # Glowing turquoise S-curve sine-wave tide chart (high -> low -> high)
    sine_pts = [(17, 22), (18, 20), (19, 20), (20, 22), (21, 24), (22, 24), (23, 22), (24, 21)]
    for sx, sy in sine_pts:
        c.set(sx, sy, tl[5])
        if sy + 1 <= 25:
            c.set(sx, sy + 1, bl[2])
    c.set(18, 19, yl[4])  # high-tide peak marker

    # Lower harbor notice & flag key strip (x=7..24, y=28..31)
    c.rect(7, 28, 24, 31, wh[5])
    c.rect(7, 28, 11, 31, bl[3])
    c.set(8, 29, wh[6])
    c.set(10, 30, yl[4])
    for tx in (13, 14, 16, 17, 19):
        c.set(tx, 29, nv[1])
    # Mini warning flag key icons
    c.rect(21, 29, 22, 30, rd[3])
    c.set(23, 29, yl[4])

    # Cast ground shadow
    c.shadow_rounded(5, 43, 30, 46, pv[0])
    return c.img


# ---------------------------------------------------------------------------
# 5. jp-j05-marine-shed-tin (64x48, 4x3, Class A)
# Atmospheric salt-rusted corrugated-tin Japanese fishermen's gear shack with
# sliding timber door, coiled nets, and hanging floats
# ---------------------------------------------------------------------------
def gen_marine_shed_tin() -> Image.Image:
    c = Canvas(64, 48)
    st = R["steel"]
    tl_r = R["tile"]
    bk = R["brick"]
    rt = R["rooftile"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cn = R["concrete"]
    sn = R["stone"]
    pv = R["pavement"]
    gl = R["glass"]
    te = R["teal"]
    md = R["midori"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    sw = R["straw"]
    wh = R["white"]
    ms = R["moss"]

    # Concrete & stone harbor foundation sill (x=5..54, y=39..42)
    for y in range(39, 43):
        for x in range(5, 55):
            if y == 42:
                col = cn[0]
            elif (x // 6) % 2 == 0:
                col = cn[3] if y == 39 else cn[2]
            else:
                col = sn[3] if y == 39 else sn[2]
            if x % 6 == 0 and y >= 40:
                col = cn[1]
            c.set(x, y, col)
    for mx in (7, 8, 18, 35, 36):
        c.set(mx, 41, ms[2])

    # Contiguous organic salt-rust patch helper (coherent multi-pixel rust blotches instead of 1px noise)
    wall_rust_zones = ((8, 35, 16, 39), (15, 24, 20, 28), (37, 30, 44, 34), (47, 20, 52, 24))
    roof_rust_zones = ((6, 4, 14, 7), (18, 8, 28, 10), (35, 5, 44, 9), (45, 12, 54, 15), (10, 13, 19, 15))

    def zone_rust(x: int, y: int, zones: tuple[tuple[int, int, int, int], ...]) -> int:
        for x0, y0, x1, y1 in zones:
            if x0 <= x <= x1 and y0 <= y <= y1:
                cx_z = (x0 + x1) * 0.5
                cy_z = (y0 + y1) * 0.5
                rx_z = max(1.5, (x1 - x0) * 0.55)
                ry_z = max(1.2, (y1 - y0) * 0.55)
                d = ((x - cx_z) / rx_z) ** 2 + ((y - cy_z) / ry_z) ** 2
                if d <= 0.55:
                    return 2
                if d <= 1.05:
                    return 1
        return 0

    # Front corrugated galvanized tin wall (strictly vertical x=6..53, y=16..39)
    for y in range(16, 40):
        for x in range(6, 54):
            if x == 6:
                c.set(x, y, tl_r[1])
                continue
            if x == 53:
                c.set(x, y, st[0])
                continue
            rib = (x - 7) % 3 != 2
            crest = (x - 7) % 3 == 0
            rust = zone_rust(x, y, wall_rust_zones)
            if y <= 17:
                col = bk[1] if rust else tl_r[0]
            elif y == 18:
                col = bk[2] if rust else (tl_r[2] if rib else tl_r[1])
            else:
                if rust == 2:
                    col = rt[4] if crest else (bk[4] if rib else bk[2])
                elif rust == 1:
                    col = bk[4] if crest else (bk[3] if rib else tl_r[2])
                else:
                    col = tl_r[5] if (crest and x < 34) else (tl_r[4] if rib else tl_r[2])
                    if y in (26, 33):
                        col = st[2] if rib else tl_r[1]
            c.set(x, y, col)

    # Sloped corrugated-tin roof (Class A: parallel 14px deep rectangular 3/4 plane x=3..56, y=3..16)
    for y in range(3, 16):
        for x in range(3, 57):
            if x == 3:
                c.set(x, y, st[1])
                continue
            if x == 56:
                c.set(x, y, st[0])
                continue
            if y == 3:
                c.set(x, y, st[1])
                continue
            rib = (x - 4) % 3 != 2
            crest = (x - 4) % 3 == 0
            rust = zone_rust(x, y, roof_rust_zones)
            if y == 9:
                # Overlapping horizontal corrugated roof sheet seam
                col = bk[2] if rust else (st[2] if rib else st[1])
            elif y == 10 and crest:
                col = rt[4] if rust else st[6]
            elif rust == 2:
                col = rt[4] if crest else (bk[4] if rib else bk[2])
            elif rust == 1:
                col = bk[4] if crest else (tl_r[3] if rib else st[2])
            else:
                if crest:
                    col = st[6] if (x < 28 and y < 9) else st[5]
                elif rib:
                    col = tl_r[4] if x < 36 else st[4]
                else:
                    col = tl_r[2] if y > 11 else st[2]
            c.set(x, y, col)
    # Vertical sheet overlap seams on roof
    for sx in (18, 33, 46):
        for y in range(4, 15):
            if zone_rust(sx, y, roof_rust_zones) == 0:
                c.set(sx, y, st[1])

    # Scalloped corrugated front roof drip edge (y=15..16)
    for x in range(4, 56):
        crest = (x - 4) % 3 == 0
        rib = (x - 4) % 3 != 2
        rust = zone_rust(x, 14, roof_rust_zones)
        if crest:
            c.set(x, 15, rt[5] if rust else st[6])
            c.set(x, 16, bk[2] if rust else st[1])
        elif rib:
            c.set(x, 15, bk[4] if rust else st[4])
            c.set(x, 16, st[1])
        else:
            c.set(x, 15, bk[2] if rust else st[2])
            c.set(x, 16, tl_r[0])

    # A couple of authentic coastal typhoon weight stones near roof corners (subtle, without slicing roof plane)
    for sx, sy in ((8, 12), (29, 6), (49, 11)):
        c.rect(sx, sy, sx + 2, sy + 1, sn[4])
        c.set(sx, sy, sn[5])
        c.set(sx + 2, sy + 1, sn[1])

    # Overhead rusty sliding-door iron rail (x=15..38, y=18..19)
    c.hline(15, 38, 18, bk[2])
    c.hline(15, 38, 19, st[1])
    c.set(24, 18, st[4])
    c.set(34, 18, st[4])

    # Weathered sliding cedar timber door (x=21..36, y=20..39), ajar 2px on left!
    c.rect(21, 20, 22, 39, dw[0])  # dark open doorway interior slit
    c.vline(20, 20, 39, wd[1])
    for y in range(20, 40):
        for x in range(23, 37):
            if x == 36 or y == 39:
                col = wd[0]
            elif (x - 23) % 3 == 0:
                col = wd[2]  # vertical cedar plank groove
            else:
                col = cd[4] if (x < 31 and y < 34) else cd[3]
                if (x + y * 3) % 11 == 0:
                    col = cd[2]  # wood grain knot
            c.set(x, y, col)
    # Horizontal timber cross-braces & recessed iron pull handle
    c.hline(23, 35, 24, cd[5])
    c.hline(23, 35, 25, wd[2])
    c.hline(23, 35, 34, cd[4])
    c.hline(23, 35, 35, wd[2])
    c.rect(24, 28, 25, 31, st[1])  # sliding handle pocket
    # Small white faded cooperative stencil on door ("3")
    c.hline(31, 33, 21, wh[4])
    c.set(33, 22, wh[4])
    c.hline(31, 33, 23, wh[4])

    # Dusty sea-glass transom window on right wall (x=39..49, y=21..27)
    c.rect(39, 21, 49, 27, wd[1])
    c.rect(40, 22, 48, 26, gl[2])
    c.vline(44, 22, 26, wd[2])  # center mullion
    c.line(41, 25, 43, 23, gl[5])
    c.line(45, 25, 47, 23, gl[4])
    c.hline(39, 49, 27, cd[3])  # windowsill

    # Hanging vintage glass & buoy fishing floats under left eaves (x=8..19, y=18..33)
    c.vline(11, 18, 22, sw[2])
    c.vline(16, 18, 24, sw[2])
    c.vline(11, 27, 29, sw[1])
    # Plump turquoise-green vintage glass float (浮き玉, x=9..13, y=22..26)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                px_x, px_y = 11 + dx, 24 + dy
                col = te[4] if (dx <= 0 and dy <= 0) else (te[3] if dx <= 1 else te[1])
                c.set(px_x, px_y, col)
    c.set(10, 23, wh[6])  # glass specular glint
    c.set(11, 24, sw[2])  # hemp net cross
    # Orange plastic float (x=14..18, y=24..28)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                px_x, px_y = 16 + dx, 26 + dy
                col = og[4] if (dx <= 0 and dy <= 0) else (og[3] if dx <= 1 else rd[2])
                c.set(px_x, px_y, col)
    c.set(15, 25, og[5])
    # Small crimson float below (x=10..12, y=29..31)
    c.rect(10, 29, 12, 31, rd[3])
    c.set(10, 29, rd[5])
    c.set(12, 31, rd[1])

    # Stacked blue harbor fish crates on right (x=49..59, y=29..42, 3/4 Class A mini boxes)
    # Lower crate (y=36..42)
    c.rect(49, 36, 59, 42, bl[2])
    c.hline(49, 59, 36, bl[4])
    c.vline(59, 36, 42, nv[0])
    c.hline(49, 59, 42, nv[0])
    # Upper crate slightly offset (x=48..58, y=29..35: 3px 3/4 open crate top!)
    c.rect(48, 29, 58, 31, bl[4])
    c.rect(49, 30, 57, 30, nv[1])  # hollow crate interior
    c.hline(48, 58, 31, bl[5])
    c.rect(48, 32, 58, 35, bl[3])
    for vx in (50, 52, 54, 56):
        c.set(vx, 33, nv[1])  # crate ventilation slots
    c.vline(58, 29, 35, nv[1])

    # Coiled green trawl fishing nets & cork floats at foreground right (x=36..51, y=33..44)
    for y in range(33, 45):
        for x in range(36, 52):
            dx = (x - 43.5) / 7.8
            dy = (y - 39.0) / 5.5
            if dx * dx + dy * dy <= 1.0:
                mesh = (x + y) % 2 == 0
                if dy < -0.25 and dx < 0.3:
                    col = md[5] if mesh else te[3]
                elif dy < 0.35:
                    col = md[4] if mesh else md[2]
                else:
                    col = md[2] if mesh else md[0]
                c.set(x, y, col)
    # Yellow & white cork line floats tangled along the net top
    for fx, fy, fcol in (
        (39, 36, yl[4]), (40, 36, yl[3]),
        (43, 35, wh[6]), (44, 35, sw[4]),
        (47, 37, yl[5]), (41, 40, og[4]), (46, 41, wh[5]),
    ):
        c.set(fx, fy, fcol)

    # Leaning bamboo boat-hook gaff pole on right side (x=54..58, y=18..42)
    c.line(55, 18, 52, 33, sw[4])
    c.set(56, 18, st[5])  # steel gaff hook tip
    c.set(56, 19, st[3])

    # Coiled cream mooring rope by left corner (x=7..14, y=38..43)
    for y in range(38, 44):
        for x in range(7, 15):
            if ((x - 10.5) / 4.0) ** 2 + ((y - 40.8) / 2.6) ** 2 <= 1.0:
                ring = int(math.hypot(x - 10.5, (y - 40.8) * 1.4))
                c.set(x, y, sw[5] if (ring % 2 == 0 and y < 42) else sw[3])
    c.set(10, 40, sw[1])

    # Cast ground shadow
    c.shadow_rounded(6, 41, 61, 46, pv[0])
    return c.img


# ---------------------------------------------------------------------------
# 6. jp-j05-coast-guard-box (32x32, 2x2, Class A)
# Weatherproof crimson coastal emergency rescue locker mounted on concrete pad
# holding lifejackets, throw-rope, and rescue pole
# ---------------------------------------------------------------------------
def gen_coast_guard_box() -> Image.Image:
    c = Canvas(32, 32)
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    cn = R["concrete"]
    pv = R["pavement"]
    nv = R["navy"]

    # 3/4 Beveled concrete mounting pad (x=3..28, y=24..28)
    c.hline(4, 27, 24, cn[5])
    c.hline(3, 28, 25, cn[6])
    c.hline(3, 28, 26, cn[3])
    c.hline(3, 28, 27, cn[2])
    c.hline(4, 28, 28, cn[0])
    c.vline(3, 25, 27, cn[4])
    c.vline(28, 25, 27, cn[1])

    # Sloped overhanging weatherproof crimson steel roof (Class A: 6px 3/4 top plane y=2..7, x=4..25)
    c.hline(5, 24, 2, rd[1])
    for y in range(3, 7):
        for x in range(4, 26):
            if x == 4:
                col = rd[2]
            elif x == 25:
                col = rd[0]
            else:
                col = rd[4] if (x < 17 and y <= 4) else rd[3]
                if x == 14:
                    col = rd[2]  # subtle center roof seam rib
            c.set(x, y, col)
    c.hline(4, 25, 7, rd[5])  # crisp 1px sunlit front roof lip
    c.set(25, 7, rd[2])
    c.hline(5, 24, 8, rd[0])  # 1px under-eave shadow

    # Main crimson double-door locker body (x=5..24, y=9..24)
    for y in range(9, 25):
        for x in range(5, 25):
            if y == 24 or x == 24:
                col = rd[0]
            elif x == 5:
                col = rd[2]
            else:
                col = rd[3] if x < 18 else rd[2]
            c.set(x, y, col)

    # Center double-door seam & twin chrome T-latches
    c.vline(14, 9, 23, rd[1])
    c.vline(15, 9, 23, rd[4])
    c.set(13, 16, st[6])
    c.set(13, 17, st[3])
    c.set(16, 16, st[6])
    c.set(16, 17, st[3])

    # Left clear inspection window (x=7..12, y=10..18) showing bright orange lifejackets!
    c.rect(7, 10, 12, 18, st[1])
    c.rect(8, 11, 11, 17, gl[1])
    # Stacked/hanging orange lifejackets with white reflective tape inside
    c.rect(8, 12, 11, 16, og[4])
    c.vline(9, 12, 16, og[5])
    c.hline(8, 11, 14, wh[6])  # reflective chest strap
    c.set(9, 13, nv[0])        # collar gap
    c.set(10, 11, gl[6])       # acrylic glass highlight glint

    # Right clear inspection window (x=17..22, y=10..18) showing coiled yellow rescue throw-rope!
    c.rect(17, 10, 22, 18, st[1])
    c.rect(18, 11, 21, 17, gl[1])
    # Coiled yellow floating rope inside
    c.rect(18, 12, 21, 16, yl[4])
    c.set(18, 12, yl[5])
    c.set(19, 12, yl[5])
    c.set(19, 14, gl[1])       # center of rope coil
    c.set(20, 14, rd[3])       # red rope float tab
    c.set(21, 16, yl[2])
    c.set(20, 11, gl[6])       # glass glint

    # Bold white coastal safety stripe across lower doors (y=20..22) with red rescue cross
    c.rect(6, 20, 23, 22, wh[6])
    c.vline(14, 20, 22, cw[2])  # door split across white stripe
    # Crisp red safety cross emblem on left door & blue wave mark on right door
    c.hline(8, 10, 21, rd[3])
    c.vline(9, 20, 22, rd[3])
    c.hline(18, 21, 21, R["blue"][3])

    # Left side clipped orange rescue throw-bag (x=2..4, y=13..19)
    c.set(4, 13, st[4])
    c.rect(2, 14, 4, 18, og[4])
    c.vline(2, 14, 18, og[5])
    c.hline(2, 4, 16, yl[4])
    c.hline(2, 4, 19, rd[1])

    # Right side mounted long rescue shepherd's hook pole (x=26..29, y=2..25)
    # Curved stainless steel rescue hook at top (y=2..7)
    c.hline(27, 28, 2, st[6])
    c.set(26, 3, st[5])
    c.set(29, 3, st[5])
    c.set(29, 4, st[4])
    c.set(28, 5, st[3])
    c.set(27, 6, st[5])
    # Yellow-and-white fiberglass rescue pole shaft (x=26..27, y=6..25)
    for y in range(6, 26):
        band_white = ((y // 3) % 2 == 0)
        c.set(26, y, wh[6] if band_white else yl[5])
        c.set(27, y, cw[3] if band_white else yl[3])
    # Mounting clips attaching pole to right cabinet wall
    c.hline(25, 27, 11, st[3])
    c.hline(25, 27, 20, st[3])

    # Cast ground shadow
    c.shadow_rounded(4, 27, 30, 30, pv[0])
    return c.img


# ---------------------------------------------------------------------------
# 7. jp-j05-sea-wall-ladder (16x48, 1x3, Class C)
# Bright-yellow painted steel coastal safety climb-out ladder bolted cleanly
# down a concrete seawall edge
# ---------------------------------------------------------------------------
def gen_sea_wall_ladder() -> Image.Image:
    c = Canvas(16, 48)
    cn = R["concrete"]
    pv = R["pavement"]
    yl = R["yellow"]
    st = R["steel"]
    ms = R["moss"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    cr = R["cream"]
    wd = R["wood"]

    # Concrete harbor seawall slice (x=1..14, y=6..46)
    # 5px 3/4 top concrete coping slab (y=6..10)
    c.hline(2, 13, 6, cn[3])
    for y in range(7, 10):
        for x in range(1, 15):
            col = cn[5] if x < 10 else cn[4]
            if (x + y * 5) % 9 == 0:
                col = cn[4]
            c.set(x, y, col)
    c.hline(1, 14, 10, cn[6])  # crisp front coping bevel edge
    c.set(14, 10, cn[3])

    # Vertical concrete seawall face descending to water (y=11..43)
    for y in range(11, 44):
        for x in range(1, 15):
            if x == 1:
                col = cn[2]
            elif x == 14:
                col = pv[0]
            elif y < 22:
                col = cn[3] if ((x * 3 + y) % 11 != 0) else cn[2]
            elif y < 34:
                col = cn[2] if ((x * 5 + y) % 9 != 0) else pv[2]
            elif y < 39:
                # Damp tidal zone
                col = pv[2] if ((x + y) % 3 != 0) else pv[1]
            else:
                # Intertidal sea-moss & barnacle zone (y=39..43)
                col = ms[1] if ((x + y) % 2 == 0) else pv[1]
            if y in (21, 32) and 1 < x < 14:
                col = cn[1]  # horizontal concrete formwork joint
            c.set(x, y, col)

    # Pale barnacle speckles & green sea-moss near waterline (y=38..43)
    for bx, by in ((2, 39), (3, 41), (7, 42), (12, 40), (13, 42)):
        c.set(bx, by, cr[4])
    for mx, my in ((2, 42), (6, 41), (8, 43), (11, 42)):
        c.set(mx, my, ms[2])

    # Sparkling turquoise harbor waterline & white foam ripple at very bottom (y=44..46)
    c.hline(1, 14, 44, tl[2])
    c.hline(2, 13, 45, tl[3])
    for wx in (3, 4, 8, 9, 12):
        c.set(wx, 44, wh[5])  # lapping sea foam against concrete & ladder bottom
    for bx in (5, 6, 10, 11):
        c.set(bx, 45, bl[3])
    c.hline(3, 12, 46, bl[1])

    # Bright-yellow steel climb-out ladder (x=3..12, y=1..44)
    # 3/4 Top curved gooseneck grab-arch handrails rising above pier coping (y=1..10)
    for side_x in (4, 10):
        # Back leg anchored into concrete top at y=7
        c.set(side_x + 1, 7, st[2])
        c.set(side_x + 1, 6, yl[2])
        c.set(side_x + 1, 5, yl[2])
        c.set(side_x + 1, 4, yl[2])
        c.set(side_x + 1, 3, yl[3])
        # Top arch curve (y=1..2)
        c.set(side_x, 1, yl[5])
        c.set(side_x + 1, 1, yl[4])
        c.set(side_x - 1, 2, yl[4])
        c.set(side_x, 2, yl[5])
        c.set(side_x + 1, 2, yl[3])
        # Front vertical rail coming forward over coping curb (y=3..10)
        for y in range(3, 11):
            c.set(side_x, y, yl[5] if y < 8 else yl[4])
            c.set(side_x - 1, y, wd[1])  # crisp warm dark outline
        # Front steel anchor flange on pier edge (y=9..10)
        c.set(side_x - 1, 9, st[4])
        c.set(side_x + 1, 9, st[3])

    # Vertical ladder stringer rails bolted down seawall face (y=11..44)
    for y in range(11, 45):
        # Cast shadow of vertical rails onto concrete wall (2px right offset)
        if y < 44:
            c.set(6, y, pv[0])
            c.set(12, y, pv[0])
        # Left stringer (x=4..5)
        c.set(4, y, yl[5] if y < 36 else yl[3])
        c.set(5, y, yl[3] if y < 36 else yl[1])
        # Right stringer (x=10..11)
        c.set(10, y, yl[4] if y < 36 else yl[3])
        c.set(11, y, yl[2] if y < 36 else yl[1])

    # Steel wall-standoff mounting brackets (y=13, 23, 33, 41)
    for by in (13, 23, 33, 41):
        c.set(3, by, st[4])
        c.set(5, by, st[2])
        c.set(9, by, st[3])
        c.set(11, by, st[1])

    # 6 Horizontal non-slip yellow steel rungs (every 5px: y=14, 19, 24, 29, 34, 39)
    for ry in (14, 19, 24, 29, 34, 39):
        # Cast rung shadow on concrete wall 2px below!
        c.hline(6, 9, ry + 2, pv[0])
        # Rung top highlight & bottom bar
        top_col = yl[5] if ry < 39 else yl[4]
        bot_col = yl[2] if ry < 39 else yl[1]
        c.hline(5, 10, ry, top_col)
        c.hline(5, 10, ry + 1, bot_col)

    return c.img


# ---------------------------------------------------------------------------
# 8. jp-j05-fish-clean-sink (48x32, 3x2, Class A)
# Practical weathered concrete harbor fish-washing trough with twin brass
# spigots, cutting board, and blue scrub brush
# ---------------------------------------------------------------------------
def gen_fish_clean_sink() -> Image.Image:
    c = Canvas(48, 32)
    cn = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cd = R["cedar"]
    wd = R["wood"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    tl_r = R["tile"]
    ms = R["moss"]

    # Wet concrete ground puddle & iron floor drain grate underneath (y=26..30)
    c.shadow_rounded(4, 26, 45, 30, pv[0])
    c.rect(18, 28, 24, 30, st[1])
    for gx in (19, 21, 23):
        c.vline(gx, 28, 30, st[3])
    # Subtle wet sheen puddle around floor drain
    for wx, wy in ((15, 29), (16, 29), (17, 29), (25, 29), (26, 29)):
        c.set(wx, wy, gl[2])

    # Left & right thick concrete support leg piers (y=23..28)
    for lx0, lx1 in ((4, 11), (35, 42)):
        for y in range(23, 28):
            for x in range(lx0, lx1 + 1):
                col = cn[3] if x < lx1 - 1 else cn[1]
                if x == lx0:
                    col = cn[4]
                if y == 27:
                    col = cn[0]
                c.set(x, y, col)
    c.set(5, 26, ms[2])
    c.set(36, 26, ms[1])

    # Under-sink PVC/iron drain pipe & tucked blue plastic harbor bucket (y=23..28)
    c.vline(20, 23, 28, st[4])
    c.vline(21, 23, 28, st[2])
    # Small blue bucket under right side (x=27..32, y=23..27)
    c.rect(27, 23, 32, 27, bl[3])
    c.vline(27, 23, 27, bl[4])
    c.vline(32, 23, 27, nv[1])
    c.hline(27, 32, 23, bl[5])
    c.hline(28, 31, 27, nv[0])
    c.set(26, 25, wh[5])  # white wire bucket bail handle

    # Raised concrete splashback wall at rear (x=4..42, y=3..10: 3px 3/4 top + front face)
    c.hline(5, 41, 3, cn[4])
    c.hline(4, 42, 4, cn[6])
    c.hline(4, 42, 5, cn[5])
    for y in range(6, 11):
        for x in range(4, 43):
            col = cn[4] if x < 28 else cn[3]
            if x == 4:
                col = cn[5]
            elif x == 42:
                col = cn[1]
            c.set(x, y, col)
    # Exposed galvanized water supply pipe along splashback (y=7)
    c.hline(8, 36, 7, st[4])
    c.hline(8, 36, 8, st[2])

    # Deep 3/4 concrete washing trough (Class A: 10px 3/4 basin top y=10..19 + 4px front apron y=20..23)
    # Outer rim walls (x=3..43, y=10..19)
    c.rect(3, 10, 43, 19, cn[5])
    c.hline(3, 43, 10, cn[4])
    c.hline(3, 43, 18, cn[6])
    c.hline(3, 43, 19, cn[5])
    c.vline(3, 10, 19, cn[5])
    c.vline(43, 10, 19, cn[2])

    # Recessed wet concrete trough interior (x=5..41, y=11..17)
    c.rect(5, 11, 41, 13, cn[1])  # shaded inner back wall of trough
    c.vline(5, 11, 17, cn[2])
    # Shimmering shallow wash water in left/center basin (x=6..26, y=13..17)
    for y in range(13, 18):
        for x in range(6, 27):
            col = tl[2] if y == 13 else (gl[3] if (x + y) % 3 != 0 else tl[3])
            c.set(x, y, col)
    # Water ripples & drain strainer
    c.rect(14, 15, 16, 16, st[2])
    c.set(15, 15, st[0])
    c.hline(9, 12, 14, gl[5])
    c.set(10, 14, wh[6])
    c.hline(19, 22, 16, gl[5])

    # Twin gleaming brass spigots with red valve wheels projecting over basin (x=13 and x=31)
    for sx, dripping in ((13, True), (31, False)):
        # Red tap wheel at y=5..6
        c.hline(sx - 1, sx + 1, 5, rd[4])
        c.set(sx, 4, rd[5])
        c.set(sx, 6, rd[2])
        # Brass arched neck & nozzle (y=7..11)
        c.set(sx, 7, yl[4])
        c.set(sx, 8, yl[5])
        c.set(sx + 1, 8, yl[4])
        c.set(sx + 1, 9, yl[5])
        c.set(sx + 1, 10, og[3])
        if dripping:
            c.set(sx + 1, 12, gl[6])  # sparkling falling water drop!
            c.set(sx + 1, 14, wh[6])  # splash ring in water

    # Thick seasoned cedar cutting board bridged over right half of trough (x=26..40, y=11..19)
    for y in range(11, 18):
        for x in range(26, 41):
            col = cd[5] if (y % 2 == 0 and x < 38) else cd[4]
            if x == 26:
                col = cd[6]
            elif x == 40:
                col = cd[2]
            c.set(x, y, col)
    # 2px front end-grain thickness of cutting board resting on rim (y=18..19)
    c.hline(26, 40, 18, cd[3])
    c.hline(26, 40, 19, wd[2])
    c.vline(25, 12, 17, pv[0])  # board shadow into water

    # Fresh silver-blue coastal fish (mackerel) & stainless scaling knife on cutting board!
    c.hline(28, 33, 13, bl[3])
    c.hline(28, 33, 14, wh[6])
    c.set(27, 13, tl_r[4])  # fish head
    c.set(34, 13, bl[2])    # forked tail
    c.set(34, 14, tl_r[4])
    # Gleaming scaling knife beside fish (x=30..38, y=16)
    c.hline(30, 34, 16, st[6])
    c.hline(31, 34, 15, st[4])
    c.hline(35, 38, 16, wd[2])  # dark wooden knife handle

    # Bright blue harbor scrub brush perched on front-left concrete rim (x=7..12, y=17..19)
    c.hline(7, 12, 17, bl[5])
    c.hline(7, 12, 18, bl[3])
    c.hline(7, 12, 19, wh[6])  # crisp white scrub bristles!
    c.set(13, 18, cn[2])

    # Concrete trough front apron wall (x=3..43, y=20..23)
    for y in range(20, 24):
        for x in range(3, 44):
            if y == 23:
                col = cn[0]
            elif x == 3:
                col = cn[4]
            elif x == 43:
                col = cn[1]
            else:
                col = cn[3] if y == 20 else cn[2]
                # Dark wet overflow streaks down front concrete
                if x in (9, 10, 20, 21, 33) and y <= 22:
                    col = cn[1]
            c.set(x, y, col)

    return c.img


# ---------------------------------------------------------------------------
# 9. jp-j05-lighthouse-bench (64x32, 4x2, Class A)
# Romantic Japanese cape overlook crisp white-painted wooden fence framing a
# breezy coastal bench and wild yellow flowers
# ---------------------------------------------------------------------------
def gen_lighthouse_bench() -> Image.Image:
    c = Canvas(64, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    nv = R["navy"]
    st = R["steel"]
    fl = R["foliage"]
    lw = R["lawn"]
    yl = R["yellow"]
    og = R["orange"]
    pv = R["pavement"]
    tl_r = R["tile"]

    # Ground cast shadow under fence, flowers, and bench
    c.shadow_rounded(3, 21, 61, 24, pv[0])
    c.shadow_rounded(16, 25, 49, 29, pv[0])

    # Back crisp white-painted wooden cape overlook fence (x=2..61, y=2..21)
    # Two horizontal white rails first (upper y=6..8, lower y=13..15)
    for ry in (6, 13):
        c.hline(2, 61, ry, wh[6])      # 1px sunlit 3/4 rail top thickness
        c.hline(2, 61, ry + 1, cw[4])  # front rail face
        c.hline(2, 61, ry + 2, cw[1])  # bottom edge shadow
        c.set(2, ry, cw[3])
        c.set(61, ry + 1, cw[1])
        c.set(61, ry + 2, cw[0])

    # 5 sturdy square white-painted wooden fence posts (x=4..6, 17..19, 30..32, 43..45, 56..58)
    post_xs = (4, 17, 30, 43, 56)
    for px0 in post_xs:
        # Chamfered 3/4 post cap (y=2..4)
        c.hline(px0, px0 + 2, 2, wh[6])
        c.hline(px0, px0 + 2, 3, wh[5])
        c.set(px0 + 2, 3, cw[3])
        c.hline(px0, px0 + 2, 4, cw[2])  # cap neck shadow
        # Vertical post shaft (y=5..21)
        for y in range(5, 22):
            weathered = y >= 19
            c.set(px0, y, cw[4] if weathered else wh[6])
            c.set(px0 + 1, y, cw[3] if weathered else wh[5])
            c.set(px0 + 2, y, cw[1] if weathered else cw[2])
        c.hline(px0, px0 + 2, 21, cw[0])
        # 1px post shadow cast onto horizontal rails to the right
        if px0 + 3 <= 61:
            for ry in (6, 7, 13, 14):
                c.set(px0 + 3, ry, cw[2])

    # Breezy coastal park bench centered in front of the fence (x=16..47, y=10..27, Class A)
    # Backrest vertical cast-iron / deep-navy straps (x=19, 31..32, 44)
    for fx in (19, 31, 32, 44):
        c.vline(fx, 10, 18, nv[1])

    # Two warm honey-cedar backrest slats (y=10..12 and y=14..16, x=17..46)
    for sy in (10, 14):
        c.hline(17, 46, sy, cd[6])      # top edge highlight
        c.hline(17, 46, sy + 1, cd[4])  # warm cedar plank face
        c.hline(17, 46, sy + 2, wd[2])  # bottom plank shadow
        c.set(17, sy + 1, cd[5])
        c.set(46, sy + 1, wd[2])
        # Brass carriage bolts at strap positions
        for bx in (19, 31, 44):
            c.set(bx, sy + 1, cd[6])

    # Deep 3/4 bench seat plane (Class A: 5px top surface y=17..21 + 1px front lip y=22, x=16..47)
    # 3 distinct cedar seat slats with 3/4 depth!
    c.hline(17, 46, 17, cd[5])
    c.hline(17, 46, 18, cd[4])
    c.hline(17, 46, 19, wd[3])  # slat gap groove
    c.hline(16, 47, 19, cd[6])
    c.hline(17, 46, 19, cd[5])
    for x in range(18, 46, 2):
        c.set(x, 19, wd[3])     # subtle slat seam line
    c.hline(16, 47, 20, cd[6])
    c.hline(16, 47, 21, cd[5])
    c.hline(16, 47, 22, cd[3])  # front bullnose edge
    c.hline(17, 46, 23, wd[0])  # under-seat shadow bar

    # Curved dark navy/iron armrests & front/back legs (3/4 leg depth offset!)
    # Recessed back legs (y=23..25)
    for blx in (19, 44):
        c.vline(blx, 23, 25, nv[0])
    # Curved armrests (x=16..17 and x=46..47, y=15..22)
    for ax, shade in ((16, nv[3]), (46, nv[2])):
        c.hline(ax, ax + 1, 15, st[4])  # curved top of armrest
        c.vline(ax, 16, 22, shade)
        c.vline(ax + 1, 16, 22, nv[0])
    # Foreground cast-iron legs stepping forward (y=23..27)
    for flx in (17, 31, 45):
        c.vline(flx, 23, 27, nv[2])
        c.vline(flx + 1, 23, 27, nv[0])
        c.set(flx, 27, st[3])  # iron foot pad glint

    # Wild yellow coastal flowers & cape greenery flanking both sides of the bench!
    # Layered organic foliage clusters (left x=2..16, right x=47..61, y=15..27)
    foliage_blobs = [
        # Left cluster
        (5, 22, 3.5, 2.5), (9, 21, 4.0, 3.0), (13, 23, 3.5, 2.5), (4, 24, 2.8, 2.0), (10, 24, 4.2, 2.2),
        # Right cluster
        (50, 23, 3.5, 2.5), (54, 21, 4.2, 3.0), (58, 23, 3.5, 2.4), (53, 24, 4.5, 2.2), (59, 24, 2.6, 2.0),
    ]
    for cx_f, cy_f, rx_f, ry_f in foliage_blobs:
        for y in range(int(cy_f - ry_f - 1), int(cy_f + ry_f + 2)):
            for x in range(int(cx_f - rx_f - 1), int(cx_f + rx_f + 2)):
                d = ((x - cx_f) / rx_f) ** 2 + ((y - cy_f) / ry_f) ** 2
                if d <= 0.95 + 0.15 * (((x * 7 + y * 13) % 5) - 2):
                    if y < cy_f - 0.5 and ((x + y) % 2 == 0):
                        col = fl[5]
                    elif y < cy_f + 0.8:
                        col = lw[3] if ((x * 3 + y) % 2 == 0) else fl[3]
                    else:
                        col = fl[1] if y > cy_f + 1.3 else fl[2]
                    c.set(x, y, col)

    # Bright wild yellow cape daisies / coastal blossoms (tsuwabuki) & tiny white sea buds
    blossoms = [
        (5, 19), (8, 18), (11, 20), (14, 22), (7, 22), (3, 22),
        (50, 21), (53, 18), (56, 20), (59, 21), (52, 23), (57, 23),
    ]
    for bx, by in blossoms:
        c.set(bx, by, og[3])       # warm golden flower center
        c.set(bx - 1, by, yl[5])   # bright yellow petals
        c.set(bx + 1, by, yl[4])
        c.set(bx, by - 1, yl[5])
        if (bx + by) % 2 == 0:
            c.set(bx, by + 1, yl[3])
    for wx, wy in ((10, 18), (12, 23), (51, 19), (55, 22)):
        c.set(wx, wy, wh[6])       # tiny white coastal alyssum accent

    return c.img


# ---------------------------------------------------------------------------
# 10. jp-j05-sea-mail-post (16x32, 1x2, Class C)
# Beloved Japanese island-cape retro cylindrical ocean-view mailbox weathered
# lightly by salty air with a perched gull
# ---------------------------------------------------------------------------
def gen_sea_mail_post() -> Image.Image:
    c = Canvas(16, 32)
    rd = R["red"]
    ak = R["aka"]
    og = R["orange"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl_r = R["tile"]
    st = R["steel"]
    cn = R["concrete"]
    pv = R["pavement"]
    yl = R["yellow"]
    ik = R["ink"]

    # Concrete & cast-iron round base plinth (x=3..12, y=26..29)
    c.hline(4, 11, 26, st[2])
    c.hline(3, 12, 27, cn[4])
    c.set(4, 27, cn[5])
    c.set(11, 27, cn[2])
    c.hline(3, 12, 28, cn[2])
    c.hline(4, 11, 29, cn[0])

    # Retro cylindrical Japanese pillar postbox (丸型ポスト, x=3..12, y=9..26)
    # 3/4 Domed top cap (5px elliptical dome y=9..13)
    c.hline(5, 10, 9, rd[4])
    c.set(5, 9, rd[5])
    c.set(6, 9, rd[5])
    c.hline(4, 11, 10, rd[4])
    c.set(4, 10, rd[5])
    c.set(5, 10, og[4])
    c.set(10, 10, rd[3])
    c.set(11, 10, rd[2])
    # Overhanging dome brim (y=11..12)
    c.hline(3, 12, 11, rd[4])
    c.set(3, 11, rd[3])
    c.set(4, 11, rd[5])
    c.set(5, 11, rd[5])
    c.set(11, 11, rd[2])
    c.set(12, 11, rd[1])
    c.hline(3, 12, 12, rd[2])
    c.set(4, 12, rd[4])
    c.set(12, 12, rd[0])

    # Cylindrical cast-iron body (x=4..11, y=13..25) with true cylindrical shading
    for y in range(13, 26):
        c.set(4, y, rd[2])
        c.set(5, y, rd[5])  # specular highlight column
        c.set(6, y, rd[4])
        c.set(7, y, rd[3])
        c.set(8, y, rd[3])
        c.set(9, y, rd[2])
        c.set(10, y, rd[1])
        c.set(11, y, rd[0])

    # Protruding mail-slot hood & dark horizontal mail slot (y=13..15)
    c.hline(4, 10, 13, rd[4])
    c.set(5, 13, rd[5])
    c.hline(5, 9, 14, ik[0])  # recessed dark mail drop slot!
    c.hline(5, 9, 15, rd[1])

    # Molded horizontal cast-iron collar rings (y=16, y=21, y=25)
    for ry in (16, 21, 25):
        c.set(3, ry, rd[2])
        c.set(4, ry, rd[4])
        c.set(5, ry, og[4] if ry < 25 else ak[5])
        c.set(11, ry, rd[1])
        c.set(12, ry, rd[0])

    # Charming island-ferry blue & white enamel collection timetable plate (x=5..9, y=17..20)
    c.rect(5, 17, 9, 20, bl[3])
    c.hline(5, 9, 17, wh[6])   # white enamel header
    c.set(6, 18, wh[5])
    c.set(8, 18, yl[4])
    c.set(6, 19, wh[5])
    c.set(8, 19, wh[5])
    c.vline(9, 17, 20, nv[1])

    # Subtle coastal salt-air weathering & tiny white 〒 mark on lower belly (y=22..25)
    c.hline(6, 8, 22, wh[5])
    c.set(7, 23, wh[5])
    c.set(6, 24, ak[6])  # light salt patina fleck
    c.set(9, 24, ak[4])

    # Perched crisp white seagull (ウミネコ) atop the postbox dome (y=1..9)!
    # Orange-yellow gull legs standing on dome + 1px shadow on red cap
    c.set(6, 8, og[4])
    c.set(8, 8, og[3])
    c.set(7, 9, rd[1])
    c.set(9, 9, rd[1])
    # Gull head facing left (x=5..7, y=1..3) & yellow beak (x=3..4, y=2)
    c.hline(5, 7, 1, wh[6])
    c.hline(5, 7, 2, wh[6])
    c.set(5, 2, ik[0])   # crisp dark gull eye
    c.set(3, 2, rd[3])   # umineko red tip on yellow bill!
    c.set(4, 2, yl[4])
    c.hline(5, 8, 3, wh[6])
    c.set(8, 3, cw[4])
    # Plump white breast & folded slate-blue wing + dark wingtip/tail (y=4..7)
    c.hline(5, 10, 4, wh[6])
    c.hline(7, 10, 4, tl_r[5])
    c.hline(5, 11, 5, wh[6])
    c.hline(7, 10, 5, tl_r[4])
    c.set(11, 5, st[2])
    c.hline(5, 12, 6, cw[4])
    c.set(5, 6, wh[5])
    c.set(6, 6, wh[6])
    c.set(9, 6, tl_r[3])
    c.set(10, 6, st[2])
    c.set(11, 6, nv[0])  # dark primary wingtips
    c.set(12, 6, wh[6])  # white tail feather tip
    c.hline(6, 9, 7, cw[3])

    # Cast ground shadow
    c.shadow_rounded(4, 28, 14, 30, pv[0])
    return c.img


# ---------------------------------------------------------------------------
# Manifest & Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j05-ferry-ticket-hut", 3, 3, "A", "Island ferry ticket kiosk, timetable & lifebuoy", gen_ferry_ticket_hut),
    ("jp-j05-ferry-gangplank", 3, 2, "A", "Blue & yellow ferry boarding ramp & handrails", gen_ferry_gangplank),
    ("jp-j05-harbor-lamp-tall", 1, 4, "C", "White steel pier floodlight glowing golden", gen_harbor_lamp_tall),
    ("jp-j05-tide-clock-board", 2, 3, "B", "Harbor tide-chart dial, flags & anemometer", gen_tide_clock_board),
    ("jp-j05-marine-shed-tin", 4, 3, "A", "Salt-rusted tin fishermen's shack, nets & floats", gen_marine_shed_tin),
    ("jp-j05-coast-guard-box", 2, 2, "A", "Crimson rescue locker, lifejackets & hook pole", gen_coast_guard_box),
    ("jp-j05-sea-wall-ladder", 1, 3, "C", "Yellow steel climb-out ladder on seawall edge", gen_sea_wall_ladder),
    ("jp-j05-fish-clean-sink", 3, 2, "A", "Concrete fish-washing trough, brass taps & board", gen_fish_clean_sink),
    ("jp-j05-lighthouse-bench", 4, 2, "A", "Cape white wooden fence, bench & wild flowers", gen_lighthouse_bench),
    ("jp-j05-sea-mail-post", 1, 2, "C", "Retro ocean-view island mailbox with seagull", gen_sea_mail_post),
]


def draw_checker(draw: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int, cell: int = 8) -> None:
    c1 = (36, 40, 52, 255)
    c2 = (44, 49, 64, 255)
    for yy in range(0, h, cell):
        for xx in range(0, w, cell):
            col = c1 if ((xx // cell + yy // cell) % 2 == 0) else c2
            draw.rectangle([x0 + xx, y0 + yy, x0 + min(w, xx + cell) - 1, y0 + min(h, yy + cell) - 1], fill=col)


def build_preview(rendered: list[tuple[str, int, int, str, str, Image.Image]]) -> None:
    cols = 2
    rows = 5
    card_w = 430
    card_h = 340
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 23, 31, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J05_B08 - Island Ferry Pier, Coastal Infra & Lighthouse Overlook | 4x + 1x | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fcls, desc, img) in enumerate(rendered):
        r = idx // cols
        c_idx = idx % cols
        cx = pad + c_idx * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(27, 31, 41, 255), outline=(62, 70, 88, 255))
        draw.text((cx + 12, cy + 10), f"{idx + 1}. {item_id}", fill=(246, 204, 124, 255), font=font)
        draw.text(
            (cx + 12, cy + 26),
            f"{img.width}x{img.height} ({tw}x{th}, Class {fcls}) {desc}",
            fill=(180, 188, 204, 255),
            font=font,
        )

        # 1x thumbnail in top-right corner
        thumb_pad = 6
        tx = cx + card_w - img.width - thumb_pad * 2 - 12
        ty = cy + 10
        draw_checker(draw, tx, ty, img.width + thumb_pad * 2, img.height + thumb_pad * 2, cell=4)
        draw.rectangle(
            [tx, ty, tx + img.width + thumb_pad * 2 - 1, ty + img.height + thumb_pad * 2 - 1],
            outline=(82, 92, 114, 255),
        )
        sheet.alpha_composite(img, (tx + thumb_pad, ty + thumb_pad))
        draw.text((tx, ty + img.height + thumb_pad * 2 + 3), "1x", fill=(148, 156, 174, 255), font=font)

        # 4x nearest-neighbor centerpiece
        up = img.resize((img.width * 4, img.height * 4), resample=Image.Resampling.NEAREST)
        ux = cx + (card_w - up.width) // 2
        uy = cy + 58 + (card_h - 70 - up.height) // 2
        draw_checker(draw, ux, uy, up.width, up.height, cell=8)
        sheet.alpha_composite(up, (ux, uy))
        draw.rectangle([ux - 1, uy - 1, ux + up.width, uy + up.height], outline=(78, 88, 110, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, str, Image.Image]] = []
    for item_id, tw, th, fcls, desc, fn in ITEMS:
        img = fn()
        assert img.size == (tw * 16, th * 16), f"{item_id}: size {img.size} != {(tw * 16, th * 16)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, tw, th, fcls, desc, img))
        print(f"[OK] {out_path.name} ({img.width}x{img.height}, Class {fcls})")

    build_preview(rendered)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
