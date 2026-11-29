#!/usr/bin/env python3
"""OGv2 Wizarding World v2 — Worker WZ-W7: Indoor Classrooms, Library & Infirmary.

Pure 1-Pass generation of 8 16px-grid 3/4 top-down RPG indoor furniture sprites
for `wizarding_world` v2 overhaul, strictly locked to `fable-city.json`
(pv=0, av=0, pure_black=0, binary alpha, zero text/letters):
  1. wz-v2-in-student-desk.png      (48x32, 3x2) - Twin Hogwarts Classroom Oak Desk & Bench
  2. wz-v2-in-chalkboard-orrery.png (48x48, 3x3) - Arcane Slate Chalkboard & Brass Orrery
  3. wz-v2-in-divination-table.png  (32x32, 2x2) - Divination Draped Round Table & Poufs
  4. wz-v2-in-boggart-wardrobe.png  (32x48, 2x3) - Ornate Gothic Mirrored Boggart Wardrobe
  5. wz-v2-in-library-reading.png   (48x32, 3x2) - Hogwarts Library Reading Table & Banker's Lamps
  6. wz-v2-in-infirmary-bed.png     (32x48, 2x3) - Hospital Wing Iron-Frame Sickbed
  7. wz-v2-in-folding-screen.png    (48x32, 3x2) - Hospital Wing Three-Panel Privacy Folding Screen
  8. wz-v2-in-herb-planter.png      (48x32, 3x2) - Herbology Greenhouse Raised Brick Planter Bed
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[x, y] = col

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: RGBA,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx_out - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx_out + 1)))
        y0 = max(0, int(math.floor(cy - ry_out - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry_out + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                do = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
                di = (
                    ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
                    if rx_in > 0 and ry_in > 0
                    else 99.0
                )
                if do <= 1.0 and di >= 1.0:
                    self.px[x, y] = col


# ==============================================================================
# 1. wz-v2-in-student-desk.png (48x32, 3x2)
# Twin Hogwarts Classroom Oak Desk & Bench — warm polished oak desk top (25-45%
# visible!) holding unrolled parchment scroll, white feather quill in brass
# inkwell, and leather spellbook, with bench seat peeking behind/below.
# ==============================================================================
def build_student_desk() -> Canvas:
    cv = Canvas(48, 32)

    # Soft ground contact shadows beneath desk trestles and bench legs
    cv.hline(5, 43, 29, c("ink", 1))
    cv.hline(7, 41, 30, c("ink", 0))
    cv.rect(6, 26, 41, 28, c("ink", 1))

    # Side wrought-iron & oak desk trestle uprights (x=4..6 and x=41..43, y=14..28)
    for lx in (4, 41):
        cv.rect(lx, 14, lx + 2, 27, c("wood", 1))
        cv.vline(lx + 1, 15, 26, c("wood", 3) if lx == 4 else c("wood", 2))
        # Cast-iron side scroll bracket linking desk leg to front bench leg
        cv.vline(lx, 17, 27, c("steel", 0))
        cv.vline(lx + 2, 17, 27, c("steel", 1))
        cv.dot(lx + 1, 19, c("steel", 3))
        cv.dot(lx + 1, 24, c("steel", 2))
    # Flared trestle feet
    cv.hline(3, 6, 27, c("steel", 1))
    cv.hline(41, 44, 27, c("steel", 0))
    cv.dot(4, 26, c("steel", 3))
    cv.dot(42, 26, c("steel", 2))

    # --- Warm Polished Oak Desktop Top Plane (x=3..44, y=3..14 -> 12px tall, ~41% of height!) ---
    cv.rect(3, 3, 44, 14, c("wood", 0))
    cv.clear(3, 3)
    cv.clear(44, 3)
    cv.hline(4, 43, 3, c("wood", 1))
    cv.vline(3, 4, 13, c("wood", 1))

    # Polished oak plank fill with subtle horizontal grain & top-left illumination
    for y in range(4, 14):
        for x in range(4, 44):
            base_idx = 5 if (x + y * 3) % 7 != 0 else 4
            if x > 36 and y > 9:
                base_idx = 4 if (x + y) % 3 else 3
            col = c("cedar", base_idx)
            if y in (8, 11) and x % 5 != 0:
                col = c("cedar", max(3, base_idx - 1))
            cv.dot(x, y, col)

    # Crisp sunlit oak miter bevel on top & left edges
    cv.hline(4, 41, 4, c("cedar", 6))
    cv.vline(4, 4, 12, c("cedar", 6))
    cv.vline(43, 4, 13, c("wood", 3))
    cv.hline(4, 43, 13, c("cedar", 4))

    # Antique carved pen-groove channel along upper desktop (x=8..20, y=5)
    cv.hline(8, 20, 5, c("wood", 2))
    cv.hline(8, 20, 6, c("cedar", 5))
    cv.hline(10, 17, 5, c("floorwood", 3))

    # --- Prop A: Unrolled Parchment Scroll (left station, x=7..20, y=6..12) ---
    # Upper rolled scroll cylinder (y=6..7)
    cv.dot(6, 6, c("wood", 3))
    cv.dot(20, 6, c("wood", 2))
    cv.hline(7, 19, 6, c("cream", 6))
    cv.hline(7, 19, 7, c("cream", 3))
    cv.dot(7, 6, c("cream", 4))
    cv.dot(19, 6, c("cream", 4))
    # Flat vellum sheet body (x=8..18, y=8..11) — zero text/letters, pure diagram shading!
    cv.rect(8, 8, 18, 11, c("cream", 5))
    cv.vline(8, 8, 11, c("cream", 6))
    cv.vline(18, 8, 11, c("cream", 3))
    # Tiny geometric star/circle diagram dots (not letters)
    cv.dot(11, 9, c("cha", 4))
    cv.dot(12, 8, c("cha", 3))
    cv.dot(13, 9, c("cha", 4))
    cv.dot(12, 10, c("cha", 3))
    cv.dot(12, 9, c("yellow", 3))
    # Lower scroll curl & crimson wax seal
    cv.hline(7, 19, 12, c("cream", 6))
    cv.hline(8, 19, 13, c("wood", 3))
    cv.dot(7, 12, c("cream", 3))
    cv.dot(19, 12, c("cream", 3))
    # Crimson wax seal at bottom-right of scroll
    cv.rect(16, 10, 17, 11, c("red", 2))
    cv.dot(16, 10, c("red", 4))
    cv.dot(17, 12, c("red", 1))

    # --- Prop B: Brass Inkwell & Sweeping White Feather Quill (center, x=22..29, y=1..9) ---
    # Brass inkwell pot (x=22..25, y=6..9)
    cv.rect(22, 6, 25, 9, c("yellow", 1))
    cv.rect(22, 7, 24, 8, c("yellow", 3))
    cv.dot(22, 7, c("yellow", 5))
    cv.hline(23, 24, 6, c("ink", 0))  # dark ink reservoir
    cv.hline(22, 25, 9, c("orange", 1))
    # White feather quill arching diagonally up-right (24,6) -> (29,1)
    quill_rachis = [(24, 6), (25, 5), (26, 4), (27, 3), (28, 2), (29, 1)]
    for idx, (qx, qy) in enumerate(quill_rachis):
        cv.dot(qx, qy, c("yellow", 4) if idx == 0 else c("white", 6))
    # Upper-left sunlit feather vane
    for qx, qy in [(25, 4), (26, 3), (27, 2), (28, 1), (26, 2), (27, 1)]:
        cv.dot(qx, qy, c("white", 6))
    # Lower-right soft-shaded feather barbs
    for qx, qy in [(26, 5), (27, 4), (28, 3), (29, 2), (28, 4)]:
        cv.dot(qx, qy, c("coolwhite", 4))
    cv.dot(25, 6, c("coolwhite", 3))

    # --- Prop C: Thick Leather-Bound Spellbook (right station, x=29..41, y=5..12) ---
    # Shadow on desk
    cv.hline(30, 41, 12, c("wood", 2))
    cv.vline(41, 7, 12, c("wood", 2))
    # Burgundy leather upper cover (x=29..40, y=5..10)
    cv.rect(29, 5, 40, 10, c("maple", 1))
    cv.rect(30, 6, 39, 9, c("maple", 3))
    cv.hline(30, 38, 6, c("red", 3))
    # Raised spine bands on left (x=29..30)
    cv.vline(29, 5, 11, c("maple", 0))
    for sy in (6, 8, 10):
        cv.dot(30, sy, c("yellow", 3))
    # Brass corner clasps & central diamond emblem
    for bx, by in [(39, 6), (40, 6), (39, 9), (40, 9)]:
        cv.dot(bx, by, c("yellow", 4))
    cv.dot(35, 7, c("yellow", 5))
    cv.dot(34, 8, c("yellow", 3))
    cv.dot(36, 8, c("yellow", 3))
    cv.dot(35, 8, c("yellow", 4))
    # Cream page block thickness along front & right 3/4 edges
    cv.hline(30, 40, 10, c("cream", 5))
    cv.hline(30, 40, 11, c("cream", 3))
    cv.vline(40, 7, 10, c("cream", 4))
    cv.hline(29, 40, 12, c("maple", 0))

    # --- Desk Front Bullnose Edge & Twin Student Book Cubbies (y=14..19) ---
    cv.hline(3, 44, 14, c("wood", 2))
    cv.hline(4, 43, 14, c("cedar", 3))
    cv.hline(3, 44, 15, c("darkwood", 0))
    # Front oak apron & cubbies (x=5..42, y=16..19)
    cv.rect(5, 16, 42, 19, c("wood", 2))
    cv.hline(5, 42, 19, c("darkwood", 0))
    # Left cubby recess (x=7..21, y=16..18) + tucked book/scroll peek
    cv.rect(7, 16, 21, 18, c("darkwood", 1))
    cv.hline(7, 21, 16, c("darkwood", 0))
    cv.rect(9, 17, 13, 18, c("navy", 3))
    cv.hline(9, 13, 17, c("cream", 4))
    cv.rect(15, 17, 18, 18, c("cream", 4))
    # Center oak divider (x=22..25)
    cv.rect(22, 16, 25, 18, c("wood", 3))
    cv.vline(23, 16, 18, c("cedar", 3))
    # Right cubby recess (x=26..40, y=16..18) + tucked green tome
    cv.rect(26, 16, 40, 18, c("darkwood", 1))
    cv.hline(26, 40, 16, c("darkwood", 0))
    cv.rect(32, 17, 37, 18, c("green", 2))
    cv.hline(32, 37, 17, c("cream", 4))

    # --- Twin Oak Bench Seat Peeking Below/Front (x=6..41, y=20..30) ---
    # Bench top plane (y=20..24) with desk overhang shadow at y=20
    cv.rect(6, 20, 41, 25, c("darkwood", 0))
    cv.clear(6, 20)
    cv.clear(41, 20)
    cv.hline(7, 40, 20, c("wood", 2))
    cv.hline(7, 40, 21, c("cedar", 4))
    cv.hline(7, 40, 22, c("wood", 3))  # plank seam between twin bench slats
    cv.hline(7, 40, 23, c("cedar", 5))
    cv.hline(8, 39, 24, c("cedar", 6))  # bright sunlit front bevel
    # Cast-iron corner brackets on bench ends
    cv.vline(6, 21, 25, c("steel", 1))
    cv.vline(41, 21, 25, c("steel", 0))
    cv.dot(7, 22, c("steel", 3))
    cv.dot(40, 22, c("steel", 2))
    # Bench front lip
    cv.hline(7, 40, 25, c("wood", 2))
    cv.hline(6, 41, 26, c("darkwood", 0))

    # Three bench legs (left x=8..10, center x=23..24, right x=37..39) + iron stretcher
    cv.hline(9, 38, 28, c("steel", 1))
    for bx0, bx1 in [(8, 10), (23, 24), (37, 39)]:
        cv.rect(bx0, 26, bx1, 30, c("steel", 0))
        cv.vline(bx0, 26, 29, c("wood", 3))
        if bx1 > bx0 + 1:
            cv.vline(bx0 + 1, 26, 29, c("steel", 2))
        cv.hline(bx0 - 1, bx1 + 1, 30, c("steel", 1))

    return cv


# ==============================================================================
# 2. wz-v2-in-chalkboard-orrery.png (48x48, 3x3, north-wall prop)
# Arcane Classroom Slate Chalkboard & Brass Orrery — carved oak frame around
# dark slate board showing glowing chalk geometric star-chart/alchemy circles
# (NO text/letters!), flanked by a gleaming brass celestial armillary globe on stand.
# ==============================================================================
def build_chalkboard_orrery() -> Canvas:
    cv = Canvas(48, 48)

    # Soft ground shadows beneath chalkboard trestle feet & orrery pedestal
    cv.rect(3, 44, 9, 46, c("ink", 0))
    cv.rect(26, 44, 33, 46, c("ink", 0))
    cv.hline(8, 27, 44, c("ink", 1))
    cv.ellipse_fill(39.0, 44.5, 6.8, 2.5, c("ink", 0))

    # --- Standing Carved Oak Chalkboard (x=2..33, y=2..45) ---
    # Gothic carved oak crest pediment (x=11..24, y=2..5) + side finials
    cv.rect(15, 2, 20, 5, c("wood", 1))
    cv.rect(13, 3, 22, 5, c("wood", 2))
    cv.rect(11, 4, 24, 5, c("wood", 3))
    cv.hline(15, 19, 2, c("cedar", 4))
    cv.hline(13, 21, 3, c("cedar", 4))
    # Brass sunburst medallion in pediment center
    cv.rect(17, 3, 18, 4, c("yellow", 4))
    cv.dot(17, 3, c("yellow", 5))
    cv.dot(16, 4, c("yellow", 2))
    cv.dot(19, 4, c("yellow", 2))
    # Turned side finials at x=4..5 and x=30..31
    for fx in (4, 30):
        cv.rect(fx, 3, fx + 1, 5, c("wood", 1))
        cv.dot(fx, 3, c("yellow", 4))
        cv.dot(fx + 1, 3, c("yellow", 2))
        cv.dot(fx, 4, c("cedar", 4))

    # 3/4 Oak Top Cornice Molding (x=2..33, y=6..8) — clear 2px top plane!
    cv.rect(2, 6, 33, 8, c("darkwood", 0))
    cv.hline(3, 31, 6, c("cedar", 5))
    cv.hline(3, 32, 7, c("cedar", 4))
    cv.hline(3, 32, 8, c("wood", 2))
    cv.dot(33, 7, c("darkwood", 2))

    # Main Oak Frame & 3/4 Right Side Return (x=3..33, y=9..31)
    cv.rect(3, 9, 32, 31, c("wood", 1))
    cv.vline(33, 9, 31, c("darkwood", 1))  # 3/4 side thickness
    # Left lit oak stile (x=3..5) & right oak stile (x=30..32)
    cv.vline(3, 9, 31, c("darkwood", 0))
    cv.vline(4, 9, 31, c("cedar", 4))
    cv.vline(5, 9, 31, c("wood", 3))
    cv.vline(30, 9, 31, c("wood", 3))
    cv.vline(31, 9, 31, c("wood", 2))
    cv.vline(32, 9, 31, c("darkwood", 0))
    # Brass revolving pivot trunnions at mid-height
    cv.rect(2, 19, 3, 20, c("yellow", 3))
    cv.dot(2, 19, c("yellow", 5))
    cv.rect(32, 19, 33, 20, c("yellow", 2))

    # --- Dark Slate Chalkboard Surface (x=6..29, y=9..30) ---
    for y in range(9, 31):
        for x in range(6, 30):
            # Subtle slate stone & erased chalk dust variation
            d = (x * 5 + y * 7) % 13
            if y == 9 or x == 6:
                col = c("kuro", 0)
            elif d in (0, 1) and 11 <= x <= 25 and 12 <= y <= 27:
                col = c("kawara", 1)
            elif d == 2:
                col = c("kuro", 2)
            else:
                col = c("kuro", 1)
            cv.dot(x, y, col)

    # --- Glowing Chalk Geometric Star-Chart & Alchemy Circles (ZERO text/letters!) ---
    cx_b, cy_b = 17.5, 19.5
    # Outer celestial chalk ring (r = 8.3)
    cv.ellipse_ring(cx_b, cy_b, 8.6, 8.6, 7.6, 7.6, c("glass", 4))
    # Cardinal star ticks on outer ring
    for tx, ty in [(17, 11), (18, 11), (17, 28), (18, 28), (9, 19), (9, 20), (26, 19), (26, 20)]:
        cv.dot(tx, ty, c("coolwhite", 5))

    # Inscribed geometric hexagram (two intersecting equilateral triangles)
    # Upward triangle: (17, 12) -> (11, 24) -> (24, 24)
    cv.line(17, 12, 11, 24, c("glass", 6))
    cv.line(18, 12, 24, 24, c("glass", 5))
    cv.hline(11, 24, 24, c("glass", 5))
    # Downward triangle: (11, 15) -> (24, 15) -> (18, 27)
    cv.hline(11, 24, 15, c("cream", 5))
    cv.line(11, 15, 17, 27, c("cream", 5))
    cv.line(24, 15, 18, 27, c("cream", 4))

    # Inner golden alchemy circle (r = 4.0) + radiant 4-point star center
    cv.ellipse_ring(cx_b, cy_b, 4.3, 4.3, 3.3, 3.3, c("yellow", 4))
    cv.rect(17, 19, 18, 20, c("white", 6))
    for rx, ry in [(17, 18), (18, 21), (16, 19), (19, 20)]:
        cv.dot(rx, ry, c("yellow", 5))

    # Upper-left crescent moon diagram (x=8..10, y=11..13)
    for mx, my in [(9, 11), (8, 12), (9, 13), (8, 11), (8, 13)]:
        cv.dot(mx, my, c("cream", 6))
    # Upper-right ringed planet diagram (x=25..28, y=11..13)
    cv.rect(26, 11, 27, 12, c("teal", 5))
    cv.dot(25, 13, c("yellow", 4))
    cv.dot(28, 10, c("yellow", 4))
    # Lower-left orbital node & constellation line (pure dots + segment)
    cv.line(8, 26, 11, 28, c("glass", 4))
    cv.dot(8, 26, c("white", 6))
    cv.dot(11, 28, c("yellow", 5))

    # --- Protruding 3/4 Oak Chalk Tray Ledge (x=2..33, y=31..34) ---
    cv.rect(2, 31, 33, 34, c("darkwood", 0))
    cv.hline(3, 32, 31, c("cedar", 5))
    cv.hline(3, 32, 32, c("cedar", 4))
    cv.hline(3, 32, 33, c("wood", 2))
    # Chalk sticks & felt duster resting on the tray
    cv.hline(8, 10, 31, c("white", 6))
    cv.hline(12, 13, 31, c("glass", 6))
    cv.hline(15, 16, 31, c("yellow", 5))
    cv.rect(22, 30, 26, 31, c("wood", 4))
    cv.hline(22, 26, 31, c("kuro", 2))

    # --- Trestle Legs, Lower Stretcher & Splayed 3/4 T-Feet (y=35..45) ---
    # Lower oak stretcher bar (x=7..28, y=39..40)
    cv.hline(7, 28, 39, c("cedar", 3))
    cv.hline(7, 28, 40, c("wood", 1))
    for lx in (4, 28):
        cv.rect(lx, 35, lx + 3, 43, c("darkwood", 0))
        cv.vline(lx + 1, 35, 42, c("cedar", 4) if lx == 4 else c("wood", 3))
        cv.vline(lx + 2, 35, 42, c("wood", 3) if lx == 4 else c("wood", 2))
        # Splayed 3/4 T-foot base (y=43..45)
        cv.rect(lx - 1, 43, lx + 4, 45, c("darkwood", 0))
        cv.hline(lx, lx + 3, 43, c("cedar", 4))
        cv.hline(lx, lx + 3, 44, c("wood", 2))

    # --- Flanking Gleaming Brass Celestial Armillary Orrery on Stand (x=31..46, y=13..45) ---
    # 3/4 Elliptical Turned Walnut & Brass Base (cx=39.0, cy=43.0)
    cv.ellipse_fill(39.0, 43.2, 6.2, 2.5, c("darkwood", 0))
    cv.ellipse_fill(39.0, 42.8, 5.4, 2.0, c("wood", 2))
    cv.ellipse_fill(38.6, 42.4, 4.4, 1.5, c("cedar", 4))
    cv.ellipse_fill(39.0, 41.5, 3.0, 1.1, c("yellow", 2))
    cv.hline(37, 40, 41, c("yellow", 4))

    # Turned brass baluster column (x=38..40, y=31..41)
    cv.rect(38, 31, 40, 40, c("orange", 1))
    cv.vline(38, 31, 40, c("yellow", 4))
    cv.vline(39, 31, 40, c("yellow", 3))
    # Brass collar rings along stem
    for ry in (32, 36, 39):
        cv.hline(37, 41, ry, c("yellow", 2))
        cv.hline(38, 39, ry, c("yellow", 5))

    # Armillary Orrery Sphere (cx=39.0, cy=22.5, r=7.5)
    ox, oy = 39.0, 22.5
    # Back halves of inner tilted celestial rings (drawn behind sun)
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        # Ring A: tilted ecliptic ellipse
        rx1 = ox + 7.4 * math.cos(rad)
        ry1 = oy + 2.8 * math.sin(rad) - 1.8 * math.cos(rad)
        if math.sin(rad) < 0:
            cv.dot(round(rx1), round(ry1), c("yellow", 2))
        # Ring B: orthogonal colure ring
        rx2 = ox + 3.2 * math.cos(rad) + 1.5 * math.sin(rad)
        ry2 = oy + 6.8 * math.sin(rad)
        if math.cos(rad) > 0:
            cv.dot(round(rx2), round(ry2), c("orange", 2))

    # Tilted polar axis rod & top finial
    cv.line(36, 29, 42, 14, c("yellow", 3))
    cv.dot(42, 13, c("yellow", 5))
    cv.dot(42, 14, c("white", 6))

    # Outer brass meridian cradle ring
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        px = round(ox + 7.3 * math.cos(rad))
        py = round(oy + 7.3 * math.sin(rad))
        if math.cos(rad) + math.sin(rad) < -0.3:
            col = c("yellow", 5)
        elif math.cos(rad) + math.sin(rad) < 0.4:
            col = c("yellow", 3)
        else:
            col = c("orange", 2)
        cv.dot(px, py, col)

    # Central glowing golden Sun orb & tiny orbiting planets on brass arms
    cv.ellipse_fill(ox, oy, 2.4, 2.4, c("orange", 3))
    cv.ellipse_fill(ox - 0.3, oy - 0.3, 1.7, 1.7, c("yellow", 5))
    cv.dot(38, 21, c("white", 6))
    # Orbiting teal & sapphire planet beads
    cv.rect(34, 21, 35, 22, c("teal", 4))
    cv.dot(34, 21, c("teal", 5))
    cv.rect(43, 23, 44, 24, c("blue", 4))
    cv.dot(43, 23, c("white", 6))

    # Front halves of tilted ecliptic brass band (overlapping in front of Sun!)
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        rx1 = ox + 7.4 * math.cos(rad)
        ry1 = oy + 2.8 * math.sin(rad) - 1.8 * math.cos(rad)
        if math.sin(rad) >= 0:
            col = c("yellow", 5) if math.cos(rad) < 0 else c("yellow", 3)
            cv.dot(round(rx1), round(ry1), col)
            cv.dot(round(rx1), round(ry1) + 1, c("orange", 2))

    return cv


# ==============================================================================
# 3. wz-v2-in-divination-table.png (32x32, 2x2)
# Divination Classroom Draped Round Table — deep crimson/plum tasseled velvet
# tablecloth, glowing opal-cyan Crystal Ball on brass claw stand, tiny porcelain
# teacup, and round floor pouf cushions.
# ==============================================================================
def build_divination_table() -> Canvas:
    cv = Canvas(32, 32)

    # Floor shadows beneath poufs & draped table
    cv.ellipse_fill(6.5, 14.0, 5.2, 2.8, c("ink", 0))
    cv.ellipse_fill(15.0, 26.5, 11.2, 3.6, c("ink", 0))
    cv.ellipse_fill(25.5, 28.0, 5.4, 2.6, c("ink", 0))

    # --- Back-Left Round Plum Pouf Cushion (cx=6.5, cy=11.5) ---
    cv.ellipse_fill(6.5, 12.2, 4.9, 3.4, c("maple", 0))
    cv.ellipse_fill(6.5, 11.5, 4.4, 2.9, c("pink", 1))
    cv.ellipse_fill(6.0, 10.9, 3.4, 2.1, c("pink", 2))
    cv.ellipse_fill(5.5, 10.5, 2.0, 1.2, c("pink", 3))
    # Radial tuft creases & gold center button
    for px, py in [(4, 10), (8, 10), (4, 12), (8, 12)]:
        cv.dot(px, py, c("maple", 1))
    cv.dot(6, 11, c("yellow", 4))
    cv.hline(3, 9, 13, c("yellow", 2))

    # Turned darkwood center table foot peeking beneath velvet hem (x=13..17, y=26..28)
    cv.rect(13, 25, 17, 28, c("darkwood", 0))
    cv.vline(14, 26, 27, c("wood", 3))
    cv.vline(15, 26, 28, c("wood", 2))
    cv.hline(12, 18, 28, c("darkwood", 1))

    # --- Draped Crimson/Plum Velvet Skirt & Gold Tassels (x=4..26, y=12..26) ---
    for x in range(4, 27):
        dx = (x - 15.0) / 11.2
        hem_y = int(round(22.5 + 2.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        top_y = int(round(12.5 + 2.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        # Velvet vertical pleat shading
        fold = math.sin((x - 4) * 1.35)
        for y in range(top_y, hem_y + 1):
            if x in (4, 26):
                col = c("maple", 0)
            elif fold > 0.45 and x < 21:
                col = c("red", 2) if y < hem_y - 2 else c("maple", 3)
            elif fold > -0.25:
                col = c("maple", 2) if x < 18 else c("maple", 1)
            else:
                col = c("maple", 0) if x > 14 else c("maple", 1)
            cv.dot(x, y, col)

        # Woven gold brocade trim band & hanging gold tassels at hem
        cv.dot(x, hem_y, c("yellow", 3) if x < 19 else c("yellow", 2))
        if x % 2 == 0 and 5 <= x <= 25:
            cv.dot(x, hem_y + 1, c("yellow", 4) if x < 18 else c("yellow", 3))
            cv.dot(x, hem_y + 2, c("orange", 2))
        else:
            cv.dot(x, hem_y + 1, c("maple", 0))

    # --- 3/4 Elliptical Crimson/Plum Velvet Table Top (cx=15.0, cy=12.2, rx=11.2, ry=6.0) ---
    for y in range(6, 19):
        for x in range(4, 27):
            nx = (x - 15.0) / 11.2
            ny = (y - 12.2) / 6.0
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                r = math.sqrt(r2)
                if r > 0.90:
                    col = c("maple", 0) if ny > 0 else c("maple", 1)
                elif 0.76 <= r <= 0.86:
                    # Gold embroidered ring inset on tabletop
                    col = c("yellow", 4) if (nx + ny < 0 and (x + y) % 2 == 0) else c("yellow", 2)
                else:
                    # Soft cyan-lit glow around crystal ball + top-left warm sheen
                    dist_orb = math.hypot(x - 13.5, y - 11.5)
                    if dist_orb < 4.8:
                        col = c("pink", 2) if (x + y) % 2 == 0 else c("red", 2)
                    elif nx + ny < -0.25:
                        col = c("red", 2) if (x + y) % 3 != 0 else c("maple", 3)
                    elif nx + ny < 0.35:
                        col = c("maple", 2)
                    else:
                        col = c("maple", 1)
                cv.dot(x, y, col)

    # --- Prop A: Glowing Opal-Cyan Crystal Ball on Brass Claw Stand (cx=13.5, cy=8.0) ---
    # Three-pronged brass dragon-claw stand (x=10..17, y=11..13)
    cv.hline(11, 16, 12, c("orange", 2))
    cv.hline(12, 15, 11, c("yellow", 3))
    for cx_claw in (10, 13, 17):
        cv.dot(cx_claw, 12, c("yellow", 4))
        cv.dot(cx_claw, 13, c("orange", 2))
    cv.dot(14, 13, c("yellow", 5))

    # Glowing Opal-Cyan Crystal Ball (cx=13.5, cy=7.8, r=4.4 -> y=3..12, x=9..18)
    for y in range(3, 13):
        for x in range(9, 19):
            dx = (x - 13.5) / 4.4
            dy = (y - 7.8) / 4.4
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                r = math.sqrt(r2)
                if r > 0.84:
                    col = c("glass", 2) if dy < 0 else c("teal", 1)
                elif dx < -0.15 and dy < -0.15 and r < 0.65:
                    col = c("white", 6)
                elif math.sin(dx * 3.5 + dy * 2.5) > 0.35:
                    col = c("glass", 6) if r < 0.55 else c("teal", 5)
                elif (x + y) % 4 == 0 and r < 0.6:
                    col = c("pink", 5)  # opalescent shimmer!
                else:
                    col = c("teal", 4) if r < 0.65 else c("glass", 4)
                cv.dot(x, y, col)
    # Crisp hand-tuned specular highlight & inner mystic swirl
    cv.rect(11, 5, 12, 6, c("white", 6))
    cv.dot(15, 9, c("glass", 6))
    cv.dot(14, 10, c("teal", 5))

    # --- Prop B: Tiny Tessomancy Porcelain Teacup & Saucer (x=19..24, y=11..15) ---
    # Porcelain saucer
    cv.hline(19, 24, 14, c("coolwhite", 3))
    cv.hline(20, 23, 15, c("coolwhite", 1))
    cv.hline(20, 23, 14, c("white", 5))
    # Teacup body & tea-leaf reading interior
    cv.rect(20, 12, 23, 13, c("white", 5))
    cv.dot(20, 12, c("white", 6))
    cv.hline(21, 22, 12, c("soil", 1))  # dark tea leaves inside rim!
    cv.dot(20, 11, c("white", 6))
    cv.dot(23, 11, c("coolwhite", 4))
    cv.hline(21, 22, 11, c("coolwhite", 4))
    cv.dot(24, 12, c("white", 5))  # tiny dainty porcelain loop handle
    cv.dot(24, 13, c("coolwhite", 3))

    # --- Front-Right Tufted Crimson-Saffron Pouf Cushion (cx=25.2, cy=24.8) ---
    cv.ellipse_fill(25.2, 25.6, 5.2, 3.6, c("maple", 0))
    cv.ellipse_fill(25.2, 24.8, 4.7, 3.1, c("red", 2))
    cv.ellipse_fill(24.6, 24.1, 3.7, 2.2, c("rooftile", 4))
    cv.ellipse_fill(24.0, 23.6, 2.2, 1.3, c("rooftile", 5))
    # Pleated silk seams, gold cord piping & button tuft
    for px, py in [(22, 23), (28, 23), (22, 26), (28, 26), (25, 22), (25, 27)]:
        cv.dot(px, py, c("red", 1))
    cv.rect(24, 24, 25, 24, c("yellow", 5))
    cv.hline(21, 29, 26, c("yellow", 3))

    return cv


# ==============================================================================
# 4. wz-v2-in-boggart-wardrobe.png (32x48, 2x3, north-wall prop)
# Ornate Gothic Mirrored Boggart Wardrobe — tall carved walnut armoire with
# arched bevelled mirror door, ornate brass keyhole escutcheon, carved crest
# pediment, and cabriole claw feet.
# ==============================================================================
def build_boggart_wardrobe() -> Canvas:
    cv = Canvas(32, 48)

    # Soft ground shadow under arched apron & cabriole claw feet
    cv.ellipse_fill(16.0, 45.2, 12.5, 2.3, c("ink", 0))
    cv.rect(6, 43, 25, 45, c("ink", 1))

    # Rear walnut feet peeking in 3/4 perspective
    cv.rect(8, 42, 9, 44, c("darkwood", 1))
    cv.rect(22, 42, 23, 44, c("darkwood", 1))

    # --- Carved Gothic Crest Pediment & Corner Finials (y=1..7) ---
    # Corner finials (x=4..5 and x=26..27, y=3..6)
    for fx in (4, 26):
        cv.rect(fx, 4, fx + 1, 6, c("darkwood", 0))
        cv.dot(fx, 3, c("wood", 4) if fx == 4 else c("wood", 3))
        cv.dot(fx, 4, c("cedar", 4))
        cv.dot(fx + 1, 5, c("wood", 2))

    # Visible 3/4 Sloped Walnut Armoire Roof Plane (x=4..27, y=5..8)
    cv.rect(4, 5, 27, 8, c("darkwood", 1))
    cv.hline(5, 26, 5, c("wood", 2))
    cv.hline(5, 26, 6, c("wood", 4))
    cv.hline(4, 26, 7, c("cedar", 3))

    # Ornate Gothic Scrolled Crest Pediment rising at front-center (x=9..22, y=1..7)
    crest_rows = [
        (14, 17, 1),
        (12, 19, 2),
        (11, 20, 3),
        (9, 22, 4),
        (8, 23, 5),
        (8, 23, 6),
    ]
    for x0, x1, y in crest_rows:
        cv.hline(x0, x1, y, c("darkwood", 0))
        if x1 - x0 >= 3:
            cv.hline(x0 + 1, x1 - 1, y, c("wood", 3) if y <= 3 else c("wood", 4))
    # Carved scroll highlights & gilt brass crest medallion
    cv.dot(15, 1, c("cedar", 5))
    cv.hline(12, 14, 3, c("cedar", 4))
    cv.hline(17, 19, 3, c("wood", 3))
    cv.dot(10, 5, c("cedar", 4))
    cv.dot(21, 5, c("wood", 3))
    cv.rect(15, 3, 16, 5, c("yellow", 4))
    cv.dot(15, 3, c("yellow", 5))
    cv.dot(16, 5, c("orange", 2))

    # Flared Molded Cornice Overhang (x=2..29, y=8..10)
    cv.rect(2, 8, 29, 10, c("darkwood", 0))
    cv.hline(3, 27, 8, c("cedar", 5))
    cv.hline(3, 28, 9, c("wood", 3))
    # Dentil carving along y=10
    for x in range(4, 28):
        cv.dot(x, 10, c("wood", 2) if x % 2 == 0 else c("darkwood", 1))

    # --- Main Carved Walnut Armoire Case (x=4..27, y=11..40) ---
    cv.rect(4, 11, 27, 40, c("darkwood", 0))
    # Left fluted walnut pilaster (x=4..6)
    cv.vline(4, 11, 39, c("darkwood", 1))
    cv.vline(5, 11, 39, c("cedar", 4))
    cv.vline(6, 11, 39, c("wood", 2))
    # Right walnut pilaster + 3/4 right-side case bevel (x=25..27)
    cv.vline(25, 11, 39, c("wood", 3))
    cv.vline(26, 11, 39, c("darkwood", 2))
    cv.vline(27, 11, 39, c("darkwood", 0))
    # Carved rosette capitals on pilasters (y=12..13)
    cv.dot(5, 12, c("cedar", 5))
    cv.dot(25, 12, c("cedar", 3))

    # Walnut Door Panel Surround (x=7..24, y=11..34)
    cv.rect(7, 11, 24, 34, c("wood", 3))
    cv.hline(7, 24, 11, c("darkwood", 1))
    cv.vline(7, 11, 34, c("wood", 2))
    cv.vline(8, 12, 33, c("cedar", 3))
    cv.vline(24, 11, 34, c("darkwood", 1))

    # Brass barrel hinges on left door stile (x=7, y=15..16 and y=29..30)
    for hy in (15, 29):
        cv.vline(7, hy, hy + 1, c("yellow", 4))
        cv.dot(7, hy, c("yellow", 5))

    # --- Gothic Arched Bevelled Mirror (x=9..21, y=13..33) ---
    def mirror_bounds(y: int) -> tuple[int, int] | None:
        if y < 13 or y > 33:
            return None
        if y == 13:
            return (13, 17)
        if y == 14:
            return (11, 19)
        if y == 15:
            return (10, 20)
        return (9, 21)

    # Outer carved walnut arch molding around mirror
    for y in range(12, 35):
        b = mirror_bounds(y)
        if b is None and y == 12:
            cv.hline(13, 17, 12, c("darkwood", 1))
        elif b is not None:
            x0, x1 = b
            cv.dot(x0 - 1, y, c("darkwood", 1))
            cv.dot(x1 + 1, y, c("cedar", 3) if y > 16 else c("wood", 2))
    cv.hline(9, 21, 34, c("cedar", 3))

    # Fill bevelled mirror glass (1px silvered bevel + reflective slate-cyan glass)
    for y in range(13, 34):
        b = mirror_bounds(y)
        if not b:
            continue
        x0, x1 = b
        for x in range(x0, x1 + 1):
            is_bevel = (
                x == x0
                or x == x1
                or y == 33
                or mirror_bounds(y - 1) is None
                or x < mirror_bounds(y - 1)[0]  # type: ignore[index]
                or x > mirror_bounds(y - 1)[1]  # type: ignore[index]
            )
            if is_bevel:
                # Crisp bevelled glass facet!
                col = c("coolwhite", 4) if (x <= (x0 + x1) // 2 and y < 31) else c("kawara", 3)
            else:
                # Diagonal specular reflections + subtle shadowy Boggart silhouette low inside
                diag = x + y
                if diag in (26, 27, 34):
                    col = c("white", 6) if diag == 26 else c("coolwhite", 5)
                elif diag in (28, 35, 36):
                    col = c("glass", 5)
                elif 13 <= x <= 18 and 24 <= y <= 32 and ((x - 15.5) ** 2 / 7 + (y - 29) ** 2 / 25 <= 1.0):
                    # Subtle eerie shadowy mist inside the Boggart mirror
                    col = c("ink", 1) if y > 27 else c("kawara", 1)
                else:
                    col = c("glass", 3) if y < 22 else c("kawara", 2)
            cv.dot(x, y, col)

    # --- Ornate Brass Keyhole Escutcheon & Handle on Right Door Stile (x=21..23, y=22..27) ---
    cv.rect(22, 22, 23, 27, c("yellow", 3))
    cv.dot(22, 22, c("yellow", 5))
    cv.dot(23, 27, c("orange", 2))
    cv.dot(21, 24, c("white", 6))    # gleaming brass handle knob
    cv.dot(21, 25, c("yellow", 4))
    cv.vline(22, 25, 26, c("darkwood", 0))  # distinct keyhole slot!

    # --- Lower Carved Base Drawer (x=7..24, y=35..39) ---
    cv.hline(5, 26, 35, c("darkwood", 0))
    cv.rect(7, 36, 24, 39, c("wood", 2))
    cv.rect(8, 36, 23, 38, c("wood", 3))
    cv.hline(8, 22, 36, c("cedar", 4))
    # Twin brass bail pulls
    for px in (11, 19):
        cv.hline(px, px + 1, 37, c("yellow", 5))
        cv.hline(px, px + 1, 38, c("orange", 2))

    # --- Scalloped Apron & Cabriole Claw Feet (y=40..46) ---
    cv.hline(3, 28, 40, c("cedar", 4))
    cv.hline(4, 27, 41, c("wood", 2))
    # Central carved shell ornament on scalloped skirt (x=13..18, y=41..42)
    cv.hline(13, 18, 42, c("darkwood", 0))
    cv.hline(14, 17, 41, c("cedar", 4))
    cv.dot(15, 42, c("wood", 4))
    cv.dot(16, 42, c("wood", 3))

    # Left cabriole claw-and-ball foot (x=3..7, y=41..46)
    cv.rect(3, 41, 7, 43, c("darkwood", 0))
    cv.rect(4, 41, 6, 43, c("wood", 4))
    cv.dot(4, 41, c("cedar", 5))
    cv.rect(3, 44, 6, 46, c("darkwood", 0))
    cv.vline(4, 44, 45, c("wood", 4))
    cv.dot(3, 46, c("yellow", 3))  # claw-and-ball brass/amber accent
    cv.dot(5, 46, c("wood", 3))

    # Right cabriole claw-and-ball foot (x=24..28, y=41..46)
    cv.rect(24, 41, 28, 43, c("darkwood", 0))
    cv.rect(25, 41, 27, 43, c("wood", 3))
    cv.dot(25, 41, c("cedar", 4))
    cv.rect(25, 44, 28, 46, c("darkwood", 0))
    cv.vline(26, 44, 45, c("wood", 3))
    cv.dot(26, 46, c("wood", 2))
    cv.dot(28, 46, c("yellow", 2))

    return cv


# ==============================================================================
# 5. wz-v2-in-library-reading.png (48x32, 3x2)
# Hogwarts Library Reading Table — rich dark-oak study table topped with two
# emerald-glass shaded brass banker's lamps, open illuminated folio tome, and
# stacked spellbooks.
# ==============================================================================
def build_library_reading() -> Canvas:
    cv = Canvas(48, 32)

    # Soft ground shadows beneath table legs & stretcher
    cv.hline(4, 43, 30, c("ink", 0))
    cv.rect(6, 28, 41, 29, c("ink", 1))

    # Rear 3/4 dark-oak legs & carved H-stretcher bar (y=22..28)
    for rlx in (11, 35):
        cv.rect(rlx, 22, rlx + 2, 27, c("darkwood", 0))
        cv.vline(rlx + 1, 23, 26, c("darkwood", 3))
    cv.hline(7, 40, 26, c("darkwood", 2))
    cv.hline(7, 40, 27, c("darkwood", 0))

    # --- Rich Dark-Oak Study Tabletop (x=3..44, y=6..18 -> 13px tall, ~52% of table!) ---
    cv.rect(3, 6, 44, 18, c("darkwood", 0))
    cv.clear(3, 6)
    cv.clear(44, 6)
    cv.hline(4, 43, 6, c("darkwood", 2))
    cv.vline(3, 7, 17, c("darkwood", 2))

    # Mitered dark-oak outer tabletop frame
    for y in range(7, 18):
        for x in range(4, 44):
            col = c("wood", 3) if (x + y * 2) % 5 != 0 else c("darkwood", 4)
            if x > 38 or y == 17:
                col = c("darkwood", 4) if x <= 40 else c("darkwood", 3)
            cv.dot(x, y, col)
    cv.hline(4, 41, 7, c("cedar", 4))
    cv.vline(4, 7, 16, c("cedar", 4))

    # Inset tooled burgundy-walnut leather study surface (x=6..41, y=8..16)
    for y in range(8, 17):
        for x in range(6, 42):
            # Warm golden light pools radiating beneath the two banker's lamps!
            d_left = math.hypot(x - 13.0, y - 10.5)
            d_right = math.hypot(x - 34.0, y - 10.5)
            d_min = min(d_left, d_right)
            if d_min < 4.5:
                col = c("floorwood", 4) if (x + y) % 2 == 0 else c("cedar", 4)
            elif d_min < 7.2:
                col = c("cha", 4) if (x + y) % 2 == 0 else c("wood", 3)
            else:
                col = c("cha", 2) if (x + y) % 3 != 0 else c("darkwood", 3)
            cv.dot(x, y, col)
    # Subtle blind-tooled border around leather inset
    cv.hline(6, 41, 8, c("darkwood", 2))
    cv.hline(6, 41, 16, c("wood", 4))

    # --- Molded Bullnose Edge, Gothic Apron & Front Turned Legs (y=19..30) ---
    cv.hline(3, 44, 19, c("wood", 3))
    cv.hline(4, 42, 19, c("cedar", 3))
    cv.hline(3, 44, 20, c("darkwood", 0))
    # Carved gothic apron (x=5..42, y=21..22)
    cv.rect(5, 21, 42, 22, c("darkwood", 2))
    cv.hline(5, 42, 22, c("darkwood", 0))
    for rx in range(10, 39, 6):
        cv.hline(rx, rx + 3, 21, c("darkwood", 4))
    # Brass rosette studs on leg blocks & center apron
    for bx in (6, 23, 24, 40):
        cv.dot(bx, 21, c("yellow", 4))

    # Heavy turned dark-oak front legs (x=5..8 and x=39..42, y=23..30)
    for lx in (5, 39):
        cv.rect(lx, 23, lx + 3, 30, c("darkwood", 0))
        cv.vline(lx + 1, 23, 28, c("wood", 4) if lx == 5 else c("wood", 3))
        cv.vline(lx + 2, 23, 28, c("darkwood", 4) if lx == 5 else c("darkwood", 3))
        cv.hline(lx, lx + 3, 25, c("darkwood", 1))  # turned ring groove
        # Brass ferrule feet at y=29..30
        cv.hline(lx + 1, lx + 2, 29, c("yellow", 4))
        cv.hline(lx, lx + 3, 30, c("yellow", 2))

    # --- Prop A: Stacked Spellbooks (back-left x=5..10, y=11..16 & front-right x=36..42, y=11..17) ---
    # Left stack: sapphire grimoire under crimson spellbook
    cv.rect(5, 13, 10, 16, c("navy", 1))
    cv.hline(5, 9, 13, c("blue", 4))
    cv.hline(6, 10, 15, c("cream", 5))
    cv.rect(6, 11, 10, 13, c("maple", 2))
    cv.hline(6, 9, 11, c("red", 3))
    cv.hline(7, 10, 12, c("cream", 5))
    cv.dot(8, 11, c("yellow", 4))

    # Right stack: forest-green herbology tome + golden-brown ledger
    cv.rect(36, 13, 42, 17, c("green", 0))
    cv.rect(37, 13, 41, 15, c("green", 2))
    cv.hline(37, 41, 13, c("green", 4))
    cv.hline(37, 41, 16, c("cream", 5))
    cv.rect(37, 11, 41, 13, c("cha", 2))
    cv.hline(37, 40, 11, c("floorwood", 4))
    cv.hline(38, 41, 12, c("cream", 5))
    cv.dot(39, 11, c("yellow", 4))

    # --- Prop B: Two Emerald-Glass Shaded Brass Banker's Lamps (x=9..17 & x=30..38, y=2..11) ---
    for lx in (9, 30):
        # Weighted round brass base (x=lx+2..lx+5, y=9..11)
        cv.rect(lx + 2, 9, lx + 5, 11, c("orange", 2))
        cv.hline(lx + 2, lx + 5, 10, c("yellow", 3))
        cv.hline(lx + 3, lx + 4, 9, c("yellow", 5))
        # Brass neck & yoke arms (y=6..9)
        cv.vline(lx + 3, 6, 9, c("yellow", 4))
        cv.vline(lx + 4, 6, 9, c("orange", 2))
        # Warm incandescent light peeking along bottom of shade (y=6..7)
        cv.hline(lx + 1, lx + 6, 7, c("yellow", 5))
        cv.hline(lx + 2, lx + 5, 7, c("white", 6))
        # Oblong rounded emerald-green cased-glass shade (x=lx..lx+7, y=2..6)
        cv.rect(lx + 1, 2, lx + 6, 6, c("green", 0))
        cv.vline(lx, 3, 5, c("yellow", 3))      # left brass end-cap
        cv.vline(lx + 7, 3, 5, c("yellow", 2))  # right brass end-cap
        cv.hline(lx + 2, lx + 5, 2, c("green", 1))
        cv.hline(lx + 1, lx + 6, 3, c("green", 4))
        cv.hline(lx + 2, lx + 4, 3, c("green", 5))  # glossy glass highlight
        cv.dot(lx + 2, 3, c("white", 6))
        cv.hline(lx + 1, lx + 6, 4, c("green", 3))
        cv.hline(lx + 1, lx + 6, 5, c("green", 2))
        cv.hline(lx + 1, lx + 6, 6, c("yellow", 3))  # brass shade rim

    # --- Prop C: Open Illuminated Folio Tome (center, x=17..30, y=9..17) ---
    # Leather cover border & brass corner clasps
    cv.rect(17, 9, 30, 17, c("maple", 1))
    for bx, by in [(17, 9), (30, 9), (17, 17), (30, 17)]:
        cv.dot(bx, by, c("yellow", 4))
    # Double-page vellum spread (x=18..29, y=9..15) + page block thickness (y=16)
    cv.rect(18, 9, 23, 15, c("cream", 6))
    cv.rect(24, 9, 29, 15, c("cream", 5))
    cv.hline(18, 29, 16, c("cream", 3))
    cv.vline(23, 9, 16, c("cream", 3))
    cv.vline(24, 9, 16, c("cream", 2))  # central spine gutter
    # Left page gilded celestial miniature (NO text/letters!)
    cv.rect(19, 10, 21, 12, c("blue", 3))
    cv.dot(20, 11, c("yellow", 5))
    cv.hline(19, 22, 14, c("cream", 4))
    # Right page botanical/crest illumination (NO text/letters!)
    cv.rect(26, 10, 28, 12, c("red", 3))
    cv.dot(27, 11, c("yellow", 5))
    cv.dot(27, 12, c("green", 3))
    cv.hline(25, 28, 14, c("cream", 4))
    # Hanging crimson silk ribbon bookmark draping over front edge of table!
    cv.vline(24, 16, 20, c("red", 3))
    cv.dot(24, 20, c("yellow", 4))
    cv.dot(25, 18, c("darkwood", 0))

    return cv


# ==============================================================================
# 6. wz-v2-in-infirmary-bed.png (32x48, 2x3)
# Hospital Wing Iron-Frame Sickbed — white-enameled wrought-iron headboard &
# footboard with brass finials, crisp folded white linen sheets, plump pillow,
# and warm wool blanket trim at foot.
# ==============================================================================
def build_infirmary_bed() -> Canvas:
    cv = Canvas(32, 48)

    # Soft floor shadow under iron bedframe & casters
    cv.rect(5, 43, 27, 45, c("ink", 0))
    cv.rect(6, 42, 26, 44, c("ink", 1))
    cv.vline(28, 15, 44, c("ink", 0))

    # --- Arched White-Enameled Wrought-Iron Headboard (North, x=4..27, y=2..14) ---
    # Rear corner iron posts (x=4..5 and x=26..27, y=4..15) + gleaming brass finials (y=2..3)
    for px in (4, 26):
        cv.rect(px, 2, px + 1, 3, c("yellow", 3))
        cv.dot(px, 2, c("white", 6))
        cv.dot(px + 1, 2, c("yellow", 5))
        cv.dot(px + 1, 3, c("orange", 2))
        cv.rect(px, 4, px + 1, 15, c("coolwhite", 0))
        cv.vline(px, 4, 14, c("white", 6) if px == 4 else c("white", 5))
        cv.vline(px + 1, 4, 14, c("coolwhite", 3) if px == 4 else c("coolwhite", 2))

    # Arched white-enameled top headboard rail (x=6..25, y=3..6)
    for x in range(6, 26):
        arch_y = 3 if 11 <= x <= 20 else (4 if 8 <= x <= 23 else 5)
        cv.dot(x, arch_y - 1, c("coolwhite", 0))
        cv.dot(x, arch_y, c("white", 6))
        cv.dot(x, arch_y + 1, c("coolwhite", 3))
    # Lower headboard cross-rail (y=11)
    cv.hline(6, 25, 11, c("coolwhite", 2))

    # Vertical white-enameled iron spindles with brass ring collars (open air between!)
    for sx in (8, 11, 14, 17, 20, 23):
        top_sy = 4 if 11 <= sx <= 20 else 5
        cv.vline(sx, top_sy + 1, 11, c("coolwhite", 4))
        cv.dot(sx, 7, c("yellow", 4))

    # --- Plump White Cotton Pillow (x=7..24, y=8..15) ---
    cv.rect(7, 8, 24, 15, c("coolwhite", 1))
    cv.clear(7, 8)
    cv.clear(24, 8)
    cv.rect(8, 9, 23, 14, c("white", 5))
    cv.rect(9, 9, 21, 12, c("white", 6))
    # Gentle center head-cushion dimple & bottom tuck crease
    cv.hline(13, 18, 11, c("coolwhite", 4))
    cv.hline(12, 19, 12, c("white", 4))
    cv.hline(8, 23, 14, c("coolwhite", 3))

    # --- Crisp Folded White Linen Mattress Top Plane (x=5..26, y=15..36) ---
    cv.rect(5, 15, 26, 38, c("coolwhite", 0))
    # Turned-back crisp white top-sheet cuff collar (y=15..19)
    cv.rect(6, 15, 25, 18, c("white", 6))
    cv.vline(25, 15, 18, c("white", 4))
    cv.hline(6, 25, 19, c("coolwhite", 2))  # crisp fold shadow line!
    cv.hline(6, 24, 18, c("white", 5))

    # Smooth hospital-white sheet body (y=20..28) with crisp press creases
    for y in range(20, 29):
        for x in range(6, 26):
            if x == 25:
                col = c("coolwhite", 3)  # 3/4 side mattress bevel
            elif x >= 23:
                col = c("white", 4)
            elif y in (23, 26) and 8 <= x <= 23:
                col = c("white", 4)
            else:
                col = c("white", 6) if x < 18 else c("white", 5)
            cv.dot(x, y, col)

    # --- Warm Folded Wool Blanket Trim at Foot (x=5..26, y=28..36) ---
    # Cozy cream-camel wool throw with Hogwarts infirmary crimson & gold bands
    cv.hline(6, 25, 28, c("cream", 3))
    cv.hline(6, 25, 29, c("cream", 6))
    cv.hline(6, 25, 30, c("red", 3))     # crimson wool stripe
    cv.hline(6, 25, 31, c("yellow", 4))  # warm gold pinstripe
    cv.hline(6, 25, 32, c("cream", 5))
    cv.hline(6, 25, 33, c("cream", 4))
    cv.hline(6, 25, 34, c("red", 2))     # lower crimson stripe
    cv.hline(6, 25, 35, c("cream", 3))
    # Side drape of wool blanket down left & right mattress edges
    for y in range(29, 37):
        cv.dot(5, y, c("red", 2) if y in (30, 34) else c("cream", 4))
        cv.dot(26, y, c("red", 1) if y in (30, 34) else c("cream", 2))

    # Tucked mattress front apron & steel bedframe rail (y=36..41)
    cv.rect(6, 36, 25, 39, c("coolwhite", 3))
    cv.hline(6, 25, 36, c("white", 5))
    cv.hline(6, 25, 40, c("steel", 2))

    # --- White-Enameled Wrought-Iron Footboard & Caster Legs (South, x=4..27, y=31..46) ---
    # Front corner iron posts (x=4..5 and x=26..27, y=33..45) + gleaming brass finials (y=31..32)
    for px in (4, 26):
        cv.rect(px, 31, px + 1, 32, c("yellow", 3))
        cv.dot(px, 31, c("white", 6))
        cv.dot(px + 1, 31, c("yellow", 5))
        cv.dot(px + 1, 32, c("orange", 2))
        cv.rect(px, 33, px + 1, 45, c("coolwhite", 0))
        cv.vline(px, 33, 44, c("white", 6) if px == 4 else c("white", 5))
        cv.vline(px + 1, 33, 44, c("coolwhite", 3) if px == 4 else c("coolwhite", 2))
        # Rolling hospital caster wheels at y=45..46
        cv.rect(px, 45, px + 1, 46, c("steel", 1))
        cv.dot(px, 45, c("yellow", 3))
        cv.dot(px, 46, c("steel", 4))

    # Footboard arched/straight top rail (y=33..34) & lower rail (y=41..42)
    cv.hline(6, 25, 33, c("coolwhite", 0))
    cv.hline(6, 25, 34, c("white", 6))
    cv.hline(6, 25, 35, c("coolwhite", 3))
    cv.hline(6, 25, 41, c("white", 5))
    cv.hline(6, 25, 42, c("coolwhite", 0))

    # Footboard vertical iron spindles (x=8, 11, 14, 17, 20, 23, y=36..40)
    # Notice wool blanket & white linen remain visible between the spindles!
    for sx in (8, 11, 14, 17, 20, 23):
        cv.vline(sx, 36, 40, c("white", 5))
        cv.dot(sx, 38, c("yellow", 4))  # brass spindle ring

    return cv


# ==============================================================================
# 7. wz-v2-in-folding-screen.png (48x32, 3x2)
# Hospital Wing Three-Panel Privacy Folding Screen — brass-hinged wooden frame
# with pleated cream linen panels and subtle gold star/cross embroidery motif.
# ==============================================================================
def build_folding_screen() -> Canvas:
    cv = Canvas(48, 32)

    def panel_y_top(x: int) -> int:
        # Crisp 3D zig-zag concertina:
        # Panel 1 (4..17): slopes UP-RIGHT  y=6 -> y=2  (sunlit front-left face)
        # Panel 2 (18..30): slopes DOWN-RIGHT y=2 -> y=7 (angled shadow face)
        # Panel 3 (31..43): slopes UP-RIGHT  y=7 -> y=3  (sunlit front-left face)
        if x <= 17:
            return int(round(6.0 - (x - 4) * 4.0 / 13.0))
        if x <= 30:
            return int(round(2.0 + (x - 18) * 5.0 / 12.0))
        return int(round(7.0 - (x - 31) * 4.0 / 12.0))

    # Zig-zag ground contact shadow underneath the 3 angled panels
    for x in range(4, 45):
        yb = panel_y_top(x) + 21
        cv.dot(x, min(31, yb + 2), c("ink", 1))
        cv.dot(x, min(31, yb + 3), c("ink", 0))

    # Draw the 3 panels across x=4..43
    stile_cols = {4, 5, 16, 17, 18, 30, 31, 42, 43}
    for x in range(4, 44):
        yt = panel_y_top(x)
        yb = yt + 21
        in_p2 = 18 <= x <= 30

        # 3/4 Top Wooden Rail Bevel (2px visible top plane!)
        cv.dot(x, yt, c("wood", 0))
        cv.dot(x, yt + 1, c("cedar", 4) if in_p2 else c("cedar", 6))
        cv.dot(x, yt + 2, c("wood", 2) if in_p2 else c("wood", 4))

        # Lower wooden kick-rail (yb-1 .. yb)
        cv.dot(x, yb - 2, c("wood", 1) if in_p2 else c("wood", 2))
        cv.dot(x, yb - 1, c("cedar", 3) if in_p2 else c("cedar", 4))
        cv.dot(x, yb, c("darkwood", 0))

        if x in stile_cols:
            # Vertical wooden stile posts
            is_outer = x in (4, 43)
            for y in range(yt + 2, yb):
                if is_outer:
                    cv.dot(x, y, c("darkwood", 0))
                elif x in (17, 30):
                    cv.dot(x, y, c("darkwood", 1))  # fold crease line
                else:
                    cv.dot(x, y, c("wood", 2) if in_p2 else c("wood", 4))
        else:
            # Pleated Cream Linen Interior (yt+3 .. yb-3)
            cv.dot(x, yt + 3, c("wood", 1) if in_p2 else c("wood", 2))  # inner frame shadow
            for y in range(yt + 4, yb - 2):
                if in_p2:
                    # Shadowed angled middle panel -> clear 3D concertina read!
                    pleat = (x - 19) % 3
                    col = c("cream", 4) if pleat == 0 else (c("cream", 3) if pleat == 1 else c("kinari", 2))
                else:
                    # Sunlit outer panels 1 & 3
                    pleat = x % 3
                    col = c("cream", 6) if pleat == 0 else (c("cream", 5) if pleat == 1 else c("cream", 4))

                # Subtle horizontal woven gold pinstripe bands near top & bottom of linen
                if y in (yt + 5, yb - 4):
                    col = c("yellow", 3) if in_p2 else c("yellow", 4)
                cv.dot(x, y, col)

    # Turned wooden stile feet & brass finial caps at the 4 stile hinges/ends
    for sx0, sx1 in [(4, 5), (17, 18), (30, 31), (42, 43)]:
        yt = min(panel_y_top(sx0), panel_y_top(sx1))
        yb = max(panel_y_top(sx0), panel_y_top(sx1)) + 21
        # Brass finial knob on top of stile
        cv.dot(sx0, max(0, yt - 1), c("yellow", 5))
        cv.dot(sx1, max(0, yt - 1), c("yellow", 3))
        # Wooden foot post & brass ferrule cap below bottom rail
        for fy in range(yb + 1, min(31, yb + 3)):
            cv.dot(sx0, fy, c("wood", 3))
            cv.dot(sx1, fy, c("darkwood", 0))
        cv.dot(sx0, min(31, yb + 3), c("yellow", 4))
        cv.dot(sx1, min(31, yb + 3), c("orange", 2))

    # Double-acting gleaming brass hinges bridging fold joints (x=17..18 and x=30..31)
    for hx in (17, 30):
        yt = panel_y_top(hx)
        for hy in (yt + 6, yt + 16):
            cv.rect(hx, hy, hx + 1, hy + 1, c("yellow", 4))
            cv.dot(hx, hy, c("white", 6))
            cv.dot(hx + 1, hy + 1, c("orange", 2))

    # --- Subtle Gold Star / Infirmary Cross Embroidery Motif on Each of the 3 Panels ---
    for pcx, in_p2 in [(10, False), (24, True), (36, False)]:
        pcy = panel_y_top(pcx) + 12
        gold_hi = c("yellow", 4) if in_p2 else c("yellow", 5)
        gold_mid = c("yellow", 2) if in_p2 else c("yellow", 3)
        acc = c("red", 2) if in_p2 else c("red", 3)
        # 4-point embroidered star/cross (5x5)
        cv.dot(pcx, pcy, c("white", 6) if not in_p2 else gold_hi)
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            cv.dot(pcx + dx, pcy + dy, gold_hi)
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            cv.dot(pcx + dx, pcy + dy, gold_mid)
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            cv.dot(pcx + dx, pcy + dy, acc)

    return cv


# ==============================================================================
# 8. wz-v2-in-herb-planter.png (48x32, 3x2)
# Herbology Greenhouse Raised Brick Planter Bed — warm terracotta brick trough
# filled with rich dark soil, lush magical emerald fronds, glowing amber
# puffapod buds, and curling vines.
# ==============================================================================
def build_herb_planter() -> Canvas:
    cv = Canvas(48, 32)

    # Soft greenhouse floor contact shadow
    cv.hline(4, 44, 30, c("ink", 0))
    cv.hline(3, 44, 29, c("stone", 0))

    # --- Raised Terracotta Brick Trough (x=3..44, y=10..29) ---
    # 3/4 Brick Coping Rim (x=3..44, y=10..19 -> 10px deep top plane!)
    cv.rect(3, 10, 44, 19, c("brick", 0))
    cv.clear(3, 10)
    cv.clear(44, 10)

    # Coping rim sunlit terracotta bricks (back y=10..11, sides x=3..5 & 42..44, front y=17..19)
    for y in range(10, 20):
        for x in range(3, 45):
            if (x == 3 and y == 10) or (x == 44 and y == 10):
                continue
            if x in (3, 44) or y == 10:
                cv.dot(x, y, c("brick", 1) if y == 10 else c("brick", 0))
                continue
            # Mortar joints on coping bricks
            is_mortar = (y in (10, 11, 17, 18) and x % 6 == 0) or (x in (4, 5, 42, 43) and y % 4 == 0)
            if is_mortar:
                col = c("stone", 4) if y < 18 else c("stone", 3)
            elif x > 40:
                col = c("brick", 4)
            elif y in (10, 11, 17):
                col = c("brick", 6) if (x // 6) % 2 == 0 else c("rooftile", 5)
            else:
                col = c("brick", 5) if (x // 6) % 2 == 0 else c("aka", 5)
            cv.dot(x, y, col)
    cv.hline(4, 43, 19, c("brick", 2))  # front coping lip edge

    # Inner back brick wall shadow & Rich Dark Greenhouse Soil (x=6..41, y=12..16)
    cv.hline(6, 41, 12, c("brick", 1))
    for y in range(13, 17):
        for x in range(6, 42):
            v = (x * 7 + y * 11) % 9
            if v == 0:
                col = c("ink", 0)
            elif v in (1, 2):
                col = c("soil", 0)
            elif v in (3, 4, 5):
                col = c("soil", 1)
            elif v in (6, 7):
                col = c("soil", 2)
            else:
                col = c("earth", 2)  # rich loam/peat fleck
            cv.dot(x, y, col)

    # --- Front Terracotta Running-Bond Brick Wall (x=4..43, y=20..29) ---
    cv.rect(4, 20, 43, 28, c("brick", 1))
    cv.vline(4, 20, 28, c("brick", 0))
    cv.vline(43, 20, 28, c("brick", 0))
    # Overhang shadow right beneath coping lip (y=20)
    cv.hline(5, 42, 20, c("brick", 1))

    # Three courses of staggered terracotta bricks: y=21..22, y=24..25, y=27..28
    for course_idx, (by0, by1) in enumerate([(21, 22), (24, 25), (27, 28)]):
        offset = 3 if course_idx % 2 == 1 else 0
        if by0 > 21:
            # Horizontal mortar line above course
            for x in range(5, 43):
                cv.dot(x, by0 - 1, c("stone", 2) if x > 37 else c("stone", 3))
        for x in range(5, 43):
            if (x + offset) % 6 == 0:
                cv.dot(x, by0, c("stone", 2))
                cv.dot(x, by1, c("brick", 2))
            else:
                brick_id = (x + offset) // 6 + course_idx * 5
                if x >= 39:
                    top_c, bot_c = c("brick", 3), c("brick", 2)
                elif brick_id % 3 == 0:
                    top_c, bot_c = c("brick", 5), c("brick", 4)
                elif brick_id % 3 == 1:
                    top_c, bot_c = c("rooftile", 4), c("brick", 3)
                else:
                    top_c, bot_c = c("aka", 5), c("aka", 3)
                cv.dot(x, by0, top_c)
                cv.dot(x, by1, bot_c)

    # Molded stone plinth & greenhouse damp moss patches along bottom (y=28..29)
    cv.hline(4, 43, 29, c("stone", 1))
    cv.hline(5, 38, 29, c("stone", 2))
    for mx, my in [(6, 28), (7, 28), (8, 29), (26, 28), (27, 29), (40, 27), (41, 28), (40, 28)]:
        cv.dot(mx, my, c("moss", 3) if (mx + my) % 2 == 0 else c("moss", 2))

    # --- Lush Magical Emerald Fronds Rising From Soil (y=1..16) ---
    # Deep shadow foliage mass at base of stems (y=10..15)
    for cx_clump, rx_clump in [(12.0, 6.0), (24.0, 7.2), (35.5, 6.0)]:
        cv.ellipse_fill(cx_clump, 12.2, rx_clump, 3.2, c("foliage", 1))
        cv.ellipse_fill(cx_clump, 11.0, rx_clump - 1.2, 2.8, c("green", 1))

    # Helper to draw an arching serrated magical emerald frond
    def draw_frond(pts: list[tuple[int, int]], tip_teal: bool = True) -> None:
        for i, (fx, fy) in enumerate(pts):
            is_tip = i >= len(pts) - 2
            spine_col = c("teal", 5) if (is_tip and tip_teal) else c("foliage", 6)
            leaf_hi = c("teal", 4) if (is_tip and tip_teal) else c("green", 4)
            leaf_sh = c("green", 2)
            cv.dot(fx, fy, spine_col)
            if not is_tip:
                cv.dot(fx, fy + 1, leaf_sh)
                if i % 2 == 1:
                    cv.dot(fx - 1, fy, leaf_hi)
                    cv.dot(fx + 1, fy + 1, c("green", 1))
                else:
                    cv.dot(fx + 1, fy, leaf_hi)

    # Left clump arching fronds
    draw_frond([(11, 13), (10, 11), (9, 9), (7, 7), (6, 6), (5, 6)])
    draw_frond([(12, 13), (11, 10), (10, 7), (9, 5), (8, 3)])
    draw_frond([(13, 13), (14, 10), (15, 8), (17, 6), (18, 5)], tip_teal=False)

    # Tall central magical rosette fronds (reaching y=1..2!)
    draw_frond([(22, 13), (21, 10), (20, 7), (19, 4), (18, 2)])
    draw_frond([(24, 13), (24, 9), (24, 6), (23, 3), (23, 1)])
    draw_frond([(26, 13), (27, 10), (28, 7), (29, 4), (30, 2)])
    draw_frond([(25, 14), (22, 12), (19, 10), (17, 9)], tip_teal=False)

    # Right clump arching fronds
    draw_frond([(34, 13), (33, 10), (32, 7), (31, 5)])
    draw_frond([(36, 13), (37, 10), (38, 7), (40, 5), (41, 4)])
    draw_frond([(37, 14), (39, 12), (41, 10), (42, 9)], tip_teal=False)

    # --- Three Glowing Amber Puffapod Buds + Floating Golden Spores ---
    def draw_puffapod(bx: int, by: int, tall: bool = False) -> None:
        h = 5 if tall else 4
        # Stem & crimson-plum calyx cup at base
        cv.vline(bx + 1, by + h, by + h + 2, c("foliage", 3))
        cv.hline(bx, bx + 2, by + h - 1, c("red", 2))
        # Plump glowing amber-gold pod body
        cv.rect(bx, by + 1, bx + 2, by + h - 2, c("orange", 4))
        cv.hline(bx, bx + 2, by, c("yellow", 4))
        cv.vline(bx + 1, by, by + h - 2, c("yellow", 5))
        cv.dot(bx + 1, by + 1, c("white", 6))  # bioluminescent core!
        cv.dot(bx + 2, by + h - 2, c("orange", 3))

    draw_puffapod(12, 7, tall=False)
    draw_puffapod(23, 4, tall=True)
    draw_puffapod(34, 6, tall=False)

    # Tiny floating golden pollen/spore sparkles around puffapods
    for sx, sy in [(11, 5), (16, 6), (21, 3), (27, 3), (33, 4), (38, 6)]:
        cv.dot(sx, sy, c("yellow", 5) if (sx + sy) % 2 == 0 else c("cream", 6))

    # --- Curling Vines Cascading Over the Front Terracotta Brick Wall (y=16..26) ---
    # Left cascading vine (x=14..19, y=16..26)
    vine1 = [(15, 16), (15, 17), (16, 18), (16, 19), (15, 20), (14, 21), (14, 22), (15, 23), (16, 24), (17, 24), (17, 23)]
    for vx, vy in vine1:
        cv.dot(vx + 1, vy + 1, c("brick", 0))  # 1px drop shadow on bricks!
    for idx, (vx, vy) in enumerate(vine1):
        cv.dot(vx, vy, c("foliage", 5) if idx % 3 == 0 else c("green", 3))
    # Heart-shaped vine leaflets & tiny amber bud
    cv.rect(13, 19, 14, 20, c("green", 4))
    cv.dot(13, 19, c("foliage", 6))
    cv.rect(17, 21, 18, 22, c("green", 3))
    cv.dot(17, 21, c("green", 5))
    cv.dot(16, 25, c("orange", 4))
    cv.dot(16, 24, c("yellow", 5))

    # Right cascading vine (x=30..36, y=16..24)
    vine2 = [(32, 16), (32, 17), (31, 18), (31, 19), (32, 20), (33, 21), (34, 22), (33, 23), (32, 23)]
    for vx, vy in vine2:
        cv.dot(vx + 1, vy + 1, c("brick", 0))
    for idx, (vx, vy) in enumerate(vine2):
        cv.dot(vx, vy, c("foliage", 5) if idx % 2 == 0 else c("green", 3))
    cv.rect(29, 19, 30, 20, c("green", 4))
    cv.dot(29, 19, c("foliage", 6))
    cv.dot(35, 21, c("yellow", 5))
    cv.dot(35, 22, c("orange", 3))

    return cv


def main() -> None:
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("wz-v2-in-student-desk.png", (48, 32), build_student_desk),
        ("wz-v2-in-chalkboard-orrery.png", (48, 48), build_chalkboard_orrery),
        ("wz-v2-in-divination-table.png", (32, 32), build_divination_table),
        ("wz-v2-in-boggart-wardrobe.png", (32, 48), build_boggart_wardrobe),
        ("wz-v2-in-library-reading.png", (48, 32), build_library_reading),
        ("wz-v2-in-infirmary-bed.png", (32, 48), build_infirmary_bed),
        ("wz-v2-in-folding-screen.png", (48, 32), build_folding_screen),
        ("wz-v2-in-herb-planter.png", (48, 32), build_herb_planter),
    ]

    with tempfile.TemporaryDirectory(prefix="wz-w7-stage-") as tmp:
        stage_dir = Path(tmp)
        reports = []

        for filename, expected_size, fn in builders:
            cv = fn()
            if (cv.w, cv.h) != expected_size:
                raise RuntimeError(f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}")
            stage_path = stage_dir / filename
            cv.im.save(stage_path, format="PNG")
            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(f"{filename} failed verify_sprite: {rep.errors}")
            if rep.opaque_pixels >= rep.width * rep.height:
                raise RuntimeError(
                    f"{filename} lacks transparent silhouette: "
                    f"opaque={rep.opaque_pixels} == {rep.width * rep.height}"
                )
            reports.append((filename, stage_path, rep))

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for filename, stage_path, rep in reports:
            shutil.copy2(stage_path, OUT_DIR / filename)
            print(
                f"{filename:34s} | {rep.width}x{rep.height} | "
                f"opaque={rep.opaque_pixels:4d}/{rep.width * rep.height:4d} | "
                f"colors={rep.unique_colors:2d} | pv={rep.palette_violations} | "
                f"av={rep.alpha_violations} | pure_black={rep.pure_black_pixels} | "
                f"sha256={rep.pixel_sha256[:16]}... | PASS"
            )


if __name__ == "__main__":
    main()
