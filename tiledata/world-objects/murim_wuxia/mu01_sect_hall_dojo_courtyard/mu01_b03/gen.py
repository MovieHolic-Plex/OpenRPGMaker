#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b03.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b03
Title: 장경각·비급 서고·서예 문방사우 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. mu-w01-lib-shelf (3x3 = 48x48, Class A)
# 무공 비급 두루마리 4단 목재 서가 — Tall dark timber scripture rack packed with rolled silk martial manuals and wooden cases.
# ---------------------------------------------------------------------------
def make_lib_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    tea = R["teal"]
    mid = R["midori"]
    whi = R["white"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 44, 44, 46, asp[0])
    c.hline(5, 42, 47, asp[1])

    # Three carved bracket feet (left, center, right)
    for fx in (4, 22, 40):
        c.rect(fx, 43, fx + 3, 46, dkw[0])
        c.rect(fx + 1, 43, fx + 2, 45, wod[3])
        c.px(fx + 1, 43, flw[3])
        c.hline(fx + 1, fx + 2, 45, org[3])  # brass foot shoe

    # --- 3/4 Top Cornice & Crown Plane (y=2..10, x=2..45) ---
    # Upturned East Asian flying-cornice top rail
    c.rect(2, 3, 45, 9, dkw[0])
    c.px(1, 2, dkw[0])
    c.px(2, 2, dkw[0])
    c.px(45, 2, dkw[0])
    c.px(46, 2, dkw[0])
    c.px(1, 3, flw[4])
    c.px(46, 3, wod[3])

    # Top horizontal timber surface (visible 3/4 top plane y=4..7)
    c.rect(3, 4, 44, 7, wod[4])
    c.hline(3, 38, 4, flw[4])  # top-left bevel highlight
    c.vline(3, 4, 7, flw[4])
    # Recessed top coffer planks
    c.rect(6, 5, 21, 6, wod[3])
    c.rect(26, 5, 41, 6, wod[3])
    c.hline(6, 20, 6, wod[2])
    c.hline(26, 40, 6, wod[2])

    # Carved wooden sect archive plaque & scroll bundle resting on top crown
    c.rect(18, 1, 29, 5, dkw[0])
    c.rect(19, 2, 28, 4, brk[2])
    c.hline(19, 28, 2, org[4])
    c.hline(21, 26, 3, org[5])  # gilded "藏經" plaque strokes
    c.px(22, 3, brk[1])
    c.px(25, 3, brk[1])
    # Extra silk scroll tube resting on top-left of rack
    c.rect(8, 3, 15, 5, dkw[0])
    c.hline(9, 14, 4, tea[4])
    c.px(8, 4, org[5])
    c.px(15, 4, org[4])

    # Cornice front fascia & brass corner mounts (y=8..10)
    c.hline(3, 44, 8, flw[3])
    c.hline(3, 44, 9, dkw[3])
    c.hline(3, 44, 10, dkw[0])
    for bx in (4, 23, 42):
        c.rect(bx, 8, bx + 1, 9, org[4])
        c.px(bx, 8, org[5])

    # --- Main 4-Tier Cabinet Body (y=10..43, x=3..44) ---
    c.rect(3, 10, 44, 43, dkw[0])
    # Outer left, center, and outer right vertical rosewood pillars
    for px0, hi in ((4, True), (23, True), (42, False)):
        c.rect(px0, 11, px0 + 1, 42, wod[3] if hi else wod[2])
        if hi:
            c.vline(px0, 11, 41, flw[3])

    # Helper for drawing a rolled scroll end-cap (3x3 circular brocade end + ivory/gold dowel)
    def scroll_end(sx: int, sy: int, silk_hi: tuple, silk_sh: tuple, core: tuple) -> None:
        c.rect(sx, sy, sx + 2, sy + 2, silk_sh)
        c.px(sx, sy, silk_hi)
        c.px(sx + 1, sy, silk_hi)
        c.px(sx, sy + 1, silk_hi)
        c.px(sx + 1, sy + 1, core)

    # 4 horizontal shelf dividers at y=18, 26, 34, 42
    tier_tops = [11, 19, 27, 35]
    for ty in tier_tops:
        sy_plank = ty + 7
        # Shelf plank front & top lip
        c.hline(6, 22, sy_plank, flw[2])
        c.hline(25, 41, sy_plank, flw[2])
        c.hline(4, 43, sy_plank + 1 if sy_plank < 42 else 42, dkw[2])
        # Brass joint studs on pillars
        c.px(4, sy_plank, org[4])
        c.px(23, sy_plank, org[4])
        c.px(42, sy_plank, org[3])
        # Deep interior shadow backdrop for left (x=6..21) and right (x=25..40) cubbies
        c.rect(6, ty, 21, ty + 6, dkw[0])
        c.rect(25, ty, 40, ty + 6, dkw[0])
        c.hline(6, 21, ty + 6, dkw[1])
        c.hline(25, 40, ty + 6, dkw[1])

    # --- Tier 1 (y=11..17): Honeycomb of rare silk-wrapped martial scroll tubes ---
    # Left cubby (x=6..21): two rows of rolled scroll ends + hanging crimson tags
    t1_left = [
        (7, 14, tea[4], tea[2], whi[6]),
        (11, 14, red[4], red[2], org[5]),
        (15, 14, blu[4], blu[2], whi[5]),
        (19, 14, cha[6], cha[4], org[5]),
        (9, 11, cha[7], cha[5], dkw[2]),
        (13, 11, org[5], org[3], whi[6]),
        (17, 11, mid[6], mid[4], org[4]),
    ]
    for sx, sy, hi, sh, cr in t1_left:
        scroll_end(sx, sy, hi, sh, cr)
    # Hanging paper/jade tags dropping over shelf lip
    c.vline(12, 16, 18, brk[4])
    c.px(12, 17, whi[5])
    c.vline(19, 16, 18, org[5])

    # Right cubby Tier 1 (x=25..40): Sealed lacquered wooden scripture coffer + gold scrolls
    c.rect(26, 12, 34, 17, brk[1])
    c.rect(26, 13, 34, 16, brk[3])
    c.hline(26, 33, 12, brk[4])  # 3/4 top bevel of lacquer case
    c.rect(29, 14, 31, 15, org[4])  # gold clasp
    c.px(30, 14, org[5])
    scroll_end(36, 14, org[5], org[3], whi[6])
    scroll_end(36, 11, blu[4], blu[2], org[5])

    # --- Tier 2 (y=19..25): Stitched blue-bound manuals + bamboo/silk scroll pigeonholes ---
    # Left cubby (x=6..21): vertical & horizontal blue thread-bound manuals (선장본)
    for bx, col_b in ((7, blu[2]), (9, blu[3]), (11, nav[3]), (13, blu[2])):
        c.rect(bx, 20, bx + 1, 25, col_b)
        c.vline(bx, 20, 25, blu[4] if col_b == blu[3] else blu[3])
        c.px(bx, 21, whi[6])  # binding stitch
        c.px(bx, 24, whi[5])
    # Flat-stacked manuals beside them (x=15..21)
    c.rect(15, 23, 21, 25, blu[2])
    c.hline(16, 20, 24, whi[5])  # page fore-edge
    c.rect(15, 20, 20, 22, brk[3])
    c.hline(16, 19, 21, aka[7])

    # Right cubby Tier 2 (x=25..40): lattice X-divider holding rolled parchment scrolls
    c.line(26, 19, 39, 25, cha[4])
    c.line(26, 25, 39, 19, cha[4])
    for sx, sy, hi, sh in (
        (31, 19, aka[7], cha[5]),
        (26, 21, tea[4], tea[2]),
        (37, 21, red[4], red[2]),
        (30, 23, cha[7], cha[5]),
        (34, 23, cha[6], cha[4]),
    ):
        scroll_end(sx, sy, hi, sh, org[5])
    c.vline(32, 24, 26, red[3])  # dangling red silk ribbon

    # --- Tier 3 (y=27..33): Twin wooden slipcases & dense rolled manuals ---
    # Left cubby (x=6..21): pair of cedar archive slipcases (서함) with ivory toggles
    for cx0, c_hi, c_mid in ((7, cha[6], cha[4]), (14, ced[5], ced[3])):
        c.rect(cx0, 28, cx0 + 6, 33, c_mid)
        c.hline(cx0, cx0 + 5, 28, c_hi)
        c.vline(cx0, 28, 33, c_hi)
        c.rect(cx0 + 2, 29, cx0 + 3, 32, whi[5])  # vertical title slip
        c.px(cx0 + 2, 30, red[3])  # red seal mark

    # Right cubby Tier 3 (x=25..40): dense pyramid of 7 rolled silk scrolls
    t3_right = [
        (26, 31, cha[7], cha[5], dkw[2]),
        (30, 31, blu[4], blu[2], whi[6]),
        (34, 31, tea[4], tea[2], org[5]),
        (38, 31, red[4], red[2], whi[6]),
        (28, 28, org[5], org[3], whi[6]),
        (32, 28, aka[7], cha[5], red[3]),
        (36, 28, mid[6], mid[4], org[4]),
    ]
    for sx, sy, hi, sh, cr in t3_right:
        scroll_end(sx, sy, hi, sh, cr)
    c.vline(35, 32, 34, tea[4])

    # --- Tier 4 (y=35..41): Heavy bottom archive boxes & oversized scroll tubes ---
    # Left cubby (x=6..21): large iron-strapped darkwood scroll box + jade scroll
    c.rect(7, 36, 16, 41, wod[2])
    c.hline(7, 16, 36, flw[3])
    c.vline(8, 36, 41, kur[2])
    c.vline(15, 36, 41, kur[2])
    c.rect(11, 38, 12, 39, org[4])
    scroll_end(18, 38, org[5], org[3], whi[6])
    scroll_end(18, 35, aka[7], cha[5], red[3])

    # Right cubby Tier 4 (x=25..40): stacked oversized scrolls & bound codices
    c.rect(26, 38, 33, 41, nav[2])
    c.hline(27, 32, 39, aka[7])
    c.hline(26, 33, 38, blu[3])
    c.rect(27, 35, 32, 37, blu[3])
    c.hline(28, 31, 36, whi[5])
    scroll_end(35, 38, brk[5], brk[3], org[5])
    scroll_end(38, 38, cha[7], cha[5], dkw[2])
    scroll_end(36, 35, tea[4], tea[2], whi[6])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-lib-case (3x2 = 48x32, Class A)
