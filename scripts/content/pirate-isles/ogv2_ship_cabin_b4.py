#!/usr/bin/env python3
"""OGv2 Pirate Isles Round 13->14 Batch A (Ship Cabin & Deck Polish Props b4).

Pure 1-Pass Carbon Medium procedural pixel-art generator locked strictly to
`harness/object-gen-v2/palettes/pirate-isles.json` (pv=0, av=0, black=0):
  1. pi-cabin-candelabra.png   (16x32, 1x2t) - 3-branch standing brass candelabra w/ tallow candles & amber flames
  2. pi-cabin-door-arch.png    (32x32, 2x2t) - Carved dark-teak ship doorway archway (x=8..23, y=14..31 transparent) w/ twin brass bulkhead lanterns
  3. pi-cabin-pistol-table.png (32x32, 2x2t) - 3/4 dark-oak captain's side table w/ flintlock pistol, rolled sea chart & lit brass candlestick
  4. pi-deck-notice-board.png  (32x32, 2x2t) - Weathered teak deck rules & articles noticeboard w/ iron straps, dagger-pinned scroll, wax seal & top-beam brass hook lantern

Also renders `tiledata/pirate-isles/ship-deck-ogv2/sheet_b4_4x.png` for visual QA.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
OUT_DIR = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "sheet_b4_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], thick: int = 1
    ) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.p(x0, y0, c)
            else:
                r = thick // 2
                self.rect(x0 - r, y0 - r, x0 + (thick - 1 - r), y0 + (thick - 1 - r), c)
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
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)


# ==============================================================================
# 1. pi-cabin-candelabra.png (16x32 = 1x2 tiles)
# ==============================================================================
def build_cabin_candelabra() -> Canvas:
    """Ornate pirate captain's 3-branch standing brass candelabra (16x32).

    - Stepped 3/4 dark-bronze tripod/pedestal foot resting on cabin floor
    - Turned brass baluster column w/ specular knops
    - Sweeping S-scroll twin side arms + elevated central finial cup
    - Three ivory tallow candles w/ wax drips & warm glowing amber flames
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    ch = R["cha"]
    sw = R["straw"]

    # 1. Opaque bottom-right floor contact shadow (3/4 ground anchor)
    cv.ellipse(8.2, 28.6, 5.4, 2.1, dw[0])
    cv.hline(5, 13, 30, dw[0])
    cv.p(14, 29, dw[0])

    # 2. Dark bronze stepped 3/4 circular pedestal & scrolled tripod feet (y=24..29)
    # Outer dark bronze rim
    cv.ellipse(7.5, 27.5, 5.2, 2.2, yl[0])
    # Top 3/4 sunlit bronze bell-foot surface
    cv.ellipse(7.5, 27.0, 4.4, 1.7, yl[1])
    cv.ellipse(7.2, 26.6, 3.4, 1.2, og[2])
    # Sunlit top-left bronze bevel & claw-foot highlights
    cv.hline(4, 7, 26, yl[3])
    cv.hline(5, 8, 25, og[3])
    cv.p(5, 26, yl[4])
    # Three ornate bronze scroll feet tips (left, front-center, right)
    cv.p(2, 28, yl[0])
    cv.p(3, 27, yl[3])
    cv.p(3, 28, yl[1])
    cv.p(7, 29, yl[2])
    cv.p(8, 29, yl[1])
    cv.p(12, 27, og[2])
    cv.p(12, 28, yl[0])
    cv.p(13, 28, dw[0])
    # Pedestal collar ring (y=24..25)
    cv.rect(6, 24, 9, 25, yl[1])
    cv.p(6, 24, yl[4])
    cv.p(7, 24, og[4])
    cv.p(8, 24, og[2])
    cv.p(7, 25, yl[3])

    # 3. Turned brass baluster stem (x=6..9, y=12..23)
    for y in range(12, 24):
        cv.p(7, y, og[4] if y % 2 == 0 else yl[4])
        cv.p(8, y, og[2] if y % 2 == 0 else yl[1])
    # Stem outline / shadow on right & left
    for y in (13, 14, 17, 18, 21, 22):
        cv.p(6, y, yl[1])
        cv.p(9, y, yl[0])
    # Lower turned spherical brass knop (y=20)
    cv.hline(6, 9, 20, og[2])
    cv.p(6, 20, yl[4])
    cv.p(7, 20, yl[5])
    cv.p(9, 20, yl[0])
    # Upper central junction knop (y=15..16)
    cv.rect(6, 15, 9, 16, og[3])
    cv.p(6, 15, yl[4])
    cv.p(7, 15, yl[5])
    cv.p(9, 15, yl[1])
    cv.p(6, 16, og[4])
    cv.p(9, 16, yl[0])

    # 4. Ornate S-scroll brass side arms (y=12..17)
    # Left branch: sweeps from (5,15) down to (3,17) and up to (2,13)
    left_arm = [
        (5, 15, og[4]), (5, 16, yl[2]),
        (4, 16, yl[4]), (4, 17, yl[1]),
        (3, 16, og[4]), (3, 17, yl[0]),
        (2, 15, yl[4]), (2, 16, og[2]),
        (2, 14, og[4]), (3, 14, yl[2]),
        # Inner decorative filigree curl under arm
        (5, 17, og[2]), (4, 15, yl[3]),
    ]
    for ax, ay, ac in left_arm:
        cv.p(ax, ay, ac)

    # Right branch: sweeps from (10,15) down to (12,17) and up to (13,13)
    right_arm = [
        (10, 15, og[3]), (10, 16, yl[1]),
        (11, 16, og[3]), (11, 17, yl[0]),
        (12, 16, og[3]), (12, 17, dw[0]),
        (13, 15, og[3]), (13, 16, yl[1]),
        (13, 14, og[2]), (12, 14, yl[1]),
        # Inner filigree curl
        (10, 17, yl[1]), (11, 15, og[2]),
    ]
    for ax, ay, ac in right_arm:
        cv.p(ax, ay, ac)

    # 5. Three 3/4 brass bobeche drip-pans (saucers)
    # Left saucer (x=1..5, y=12..13)
    cv.hline(1, 5, 12, og[4])
    cv.p(1, 12, yl[4])
    cv.p(2, 12, yl[5])
    cv.p(5, 12, og[2])
    cv.hline(2, 4, 13, og[2])
    cv.p(4, 13, yl[0])

    # Right saucer (x=10..14, y=12..13)
    cv.hline(10, 14, 12, og[3])
    cv.p(10, 12, yl[4])
    cv.p(11, 12, og[4])
    cv.p(14, 12, yl[1])
    cv.hline(11, 13, 13, yl[1])
    cv.p(13, 13, yl[0])

    # Center elevated saucer (x=5..10, y=10..11)
    cv.hline(5, 10, 10, og[4])
    cv.p(5, 10, yl[4])
    cv.p(6, 10, yl[5])
    cv.p(7, 10, yl[5])
    cv.p(10, 10, og[2])
    cv.hline(6, 9, 11, og[2])
    cv.p(6, 11, og[4])
    cv.p(9, 11, yl[0])

    # 6. Three ivory tallow candles w/ soft wax drips
    # Left candle (x=2..4, y=7..11)
    for y in range(7, 12):
        cv.p(2, y, cr[6] if y <= 8 else cr[5])
        cv.p(3, y, cr[5] if y == 7 else cr[4])
        cv.p(4, y, cr[3] if y < 11 else sw[2])
    cv.p(2, 12, cr[5])  # tallow drip over rim
    cv.p(3, 6, dw[2])   # charred wick

    # Center candle (x=6..9 -> core x=7..8, y=5..9)
    for y in range(5, 10):
        cv.p(7, y, cr[6] if y <= 7 else cr[5])
        cv.p(8, y, cr[4] if y <= 7 else cr[3])
    cv.p(6, 8, cr[5])   # thick melted tallow shoulder
    cv.p(6, 9, cr[4])
    cv.p(9, 9, sw[3])
    cv.p(7, 10, cr[5])  # wax drip onto center saucer
    cv.p(7, 4, dw[2])   # wick

    # Right candle (x=11..13, y=7..11)
    for y in range(7, 12):
        cv.p(11, y, cr[5])
        cv.p(12, y, cr[4])
        cv.p(13, y, cr[3] if y <= 9 else sw[2])
    cv.p(13, 12, cr[4])  # tallow drip
    cv.p(12, 6, dw[2])   # wick

    # 7. Three warm glowing amber flames (orange / yellow / cream)
    # Center flame (y=0..4, x=6..9)
    cv.p(7, 0, og[3])
    cv.p(7, 1, og[4])
    cv.p(8, 1, og[3])
    cv.p(6, 2, og[4])
    cv.p(7, 2, yl[5])
    cv.p(8, 2, og[5])
    cv.p(6, 3, og[5])
    cv.p(7, 3, cr[6])
    cv.p(8, 3, yl[5])
    cv.p(9, 3, og[3])
    cv.p(6, 4, og[3])
    cv.p(8, 4, og[4])

    # Left flame (y=2..6, x=1..4)
    cv.p(3, 2, og[3])
    cv.p(2, 3, og[3])
    cv.p(3, 3, og[4])
    cv.p(2, 4, og[5])
    cv.p(3, 4, yl[5])
    cv.p(4, 4, og[4])
    cv.p(2, 5, og[4])
    cv.p(3, 5, cr[6])
    cv.p(4, 5, og[5])
    cv.p(2, 6, og[3])

    # Right flame (y=2..6, x=11..14)
    cv.p(12, 2, og[3])
    cv.p(12, 3, og[4])
    cv.p(13, 3, og[3])
    cv.p(11, 4, og[4])
    cv.p(12, 4, yl[5])
    cv.p(13, 4, og[5])
    cv.p(11, 5, og[5])
    cv.p(12, 5, cr[6])
    cv.p(13, 5, og[4])
    cv.p(13, 6, og[3])

    # Warm bronze bounce highlight on center stem below candles
    cv.p(7, 12, yl[5])
    cv.p(8, 12, ch[6])

    return cv


