#!/usr/bin/env python3
"""Agent 3 of 10 — Korean Study Cafe (스터디카페·독서실) & Fitness Gym (헬스장·PT샵)
Pure 1-Pass Carbon Medium generator for object-gen-v2 mega-wave.

Outputs 6 locked-palette 1x PNGs into tiledata/modern-city/ogv2-wave-all/pieces/:
  1. kr-study-carrel-row.png    (64x32, 4x2, floor)
  2. kr-study-kiosk-coffee.png  (48x32, 3x2, wall)
  3. kr-study-group-board.png   (32x32, 2x2, hang)
  4. kr-gym-power-rack.png      (48x48, 3x3, floor)
  5. kr-gym-treadmill-pair.png  (48x32, 3x2, floor)
  6. kr-gym-dumbbell-inbody.png (48x32, 3x2, wall)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-wave-all/pieces"

sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402


def _load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def box(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x1, y1, x2, y2, fill)
        self.hline(x1, x2, y1, border)
        self.hline(x1, x2, y2, border)
        self.vline(x1, y1, y2, border)
        self.vline(x2, y1, y2, border)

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

    def save(self, name: str) -> Path:
        out = OUT_DIR / name
        out.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out, format="PNG")
        return out


# ---------------------------------------------------------------------------
# 1. kr-study-carrel-row.png (64x32, 4x2 tiles, floor)
# ---------------------------------------------------------------------------
def build_study_carrel_row() -> Path:
    c = Canvas(64, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    kuro = R["kuro"]
    kawara = R["kawara"]
    steel = R["steel"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    green = R["green"]
    pink = R["pink"]
    foliage = R["foliage"]
    brick = R["brick"]
    cha = R["cha"]
    pavement = R["pavement"]

    # Floor contact shadows under side legs, center leg, and kneeholes
    c.rect(2, 28, 61, 30, pavement[0])
    c.hline(3, 60, 29, pavement[1])
    c.rect(5, 22, 30, 28, kuro[0])
    c.rect(33, 22, 58, 28, kuro[0])
    # Modesty back panels & under-desk power raceway
    c.rect(5, 22, 30, 24, kawara[0])
    c.rect(33, 22, 58, 24, kawara[0])
    c.hline(8, 27, 23, kuro[1])
    c.hline(36, 55, 23, kuro[1])
    # Subtle floor glow under kneehole openings
    c.rect(6, 25, 29, 28, pavement[0])
    c.rect(34, 25, 57, 28, pavement[0])

    # Desk structural side & center legs (y=21..29)
    for lx in (2, 31, 59):
        w_leg = 2 if lx == 31 else 3
        c.rect(lx, 21, lx + w_leg - 1, 29, kuro[1])
        c.vline(lx, 21, 29, kuro[0])
        if w_leg == 3:
            c.vline(lx + 1, 21, 28, cedar[2] if lx < 50 else cedar[1])
            c.vline(lx + 2, 21, 29, kuro[2] if lx == 2 else kuro[0])
        else:
            c.vline(lx + 1, 21, 29, kuro[2])
        # Rubber leveling foot
        c.hline(lx, lx + w_leg - 1, 29, kuro[3])

    # Upper hutch shell (stepped inward at x=3..60, y=1..12)
    c.hline(4, 59, 1, cedar[1])
    c.hline(3, 60, 2, cedar[5])
    c.hline(4, 30, 2, cedar[6])  # Top-left sun highlight
    c.hline(33, 58, 2, cedar[5])
    c.set(3, 2, cedar[3])
    c.set(60, 2, cedar[2])

    # Hutch vertical frames (left x=3..4, center x=31..32, right x=59..60)
    c.vline(3, 2, 12, kuro[0])
    c.vline(4, 3, 12, kuro[3])
    c.vline(31, 2, 12, kuro[1])
    c.vline(32, 2, 12, kuro[3])
    c.vline(59, 3, 12, kuro[2])
    c.vline(60, 2, 12, kuro[0])

    # Cubby interior acoustic slate backboards (y=3..8)
    for x0, x1 in ((5, 30), (33, 58)):
        c.rect(x0, 3, x1, 8, kawara[1])
        c.hline(x0, x1, 3, kuro[0])
        c.hline(x0, x1, 8, kawara[2])

    # Cubby shelf plank (y=9..10)
    for x0, x1 in ((4, 30), (33, 59)):
        c.hline(x0, x1, 9, cedar[5])
        c.hline(x0, x0 + 10, 9, cedar[6])
        c.hline(x0, x1, 10, wood[2])

    # --- Seat 1 Cubby Books & Digital Timer (x=5..29, y=4..8) ---
    # Thick red Korean exam book
    c.rect(5, 4, 6, 8, red[3])
    c.vline(6, 4, 8, red[1])
    c.set(5, 5, white[5])
    # Navy textbook
    c.rect(7, 5, 8, 8, navy[3])
    c.vline(8, 5, 8, navy[1])
    c.set(7, 6, yellow[4])
    # Tall teal reference book
    c.rect(9, 4, 10, 8, teal[3])
    c.vline(9, 4, 8, teal[4])
    c.set(10, 5, white[5])
    # Slim orange vocab book
    c.vline(11, 5, 8, orange[4])
    c.set(11, 5, orange[5])
    # Blue ring binder
    c.rect(12, 4, 13, 8, blue[3])
    c.vline(12, 4, 8, blue[4])
    c.set(12, 7, steel[5])
    # Leaning cream/slate workbook
    c.line(14, 5, 15, 8, cream[5])
    c.line(15, 5, 16, 8, kawara[4])
    # Horizontal stacked books + Pomodoro timer
    c.hline(19, 23, 8, blue[2])
    c.hline(19, 23, 7, white[5])
    c.hline(20, 23, 6, red[3])
    # Digital Study Cafe timer (x=25..28, y=6..8)
    c.rect(25, 6, 28, 8, white[4])
    c.rect(26, 7, 27, 7, kuro[1])
    c.set(26, 7, teal[5])
    c.set(27, 7, teal[4])

    # --- Seat 2 Cubby Books, Succulent & Card Box (x=34..58, y=4..8) ---
    c.rect(34, 4, 35, 8, green[3])
    c.vline(35, 4, 8, green[1])
    c.set(34, 5, cream[5])
    c.rect(36, 5, 37, 8, pink[3])
    c.set(36, 6, white[5])
    c.rect(38, 4, 39, 8, navy[2])
    c.set(38, 5, yellow[4])
    c.rect(40, 5, 41, 8, cream[4])
    c.vline(41, 5, 8, cedar[2])
    c.rect(42, 4, 43, 8, blue[4])
    c.vline(43, 4, 8, blue[2])
    # Mini succulent pot (x=46..48, y=5..8)
    c.set(47, 5, foliage[5])
    c.hline(46, 48, 6, foliage[4])
    c.set(46, 6, foliage[5])
    c.rect(46, 7, 48, 8, brick[4])
    c.vline(48, 7, 8, brick[2])
    # Wooden flashcard / memo organizer (x=51..56, y=5..8)
    c.set(52, 5, yellow[4])
    c.set(53, 5, pink[4])
    c.set(54, 5, teal[4])
    c.set(55, 5, white[5])
    c.rect(51, 6, 56, 8, cedar[4])
    c.hline(51, 56, 6, cedar[5])
    c.vline(56, 6, 8, cedar[2])

    # --- Under-Shelf Individual Warm LED Lamps & Acoustic Back Panel (y=10..13) ---
    for x0, x1 in ((5, 30), (33, 58)):
        c.rect(x0, 11, x1, 12, kawara[2])
        # Warm LED strip housing & light bar
        lx0, lx1 = x0 + 5, x1 - 5
        c.hline(lx0 - 1, lx1 + 1, 10, kuro[2])
        c.hline(lx0, lx1, 10, yellow[5])
        c.hline(lx0 + 2, lx1 - 2, 10, cream[6])
        # Warm light wash on back acoustic felt
        c.hline(lx0 - 1, lx1 + 1, 11, yellow[4])
        c.hline(lx0 + 1, lx1 - 1, 11, cream[5])
        c.hline(lx0 - 2, lx1 + 2, 12, cedar[5])
        # Wall power outlet + USB port on right side of back panel
        c.rect(x1 - 3, 11, x1 - 2, 12, white[4])
        c.set(x1 - 3, 12, kuro[2])

    # --- Stepped Side & Center Privacy Wing Partitions (jutting outward y=9..21!) ---
    # Left wing (x=1..3, y=9..21)
    c.hline(2, 3, 9, cedar[5])
    c.rect(1, 10, 3, 21, kuro[2])
    c.vline(1, 10, 21, kuro[0])
    c.hline(1, 3, 10, cedar[5])
    c.set(2, 10, cedar[6])
    c.vline(2, 11, 20, kawara[3])
    c.vline(3, 11, 20, kuro[1])
    c.hline(1, 3, 21, kuro[0])

    # Center divider wing (x=31..32, y=9..21)
    c.hline(31, 32, 9, cedar[5])
    c.vline(31, 10, 20, kuro[1])
    c.vline(32, 10, 20, kawara[3])
    c.hline(31, 32, 10, cedar[5])
    c.hline(31, 32, 21, kuro[0])

    # Right wing (x=60..62, y=9..21)
    c.hline(60, 61, 9, cedar[4])
    c.rect(60, 10, 62, 21, kuro[1])
    c.vline(62, 10, 21, kuro[0])
    c.hline(60, 62, 10, cedar[4])
    c.vline(60, 11, 20, kawara[2])
    c.vline(61, 11, 20, kuro[2])
    c.hline(60, 62, 21, kuro[0])

    # --- Warm Cedar Desktop Surface (y=13..21) ---
    for x0, x1 in ((4, 30), (33, 59)):
        c.rect(x0, 13, x1, 19, cedar[4])
        # Warm lamp pool in center of each desk
        c.rect(x0 + 4, 13, x1 - 4, 17, cedar[5])
        c.rect(x0 + 7, 13, x1 - 7, 15, cedar[6])
        # Side partition shadow along x0 and x1
        c.vline(x0, 13, 19, cedar[2])
        c.vline(x1, 13, 19, cedar[3])
        # Subtle wood grain
        c.hline(x0 + 2, x0 + 6, 18, cedar[3])
        c.hline(x1 - 6, x1 - 2, 16, cedar[3])
    # Front beveled edge across full desk
    c.hline(4, 30, 20, cedar[6])
    c.hline(33, 59, 20, cedar[5])
    c.hline(4, 30, 21, wood[2])
    c.hline(33, 59, 21, wood[1])

    # --- Seat 1 Props: Tumbler, Open Laptop, Mouse, Highlighter (x=4..30) ---
    # Insulated mint tumbler (x=5..7, y=14..18)
    c.hline(5, 7, 14, steel[5])
    c.set(6, 14, kuro[2])
    c.rect(5, 15, 7, 18, teal[3])
    c.vline(5, 15, 18, teal[4])
    c.vline(7, 15, 18, teal[1])

    # Open Laptop (x=10..20, y=12..18)
    c.box(10, 12, 20, 15, kuro[1], navy[1])
    c.hline(10, 20, 12, steel[4])  # Thin aluminum lid top edge
    # Lecture screen content
    c.rect(11, 13, 14, 14, glass[3])
    c.set(12, 13, teal[5])
    c.rect(15, 13, 19, 14, white[5])
    c.set(16, 13, blue[4])
    c.set(18, 14, orange[4])
    # Aluminum keyboard deck
    c.rect(10, 16, 20, 18, steel[5])
    c.vline(20, 16, 18, steel[3])
    c.rect(11, 16, 19, 17, kuro[2])  # Chiclet keyboard
    c.hline(12, 18, 16, kuro[3])
    c.rect(14, 18, 16, 18, steel[3])  # Trackpad

    # Wireless mouse & yellow highlighter + pen
    c.rect(22, 16, 23, 17, white[5])
    c.set(23, 17, steel[3])
    c.vline(26, 15, 18, yellow[4])
    c.set(26, 15, kuro[2])
    c.vline(28, 15, 18, blue[3])
    c.set(28, 15, white[5])

    # --- Seat 2 Props: Tablet on Stand, Spiral Notebook, Iced Americano (x=34..59) ---
    # Angled iPad/Tablet (x=35..41, y=12..16)
    c.box(35, 12, 41, 16, kuro[1], white[5])
    c.hline(36, 40, 12, white[6])  # Docked stylus
    c.hline(36, 39, 13, teal[4])
    c.hline(36, 40, 14, cool_line := R["coolwhite"][2])
    c.set(39, 15, pink[4])

    # Open Spiral Notebook (x=43..52, y=14..19)
    c.rect(43, 14, 52, 18, white[6])
    c.hline(43, 52, 19, R["coolwhite"][2])  # Page thickness
    c.vline(47, 14, 18, steel[3])  # Spiral binding
    c.vline(48, 14, 18, cream[5])
    c.hline(44, 46, 15, blue[3])
    c.hline(44, 46, 17, kuro[3])
    c.hline(49, 51, 15, red[3])
    c.hline(49, 51, 16, kuro[3])
    c.set(52, 15, pink[4])  # Sticky index tab

    # Iconic Iced Americano (x=55..57, y=12..18)
    c.set(56, 12, green[4])  # Green cafe straw
    c.set(56, 13, green[5])
    c.hline(55, 57, 14, glass[6])  # Clear dome lid
    c.set(55, 14, white[6])
    c.rect(55, 15, 57, 18, darkwood[2])  # Rich dark espresso
    c.set(55, 15, cha[5])  # Ice cube glint
    c.set(56, 16, cha[4])  # Ice cube glint
    c.vline(57, 15, 18, darkwood[0])
    c.hline(55, 57, 18, glass[4])

    # --- 2 Ergonomic Mesh Task Chairs tucked into Seat 1 (cx=17) & Seat 2 (cx=46) ---
    for cx in (17, 46):
        # Curved top arch & outer backrest frame (y=17..24)
        c.hline(cx - 3, cx + 3, 17, kuro[4])
        c.set(cx - 3, 17, kuro[2])
        c.set(cx + 3, 17, kuro[1])
        c.hline(cx - 4, cx + 4, 18, kuro[0])
        c.hline(cx - 3, cx + 3, 18, kuro[3])
        c.rect(cx - 5, 19, cx + 5, 24, kuro[0])
        c.vline(cx - 4, 19, 23, kuro[3])
        c.vline(cx + 4, 19, 23, kuro[1])

        # Breathable mesh weave interior (x=cx-3..cx+3, y=19..23)
        for my in range(19, 24):
            for mx in range(cx - 3, cx + 4):
                c.set(mx, my, kawara[3] if (mx + my) % 2 == 0 else kuro[2])

        # Lumbar support band at y=22
        c.hline(cx - 4, cx + 4, 22, kuro[3])
        c.hline(cx - 1, cx + 1, 22, steel[4])

        # T-Armrests (x=cx-6 & cx+6, y=20..23)
        c.vline(cx - 6, 20, 23, kuro[1])
        c.set(cx - 6, 20, kuro[4])
        c.vline(cx + 6, 20, 23, kuro[0])
        c.set(cx + 6, 20, kuro[3])

        # Seat cushion corner peek & lower frame (y=24..25)
        c.hline(cx - 4, cx + 4, 25, kuro[1])
        c.set(cx - 5, 24, navy[2])
        c.set(cx + 5, 24, navy[1])

        # Central pneumatic cylinder & 5-star caster base (y=26..30)
        c.rect(cx - 1, 26, cx + 1, 28, kuro[1])
        c.vline(cx, 26, 28, steel[3])
        c.hline(cx - 5, cx + 5, 29, kuro[2])
        c.hline(cx - 3, cx + 3, 28, kuro[3])
        c.set(cx, 28, steel[4])
        # 4 visible caster wheels breaking bottom edge organically
        for wx in (cx - 5, cx - 2, cx + 2, cx + 5):
            c.set(wx, 30, kuro[0])
            c.set(wx, 29, steel[4] if wx < cx else kuro[3])

    return c.save("kr-study-carrel-row.png")


# ---------------------------------------------------------------------------
# 2. kr-study-kiosk-coffee.png (48x32, 3x2 tiles, wall)
# ---------------------------------------------------------------------------
def build_study_kiosk_coffee() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    kawara = R["kawara"]
    steel = R["steel"]
    cedar = R["cedar"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cha = R["cha"]
    white = R["white"]
    cw = R["coolwhite"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    green = R["green"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    glass = R["glass"]
    pavement = R["pavement"]

    # =========================================================================
    # LEFT TILE (x=1..14, y=2..30): Unmanned Study Cafe Seat-Pass Kiosk
    # =========================================================================
    c.hline(3, 12, 2, kuro[1])
    c.hline(4, 10, 2, kuro[4])  # Top bevel highlight
    c.rect(2, 3, 13, 24, kuro[1])
    c.vline(2, 3, 24, kuro[3])  # Lit left chassis bevel
    c.vline(13, 3, 24, kuro[0])  # Shaded right edge
    c.hline(3, 12, 3, kuro[4])

    # Top glowing "24H STUDY" status header (y=4..5)
    c.rect(3, 4, 12, 5, navy[1])
    c.hline(4, 7, 4, teal[4])
    c.set(5, 4, white[6])
    c.hline(9, 11, 4, orange[4])

    # Portrait Seat-Map Touchscreen (x=3..12, y=6..18)
    c.box(3, 6, 12, 18, kuro[0], navy[0])
    c.hline(4, 11, 7, blue[3])
    c.hline(4, 6, 7, teal[4])
    # 3x3 miniature seat map grid (y=9..14)
    seat_cols = [
        [green[4], green[4], yellow[4]],
        [green[4], glass[5], blue[3]],
        [yellow[4], green[4], teal[4]],
    ]
    for r_idx, row in enumerate(seat_cols):
        sy = 9 + r_idx * 2
        for c_idx, scol in enumerate(row):
            sx = 4 + c_idx * 3
            c.rect(sx, sy, sx + 1, sy + 1, scol)
            if scol == glass[5]:
                c.set(sx, sy, white[6])  # Selected seat cursor glint
    # Bottom checkout summary & orange CTA button (y=16..17)
    c.rect(4, 16, 8, 17, white[5])
    c.set(5, 16, navy[2])
    c.rect(9, 16, 11, 17, orange[4])
    c.set(9, 16, orange[5])

    # Payment & QR / Card / Receipt Module (x=3..12, y=19..24)
    c.rect(3, 19, 12, 24, steel[2])
    c.hline(3, 12, 19, steel[4])
    # Left QR barcode scanner window
    c.box(4, 20, 6, 22, kuro[0], glass[5])
    c.set(5, 21, white[6])
    c.set(5, 20, red[4])
    # Right IC card slot
    c.rect(8, 20, 11, 22, blue[3])
    c.hline(9, 10, 21, yellow[4])
    c.hline(8, 11, 20, kuro[0])
    # Paper seat-ticket dispenser (y=23..24)
    c.hline(5, 8, 23, kuro[0])
    c.rect(6, 23, 7, 24, white[6])

    # Tapered pedestal & heavy floor baseplate (y=25..30)
    c.rect(3, 25, 12, 26, kuro[2])
    c.vline(3, 25, 26, kuro[3])
    c.vline(12, 25, 26, kuro[0])
    c.rect(2, 27, 13, 28, steel[2])
    c.hline(2, 13, 27, steel[4])
    c.rect(1, 28, 14, 30, kuro[1])
    c.hline(1, 14, 28, kuro[3])
    c.hline(1, 14, 30, kuro[0])

    # =========================================================================
    # CENTER TILE (x=16..32, y=4..30): Wood-and-Slate Coffee & Tea Bar
    # =========================================================================
    # Countertop 3/4 butcher-block wood (x=16..32, y=15..18)
    c.rect(16, 15, 32, 17, cedar[5])
    c.hline(16, 32, 15, cedar[6])
    c.hline(16, 32, 18, cedar[3])
    c.vline(16, 15, 18, cedar[2])
    c.vline(32, 15, 18, wood[2])

    # Cabinet base (x=16..32, y=19..30)
    c.rect(16, 19, 32, 28, kawara[1])
    c.hline(16, 32, 19, kuro[0])
    # Left architectural vertical cedar wood slats (x=17..24, y=20..28)
    for sx in range(17, 25):
        if sx % 2 == 1:
            c.vline(sx, 20, 28, cedar[4] if sx < 21 else cedar[3])
            c.set(sx, 20, cedar[5])
        else:
            c.vline(sx, 20, 28, darkwood[1])
    # Right slate utility door & stainless swing trash flap (x=25..31, y=20..28)
    c.rect(25, 20, 31, 28, kawara[2])
    c.vline(25, 20, 28, kuro[0])
    c.rect(26, 21, 30, 23, steel[4])  # Trash chute flap
    c.hline(26, 30, 21, steel[5])
    c.hline(26, 30, 23, steel[2])
    c.hline(27, 29, 25, steel[3])  # Drawer pull
    # Recessed toe-kick plinth (y=29..30)
    c.rect(16, 29, 32, 30, kuro[0])
    c.hline(17, 31, 29, kuro[1])

    # --- Bean-to-Cup Commercial Espresso Machine (x=17..24, y=4..15) ---
    # Clear coffee bean hopper on top (x=18..23, y=4..6)
    c.hline(18, 23, 4, kuro[2])
    c.hline(19, 22, 4, kuro[4])
    c.rect(18, 5, 23, 6, glass[3])
    c.vline(18, 5, 6, glass[5])
    # Roasted coffee beans inside hopper
    c.set(19, 5, cha[4])
    c.set(20, 5, darkwood[2])
    c.set(21, 5, cha[3])
    c.set(19, 6, darkwood[3])
    c.set(20, 6, cha[4])
    c.set(21, 6, darkwood[1])
    c.set(22, 6, cha[2])

    # Espresso machine main housing (x=17..24, y=7..15)
    c.rect(17, 7, 24, 15, kuro[1])
    c.vline(17, 7, 15, steel[4])  # Brushed stainless left trim
    c.vline(18, 7, 14, kuro[3])
    c.vline(24, 7, 15, kuro[0])
    c.hline(17, 24, 7, steel[5])
    # Drink touchscreen UI (x=19..22, y=8..10)
    c.rect(19, 8, 22, 10, navy[1])
    c.set(19, 8, orange[4])
    c.set(21, 8, R["cream"][5])
    c.set(20, 9, teal[4])
    c.set(22, 9, yellow[4])
    # Brewing recess, chrome spouts & white mug (y=11..15)
    c.rect(19, 11, 22, 14, kuro[0])
    c.hline(20, 21, 11, steel[5])  # Twin spouts
    c.rect(20, 12, 21, 13, white[6])  # White espresso mug
    c.set(20, 12, cha[4])  # Crema
    c.rect(18, 14, 23, 15, steel[3])  # Stainless drip tray
    c.hline(18, 23, 14, steel[5])
    c.set(19, 15, kuro[1])
    c.set(21, 15, kuro[1])

    # --- Syrup Pump Bottles & Takeaway Cup Stacks (x=25..31, y=7..15) ---
    # Vanilla & Hazelnut syrup bottles (x=25..28, y=8..14)
    for bx, col_hi, col_lo in ((25, yellow[4], yellow[2]), (27, orange[4], orange[2])):
        c.set(bx, 8, kuro[2])  # Pump head
        c.set(bx + 1, 8, kuro[1])
        c.set(bx, 9, steel[4])  # Neck
        c.rect(bx, 10, bx + 1, 14, col_hi)
        c.vline(bx + 1, 10, 14, col_lo)
        c.set(bx, 12, white[5])  # Bottle label

    # Tall takeaway paper cup stack + dome lids (x=29..31, y=7..15)
    c.hline(29, 31, 7, kuro[3])  # Black dome lids
    c.hline(29, 31, 8, kuro[1])
    for cy in range(9, 16):
        if cy % 2 == 1:
            c.hline(29, 31, cy, white[5])
            c.set(29, cy, white[6])
        else:
            c.hline(29, 31, cy, cedar[4])
            c.set(31, cy, cedar[2])

    # =========================================================================
    # RIGHT TILE (x=33..46, y=8..30): Laser Multifunction Printer & Paper Stand
    # =========================================================================
    # Automatic Document Feeder (ADF) & Scanner Top Plane (y=8..12)
    c.rect(35, 8, 41, 9, cw[4])
    c.hline(35, 41, 8, white[6])  # ADF top highlight
    c.set(41, 9, cw[2])
    c.rect(34, 9, 45, 11, cw[4])
    c.hline(34, 44, 9, cw[5])
    c.vline(34, 9, 21, cw[2])
    c.vline(46, 10, 21, cw[0])
    c.vline(45, 10, 21, cw[2])

    # Printer front control panel (y=11..12)
    c.hline(34, 45, 12, cw[3])
    c.rect(41, 11, 44, 12, navy[1])  # Touch LCD
    c.set(42, 11, glass[5])
    c.set(43, 11, teal[4])
    c.set(45, 11, green[4])  # Start key

    # Recessed dark paper-output belly (x=35..44, y=13..15)
    c.rect(35, 13, 44, 15, kuro[1])
    c.hline(35, 44, 13, kuro[0])
    # Freshly printed A4 sheet resting inside cavity
    c.hline(37, 42, 14, white[6])
    c.hline(36, 41, 15, cw[4])
    c.set(38, 14, steel[3])
    c.set(40, 14, blue[3])

    # Two stacked A4/B4 paper cassette drawers (x=34..46, y=16..21)
    c.rect(34, 16, 45, 21, cw[3])
    c.hline(34, 45, 16, cw[4])
    c.hline(34, 45, 18, cw[1])  # Drawer seam
    c.hline(34, 46, 21, cw[0])  # Printer base seam
    # Drawer handles & size badges
    c.hline(38, 41, 17, steel[2])
    c.hline(38, 41, 19, steel[2])
    c.set(36, 17, blue[4])    # A4 badge
    c.set(36, 19, orange[4])  # B4 badge

    # Utility stand & open A4 paper-ream stock cubby (x=33..46, y=22..30)
    c.hline(33, 46, 22, cedar[5])
    c.set(46, 22, cedar[3])
    c.rect(33, 23, 46, 29, kawara[2])
    c.vline(33, 23, 29, kuro[0])
    c.vline(46, 23, 29, kuro[0])
    c.rect(35, 24, 44, 28, kuro[0])  # Open cubby interior
    # Two stacks of wrapped A4 copy paper reams inside cubby
    c.rect(36, 25, 39, 28, white[5])
    c.hline(36, 39, 26, blue[4])  # Blue ream wrapper band
    c.rect(40, 26, 43, 28, white[5])
    c.hline(40, 43, 27, red[3])   # Red ream wrapper band
    # Stand caster/plinth feet (y=29..30)
    c.hline(33, 46, 29, kuro[1])
    c.rect(34, 29, 36, 30, kuro[0])
    c.rect(43, 29, 45, 30, kuro[0])
    c.hline(37, 42, 30, pavement[0])

    return c.save("kr-study-kiosk-coffee.png")


# ---------------------------------------------------------------------------
# 3. kr-study-group-board.png (32x32, 2x2 tiles, hang)
# ---------------------------------------------------------------------------
def build_study_group_board() -> Path:
    c = Canvas(32, 32)
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    steel = R["steel"]
    kuro = R["kuro"]
    blue = R["blue"]
    navy = R["navy"]
    red = R["red"]
    teal = R["teal"]
    green = R["green"]
    yellow = R["yellow"]
    pink = R["pink"]
    orange = R["orange"]

    # Overhead brushed-aluminum LED wall-washer strip (x=7..24, y=3..4)
    c.hline(8, 23, 2, steel[1])
    c.hline(7, 24, 3, steel[5])
    c.hline(8, 16, 3, steel[6])
    c.set(7, 3, steel[2])
    c.set(24, 3, steel[2])
    c.hline(8, 23, 4, white[6])  # Warm/bright LED downward wash

    # Soft wall drop shadow behind frameless glass board (right & bottom)
    c.vline(28, 6, 25, cw[0])
    c.hline(4, 28, 25, cw[0])

    # Tempered glass whiteboard body (x=3..27, y=5..24)
    c.rect(3, 5, 27, 24, white[5])
    # Top-left bright tempered glass green-cyan bevel edge
    c.hline(3, 27, 5, glass[6])
    c.hline(4, 18, 5, teal[5])
    c.vline(3, 5, 24, glass[6])
    c.vline(3, 6, 16, teal[5])
    # Right & bottom glass thickness bevel
    c.vline(27, 6, 24, glass[4])
    c.hline(4, 27, 24, glass[4])

    # Subtle diagonal specular glass sheen across surface
    for d in range(6, 24):
        gx1 = 22 - d
        gx2 = 23 - d
        if 4 <= gx1 <= 26:
            c.set(gx1, d, white[6])
        if 4 <= gx2 <= 26:
            c.set(gx2, d, glass[6])
        gx3 = 27 - d
        if 4 <= gx3 <= 26 and d <= 18:
            c.set(gx3, d, white[6])

    # Four corner chrome wall-standoff bolts
    for sx, sy in ((4, 6), (26, 6), (4, 23), (26, 23)):
        c.set(sx, sy, steel[2])
        c.set(sx, sy, steel[4] if sx == 4 else steel[2])

    # Round colored magnets at top-left
    c.set(6, 7, red[4])
    c.set(8, 7, blue[4])
    c.set(10, 7, green[4])

    # --- Drawn Blue/Red Study Diagrams & Flowchart (x=5..19, y=8..22) ---
    # Header title line
    c.hline(6, 15, 8, navy[3])
    # Flowchart box 1 (blue) -> arrow -> box 2 (teal)
    c.box(5, 10, 10, 13, blue[3], glass[6])
    c.hline(6, 9, 11, blue[4])
    c.hline(11, 12, 11, kuro[3])
    c.set(12, 11, red[3])
    c.box(13, 10, 18, 13, teal[3], white[6])
    c.hline(14, 17, 11, teal[4])

    # Study graph & circled key formula (y=15..22)
    c.vline(6, 15, 21, kuro[3])    # Y-axis
    c.hline(6, 16, 21, kuro[3])   # X-axis
    # Rising red performance/economics curve
    c.set(7, 20, blue[3])
    c.set(8, 19, blue[3])
    c.set(9, 19, blue[4])
    c.set(10, 18, red[3])
    c.set(11, 17, red[4])
    c.set(12, 16, red[4])
    c.set(13, 16, orange[4])
    # Red emphasis circle / star at peak
    c.box(13, 15, 16, 17, red[3])
    c.set(14, 16, yellow[4])
    # Bullet points next to graph
    c.hline(15, 18, 19, kuro[3])
    c.hline(15, 17, 21, blue[3])

    # --- Overlapping Sticky Notes Cluster on Right (x=19..29, y=7..21) ---
    # Note 1: Yellow (x=19..22, y=8..11)
    c.rect(19, 8, 22, 11, yellow[4])
    c.hline(19, 22, 8, yellow[5])
    c.hline(20, 22, 12, cw[2])
    c.hline(20, 21, 9, kuro[3])

    # Note 2: Pink (x=23..26, y=7..10)
    c.rect(23, 7, 26, 10, pink[4])
    c.hline(23, 26, 7, pink[5])
    c.hline(24, 26, 11, cw[2])
    c.hline(24, 25, 9, red[3])

    # Note 3: Teal (x=20..23, y=13..16)
    c.rect(20, 13, 23, 16, teal[4])
    c.hline(20, 23, 13, teal[5])
    c.hline(21, 23, 17, cw[2])
    c.hline(21, 22, 15, navy[2])

    # Note 4: Orange jutting 2px past right edge for playful organic silhouette (x=25..29, y=12..15)
    c.rect(25, 12, 29, 15, orange[4])
    c.hline(25, 29, 12, orange[5])
    c.hline(26, 29, 16, cw[1])
    c.hline(26, 28, 14, kuro[2])

    # Note 5: Yellow checklist note (x=21..24, y=18..21)
    c.rect(21, 18, 24, 21, yellow[4])
    c.hline(21, 24, 18, yellow[5])
    c.set(22, 19, red[3])
    c.set(23, 20, kuro[3])

    # --- Protruding 3/4 Aluminum Marker & Eraser Tray (x=7..25, y=24..28) ---
    c.hline(7, 25, 25, steel[5])
    c.hline(7, 25, 26, steel[3])
    c.hline(7, 25, 27, steel[1])
    c.hline(8, 25, 28, cw[0])  # Under-tray shadow
    # Dry-erase markers resting in tray
    c.hline(8, 11, 24, white[6])
    c.set(8, 24, blue[3])   # Blue marker cap
    c.hline(13, 16, 24, white[6])
    c.set(13, 24, red[3])   # Red marker cap
    c.hline(17, 19, 24, kuro[2])
    # Block magnetic whiteboard eraser (x=21..24, y=23..25)
    c.rect(21, 23, 24, 24, navy[3])
    c.hline(21, 24, 23, navy[4])
    c.hline(21, 24, 25, white[4])

    return c.save("kr-study-group-board.png")


# ---------------------------------------------------------------------------
# 4. kr-gym-power-rack.png (48x48, 3x3 tiles, floor)
# ---------------------------------------------------------------------------
def build_gym_power_rack() -> Path:
    c = Canvas(48, 48)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    red = R["red"]
    blue = R["blue"]
    green = R["green"]
    yellow = R["yellow"]
    asphalt = R["asphalt"]
    pavement = R["pavement"]

    # --- 1) Floor Base Stabilizers & Spare Weight Horns (y=24..37) ---
    # Rear crossbar on floor
    c.rect(12, 29, 35, 30, kuro[2])
    c.hline(12, 35, 29, kuro[3])
    c.hline(12, 35, 31, pavement[0])

    # Left & Right 3/4 angled base stabilizers
    for step in range(7):
        # Left: (12,30) -> (7,35)
        lx = 12 - (step * 5) // 6
        ly = 30 + step
        c.rect(lx - 1, ly, lx + 1, ly + 1, kuro[2])
        c.set(lx - 1, ly, kuro[4])
        c.set(lx + 1, ly + 1, kuro[0])
        # Right: (35,30) -> (40,35)
        rx = 35 + (step * 5) // 6
        ry = 30 + step
        c.rect(rx - 1, ry, rx + 1, ry + 1, kuro[2])
        c.set(rx - 1, ry, kuro[3])
        c.set(rx + 1, ry + 1, kuro[0])

    # Bolted rubber floor feet at front & rear corners
    for fx0, fy0 in ((6, 35), (38, 35), (10, 29), (34, 29)):
        c.rect(fx0, fy0, fx0 + 3, fy0 + 2, asphalt[1])
        c.hline(fx0, fx0 + 3, fy0, asphalt[3])
        c.hline(fx0, fx0 + 3, fy0 + 2, asphalt[0])

    # Side spare-plate storage horns (x=4..9 & x=38..43, y=24..28)
    c.hline(4, 10, 26, steel[4])
    c.hline(4, 10, 27, steel[2])
    c.vline(7, 24, 28, green[3])   # 10kg green plate
    c.vline(8, 24, 28, green[1])
    c.vline(5, 25, 27, yellow[4])  # 5kg yellow plate

    c.hline(37, 43, 26, steel[4])
    c.hline(37, 43, 27, steel[2])
    c.vline(39, 24, 28, green[3])
    c.vline(40, 24, 28, green[1])
    c.vline(42, 25, 27, yellow[4])

    # --- 2) Rear Uprights & Top 3/4 Cage Beams (y=3..30) ---
    for ux in (11, 34):
        c.rect(ux, 3, ux + 2, 30, kuro[2])
        c.vline(ux, 3, 30, kuro[3])
        c.vline(ux + 2, 3, 30, kuro[0])
        for py in range(11, 29, 2):
            c.set(ux + 1, py, kuro[4])  # Laser-cut pinhole numbers

    # Rear top beam + crimson gusset plates
    c.rect(11, 3, 36, 5, kuro[2])
    c.hline(11, 36, 3, kuro[4])
    c.hline(11, 36, 5, kuro[0])
    c.rect(13, 5, 15, 6, red[3])
    c.rect(32, 5, 34, 6, red[2])

    # Top left & right 3/4 depth beams connecting rear (y=3) to front (y=7)
    for s in range(5):
        lx = 11 - (s * 3) // 4
        ly = 3 + s
        c.rect(lx, ly, lx + 2, ly + 1, kuro[3])
        c.set(lx, ly, kuro[5])
        rx = 34 + (s * 3) // 4
        ry = 3 + s
        c.rect(rx, ry, rx + 2, ry + 1, kuro[3])
        c.set(rx + 2, ry + 1, kuro[0])

    # --- 3) Crimson Safety Spotter Arms inside Cage (y=20..24) ---
    for s in range(4):
        lx = 11 - s
        ly = 20 + s
        c.rect(lx, ly, lx + 2, ly + 1, red[3])
        c.set(lx + 1, ly, kuro[1])  # UHMW black wear liner
        rx = 34 + s
        ry = 20 + s
        c.rect(rx, ry, rx + 2, ry + 1, red[3])
        c.set(rx + 1, ry, kuro[1])

    # --- 4) Angled/Protruding Commercial Leather Weight Bench (x=17..30, y=21..46) ---
    # Rear stabilizer foot inside cage
    c.rect(20, 21, 27, 22, kuro[2])
    c.hline(20, 27, 23, pavement[0])
    # Steel bench spine
    c.rect(22, 23, 25, 43, kuro[1])
    c.vline(23, 23, 43, steel[2])

    # Padded leather backrest pad (x=19..28, y=22..34)
    c.rect(19, 23, 28, 33, kuro[1])
    c.hline(20, 27, 22, kuro[3])
    c.hline(20, 27, 34, kuro[0])
    c.vline(19, 23, 33, kuro[0])
    c.vline(28, 23, 33, kuro[0])
    # Top-left matte leather sheen & crimson perimeter stitch
    c.rect(20, 23, 25, 32, kuro[2])
    c.vline(21, 24, 31, kuro[3])
    c.hline(21, 25, 23, kuro[4])
    for sy in range(24, 33, 2):
        c.set(20, sy, red[2])
        c.set(27, sy, red[1])

    # Chrome seat-angle adjustment hinge (y=35)
    c.rect(21, 35, 26, 35, steel[4])
    c.set(20, 35, red[3])  # Adjustment pull-pin knob

    # Tapered front seat pad (x=18..29, y=36..41)
    c.rect(19, 36, 28, 37, kuro[2])
    c.rect(18, 38, 29, 40, kuro[2])
    c.hline(19, 28, 41, kuro[0])
    c.vline(18, 38, 40, kuro[0])
    c.vline(29, 38, 40, kuro[0])
    c.hline(20, 26, 36, kuro[4])
    c.rect(20, 37, 25, 39, kuro[3])
    c.set(19, 39, red[2])
    c.set(28, 39, red[1])

    # Front T-foot stabilizer, rubber endcaps & chrome transport handle (y=42..46)
    c.rect(17, 43, 30, 44, kuro[2])
    c.hline(18, 29, 43, kuro[4])
    c.hline(17, 30, 45, pavement[0])
    c.rect(17, 42, 19, 45, asphalt[1])  # Left rubber endcap
    c.set(18, 42, asphalt[3])
    c.rect(28, 42, 30, 45, asphalt[1])  # Right rubber endcap
    c.set(29, 42, asphalt[3])
    c.hline(22, 25, 45, steel[5])        # Front chrome grab handle
    c.hline(22, 25, 46, pavement[0])

    # --- 5) Front Cage Uprights & Multi-Grip Pull-Up Header (y=7..36) ---
    for ux in (8, 37):
        c.rect(ux, 7, ux + 2, 35, kuro[2])
        c.vline(ux, 7, 35, kuro[4] if ux == 8 else kuro[3])
        c.vline(ux + 2, 7, 35, kuro[0])
        for py in range(11, 34, 2):
            c.set(ux + 1, py, kuro[5])

    # Front header beam + crimson nameplate + multi-grip pull-up handles
    c.rect(8, 7, 39, 9, kuro[2])
    c.hline(8, 39, 7, kuro[5])
    c.hline(8, 39, 9, kuro[0])
    c.rect(20, 7, 27, 8, red[3])   # Crimson brand plaque
    c.hline(22, 25, 7, white[5])
    # Knurled angled pull-up grips jutting down at y=9..10
    for gx in (14, 17, 30, 33):
        c.vline(gx, 9, 10, steel[5])
        c.set(gx + 1, 10, steel[3])
    c.hline(14, 18, 9, steel[4])
    c.hline(29, 33, 9, steel[4])

    # --- 6) Crimson J-Hooks & Wide 7ft Loaded Olympic Barbell (x=1..46, y=12..23) ---
    # Heavy crimson J-cups on front uprights
    c.rect(7, 16, 10, 19, red[3])
    c.vline(7, 16, 18, red[4])
    c.hline(7, 10, 19, red[1])
    c.rect(37, 16, 40, 19, red[3])
    c.vline(37, 16, 18, red[4])
    c.hline(37, 40, 19, red[1])

    # 7ft Olympic chrome barbell shaft spanning x=1..46
    c.hline(1, 46, 17, steel[6])
    c.hline(12, 35, 17, white[6])  # Center chrome gleam
    c.hline(1, 46, 18, steel[3])
    c.set(16, 17, steel[4])        # Knurl ring mark left
    c.set(31, 17, steel[4])        # Knurl ring mark right

    # Left Color-Coded Olympic Bumper Stack (x=1..7)
    # 25kg Red bumper (x=6..7, y=12..23)
    c.rect(6, 12, 7, 23, red[3])
    c.hline(6, 7, 12, red[0])
    c.hline(6, 7, 13, red[5])
    c.vline(6, 14, 16, red[4])
    c.rect(6, 17, 7, 18, steel[5])  # Steel center hub
    c.hline(6, 7, 22, red[1])
    c.hline(6, 7, 23, red[0])
    # 20kg Blue bumper (x=4..5, y=13..22)
    c.rect(4, 13, 5, 22, blue[3])
    c.hline(4, 5, 13, blue[0])
    c.hline(4, 5, 14, blue[5])
    c.vline(4, 15, 17, blue[4])
    c.hline(4, 5, 21, blue[1])
    c.hline(4, 5, 22, blue[0])
    # 15kg Black bumper (x=3, y=14..21)
    c.vline(3, 14, 21, kuro[2])
    c.set(3, 14, kuro[0])
    c.set(3, 15, kuro[4])
    c.set(3, 21, kuro[0])
    # Olympic collar & chrome sleeve end (x=1..2, y=16..19)
    c.rect(1, 17, 2, 18, steel[5])
    c.vline(2, 16, 19, steel[3])
    c.set(2, 16, red[4])  # Quick-release collar lever

    # Right Color-Coded Olympic Bumper Stack (x=40..46)
    # 25kg Red bumper (x=40..41, y=12..23)
    c.rect(40, 12, 41, 23, red[3])
    c.hline(40, 41, 12, red[0])
    c.hline(40, 41, 13, red[5])
    c.vline(40, 14, 16, red[4])
    c.rect(40, 17, 41, 18, steel[5])
    c.hline(40, 41, 22, red[1])
    c.hline(40, 41, 23, red[0])
    # 20kg Blue bumper (x=42..43, y=13..22)
    c.rect(42, 13, 43, 22, blue[3])
    c.hline(42, 43, 13, blue[0])
    c.hline(42, 43, 14, blue[5])
    c.vline(42, 15, 17, blue[4])
    c.hline(42, 43, 21, blue[1])
    c.hline(42, 43, 22, blue[0])
    # 15kg Black bumper (x=44, y=14..21)
    c.vline(44, 14, 21, kuro[2])
    c.set(44, 14, kuro[0])
    c.set(44, 15, kuro[4])
    c.set(44, 21, kuro[0])
    # Olympic collar & chrome sleeve end (x=45..46, y=16..19)
    c.rect(45, 17, 46, 18, steel[5])
    c.vline(45, 16, 19, steel[3])
    c.set(45, 16, red[4])

    return c.save("kr-gym-power-rack.png")


# ---------------------------------------------------------------------------
# 5. kr-gym-treadmill-pair.png (48x32, 3x2 tiles, floor)
# ---------------------------------------------------------------------------
def build_gym_treadmill_pair() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    kawara = R["kawara"]
    steel = R["steel"]
    asphalt = R["asphalt"]
    pavement = R["pavement"]
    navy = R["navy"]
    teal = R["teal"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    blue = R["blue"]
    pink = R["pink"]
    white = R["white"]

    for idx, x0 in enumerate((2, 25)):
        # --- Running Deck & Belt (x0+1..x0+19, y=15..30) ---
        # Floor contact shadow
        c.hline(x0 + 2, x0 + 18, 30, pavement[0])

        # Outer deck side rails (x0+1..x0+19, y=16..29)
        c.rect(x0 + 1, 16, x0 + 19, 29, kuro[1])
        c.vline(x0 + 1, 16, 28, kuro[3])
        c.vline(x0 + 19, 16, 28, kuro[0])

        # Non-slip foot rails + high-visibility yellow safety side strips!
        c.vline(x0 + 2, 16, 28, kuro[2])
        c.vline(x0 + 18, 16, 28, kuro[2])
        c.vline(x0 + 3, 17, 27, yellow[4])
        c.set(x0 + 3, 17, yellow[5])
        c.vline(x0 + 17, 17, 27, yellow[4])
        c.set(x0 + 17, 17, yellow[5])

        # Dark textured running belt (x0+4..x0+16, y=16..28)
        c.rect(x0 + 4, 16, x0 + 16, 28, asphalt[1])
        c.hline(x0 + 4, x0 + 16, 16, asphalt[0])
        for by in range(17, 28):
            if by % 3 == 0:
                c.hline(x0 + 5, x0 + 15, by, asphalt[2])
            elif by < 20:
                c.hline(x0 + 5, x0 + 10, by, asphalt[2])
        # Subtle white/silver belt alignment chevron mark in center of belt
        c.hline(x0 + 9, x0 + 11, 22, steel[4])
        c.set(x0 + 10, 21, steel[5])

        # Molded rear roller endcaps & exposed cylindrical steel roller (y=28..30)
        c.rect(x0 + 1, 28, x0 + 4, 30, kuro[2])
        c.hline(x0 + 1, x0 + 4, 30, kuro[0])
        c.set(x0 + 2, 29, orange[4])  # Safety reflector dot
        c.rect(x0 + 16, 28, x0 + 19, 30, kuro[1])
        c.hline(x0 + 16, x0 + 19, 30, kuro[0])
        c.set(x0 + 18, 29, orange[3])
        c.hline(x0 + 5, x0 + 15, 29, steel[4])  # Rear steel roller
        c.hline(x0 + 5, x0 + 8, 29, steel[5])

        # --- Sloped 3/4 Front Motor Shroud (x0+3..x0+17, y=12..15) ---
        c.rect(x0 + 3, 12, x0 + 17, 15, kuro[2])
        c.hline(x0 + 4, x0 + 16, 12, kuro[4])
        c.hline(x0 + 3, x0 + 17, 15, kuro[0])
        # Motor cooling vent louvers & accent stripe
        c.hline(x0 + 5, x0 + 8, 13, kuro[0])
        c.hline(x0 + 12, x0 + 15, 13, kuro[0])
        c.hline(x0 + 9, x0 + 11, 14, teal[4] if idx == 0 else orange[4])

        # --- Sweeping Ergonomic Side Handrails & Uprights (y=9..16) ---
        # Left handrail curving outward to x0..x0+2
        c.vline(x0 + 2, 9, 16, steel[3])
        c.vline(x0 + 3, 10, 15, kuro[1])
        c.vline(x0, 10, 13, kuro[3])
        c.vline(x0 + 1, 10, 14, kuro[4])
        c.set(x0 + 1, 15, kuro[2])
        # Right handrail curving outward to x0+18..x0+20
        c.vline(x0 + 18, 9, 16, steel[2])
        c.vline(x0 + 17, 10, 15, kuro[1])
        c.vline(x0 + 20, 10, 13, kuro[0])
        c.vline(x0 + 19, 10, 14, kuro[3])
        c.set(x0 + 19, 15, kuro[1])

        # --- Inclined Commercial Touchscreen Console (x0+2..x0+18, y=2..10) ---
        c.hline(x0 + 4, x0 + 16, 2, kuro[1])
        c.hline(x0 + 3, x0 + 17, 3, kuro[5])  # Top lit console bevel
        c.rect(x0 + 2, 4, x0 + 18, 9, kuro[2])
        c.vline(x0 + 2, 4, 9, kuro[4])
        c.vline(x0 + 18, 4, 9, kuro[0])

        # Touchscreen UI (x0+4..x0+13, y=4..8)
        c.rect(x0 + 4, 4, x0 + 13, 8, navy[0])
        if idx == 0:
            # Treadmill 1: 400m stadium oval track + orange pace/HR readout
            c.box(x0 + 5, 5, x0 + 9, 7, teal[4], navy[1])
            c.set(x0 + 6, 5, teal[5])
            c.hline(x0 + 11, x0 + 12, 5, orange[4])
            c.hline(x0 + 11, x0 + 12, 7, white[6])
        else:
            # Treadmill 2: Hill-climb interval bar chart + heart-rate line
            c.vline(x0 + 5, 7, 7, orange[3])
            c.vline(x0 + 6, 6, 7, orange[4])
            c.vline(x0 + 7, 5, 7, orange[5])
            c.vline(x0 + 8, 6, 7, yellow[4])
            c.hline(x0 + 10, x0 + 12, 6, teal[5])
            c.set(x0 + 11, 5, red[4])

        # Cupholder pocket + sports water bottle / shaker (x0+15..x0+17, y=4..8)
        c.rect(x0 + 15, 5, x0 + 17, 8, kuro[0])
        if idx == 0:
            c.set(x0 + 16, 4, white[6])
            c.rect(x0 + 15, 5, x0 + 16, 7, blue[4])
        else:
            c.set(x0 + 16, 4, kuro[3])
            c.rect(x0 + 15, 5, x0 + 16, 7, pink[4])

        # Front crossbar with silver heart-rate sensors & red emergency stop lanyard (y=9..10)
        c.hline(x0 + 2, x0 + 18, 9, kuro[3])
        c.hline(x0 + 5, x0 + 7, 9, steel[5])    # Left pulse sensor
        c.hline(x0 + 13, x0 + 15, 9, steel[5])  # Right pulse sensor
        c.set(x0 + 10, 9, red[4])               # Red safety stop clip
        c.set(x0 + 10, 10, red[3])              # Lanyard cord

    return c.save("kr-gym-treadmill-pair.png")


# ---------------------------------------------------------------------------
# 6. kr-gym-dumbbell-inbody.png (48x32, 3x2 tiles, wall)
# ---------------------------------------------------------------------------
def build_gym_dumbbell_inbody() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    tile = R["tile"]
    asphalt = R["asphalt"]
    pavement = R["pavement"]
    red = R["red"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    green = R["green"]
    yellow = R["yellow"]
    orange = R["orange"]

    # =========================================================================
    # LEFT 2 TILES (x=1..31): Gym Wall Mirror Strip + 2-Tier Dumbbell Rack
    # =========================================================================
    # 1) Framed Gym Wall Mirror Strip (x=3..29, y=2..11)
    c.box(3, 2, 29, 11, kuro[1], glass[5])
    c.hline(3, 29, 2, kuro[3])
    c.vline(3, 2, 11, kuro[2])
    c.hline(4, 28, 12, cw[0])  # Subtle wall shadow under mirror frame
    # Mirror interior gradient & diagonal specular streaks
    c.rect(4, 3, 28, 5, cw[4])
    c.rect(4, 6, 28, 8, glass[5])
    c.rect(4, 9, 28, 10, glass[4])
    for mx in (7, 8, 18, 19, 24):
        for s in range(7):
            rx = mx + s
            ry = 3 + s
            if 4 <= rx <= 28 and 3 <= ry <= 10:
                c.set(rx, ry, white[6] if mx in (7, 18) else glass[6])
    # Subtle reflected dark silhouettes along bottom of mirror (y=10)
    for rx in range(5, 28, 4):
        c.hline(rx, rx + 1, 10, tile[3])

    # 2) Commercial 2-Tier Angled Dumbbell Rack (x=1..31, y=14..30)
    # A-frame side & center steel legs
    for lx in (1, 15, 29):
        w_l = 2 if lx == 15 else 3
        c.rect(lx, 15, lx + w_l - 1, 29, kuro[2])
        c.vline(lx, 15, 29, kuro[4] if lx < 20 else kuro[3])
        c.vline(lx + w_l - 1, 15, 29, kuro[0])
        c.rect(lx, 29, lx + w_l - 1, 30, asphalt[1])
        c.hline(lx, lx + w_l - 1, 30, asphalt[0])
    # Extra flared front foot pads at x=4 & x=28
    c.rect(1, 29, 4, 30, asphalt[1])
    c.hline(1, 4, 29, asphalt[3])
    c.rect(28, 29, 31, 30, asphalt[1])
    c.hline(28, 31, 29, asphalt[3])
    c.hline(5, 14, 28, pavement[0])
    c.hline(17, 27, 28, pavement[0])

    # Upper saddle shelf rail (x=3..29, y=18..19)
    c.hline(3, 29, 18, kuro[3])
    c.hline(3, 29, 19, kuro[0])

    # Upper Tier: 5 graduated pairs from polished chrome (left) to urethane (right)
    upper_pairs = [
        # (x_start, width, is_chrome, tag_col)
        (4, 4, True, None),
        (9, 4, True, None),
        (14, 4, False, teal[4]),
        (19, 4, False, blue[4]),
        (24, 5, False, yellow[4]),
    ]
    for px, pw, is_chrome, tag_col in upper_pairs:
        for dx in (px, px + 2 if pw == 4 else px + 3):
            hw = 1 if pw == 4 else 2
            if is_chrome:
                # Light chrome dumbbell: rear head y=14..15, handle y=16, front head y=17..18
                c.rect(dx, 14, dx + hw - 1, 15, steel[5])
                c.set(dx, 14, white[6])
                c.vline(dx, 16, 16, steel[4])
                c.rect(dx, 17, dx + hw - 1, 18, steel[5])
                c.set(dx, 17, white[6])
                c.set(dx, 18, steel[3])
            else:
                # Medium urethane/hex dumbbell
                c.rect(dx, 14, dx + hw - 1, 15, kuro[2])
                c.set(dx, 14, kuro[4])
                c.rect(dx, 16, dx + hw - 1, 16, steel[5])
                c.rect(dx, 17, dx + hw - 1, 18, kuro[1])
                if tag_col is not None:
                    c.set(dx, 17, tag_col)

    # Lower saddle shelf rail (x=3..29, y=26..27)
    c.hline(3, 29, 26, kuro[3])
    c.hline(3, 29, 27, kuro[0])

    # Lower Tier: 4 heavy wide pairs of black hex/urethane dumbbells (y=21..26)
    lower_pairs = [
        (4, green[4]),
        (10, blue[4]),
        (17, red[4]),
        (23, orange[4]),
    ]
    for px, dot_col in lower_pairs:
        for dx in (px, px + 3):
            # Chunky 2px-wide dumbbell heads
            c.rect(dx, 21, dx + 1, 22, kuro[2])
            c.set(dx, 21, kuro[4])
            c.set(dx + 1, 22, kuro[0])
            # Chrome knurled handle
            c.hline(dx, dx + 1, 23, steel[5])
            # Front heavy hex head with color weight indicator
            c.rect(dx, 24, dx + 1, 26, kuro[1])
            c.set(dx, 24, kuro[3])
            c.set(dx, 25, dot_col)
            c.set(dx + 1, 26, kuro[0])

    # =========================================================================
    # RIGHT 1 TILE (x=33..46, y=3..30): Iconic Korean InBody Analyzer Stand
    # =========================================================================
    # 1) Rounded Footplate Scale Base with 4 Metal Electrodes (x=34..46, y=23..30)
    c.hline(36, 44, 23, cw[4])
    c.rect(35, 24, 45, 28, cw[4])
    c.rect(34, 25, 46, 28, cw[3])
    c.hline(35, 45, 24, white[5])
    c.vline(34, 25, 28, cw[2])
    c.vline(46, 25, 28, cw[0])
    # Dark base skirt & floor shadow
    c.hline(34, 46, 29, kuro[1])
    c.hline(35, 45, 30, kuro[0])
    c.hline(37, 43, 30, pavement[0])

    # 4 Brushed Stainless Footplate Electrodes (forefoot + heel on left & right)
    for ex in (36, 42):
        c.rect(ex, 24, ex + 2, 25, steel[5])  # Forefoot metal pad
        c.set(ex, 24, steel[6])
        c.hline(ex, ex + 2, 26, cw[2])        # Insulating gap
        c.rect(ex, 27, ex + 2, 28, steel[4])  # Heel metal pad
        c.set(ex, 27, steel[5])
    c.rect(39, 25, 41, 26, kuro[2])           # Center ankle guide hub

    # 2) Vertical Column (x=38..42, y=11..23)
    c.rect(38, 11, 42, 23, cw[3])
    c.vline(38, 11, 23, white[5])
    c.vline(39, 11, 23, cw[4])
    c.vline(40, 12, 22, kuro[2])              # Signature dark center inlay
    c.vline(42, 11, 23, cw[1])

    # 3) Swing-Out Articulated Handgrip Electrodes (x=33..37 left, x=43..46 right, y=11..18)
    # Left pivot arm & vertical thumb/palm electrode grip
    c.hline(34, 37, 13, kuro[2])
    c.hline(34, 37, 14, steel[3])
    c.rect(33, 11, 34, 18, kuro[2])
    c.vline(33, 11, 18, kuro[3])
    c.rect(33, 11, 34, 12, steel[6])          # Upper thumb sensor
    c.rect(33, 15, 34, 17, steel[5])          # Palm metal electrode

    # Right pivot arm & vertical thumb/palm electrode grip
    c.hline(43, 45, 13, kuro[2])
    c.hline(43, 45, 14, steel[2])
    c.rect(45, 11, 46, 18, kuro[1])
    c.vline(46, 11, 18, kuro[0])
    c.rect(45, 11, 46, 12, steel[5])          # Upper thumb sensor
    c.rect(45, 15, 46, 17, steel[4])          # Palm metal electrode

    # 4) InBody Head Unit & Body-Composition LCD Chart Screen (x=36..44, y=3..11)
    c.hline(37, 43, 3, white[6])
    c.rect(36, 4, 44, 11, cw[4])
    c.vline(36, 4, 11, white[5])
    c.vline(44, 4, 11, cw[1])
    c.hline(36, 44, 11, cw[2])
    # Iconic burgundy/red "InBody" logo mark at top bezel
    c.hline(38, 40, 4, red[3])
    c.set(38, 4, red[4])
    # Bright medical LCD screen (x=37..43, y=5..10)
    c.rect(37, 5, 43, 10, white[6])
    c.hline(37, 43, 5, navy[2])               # Screen header bar
    c.hline(38, 40, 7, blue[4])               # Weight bar
    c.hline(38, 42, 8, teal[4])               # Skeletal muscle bar (D-shape!)
    c.hline(38, 39, 9, orange[4])             # Body-fat bar
    c.set(42, 7, red[4])                      # InBody score highlight

    return c.save("kr-gym-dumbbell-inbody.png")


def main() -> int:
    builders = [
        build_study_carrel_row,
        build_study_kiosk_coffee,
        build_study_group_board,
        build_gym_power_rack,
        build_gym_treadmill_pair,
        build_gym_dumbbell_inbody,
    ]
    allowed = load_palette(PALETTE_PATH)
    reports = []
    for fn in builders:
        out = fn()
        rep = verify_sprite(out, allowed, forbid_pure_black=True)
        reports.append(rep)

    print("| Sprite | Size | Opaque | Colors | pv | av | pure_black | Status | SHA256 (12) |")
    print("|---|---:|---:|---:|---:|---:|---:|---|---|")
    all_ok = True
    for r in reports:
        status = "PASS" if r.ok else f"FAIL ({'; '.join(r.errors)})"
        if not r.ok:
            all_ok = False
        print(
            f"| `{r.path.name}` | {r.width}x{r.height} | {r.opaque_pixels} | "
            f"{r.unique_colors} | {r.palette_violations} | {r.alpha_violations} | "
            f"{r.pure_black_pixels} | **{status}** | `{r.pixel_sha256[:12]}` |"
        )
    print(f"\nSummary: {sum(1 for r in reports if r.ok)}/{len(reports)} PASS")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
