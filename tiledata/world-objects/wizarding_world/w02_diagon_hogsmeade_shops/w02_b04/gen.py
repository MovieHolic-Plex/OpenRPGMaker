#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W02 batch w02_b04.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b04
Title: 마법 서점·깃펜·양피지·부엉이우편 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w02-bk-book-cart (3x2 = 48x32, Class A)
# Wheeled wooden sidewalk bookstall overflowing with colorful secondhand spellbooks.
# ---------------------------------------------------------------------------
def make_book_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    stl = R["steel"]
    yel = R["yellow"]
    cre = R["cream"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]
    tea = R["teal"]
    aka = R["aka"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(7, 28, 45, 30, asp[0])
    c.hline(9, 44, 31, asp[1])

    # Rear wheel rims peeking behind cart undercarriage
    for wx in (16, 35):
        c.ellipse(wx, 25, 4.0, 3.8, dkw[1])
        c.ellipse(wx, 25, 2.8, 2.6, dkw[3])

    # Left wooden push-handles (x=1..6, y=11..16)
    c.hline(2, 6, 11, dkw[2])
    c.hline(2, 6, 12, ced[4])
    c.px(1, 11, yel[3])
    c.px(1, 12, yel[4])  # brass grip cap (back handle)
    c.hline(1, 6, 14, dkw[1])
    c.hline(2, 6, 15, wod[4])
    c.hline(2, 6, 16, dkw[2])
    c.px(1, 15, yel[4])
    c.px(1, 16, yel[2])  # brass grip cap (front handle)

    # Back gallery rail & sale placard (y=2..7)
    c.rect(6, 4, 44, 7, dkw[1])
    c.hline(7, 43, 5, wod[4])
    c.hline(7, 43, 6, wod[2])
    # Brass corner finials on rear posts
    for fx in (6, 44):
        c.vline(fx, 3, 6, dkw[2])
        c.px(fx, 2, yel[4])
        c.px(fx, 3, yel[3])

    # Main 3/4 bookstall trough & front wooden body (x=5..44, y=6..23)
    c.rect(5, 6, 44, 23, dkw[1])
    # Open 3/4 top book-trough interior (y=6..15 -> 10px visible top depth)
    c.rect(6, 6, 43, 15, dkw[2])
    c.vline(6, 6, 15, ced[4])   # sunlit left inner wall
    c.vline(43, 6, 15, wod[2])  # shaded right inner wall

    # Back row of colorful secondhand spellbooks (y=3..10)
    back_books = [
        (7, 9, 4, red, yel[4]),
        (10, 12, 3, nav, cre[5]),
        (13, 16, 4, grn, yel[4]),
        (17, 19, 5, flw, yel[3]),
        (20, 23, 3, blu, yel[5]),
        (24, 26, 4, aka, cre[5]),
        (27, 30, 3, tea, yel[4]),
        (31, 33, 5, red, yel[4]),
        (34, 36, 4, nav, yel[3]),
    ]
    for x0, x1, y_top, ramp, band in back_books:
        c.rect(x0, y_top, x1, 10, ramp[1])
        c.rect(x0, y_top + 1, x1 - 1, 10, ramp[3])
        c.vline(x0, y_top + 1, 10, ramp[4])  # top-left lit spine edge
        # 3/4 book top showing cream page block
        c.hline(x0, x1, y_top, ramp[4])
        if x1 - x0 >= 2:
            c.hline(x0 + 1, x1 - 1, y_top + 1, cre[5])
        c.hline(x0, x1 - 1, y_top + 3, band)

    # Discount wooden placard on back-right ("SALE" sign, x=36..43, y=1..8)
    c.rect(36, 1, 43, 7, wod[1])
    c.rect(37, 2, 42, 6, cre[5])
    c.hline(37, 42, 2, cre[6])
    # Red painted discount lettering & gold star dot
    c.px(38, 3, red[3])
    c.px(38, 4, red[2])
    c.px(40, 3, red[3])
    c.px(40, 4, red[3])
    c.px(41, 5, ink[2])
    c.vline(39, 7, 9, wod[3])

    # Middle wooden trough divider rail (y=10)
    c.hline(6, 43, 10, ced[3])
    c.hline(7, 42, 10, ced[4])

    # Front row of spellbooks + flat-stacked oversized tomes on right (y=8..15)
    front_books = [
        (7, 10, 9, blu, yel[4]),
        (11, 13, 8, aka, yel[4]),
        (14, 16, 10, tea, cre[5]),
        (17, 20, 8, red, yel[5]),
        (21, 23, 9, grn, yel[4]),
        (24, 27, 8, nav, yel[4]),
        (28, 30, 10, flw, cre[5]),
        (31, 34, 9, aka, yel[4]),
    ]
    for x0, x1, y_top, ramp, band in front_books:
        c.rect(x0, y_top, x1, 14, ramp[1])
        c.rect(x0, y_top + 1, x1 - 1, 14, ramp[3])
        c.vline(x0, y_top + 1, 14, ramp[4])
        c.hline(x0, x1, y_top, ramp[4])
        if x1 - x0 >= 2:
            c.hline(x0 + 1, x1 - 1, y_top + 1, cre[6])
        c.hline(x0, x1 - 1, y_top + 3, band)

    # Flat-stacked heavy grimoires on right end of trough (x=35..42, y=9..14)
    c.rect(35, 11, 42, 14, grn[1])
    c.hline(35, 42, 11, grn[4])
    c.hline(36, 41, 13, cre[5])  # page edges
    c.rect(36, 8, 42, 11, red[2])
    c.rect(36, 8, 41, 10, red[4])
    c.px(38, 9, yel[4])
    c.px(39, 9, yel[5])  # gilded cover emblem

    # Front wooden stall lip & apron elevation (y=15..23)
    c.hline(5, 44, 15, ced[5])  # sunlit front rim
    c.hline(5, 44, 16, dkw[1])  # 1px lip overhang shadow
    c.rect(6, 17, 43, 22, wod[3])
    # Two recessed oak panels on front apron
    for px0, px1 in ((8, 23), (26, 41)):
        c.rect(px0, 18, px1, 21, wod[2])
        c.hline(px0, px1, 17, dkw[2])
        c.hline(px0 + 1, px1, 21, ced[4])
        c.vline(px0 + 1, 18, 20, wod[4])
    # Center stile & wrought-iron corner brackets
    c.vline(24, 17, 22, ced[3])
    c.vline(25, 17, 22, wod[2])
    for bx in (6, 43):
        c.vline(bx, 17, 22, stl[2])
        c.px(bx, 18, stl[4])
        c.px(bx, 21, stl[4])
    # Dangling crimson & gold ribbon bookmarks over front rim
    c.vline(18, 14, 18, red[4])
    c.px(18, 19, yel[4])
    c.vline(32, 14, 17, yel[4])

    # Right wooden stabilizing leg (x=41..43, y=23..29)
    c.rect(41, 23, 43, 29, dkw[1])
    c.vline(41, 24, 28, wod[4])
    c.vline(42, 24, 28, wod[2])
    c.hline(41, 43, 29, stl[2])

    # Two front iron-rimmed spoked wooden wheels (cx=13, cy=25 and cx=31, cy=25)
    for wx in (13, 31):
        c.ellipse(wx, 25, 5.2, 5.2, stl[1])   # iron tire outer
        c.ellipse(wx, 25, 4.3, 4.3, wod[3])   # oak felloe ring
        c.ellipse(wx, 25, 3.2, 3.2, asp[0])   # wheel cutout gap
        # Top-left rim highlight
        c.px(wx - 3, 21, stl[4])
        c.px(wx - 2, 20, stl[4])
        c.px(wx - 4, 22, stl[3])
        c.px(wx - 3, 22, ced[4])
        c.px(wx - 2, 21, ced[4])
        # Wooden spokes (+ and x)
        c.hline(wx - 3, wx + 3, 25, ced[3])
        c.vline(wx, 22, 28, ced[3])
        c.px(wx - 2, 23, wod[4])
        c.px(wx + 2, 23, wod[3])
        c.px(wx - 2, 27, wod[3])
        c.px(wx + 2, 27, wod[2])
        # Brass axle hub
        c.rect(wx - 1, 24, wx + 1, 26, yel[2])
        c.px(wx, 25, yel[5])
        c.px(wx - 1, 24, yel[4])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-bk-cage-book (2x2 = 32x32, Class A)
# Iron-barred display cage containing furry snapping monster spellbooks belted shut.
# ---------------------------------------------------------------------------
def make_cage_book() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    yel = R["yellow"]
    red = R["red"]
    cre = R["cream"]
    whi = R["white"]
    strw = R["straw"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, asp[0])
    c.hline(6, 28, 31, asp[1])

    # Stout dark-oak & iron display base tray (x=3..28, y=24..29)
    c.rect(3, 24, 28, 29, dkw[1])
    c.hline(4, 27, 24, ced[4])  # 3/4 tray top lip
    c.hline(4, 27, 25, wod[4])
    c.rect(4, 26, 27, 28, wod[2])
    c.hline(4, 27, 26, wod[3])
    for sx in (4, 27):
        c.px(sx, 27, yel[4])  # brass base rivets

    # Cage interior cavity (x=5..26, y=5..24) drawn BEFORE front bars
    c.rect(5, 5, 26, 24, ink[0])
    # Straw bedding on floor of cage
    for sx, sy, sc in [
        (6, 23, strw[2]), (7, 24, strw[3]), (9, 23, strw[4]), (11, 24, strw[2]),
        (19, 24, strw[3]), (22, 23, strw[4]), (24, 24, strw[2]), (25, 23, strw[3]),
    ]:
        c.px(sx, sy, sc)

    # Smaller secondary furry monster book wedged in rear-right (x=11..24, y=8..13)
    c.rect(11, 9, 24, 13, cha[2])
    c.hline(12, 23, 9, cha[4])
    c.px(19, 10, yel[4])
    c.px(21, 10, yel[5])  # peeking eyes

    # Main furry snapping Monster Book of Monsters inside cage (x=6..25, y=11..23)
    c.rect(7, 11, 24, 23, cha[2])
    c.rect(8, 11, 23, 15, cha[4])  # 3/4 furry top cover
    c.hline(9, 22, 12, cha[5])
    c.hline(10, 19, 11, cha[6])    # sunlit shaggy fur crest
    # Ragged fur tufts jutting out left, right, and bottom
    for fx, fy, fc in [
        (6, 13, cha[4]), (6, 16, cha[3]), (6, 20, cha[4]), (7, 10, cha[5]),
        (11, 10, cha[5]), (18, 10, cha[4]), (22, 10, cha[3]),
        (25, 14, cha[3]), (25, 18, cha[2]), (25, 21, cha[3]),
        (7, 24, cha[4]), (11, 24, cha[5]), (20, 24, cha[4]),
    ]:
        c.px(fx, fy, fc)

    # Four spider-like monster eyes peering along front brow ridge (y=13..14)
    for ex in (9, 12, 19, 22):
        c.px(ex, 13, yel[5])
        c.px(ex, 14, red[3])
        c.px(ex + 1, 13, flw[2])

    # Snarling mouth / pages seam (y=16..21) with red tongue & sharp white fangs!
    c.rect(8, 16, 23, 21, red[1])
    c.hline(9, 22, 18, red[3])  # snapping tongue
    c.hline(9, 21, 19, red[4])
    # Jagged upper & lower white fangs
    for tx in (9, 11, 13, 18, 20, 22):
        c.px(tx, 16, whi[6])
        c.px(tx, 17, cre[5])
    for tx in (10, 12, 19, 21):
        c.px(tx, 21, whi[6])
        c.px(tx, 20, cre[4])
    # Lower furry book jaw
    c.hline(8, 23, 22, cha[3])
    c.hline(9, 22, 23, cha[4])

    # Thick leather belt & brass buckle cinching the monster book shut (x=14..17)
    c.rect(14, 11, 17, 23, dkw[1])
    c.vline(15, 11, 23, wod[3])
    c.vline(16, 11, 23, wod[2])
    c.frame(14, 16, 17, 19, yel[4])  # gleaming brass buckle
    c.px(14, 16, yel[5])
    c.px(16, 18, yel[3])

    # 3/4 Top Wrought-Iron Cage Roof Grid (x=4..27, y=4..11 -> 8px top plane)
    c.frame(4, 4, 27, 11, kur[1])
    c.hline(5, 26, 4, stl[4])   # sunlit rear-top iron edge
    c.vline(4, 4, 11, stl[3])
    # Roof iron bars running front-to-back
    for bx in (8, 12, 16, 20, 23):
        c.vline(bx, 5, 10, kur[2])
        c.px(bx, 5, stl[4])
    c.hline(5, 26, 7, kur[2])   # roof cross-brace
    c.hline(4, 27, 11, stl[4])  # crisp front roof eave bar
    c.hline(5, 26, 12, kur[0])

    # Corner iron spikes & central brass carry ring (y=1..4)
    for cx0 in (4, 27):
        c.px(cx0, 3, kur[2])
        c.px(cx0, 2, yel[4])
    c.frame(14, 1, 17, 3, yel[3])
    c.px(14, 1, yel[5])
    c.px(15, 1, yel[5])

    # Front vertical wrought-iron cage bars (drawn OVER the monster book)
    for bx in (4, 8, 12, 16, 20, 24, 27):
        c.vline(bx, 11, 24, kur[1])
        if bx < 24:
            c.vline(bx, 12, 23, kur[2])
            c.px(bx, 13, stl[4])
            c.px(bx, 19, stl[3])
    # Horizontal riveted iron lock-band across front (y=17)
    c.hline(4, 27, 17, kur[2])
    for rx in (8, 12, 16, 24):
        c.px(rx, 17, stl[5])

    # Heavy brass padlock on front cage door (x=19..22, y=16..21)
    c.vline(20, 15, 17, stl[4])
    c.vline(21, 15, 17, stl[2])
    c.rect(19, 17, 22, 21, yel[2])
    c.rect(19, 17, 21, 20, yel[4])
    c.px(19, 17, yel[5])
    c.px(20, 19, dkw[0])  # keyhole

    # Small dangling cream & crimson warning tag on top-left bar (x=5..7, y=12..15)
    c.rect(5, 12, 7, 15, cre[5])
    c.hline(5, 7, 12, red[3])
    c.px(6, 14, red[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-bk-quill-std (2x2 = 32x32, Class A)
# Stepped oak stationery counter filled with colorful feather quills and faceted inkpots.
# ---------------------------------------------------------------------------
def make_quill_std() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    yel = R["yellow"]
    red = R["red"]
    ora = R["orange"]
    tea = R["teal"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    mid = R["midori"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, asp[0])
    c.hline(5, 28, 31, asp[1])

    # Stepped oak stationery counter body (x=2..29, y=10..29)
    # Upper rear step tier (x=3..28, y=10..15)
    c.rect(3, 10, 28, 15, dkw[1])
    c.rect(4, 11, 27, 13, ced[4])
    c.hline(4, 27, 14, ced[5])  # sunlit upper step lip
    c.hline(4, 27, 15, wod[2])  # step riser shadow

    # Lower front 3/4 counter deck (x=2..29, y=15..20)
    c.rect(2, 15, 29, 29, dkw[1])
    c.rect(3, 16, 28, 19, ced[4])
    c.hline(3, 28, 16, ced[3])
    c.hline(3, 28, 20, ced[6])  # crisp front counter bullnose
    c.hline(3, 28, 21, dkw[1])
    # Green leather blotter pad in center of lower tier
    c.rect(11, 16, 20, 19, mid[2])
    c.rect(12, 17, 19, 18, mid[3])
    c.px(11, 16, yel[4])
    c.px(20, 16, yel[4])
    c.px(11, 19, yel[4])
    c.px(20, 19, yel[3])

    # Four ornate brass/porcelain quill holder pots on upper tier (y=9..13)
    for hx in (6, 12, 18, 24):
        c.rect(hx, 9, hx + 2, 12, yel[2])
        c.vline(hx, 9, 12, yel[4])
        c.hline(hx, hx + 2, 9, yel[5])

    # 1) Eagle Feather Quill (left, x=3..8, y=2..9) - warm golden-amber & brown
    for qx, qy, qc in [
        (7, 9, cre[6]), (7, 8, cre[5]), (6, 7, flw[4]), (6, 6, flw[5]),
        (5, 5, ced[5]), (5, 4, ced[6]), (4, 3, yel[4]), (4, 2, dkw[2]),
        (5, 2, flw[4]), (6, 3, ced[5]), (7, 4, flw[3]), (7, 5, flw[4]),
        (8, 6, flw[2]), (5, 6, ced[6]), (4, 4, flw[5]), (5, 3, yel[5]),
        (6, 5, flw[3]), (8, 7, dkw[3]),
    ]:
        c.px(qx, qy, qc)

    # 2) Peacock Eye Feather Quill (center-left, x=10..15, y=1..9) - emerald, teal & gold eye
    for qx, qy, qc in [
        (13, 9, cre[6]), (13, 8, cre[5]), (13, 7, tea[3]), (12, 6, tea[4]),
        (11, 6, grn[4]), (14, 6, tea[2]), (11, 5, tea[4]), (12, 5, grn[3]),
        (13, 5, tea[4]), (14, 5, grn[2]),
        # Iconic peacock eye-spot (x=11..14, y=1..4)
        (11, 2, grn[4]), (12, 1, tea[5]), (13, 1, grn[4]), (14, 2, tea[3]),
        (11, 3, yel[4]), (12, 2, yel[5]), (13, 2, yel[4]), (14, 3, tea[4]),
        (12, 3, blu[4]), (13, 3, nav[2]), (12, 4, yel[4]), (13, 4, yel[3]),
        (10, 3, tea[4]), (15, 3, grn[3]),
    ]:
        c.px(qx, qy, qc)

    # 3) Crimson-Gold Phoenix Quill (center-right, x=17..22, y=1..9)
    for qx, qy, qc in [
        (19, 9, cre[6]), (19, 8, cre[5]), (19, 7, red[3]), (20, 7, red[2]),
        (18, 6, ora[4]), (19, 6, red[4]), (20, 6, red[3]),
        (19, 5, ora[4]), (20, 5, red[4]), (21, 5, red[2]),
        (19, 4, yel[4]), (20, 4, ora[4]), (21, 4, red[3]),
        (20, 3, yel[5]), (21, 3, ora[4]), (22, 3, red[3]),
        (21, 2, yel[5]), (22, 2, ora[5]), (22, 1, yel[5]),
    ]:
        c.px(qx, qy, qc)

    # 4) Snowy Owl White Spotted Quill (right, x=23..28, y=2..9)
    for qx, qy, qc in [
        (25, 9, cre[5]), (25, 8, whi[5]), (26, 7, whi[6]), (25, 7, cwh[4]),
        (25, 6, whi[6]), (26, 6, cwh[5]), (27, 6, cwh[3]),
        (26, 5, whi[6]), (27, 5, ink[2]), (28, 5, cwh[4]),
        (26, 4, whi[6]), (27, 4, whi[5]), (28, 4, cwh[3]),
        (27, 3, whi[6]), (28, 3, ink[2]), (27, 2, whi[6]), (28, 2, whi[5]),
    ]:
        c.px(qx, qy, qc)

    # Faceted Crystal Glass Inkpots on lower counter shelf (y=14..19)
    inkpots = [
        (4, nav[2], blu[4]),   # Royal blue ink
        (8, red[2], red[4]),   # Crimson ink
        (21, grn[2], grn[4]),  # Emerald ink
        (25, ink[0], ink[2]),  # Raven black-violet ink
    ]
    for ix, dark_c, bright_c in inkpots:
        # Brass/cork stopper
        c.hline(ix + 1, ix + 2, 14, yel[4])
        c.px(ix + 1, 14, yel[5])
        # Glass neck & shoulders
        c.hline(ix, ix + 3, 15, gls[5])
        # Faceted ink body
        c.rect(ix, 16, ix + 3, 19, dark_c)
        c.vline(ix, 16, 18, bright_c)
        c.px(ix + 1, 16, gls[6])  # crisp crystal specular glint
        c.hline(ix, ix + 3, 19, gls[1])

    # Small rolled blotting paper & resting nib pen on blotter mat
    c.hline(13, 17, 17, cre[5])
    c.px(18, 17, yel[4])

    # Oak cabinet front elevation with twin stationery drawers (y=22..29)
    c.rect(3, 22, 28, 28, wod[3])
    for dx0, dx1 in ((4, 14), (17, 27)):
        c.rect(dx0, 22, dx1, 26, wod[2])
        c.hline(dx0, dx1, 22, ced[4])
        c.vline(dx0, 22, 26, wod[4])
        c.hline(dx0, dx1, 26, dkw[2])
        mx = (dx0 + dx1) // 2
        c.px(mx, 24, yel[5])
        c.px(mx + 1, 24, yel[3])  # brass drawer pull
    # Center carved pilaster & bottom molded plinth
    c.vline(15, 22, 27, ced[3])
    c.vline(16, 22, 27, wod[2])
    c.hline(2, 29, 28, dkw[2])
    c.hline(2, 29, 29, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-bk-parch-bin (2x2 = 32x32, Class A)
# Divided wooden bin standing upright with rolled cream parchment sheets and wax sticks.
# ---------------------------------------------------------------------------
def make_parch_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cre = R["cream"]
    kin = R["kinari"]
    strw = R["straw"]
    whi = R["white"]
    red = R["red"]
    nav = R["navy"]
    grn = R["green"]
    yel = R["yellow"]
    stl = R["steel"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 29, 29, 30, asp[0])
    c.hline(6, 28, 31, asp[1])

    # Upright divided wooden bin crate (x=4..27, y=9..29)
    c.rect(4, 9, 27, 29, dkw[1])
    # Open 3/4 divided top crate mouth (x=5..26, y=9..16)
    c.rect(5, 9, 26, 16, dkw[0])
    c.hline(4, 27, 9, ced[4])   # sunlit rear bin rim
    c.vline(4, 9, 16, ced[4])   # sunlit left bin rim
    c.vline(27, 9, 16, wod[2])

    # Upright rolled parchment scrolls rising from rear & left cubbies (y=2..15)
    # (x0, width, y_top, body_ramp, ribbon_col, has_gold_knobs)
    scrolls = [
        (6, 3, 4, cre, red[3], False),
        (10, 3, 2, kin, nav[3], True),
        (14, 3, 5, cre, grn[3], False),
        (18, 3, 3, strw, red[3], False),
        (22, 3, 4, cre, yel[4], False),
        # Second staggered front rank of scrolls
        (7, 3, 7, kin, yel[4], False),
        (11, 3, 6, cre, red[3], False),
        (15, 3, 8, cre, nav[3], False),
    ]
    for sx, sw, sy, sramp, rib, knobs in scrolls:
        max_i = len(sramp) - 1
        # Cylindrical scroll shaft
        c.rect(sx, sy + 1, sx + sw - 1, 15, sramp[max_i - 2])
        c.vline(sx, sy + 1, 15, sramp[max_i])         # sunlit left highlight
        c.vline(sx + sw - 1, sy + 1, 15, sramp[max_i - 3])  # shaded right edge
        # Spiral rolled top end (3/4 ellipse cap with dark inner curl)
        c.hline(sx, sx + sw - 1, sy, sramp[max_i])
        c.px(sx + 1, sy + 1, sramp[1])  # dark spiral center hole
        if knobs:
            c.px(sx + 1, sy - 1, yel[5])
        # Ribbon tie around visible upper body
        if sy + 4 <= 14:
            c.hline(sx, sx + sw - 1, sy + 4, rib)

    # Internal wooden cross-dividers inside bin mouth
    c.hline(5, 26, 12, wod[3])
    c.vline(16, 10, 16, wod[3])
    c.px(16, 12, ced[5])

    # Front-right cubby (x=17..26, y=10..15): upright crimson & gold sealing-wax sticks
    wax_sticks = [
        (18, 10, red[4], red[2]),
        (20, 9, yel[5], yel[3]),
        (22, 10, red[3], red[1]),
        (24, 11, red[4], red[2]),
    ]
    for wx, wy, w_hi, w_sh in wax_sticks:
        c.vline(wx, wy, 15, w_hi)
        c.vline(wx + 1, wy, 15, w_sh)
        c.px(wx, wy, whi[5])  # glossy wax tip highlight

    # Front rim of bin (y=16..17)
    c.hline(4, 27, 16, ced[5])
    c.hline(4, 27, 17, dkw[1])

    # Slatted tongue-and-groove oak front body (x=5..26, y=18..27)
    for vx in range(5, 27):
        mod = (vx - 5) % 4
        col = ced[3] if mod == 0 else (wod[4] if mod in (1, 2) else wod[2])
        c.vline(vx, 18, 27, col)
    c.hline(5, 26, 18, wod[4])
    c.hline(5, 26, 27, wod[2])

    # Wrought-iron corner straps with brass rivets
    for strap_y in (18, 26):
        c.hline(4, 8, strap_y, stl[2])
        c.hline(23, 27, strap_y, stl[2])
        c.px(6, strap_y, yel[4])
        c.px(25, strap_y, yel[4])

    # Cream parchment label plaque nailed to front center (x=9..22, y=20..25)
    c.rect(9, 20, 22, 25, dkw[1])
    c.rect(10, 21, 21, 24, cre[5])
    c.hline(10, 21, 21, cre[6])
    c.hline(11, 17, 22, ink[2])  # calligraphy label line
    c.hline(11, 15, 23, ink[2])
    c.rect(18, 22, 19, 23, red[3])  # red wax emblem dot on plaque

    # Stout corner wooden feet & under-bin gap (y=28..29)
    c.rect(8, 28, 23, 29, asp[0])
    c.rect(4, 27, 7, 29, dkw[2])
    c.vline(5, 27, 29, wod[3])
    c.rect(24, 27, 27, 29, dkw[1])
    c.vline(25, 27, 29, wod[2])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-bk-checkout (3x2 = 48x32, Class A)
# Cluttered oak bookshop counter with brass bell, twine spool, brown wrapping
# paper, and book stack.
# ---------------------------------------------------------------------------
def make_checkout() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    ear = R["earth"]
    yel = R["yellow"]
    cre = R["cream"]
    whi = R["white"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    ora = R["orange"]
    stl = R["steel"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(5, 45, 31, asp[1])

    # Main dark-oak counter box (x=2..45, y=6..29)
    c.rect(2, 6, 45, 29, dkw[1])

    # 3/4 Oak Tabletop Plane (x=3..44, y=6..15 -> 10px visible top depth)
    c.hline(3, 44, 6, wod[3])
    c.rect(3, 7, 44, 14, wod[4])
    c.rect(5, 8, 42, 13, ced[3])  # inlaid warmer oak desk surface
    # Subtle wood-grain streaks on countertop
    for gx, gy in [(12, 9), (13, 9), (21, 12), (22, 12), (38, 9), (41, 11)]:
        c.px(gx, gy, ced[4])
    c.hline(2, 45, 15, ced[5])    # crisp sunlit front bullnose lip
    c.hline(2, 45, 16, dkw[0])    # deep counter overhang shadow

    # 1) Left: Neat 3/4 Stack of 3 Spellbooks (x=4..13, y=3..13)
    # Bottom emerald tome
    c.rect(4, 10, 13, 13, grn[1])
    c.hline(4, 12, 10, grn[3])
    c.hline(5, 12, 11, cre[5])
    c.hline(5, 12, 12, cre[4])
    c.px(4, 11, yel[4])
    # Middle crimson tome (slightly offset)
    c.rect(5, 7, 13, 10, red[1])
    c.hline(5, 12, 7, red[4])
    c.hline(6, 12, 8, cre[6])
    c.hline(6, 12, 9, cre[5])
    c.px(5, 8, yel[4])
    # Top royal-blue grimoire with gold cover clasp
    c.rect(4, 3, 12, 7, blu[1])
    c.rect(4, 3, 11, 5, blu[4])
    c.hline(5, 11, 6, cre[6])
    c.px(7, 4, yel[5])
    c.px(8, 4, yel[4])

    # 2) Center-Left: Open Shopkeeper's Ledger & Quill (x=14..22, y=8..13)
    c.rect(14, 8, 22, 13, red[1])    # leather binding edge
    c.rect(15, 8, 18, 12, cre[6])    # left page
    c.rect(19, 8, 21, 12, cre[5])    # right page
    c.vline(18, 8, 12, cre[2])       # center spine gutter
    c.px(16, 9, ink[2])
    c.px(17, 10, ink[2])
    c.px(20, 9, ink[2])
    c.px(20, 11, ink[2])
    # Small orange feather quill standing in tiny brass pot behind ledger
    c.px(21, 7, yel[4])
    c.px(21, 6, cre[6])
    c.px(22, 5, ora[4])
    c.px(22, 4, ora[5])
    c.px(23, 3, yel[5])

    # 3) Center-Right: Brown Kraft Wrapping Paper Roll & Half-Wrapped Book (x=24..34)
    # Brass roll bracket & cylindrical brown kraft roll (y=5..8)
    c.vline(24, 5, 8, stl[2])
    c.vline(34, 5, 8, stl[2])
    c.px(24, 5, yel[4])
    c.px(34, 5, yel[4])
    c.rect(25, 5, 33, 7, ear[2])
    c.hline(25, 33, 5, ced[5])
    c.hline(25, 33, 6, ear[4])
    # Sheet of brown wrapping paper unrolled onto counter (x=25..33, y=8..13)
    c.rect(25, 8, 33, 13, ear[3])
    c.hline(25, 32, 8, ear[4])
    # Half-wrapped book parcel & steel shears on paper
    c.rect(27, 9, 31, 12, ced[5])
    c.hline(27, 31, 10, cre[6])  # twine across parcel
    c.vline(29, 9, 12, cre[6])
    c.px(32, 12, stl[5])
    c.px(33, 13, stl[3])

    # 4) Twine Spool Cone (x=35..38, y=6..11)
    c.hline(35, 38, 11, wod[2])
    c.rect(35, 7, 38, 10, cre[4])
    c.rect(35, 7, 37, 10, cre[6])
    c.px(36, 8, cre[3])  # cross-wound thread texture
    c.px(37, 9, cre[3])
    c.hline(36, 37, 6, wod[4])  # wooden spool top peg
    c.hline(32, 35, 11, cre[5])  # trailing twine strand to parcel

    # 5) Right: Polished Brass Service Call-Bell & Galleon Coin Dish (x=39..43)
    c.hline(39, 43, 12, dkw[2])      # bell ebony base
    c.rect(39, 9, 43, 11, yel[3])    # brass dome
    c.hline(40, 42, 8, yel[4])
    c.px(40, 9, whi[6])              # bright bell specular glint
    c.px(41, 9, yel[5])
    c.px(41, 7, yel[5])              # top tap plunger button
    # Small coin tray
    c.hline(36, 38, 13, yel[3])
    c.px(37, 13, yel[5])

    # Front Counter Elevation: Carved Victorian Oak Wainscot Panels (y=17..29)
    c.rect(3, 17, 44, 27, wod[3])
    # Four fluted pilasters
    for px0 in (3, 16, 29, 42):
        c.rect(px0, 17, px0 + 2, 27, wod[2])
        c.vline(px0 + 1, 17, 27, ced[3])
        c.px(px0 + 1, 17, yel[4])  # brass corbel stud
    # Three recessed carved oak panels
    for wx0, wx1 in ((6, 15), (19, 28), (32, 41)):
        c.frame(wx0, 18, wx1, 25, dkw[2])
        c.rect(wx0 + 1, 19, wx1 - 1, 24, wod[2])
        c.hline(wx0 + 1, wx1 - 1, 24, ced[3])
        c.vline(wx1 - 1, 19, 24, wod[4])

    # Molded darkwood kick-plinth (y=28..29)
    c.hline(2, 45, 28, dkw[2])
    c.hline(2, 45, 29, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-bk-owl-desk (3x2 = 48x32, Class A)
# Postal service wooden counter with brass parcel scale, wax stamps, and tied
# brown packages.
# ---------------------------------------------------------------------------
def make_owl_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    mid = R["midori"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    cre = R["cream"]
    whi = R["white"]
    ear = R["earth"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(5, 45, 31, asp[1])

    # Main mahogany & postal-green counter body (x=2..45, y=7..29)
    c.rect(2, 7, 45, 29, cha[0])

    # 3/4 Mahogany Countertop Deck (x=3..44, y=7..15 -> 9px visible top depth)
    c.rect(3, 7, 44, 14, cha[4])
    c.hline(3, 44, 7, cha[3])
    c.hline(2, 45, 15, cha[6])   # sunlit mahogany front bullnose
    c.hline(2, 45, 16, dkw[0])   # overhang shadow

    # 1) Rear-Left Ornate Brass Teller Wicket Grille (x=3..14, y=2..9)
    c.vline(4, 2, 9, yel[4])
    c.vline(13, 2, 9, yel[3])
    c.px(4, 1, yel[5])
    c.px(13, 1, yel[5])
    c.hline(4, 13, 2, yel[4])
    c.hline(4, 13, 5, yel[3])
    for gx in (6, 8, 10, 12):
        c.vline(gx, 3, 5, yel[2])
    # Arched pass-through opening under grille with a stamped envelope sliding through
    c.vline(6, 6, 8, yel[2])
    c.vline(11, 6, 8, yel[2])
    c.rect(7, 9, 11, 12, cre[5])
    c.hline(7, 11, 9, cre[6])
    c.px(9, 10, red[3])  # wax seal on accepted letter

    # 2) Twin-Pan Brass Parcel Balance Scale (x=15..25, y=2..13)
    # Cast-brass pedestal & white weight dial
    c.rect(19, 11, 22, 13, yel[2])
    c.hline(19, 21, 11, yel[4])
    c.rect(19, 7, 21, 10, whi[5])  # dial face
    c.px(20, 8, red[3])            # red weight needle
    c.frame(18, 6, 22, 10, yel[3])
    c.px(20, 4, yel[5])
    c.px(20, 5, yel[4])
    # Horizontal brass balance beam (x=15..25, y=5)
    c.hline(15, 25, 5, yel[4])
    # Left weight pan with brass cylindrical weights
    c.vline(16, 6, 8, yel[2])
    c.hline(14, 18, 9, yel[4])
    c.px(15, 8, yel[5])
    c.px(17, 8, yel[3])
    # Right parcel pan weighing a small twine-tied brown package
    c.vline(24, 6, 8, yel[2])
    c.hline(22, 26, 9, yel[4])
    c.rect(23, 6, 26, 8, ced[4])
    c.hline(23, 26, 6, ced[5])
    c.px(24, 7, cre[6])  # twine & tag on weighed parcel

    # 3) Center Postal Stamping Blotter, Wax Stick & Brass Seal Stamp (x=27..34, y=8..14)
    c.rect(27, 9, 34, 13, mapl[1])
    c.rect(28, 10, 33, 12, mapl[2])
    # Upright wooden-handle brass wax stamp
    c.px(28, 7, cha[5])
    c.px(28, 8, cha[3])
    c.px(28, 9, yel[4])
    # Crimson sealing wax stick & stamped envelope
    c.hline(30, 33, 9, red[4])
    c.px(30, 9, red[5])
    c.rect(29, 11, 33, 13, cre[5])
    c.px(31, 12, red[3])

    # 4) Right: Stacked Tied Brown Packages & Owl Feather (x=35..44, y=4..14)
    # Lower wide parcel
    c.rect(35, 8, 43, 13, ear[2])
    c.rect(35, 8, 43, 10, ced[4])
    c.hline(35, 43, 10, cre[5])  # horizontal twine
    c.vline(39, 8, 13, cre[5])   # vertical twine
    c.rect(40, 11, 42, 12, whi[6])  # address label
    c.px(39, 10, red[3])            # red wax knot seal
    # Upper small square parcel perched on top
    c.rect(36, 4, 42, 8, ced[3])
    c.rect(36, 4, 42, 6, ced[5])
    c.vline(39, 4, 8, cre[6])
    c.hline(36, 42, 5, cre[6])
    c.px(39, 5, red[4])
    # Stray white owl delivery feather on far right corner
    c.px(44, 11, whi[6])
    c.px(43, 12, whi[5])

    # Front Elevation: Mahogany Frame with Postal Sage-Green Panels & Gold Emblem (y=17..29)
    c.rect(3, 17, 44, 27, cha[3])
    for px0 in (3, 16, 29, 42):
        c.rect(px0, 17, px0 + 2, 27, cha[2])
        c.vline(px0 + 1, 17, 27, cha[5])
    for wx0, wx1 in ((6, 15), (19, 28), (32, 41)):
        c.frame(wx0, 18, wx1, 26, cha[1])
        c.rect(wx0 + 1, 19, wx1 - 1, 25, mid[2])
        c.hline(wx0 + 1, wx1 - 1, 19, mid[1])
        c.hline(wx0 + 1, wx1 - 1, 25, mid[4])
    # Embossed golden Owl Post winged-horn emblem on center panel (x=21..26, y=20..24)
    c.hline(21, 26, 21, yel[4])
    c.px(21, 20, yel[5])
    c.px(26, 20, yel[4])
    c.rect(23, 21, 24, 23, yel[5])
    c.hline(22, 25, 24, yel[3])

    # Dark plinth base (y=28..29)
    c.hline(2, 45, 28, stl[2])
    c.hline(2, 45, 29, cha[0])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-bk-mail-sort (3x3 = 48x48, Class A)
# Tall wooden pigeonhole mail sorting cabinet stuffed with wax-sealed
# envelopes and parcels.
# ---------------------------------------------------------------------------
def make_mail_sort() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    ear = R["earth"]
    cre = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    red = R["red"]
    blu = R["blue"]
    grn = R["green"]
    yel = R["yellow"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 46, 46, asp[0])
    c.hline(6, 45, 47, asp[1])

    # Tall cabinet main shell (x=3..44, y=4..45)
    c.rect(3, 4, 44, 45, dkw[1])

    # 3/4 Top Cabinet Roof & Overhanging Crown Cornice (y=4..12 -> 9px top depth)
    c.rect(4, 5, 43, 10, wod[4])
    c.hline(4, 43, 5, wod[3])
    c.hline(4, 43, 9, ced[4])
    # Molded overhanging cornice (x=2..45, y=10..12)
    c.hline(2, 45, 10, ced[5])
    c.hline(2, 45, 11, wod[3])
    c.hline(3, 44, 12, dkw[0])

    # Extra overflow parcels & scroll tubes stored atop the cabinet roof (y=1..8)
    # Left: tied kraft parcel box (x=7..16, y=2..8)
    c.rect(7, 2, 16, 8, dkw[1])
    c.rect(8, 2, 15, 4, ced[5])
    c.rect(8, 5, 15, 7, ear[3])
    c.vline(11, 2, 7, cre[5])
    c.hline(8, 15, 3, cre[5])
    c.px(11, 5, red[3])
    # Right: pair of long rolled scroll tubes on roof (x=29..40, y=3..8)
    c.rect(29, 4, 39, 6, cre[5])
    c.hline(29, 39, 4, cre[6])
    c.vline(29, 4, 6, red[3])
    c.vline(39, 4, 6, red[2])
    c.rect(31, 6, 41, 8, kin[4])
    c.vline(31, 6, 8, blu[3])

    # 5x3 Grid of Pigeonhole Sorting Cubbies (x=5..43, y=13..32)
    col_xs = [(5, 11), (13, 19), (21, 27), (29, 35), (37, 43)]
    row_ys = [(14, 18), (21, 25), (28, 32)]

    # Wooden frame rails, vertical dividers, and brass/cream region label plates
    c.rect(4, 13, 43, 33, wod[3])
    for shelf_y in (13, 19, 26):
        c.hline(4, 43, shelf_y, ced[4])
        if shelf_y > 13:
            c.hline(4, 43, shelf_y + 1, wod[2])
    for cx0, cx1 in col_xs:
        # Brass region label plate centered above each cubby
        mx = (cx0 + cx1) // 2
        c.hline(mx - 1, mx + 1, 13, yel[4])
        c.hline(mx - 1, mx + 1, 20, cre[5])
        c.hline(mx - 1, mx + 1, 27, yel[4])

    # Varied mail items stuffed into all 15 dark-recessed cubbies
    cubby_kinds = [
        # Row 0
        ("env_stack", red[3]), ("scrolls", blu[3]), ("howler", yel[5]), ("parcel", red[3]), ("env_slant", grn[3]),
        # Row 1
        ("parcel", red[4]), ("env_stack", blu[3]), ("env_slant", red[3]), ("scrolls", red[3]), ("env_stack", yel[4]),
        # Row 2
        ("env_slant", red[3]), ("parcel", grn[3]), ("env_stack", red[3]), ("env_slant", blu[3]), ("parcel", red[3]),
    ]
    idx = 0
    for ry0, ry1 in row_ys:
        for cx0, cx1 in col_xs:
            c.rect(cx0, ry0, cx1, ry1, ink[0])  # deep dark cubby interior
            kind, seal = cubby_kinds[idx]
            idx += 1
            if kind == "env_stack":
                # Stacked horizontal cream & kinari letters with wax seal peeking out
                c.hline(cx0 + 1, cx1 - 1, ry1, cre[5])
                c.hline(cx0 + 1, cx1 - 1, ry1 - 1, kin[4])
                c.rect(cx0 + 1, ry1 - 3, cx1 - 2, ry1 - 2, cre[6])
                c.px(cx0 + 3, ry1 - 2, seal)
            elif kind == "env_slant":
                # Upright & angled envelopes fanned in cubby
                c.rect(cx0 + 1, ry0 + 1, cx0 + 3, ry1, cre[5])
                c.vline(cx0 + 1, ry0 + 1, ry1, cre[6])
                c.rect(cx0 + 4, ry0 + 2, cx1 - 1, ry1, kin[4])
                c.px(cx0 + 2, ry0 + 3, seal)
                c.px(cx0 + 5, ry0 + 3, red[3])
            elif kind == "howler":
                # Iconic crimson Howler envelope tied with gold ribbon!
                c.rect(cx0 + 1, ry0 + 1, cx1 - 1, ry1, red[3])
                c.hline(cx0 + 1, cx1 - 1, ry0 + 1, red[5])
                c.px(cx0 + 3, ry0 + 2, yel[5])
                c.hline(cx0 + 2, cx1 - 2, ry1 - 1, whi[6])  # teeth-like white flap edge
            elif kind == "scrolls":
                # Three rolled parchment scroll ends poking forward
                for sx in (cx0 + 1, cx0 + 3, cx0 + 5):
                    c.rect(sx, ry0 + 2, sx + 1, ry1, cre[5])
                    c.px(sx, ry0 + 2, cre[6])
                    c.px(sx + 1, ry0 + 3, ink[2])  # spiral core
                c.px(cx0 + 2, ry1, seal)
            elif kind == "parcel":
                # Snug brown-paper mini parcel tied with white twine
                c.rect(cx0 + 1, ry0 + 1, cx1 - 1, ry1, ced[3])
                c.hline(cx0 + 1, cx1 - 1, ry0 + 1, ced[5])
                c.vline(cx0 + 3, ry0 + 1, ry1, cre[6])
                c.hline(cx0 + 1, cx1 - 1, ry0 + 3, cre[5])
                c.px(cx0 + 3, ry0 + 3, seal)

    # Protruding 3/4 Waist Sorting Ledge (x=2..45, y=33..36)
    c.rect(2, 33, 45, 36, dkw[1])
    c.rect(3, 33, 44, 35, ced[4])
    c.hline(2, 45, 35, ced[6])  # bright front lip of sorting shelf
    # Loose letter stack & brass date stamp resting on sorting ledge
    c.rect(9, 33, 14, 34, whi[6])
    c.px(11, 33, red[3])
    c.px(33, 32, wod[4])
    c.px(33, 33, yel[4])

    # Lower Base Cabinet with 3 Wide Mailbag Drawers (x=3..44, y=37..45)
    c.rect(4, 37, 43, 43, wod[3])
    for dx0, dx1 in ((5, 16), (18, 29), (31, 42)):
        c.frame(dx0, 38, dx1, 42, dkw[2])
        c.rect(dx0 + 1, 39, dx1 - 1, 41, wod[2])
        c.hline(dx0 + 1, dx1 - 1, 38, ced[4])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 40, yel[4])
        c.px(mx, 40, yel[5])

    # Sturdy base feet & shadow gap (y=44..45)
    c.rect(9, 44, 38, 45, asp[0])
    c.rect(3, 43, 8, 45, dkw[1])
    c.hline(4, 7, 43, wod[3])
    c.rect(39, 43, 44, 45, dkw[1])
    c.hline(40, 43, 43, wod[2])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-bk-parcel-pl (2x2 = 32x32, Class A)
# Stacked brown-paper parcels tied with twine, address tags, and red wax seals.
# ---------------------------------------------------------------------------
def make_parcel_pl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    ear = R["earth"]
    tea = R["teal"]
    cre = R["cream"]
    kin = R["kinari"]
    strw = R["straw"]
    whi = R["white"]
    red = R["red"]
    yel = R["yellow"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 30, 30, asp[0])
    c.hline(5, 29, 31, asp[1])

    # Low wooden dispatch pallet / slatted skid (x=3..28, y=25..29)
    c.rect(3, 25, 28, 28, dkw[1])
    for sx0, sx1 in ((4, 9), (11, 15), (17, 21), (23, 27)):
        c.rect(sx0, 25, sx1, 27, wod[3])
        c.hline(sx0, sx1, 25, ced[4])
    for fx in (4, 15, 25):
        c.rect(fx, 28, fx + 2, 29, dkw[2])

    # 1) Large Bottom-Left Brown Kraft Parcel (x=4..17, y=13..25)
    c.rect(4, 13, 17, 25, cha[1])
    # 3/4 Top plane (y=14..18)
    c.rect(5, 14, 16, 18, ced[5])
    c.hline(5, 16, 18, ced[6])
    # Front elevation (y=19..24)
    c.rect(5, 19, 16, 24, ced[3])
    c.vline(5, 19, 24, ced[4])
    c.vline(16, 19, 24, ear[1])
    # Cross-tied pale hemp twine
    c.vline(10, 14, 24, cre[6])
    c.hline(5, 16, 16, cre[6])
    c.hline(5, 16, 21, strw[4])
    # White shipping tag & crimson wax seal
    c.rect(12, 15, 15, 17, whi[6])
    c.px(13, 16, ink[2])
    c.px(14, 16, ink[2])
    c.rect(10, 19, 11, 20, red[3])
    c.px(10, 19, red[4])

    # 2) Bottom-Right Waxed Teal-Cloth & Leather-Strapped Parcel (x=17..28, y=15..25)
    c.rect(17, 15, 28, 25, tea[0])
    # 3/4 Top plane (y=16..19)
    c.rect(18, 16, 27, 19, tea[3])
    c.hline(18, 27, 16, tea[4])
    # Front elevation (y=20..24)
    c.rect(18, 20, 27, 24, tea[2])
    c.vline(27, 20, 24, tea[1])
    # Golden twine & cream address tag + wax seal
    c.vline(22, 16, 24, yel[4])
    c.hline(18, 27, 18, yel[5])
    c.px(22, 18, red[4])
    c.rect(23, 21, 26, 23, cre[5])
    c.px(24, 22, ink[2])

    # 3) Rolled Cylindrical Map/Scroll Parcel Tube resting on right shoulder (x=19..29, y=10..15)
    c.rect(19, 10, 28, 14, cha[1])
    c.hline(20, 27, 11, ear[5])
    c.hline(20, 27, 12, ear[3])
    c.hline(20, 27, 13, ear[1])
    c.vline(28, 11, 13, red[3])  # crimson tube end-cap
    c.px(28, 11, red[4])
    c.vline(24, 10, 14, cre[5])  # twine tie

    # 4) Upper Offset Stacked Parchment-Wrapped Parcel (x=7..20, y=4..14)
    c.rect(7, 4, 20, 14, cha[1])
    # 3/4 Top plane (y=5..9)
    c.rect(8, 5, 19, 9, kin[4])
    c.hline(8, 19, 5, kin[5])
    c.hline(8, 19, 9, cre[6])
    # Front face (y=10..13)
    c.rect(8, 10, 19, 13, kin[2])
    c.vline(8, 10, 13, kin[3])
    # Cross twine, fluttering tag & twin crimson wax seals
    c.vline(13, 5, 13, strw[5])
    c.hline(8, 19, 7, cre[6])
    c.px(12, 6, strw[4])
    c.px(14, 8, strw[4])  # bow loops
    c.rect(15, 6, 18, 8, whi[6])
    c.px(16, 7, red[3])
    c.px(13, 7, red[4])
    c.px(13, 11, red[3])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-bk-owl-post (2x3 = 32x48, Class A)
# Ornate crimson cast-iron postal pillar box topped with a small wooden owl
# perch roof.
# ---------------------------------------------------------------------------
def make_owl_post() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    red = R["red"]
    mapl = R["maple"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    cre = R["cream"]
    whi = R["white"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(7, 44, 28, 46, asp[0])
    c.hline(8, 27, 47, asp[1])

    # Heavy stepped octagonal dark cast-iron plinth base (x=6..25, y=39..45)
    c.rect(6, 40, 25, 45, kur[0])
    c.hline(7, 24, 39, stl[3])  # 3/4 top bevel of plinth collar
    for bx in range(7, 25):
        if bx <= 9:
            col = kur[3]
        elif bx <= 13:
            col = stl[3]
        elif bx <= 18:
            col = kur[2]
        elif bx <= 21:
            col = kur[1]
        else:
            col = kur[0]
        c.vline(bx, 40, 44, col)
    c.hline(6, 25, 45, kur[0])

    # Cylindrical Crimson Cast-Iron Pillar Body (x=8..23, y=14..39)
    # Smooth horizontal cylindrical shading across x=8..23
    cyl_cols = [
        mapl[1],  # x=8  soft dark crimson-plum left contour
        red[2],   # x=9
        red[3],   # x=10
        red[5],   # x=11 sunlit cylindrical specular strip
        red[4],   # x=12
        red[4],   # x=13
        red[3],   # x=14
        red[3],   # x=15
        red[3],   # x=16
        red[2],   # x=17
        red[2],   # x=18
        red[1],   # x=19
        red[1],   # x=20
        mapl[1],  # x=21
        mapl[0],  # x=22
        red[0],   # x=23 right deep shadow contour
    ]
    for i, col in enumerate(cyl_cols):
        c.vline(8 + i, 14, 39, col)

    # Curved 3/4 cast-iron molding rings (bowed 1px down in middle x=10..21)
    for ry in (15, 23, 38):
        c.hline(8, 9, ry, red[4])
        c.hline(22, 23, ry, red[1])
        c.hline(10, 21, ry + 1, red[4])
        c.hline(11, 14, ry + 1, red[5])
        c.hline(10, 21, ry + 2, mapl[1])

    # Recessed Mail-Drop Slot with Overhanging Brass Hood (x=10..21, y=18..21)
    c.hline(10, 21, 18, yel[4])
    c.hline(11, 15, 18, yel[5])
    c.rect(11, 19, 20, 21, ink[0])
    c.hline(11, 20, 21, red[4])  # lower slot lip catching top-left sun
    # Corner of a cream letter slipping into the slot
    c.hline(13, 17, 20, cre[6])
    c.px(15, 20, red[4])

    # Brass-Framed Cream Collection-Times Card (x=12..19, y=26..30)
    c.frame(12, 26, 19, 30, yel[3])
    c.px(12, 26, yel[5])
    c.rect(13, 27, 18, 29, cre[6])
    c.hline(14, 17, 27, ink[2])
    c.hline(14, 16, 29, ink[2])

    # Collection Door Seam & Raised Golden Owl Cipher Relief (y=31..37)
    c.vline(10, 26, 37, mapl[1])
    c.vline(21, 26, 37, mapl[0])
    c.px(20, 32, yel[4])  # brass keyhole escutcheon
    # Golden owl-wings royal postal emblem (x=13..18, y=32..36)
    c.px(13, 33, yel[5])
    c.px(14, 34, yel[4])
    c.px(18, 33, yel[4])
    c.px(17, 34, yel[3])
    c.rect(15, 32, 16, 35, yel[5])
    c.hline(14, 17, 36, yel[3])

    # Horizontal Wooden Owl Perch Crossbar & Wrought-Iron Scroll Brackets (y=12..16)
    c.hline(3, 28, 12, ced[5])
    c.hline(3, 28, 13, wod[3])
    c.hline(4, 27, 14, dkw[1])
    # Brass perch end-caps
    c.rect(2, 12, 3, 13, yel[4])
    c.px(2, 12, yel[5])
    c.rect(28, 12, 29, 13, yel[3])
    # Iron scroll brackets bracing perch to pillar
    c.px(6, 14, kur[3])
    c.px(7, 15, kur[3])
    c.px(25, 14, kur[1])
    c.px(24, 15, kur[1])
    # Tiny white owl feather resting on left perch arm
    c.px(5, 11, whi[6])
    c.px(6, 12, whi[5])

    # Small Steep 3/4 Shingled Wooden Owl-Shelter Rooflet (x=5..26, y=4..12)
    roof_rows = [
        (13, 18, 4),
        (11, 20, 5),
        (10, 21, 6),
        (8, 23, 7),
        (7, 24, 8),
        (6, 25, 9),
        (5, 26, 10),
        (4, 27, 11),
    ]
    for rx0, rx1, ry in roof_rows:
        mid_x = 16
        for rx in range(rx0, rx1 + 1):
            if rx == rx0 or rx == rx1:
                col = dkw[1]
            elif rx < mid_x - 2:
                col = ced[4] if (rx + ry) % 2 == 0 else wod[5]
            elif rx <= mid_x + 1:
                col = wod[4] if ry % 2 == 0 else wod[3]
            else:
                col = dkw[3] if (rx + ry) % 2 == 0 else dkw[2]
            c.px(rx, ry, col)
    c.hline(4, 27, 11, ced[4])  # sunlit eave trim

    # Arched dark owl-cubby opening under roof gable with glowing amber owl eyes!
    c.rect(13, 8, 18, 11, ink[0])
    c.hline(14, 17, 7, ink[0])
    c.hline(13, 18, 7, ced[4])
    c.px(14, 9, yel[5])
    c.px(17, 9, yel[5])  # tiny perched post-owl eyes peeking out!

    # Polished brass roof finial spire (x=15..16, y=1..3)
    c.vline(15, 1, 3, yel[5])
    c.vline(16, 2, 3, yel[3])
    c.px(14, 3, yel[4])
    c.px(17, 3, yel[2])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-bk-press-mch (3x2 = 48x32, Class A)
# Vintage cast-iron printing press stacked with freshly printed magical
# broadsheet newspapers.
# ---------------------------------------------------------------------------
def make_press_mch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    red = R["red"]
    cre = R["cream"]
    whi = R["white"]
    con = R["concrete"]
    cha = R["cha"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 46, 30, asp[0])
    c.hline(6, 45, 31, asp[1])

    # Heavy dark-oak floor skid beam under press (x=6..30, y=27..29)
    c.rect(6, 27, 30, 29, dkw[1])
    c.hline(7, 29, 27, wod[3])

    # Cast-iron Victorian arched legs & cross-brace (x=7..29, y=19..28)
    for lx0 in (8, 25):
        c.rect(lx0, 19, lx0 + 3, 28, kur[1])
        c.vline(lx0, 19, 27, stl[3])
        c.vline(lx0 + 1, 19, 27, kur[3])
        c.px(lx0 + 1, 27, yel[4])  # brass floor-anchor bolt
    # Decorative arched iron stretcher between legs
    c.hline(12, 24, 22, kur[2])
    c.hline(13, 23, 21, stl[3])
    c.px(12, 23, kur[1])
    c.px(24, 23, kur[1])

    # 3/4 Flatbed Cast-Iron Type Bed & Roller Carriage (x=6..30, y=12..19 -> 8px top plane)
    c.rect(6, 12, 30, 19, kur[1])
    c.rect(7, 13, 29, 17, stl[2])
    c.hline(6, 30, 12, stl[4])   # sunlit rear rail
    c.vline(6, 12, 18, stl[4])   # sunlit left rail
    # Recessed inked movable-type chase & fresh sheet on platen
    c.rect(9, 13, 27, 16, ink[0])
    c.rect(10, 14, 15, 16, ibu[3])  # lead movable type blocks
    c.px(11, 14, ibu[5])
    c.px(13, 15, ibu[4])
    # Freshly printed newspaper page lying on press bed
    c.rect(16, 13, 26, 16, cre[6])
    c.hline(17, 25, 14, ink[1])
    c.hline(17, 23, 15, con[2])
    # Front ink distribution roller & steel carriage lip (y=18..19)
    c.hline(7, 29, 18, stl[5])
    c.hline(9, 27, 19, ink[1])
    c.px(8, 18, yel[4])
    c.px(28, 18, yel[4])  # brass roller bearings

    # Spoked Cast-Iron Handwheel / Flywheel on Left (cx=5, cy=16, rx=3, ry=5)
    c.ellipse(5, 16, 3.2, 5.2, kur[1])
    c.ellipse(5, 16, 2.2, 4.0, stl[3])
    c.ellipse(5, 16, 1.3, 2.6, asp[0])
    c.px(4, 12, stl[5])
    c.px(3, 13, stl[5])
    c.hline(3, 7, 16, stl[3])
    c.vline(5, 12, 20, stl[3])
    c.px(5, 16, yel[4])           # brass wheel hub
    c.hline(1, 3, 16, wod[4])     # wooden crank handle
    c.px(1, 15, yel[4])

    # Cast-Iron Upper Arch Yoke Frame, Brass Acme Screw & Pull Lever (y=2..14)
    # Left & right vertical cast-iron columns
    for ux in (10, 25):
        c.rect(ux, 4, ux + 2, 14, kur[1])
        c.vline(ux, 4, 13, stl[4])
        c.vline(ux + 1, 4, 13, kur[3])
    # Ornate arched upper crosshead beam (x=9..28, y=3..6)
    c.rect(9, 4, 28, 6, kur[2])
    c.hline(10, 27, 3, stl[4])
    c.hline(12, 25, 2, stl[5])
    c.hline(15, 21, 4, yel[4])    # brass maker's nameplate on arch
    # Central threaded brass pressure screw & iron platen plate
    for sy in range(1, 11):
        c.px(18, sy, yel[5] if sy % 2 == 0 else yel[3])
        c.px(19, sy, yel[3] if sy % 2 == 0 else yel[2])
    c.rect(14, 10, 23, 12, kur[2])
    c.hline(14, 23, 10, stl[4])   # heavy iron upper platen

    # Horizontal pull-bar lever with crimson counterweight ball (x=19..32, y=6..8)
    c.hline(19, 30, 7, stl[4])
    c.hline(19, 30, 8, kur[2])
    c.rect(30, 5, 32, 8, red[2])  # crimson counterweight globe
    c.rect(30, 5, 31, 7, red[4])
    c.px(30, 5, red[5])

    # Right Outfeed Wooden Table & Stacked Magical Broadsheet Newspapers (x=31..45)
    # Oak outfeed table (y=14..29)
    c.rect(31, 14, 45, 18, dkw[1])
    c.rect(32, 15, 44, 17, wod[4])
    c.hline(31, 45, 17, ced[4])
    # Table legs & lower ink-supply shelf
    c.rect(32, 18, 33, 29, dkw[2])
    c.vline(32, 19, 28, wod[3])
    c.rect(43, 18, 44, 29, dkw[1])
    c.vline(43, 19, 28, wod[2])
    c.hline(33, 43, 24, wod[3])
    c.hline(33, 43, 25, dkw[1])
    # Small red printer's ink tin on lower shelf
    c.rect(36, 21, 39, 24, red[2])
    c.vline(36, 21, 23, red[4])
    c.hline(36, 39, 21, stl[4])

    # Tall 3/4 Stack of Freshly Printed Magical Broadsheet Newspapers (x=33..44, y=8..16)
    c.rect(33, 8, 44, 16, cre[2])
    # Layered front/right newspaper edge striations
    for ny in range(13, 17):
        c.hline(34, 43, ny, whi[5] if ny % 2 == 1 else cre[4])
    # Crisp 3/4 top broadsheet page (x=33..43, y=8..13)
    c.rect(33, 8, 43, 12, cre[6])
    c.hline(33, 43, 8, whi[6])
    # Bold dark masthead banner ("DAILY PROPHET" style)
    c.hline(34, 42, 9, ink[1])
    # Miniature framed wizard photo box on left + text column rules on right
    c.rect(34, 10, 37, 12, cha[2])
    c.px(35, 11, cre[5])
    c.px(36, 11, cha[4])
    c.hline(39, 42, 10, con[2])
    c.hline(39, 41, 11, con[3])
    c.hline(39, 42, 12, con[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-bk-book-cart", 3, 2, "Class A", make_book_cart),
    ("wz-w02-bk-cage-book", 2, 2, "Class A", make_cage_book),
    ("wz-w02-bk-quill-std", 2, 2, "Class A", make_quill_std),
    ("wz-w02-bk-parch-bin", 2, 2, "Class A", make_parch_bin),
    ("wz-w02-bk-checkout", 3, 2, "Class A", make_checkout),
    ("wz-w02-bk-owl-desk", 3, 2, "Class A", make_owl_desk),
    ("wz-w02-bk-mail-sort", 3, 3, "Class A", make_mail_sort),
    ("wz-w02-bk-parcel-pl", 2, 2, "Class A", make_parcel_pl),
    ("wz-w02-bk-owl-post", 2, 3, "Class A", make_owl_post),
    ("wz-w02-bk-press-mch", 3, 2, "Class A", make_press_mch),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W02 Diagon & Hogsmeade Shops - Batch w02_b04 Bookshop, Quills, Parchment & Owl Post (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