# ==============================================================================
# 2. pi-cabin-door-arch.png (32x32 = 2x2 tiles)
# ==============================================================================
def build_cabin_door_arch() -> Canvas:
    """Carved dark-teak ship interior timber doorway archway frame (32x32).

    - Thick 3/4 top timber header beam & cornice overhang (y=0..6)
    - Arched oak lintel w/ carved ship knees, iron corner brackets & brass helm keystone (y=7..13)
    - Carved dark-teak side jambs (x=0..7 and x=24..31) w/ stepped plinth bases
    - 100% transparent walkable central doorway opening: x=8..23, y=14..31 == CLEAR
    - Twin warm glowing brass bulkhead lanterns mounted on both jambs
    """
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    ch = R["cha"]

    # 1. 3/4 Top horizontal ship bulkhead timber crown & deck-beam plane (y=1..6)
    # Raised central keystone cap at y=0 (breaks outer rectangle cleanly)
    cv.hline(11, 20, 0, dw[1])
    cv.hline(12, 19, 1, cd[3])

    # Main 3/4 horizontal top surface of the heavy oak header beam (x=0..31, y=1..5)
    cv.hline(1, 30, 1, dw[1])
    for y in range(2, 6):
        for x in range(1, 31):
            if y == 2:
                c = cd[3] if x < 22 else wd[4]
            elif y == 5:
                c = cd[4] if x < 20 else wd[5]  # sunlit front-top chamfer
            else:
                c = fw[2] if (x + y) % 5 == 0 else (wd[4] if y == 3 else fw[3])
            cv.p(x, y, c)
    # Side outline & overhang corners of top crown beam (x=0 and x=31, y=2..6)
    cv.vline(0, 2, 6, dw[1])
    cv.vline(31, 2, 6, dw[0])
    # Horizontal timber plank seam & iron deck-bolts on top plane
    cv.hline(2, 29, 3, wd[3])
    for bx in (4, 10, 21, 27):
        cv.p(bx, 3, st[2])
        cv.p(bx, 4, st[4])

    # Front cornice molding lip (y=6, x=0..31) & deep under-cornice shadow (y=7)
    cv.hline(1, 30, 6, wd[3])
    cv.hline(2, 18, 6, fw[3])
    cv.hline(1, 30, 7, dw[0])

    # 2. Carved Arched Header Beam & Curved Ship Knees (y=7..13)
    # Fill solid header body first across y=7..13, then carve the graceful arch soffit
    for y in range(8, 14):
        for x in range(1, 31):
            cv.p(x, y, dw[2] if (x + y) % 4 != 0 else wd[2])
    cv.vline(1, 7, 13, wd[3])   # sunlit outer-left edge
    cv.vline(30, 7, 13, dw[0])  # shaded outer-right edge

    # Recessed carved teak header panel (x=8..23, y=8..9)
    cv.rect(8, 8, 23, 9, dw[1])
    cv.hline(8, 23, 8, dw[0])
    cv.hline(9, 22, 9, wd[2])

    # Forged iron L-straps reinforcing upper beam corners
    for x0, x1 in ((2, 6), (25, 29)):
        cv.hline(x0, x1, 8, st[2])
        cv.hline(x0, x1, 9, st[1])
        cv.vline(x0 if x0 == 2 else x1, 8, 11, st[2])
        cv.p(x0 + 1, 8, st[5])
        cv.p(x1 - 1, 8, st[4])
        cv.p(x0 if x0 == 2 else x1, 11, st[4])

    # Ornate brass nautical keystone crest (x=13..18, y=6..10)
    cv.rect(14, 7, 17, 9, og[2])
    cv.hline(13, 18, 8, og[3])
    cv.p(14, 7, yl[5])
    cv.p(15, 7, yl[4])
    cv.p(15, 8, cr[5])
    cv.p(16, 8, og[4])
    cv.p(14, 9, og[3])
    cv.p(17, 9, yl[1])

    # Carve arched opening top (y=11..13) w/ dark-teak 3/4 underside soffit thickness
    # Arch curve openings:
    #   y=11: x=12..19 transparent; soffit rim at y=10 (x=12..19) & knees at x=10..11, 20..21
    #   y=12: x=10..21 transparent
    #   y=13: x=9..22  transparent (knees at x=8 and x=23)
    cv.hline(12, 19, 10, dw[0])
    for x in range(12, 20):
        cv.p(x, 11, CLEAR)
    cv.p(10, 11, dw[1])
    cv.p(11, 11, dw[0])
    cv.p(20, 11, dw[0])
    cv.p(21, 11, dw[1])

    for x in range(10, 22):
        cv.p(x, 12, CLEAR)
    cv.p(8, 12, wd[2])
    cv.p(9, 12, dw[0])
    cv.p(22, 12, dw[0])
    cv.p(23, 12, dw[1])

    for x in range(9, 23):
        cv.p(x, 13, CLEAR)
    cv.p(8, 13, dw[0])   # tiny upper-left wooden knee tip above y=14
    cv.p(23, 13, dw[0])  # tiny upper-right wooden knee tip above y=14

    # Brass rivets on wooden arch knees
    cv.p(9, 11, og[4])
    cv.p(22, 11, og[3])

    # 3. Thick Carved Dark-Teak Side Jambs (x=0..7 and x=24..31, y=14..31)
    # Left jamb (x=1..7 from y=14..27; stepped plinth x=0..7 at y=28..31)
    for y in range(14, 28):
        cv.p(1, y, wd[3] if y % 6 != 0 else dw[1])  # sunlit outer left bevel
        cv.p(2, y, dw[3])
        cv.p(3, y, dw[2])
        cv.p(4, y, dw[2])
        cv.p(5, y, dw[3])
        cv.p(6, y, wd[2])
        cv.p(7, y, dw[0])  # inner doorway jamb edge

    # Right jamb (x=24..30 from y=14..27; stepped plinth x=24..31 at y=28..31)
    # Note: x=24 inner thickness catches warm 3/4 angled light from left!
    for y in range(14, 28):
        cv.p(24, y, dw[1])
        cv.p(25, y, wd[3] if y < 22 else wd[2])  # 3/4 lit inner thickness face!
        cv.p(26, y, dw[3])
        cv.p(27, y, dw[2])
        cv.p(28, y, dw[2])
        cv.p(29, y, dw[1])
        cv.p(30, y, dw[0])  # shaded outer right edge

    # Carved recessed vertical molding & iron lower strap bands (y=24..26) on both jambs
    for y in (23, 24):
        cv.hline(2, 6, y, st[2] if y == 23 else st[1])
        cv.hline(25, 29, y, st[2] if y == 23 else st[1])
    cv.p(2, 23, st[4])
    cv.p(6, 23, st[4])
    cv.p(25, 23, st[4])
    cv.p(29, 23, st[3])

    # Stepped heavy timber & iron plinth bases (y=28..31) within x=0..7 and x=24..31
    # Left plinth (x=0..7, y=28..31)
    cv.hline(0, 7, 28, fw[3])   # 3/4 top step of plinth
    cv.p(0, 28, cd[4])
    cv.p(7, 28, dw[1])
    cv.rect(0, 29, 7, 30, dw[2])
    cv.vline(0, 29, 30, wd[3])
    cv.vline(7, 29, 30, dw[0])
    cv.p(2, 29, st[4])
    cv.p(5, 29, st[3])
    cv.hline(0, 7, 31, dw[0])   # grounded base shadow line

    # Right plinth (x=24..31, y=28..31)
    cv.hline(24, 31, 28, wd[4])
    cv.p(24, 28, fw[3])
    cv.p(31, 28, dw[0])
    cv.rect(24, 29, 31, 30, dw[2])
    cv.vline(24, 29, 30, wd[2])
    cv.vline(31, 29, 30, dw[0])
    cv.p(26, 29, st[4])
    cv.p(29, 29, st[3])
    cv.hline(24, 31, 31, dw[0])

    # 4. Twin Warm Brass Bulkhead Lanterns mounted on BOTH jambs (y=14..21)
    # Left jamb lantern at x=2..6, Right jamb lantern at x=25..29 (keeps x=8..23 100% CLEAR!)
    for lx in (2, 25):
        # Warm golden glow halo cast onto surrounding dark-teak jamb timber
        for gy in range(13, 23):
            for gx in range(lx - 1, lx + 6):
                if 0 <= gx < 32 and (gx <= 7 or gx >= 24):
                    if cv.px[gy][gx] in (dw[2], dw[3]):
                        cv.p(gx, gy, wd[3] if gy in (16, 17, 18) else fw[1])

        # Brass wall mounting plate & top ring/vent hood (y=14..15)
        cv.hline(lx + 1, lx + 3, 14, og[3])
        cv.p(lx + 2, 13, yl[4])  # top brass suspension ring
        cv.hline(lx, lx + 4, 15, og[4])
        cv.p(lx, 15, yl[5])
        cv.p(lx + 4, 15, og[1])

        # Glowing amber glass cage (y=16..19)
        for gy in range(16, 20):
            cv.p(lx, gy, og[2])       # left brass cage bar
            cv.p(lx + 4, gy, yl[0])   # right brass cage bar
        # Bright warm flame core inside glass (lx+1 .. lx+3, y=16..19)
        cv.rect(lx + 1, 16, lx + 3, 19, og[4])
        cv.p(lx + 2, 16, yl[5])
        cv.p(lx + 1, 17, yl[5])
        cv.p(lx + 2, 17, cr[6])       # white-hot wick core
        cv.p(lx + 3, 17, og[5])
        cv.p(lx + 2, 18, yl[5])
        cv.p(lx + 1, 18, og[5])
        cv.p(lx + 2, 19, og[5])
        # Horizontal brass guard wire across glass middle
        cv.p(lx + 1, 19, og[3])
        cv.p(lx + 3, 19, og[2])

        # Brass bottom bowl & drop finial (y=20..21)
        cv.hline(lx + 1, lx + 3, 20, og[3])
        cv.p(lx + 1, 20, yl[4])
        cv.p(lx + 3, 20, yl[1])
        cv.p(lx + 2, 21, og[1])

        # Warm rim highlight catching the inner doorway edge (x=7 and x=24)
        if lx == 2:
            for gy in range(15, 20):
                cv.p(7, gy, ch[3] if gy in (16, 17, 18) else dw[1])
        else:
            for gy in range(15, 20):
                cv.p(24, gy, ch[4] if gy in (16, 17, 18) else dw[2])

    # Strict guarantee: central walkable opening x=8..23, y=14..31 is 100% transparent
    for y in range(14, 32):
        for x in range(8, 24):
            assert cv.px[y][x] == CLEAR, f"Doorway opening violated at ({x}, {y})"

    return cv