# 잠금 쇠장식 귀중 비급 보관함 — Iron-bound lacquered chest resting on a low stand holding sealed gold-trimmed scrolls.
# ---------------------------------------------------------------------------
def make_lib_case() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    brk = R["brick"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 43, 30, asp[0])
    c.hline(6, 41, 31, asp[1])

    # --- Low Carved Rosewood Stand (y=22..29, x=4..43) ---
    c.rect(4, 22, 43, 25, dkw[0])
    c.hline(5, 42, 22, flw[3])
    c.hline(5, 42, 23, dkw[3])
    c.hline(7, 40, 24, dkw[2])
    # Cloud-scroll cutout gap under center of stand
    c.rect(10, 26, 37, 27, asp[0])
    c.rect(19, 25, 28, 26, dkw[2])  # central carved apron drop
    c.hline(21, 26, 25, org[4])
    # Four curved bracket legs
    for lx0, lx1 in ((4, 8), (39, 43)):
        c.rect(lx0, 25, lx1, 29, dkw[0])
        c.rect(lx0 + 1, 25, lx1 - 1, 28, dkw[3])
        c.vline(lx0 + 1, 25, 27, flw[3])
        c.hline(lx0 + 1, lx1 - 1, 28, org[3])  # brass foot trim

    # --- Open/Tilted Rear Iron-Bound Lid (3/4 back bezel y=2..9, x=6..41) ---
    c.rect(6, 2, 41, 9, kur[0])
    c.px(6, 2, None)
    c.px(41, 2, None)
    # Dark crimson lacquer lid top bevel & inner velvet lining
    c.rect(7, 3, 40, 5, brk[2])
    c.hline(8, 37, 3, brk[4])  # top-left lacquer highlight
    c.rect(8, 6, 39, 9, red[1])  # inner crimson silk lining of lid
    # Heavy black-iron lid straps & silver rivets
    for sx in (7, 15, 31, 39):
        c.rect(sx, 3, sx + 1, 9, kur[2])
        c.vline(sx, 3, 8, ibu[4])
        c.px(sx, 4, ibu[6])

    # --- Chest Interior Coffer Tray Holding Sealed Gold-Trimmed Scrolls (y=8..14, x=5..42) ---
    c.rect(5, 8, 42, 14, kur[0])
    # Iron-bound side walls of coffer rim in 3/4 view
    c.rect(6, 8, 7, 14, ibu[3])
    c.rect(40, 8, 41, 14, kur[2])
    c.rect(8, 9, 39, 13, dkw[1])  # deep velvet scroll cradle

    # Three prized sealed gold-trimmed martial scrolls nestled horizontally in 3/4 tray!
    # Rear scroll (y=9..10): imperial gold brocade + jade caps
    c.rect(10, 9, 37, 10, org[4])
    c.hline(11, 35, 9, org[5])
    c.rect(9, 9, 10, 10, tea[4])   # jade roller knob
    c.rect(37, 9, 38, 10, tea[3])
    c.rect(22, 9, 25, 10, red[3])  # crimson talisman seal band
    c.px(23, 9, whi[6])

    # Front-left scroll (x=9..23, y=11..13): cream-gold silk scroll with gold trim & red paper seal
    c.rect(10, 11, 22, 13, cha[6])
    c.hline(10, 22, 11, aka[7])
    c.hline(10, 22, 13, cha[4])
    c.vline(9, 11, 13, org[5])     # gold end ferrule
    c.vline(23, 11, 13, org[4])
    c.rect(15, 11, 17, 13, brk[3])  # red wax/paper seal strip
    c.px(16, 12, org[5])

    # Front-right scroll (x=25..38, y=11..13): turquoise-gold brocade secret manual
    c.rect(26, 11, 37, 13, tea[3])
    c.hline(26, 37, 11, tea[4])
    c.hline(26, 37, 13, tea[1])
    c.vline(25, 11, 13, org[5])
    c.vline(38, 11, 13, org[4])
    c.rect(30, 11, 32, 13, org[4])  # gold silk ribbon tie
    c.px(31, 11, whi[6])

    # --- Front Lacquered Chest Wall with Heavy Iron Straps & Brass Padlock (y=14..22, x=5..42) ---
    c.rect(5, 14, 42, 22, kur[0])
    # Front upper iron rim lip
    c.hline(6, 41, 14, ibu[4])
    # Rich cinnabar-crimson lacquered wood panels
    c.rect(6, 15, 41, 21, brk[2])
    c.hline(6, 41, 15, brk[3])
    c.hline(6, 41, 21, brk[0])

    # Recessed gold-inlaid lacquer panel borders
    c.frame(9, 16, 18, 20, brk[1])
    c.hline(10, 17, 17, org[3])
    c.frame(29, 16, 38, 20, brk[1])
    c.hline(30, 37, 17, org[3])

    # Heavy black-iron corner plates & vertical iron binding bands
    for ix in (6, 15, 31, 40):
        c.rect(ix, 14, ix + 1, 21, kur[2])
        c.vline(ix, 14, 21, ibu[3])
        c.px(ix, 15, ibu[6])  # rivet
        c.px(ix, 20, ibu[5])  # rivet

    # Side iron carrying handles protruding 1px on left/right
    c.vline(4, 16, 19, kur[1])
    c.px(4, 17, ibu[4])
    c.vline(43, 16, 19, kur[1])
    c.px(43, 17, ibu[3])

    # Central Ornate Escutcheon Plate & Heavy Brass/Iron Padlock (x=20..27, y=13..21)
    c.rect(20, 14, 27, 20, kur[1])
    c.rect(21, 14, 26, 19, ibu[3])
    c.hline(21, 26, 14, ibu[5])
    # Traditional horizontal bar-padlock (동양식 디귿자 자물쇠) in burnished gold/bronze
    c.rect(21, 17, 26, 20, org[3])
    c.hline(21, 26, 17, org[5])
    c.hline(22, 25, 18, org[4])
    c.vline(22, 15, 17, org[5])  # shackle left
    c.vline(25, 15, 17, org[4])  # shackle right
    c.px(23, 18, kur[1])         # keyhole

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-lib-desk (3x2 = 48x32, Class A)
# 장경각 문방사우·벼루·붓걸이 서안 — Scholarly rosewood writing desk with inkstone, hanging brush rack, and unrolled scroll.
# ---------------------------------------------------------------------------
def make_lib_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    brk = R["brick"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    blu = R["blue"]
    mid = R["midori"]
    whi = R["white"]
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow under trestle legs
    c.rect(3, 28, 44, 30, asp[0])
    c.hline(5, 12, 31, asp[1])
    c.hline(35, 42, 31, asp[1])

    # --- Desk Legs, Drawers & Openwork Rosewood Frame (y=18..30, x=3..44) ---
    # Kneehole shadow under drawers
    c.rect(8, 23, 39, 25, asp[0])

    # Left and right trestle leg assemblies with lattice stretchers
    for lx in (4, 40):
        c.rect(lx, 18, lx + 3, 29, dkw[0])
        c.rect(lx + 1, 19, lx + 2, 28, dkw[3])
        c.vline(lx + 1, 19, 27, flw[2])
        # Wide carved floor runner foot
        c.rect(lx - 1, 28, lx + 4, 29, dkw[0])
        c.hline(lx, lx + 3, 28, flw[2])
    # Carved cloud brackets at upper kneehole corners
    c.rect(8, 23, 10, 25, dkw[2])
    c.px(10, 25, None)
    c.rect(37, 23, 39, 25, dkw[2])
    c.px(37, 25, None)

    # Twin front drawers (y=18..22, x=7..40) with brass ring pulls
    c.rect(7, 18, 40, 23, dkw[0])
    c.rect(8, 19, 22, 22, dkw[3])   # left drawer
    c.hline(8, 22, 19, flw[2])
    c.rect(25, 19, 39, 22, dkw[3])  # right drawer
    c.hline(25, 39, 19, flw[2])
    # Brass drawer pulls
    c.rect(14, 20, 16, 21, org[4])
    c.px(15, 20, org[5])
    c.rect(31, 20, 33, 21, org[4])
    c.px(32, 20, org[5])

    # --- 3/4 Rosewood Tabletop (y=7..18, x=2..45) ---
    c.rect(2, 7, 45, 18, dkw[0])
    # Upturned scroll-wing ends (서안 귀솟음/권운두)
    c.rect(1, 6, 3, 9, dkw[0])
    c.px(2, 7, flw[4])
    c.rect(44, 6, 46, 9, dkw[0])
    c.px(45, 7, flw[3])

    # Polished rosewood top plane (y=8..16)
    c.rect(3, 8, 44, 16, dkw[4])
    c.hline(3, 40, 8, flw[4])  # top-left mitred highlight
    c.vline(3, 8, 16, flw[4])
    # Inner floating panel grain
    c.rect(5, 9, 42, 15, flw[2])
    c.hline(6, 36, 10, flw[3])
    c.hline(10, 41, 14, dkw[3])
    # Front tabletop edge thickness (y=17)
    c.hline(3, 44, 17, dkw[3])
    c.hline(4, 24, 17, flw[2])

    # --- Four Treasures of the Study (문방사우) on Tabletop ---

    # 1) Small celadon porcelain water dropper (연적, left side x=6..9, y=10..13)
    c.rect(6, 10, 9, 13, mid[2])
    c.rect(7, 10, 8, 12, mid[5])
    c.px(7, 10, mid[7])  # specular glaze dot

    # 2) Unrolled Xuan-paper martial calligraphy scroll (x=11..29, y=9..16)
    # Left & right rolled cylinder ends with blue silk brocade & gold knobs
    c.rect(11, 9, 13, 16, blu[2])
    c.vline(12, 9, 16, cha[7])
    c.px(12, 8, org[5])
    c.px(12, 17, org[4])

    c.rect(27, 9, 29, 16, blu[2])
    c.vline(28, 9, 16, cha[6])
    c.px(28, 8, org[5])
    c.px(28, 17, org[4])

    # Crisp white Xuan paper sheet (x=14..26, y=9..15)
    c.rect(14, 9, 26, 15, whi[5])
    c.hline(14, 25, 9, whi[6])
    c.hline(14, 26, 15, aka[7])
    # Jade bar paperweight at top of paper (서진, x=17..23, y=9)
    c.hline(17, 23, 9, mid[5])
    c.hline(18, 21, 9, mid[7])
    # Vertical columns of East Asian ink calligraphy + martial meridian diagram sketch
    for cx_col in (24, 22, 19):
        c.px(cx_col, 11, kur[1])
        c.px(cx_col, 12, kur[2])
        c.px(cx_col, 14, kur[1])
    c.px(16, 11, kur[2])
    c.px(17, 12, kur[1])
    c.px(16, 13, kur[2])
    # Bright cinnabar red chop seal stamp in lower-left of scroll
    c.rect(15, 13, 16, 14, red[3])
    c.px(15, 13, brk[4])

    # 3) Dark slate inkstone (벼루) + gold-flecked inkstick (먹) at x=31..37, y=12..16
    c.rect(31, 12, 37, 16, kur[0])
    c.rect(32, 12, 36, 15, kur[3])
    c.hline(32, 36, 12, kur[4])
    c.rect(33, 13, 35, 14, ink[0])  # glossy wet black ink well
    c.px(33, 13, kur[6])            # liquid ink glint
    # Inkstick resting diagonally on inkstone lip
    c.rect(36, 13, 37, 15, kur[1])
    c.px(36, 14, org[4])            # gilt character on inkstick

    # 4) Standing Rosewood Hanging Brush Rack (붓걸이, x=33..43, y=1..11)
    # Base feet sitting on rear-right of tabletop (y=10..11)
    c.rect(33, 10, 35, 11, dkw[0])
    c.px(34, 10, flw[3])
    c.rect(41, 10, 43, 11, dkw[0])
    c.px(42, 10, flw[3])
    # Twin vertical posts rising above desk (x=34 and x=42, y=2..10)
    c.vline(34, 2, 10, dkw[1])
    c.vline(42, 2, 10, dkw[1])
    # Ornate top crossbar with upturned dragon-cloud finials (y=1..3, x=32..44)
    c.hline(32, 44, 2, dkw[0])
    c.hline(33, 43, 3, flw[3])
    c.px(32, 1, org[5])
    c.px(44, 1, org[4])
    c.px(38, 1, org[5])  # center finial

    # Three calligraphy brushes hanging vertically (x=36, 38, 40)
    for bx, tip_col in ((36, whi[6]), (38, kur[1]), (40, whi[5])):
        c.px(bx, 3, red[3])          # silk suspension loop
        c.vline(bx, 4, 7, cha[6])    # golden bamboo brush shaft
        c.px(bx, 6, cha[4])          # bamboo node
        c.vline(bx, 8, 9, tip_col)   # pointed brush hair tip

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-lib-jar (2x2 = 32x32, Class A)
# 두루마리 꽂힌 청자 원통형 서통 — Large celadon porcelain cylinder filled with tied parchment and bamboo scrolls.
# ---------------------------------------------------------------------------
def make_lib_jar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    mid = R["midori"]
    mos = R["moss"]
    tea = R["teal"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    blu = R["blue"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 9.5, 2.2, asp[0])
    c.hline(9, 22, 30, asp[1])

    # Carved dark rosewood ring base (y=25..28, x=8..23)
    c.rect(8, 26, 23, 28, dkw[0])
    c.hline(9, 22, 26, dkw[4])
    c.hline(9, 22, 27, dkw[2])
    c.px(8, 28, None)
    c.px(23, 28, None)
    # Three short base feet
    c.rect(9, 28, 11, 29, dkw[1])
    c.rect(15, 28, 16, 29, dkw[1])
    c.rect(20, 28, 22, 29, dkw[1])

    # --- Cylindrical Celadon Porcelain Body (청자 서통, x=7..24, y=12..26) ---
    c.rect(7, 13, 24, 25, mid[1])
    c.hline(9, 22, 26, mid[1])

    # Smooth cylindrical 3/4 shading columns across x=8..23 (top-left light!)
    shade_cols = [
        mid[4],  # x=8 reflected rim
        mid[6],  # x=9 bright celadon
        mid[7],  # x=10 specular glaze ridge
        mid[7],  # x=11 specular glaze ridge
        mid[6],  # x=12
        mid[5],  # x=13
        mos[4],  # x=14
        mid[5],  # x=15
        mid[4],  # x=16
        mid[4],  # x=17
        mos[3],  # x=18
        mid[3],  # x=19
        mid[3],  # x=20
        mid[2],  # x=21
        mid[2],  # x=22
        mid[1],  # x=23 core edge
    ]
    for idx, col in enumerate(shade_cols):
        x = 8 + idx
        c.vline(x, 14, 25, col)
    # Glossy white porcelain highlight streak on upper-left shoulder
    c.vline(10, 15, 18, whi[6])
    c.px(11, 15, whi[6])

    # Sanggam inlaid celadon decorative band (상감 운학/뇌문띠, y=19..22)
    c.hline(8, 22, 18, mid[3])
    c.hline(8, 22, 23, mid[3])
    for fx in (9, 13, 17, 21):
        c.px(fx, 20, mid[7])
        c.px(fx + 1, 20, mid[6])
        c.px(fx + 1, 21, mid[2])
        c.px(fx, 21, mid[6])
    # Molded celadon bottom rim ring (y=25)
    c.hline(9, 18, 25, mid[5])
    c.hline(19, 22, 25, mid[2])

    # 3/4 Elliptical Celadon Mouth Rim (y=11..14, x=7..24)
    c.ellipse(15.5, 12.5, 8.6, 2.2, mid[1])
    c.ellipse(15.5, 12.5, 7.6, 1.6, mid[6])
    c.hline(9, 20, 14, mid[7])  # bright front lip of porcelain mouth
    c.rect(9, 12, 22, 13, dkw[1])  # dark hollow interior mouth

    # --- Bouquet of Rolled Scrolls & Bamboo Tubes Protruding (y=2..13, x=6..25) ---

    # Helper for vertical/angled scroll tube standing out of jar
    def stand_scroll(x0: int, y_top: int, y_bot: int, body_hi: tuple, body_mid: tuple, body_sh: tuple, cap_col: tuple, tie_y: int | None, tie_col: tuple | None = None) -> None:
        c.rect(x0 - 1, y_top, x0 + 3, y_bot, dkw[1])
        c.vline(x0, y_top + 1, y_bot, body_hi)
        c.vline(x0 + 1, y_top + 1, y_bot, body_mid)
        c.vline(x0 + 2, y_top + 1, y_bot, body_sh)
        # Spiral rolled top end-cap in 3/4 view
        c.hline(x0, x0 + 2, y_top, body_hi)
        c.px(x0 + 1, y_top + 1, cap_col)  # dowel tip or spiral core
        if tie_y is not None and tie_col is not None:
            c.hline(x0, x0 + 2, tie_y, tie_col)

    # Back-left tall golden bamboo scroll case (x=9..11, y=3..13)
    stand_scroll(9, 3, 13, cha[7], cha[6], cha[4], dkw[2], 7, cha[3])

    # Back-center tallest imperial gold-brocade scroll with jade knob (x=14..16, y=2..13)
    stand_scroll(14, 2, 13, org[5], org[4], org[3], tea[4], 6, red[3])
    c.px(15, 1, tea[5])  # protruding jade spindle tip

    # Back-right blue silk manual scroll (x=19..21, y=4..13)
    stand_scroll(19, 4, 13, blu[5], blu[3], blu[2], whi[6], 8, org[5])

    # Front-left leaning cream Xuan-paper scroll tied with crimson ribbon (x=6..8, y=6..13)
    stand_scroll(7, 6, 13, whi[6], aka[7], cha[6], red[3], 10, red[3])
    c.px(6, 11, red[4])  # fluttering ribbon tail
    c.px(6, 12, brk[3])

    # Front-center parchment scroll with turquoise brocade wrap (x=12..14, y=5..13)
    stand_scroll(12, 5, 13, aka[7], cha[7], cha[5], org[5], 9, tea[3])
    c.hline(12, 14, 10, tea[4])

    # Front-right warm parchment scroll with cinnabar ribbon (x=17..19, y=6..13)
    stand_scroll(17, 6, 13, whi[6], whi[5], aka[6], org[4], 10, brk[4])
    c.px(21, 11, org[5])  # hanging gold tag on right rim
    c.px(21, 12, red[3])

    # Re-establish crisp front porcelain lip overlapping base of scrolls (y=13..14)
    c.hline(8, 23, 13, dkw[1])
    c.hline(9, 21, 14, mid[7])
    c.px(8, 14, mid[5])
    c.px(22, 14, mid[4])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-lib-lad (2x3 = 32x48, Class A)
# 높은 서가용 이동식 대나무 사다리 — Slim jointed bamboo library ladder leaning cleanly for reaching upper scroll shelves.
# ---------------------------------------------------------------------------
def make_lib_lad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    cha = R["cha"]
    ear = R["earth"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    mid = R["midori"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadows under front & rear bamboo feet + rung shadow strips
    c.rect(5, 44, 11, 46, asp[0])
    c.rect(19, 44, 25, 46, asp[0])
    c.hline(10, 20, 45, asp[1])
    # Subtle rear support strut shadow (y=40..42)
    c.rect(9, 41, 13, 42, asp[1])
    c.rect(22, 41, 26, 42, asp[1])

    # --- Rear Folding/Stabiliser Bamboo Prop Frame (3/4 depth cues, darker tone) ---
    # Slim rear A-frame prop legs angling down from y=14 to y=41 (offset +3px right/up)
    for y in range(14, 42):
        shift = (41 - y) // 9
        rx_l = 10 + shift
        rx_r = 23 + shift
        c.px(rx_l, y, dkw[1])
        c.px(rx_l + 1, y, cha[3])
        c.px(rx_r, y, dkw[1])
        c.px(rx_r + 1, y, cha[3])
    # Rear cross-brace bar at y=29
    c.hline(12, 24, 29, dkw[1])
    c.hline(12, 24, 30, cha[3])

    # --- Main Leaning Front Bamboo Ladder Stiles (y=4..45) ---
    # Slight 3/4 upward lean: x shifts +3px from bottom y=45 to top y=4
    def stile_x(base_x: int, y: int) -> int:
        return base_x + (45 - y) // 14

    # Draw 6 sturdy horizontal bamboo rungs first so stiles & lashings bind cleanly
    rung_ys = [9, 15, 21, 27, 33, 39]
    for ry in rung_ys:
        xl = stile_x(6, ry) + 2
        xr = stile_x(20, ry)
        # 3/4 rung: dark outline top/bottom, bright top face (ry), warm front face (ry+1)
        c.hline(xl, xr, ry - 1, dkw[0])
        c.hline(xl, xr, ry, aka[7])      # 3/4 top surface highlight of bamboo step
        c.hline(xl, xr, ry + 1, cha[5])  # front cylindrical face
        c.hline(xl, xr, ry + 2, dkw[0])
        # Subtle bamboo joint notch on rung
        mid_x = (xl + xr) // 2 + ((ry // 6) % 2)
        c.px(mid_x, ry, cha[6])
        c.px(mid_x, ry + 1, cha[3])

    # Draw left and right main jointed bamboo stiles (4px wide incl. dark non-black outlines)
    for base_bx in (6, 20):
        for y in range(4, 46):
            sx = stile_x(base_bx, y)
            c.px(sx, y, dkw[0])          # left outline
            c.px(sx + 1, y, cha[7])      # top-left sunlit golden bamboo edge
            c.px(sx + 2, y, cha[5])      # bamboo cylinder midtone
            c.px(sx + 3, y, dkw[0])      # right outline
            # Seasoned green-gold bamboo sheen near upper-middle sections
            if (y % 7) in (2, 3):
                c.px(sx + 1, y, aka[7])
            elif (y % 7) == 5:
                c.px(sx + 2, y, mid[5])  # subtle natural bamboo tint
            # Prominent horizontal bamboo culm node rings every 7px
            if y % 7 == 0 and 6 <= y <= 42:
                c.px(sx + 1, y, cha[4])
                c.px(sx + 2, y, cha[3])
                c.px(sx + 1, y + 1, aka[7])

        # Iron/rubber protective floor ferrules at bottom feet (y=44..45)
        fx = stile_x(base_bx, 45)
        c.rect(fx, 44, fx + 3, 45, kur[1])
        c.px(fx + 1, 44, ibu[4])

        # Forged black-iron & brass top library rail hooks (y=1..5) curving over upper shelf bar
        tx = stile_x(base_bx, 4)
        c.rect(tx + 1, 2, tx + 3, 4, kur[1])
        c.hline(tx + 1, tx + 4, 1, kur[1])
        c.hline(tx + 2, tx + 4, 2, ibu[5])  # iron hook highlight
        c.px(tx + 4, 3, kur[1])             # curved hook tip
        c.hline(tx + 1, tx + 2, 4, org[4])  # brass collar band

    # Crossed dark rattan / crimson-cord lashings at every rung-to-stile joint
    for ry in rung_ys:
        for base_bx in (6, 20):
            jx = stile_x(base_bx, ry)
            c.rect(jx + 1, ry, jx + 2, ry + 1, dkw[2])
            c.px(jx + 1, ry, red[2])      # lacquered binding cord accent
            c.px(jx + 2, ry + 1, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-lib-lamp (1x3 = 16x48, Class A)
# 서고용 호롱불 청동 등잔 스탠드 — Tall slender bronze oil-lamp stand casting warm golden light over reading desks.
# ---------------------------------------------------------------------------
def make_lib_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dkw = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    brk = R["brick"]
    red = R["red"]
    mid = R["midori"]
    mos = R["moss"]
    whi = R["white"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow + warm golden ambient floor reflection
    c.rect(2, 44, 13, 46, asp[0])
    c.hline(4, 11, 47, asp[1])
    c.hline(5, 10, 45, cha[2])

    # --- Stepped Antique Bronze Lotus Pedestal Base (y=39..45, x=2..13) ---
    c.rect(2, 42, 13, 45, dkw[0])
    c.px(2, 42, None)
    c.px(13, 42, None)
    # 3/4 circular stepped bronze base
    c.hline(3, 12, 42, cha[6])
    c.hline(3, 8, 42, org[5])   # warm golden bounce from flame above
    c.hline(3, 12, 43, cha[4])
    c.hline(3, 12, 44, cha[2])
    # Verdigris patina accents on base crevices
    c.px(4, 43, mid[4])
    c.px(11, 43, mid[3])

    # Upper lotus-petal plinth collar (y=39..41, x=4..11)
    c.rect(4, 39, 11, 41, dkw[0])
    c.hline(5, 10, 39, cha[6])
    c.hline(5, 10, 40, mid[4])  # antique bronze patina ring
    c.px(6, 39, org[5])

    # --- Slender Turned Bronze Stand Column (y=16..38, x=6..9) ---
    c.rect(6, 16, 9, 38, dkw[0])
    c.vline(7, 16, 38, cha[6])  # lit left bronze edge
    c.vline(8, 16, 38, cha[3])  # shaded right bronze edge
    # Verdigris patina touches along lower shaft
    for py in (22, 29, 35):
        c.px(8, py, mid[3])

    # Turned bamboo-node / lotus bronze rings along shaft (y=19, 26, 33)
    for ny in (19, 26, 33):
        c.rect(5, ny, 10, ny + 1, dkw[0])
        c.px(6, ny, org[5])
        c.px(7, ny, cha[7])
        c.px(8, ny, cha[5])
        c.px(9, ny, mid[3])

    # Delicate hanging bronze wick-trimmer pin on chain at right (y=20..25, x=10..12)
    c.px(10, 20, dkw[0])
    c.px(11, 21, cha[5])
    c.vline(11, 22, 24, cha[4])
    c.px(11, 25, dkw[0])

    # --- Upper Bronze Drip Saucer & Oil Cup (호롱불 등잔, y=10..16, x=2..13) ---
    # Wide drip dish (y=14..16, x=2..13)
    c.rect(2, 14, 13, 15, dkw[0])
    c.hline(3, 12, 14, org[5])
    c.hline(4, 11, 15, cha[4])
    c.hline(5, 10, 16, dkw[0])

    # Oil reservoir bowl (y=10..13, x=4..11)
    c.rect(4, 10, 11, 13, dkw[0])
    c.hline(5, 10, 10, org[5])  # glowing golden oil rim
    c.hline(5, 10, 11, cha[6])
    c.hline(5, 10, 12, mid[4])  # patinated belly
    c.px(6, 11, org[5])

    # --- Arched Bronze Hood / Reflector Arm & Bright Oil Flame (y=1..10) ---
    # Slender curved rear bronze support arm on left (x=2..3, y=4..13) holding top lotus shade
    c.vline(2, 5, 13, dkw[0])
    c.vline(3, 4, 13, cha[5])
    c.px(3, 5, org[4])

    # Top bronze lotus-leaf smoke canopy (y=1..4, x=3..12)
    c.hline(7, 8, 1, org[4])    # top finial
    c.rect(4, 2, 11, 3, dkw[0])
    c.hline(5, 10, 2, cha[6])
    c.px(6, 2, org[5])
    c.hline(3, 12, 3, cha[4])
    c.hline(4, 11, 4, org[3])   # warm lit underside of canopy!

    # Radiant flickering oil-lamp flame (y=5..9, x=6..10) with crisp warm corona
    c.rect(6, 6, 10, 9, brk[4])   # warm crimson-amber outer flame aura
    c.px(6, 6, None)
    c.px(10, 6, None)
    c.px(8, 5, org[4])            # flame tip
    c.rect(7, 6, 9, 9, org[4])    # golden flame body
    c.rect(7, 7, 9, 9, org[5])    # bright gold inner flame
    c.vline(8, 7, 9, whi[6])      # white-hot wick flame core
    c.px(8, 10, kur[1])           # braided cotton wick tip entering bowl

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-lib-tab (4x2 = 64x32, Class A)
# 제자 열람용 긴 나무 좌식 탁자·방석 — Low long cedar study table flanked by neatly arranged silk meditation cushions.
# ---------------------------------------------------------------------------
def make_lib_tab() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dkw = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    blu = R["blue"]
    nav = R["navy"]
    mid = R["midori"]
    whi = R["white"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Helper to draw a plump 3/4 silk brocade floor cushion (방석, 14x7px)
    def draw_cushion(x0: int, y0: int, is_crimson: bool = False) -> None:
        # Contact shadow
        c.rect(x0 + 1, y0 + 5, x0 + 12, y0 + 7, asp[0])
        # Cushion outline with rounded corners
        c.rect(x0, y0, x0 + 13, y0 + 6, nav[0] if not is_crimson else dkw[0])
        for cx, cy in ((x0, y0), (x0 + 13, y0), (x0, y0 + 6), (x0 + 13, y0 + 6)):
            c.px(cx, cy, None)
        if not is_crimson:
            top_hi, top_mid, side_sh = blu[4], blu[2], nav[2]
        else:
            top_hi, top_mid, side_sh = red[3], brk[2], brk[1]
        # 3/4 top silk surface & plump front edge
        c.rect(x0 + 1, y0 + 1, x0 + 12, y0 + 4, top_mid)
        c.hline(x0 + 2, x0 + 10, y0 + 1, top_hi)
        c.hline(x0 + 1, x0 + 12, y0 + 5, side_sh)
        # Gold brocade piping, corner tassels & center tufted knot
        c.rect(x0 + 6, y0 + 2, x0 + 7, y0 + 3, org[4])
        c.px(x0 + 6, y0 + 2, org[5])
        c.px(x0 + 1, y0 + 1, org[4])
        c.px(x0 + 12, y0 + 1, org[3])
        c.px(x0 + 1, y0 + 5, org[4])
        c.px(x0 + 12, y0 + 5, org[3])

    # --- 1) Two Rear Silk Meditation Cushions Peeking Behind Table (y=1..7) ---
    draw_cushion(11, 1, is_crimson=False)
    draw_cushion(39, 1, is_crimson=False)

    # --- 2) Long Low Cedar Study Table (좌식 장탁, x=3..60, y=6..24) ---
    # Ground shadow under table legs
    c.rect(4, 22, 59, 24, asp[0])

    # Four sturdy low carved legs + side stretcher bars (y=17..24)
    for lx in (5, 22, 39, 55):
        c.rect(lx, 18, lx + 3, 24, dkw[0])
        c.rect(lx + 1, 18, lx + 2, 23, cha[4])
        c.vline(lx + 1, 18, 22, cha[6])
    # Carved front apron rail (y=18..20)
    c.rect(4, 17, 59, 20, dkw[0])
    c.hline(5, 58, 18, cha[4])
    c.hline(5, 58, 19, dkw[3])
    # Decorative brass cloud-plates along apron
    for ax in (13, 31, 48):
        c.rect(ax, 18, ax + 1, 19, org[4])

    # Wide 3/4 Cedar Plank Tabletop (x=3..60, y=6..17)
    c.rect(3, 6, 60, 17, dkw[0])
    # End breadboard battens (x=4..7 and x=56..59)
    c.rect(4, 7, 7, 15, cha[5])
    c.vline(4, 7, 15, cha[7])
    c.vline(7, 7, 15, dkw[3])
    c.rect(56, 7, 59, 15, cha[4])
    c.vline(56, 7, 15, dkw[3])

    # Long warm cedar planks (x=8..55, y=7..15)
    c.rect(8, 7, 55, 15, cha[6])
    c.hline(4, 54, 7, aka[7])    # top-left sunlit bevel highlight
    c.hline(8, 55, 11, cha[5])   # central plank seam
    c.hline(8, 55, 15, cha[5])
    # Subtle woodgrain streaks
    for gx, gy in ((14, 9), (27, 8), (35, 13), (49, 10), (20, 14)):
        c.hline(gx, gx + 4, gy, cha[5])
    # Tabletop front vertical thickness (y=16)
    c.hline(4, 59, 16, cha[4])
    c.hline(4, 34, 16, cha[5])

    # --- Study Items on the Long Cedar Table ---
    # Left station (x=12..23, y=8..14): Open thread-bound martial arts manual
    c.rect(12, 8, 23, 14, blu[1])
    c.rect(13, 9, 17, 13, whi[6])   # left page
    c.rect(18, 9, 22, 13, whi[5])   # right page
    c.vline(17, 9, 13, ced[4])      # center spine crease
    # Stance figure & calligraphy lines on open pages
    c.px(15, 10, red[3])
    c.vline(15, 11, 12, kur[2])
    c.vline(20, 10, 12, kur[2])
    c.vline(21, 10, 11, kur[3])

    # Center (x=29..34, y=9..13): Small celadon teapot & twin tea cups on bamboo tray
    c.rect(28, 10, 35, 13, dkw[2])
    c.rect(29, 9, 32, 12, mid[5])   # celadon teapot
    c.px(30, 9, mid[7])
    c.rect(33, 11, 34, 12, mid[6])  # teacup

    # Right station (x=39..52, y=8..14): Half-unrolled parchment scroll + small inkstone & brush
    c.rect(39, 8, 40, 14, org[4])   # left scroll roller
    c.rect(41, 9, 48, 13, aka[7])   # parchment sheet
    c.hline(41, 48, 9, whi[6])
    c.vline(46, 10, 12, kur[2])
    c.vline(44, 10, 12, kur[2])
    c.px(42, 12, red[3])            # red seal
    c.rect(50, 10, 52, 13, kur[2])  # mini inkstone
    c.px(51, 11, kur[0])
    c.hline(49, 53, 8, cha[4])      # resting brush

    # --- 3) Two Front Silk Meditation Cushions (y=23..30) ---
    # Deep indigo silk cushions with gold brocade centers neatly aligned in front
    draw_cushion(11, 23, is_crimson=False)
    draw_cushion(39, 23, is_crimson=False)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-lib-stat (2x3 = 32x48, Class A)
# 경락·혈도 표시 청동 동인상(의술/무공) — Detailed bronze acupuncture and meridian training figure mounted on a wooden plinth.
# ---------------------------------------------------------------------------
def make_lib_stat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    mid = R["midori"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 26, 46, asp[0])
    c.hline(7, 24, 47, asp[1])

    # --- Carved Rosewood Plinth Pedestal (x=6..25, y=34..45) ---
    c.rect(6, 34, 25, 45, dkw[0])
    c.px(6, 34, None)
    c.px(25, 34, None)
    # 3/4 plinth top platform (y=35..37)
    c.rect(7, 35, 24, 37, flw[3])
    c.hline(7, 22, 35, flw[4])
    # Circular cast-bronze mounting disc on top of plinth
    c.rect(10, 35, 21, 37, cha[4])
    c.hline(11, 19, 35, cha[6])
    c.hline(11, 20, 37, dkw[2])

    # Plinth front waist & recessed panel (y=38..43)
    c.hline(7, 24, 38, dkw[2])
    c.rect(7, 39, 24, 43, dkw[3])
    c.rect(9, 40, 22, 42, dkw[1])
    # Gilded brass title plate ("銅人" bronze man plaque)
    c.rect(12, 40, 19, 42, org[3])
    c.hline(13, 18, 41, org[5])
    c.px(15, 41, dkw[2])
    # Plinth bracket feet (y=44..45)
    c.rect(10, 44, 21, 45, asp[0])
    c.rect(7, 44, 9, 45, dkw[2])
    c.rect(22, 44, 24, 45, dkw[2])

    # --- Song/Ming Wuxia Bronze Acupoint Figure (청동 동인상, y=2..36, centered x=15..16) ---
    # 1) Legs & Feet standing firmly on bronze plinth disc (y=25..36)
    # Left leg (viewer's left, x=12..14) & Right leg (viewer's right, x=17..19)
    c.rect(11, 25, 15, 36, dkw[0])
    c.rect(16, 25, 20, 36, dkw[0])
    c.vline(12, 26, 35, cha[6])   # lit left leg bronze highlight
    c.vline(13, 26, 35, cha[5])
    c.vline(14, 26, 35, cha[3])
    c.vline(17, 26, 35, cha[5])   # right leg bronze
    c.vline(18, 26, 35, cha[4])
    c.vline(19, 26, 35, mid[2])   # patinated shadow edge
    # Feet planted at y=35..36
    c.rect(11, 35, 14, 36, cha[5])
    c.px(11, 35, org[5])
    c.rect(17, 35, 20, 36, cha[4])

    # 2) Traditional folded waist cloth / loin-drape (y=22..26, x=11..20)
    c.rect(11, 22, 20, 26, dkw[0])
    c.rect(12, 22, 19, 25, cha[4])
    c.hline(12, 18, 22, cha[6])
    c.rect(15, 23, 16, 26, mid[3])  # central sash fold with verdigris patina

    # 3) Defined Anatomical Torso & Shoulders (y=11..22, x=10..21)
    c.rect(10, 11, 21, 15, dkw[0])
    c.rect(11, 15, 20, 22, dkw[0])
    # Sculpted bronze chest & abdomen shading
    c.rect(12, 12, 19, 21, cha[5])
    c.vline(12, 12, 20, cha[6])
    c.vline(13, 12, 16, org[5])   # bright bronze pectoral gleam
    c.vline(19, 12, 21, cha[3])
    c.px(18, 15, mid[3])          # subtle antique verdigris in rib crease
    c.hline(13, 18, 16, cha[3])   # pectoral contour

    # 4) Open Meridian-Display Arms (palms facing forward, x=7..10 and x=21..24, y=12..24)
    # Viewer's left arm (x=7..10)
    c.rect(8, 12, 11, 18, dkw[0])
    c.rect(7, 17, 10, 24, dkw[0])
    c.vline(9, 13, 17, cha[6])
    c.vline(10, 13, 17, cha[4])
    c.vline(8, 18, 23, cha[6])
    c.vline(9, 18, 23, cha[4])
    c.px(8, 23, org[5])           # open palm gleam

    # Viewer's right arm (x=21..24)
    c.rect(20, 12, 23, 18, dkw[0])
    c.rect(21, 17, 24, 24, dkw[0])
    c.vline(21, 13, 17, cha[5])
    c.vline(22, 13, 17, cha[3])
    c.vline(22, 18, 23, cha[5])
    c.vline(23, 18, 23, mid[2])
    c.px(22, 23, cha[6])

    # 5) Head & Scholarly Topknot (상투, y=2..11, x=12..19)
    # Topknot bun (y=2..4, x=14..17)
    c.rect(14, 2, 17, 4, dkw[0])
    c.rect(15, 3, 16, 4, cha[5])
    c.px(15, 2, org[5])           # topknot hairpin gleam
    # Head (y=4..10, x=12..19) & neck (y=10..11)
    c.rect(12, 4, 19, 10, dkw[0])
    c.px(12, 4, None)
    c.px(19, 4, None)
    c.rect(13, 5, 18, 9, cha[5])
    c.vline(13, 5, 8, cha[7])     # left brow/cheek highlight
    c.vline(18, 5, 9, cha[3])
    c.px(14, 7, dkw[2])           # serene closed/cast bronze eye
    c.px(17, 7, dkw[2])
    c.hline(14, 17, 10, cha[4])   # neck

    # --- 6) Engraved Meridian Channels (경락) & Glowing Inlaid Acupoints (혈도) ---
    # Central Conception Vessel (임맥 Ren Mai) line down torso
    c.vline(15, 12, 21, dkw[2])
    # Key major acupoints inlaid in cinnabar red, turquoise jade, and gold:
    c.px(15, 5, org[5])           # 백회/인당 (brow point)
    c.px(15, 11, tea[4])          # 천돌 (throat point)
    c.px(15, 14, red[4])          # 단중 (Tanzhong chest qi center)
    c.px(15, 17, org[5])          # 중완 (solar plexus)
    c.px(15, 20, red[3])          # 기해/단전 (Lower Dantian!)
    # Bilateral Lung/Stomach meridian points on shoulders, arms, and legs
    c.px(13, 13, tea[4])
    c.px(18, 13, tea[4])
    c.px(9, 16, red[3])           # left arm acupoint
    c.px(8, 20, tea[4])           # left wrist meridian
    c.px(22, 16, red[3])          # right arm acupoint
    c.px(22, 20, tea[4])          # right wrist meridian
    c.px(13, 28, red[3])          # left thigh Zusanli/meridian
    c.px(13, 32, tea[4])          # left shin acupoint
    c.px(18, 28, red[3])          # right thigh acupoint
    c.px(18, 32, tea[4])          # right shin acupoint

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-lib-box (2x2 = 32x32, Class A)
# 죽간·고서 묶음 쌓인 나무 상자 — Open cedar archive crates filled with bamboo slips and stitched blue-bound books.
# ---------------------------------------------------------------------------
def make_lib_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    blu = R["blue"]
    nav = R["navy"]
    whi = R["white"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadow under crates & side stack
    c.rect(2, 27, 29, 29, asp[0])
    c.hline(4, 27, 30, asp[1])

    # --- 1) Rear-Right Elevated Archive Crate Filled with Blue Stitched Books (x=11..29, y=4..24) ---
    c.rect(11, 5, 29, 24, dkw[0])
    # 3/4 crate rim walls (y=5..12)
    c.rect(12, 6, 28, 12, dkw[1])  # interior hollow
    c.hline(12, 28, 5, cha[6])     # back rim top edge
    c.vline(12, 5, 12, cha[6])     # left rim
    c.vline(28, 5, 12, cha[4])     # right rim

    # Stacked & upright Ming/Song stitched blue-bound books (선장 고서) inside rear crate (y=3..12)
    # Left upright cluster of blue codices jutting above crate rim (x=13..20, y=3..12)
    for bx, bcol, h_top in ((13, blu[3], 3), (15, nav[3], 4), (17, blu[4], 3), (19, blu[2], 4)):
        c.rect(bx, h_top, bx + 1, 12, dkw[0])
        c.vline(bx, h_top + 1, 12, bcol)
        c.vline(bx + 1, h_top + 1, 12, whi[5])  # visible paper block edge
        c.px(bx, h_top + 2, whi[6])              # white silk binding stitch
        c.px(bx, h_top + 5, whi[6])
    # Right flat-stacked blue manual pile inside rear crate (x=21..27, y=5..12)
    c.rect(21, 5, 27, 8, blu[3])
    c.hline(22, 26, 5, blu[4])
    c.rect(23, 6, 25, 7, whi[6])   # vertical white paper title label on top book!
    c.hline(21, 27, 9, aka[7])     # cream paper fore-edge
    c.hline(21, 27, 10, blu[2])
    c.hline(21, 27, 11, whi[5])

    # Rear crate front cedar slats (y=12..23, x=19..28 visible on right)
    c.hline(12, 28, 12, cha[6])    # front upper rim of rear crate
    c.rect(20, 13, 28, 23, cha[4])
    c.hline(20, 28, 17, dkw[2])    # horizontal plank gap
    c.hline(20, 28, 18, cha[5])
    c.vline(27, 13, 23, kur[2])    # iron corner strap
    c.px(27, 14, ibu[5])
    c.px(27, 22, ibu[5])

    # --- 2) Foreground Main Open Cedar Crate Packed with Rolled Bamboo Slips (죽간, x=2..22, y=10..28) ---
    c.rect(2, 11, 22, 28, dkw[0])
    # Crate interior cavity (x=3..21, y=12..17)
    c.rect(3, 12, 21, 17, dkw[1])
    c.hline(3, 21, 11, cha[6])     # back cedar rim
    c.vline(3, 11, 17, cha[7])     # left cedar rim highlight
    c.vline(21, 11, 17, cha[4])    # right cedar rim

    # Bundles of Golden Bamboo Slips (죽간 / 竹簡) jutting out of front crate (y=8..17, x=4..20)
    # Three tied upright/slanted bamboo-slip rolls & fanned slats with crimson binding cords!
    for gx in range(4, 21):
        top_y = 9 if (gx % 5 in (1, 2)) else 10
        slat_col = aka[7] if (gx % 2 == 0) else cha[6]
        if gx in (9, 15):
            slat_col = dkw[1]  # bundle separation shadow
        else:
            c.px(gx, top_y - 1, dkw[0])
            c.vline(gx, top_y, 17, slat_col)
            # Woven horizontal crimson/hemp binding cords across bamboo slips!
            c.px(gx, top_y + 2, red[3] if gx < 15 else cha[3])
            c.px(gx, top_y + 5, red[3] if gx < 15 else cha[3])
            # Tiny vertical ink character dots on bamboo slips
            if gx % 2 == 0:
                c.px(gx, top_y + 3, dkw[2])
                c.px(gx, top_y + 4, dkw[3])

    # Front cedar crate wall (y=17..27, x=3..21)
    c.hline(2, 22, 17, dkw[0])
    c.hline(3, 21, 18, aka[7])     # bright 3/4 front rim top bevel
    c.rect(3, 19, 21, 27, cha[5])
    # Horizontal plank division + corner wood/iron cleats
    c.hline(3, 21, 23, dkw[2])
    c.hline(3, 18, 24, cha[6])
    c.vline(3, 19, 27, cha[6])     # left corner cleat
    c.vline(4, 19, 27, cha[4])
    c.vline(20, 19, 27, cha[4])    # right corner cleat
    c.vline(21, 19, 27, cha[3])
    # Iron corner brackets
    c.rect(3, 19, 4, 20, kur[2])
    c.px(3, 19, ibu[5])
    c.rect(20, 19, 21, 20, kur[2])
    c.rect(3, 26, 4, 27, kur[2])
    c.rect(20, 26, 21, 27, kur[2])

    # Pasted white Xuan-paper archive inventory label with red sect chop stamp on crate front (x=9..14, y=20..25)
    c.rect(9, 20, 14, 25, whi[5])
    c.hline(9, 13, 20, whi[6])
    c.vline(12, 21, 23, kur[2])    # inventory ink characters
    c.vline(10, 21, 22, kur[2])
    c.rect(10, 23, 11, 24, red[3]) # red vermilion archive seal!

    # Extra small tied stack of two blue manuals resting at bottom-right beside crate (x=23..29, y=22..27)
    c.rect(23, 22, 29, 27, dkw[0])
    c.rect(24, 22, 28, 24, blu[3])
    c.hline(24, 28, 22, blu[4])
    c.hline(24, 28, 25, whi[5])    # paper pages
    c.hline(24, 28, 26, nav[2])
    c.vline(26, 22, 26, aka[7])    # hemp cord tying the stack

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-lib-mat (3x2 = 48x32, Class C, decal)
# 대나무 돗자리 서고 바닥 러그(바닥) — Walkable woven golden bamboo study mat bordered with dark indigo cloth.
# ---------------------------------------------------------------------------
def make_lib_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nav = R["navy"]
    blu = R["blue"]
    cha = R["cha"]
    ear = R["earth"]
    aka = R["aka"]
    org = R["orange"]
    dkw = R["darkwood"]

    # Flat walkable Class C decal (no extruded height, no drop shadow)
    # Outer non-black dark indigo outline (x=1..46, y=1..30) with neat 1px clipped corners
    c.rect(1, 1, 46, 30, nav[0])
    for cx, cy in ((1, 1), (46, 1), (1, 30), (46, 30)):
        c.px(cx, cy, None)

    # --- Dark Indigo Cloth Brocade Border (x=2..45, y=2..29, 3px band) ---
    c.rect(2, 2, 45, 29, nav[2])
    # Top & left lit indigo cloth bevel
    c.hline(2, 44, 2, blu[2])
    c.vline(2, 2, 28, blu[2])
    # Bottom & right deeper indigo fold
    c.hline(3, 45, 29, nav[1])
    c.vline(45, 3, 29, nav[1])

    # Subtle woven indigo-and-gold fretwork stitches along the cloth border
    for bx in range(6, 43, 4):
        c.px(bx, 3, blu[3])
        c.px(bx + 1, 3, nav[3])
        c.px(bx, 28, blu[2])
        c.px(bx + 1, 28, nav[3])
    for by in range(6, 27, 4):
        c.px(3, by, blu[3])
        c.px(3, by + 1, nav[3])
        c.px(44, by, blu[2])
        c.px(44, by + 1, nav[3])

    # Mitered brocade corner medallions (4 corners) with muted gold thread accent
    for mx, my in ((3, 3), (43, 3), (3, 27), (43, 27)):
        c.rect(mx, my, mx + 1, my + 1, blu[3])
        c.px(mx, my, cha[6])

    # Inner indigo stitching seam framing the bamboo weave (x=5..42, y=5..26)
    c.frame(5, 5, 42, 26, nav[1])

    # --- Woven Golden Bamboo Mat Field (대나무 돗자리, x=6..41, y=6..25) ---
    for y in range(6, 26):
        for x in range(6, 42):
            # Fine horizontal bamboo strips woven in alternating 3px-pair twill rhythm
            strip_phase = ((x // 2) + (y % 2)) % 3
            if strip_phase == 0:
                col = cha[7] if (x + y < 44) else cha[6]
            elif strip_phase == 1:
                col = cha[6]
            else:
                col = ear[4] if (y % 2 == 0) else cha[5]
            c.px(x, y, col)

    # Top-left gentle light sheen along inner bamboo edge
    c.hline(6, 36, 6, aka[7])
    c.vline(6, 6, 21, cha[7])

    # Four vertical indigo warp-thread binding seams holding the bamboo slats together (x=14, 23, 33)
    for wx in (14, 24, 33):
        for y in range(6, 26):
            c.px(wx, y, nav[2] if (y % 2 == 0) else cha[4])

    # Subtle woven central lozenge / fret medallion (flat low-contrast woven bamboo tone)
    cx, cy = 23, 15
    c.frame(cx - 4, cy - 3, cx + 5, cy + 3, cha[4])
    c.frame(cx - 3, cy - 2, cx + 4, cy + 2, cha[7])
    c.rect(cx - 1, cy - 1, cx + 2, cy + 1, cha[5])
    c.px(cx, cy, aka[7])
    c.px(cx + 1, cy, aka[7])

    # Natural seasoned bamboo culm node flecks scattered subtly across slats
    for nx, ny in ((9, 9), (18, 12), (29, 8), (38, 14), (11, 21), (20, 23), (36, 22)):
        c.px(nx, ny, cha[4])
        c.px(nx + 1, ny, aka[7])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-lib-shelf", 3, 3, "Class A", make_lib_shelf),
    ("mu-w01-lib-case", 3, 2, "Class A", make_lib_case),
    ("mu-w01-lib-desk", 3, 2, "Class A", make_lib_desk),
    ("mu-w01-lib-jar", 2, 2, "Class A", make_lib_jar),
    ("mu-w01-lib-lad", 2, 3, "Class A", make_lib_lad),
    ("mu-w01-lib-lamp", 1, 3, "Class A", make_lib_lamp),
    ("mu-w01-lib-tab", 4, 2, "Class A", make_lib_tab),
    ("mu-w01-lib-stat", 2, 3, "Class A", make_lib_stat),
    ("mu-w01-lib-box", 2, 2, "Class A", make_lib_box),
    ("mu-w01-lib-mat", 3, 2, "Class C (decal)", make_lib_mat),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b03 Scripture Library & Four Treasures (4x QA + 1x | murim-wuxia.json)",
        fill=(236, 234, 226, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 27, 40, 255), outline=(72, 66, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 40, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(56, 51, 70, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 70, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 70, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(104, 96, 124, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 38, 54, 255), outline=(104, 96, 124, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(240, 236, 228, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 168, 192, 255))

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
