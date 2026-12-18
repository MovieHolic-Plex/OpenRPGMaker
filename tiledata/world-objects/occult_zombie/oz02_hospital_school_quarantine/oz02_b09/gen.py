#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b09.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b09
Title: 방송국 비상 송출·대피 방송 장비 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult disaster broadcast RPG top-down
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w02-brd-desk — 64x32px (4x2, Class A)
# 재난 속보 비상 뉴스 스튜디오 데스크 — Emergency broadcast anchor desk flashing
# red 'ALERT' graphics with scattered scripts.
# ---------------------------------------------------------------------------
def make_brd_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    pnk = R["pink"]
    aka = R["aka"]
    cha = R["cha"]
    nav = R["navy"]

    # Grounded studio floor contact shadow + crimson LED underglow reflection
    c.hline(5, 58, 30, ink[0])
    c.hline(3, 60, 29, ink[0])
    c.hline(6, 57, 28, kur[0])
    c.hline(16, 47, 30, red[0])
    c.hline(22, 41, 29, red[1])

    # --- Curved / Angled 3/4 News Studio Desk Body ---
    # Top plane spans y=5..15 with angled side wings and recessed anchor back
    for y in range(5, 16):
        # Taper outer wings slightly at top (y=5..8)
        inset = max(0, 9 - y)
        x0 = 3 + inset
        x1 = 60 - inset
        c.hline(x0, x1, y, ink[0])
        if y == 5:
            # Back outer rim (recessed anchor cutout at x=21..42)
            c.hline(x0 + 1, 20, y, stl[4])
            c.hline(43, x1 - 1, y, stl[3])
            c.Rect_cut = True
            c.hline(21, 42, y, None)  # Anchor seating recess at back center
        elif y == 6:
            c.hline(x0 + 1, 20, y, stl[5])
            c.hline(21, 42, y, ink[0])  # Inner rim outline of anchor cutout
            c.hline(43, x1 - 1, y, stl[4])
        else:
            # Glossy dark slate/acrylic studio tabletop with left-top light gradient
            for x in range(x0 + 1, x1):
                if x < x0 + 5:
                    col = stl[4] if y < 11 else stl[3]
                elif x > x1 - 5:
                    col = stl[2] if y < 11 else stl[1]
                else:
                    # Center dark glass inlay panel
                    if 13 <= x <= 50 and 8 <= y <= 13:
                        col = gls[2] if (x + y) % 7 == 0 else (gls[1] if x < 34 else gls[0])
                    else:
                        col = kur[3] if x < 32 else kur[2]
                c.px(x, y, col)

    # Top inner bevel highlight along anchor recess & front lip
    c.hline(21, 42, 7, stl[4])
    c.hline(4, 59, 14, stl[5])
    # Glowing crimson LED edge trim separating top plane and front vertical face (y=15)
    c.px(3, 15, ink[0])
    c.px(60, 15, ink[0])
    c.hline(4, 12, 15, red[2])
    c.hline(13, 50, 15, red[4])
    c.hline(20, 43, 15, pnk[4])
    c.hline(51, 59, 15, red[2])

    # --- Props on Studio Tabletop (y=4..14) ---
    # Flush preview monitor embedded in desk center-left (x=25..34, y=8..12)
    c.frame(25, 8, 34, 12, ink[0])
    c.rect(26, 9, 33, 11, nav[1])
    c.hline(26, 33, 9, red[3])
    c.hline(27, 31, 10, wht[5])
    c.px(32, 11, aka[6])

    # Scattered emergency news scripts (white pages with red BREAKING headers)
    # Page 1: skewed stack on left-center (x=14..21, y=8..12)
    c.rect(14, 9, 20, 12, cwh[3])
    c.rect(15, 8, 21, 11, wht[5])
    c.hline(16, 20, 8, red[3])  # urgent red header
    c.hline(16, 19, 10, kur[3])
    # Page 2: slipped sheet near right wing (x=38..45, y=9..13)
    c.rect(38, 10, 44, 13, wht[5])
    c.hline(39, 43, 10, red[4])
    c.hline(39, 42, 12, kur[3])
    # Page 3: loose sheet overlapping front lip at x=46..50, y=11..15
    c.rect(46, 11, 50, 14, cwh[4])
    c.hline(47, 49, 12, red[2])
    c.hline(47, 49, 15, wht[4])  # overhanging front edge by 1px!

    # Anchor studio mug / spilled coffee cup on left wing (x=8..10, y=9..12)
    c.rect(8, 9, 10, 12, ink[0])
    c.rect(8, 9, 9, 11, wht[5])
    c.px(9, 9, cha[3])  # dark coffee inside rim

    # Twin gooseneck broadcast microphones rising from desk (x=22 & x=37)
    for mx in (22, 37):
        c.px(mx, 10, ink[0])
        c.px(mx, 9, stl[2])
        c.px(mx, 8, kur[2])
        c.px(mx, 6, kur[1])
        c.px(mx, 5, red[4])  # live red mic ring
        c.px(mx, 4, kur[2])  # foam capsule tip
        c.px(mx, 7, stl[3])

    # --- Front Vertical Face (y=16..28) ---
    c.rect(3, 16, 60, 28, ink[0])

    # Brushed steel curved side wings (left x=4..12, right x=51..59)
    for y in range(16, 28):
        # Left wing (lit from top-left)
        for x in range(4, 13):
            col = stl[4] if x <= 6 else (stl[3] if x <= 10 else stl[2])
            if y in (19, 23):
                col = red[3] if 5 <= x <= 11 else stl[1]
            elif y == 27:
                col = kur[1]
            c.px(x, y, col)
        # Right wing (in cool shadow)
        for x in range(51, 60):
            col = stl[3] if x <= 53 else (stl[2] if x <= 56 else stl[1])
            if y in (19, 23):
                col = red[2] if 52 <= x <= 58 else kur[1]
            elif y == 27:
                col = kur[0]
            c.px(x, y, col)

    # Central Illuminated Breaking-News Lightbox Panel (x=13..50, y=16..27)
    c.frame(13, 16, 50, 27, kur[1])
    c.rect(14, 17, 49, 24, red[1])
    # Diagonal broadcast graphic slash streaks in lightbox background
    for x in range(14, 50):
        for y in range(17, 25):
            if (x + y * 2) % 9 in (0, 1):
                c.px(x, y, red[2])
            elif y == 17:
                c.px(x, y, red[3])

    # Amber/white emergency hazard triangle icon on left of lightbox (x=15..19, y=18..22)
    c.px(17, 18, aka[7])
    c.hline(16, 18, 19, aka[6])
    c.hline(16, 18, 20, aka[6])
    c.hline(15, 19, 21, aka[5])
    c.hline(15, 19, 22, aka[6])
    c.px(17, 20, red[0])
    c.px(17, 22, red[0])

    # Crisp 5px-tall pixel lettering "ALERT" across x=22..46, y=18..22
    glyphs = {
        "A": ["0110", "1001", "1111", "1001", "1001"],
        "L": ["1000", "1000", "1000", "1000", "1111"],
        "E": ["1111", "1000", "1110", "1000", "1111"],
        "R": ["1110", "1001", "1110", "1010", "1001"],
        "T": ["1111", "0110", "0110", "0110", "0110"],
    }
    gx = 22
    for ch in "ALERT":
        rows = glyphs[ch]
        for dy, row_s in enumerate(rows):
            for dx, bit in enumerate(row_s):
                if bit == "1":
                    # Drop shadow + bright white/pink glowing letter
                    c.px(gx + dx + 1, 18 + dy + 1, red[0])
            for dx, bit in enumerate(row_s):
                if bit == "1":
                    c.px(gx + dx, 18 + dy, wht[6] if dy < 3 else pnk[5])
        gx += 5

    # Lower scrolling news ticker bar (y=25..26, x=14..49)
    c.rect(14, 25, 49, 26, nav[0])
    c.rect(14, 25, 19, 26, red[4])  # "속보" badge block
    c.px(15, 25, wht[6])
    c.px(17, 25, wht[6])
    for tx in (21, 22, 24, 25, 26, 28, 30, 31, 33, 34, 35, 37, 38, 40, 42, 43, 45, 46, 47):
        c.px(tx, 25, aka[7] if tx < 30 else wht[5])

    # Brushed steel bottom plinth kickplate (y=28)
    c.hline(5, 58, 28, stl[2])
    c.hline(14, 49, 28, stl[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-brd-wall — 64x32px (4x2, Class A)
# 재난 경보 지도 띄운 멀티 스크린 월 — Bank of six wall monitors showing
# crimson Korean emergency alert maps and static.
# ---------------------------------------------------------------------------
def make_brd_wall() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    aka = R["aka"]
    cha = R["cha"]
    nav = R["navy"]
    tel = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]

    # Grounded floor mount base & shadow (y=27..30)
    c.hline(3, 60, 30, ink[0])
    c.hline(2, 61, 29, ink[0])
    # Heavy steel floor pedestal legs & central cable tray (y=26..29)
    c.rect(4, 26, 59, 28, kur[1])
    c.hline(5, 58, 27, stl[2])
    for lx in (7, 22, 41, 55):
        c.rect(lx, 26, lx + 2, 29, stl[3])
        c.px(lx, 27, stl[5])
    # Crimson screen glow cast onto steel base rail
    c.hline(24, 39, 28, red[2])
    c.hline(7, 19, 28, red[1])

    # --- 3/4 Top Steel Housing Plane (y=2..5, x=3..60) ---
    c.line(5, 2, 58, 2, ink[0])
    c.hline(4, 59, 3, stl[4])
    c.hline(3, 60, 4, stl[3])
    c.hline(3, 60, 5, kur[2])
    c.px(3, 3, ink[0])
    c.px(60, 3, ink[0])
    c.px(3, 4, ink[0])
    c.px(60, 4, ink[0])
    # Cooling vent slots along top plane
    for vx in range(14, 50, 4):
        c.hline(vx, vx + 1, 4, kur[0])

    # Dual Red Emergency Strobe Beacons mounted on top corners (x=7..10, x=53..56)
    for bx in (7, 53):
        c.rect(bx, 1, bx + 3, 4, ink[0])
        c.rect(bx + 1, 1, bx + 2, 3, red[4])
        c.px(bx + 1, 1, wht[6])
        c.px(bx + 2, 2, pnk[5])
        c.hline(bx, bx + 3, 4, stl[2])
        c.hline(bx - 1, bx + 4, 3, red[3])  # crimson flare on top bezel

    # --- Outer Multi-Screen Frame (x=3..60, y=5..26) ---
    c.rect(3, 5, 60, 26, ink[0])
    c.frame(4, 6, 59, 25, kur[2])

    # 3x2 Monitor Coordinates:
    # Cols: (5..21), (23..40), (42..58) | Rows: (7..15), (17..24)
    # Dividers
    c.vline(22, 6, 25, ink[0])
    c.vline(41, 6, 25, ink[0])
    c.hline(4, 59, 16, ink[0])

    # --- Screen 1 (Top-Left, x=5..21, y=7..15): Emergency Civil Defense Alert Banner ---
    c.rect(5, 7, 21, 15, nav[0])
    c.hline(5, 21, 7, red[3])
    c.hline(5, 21, 8, red[4])
    # Hazard triangle on left (x=6..10, y=10..13)
    c.px(8, 10, aka[7])
    c.hline(7, 9, 11, aka[6])
    c.hline(6, 10, 12, aka[6])
    c.hline(6, 10, 13, aka[5])
    c.px(8, 11, red[0])
    # Korean emergency text blocks on right (x=12..19)
    c.hline(12, 19, 10, wht[6])
    c.hline(12, 17, 12, pnk[4])
    c.hline(12, 20, 14, red[3])
    c.px(20, 15, red[4])  # bezel LED

    # --- Screen 2 (Top-Center, x=23..40, y=7..15): Crimson Korean Quarantine Map ---
    c.rect(23, 7, 40, 15, gls[0])
    # Subtle radar grid lines
    for gx in (26, 31, 36):
        c.vline(gx, 7, 15, nav[1])
    c.hline(23, 40, 11, nav[1])
    # Korean Peninsula / Metro landmass silhouette (x=28..35, y=8..14)
    c.hline(30, 34, 8, tel[2])
    c.hline(29, 34, 9, tel[3])
    c.hline(28, 35, 10, tel[3])
    c.hline(29, 35, 11, tel[2])
    c.hline(29, 34, 12, tel[2])
    c.hline(30, 34, 13, tel[3])
    c.hline(29, 32, 14, tel[2])
    # Spreading Crimson Quarantine Hotspots & Concentric Alert Ring!
    c.rect(29, 9, 32, 11, red[3])
    c.px(30, 10, wht[6])
    c.px(31, 10, aka[7])
    c.px(28, 10, red[4])
    c.px(33, 10, red[4])
    c.px(30, 8, red[4])
    c.px(30, 12, red[4])
    # Secondary southern outbreak dot
    c.rect(32, 12, 33, 13, red[4])
    c.px(33, 13, aka[6])
    # Top-left mini map header tag
    c.rect(24, 8, 27, 9, red[4])
    c.px(25, 8, wht[6])
    c.px(39, 15, red[4])

    # --- Screen 3 (Top-Right, x=42..58, y=7..15): Lost Signal Static Snow ---
    for y in range(7, 16):
        for x in range(42, 59):
            v = ((x * 37 + y * 91 + (x ^ y) * 17) % 7)
            col = [kur[1], kur[2], kur[4], kur[6], wht[3], kur[3], wht[5]][v]
            c.px(x, y, col)
    # Red "NO SIG" box in center of static (x=46..54, y=10..12)
    c.rect(46, 10, 54, 12, red[1])
    c.frame(46, 10, 54, 12, red[4])
    c.hline(48, 52, 11, wht[6])
    c.px(50, 11, red[3])

    # --- Screen 4 (Bottom-Left, x=5..21, y=17..24): Hospital Quarantine Night-Vision CCTV ---
    c.rect(5, 17, 21, 24, fol[0])
    # Perspective hallway walls & ceiling lights in eerie green CCTV monochrome
    c.line(5, 17, 10, 20, fol[2])
    c.line(21, 17, 16, 20, fol[2])
    c.line(5, 24, 10, 22, fol[3])
    c.line(21, 24, 16, 22, fol[3])
    c.rect(10, 19, 16, 22, fol[1])
    c.hline(12, 14, 18, grn[5])  # flickering hallway fluorescent
    # Shadowy shambling silhouette in corridor
    c.vline(13, 20, 23, fol[0])
    c.px(13, 19, ink[0])
    # Blinking red REC dot top-left
    c.px(6, 18, red[4])
    c.px(7, 18, wht[5])
    c.px(20, 24, grn[4])

    # --- Screen 5 (Bottom-Center, x=23..40, y=17..24): Outbreak Surge Graph & Bio-Alert ---
    c.rect(23, 17, 40, 24, nav[0])
    c.hline(23, 40, 17, red[2])
    # Rising crimson bar graph across x=25..38
    heights = [1, 1, 2, 2, 3, 3, 4, 5, 5, 6, 6]
    for idx, bh in enumerate(heights):
        bx = 25 + idx
        for by in range(24 - bh, 24):
            c.px(bx, by, aka[6] if by == 24 - bh else (red[4] if bh >= 4 else red[2]))
    c.hline(36, 39, 18, wht[6])
    c.hline(37, 39, 19, red[4])
    c.px(39, 24, red[4])

    # --- Screen 6 (Bottom-Right, x=42..58, y=17..24): Glitched SMPTE Emergency Color Bars ---
    bars = [
        (42, 44, wht[5]),
        (45, 46, cha[7]),
        (47, 48, tel[4]),
        (49, 50, grn[4]),
        (51, 52, pnk[3]),
        (53, 55, red[4]),
        (56, 58, blu[3]),
    ]
    for x0, x1, bcol in bars:
        c.rect(x0, 17, x1, 22, bcol)
    # Torn glitch displacement scanline at y=20 & bottom static strip y=23..24
    c.hline(42, 58, 20, kur[1])
    c.hline(44, 54, 20, red[4])
    for x in range(42, 59):
        c.px(x, 23, kur[2] if x % 2 == 0 else wht[4])
        c.px(x, 24, nav[1] if x % 3 else kur[0])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-brd-cam — 32x32px (2x2, Class A)
# 비상 녹화 중 붉은 등 켜진 방송 카메라 — Tripod-mounted news studio camera
# with glowing red live tally lamp.
# ---------------------------------------------------------------------------
def make_brd_cam() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    blu = R["blue"]

    # Grounded contact shadow ellipse under tripod spreader (y=26..30)
    c.ellipse(15.5, 28.0, 10.5, 2.3, ink[0])
    c.ellipse(15.5, 28.0, 7.5, 1.4, kur[0])

    # Coiled studio SDI coax cable trailing right on floor (x=21..28, y=26..29)
    c.hline(21, 27, 28, ink[0])
    c.hline(22, 26, 27, kur[2])
    c.px(27, 27, red[3])  # red BNC boot

    # --- Heavy Broadcast Tripod & Floor Spreader (y=16..29) ---
    # Floor spreader bars joining legs at y=26..27
    c.hline(8, 23, 26, kur[1])
    # Left leg (from head x=14,y=18 to x=7,y=28)
    c.line(13, 18, 7, 28, ink[0])
    c.line(14, 18, 8, 28, stl[3])
    c.rect(6, 27, 8, 29, kur[1])
    # Right leg (from head x=17,y=18 to x=23,y=28)
    c.line(18, 18, 24, 28, ink[0])
    c.line(17, 18, 23, 28, stl[2])
    c.rect(22, 27, 24, 29, kur[1])
    # Center-front leg (vertical x=15..16, y=18..29)
    c.rect(14, 18, 17, 29, ink[0])
    c.vline(15, 18, 28, stl[4])
    c.vline(16, 18, 28, kur[2])
    c.rect(14, 28, 17, 29, kur[1])

    # Fluid pan/tilt head & operator pan bar extending back-right (y=15..18)
    c.rect(12, 15, 19, 18, ink[0])
    c.rect(13, 16, 18, 17, kur[2])
    c.px(13, 16, stl[4])
    c.line(19, 16, 26, 19, ink[0])
    c.line(19, 15, 26, 18, stl[3])
    c.rect(25, 18, 27, 20, kur[1])  # rubber pan grip

    # --- 3/4 Studio Broadcast Camera Body (x=8..23, y=6..15) ---
    # Top carry handle arch (x=13..20, y=4..6)
    c.rect(13, 4, 20, 6, ink[0])
    c.hline(14, 19, 4, kur[3])
    c.px(16, 5, None)
    c.px(17, 5, None)

    # Main boxy studio chassis
    c.rect(9, 6, 23, 15, ink[0])
    # Visible 3/4 top plane of camera body (y=7..8)
    c.hline(10, 22, 7, stl[4])
    c.hline(10, 22, 8, stl[3])
    # Side/front chassis body (y=9..14)
    c.rect(10, 9, 20, 14, kur[2])
    c.hline(11, 19, 10, stl[2])
    c.hline(12, 17, 11, blu[3])  # Korean network press stripe
    c.px(12, 11, wht[5])
    c.px(14, 11, wht[5])
    c.px(18, 13, red[4])  # side REC indicator LED
    # Rear V-mount battery block (x=20..22, y=8..14)
    c.rect(20, 8, 22, 14, kur[1])
    c.px(21, 10, grn[4])  # battery charge LED

    # Flip-out LCD operator viewfinder on right-rear (x=23..28, y=8..13)
    c.rect(23, 8, 28, 13, ink[0])
    c.rect(24, 9, 27, 12, gls[2])
    c.hline(24, 27, 9, red[4])  # red LIVE frame border in viewfinder
    c.px(25, 10, wht[5])
    c.px(26, 11, gls[5])

    # --- Large Broadcast Matte-Box Sun Hood & Coated Glass Lens (x=3..10, y=7..15) ---
    c.rect(3, 7, 10, 15, ink[0])
    c.hline(4, 9, 8, kur[3])  # top plane of lens hood
    c.rect(4, 9, 9, 14, kur[0])
    c.vline(9, 8, 14, kur[2])
    # Deep coated broadcast objective lens inside matte box (x=5..8, y=10..13)
    c.rect(5, 10, 8, 13, gls[2])
    c.rect(6, 10, 7, 12, gls[4])
    c.px(5, 10, wht[6])  # sharp lens glint
    c.px(7, 12, gls[5])

    # --- Glowing Red LIVE Tally Lamp on Front-Top (x=8..13, y=3..6) ---
    c.rect(8, 3, 13, 6, ink[0])
    c.rect(9, 4, 12, 5, red[4])
    c.px(10, 4, wht[6])  # white-hot tally core
    c.px(11, 4, pnk[5])
    c.px(9, 5, red[5])
    # Crimson tally glow spill onto top of matte box & camera front
    c.hline(6, 9, 7, red[2])
    c.hline(10, 12, 7, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-brd-rad — 48x32px (3x2, Class A)
# 라디오 비상 방송 마이크·믹서 콘솔 — Compact radio studio table with glowing
# 'ON AIR' sign, broadcast mic, and mixer.
# ---------------------------------------------------------------------------
def make_brd_rad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wd = R["wood"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    cha = R["cha"]
    gls = R["glass"]

    # Grounded shadow under compact studio console legs & modesty baffle
    c.hline(4, 43, 30, ink[0])
    c.hline(3, 44, 29, ink[0])
    c.hline(5, 42, 28, kur[0])

    # --- Studio Desk Frame, Acoustic Front Baffle & Steel Legs (y=9..29) ---
    c.rect(4, 9, 43, 28, ink[0])

    # Left & Right tubular brushed-steel legs (x=5..7 and x=40..42, y=19..28)
    for lx in (5, 40):
        c.rect(lx, 19, lx + 2, 28, stl[2])
        c.vline(lx, 19, 28, stl[4])
        c.vline(lx + 2, 19, 28, kur[1])
        c.hline(lx, lx + 2, 28, kur[2])

    # Acoustic ribbed charcoal modesty panel under desk front (x=8..39, y=20..27)
    for y in range(20, 28):
        col = kur[2] if y % 2 == 0 else kur[1]
        c.hline(8, 39, y, col)
    # Emergency red cable & patch box mounted under desk front-left
    c.rect(10, 21, 14, 24, kur[0])
    c.px(11, 22, red[4])
    c.px(13, 22, grn[4])
    c.vline(12, 25, 28, kur[0])

    # 3/4 Tabletop Plane (x=5..42, y=10..18) + Front Wood Trim Edge (y=18..19)
    for y in range(10, 18):
        for x in range(5, 43):
            col = wd[4] if (x < 24 and y < 14) else (wd[3] if x < 34 else dwd[4])
            c.px(x, y, col)
    # Crimson spill from ON AIR sign onto left tabletop
    c.rect(7, 10, 20, 11, red[1])
    # Front bevel edge of studio tabletop (y=18..19)
    c.hline(5, 42, 18, wd[5])
    c.hline(5, 42, 19, dwd[2])

    # --- Glowing 'ON AIR' Lightbox Sign on Desktop Bridge (x=6..22, y=2..10) ---
    # Twin short steel posts holding lightbox
    c.vline(8, 9, 10, stl[3])
    c.vline(20, 9, 10, stl[2])
    c.rect(6, 2, 22, 9, ink[0])
    # 3/4 top housing bezel of ON AIR box (y=3)
    c.hline(7, 21, 3, kur[3])
    c.hline(8, 14, 3, red[3])
    # Glowing crimson lightbox face (x=7..21, y=4..8)
    c.rect(7, 4, 21, 8, red[3])
    c.hline(7, 21, 4, red[4])
    # Crisp 3px-tall micro-pixel "ON AIR" lettering across y=5..7
    # O(8..9) N(11..12) _ A(15..16) I(18) R(20)
    for py in (5, 6, 7):
        # O
        c.px(8, py, wht[6])
        c.px(9, py, wht[6] if py in (5, 7) else pnk[4])
        # N
        c.px(11, py, wht[6])
        c.px(12, py, wht[6] if py != 7 else pnk[5])
        # A
        c.px(15, py, wht[6])
        c.px(16, py, wht[6] if py != 7 else wht[5])
        # I
        c.px(18, py, wht[6])
        # R
        c.px(20, py, wht[6])
    c.px(15, 7, red[4])  # A leg hollow tweak -> keep crisp!
    c.px(15, 7, wht[6])

    # --- Articulated Broadcast Boom Arm & Condenser Mic (x=7..17, y=8..16) ---
    # Clamp at front-left x=7..8, y=15..16, boom elbow up to x=11,y=9, down to mic at x=15..17,y=11..15
    c.rect(7, 15, 8, 16, stl[2])
    c.line(7, 15, 11, 10, ink[0])
    c.line(8, 15, 12, 10, stl[4])
    c.line(12, 10, 15, 12, stl[4])
    # Shock-mounted broadcast mic with red foam windscreen (x=15..17, y=11..15)
    c.rect(14, 11, 18, 15, ink[0])
    c.rect(15, 11, 17, 12, stl[4])
    c.rect(15, 13, 17, 14, red[4])  # red broadcast pop foam
    c.px(15, 13, pnk[4])

    # --- 8-Channel Broadcast Audio Mixer Console (x=22..37, y=8..17) ---
    c.rect(22, 8, 37, 17, ink[0])
    c.rect(23, 9, 36, 16, kur[2])
    c.hline(23, 36, 9, stl[3])  # angled top meter bridge
    # Twin glowing stereo VU LED meters on meter bridge (y=10)
    c.hline(24, 28, 10, grn[4])
    c.px(29, 10, cha[7])
    c.px(30, 10, red[4])
    c.rect(32, 10, 35, 11, gls[3])
    c.px(33, 10, wht[5])
    # 5 vertical fader tracks (x=24, 26, 28, 30, 32, y=12..15)
    fader_y = [13, 12, 14, 13, 15]
    for idx, fx in enumerate((24, 26, 28, 30, 32)):
        c.vline(fx, 12, 15, kur[0])
        c.px(fx, 11, stl[4])  # EQ pot knob
        c.px(fx, fader_y[idx], red[4] if idx == 0 else wht[5])  # master red fader + channel faders
    # Big rotary monitor jog wheel at bottom-right of mixer (x=34..35, y=13..14)
    c.rect(34, 13, 35, 14, stl[4])
    c.px(34, 13, wht[5])

    # Emergency radio script & studio monitor headphones on right side (x=38..42, y=11..17)
    c.rect(18, 13, 21, 16, wht[5])  # small emergency cue card beside mixer
    c.hline(19, 20, 14, red[3])
    # Headphones resting at x=38..41, y=12..16
    c.hline(39, 41, 12, kur[1])
    c.rect(38, 13, 39, 15, kur[0])
    c.rect(41, 13, 42, 15, kur[0])
    c.px(38, 14, stl[4])
    c.px(41, 14, stl[3])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-brd-dish — 48x48px (3x3, Class A)
# 건물 옥상 재난 송출 이동식 위성 안테나 — Heavy tripod-mounted portable news
# uplink dish wired to rugged power packs.
# ---------------------------------------------------------------------------
def make_brd_dish() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    cha = R["cha"]
    aka = R["aka"]
    grn = R["green"]
    gls = R["glass"]
    ear = R["earth"]

    # Grounded rooftop shadows under tripod & portable uplink battery unit
    c.ellipse(19.5, 41.5, 13.5, 3.8, ink[0])
    c.ellipse(19.5, 41.5, 9.5, 2.4, kur[0])
    c.ellipse(37.0, 41.0, 7.5, 3.0, ink[0])

    # Thick armoured coax/power cable snaking across floor from mast to battery pack
    for cx, cy in [(21, 39), (23, 40), (25, 41), (27, 41), (29, 40), (31, 39)]:
        c.rect(cx, cy, cx + 1, cy + 1, ink[0])
        c.px(cx, cy, kur[2])

    # --- Heavy-Duty Rooftop Tripod Mast & Weighted Sandbag Feet (y=24..45) ---
    # Back-left leg (to x=7, y=41)
    c.line(18, 29, 7, 41, ink[0])
    c.line(19, 29, 8, 41, stl[4])
    c.line(19, 30, 9, 41, stl[2])
    c.rect(5, 40, 10, 42, ink[0])
    c.rect(6, 40, 9, 41, ear[2])  # ballast sandbag over foot
    c.px(7, 40, ear[4])

    # Right leg (to x=30, y=40)
    c.line(21, 29, 30, 40, ink[0])
    c.line(20, 29, 29, 40, stl[3])
    c.rect(28, 39, 31, 41, kur[1])

    # Front-center leg (to x=18..20, y=44)
    c.rect(18, 28, 21, 44, ink[0])
    c.vline(19, 28, 43, stl[4])
    c.vline(20, 28, 43, stl[2])
    # Horizontal tripod collar brace
    c.hline(12, 26, 35, ink[0])
    c.hline(13, 25, 34, stl[2])
    # Front sandbag & foot pad (x=16..22, y=42..45)
    c.rect(16, 42, 22, 44, ink[0])
    c.rect(17, 42, 21, 43, ear[3])
    c.hline(17, 20, 42, ear[4])

    # Azimuth/Elevation motor housing column (x=17..22, y=22..30)
    c.rect(17, 22, 22, 30, ink[0])
    c.rect(18, 23, 21, 29, kur[2])
    c.vline(18, 23, 29, stl[4])
    c.rect(19, 25, 20, 26, cha[6])  # high-voltage RF hazard sticker

    # --- Large Parabolic Satellite Dish Reflector (tilted up-right, x=6..32, y=3..27) ---
    dcx, dcy = 19.0, 15.0
    rx, ry = 12.2, 11.2
    # Outer dark outline & rear steel dish rim thickness on bottom-left
    c.ellipse(dcx - 1.0, dcy + 1.0, rx + 0.8, ry + 0.8, ink[0])
    c.ellipse(dcx - 0.8, dcy + 0.8, rx, ry, stl[2])
    c.ellipse(dcx, dcy, rx + 0.5, ry + 0.5, ink[0])

    # Concave parabolic dish interior shaded for 3/4 skyward tilt
    for y in range(3, 28):
        for x in range(6, 33):
            dx = (x - dcx) / rx
            dy = (y - dcy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.96:
                # Concave bowl lighting: top-left interior catches shadow of rim slightly,
                # lower-right interior catches direct overcast sky reflection, rim highlight on top-left edge!
                shade = dx * 0.45 + dy * 0.35
                if d2 > 0.82:
                    col = wht[5] if (dx + dy) < 0 else cwh[2]
                elif shade < -0.25:
                    col = cwh[2]
                elif shade < 0.12:
                    col = cwh[3]
                elif shade < 0.38:
                    col = cwh[4]
                else:
                    col = wht[5]
                c.px(x, y, col)

    # Subtle parabolic dish panel ribs & central hub mount
    c.line(9, 15, 29, 15, cwh[1])
    c.line(19, 5, 19, 25, cwh[1])
    c.ellipse(19.0, 15.0, 2.4, 2.2, stl[3])
    c.px(19, 15, kur[2])

    # Red broadcast PRESS / EMERGENCY emblem stenciled on upper-left dish face (x=12..16, y=9..12)
    c.rect(12, 9, 16, 11, red[3])
    c.hline(13, 15, 10, wht[6])

    # --- Three Feed-Horn Struts & LNB Transmitter Horn Extending Up-Right (x=28..35, y=10..15) ---
    c.line(13, 7, 30, 12, stl[2])
    c.line(13, 23, 30, 13, stl[1])
    c.line(27, 19, 31, 13, ink[0])
    # Focal LNB microwave feed horn box (x=29..35, y=10..15)
    c.rect(29, 10, 35, 15, ink[0])
    c.rect(30, 11, 34, 14, kur[2])
    c.hline(30, 34, 11, stl[5])
    c.rect(30, 12, 31, 13, wht[5])  # white ceramic feed cap facing dish
    c.px(33, 12, red[4])             # active crimson TX uplink LED!
    c.px(34, 12, pnk[5])

    # --- Ruggedized Uplink Transceiver & Hazard-Yellow Power Pack (x=31..44, y=28..42) ---
    c.rect(31, 28, 44, 42, ink[0])
    # Rubberized corner shock bumpers in dark kuro
    c.rect(32, 29, 43, 33, cha[6])   # 3/4 top lid in rugged hazard yellow
    c.hline(32, 43, 29, cha[7])      # top-left bevel highlight
    c.rect(35, 30, 40, 31, kur[1])   # top recessed carry handle
    # Front control panel face (y=34..41)
    c.rect(32, 34, 43, 41, kur[2])
    c.hline(32, 43, 34, cha[5])
    # Illuminated cyan RF uplink screen & status LEDs
    c.rect(33, 36, 37, 39, gls[1])
    c.hline(34, 36, 37, gls[5])
    c.px(35, 38, grn[4])
    # Status LEDs & red emergency breaker switch on right
    c.px(39, 36, grn[5])
    c.px(41, 36, aka[6])
    c.rect(39, 38, 41, 40, red[3])
    c.px(40, 38, red[5])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-brd-spkr — 32x64px (2x4, Class A)
# 민방위 경보 사이렌 확성기 기둥 — Tall concrete civil-defense pole topped
# with four directional grey horn loudspeakers.
# ---------------------------------------------------------------------------
def make_brd_spkr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    cha = R["cha"]
    blu = R["blue"]

    # Grounded elliptical contact shadow (y=58..62)
    c.ellipse(15.5, 60.0, 10.5, 2.8, ink[0])
    c.ellipse(15.5, 60.0, 7.5, 1.8, kur[0])

    # --- Reinforced Concrete Octagonal Base Plinth (x=9..22, y=53..60) ---
    c.rect(9, 54, 22, 60, ink[0])
    c.hline(10, 21, 53, ink[0])
    c.hline(10, 21, 54, pav[5])  # 3/4 top bevel of plinth
    for y in range(55, 60):
        c.px(10, y, pav[4])
        c.px(11, y, pav[4])
        c.hline(12, 16, y, pav[3])
        c.hline(17, 19, y, pav[2])
        c.hline(20, 21, y, pav[1])
    # Steel flange plate & anchor bolts at y=53..54
    c.hline(11, 20, 53, stl[4])
    c.px(12, 54, stl[5])
    c.px(19, 54, stl[3])

    # --- Cylindrical Concrete Civil-Defense Mast (x=12..19, y=16..52) ---
    for y in range(16, 53):
        c.px(12, y, ink[0])
        c.px(13, y, con[4])
        c.px(14, y, con[6] if y < 32 else con[5])  # overcast left highlight
        c.px(15, y, con[4])
        c.px(16, y, con[3])
        c.px(17, y, con[2])
        c.px(18, y, con[1])
        c.px(19, y, ink[0])
        if y in (22, 30):
            c.hline(13, 18, y, con[2])
            c.px(14, y, con[4])

    # Steel climbing rungs protruding on sides above cabinet
    for ry in (20, 24, 28):
        c.hline(10, 11, ry, ink[0])
        c.px(11, ry - 1, stl[4])
        c.hline(20, 21, ry + 2, ink[0])
        c.px(20, ry + 1, stl[3])

    # --- Yellow/Black Diagonal Korean Hazard Skirt Band (y=44..52) ---
    for y in range(44, 53):
        for x in range(13, 19):
            if ((x + y) // 2) % 2 == 0:
                c.px(x, y, cha[7] if x <= 15 else cha[5])
            else:
                c.px(x, y, kur[2] if x <= 15 else kur[0])
    c.hline(12, 19, 44, stl[3])
    c.hline(12, 19, 52, stl[2])

    # --- Mid-Pole Civil Defense Siren Control Box (x=10..21, y=32..42) ---
    c.rect(10, 32, 21, 42, ink[0])
    c.hline(11, 20, 33, stl[5])  # 3/4 top overhang weather hood
    c.rect(11, 34, 20, 41, stl[3])
    c.vline(20, 34, 41, stl[1])
    # Korean Civil Defense emblem (yellow/blue/red badge) + glowing red active siren LED
    c.rect(13, 36, 17, 39, cha[6])
    c.px(14, 37, blu[3])
    c.px(16, 37, red[3])
    c.px(15, 38, wht[6])
    c.px(18, 35, red[4])  # active alert lamp
    c.px(19, 35, kur[1])
    # Conduit pipe running up right side of pole to horn array
    c.vline(18, 17, 31, stl[4])

    # --- Top 4-Way Directional Civil-Defense Horn Loudspeaker Array (y=5..18) ---
    # Back-Right / North-East horn (x=18..26, y=5..10)
    c.rect(18, 5, 26, 10, ink[0])
    c.rect(19, 6, 25, 9, con[3])
    c.hline(19, 25, 6, cwh[4])
    c.rect(24, 7, 25, 8, kur[1])

    # West-facing large flared reflex horn (x=2..12, y=7..15)
    c.rect(2, 7, 6, 15, ink[0])
    c.rect(6, 8, 10, 14, ink[0])
    c.rect(10, 9, 13, 13, ink[0])
    c.rect(3, 8, 5, 14, kur[1])     # dark horn mouth opening facing left
    c.px(4, 11, stl[4])             # acoustic phase plug inside mouth
    c.vline(3, 8, 14, cwh[4])       # flared outer rim highlight
    c.rect(6, 9, 9, 13, con[4])
    c.hline(6, 9, 9, cwh[5])        # top plane of west horn neck
    c.hline(10, 12, 10, con[3])

    # East-facing large flared reflex horn (x=19..29, y=8..16)
    c.rect(19, 10, 21, 14, ink[0])
    c.rect(21, 9, 25, 15, ink[0])
    c.rect(25, 8, 29, 16, ink[0])
    c.rect(22, 10, 24, 14, con[3])
    c.hline(22, 24, 10, con[5])
    c.rect(26, 9, 28, 15, kur[0])   # dark horn mouth facing right
    c.px(27, 12, stl[3])            # inner phase plug
    c.vline(28, 9, 15, con[4])

    # Central steel junction manifold ring (x=12..19, y=8..16)
    c.rect(12, 8, 19, 16, ink[0])
    c.rect(13, 9, 18, 15, stl[3])
    c.hline(13, 18, 9, stl[5])

    # Front-South facing flared horn overlapping center manifold (x=10..19, y=11..18)
    c.rect(10, 11, 19, 18, ink[0])
    c.hline(11, 18, 12, cwh[5])     # 3/4 top hood of front horn
    c.rect(11, 13, 18, 17, kur[0])  # dark open mouth facing viewer!
    c.frame(11, 12, 18, 17, con[4])
    c.hline(11, 18, 12, cwh[5])
    c.rect(14, 14, 15, 15, stl[4])  # central phase driver cone facing viewer

    # Apex Red Civil-Defense Strobe Beacon (x=14..17, y=2..7)
    c.rect(14, 2, 17, 7, ink[0])
    c.rect(15, 3, 16, 5, red[4])
    c.px(15, 3, wht[6])
    c.px(16, 4, pnk[5])
    c.hline(14, 17, 6, stl[4])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-brd-rack — 32x48px (2x3, Class A)
# 방송 송출 서버·비상 배터리 랙 — Tall studio equipment rack pulsing with
# green and amber transmission meters.
# ---------------------------------------------------------------------------
def make_brd_rack() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    aka = R["aka"]
    cha = R["cha"]
    blu = R["blue"]

    # Grounded floor contact shadow & snaking power/coax bundle (y=42..46)
    c.ellipse(16.0, 44.5, 12.5, 2.2, ink[0])
    c.rect(5, 43, 26, 45, kur[0])
    # Side cable bundle exiting bottom-right (x=25..29, y=40..44)
    c.line(25, 40, 29, 43, ink[0])
    c.line(25, 41, 28, 44, kur[2])
    c.px(28, 43, cha[6])

    # --- Tall 19-Inch Studio Equipment Rack Cabinet (x=5..26, y=3..44) ---
    c.rect(5, 3, 26, 44, ink[0])

    # 3/4 Top Roof Plane (y=4..8, x=6..25) with twin round cooling exhaust fans
    for y in range(4, 9):
        c.hline(6, 25, y, kur[3] if y <= 5 else kur[2])
    c.hline(6, 25, 4, stl[4])  # top-back bevel highlight
    c.vline(6, 4, 8, stl[4])
    # Twin exhaust fan grilles on top plane (x=9..13 and x=17..21, y=5..7)
    for fx in (9, 17):
        c.rect(fx, 5, fx + 4, 7, kur[0])
        c.px(fx + 2, 6, stl[3])
        c.px(fx + 1, 5, kur[2])
        c.px(fx + 3, 7, kur[2])
    # Active red TX indicator beacon on front-right corner of rack roof
    c.rect(23, 2, 25, 4, ink[0])
    c.px(24, 3, red[4])
    c.px(24, 2, pnk[5])

    # Front cabinet frame rails (x=6..25, y=9..43)
    c.hline(6, 25, 9, stl[5])  # crisp front-top edge separating top plane & front face
    c.rect(6, 10, 25, 43, kur[1])
    # Left & Right 19-inch mounting rails with rack screw dots
    for y in range(10, 43):
        c.px(6, y, stl[3] if y % 3 else kur[3])
        c.px(7, y, kur[0])
        c.px(24, y, kur[0])
        c.px(25, y, stl[2] if y % 3 else kur[1])

    # --- Unit 1 (y=10..14): Crimson EAS Emergency Alert Encoder ---
    c.rect(8, 10, 23, 14, red[1])
    c.hline(8, 23, 10, red[3])
    c.rect(9, 11, 16, 13, kur[0])
    # Amber/Red dot-matrix alert readout
    for mx in (10, 12, 13, 15):
        c.px(mx, 12, aka[7])
    c.px(18, 12, red[4])
    c.px(20, 12, pnk[5])
    c.rect(21, 11, 22, 13, stl[4])

    c.hline(8, 23, 15, ink[0])

    # --- Unit 2 (y=16..22): Dual RF Transmission & Audio Spectrum Meters ---
    c.rect(8, 16, 23, 22, kur[2])
    # Left screen: Green audio VU level bars (x=9..15, y=17..21)
    c.rect(9, 17, 15, 21, gls[0])
    c.vline(10, 19, 20, grn[4])
    c.vline(11, 18, 20, grn[5])
    c.vline(12, 18, 20, grn[4])
    c.px(12, 17, aka[6])
    c.vline(13, 19, 20, grn[4])
    c.vline(14, 18, 20, aka[6])
    c.px(14, 17, red[4])
    # Right screen: Amber carrier wave / modulation meter (x=17..22, y=17..21)
    c.rect(17, 17, 22, 21, gls[0])
    c.px(18, 20, aka[5])
    c.px(19, 18, aka[7])
    c.px(20, 19, aka[6])
    c.px(21, 18, grn[4])

    c.hline(8, 23, 23, ink[0])

    # --- Unit 3 (y=24..29): SDI / Audio Patch Bay with Looping Patch Cords ---
    c.rect(8, 24, 23, 29, stl[1])
    for px_x in range(9, 23, 2):
        c.px(px_x, 25, stl[5])
        c.px(px_x, 27, grn[4] if px_x % 4 == 1 else kur[0])
    # Colorful hanging patch cables looping across front face!
    c.line(10, 25, 12, 29, blu[4])
    c.line(12, 29, 14, 26, blu[3])
    c.line(15, 25, 17, 29, red[4])
    c.line(17, 29, 19, 25, red[3])
    c.line(20, 25, 22, 28, cha[6])

    c.hline(8, 23, 30, ink[0])

    # --- Unit 4 & 5 (y=31..42): Heavy Emergency UPS Battery Backup Modules ---
    c.rect(8, 31, 23, 42, kur[1])
    c.hline(8, 23, 31, stl[2])
    c.hline(8, 23, 36, ink[0])
    c.hline(8, 23, 37, stl[2])
    # Louvered battery cooling vents on left (x=9..15)
    for vy in (33, 34, 39, 40):
        c.hline(9, 14, vy, kur[0])
    # Yellow High-Voltage Warning Triangle Badge (x=16..18, y=32..34 & y=38..40)
    for by in (32, 38):
        c.rect(16, by, 18, by + 2, cha[6])
        c.px(17, by, cha[7])
        c.px(17, by + 1, kur[0])
    # Pulsing green/amber battery reserve bars on right (x=20..22)
    c.hline(20, 22, 33, grn[5])
    c.hline(20, 22, 34, grn[4])
    c.hline(20, 21, 39, aka[6])
    c.px(22, 39, red[4])
    c.hline(20, 22, 40, aka[5])

    # Rack leveling feet at y=44
    c.rect(6, 43, 8, 44, stl[3])
    c.rect(23, 43, 25, 44, stl[2])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-brd-case — 32x32px (2x2, Class A)
# 이동식 중계 장비 알루미늄 하드케이스 — Pair of scuffed aluminum broadcast
# road cases stamped with red press labels.
# ---------------------------------------------------------------------------
def make_brd_case() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    wht = R["white"]
    red = R["red"]
    pnk = R["pink"]
    cha = R["cha"]

    # Grounded floor contact shadows under both staggered cases
    c.hline(3, 25, 25, ink[0])
    c.hline(12, 29, 29, ink[0])
    c.hline(13, 28, 30, ink[0])

    # --- Case 1 (Back-Left): Large Brushed Aluminum ATA Broadcast Road Trunk (x=2..24, y=5..24) ---
    c.rect(2, 5, 24, 24, ink[0])

    # 3/4 Top Lid Plane (x=3..23, y=6..12)
    for y in range(6, 13):
        for x in range(3, 24):
            # Ribbed brushed aluminum texture
            col = stl[5] if y % 2 == 0 else stl[4]
            if x > 18:
                col = stl[3]
            c.px(x, y, col)
    # Extruded aluminum frame trim & polished chrome ball corners on top lid
    c.frame(3, 6, 23, 12, stl[5])
    for cx, cy in [(3, 6), (23, 6), (3, 12), (23, 12)]:
        c.px(cx, cy, wht[6])

    # Bold Red "PRESS" Stencil Label on Top Lid (x=6..14, y=8..10)
    c.rect(6, 8, 14, 10, red[3])
    c.hline(7, 13, 9, wht[6])
    c.px(9, 9, red[3])
    c.px(12, 9, red[3])
    # Scuff scratch on top right of aluminum lid
    c.line(17, 8, 20, 10, kur[2])

    # Front Vertical Face of ATA Trunk (x=3..23, y=13..23)
    for y in range(13, 24):
        for x in range(3, 24):
            col = con[3] if x < 16 else con[2]
            if y % 3 == 0:
                col = stl[3] if x < 16 else stl[2]
            c.px(x, y, col)
    # Horizontal hinged lid split rail at y=15..16
    c.hline(3, 23, 15, stl[5])
    c.hline(3, 23, 16, ink[0])
    # Vertical aluminum corner extrusions & bottom ball corners
    c.vline(3, 13, 23, stl[5])
    c.vline(23, 13, 23, stl[3])
    c.px(3, 23, wht[5])
    # Twin recessed chrome butterfly twist latches (x=6..8 and x=17..19, y=15..18)
    for lx in (6, 17):
        c.rect(lx, 15, lx + 2, 18, kur[1])
        c.px(lx + 1, 16, wht[5])
        c.px(lx + 1, 17, stl[4])
    # Yellow cargo/fragile broadcast routing tag on lower left (x=5..8, y=20..22)
    c.rect(5, 20, 8, 22, cha[6])
    c.hline(6, 7, 21, kur[1])

    # --- Case 2 (Front-Right): Rugged Dark Polymer Pelican Broadcast Case (x=12..29, y=15..29) ---
    c.rect(12, 15, 29, 29, ink[0])

    # 3/4 Top Plane of Polymer Case (x=13..28, y=16..21)
    c.rect(13, 16, 28, 21, kur[3])
    c.hline(13, 28, 16, kur[4])
    # Molded structural ribs across top
    for rx in (15, 18, 23, 26):
        c.vline(rx, 17, 20, kur[4])
        c.vline(rx + 1, 17, 20, kur[2])
    # Bright Crimson "TV / 긴급" Press Sticker on Pelican Lid (x=17..23, y=18..20)
    c.rect(17, 18, 23, 20, red[4])
    c.hline(18, 22, 19, wht[6])
    c.px(20, 19, pnk[4])

    # Front Vertical Face of Pelican Case (x=13..28, y=22..28)
    c.hline(13, 28, 22, kur[5])  # sharp front lip highlight
    c.rect(13, 23, 28, 28, kur[1])
    c.hline(13, 28, 24, ink[0])  # lid gasket seam
    # Twin snap latches (x=15..16 and x=25..26) + center fold-down handle + red purge valve
    c.rect(15, 23, 16, 26, stl[3])
    c.rect(25, 23, 26, 26, stl[2])
    c.rect(19, 25, 22, 27, kur[3])
    c.hline(19, 22, 25, kur[4])
    c.px(20, 23, red[4])  # red pressure purge valve dot!

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-brd-light — 32x32px (2x2, Class A)
# 스튜디오 쓰러진 조명 스탠드·케이블 — Tilted studio LED light panel still
# casting a stark white beam across cables.
# ---------------------------------------------------------------------------
def make_brd_light() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]

    # --- Stark Cool-White Floor Beam Pool & Illuminated Tangled Power Cables (x=13..30, y=18..30) ---
    # Opaque 100%-alpha stark studio light cone spilling down-right from fallen LED panel across floor
    c.ellipse(21.5, 24.5, 8.2, 4.8, gls[2])
    c.ellipse(20.0, 23.8, 6.4, 3.6, cwh[3])
    c.ellipse(18.5, 23.0, 4.4, 2.5, cwh[5])
    c.ellipse(17.2, 22.5, 2.5, 1.5, wht[6])

    # Tangled studio AC power cables snaking across the light beam & dark floor edge
    cable_pts = [
        (8, 27), (9, 28), (10, 28), (11, 28), (12, 27), (13, 27),
        (14, 26), (15, 26), (16, 26), (17, 25), (18, 25), (19, 25),
        (20, 26), (21, 26), (22, 27), (23, 27), (24, 26), (25, 25),
        (26, 24), (27, 24), (28, 25), (29, 26),
    ]
    for cx, cy in cable_pts:
        in_beam = 15 <= cx <= 25 and 21 <= cy <= 27
        c.px(cx, cy + 1, ink[0])
        c.px(cx, cy, stl[5] if in_beam else kur[2])  # specular stark beam glint on cable!
    # Yellow power plug connector lying inside beam edge at x=23..25, y=22..23
    c.rect(23, 22, 25, 23, ink[0])
    c.px(23, 22, cha[7])
    c.px(24, 22, cha[6])

    # --- Toppled Studio C-Stand Tripod Base & Chrome Boom Column (upper-right to center) ---
    # Floor shadow under fallen mast & tripod hub
    c.line(13, 18, 25, 11, ink[0])
    c.line(13, 19, 25, 12, ink[0])

    # Fallen tripod collar hub at (x=22..25, y=9..12)
    c.rect(22, 9, 25, 12, ink[0])
    c.rect(23, 10, 24, 11, kur[2])
    c.px(23, 9, cha[6])  # yellow locking wingnut

    # Leg 1: sticking awkwardly UP into the air (x=24..28, y=3..9)
    c.line(24, 9, 27, 3, ink[0])
    c.line(25, 9, 28, 4, stl[5])
    c.rect(27, 2, 28, 4, kur[1])  # rubber foot cap in the air
    # Leg 2: splayed back-left flat on floor (x=15..22, y=6..9)
    c.line(22, 9, 15, 6, ink[0])
    c.line(22, 8, 16, 6, stl[3])
    c.rect(14, 5, 16, 7, kur[1])
    # Leg 3: splayed down-right on floor (x=25..30, y=12..16)
    c.line(25, 12, 29, 16, ink[0])
    c.line(25, 11, 29, 15, stl[4])
    c.rect(28, 15, 30, 17, kur[1])

    # Diagonal chrome telescoping stand column from (22,11) down-left to yoke at (12,17)
    c.line(22, 10, 12, 16, ink[0])
    c.line(22, 11, 12, 17, stl[5])
    c.line(22, 12, 12, 18, stl[2])
    c.px(17, 14, cha[6])  # mid-mast riser lock knob

    # --- Tilted Studio LED Panel Housing + Open Barn-Door Flaps (x=3..18, y=12..26) ---
    # Grounded shadow under fallen housing
    c.hline(4, 15, 26, ink[0])
    c.hline(3, 16, 25, ink[0])

    # Dark aluminum rear/top LED casing tilted on its corner (x=4..14, y=13..24)
    c.rect(4, 14, 14, 24, ink[0])
    c.rect(5, 15, 12, 23, kur[2])
    c.hline(5, 12, 15, stl[4])  # top-left metal bevel
    # Heat-sink fins & clipped-on V-mount battery with glowing power LEDs
    for hy in (17, 19, 21):
        c.hline(6, 9, hy, kur[0])
    c.rect(7, 17, 10, 20, kur[1])
    c.px(8, 18, grn[5])  # battery still live!
    c.px(9, 18, red[4])

    # Open 4-leaf metal barn doors framing the blazing LED emitter face (facing bottom-right!)
    # Upper barn-door flap (x=11..18, y=12..15)
    c.rect(11, 12, 18, 15, ink[0])
    c.rect(12, 13, 17, 14, kur[3])
    # Lower-left barn-door flap (x=7..14, y=23..26)
    c.rect(7, 23, 14, 26, ink[0])
    c.rect(8, 24, 13, 25, kur[1])

    # Blazing Stark White LED Diffuser Face angled toward bottom-right (x=12..17, y=16..23)
    c.rect(11, 15, 18, 24, ink[0])
    c.rect(12, 16, 17, 23, wht[6])
    c.vline(12, 16, 23, cwh[5])
    c.vline(17, 16, 23, gls[6])
    # Crisp micro LED grid sparkle dots
    c.px(14, 18, gls[5])
    c.px(16, 20, gls[5])
    c.px(14, 21, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-brd-cbl — 48x16px (3x1, Class C, decal)
# 바닥에 테이핑된 방송 전력 케이블(바닥) — Walkable thick black studio power
# cables taped across the floor with yellow strips.
# ---------------------------------------------------------------------------
def make_brd_cbl() -> Canvas:
    c = Canvas(3, 1)  # 48x16 (Flat walkable Class C floor decal — no drop shadow)
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]

    # 3-Cable Broadcast Floor Trunk snaking gently across x=0..47, y=4..12
    # (Seamless entry/exit y-offset at x=0 and x=47 so horizontal runs tile cleanly!)
    for x in range(48):
        # Gentle 1px wave across 48px period (0 at ends x=0,47)
        wave = 1 if 12 <= x <= 26 else (0 if x < 34 else -1 if 36 <= x <= 43 else 0)
        y0 = 5 + wave

        # Outer flat floor contour lines (ink[0] / kur[0], flat against floor)
        c.px(x, y0 - 1, ink[0])
        # Cable 1 (Top): Blue SDI video coax line
        c.px(x, y0, blu[3] if x % 5 != 0 else blu[4])
        c.px(x, y0 + 1, nav[1])
        # Cable 2 (Center): Thick heavy-gauge black 3-phase AC studio power trunk
        c.px(x, y0 + 2, kur[3] if x % 4 != 0 else stl[3])  # cylindrical top sheen
        c.px(x, y0 + 3, kur[1])
        c.px(x, y0 + 4, kur[0])
        # Cable 3 (Bottom): Dark crimson XLR multi-core audio snake
        c.px(x, y0 + 5, red[2])
        c.px(x, y0 + 6, ink[0])

    # Small inline heavy rubber power coupler joiner at x=25..28
    c.rect(25, 6, 28, 12, ink[0])
    c.rect(26, 7, 27, 11, kur[2])
    c.px(26, 7, cha[6])  # yellow coupler twist lock ring

    # --- Four Bright Hazard-Yellow Gaffer Tape Strips Plastered Crosswise Over Bundle ---
    tape_strips = [
        (5, 9, 3, 13, False),
        (17, 21, 4, 14, True),   # diagonal chevron hazard gaffer strip
        (31, 35, 3, 13, False),
        (41, 44, 2, 12, False),
    ]
    for idx, (x0, x1, ty0, ty1, chevron) in enumerate(tape_strips):
        for y in range(ty0, ty1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) and y in (ty0, ty1):
                    # Slightly ragged torn gaffer-tape corners!
                    if (x + y + idx) % 2 == 0:
                        continue
                # Tape humps up brightly over the cable bundle center (y ~ ty0+3..ty1-3)
                over_cables = (ty0 + 2) <= y <= (ty1 - 2)
                if chevron and ((x + y) % 3 == 0):
                    col = kur[1] if over_cables else kur[0]
                else:
                    if y in (ty0, ty1):
                        col = cha[5]  # flat pressed tape adhesive edge on floor
                    elif over_cables:
                        col = cha[7] if x <= (x0 + x1) // 2 else cha[6]
                    else:
                        col = yel[4]
                c.px(x, y, col)
            # Subtle crease shadow where tape presses tight into cable valleys
            if y in (ty0 + 2, ty1 - 2):
                c.hline(x0, x1, y, cha[4])

    # Tiny curled/peeling yellow tape corner on strip 3 (x=35..36, y=3) for gritty emergency detail
    c.px(36, 3, yel[5])
    c.px(36, 4, ink[0])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-brd-desk", 4, 2, "Class A", make_brd_desk),
    ("oz-w02-brd-wall", 4, 2, "Class A", make_brd_wall),
    ("oz-w02-brd-cam", 2, 2, "Class A", make_brd_cam),
    ("oz-w02-brd-rad", 3, 2, "Class A", make_brd_rad),
    ("oz-w02-brd-dish", 3, 3, "Class A", make_brd_dish),
    ("oz-w02-brd-spkr", 2, 4, "Class A", make_brd_spkr),
    ("oz-w02-brd-rack", 2, 3, "Class A", make_brd_rack),
    ("oz-w02-brd-case", 2, 2, "Class A", make_brd_case),
    ("oz-w02-brd-light", 2, 2, "Class A", make_brd_light),
    ("oz-w02-brd-cbl", 3, 1, "Class C (decal)", make_brd_cbl),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b09 Emergency Broadcast Gear (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