# ==============================================================================
# 3. pi-cabin-pistol-table.png (32x32 = 2x2 tiles)
# ==============================================================================
def build_cabin_pistol_table() -> Canvas:
    """Weathered dark-oak captain's small square side table (32x32, 3/4 view).

    - 3/4 square dark-oak campaign table w/ flush brass corner brackets, front drawer & 4 turned legs
    - Gleaming brass-trimmed flintlock pirate pistol resting diagonally across front-center
    - Rolled parchment sea chart tied w/ crimson ribbon at upper-right
    - Lit brass saucer candlestick w/ tallow candle & warm glowing flame at upper-left
    """
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    rd = R["red"]
    ch = R["cha"]
    ak = R["aka"]
    sw = R["straw"]

    # 1. Ground contact & 3/4 bottom-right floor shadow (y=24..30)
    cv.rect(6, 26, 27, 29, dw[0])
    cv.hline(7, 28, 30, dw[0])
    cv.vline(28, 27, 29, dw[0])
    # Carve subtle floor clearance under front apron above stretcher shadow so legs pop
    cv.rect(8, 23, 22, 24, CLEAR)

    # 2. Recessed back legs & low wooden H-stretcher rails (3D under-table depth!)
    # Back-left leg (x=8..9, y=22..25) & Back-right leg (x=21..22, y=22..25)
    cv.rect(8, 22, 9, 25, dw[1])
    cv.p(8, 23, dw[2])
    cv.rect(21, 22, 22, 25, dw[1])
    # Cross H-stretcher bar connecting legs (y=25, x=7..23)
    cv.hline(7, 23, 25, wd[2])
    cv.hline(7, 23, 26, dw[1])

    # 3. Front apron w/ captain's drawer & 2 sturdy turned front legs
    # Front apron (x=5..25, y=18..22)
    cv.rect(5, 18, 25, 22, dw[1])
    cv.hline(6, 24, 19, dw[2])
    # Recessed drawer panel (x=9..21, y=19..21)
    cv.rect(9, 19, 21, 21, dw[3])
    cv.hline(9, 21, 19, dw[1])  # top drawer groove shadow
    cv.hline(9, 21, 21, wd[2])  # lower bevel
    # Brass campaign drawer escutcheon & ring pull (x=14..16, y=20)
    cv.p(14, 20, og[3])
    cv.p(15, 20, yl[5])
    cv.p(16, 20, og[2])
    cv.p(15, 21, og[3])

    # Turned front-left oak leg (x=4..7 -> core 5..7, y=18..29)
    for y in range(18, 28):
        cv.p(4, y, dw[1])
        cv.p(5, y, wd[4] if y in (20, 23, 24) else wd[3])
        cv.p(6, y, dw[3] if y != 22 else dw[1])
        cv.p(7, y, dw[0])
    # Brass leg ferrule foot (x=5..6, y=28..29)
    cv.rect(5, 28, 6, 29, og[3])
    cv.p(5, 28, yl[4])
    cv.p(7, 28, dw[0])

    # Turned front-right oak leg (x=23..26, y=18..29)
    for y in range(18, 28):
        cv.p(23, y, dw[1])
        cv.p(24, y, wd[3] if y in (20, 23, 24) else dw[3])
        cv.p(25, y, dw[2] if y != 22 else dw[0])
        cv.p(26, y, dw[0])
    # Brass leg ferrule foot (x=24..25, y=28..29)
    cv.rect(24, 28, 25, 29, og[2])
    cv.p(24, 28, og[4])
    cv.p(26, 28, dw[0])

    # 4. 3/4 Sunlit Square Dark-Oak Tabletop (x=3..27, y=7..17)
    # Outer tabletop frame & front thickness lip (y=17..18)
    cv.rect(4, 7, 26, 17, dw[1])
    cv.vline(3, 8, 16, dw[1])
    cv.vline(27, 8, 16, dw[0])
    # Sunlit planked tabletop plane (x=4..26, y=8..16)
    for y in range(8, 17):
        for x in range(4, 27):
            if y in (11, 14):
                c = dw[3] if x < 16 else dw[2]  # horizontal oak plank join seams
            elif y == 8:
                c = cd[4] if x < 18 else wd[5]  # sunlit back-top bevel
            elif x == 4:
                c = cd[3] if y < 14 else wd[4]
            elif x == 26:
                c = dw[2]
            else:
                c = fw[3] if (x * 3 + y) % 6 == 0 else (wd[4] if (x + y < 27) else wd[3])
            cv.p(x, y, c)

    # Front tabletop bullnose edge thickness (y=17)
    cv.hline(4, 26, 17, wd[2])
    cv.hline(5, 16, 17, fw[2])
    cv.hline(4, 26, 18, dw[0])

    # Flush brass campaign-table corner brackets on all 4 corners!
    # Back-left (4..6, 7..8), Back-right (24..26, 7..8)
    cv.hline(4, 6, 7, og[4])
    cv.p(4, 8, yl[5])
    cv.p(5, 8, og[3])
    cv.hline(24, 26, 7, og[3])
    cv.p(25, 8, og[3])
    cv.p(26, 8, og[2])
    # Front-left (3..5, 16..17), Front-right (25..27, 16..17)
    cv.p(3, 16, og[4])
    cv.p(4, 16, yl[5])
    cv.hline(4, 6, 17, og[3])
    cv.p(26, 16, og[3])
    cv.p(27, 16, yl[1])
    cv.hline(24, 26, 17, og[2])

    # Warm candle bounce light pool on upper-left tabletop (x=5..12, y=8..12)
    for gy in range(8, 12):
        for gx in range(5, 12):
            if (gx - 8) ** 2 + (gy - 9) ** 2 <= 10:
                cv.p(gx, gy, ch[5] if (gx - 8) ** 2 + (gy - 9) ** 2 <= 4 else fw[3])

    # 5. Prop A on Table: Rolled Parchment Sea Chart tied w/ red cord (x=13..25, y=8..11)
    # Contact shadow on tabletop
    cv.hline(14, 25, 11, dw[1])
    # Cylindrical parchment scroll body (x=13..24, y=8..10)
    for x in range(13, 25):
        cv.p(x, 8, cr[6] if x < 21 else cr[5])
        cv.p(x, 9, cr[5] if x % 3 != 0 else yl[4])
        cv.p(x, 10, cr[3] if x % 2 == 0 else sw[3])
    # Left end cap curve
    cv.p(13, 8, cr[4])
    cv.p(13, 10, sw[2])
    # Right spiral rolled end-cap (x=24..25, y=8..10)
    cv.p(25, 8, cr[4])
    cv.p(25, 9, cr[3])
    cv.p(24, 9, wd[2])  # dark inner spiral hollow!
    cv.p(25, 10, sw[2])
    # Subtle blue-teal compass/coastline ink peek near chart edge & crimson cord tie
    cv.p(15, 9, R["teal"][2])
    cv.p(16, 9, cr[3])
    # Crimson ribbon cord & wax knot at x=18..19
    cv.vline(18, 8, 10, rd[3])
    cv.p(18, 8, rd[4])
    cv.p(19, 9, rd[2])
    cv.p(19, 10, rd[1])
    cv.p(19, 11, rd[2])  # tiny ribbon tail resting on oak top

    # 6. Prop B on Table: Lit Brass Candlestick (x=5..10, y=1..10)
    # Saucer base on tabletop (x=5..10, y=9..10)
    cv.hline(6, 10, 10, dw[1])  # base shadow
    cv.hline(5, 9, 9, og[4])
    cv.p(5, 9, yl[4])
    cv.p(6, 9, yl[5])
    cv.hline(6, 9, 10, og[2])
    cv.p(9, 9, og[3])
    cv.p(10, 9, yl[2])  # tiny finger-ring handle on saucer candlestick!
    # Brass stem & candle cup (x=7..8, y=7..8)
    cv.p(7, 8, yl[5])
    cv.p(8, 8, og[3])
    cv.hline(6, 9, 7, og[4])
    cv.p(6, 7, yl[5])
    cv.p(9, 7, og[2])
    # Ivory tallow candle (x=7..8, y=4..6)
    for y in range(4, 7):
        cv.p(7, y, cr[6])
        cv.p(8, y, cr[4])
    cv.p(6, 6, cr[5])   # melted wax drip
    cv.p(7, 3, dw[2])   # wick
    # Glowing amber teardrop flame (y=0..3, x=6..9)
    cv.p(7, 0, og[3])
    cv.p(7, 1, og[4])
    cv.p(8, 1, og[3])
    cv.p(6, 2, og[4])
    cv.p(7, 2, yl[5])
    cv.p(8, 2, og[5])
    cv.p(7, 3, cr[6])
    cv.p(8, 3, yl[5])
    cv.p(6, 3, og[5])

    # 7. Prop C on Table: Gleaming Brass-Trimmed Flintlock Pirate Pistol (x=7..23, y=12..16)
    # Tabletop drop shadow directly beneath pistol
    cv.hline(8, 12, 16, dw[0])
    cv.hline(12, 22, 15, dw[1])

    # Heavy curved mahogany/walnut grip & gleaming brass pommel butt-cap (x=7..12, y=13..16)
    cv.p(7, 15, yl[5])   # gleaming brass pommel cap
    cv.p(8, 15, og[4])
    cv.p(7, 16, og[3])
    cv.p(8, 16, og[2])
    # Curved wooden grip rising to receiver
    cv.p(9, 15, ak[3])
    cv.p(9, 14, ak[5])
    cv.p(10, 14, ak[4])
    cv.p(10, 15, dw[1])
    cv.p(11, 13, ak[5])
    cv.p(11, 14, ch[4])

    # Brass trigger guard & cocked steel flintlock mechanism (x=11..15, y=11..15)
    cv.p(12, 11, st[5])  # cocked flintlock hammer spur!
    cv.p(12, 12, st[4])
    cv.p(13, 12, st[6])  # frizzen steel spark plate
    cv.p(14, 12, og[4])  # brass flash-pan
    cv.p(12, 13, og[4])  # brass sideplate
    cv.p(13, 13, st[3])
    cv.p(12, 15, og[4])  # brass trigger guard loop
    cv.p(13, 15, og[3])
    cv.p(13, 14, dw[1])

    # Long polished steel barrel, wooden fore-stock & flared brass muzzle (x=14..23, y=12..14)
    # Fore-stock under barrel (x=14..20, y=14)
    for x in range(14, 21):
        cv.p(x, 14, ak[4] if x % 2 == 0 else ch[4])
    cv.p(17, 14, og[4])  # brass barrel band!
    cv.p(20, 14, og[3])  # front brass ramrod pipe

    # Steel barrel top & mid (x=15..21, y=12..13)
    for x in range(15, 22):
        cv.p(x, 12, st[6] if x in (16, 17, 18, 19) else st[5])
        cv.p(x, 13, st[3] if x < 20 else st[2])

    # Flared brass pirate pistol muzzle tip (x=22..23, y=12..14)
    cv.p(22, 12, yl[5])
    cv.p(23, 12, og[4])
    cv.p(22, 13, og[3])
    cv.p(23, 13, st[0])  # dark muzzle bore!
    cv.p(22, 14, og[2])

    return cv


# ==============================================================================
# 4. pi-deck-notice-board.png (32x32 = 2x2 tiles)
# ==============================================================================
def build_deck_notice_board() -> Canvas:
    """Sturdy weathered teak pirate deck rules & articles noticeboard (32x32).

    - Twin sturdy timber posts w/ bolted iron deck-mounting shoes & open under-board gap
    - 3/4 pitched wooden top weather-beam w/ small glowing brass hook lantern mounted at top
    - Dark-oak plank backing framed w/ 4 forged iron corner straps
    - Weathered parchment scroll pinned by a pirate dagger & crimson red wax seal
    - Pure abstract 1px broken ink dots (ZERO letters/numerals!)
    """
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    rd = R["red"]
    sw = R["straw"]
    ch = R["cha"]

    # 1. Twin Post Base Shoes & Opaque Bottom-Right Floor Contact Shadows (y=25..30)
    # Left post shadow & right post shadow (keeping center gap x=10..21 open under board!)
    cv.rect(3, 28, 9, 30, dw[0])
    cv.p(10, 29, dw[0])
    cv.rect(23, 28, 29, 30, dw[0])
    cv.p(30, 29, dw[0])

    # Twin vertical teak timber posts (left x=4..7, right x=24..27, y=3..29)
    for px0 in (4, 24):
        # Chamfered 3/4 post finial cap projecting slightly above top beam (y=3)
        cv.hline(px0, px0 + 3, 3, cd[4] if px0 == 4 else wd[4])
        cv.p(px0, 3, cd[5] if px0 == 4 else cd[3])
        cv.p(px0 + 3, 3, wd[2])
        # Post shaft (y=8..27)
        for y in range(8, 28):
            cv.p(px0, y, wd[4] if px0 == 4 else wd[3])
            cv.p(px0 + 1, y, fw[2] if y % 5 != 0 else wd[2])
            cv.p(px0 + 2, y, dw[3])
            cv.p(px0 + 3, y, dw[0])
        # Forged iron deck shoe & timber sleeper block at bottom (y=26..29)
        cv.rect(px0 - 1, 27, px0 + 4, 29, dw[1])
        cv.hline(px0 - 1, px0 + 3, 27, wd[3])
        cv.rect(px0, 26, px0 + 3, 28, st[2])
        cv.hline(px0, px0 + 3, 28, st[1])
        cv.p(px0, 27, st[5])       # bright iron deck bolt left
        cv.p(px0 + 3, 27, st[4])   # bright iron deck bolt right

    # 2. Overhanging 3/4 Pitched Teak Top Header Beam / Weather-Hood (x=2..29, y=4..7)
    cv.hline(3, 28, 4, dw[1])
    for x in range(2, 30):
        cv.p(x, 5, cd[4] if x < 22 else wd[4])  # sunlit 3/4 top timber plane
        cv.p(x, 6, fw[3] if (x % 6 != 0) else wd[3])
        cv.p(x, 7, wd[2] if x < 24 else dw[2])  # front eave fascia
    cv.vline(2, 5, 7, wd[4])
    cv.vline(29, 5, 7, dw[0])
    # Eave cast shadow across top of noticeboard
    cv.hline(4, 27, 8, dw[0])

    # 3. Dark-Oak Plank Backing Board & Iron Corner Straps (x=5..26, y=8..24)
    cv.rect(5, 8, 26, 24, dw[0])
    # Framed dark-oak horizontal planks (x=6..25, y=9..22)
    for y in range(9, 23):
        for x in range(6, 26):
            if y in (13, 18):
                c = dw[1]  # horizontal oak plank seam
            else:
                c = dw[3] if (x + y * 2) % 5 == 0 else dw[2]
            cv.p(x, y, c)
    # 3/4 Sunlit lower frame rail ledge (x=5..26, y=23..24)
    cv.hline(5, 26, 23, wd[4])
    cv.hline(6, 19, 23, fw[3])
    cv.hline(5, 26, 24, dw[0])

    # 4 Forged Iron Corner Straps w/ bright rivets
    # Top-left (x=5..8, y=8..10)
    cv.hline(5, 8, 8, st[2])
    cv.hline(5, 8, 9, st[1])
    cv.vline(5, 8, 11, st[2])
    cv.p(6, 8, st[5])
    cv.p(8, 9, st[4])
    cv.p(5, 10, st[4])
    # Top-right (x=23..26, y=8..10)
    cv.hline(23, 26, 8, st[2])
    cv.hline(23, 26, 9, st[1])
    cv.vline(26, 8, 11, st[1])
    cv.p(23, 9, st[4])
    cv.p(25, 8, st[4])
    cv.p(26, 10, st[3])
    # Bottom-left (x=5..8, y=21..24)
    cv.vline(5, 21, 24, st[2])
    cv.hline(5, 8, 23, st[3])
    cv.hline(5, 8, 24, st[1])
    cv.p(5, 21, st[5])
    cv.p(8, 23, st[4])
    # Bottom-right (x=23..26, y=21..24)
    cv.vline(26, 21, 24, st[1])
    cv.hline(23, 26, 23, st[2])
    cv.hline(23, 26, 24, st[1])
    cv.p(26, 21, st[4])
    cv.p(23, 23, st[4])

    # 4. Pinned Weathered Parchment Articles Scroll (x=8..20, y=10..22)
    # Board drop shadow to right & bottom of scroll
    cv.vline(21, 11, 21, dw[0])
    cv.hline(9, 20, 22, dw[0])

    # Top 3D rolled scroll cylinder edge (x=8..20, y=10)
    cv.hline(8, 20, 10, cr[5])
    cv.hline(9, 17, 10, cr[6])
    cv.p(8, 10, cr[4])
    cv.p(20, 10, sw[3])

    # Parchment body (x=9..20, y=11..21) w/ weathered ragged bottom-right curl
    for y in range(11, 22):
        for x in range(9, 21):
            if y == 21 and x in (9, 19, 20):
                continue
            if y == 20 and x == 20:
                cv.p(x, y, sw[2])  # curled bottom-right corner
                continue
            if y == 11:
                c = cr[3] if x % 2 == 0 else cr[4]  # subtle crease below top roll
            elif x == 9:
                c = cr[5]
            elif x == 20 or y == 21:
                c = sw[3] if (x + y) % 2 == 0 else cr[3]
            else:
                c = cr[5] if (x * 3 + y) % 5 == 0 else (yl[4] if (x + y) % 4 == 0 else cr[4])
            cv.p(x, y, c)

    # Small secondary weathered tariff/watch note pinned on right (x=22..24, y=15..20)
    cv.rect(22, 15, 24, 20, sw[4])
    cv.hline(22, 24, 15, cr[5])
    cv.p(24, 20, sw[2])
    cv.p(23, 15, st[4])  # iron tack
    cv.p(23, 17, wd[2])  # single abstract ink dot
    cv.p(23, 19, cr[2])  # single abstract ink dot

    # Pure abstract 1px broken ink squiggle dots on main scroll (ZERO letters/numerals!)
    squiggle_dots = [
        (13, (11, 12, 14, 16, 17)),
        (15, (10, 12, 13, 15, 17, 18)),
        (17, (11, 13, 14, 16, 18)),
        (19, (14, 15, 17)),
    ]
    for sy, xs in squiggle_dots:
        for sx in xs:
            cv.p(sx, sy, wd[2] if (sx + sy) % 2 == 0 else cr[2])

    # Iron nail tack at top-left of main scroll
    cv.p(10, 11, st[5])

    # 5. Crimson Red Wax Seal & Twin Hanging Ribbons (x=10..12, y=18..23)
    cv.rect(10, 18, 12, 20, rd[2])
    cv.p(10, 18, rd[4])  # wax specular gleam
    cv.p(11, 18, rd[3])
    cv.p(12, 20, rd[1])
    cv.p(11, 19, rd[1])  # stamped center dimple
    # Twin crimson ribbon tails hanging over bottom ledge
    cv.p(10, 21, rd[3])
    cv.p(10, 22, rd[2])
    cv.p(10, 23, rd[1])
    cv.p(12, 21, rd[2])
    cv.p(12, 22, rd[1])

    # 6. Pirate Dagger pinning top-right of parchment scroll! (x=17..24, y=8..14)
    # Puncture shadow & razor-sharp steel blade tip buried into scroll at (17..20, 11..14)
    cv.p(17, 14, dw[1])  # deep blade puncture slot in parchment
    cv.p(18, 13, st[5])
    cv.p(18, 14, cr[2])  # blade cast shadow on vellum
    cv.p(19, 12, st[6])
    cv.p(19, 13, st[3])
    cv.p(19, 14, cr[2])
    cv.p(20, 11, st[6])
    cv.p(20, 12, st[4])
    # Curved brass crossguard (x=19..22, y=10..12)
    cv.p(19, 10, yl[5])
    cv.p(20, 10, og[4])
    cv.p(21, 11, og[3])
    cv.p(22, 12, og[2])
    # Dark leather-wrapped dagger hilt (x=21..23, y=9..10)
    cv.p(21, 9, wd[4])
    cv.p(22, 9, dw[3])
    cv.p(22, 10, dw[1])
    cv.p(23, 8, yl[5])   # gleaming brass pommel cap
    cv.p(24, 8, og[3])
    cv.p(23, 9, og[3])

    # 7. Small Brass Hook Lantern mounted on top beam! (x=12..19, y=0..9)
    # Subtle warm glow cast onto top of parchment scroll & beam underside
    cv.p(14, 10, cr[6])
    cv.p(15, 10, cr[6])
    cv.p(11, 5, fw[4])
    cv.p(19, 5, fw[3])

    # Curved brass/iron gooseneck hook anchored on top beam at (18, 4) arcing over to (15, 1)
    cv.p(18, 4, og[2])
    cv.p(18, 3, og[3])
    cv.p(18, 2, og[4])
    cv.p(17, 1, yl[4])
    cv.p(16, 0, yl[5])
    cv.p(15, 0, og[4])
    cv.p(15, 1, yl[5])
    cv.p(15, 2, og[3])  # suspension ring above hood

    # Conical brass lantern roof hood w/ crisp dark-bronze separation (x=12..18, y=3..4)
    cv.p(12, 4, dw[0])
    cv.p(18, 4, dw[0])
    cv.hline(14, 16, 3, og[4])
    cv.p(14, 3, yl[5])
    cv.hline(13, 17, 4, og[3])
    cv.p(13, 4, yl[5])
    cv.p(14, 4, og[4])
    cv.p(17, 4, yl[1])

    # Glowing warm amber lantern glass body (x=14..16, y=5..7) w/ crisp dark-bronze side frame
    for gy in range(5, 8):
        cv.p(12, gy, dw[1])   # dark separation shadow on wooden beam
        cv.p(13, gy, yl[1])   # left bronze cage frame
        cv.p(17, gy, yl[0])   # right bronze cage frame
    cv.rect(14, 5, 16, 7, og[4])
    cv.p(15, 5, yl[5])
    cv.p(14, 6, yl[5])
    cv.p(15, 6, cr[6])        # white-hot flame heart
    cv.p(16, 6, og[5])
    cv.p(15, 7, yl[5])

    # Brass lantern base cup & finial drop (x=13..17, y=8..9)
    cv.p(13, 8, dw[0])
    cv.p(17, 8, dw[0])
    cv.hline(14, 16, 8, og[3])
    cv.p(14, 8, yl[4])
    cv.p(16, 8, yl[1])
    cv.p(15, 9, og[2])

    return cv


# ==============================================================================
# 4x Visual QA Preview Sheet (Captain's Cabin Scene + Isolated 16px Grid Cards)
# ==============================================================================
def _make_fallback_deck_tile() -> Image.Image:
    """Low-contrast 64x64 cabin teak floor swatch if pi-ship-deck-terrain.png is absent."""
    terrain_p = OUT_DIR / "pi-ship-deck-terrain.png"
    if terrain_p.exists():
        return Image.open(terrain_p).convert("RGBA")
    cv = Canvas(64, 64)
    fw = R["floorwood"]
    wd = R["wood"]
    for y in range(64):
        for x in range(64):
            c = wd[3] if y % 4 == 3 else (fw[2] if (x + y) % 7 != 0 else wd[4])
            cv.p(x, y, c)
    return cv.to_image()


def render_preview_sheet(props: list[tuple[str, Image.Image]]) -> None:
    """Render 4x QA sheet: Left = Captain's Cabin & Deck composite, Right = 16px grid cutouts."""
    bg = R["ink"][0]
    card_bg = R["asphalt"][1]
    card_checker = R["asphalt"][2]
    border_c = R["steel"][3]
    wall_dark = R["darkwood"][1]
    wall_mid = R["darkwood"][2]
    wall_trim = R["wood"][3]

    w1, h1 = 272, 112
    sheet1 = Image.new("RGBA", (w1, h1), bg)

    # Left panel: 144x96 (9x6 tiles) Captain's Cabin & Deck vignette at (8, 8)
    sx0, sy0 = 8, 8
    sc_w, sc_h = 144, 96
    frame = Image.new("RGBA", (sc_w + 2, sc_h + 2), border_c)
    sheet1.paste(frame, (sx0 - 1, sy0 - 1))

    deck_tile = _make_fallback_deck_tile()
    scene = Image.new("RGBA", (sc_w, sc_h))
    for ty in range(0, sc_h, 64):
        for tx in range(0, sc_w, 64):
            scene.paste(deck_tile, (tx, ty))

    # Subtle ship cabin wooden bulkhead wall along top (y=0..31) with open doorway passage at x=64..79!
    for y in range(0, 32):
        for x in range(sc_w):
            if 64 <= x <= 79 and y >= 14:
                continue  # walkable floor planks visible right through doorway arch!
            c = wall_trim if y in (5, 29) else (wall_dark if y % 6 == 0 else wall_mid)
            scene.putpixel((x, y), c)

    pmap = dict(props)
    # 1. Doorway arch framing the bulkhead passage at (56, 2) -> opening x=64..79, y=16..33 shows planks!
    scene.alpha_composite(pmap["pi-cabin-door-arch.png"], (56, 2))
    # 2. Candelabra glowing beside doorway at (34, 14)
    scene.alpha_composite(pmap["pi-cabin-candelabra.png"], (34, 14))
    # 3. Captain's pistol & chart side table at (20, 52)
    scene.alpha_composite(pmap["pi-cabin-pistol-table.png"], (20, 52))
    # 4. Deck rules & articles noticeboard at (96, 48)
    scene.alpha_composite(pmap["pi-deck-notice-board.png"], (96, 48))

    sheet1.paste(scene, (sx0, sy0))

    # Right panel: isolated 1x cutout cards on 16px grid (scaled 4x at end)
    cards = [
        ("pi-cabin-candelabra.png", 164, 8),     # 16x32
        ("pi-cabin-door-arch.png", 190, 8),      # 32x32
        ("pi-cabin-pistol-table.png", 230, 8),   # 32x32
        ("pi-deck-notice-board.png", 190, 56),   # 32x32
    ]
    for name, cx, cy in cards:
        im = pmap[name]
        cw, ch = im.size
        box = Image.new("RGBA", (cw + 2, ch + 2), border_c)
        sheet1.paste(box, (cx - 1, cy - 1))
        inner = Image.new("RGBA", (cw, ch), card_bg)
        # Subtle 8px checker + 16px tile grid lines to verify transparency (esp. doorway opening!)
        for gy in range(ch):
            for gx in range(cw):
                if ((gx // 8) + (gy // 8)) % 2 == 1:
                    inner.putpixel((gx, gy), card_checker)
        for gx in range(0, cw, 16):
            for gy in range(ch):
                inner.putpixel((gx, gy), R["asphalt"][3])
        for gy in range(0, ch, 16):
            for gx in range(cw):
                inner.putpixel((gx, gy), R["asphalt"][3])
        inner.alpha_composite(im, (0, 0))
        sheet1.paste(inner, (cx, cy))

    sheet4x = sheet1.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(SHEET_PATH)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    prop_builders = [
        ("pi-cabin-candelabra.png", build_cabin_candelabra, (16, 32)),
        ("pi-cabin-door-arch.png", build_cabin_door_arch, (32, 32)),
        ("pi-cabin-pistol-table.png", build_cabin_pistol_table, (32, 32)),
        ("pi-deck-notice-board.png", build_deck_notice_board, (32, 32)),
    ]

    prop_images: list[tuple[str, Image.Image]] = []
    for fname, fn, expected_size in prop_builders:
        cv = fn()
        assert (cv.w, cv.h) == expected_size, f"{fname} size {(cv.w, cv.h)} != {expected_size}"
        out_p = OUT_DIR / fname
        cv.save(out_p)
        prop_images.append((fname, cv.to_image()))

    render_preview_sheet(prop_images)

    for fname, _, _ in prop_builders:
        rep = verify_sprite(OUT_DIR / fname, allowed, forbid_pure_black=True)
        print(
            f"[PROP] {fname}: {rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} dL={rep.oklab_dl_span:.2f} "
            f"adj={rep.adj_oklab_dl:.2f} ok={rep.ok}"
        )
        if not rep.ok:
            raise SystemExit(f"Prop verification failed for {fname}: {rep.errors}")

    print(f"[SHEET] {SHEET_PATH}")


if __name__ == "__main__":
    main()
