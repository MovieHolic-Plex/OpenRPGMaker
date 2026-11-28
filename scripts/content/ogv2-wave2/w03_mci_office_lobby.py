#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 3: Modern City Interior — Office & Lobby Pack (Pure 1-Pass).

Generates 6 locked-palette 3/4 pixel-art sprites into:
  tiledata/modern-city/ogv2-wave2-mci/pieces/

Targets:
  1. mci-shelf-office.png   (32x32, wall)  - Tall Walnut-and-Steel Office Binder Bookcase
  2. mci-filing.png         (32x32, wall)  - Twin Lateral Steel Office Filing Cabinets
  3. mci-coffee-station.png (32x32, wall)  - Office Breakroom Espresso & Water Dispenser Bar
  4. mci-desk-pc.png        (32x32, floor) - Modern Office PC Workstation Desk
  5. mci-elevator.png       (32x32, wall)  - Commercial Brushed-Steel Elevator Portal
  6. mci-reception.png      (48x32, floor) - Lobby Marble-and-Walnut Concierge Reception Counter
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata" / "modern-city" / "ogv2-wave2-mci" / "pieces"

Color = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: Color) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


def draw_binder_row(
    c: Canvas,
    R: dict[str, list[Color]],
    y_top: int,
    y_bot: int,
    specs: list[tuple[int, int, str, int, int, Color | None]],
) -> None:
    """Draw a row of vertical 2px ring binders with spine labels & finger holes."""
    for x, top_off, ramp_name, hi_idx, lo_idx, label_col in specs:
        ramp = R[ramp_name]
        yt = y_top + top_off
        c.vline(x, yt, y_bot, ramp[hi_idx])
        c.vline(x + 1, yt, y_bot, ramp[lo_idx])
        # Subtle darker top crease on right half of spine
        c.px(x + 1, yt, ramp[max(0, lo_idx - 1)])
        # Spine label near upper third
        lbl = label_col if label_col is not None else R["white"][6]
        lbl_sh = R["white"][4] if label_col is None else label_col
        if yt + 1 <= y_bot - 1:
            c.px(x, yt + 1, lbl)
            c.px(x + 1, yt + 1, lbl_sh)
        # Finger pull ring near bottom if tall enough
        if y_bot - yt >= 3:
            c.px(x, y_bot - 1, R["kuro"][1])


def build_shelf_office(R: dict[str, list[Color]]) -> Canvas:
    """1. mci-shelf-office.png (32x32, wall): Tall Walnut-and-Steel Office Binder Bookcase."""
    c = Canvas(32, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    white = R["white"]
    cream = R["cream"]
    kinari = R["kinari"]

    # Floor contact shadow
    c.hline(3, 29, 31, R["pavement"][0])
    c.px(2, 31, R["pavement"][1])
    c.px(30, 31, R["pavement"][1])

    # 3/4 Top wood cornice (x=2..29, y=2..6)
    c.hline(3, 28, 2, wood[1])
    c.rect(3, 3, 18, 4, cedar[4])
    c.rect(19, 3, 28, 4, cedar[3])
    c.hline(4, 15, 4, cedar[5])
    # Subtle wood grain on top plane
    for gx in (5, 11, 16, 23):
        c.px(gx, 3, cedar[3])
    # Cornice front bevel & dark molding
    c.hline(3, 20, 5, cedar[5])
    c.hline(21, 28, 5, cedar[4])
    c.hline(3, 28, 6, wood[1])
    # Steel corner caps on cornice
    c.px(2, 3, steel[2])
    c.px(2, 4, steel[4])
    c.px(2, 5, steel[5])
    c.px(2, 6, steel[1])
    c.px(29, 3, steel[1])
    c.px(29, 4, steel[3])
    c.px(29, 5, steel[4])
    c.px(29, 6, steel[0])

    # Organic Top Props breaking cornice silhouette (y=0..4)
    # (a) Left Archive Storage Box (x=5..12, y=1..4)
    c.hline(6, 11, 1, kinari[1])
    c.hline(6, 9, 1, cream[6])
    c.px(10, 1, cream[5])
    c.px(5, 2, kinari[1])
    c.hline(6, 10, 2, cream[5])
    c.px(11, 2, cream[3])
    c.px(12, 2, kinari[0])
    c.px(5, 3, kinari[1])
    c.hline(6, 9, 3, cream[4])
    c.px(10, 3, cream[3])
    c.px(11, 3, kinari[2])
    c.px(12, 3, kinari[0])
    c.px(8, 3, wood[1])  # handle slot
    c.px(9, 3, R["blue"][3])  # box label
    c.px(5, 4, kinari[0])
    c.hline(6, 10, 4, cream[3])
    c.px(11, 4, kinari[1])
    c.px(12, 4, cedar[2])  # cast shadow on cornice

    # (b) Small Trailing Succulent Pot (x=15..18, y=1..4)
    c.px(16, 1, R["foliage"][5])
    c.px(17, 1, R["foliage"][4])
    c.px(15, 2, R["foliage"][4])
    c.px(16, 2, R["foliage"][6])
    c.px(17, 2, R["foliage"][3])
    c.px(18, 2, R["foliage"][2])
    c.px(15, 3, R["brick"][2])
    c.px(16, 3, R["brick"][5])
    c.px(17, 3, R["brick"][4])
    c.px(18, 3, R["brick"][1])
    c.px(16, 4, R["brick"][3])
    c.px(17, 4, R["brick"][2])
    c.px(18, 4, cedar[2])

    # (c) Brass Desk Globe (x=21..25, y=0..4)
    c.px(22, 0, R["blue"][3])
    c.px(23, 0, R["blue"][4])
    c.px(24, 0, R["yellow"][4])
    c.px(21, 1, R["blue"][4])
    c.px(22, 1, R["green"][4])
    c.px(23, 1, R["green"][5])
    c.px(24, 1, R["blue"][3])
    c.px(25, 1, R["yellow"][4])
    c.px(21, 2, R["blue"][2])
    c.px(22, 2, R["blue"][3])
    c.px(23, 2, R["green"][3])
    c.px(24, 2, R["blue"][1])
    c.px(25, 2, R["yellow"][3])
    c.px(22, 3, R["yellow"][3])
    c.px(23, 3, R["yellow"][4])
    c.px(24, 3, R["yellow"][2])
    c.px(21, 4, R["yellow"][2])
    c.px(22, 4, R["yellow"][5])
    c.px(23, 4, R["yellow"][4])
    c.px(24, 4, R["yellow"][1])
    c.px(25, 4, cedar[2])

    # Main Bookcase Body & Steel Uprights (x=2..29, y=7..30)
    c.vline(2, 7, 30, steel[1])
    c.vline(3, 7, 29, steel[4])
    c.vline(28, 7, 29, steel[3])
    c.vline(29, 7, 30, steel[0])

    # Deep recessed walnut interior back (x=4..27, y=7..22)
    c.rect(4, 7, 27, 22, dwood[1])
    for sy in (7, 13, 19):
        c.hline(4, 27, sy, dwood[0])

    # Center vertical walnut divider stile
    c.vline(16, 7, 22, wood[2])

    # Shelf 1 Binders (y=7..11)
    draw_binder_row(
        c, R, 7, 11,
        [
            (4, 0, "blue", 4, 2, None),
            (6, 1, "blue", 3, 1, None),
            (8, 0, "red", 4, 2, None),
            (10, 0, "yellow", 4, 2, None),
            (12, 1, "teal", 4, 2, None),
            (14, 0, "white", 5, 3, R["blue"][3]),
            (17, 0, "teal", 3, 1, None),
            (19, 1, "red", 4, 2, None),
            (21, 0, "blue", 4, 2, None),
            (23, 0, "navy", 4, 2, None),
            (25, 1, "yellow", 4, 2, None),
        ],
    )
    c.vline(27, 8, 11, R["teal"][2])
    c.px(27, 9, white[5])

    # Shelf 1 Plank (y=12)
    c.hline(4, 16, 12, cedar[4])
    c.hline(17, 27, 12, cedar[3])
    c.px(3, 12, steel[5])
    c.px(28, 12, steel[4])

    # Shelf 2 Binders & Horizontal Stacked Ledgers (y=13..17)
    draw_binder_row(
        c, R, 13, 17,
        [
            (4, 0, "teal", 4, 2, None),
            (6, 0, "teal", 3, 1, None),
            (8, 1, "white", 6, 3, R["red"][3]),
            (10, 0, "blue", 4, 2, None),
            (12, 0, "blue", 3, 1, None),
            (14, 1, "yellow", 4, 2, None),
            (17, 0, "red", 4, 2, None),
            (19, 0, "red", 3, 1, None),
        ],
    )
    # Slightly leaning binder + horizontal stacked binders on right of Shelf 2
    c.px(21, 14, R["blue"][4])
    c.px(21, 15, white[6])
    c.px(22, 16, R["blue"][3])
    c.px(22, 17, R["blue"][2])
    c.hline(23, 27, 14, R["yellow"][4])
    c.hline(23, 27, 15, white[6])
    c.hline(23, 27, 16, R["teal"][3])
    c.hline(23, 27, 17, white[5])

    # Shelf 2 Plank (y=18)
    c.hline(4, 16, 18, cedar[4])
    c.hline(17, 27, 18, cedar[3])
    c.px(3, 18, steel[5])
    c.px(28, 18, steel[4])

    # Shelf 3 Binders & Magazine File Boxes (y=19..22)
    draw_binder_row(
        c, R, 19, 22,
        [
            (4, 0, "red", 4, 2, None),
            (6, 0, "yellow", 4, 2, None),
            (8, 1, "blue", 4, 2, None),
            (10, 0, "white", 5, 3, R["teal"][3]),
            (17, 0, "blue", 4, 2, None),
            (19, 0, "teal", 4, 2, None),
            (21, 1, "red", 4, 2, None),
            (23, 0, "yellow", 4, 2, None),
            (25, 0, "blue", 3, 1, None),
        ],
    )
    # Twin cream archive magazine boxes at x=12..15
    c.rect(12, 19, 13, 22, cream[4])
    c.rect(14, 19, 15, 22, cream[3])
    c.px(12, 20, white[6])
    c.px(14, 20, white[6])
    c.px(13, 21, wood[1])
    c.px(15, 21, wood[1])
    c.vline(27, 19, 22, R["white"][4])

    # Waist Shelf Rail (y=23)
    c.hline(3, 28, 23, steel[2])
    c.hline(4, 16, 23, cedar[4])
    c.hline(17, 27, 23, cedar[3])

    # Lower Walnut Cabinet Doors (x=4..27, y=24..29)
    # Left door (x=4..15)
    c.rect(4, 24, 15, 29, cedar[3])
    c.hline(4, 14, 24, cedar[4])
    c.vline(4, 24, 29, cedar[4])
    c.hline(4, 15, 29, wood[2])
    c.vline(15, 24, 29, dwood[1])  # center door seam
    c.rect(5, 25, 13, 28, wood[4])
    c.vline(7, 25, 28, cedar[2])
    c.vline(11, 25, 28, wood[3])
    # Left steel door handle
    c.px(14, 25, steel[6])
    c.vline(14, 26, 27, steel[5])

    # Right door (x=16..27)
    c.rect(16, 24, 27, 29, cedar[2])
    c.hline(16, 26, 24, cedar[3])
    c.vline(16, 24, 28, cedar[4])
    c.hline(16, 27, 29, wood[1])
    c.vline(27, 24, 29, wood[2])
    c.rect(18, 25, 26, 28, wood[3])
    c.vline(20, 25, 28, cedar[2])
    c.vline(24, 25, 28, wood[2])
    # Right steel door handle
    c.px(17, 25, steel[6])
    c.vline(17, 26, 27, steel[5])

    # Steel Plinth & Feet (y=30)
    c.px(3, 30, steel[2])
    c.hline(4, 27, 30, kuro[0])
    c.hline(5, 14, 30, kuro[1])
    c.px(28, 30, steel[1])

    return c


def build_filing(R: dict[str, list[Color]]) -> Canvas:
    """2. mci-filing.png (32x32, wall): Twin Lateral Steel Office Filing Cabinets."""
    c = Canvas(32, 32)
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    kuro = R["kuro"]
    cream = R["cream"]

    # Floor contact shadow
    c.hline(3, 29, 31, R["pavement"][0])
    c.px(2, 31, R["pavement"][1])
    c.px(30, 31, R["pavement"][1])

    # 3/4 Brushed Cool-Steel Top Plane (x=2..29, y=7..13)
    c.hline(3, 28, 7, steel[2])
    c.rect(3, 8, 28, 12, cw[2])
    # Diagonal brushed steel sheen across top plane
    for y in range(8, 13):
        for x in range(3, 29):
            if 10 <= x + y <= 15 or 24 <= x + y <= 28:
                c.px(x, y, cw[3])
            elif 16 <= x + y <= 18:
                c.px(x, y, cw[4])
            elif x > 24 and y > 10:
                c.px(x, y, steel[4])
    # Side edges & crisp front bevel lip
    c.vline(2, 8, 13, steel[1])
    c.vline(29, 8, 13, steel[0])
    c.hline(3, 19, 13, cw[4])
    c.hline(20, 28, 13, cw[3])
    c.px(2, 13, steel[2])
    c.px(29, 13, steel[1])

    # Organic Props on Top (y=4..10)
    # (a) Inbox Document Wire Tray with White Paper Stack (x=4..13, y=4..10)
    c.hline(5, 12, 4, steel[2])
    c.rect(5, 5, 12, 8, white[6])
    c.hline(6, 9, 5, R["blue"][4])  # letter header
    c.hline(6, 11, 6, cw[2])        # text line 1
    c.hline(6, 10, 7, cw[2])        # text line 2
    c.hline(5, 12, 8, white[4])     # stacked paper edge
    # Dark mesh tray frame
    c.vline(4, 5, 9, kuro[2])
    c.vline(13, 5, 9, kuro[1])
    c.hline(4, 13, 9, kuro[2])
    c.hline(6, 11, 9, white[5])     # front tray opening showing paper stack
    c.hline(5, 13, 10, steel[3])    # tray contact shadow
    c.px(14, 9, steel[3])
    c.px(14, 10, steel[3])

    # (b) Manila File Folder with Red Tab (x=16..21, y=6..10)
    c.hline(17, 19, 6, R["yellow"][4])
    c.px(18, 6, R["red"][4])        # red index tab
    c.rect(16, 7, 21, 9, cream[5])
    c.hline(16, 20, 7, cream[6])
    c.vline(21, 8, 9, white[6])     # crisp white sheet peeking out
    c.hline(16, 21, 10, cream[3])
    c.px(22, 9, steel[3])
    c.px(22, 10, steel[3])

    # (c) Tiny Desktop Stapler (x=23..27, y=7..9)
    c.hline(23, 26, 7, R["red"][4])
    c.px(26, 7, R["red"][3])
    c.hline(24, 27, 8, R["red"][2])
    c.px(23, 8, steel[5])           # chrome staple anvil
    c.hline(23, 27, 9, kuro[2])     # rubber base
    c.hline(24, 28, 10, steel[3])   # shadow

    # Twin 3-Drawer Front Columns (x=3..15 & 16..28, y=14..30)
    c.vline(2, 14, 30, steel[1])
    c.vline(29, 14, 30, steel[0])

    drawer_rows = [(14, 18), (19, 23), (24, 28)]
    for r_idx, (yt, yb) in enumerate(drawer_rows):
        top_hi = cw[4] if r_idx < 2 else cw[3]
        face_main = cw[2] if r_idx == 0 else steel[4]
        face_shade = steel[4] if r_idx == 0 else steel[3]

        # Left column (x=3..15) & Right column (x=16..28)
        for col_idx, (xl, xr) in enumerate([(3, 15), (16, 28)]):
            f_col = face_main if col_idx == 0 else face_shade
            c.rect(xl, yt, xr, yb - 1, f_col)
            c.hline(xl, xr - 1, yt, top_hi)
            c.vline(xl, yt, yb - 1, cw[3] if col_idx == 0 else cw[2])
            c.vline(xr, yt, yb - 1, steel[1] if col_idx == 0 else steel[2])
            c.hline(xl, xr, yb, kuro[1])  # bottom drawer shadow gap

            # White label slot (left of each drawer)
            lx = xl + 1
            c.rect(lx, yt + 1, lx + 2, yt + 2, white[6])
            c.px(lx + 2, yt + 2, white[4])
            tag_col = R["blue"][3] if (r_idx + col_idx) % 2 == 0 else R["teal"][3]
            c.px(lx + 1, yt + 1, tag_col)

            # Recessed chrome pull handle (centered)
            hx = xl + 5
            c.hline(hx, hx + 4, yt + 1, kuro[1])
            c.hline(hx, hx + 4, yt + 2, cw[5])
            c.px(hx + 4, yt + 2, steel[5])

            # Lock dot on top drawer of each column
            if r_idx == 0:
                c.px(xr - 1, yt + 1, kuro[1])
                c.px(xr - 1, yt + 2, steel[5])

    # Recessed Steel Plinth (y=29..30)
    c.hline(3, 28, 29, steel[1])
    c.hline(3, 28, 30, kuro[0])
    c.px(3, 30, steel[1])
    c.px(28, 30, kuro[0])

    return c


def build_coffee_station(R: dict[str, list[Color]]) -> Canvas:
    """3. mci-coffee-station.png (32x32, wall): Office Breakroom Espresso & Water Dispenser Bar."""
    c = Canvas(32, 32)
    glass = R["glass"]
    blue = R["blue"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    asphalt = R["asphalt"]

    # Floor contact shadow
    c.hline(4, 29, 31, R["pavement"][0])
    c.px(3, 31, R["pavement"][1])

    # Slate 3/4 Countertop Base Plane (x=2..29, y=11..16)
    c.hline(3, 28, 11, asphalt[2])
    c.rect(2, 12, 29, 14, asphalt[4])
    c.hline(3, 28, 12, asphalt[3])
    c.vline(2, 12, 16, asphalt[1])
    c.vline(29, 12, 16, kuro[0])
    # Front slate overhang lip
    c.hline(3, 21, 15, asphalt[5])
    c.hline(22, 28, 15, asphalt[4])
    c.hline(3, 28, 16, kuro[2])

    # (a) Left Inverted Blue Water-Jug Dispenser (x=4..10, y=2..14)
    # Polycarbonate Blue Jug (y=2..8)
    c.hline(5, 8, 2, glass[3])
    c.hline(6, 7, 2, glass[6])
    c.rect(4, 3, 9, 7, blue[4])
    c.vline(4, 3, 7, glass[2])
    c.vline(9, 3, 7, blue[1])
    # Air pocket & water meniscus at top of jug
    c.hline(5, 8, 3, glass[5])
    c.hline(5, 8, 4, glass[4])
    c.px(5, 3, white[6])
    c.vline(5, 4, 7, glass[6])  # bright vertical specular highlight
    c.hline(6, 8, 6, blue[3])   # molded jug rib
    c.vline(8, 4, 7, blue[2])
    # Jug neck collar (y=8)
    c.hline(5, 8, 8, glass[2])
    c.hline(6, 7, 8, cw[4])
    # Dispenser Lower Body (x=4..10, y=9..14)
    c.rect(4, 9, 10, 14, cw[4])
    c.hline(4, 9, 9, cw[5])
    c.vline(4, 9, 14, cw[2])
    c.vline(10, 9, 14, steel[2])
    # Recessed tap bay
    c.rect(5, 10, 8, 13, kuro[1])
    c.px(6, 10, R["red"][4])    # hot tap
    c.px(6, 11, R["red"][3])
    c.px(8, 10, blue[4])        # cold tap
    c.px(8, 11, blue[3])
    c.hline(5, 8, 13, steel[4]) # drip grate
    c.hline(4, 10, 14, steel[3])

    # (b) Center Matte-Dark Bean-to-Cup Espresso Machine (x=12..21, y=4..14)
    # Tinted Bean Hopper on top (x=13..20, y=4..6)
    c.hline(14, 19, 4, kuro[2])
    c.hline(15, 17, 4, steel[5])
    c.rect(13, 5, 20, 6, kuro[2])
    c.px(14, 5, wood[4])
    c.px(15, 5, R["cha"][4])
    c.px(16, 5, wood[2])
    c.px(17, 5, R["cha"][3])
    c.px(18, 5, wood[3])
    c.hline(14, 19, 6, dwood[2])
    # Main Matte-Dark Chassis (x=12..21, y=7..14)
    c.rect(12, 7, 21, 14, kuro[2])
    c.hline(12, 20, 7, kuro[4])
    c.vline(12, 7, 14, kuro[3])
    c.vline(21, 7, 14, kuro[0])
    # Control panel with glowing amber LED
    c.rect(13, 8, 20, 9, kuro[1])
    c.px(14, 8, R["orange"][5])
    c.px(15, 8, R["orange"][4])
    c.px(16, 8, R["yellow"][5])
    c.px(18, 8, steel[6])       # chrome dial
    c.px(19, 8, R["green"][4])  # ready dot
    # Brew chamber + steam wand + white mug
    c.rect(13, 10, 19, 13, kuro[0])
    c.px(15, 10, steel[5])      # twin espresso spouts
    c.px(17, 10, steel[5])
    c.vline(20, 10, 12, steel[5])  # steam wand
    # White ceramic mug sitting on drip grate
    c.rect(15, 11, 17, 13, white[6])
    c.px(16, 11, wood[2])       # dark crema top
    c.vline(17, 11, 13, cw[4])
    c.px(18, 12, white[5])      # mug handle
    # Brushed stainless drip tray (y=14)
    c.hline(12, 20, 14, steel[5])
    c.px(14, 14, kuro[2])
    c.px(16, 14, kuro[2])
    c.px(18, 14, kuro[2])
    c.px(21, 14, steel[2])

    # (c) Right Stacked Paper Cups & Tea Caddy (x=23..29, y=6..14)
    # Paper cup stack (x=23..25, y=6..13)
    c.hline(23, 25, 6, white[6])
    c.hline(23, 25, 7, cw[3])
    c.hline(23, 25, 8, white[6])
    c.hline(23, 25, 9, cw[3])
    c.hline(23, 25, 10, white[6])
    c.hline(23, 25, 11, cedar[4])  # kraft corrugated sleeve
    c.hline(23, 25, 12, cedar[3])
    c.hline(23, 25, 13, white[5])
    c.vline(25, 6, 13, cw[2])
    # Wooden Tea & Condiment Caddy (x=26..29, y=9..14)
    c.px(26, 9, R["green"][4])     # matcha packet
    c.px(27, 9, R["green"][5])
    c.px(28, 9, R["yellow"][4])    # chamomile packet
    c.px(29, 10, R["red"][4])      # berry tea packet
    c.px(26, 10, R["green"][3])
    c.px(27, 10, white[6])         # sugar stick
    c.px(28, 10, R["yellow"][3])
    c.rect(26, 11, 29, 14, cedar[3])
    c.hline(26, 28, 11, cedar[5])
    c.vline(29, 11, 14, wood[2])
    c.hline(26, 29, 14, wood[2])

    # Warm Wood-and-Slate 2-Door Base Cabinet (x=3..28, y=17..30)
    c.vline(3, 17, 30, asphalt[1])
    c.vline(28, 17, 30, kuro[0])
    c.hline(4, 27, 17, wood[1])  # overhang shadow

    # Left warm walnut/cedar door (x=4..15, y=18..28)
    c.rect(4, 18, 15, 28, cedar[3])
    c.hline(4, 14, 18, cedar[4])
    c.vline(4, 18, 28, cedar[4])
    c.hline(4, 15, 28, wood[2])
    c.vline(15, 18, 28, dwood[1])
    c.rect(6, 20, 13, 26, wood[4])
    c.vline(8, 20, 26, cedar[2])
    c.vline(11, 20, 26, wood[3])
    c.px(14, 20, steel[6])
    c.vline(14, 21, 23, steel[4])

    # Right warm walnut/cedar door (x=16..27, y=18..28)
    c.rect(16, 18, 27, 28, cedar[2])
    c.hline(16, 26, 18, cedar[3])
    c.vline(16, 18, 27, cedar[4])
    c.hline(16, 27, 28, wood[1])
    c.vline(27, 18, 28, wood[2])
    c.rect(18, 20, 25, 26, wood[3])
    c.vline(20, 20, 26, cedar[2])
    c.vline(23, 20, 26, wood[2])
    c.px(17, 20, steel[6])
    c.vline(17, 21, 23, steel[4])

    # Dark Slate Kickplate Plinth (y=29..30)
    c.hline(4, 27, 29, asphalt[1])
    c.hline(4, 27, 30, kuro[0])

    return c


def build_desk_pc(R: dict[str, list[Color]]) -> Canvas:
    """4. mci-desk-pc.png (32x32, floor): Modern Office PC Workstation Desk."""
    c = Canvas(32, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    cw = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    kuro = R["kuro"]

    # Floor contact shadows under tower, leg & drawer pedestal
    c.hline(2, 9, 30, R["pavement"][0])
    c.hline(20, 29, 30, R["pavement"][0])

    # Recessed Under-Desk Knee-Well Modesty Panel (x=9..20, y=19..26)
    c.rect(9, 19, 20, 20, kuro[0])
    c.rect(9, 21, 20, 25, R["pavement"][0])
    c.hline(9, 20, 26, R["pavement"][1])

    # Left Steel Desk Leg (x=2, y=19..29)
    c.vline(2, 19, 28, steel[3])
    c.px(2, 19, steel[1])
    c.px(2, 29, kuro[1])

    # Dark Under-Desk PC Tower on Left (x=3..8, y=20..29)
    c.hline(3, 8, 20, kuro[2])
    c.rect(3, 21, 7, 29, kuro[1])
    c.vline(3, 21, 28, kuro[3])
    c.vline(8, 21, 29, kuro[0])  # 3/4 right side depth
    # Front I/O & glowing power LED
    c.px(4, 21, R["teal"][5])
    c.px(5, 21, steel[5])
    c.px(6, 21, R["blue"][4])
    # Mesh front panel with faint internal fan glow
    for my in range(23, 28):
        for mx in range(4, 7):
            c.px(mx, my, kuro[2] if (mx + my) % 2 == 0 else kuro[1])
    c.px(5, 25, R["blue"][3])
    c.px(5, 26, R["teal"][3])
    c.hline(3, 8, 29, kuro[0])

    # Right Side 3-Drawer Pedestal (x=21..29, y=19..29)
    c.vline(21, 19, 29, steel[1])
    c.vline(29, 19, 29, steel[0])
    # Drawer 1 (y=19..21)
    c.hline(22, 28, 19, cw[1])
    c.rect(22, 20, 28, 21, cw[4])
    c.hline(24, 26, 20, steel[6])
    c.px(27, 20, kuro[1])  # lock dot
    # Drawer 2 (y=22..24)
    c.hline(22, 28, 22, steel[1])
    c.rect(22, 23, 28, 24, cw[3])
    c.hline(24, 26, 23, steel[6])
    # File Drawer 3 (y=25..28)
    c.hline(22, 28, 25, steel[1])
    c.rect(22, 26, 28, 28, cw[2])
    c.hline(22, 27, 26, cw[3])
    c.hline(24, 26, 26, steel[6])
    c.hline(21, 29, 29, kuro[1])

    # 3/4 Light-Oak & Coolwhite Desktop (x=1..30, y=10..18)
    c.hline(2, 29, 10, wood[2])
    c.rect(2, 11, 29, 12, cw[4])     # rear cable/dock trim strip
    c.hline(3, 28, 11, cw[5])
    c.rect(2, 13, 29, 16, cedar[5])  # warm light-oak work surface
    c.hline(3, 22, 16, cedar[6])
    for gx in (4, 12, 18, 26):
        c.px(gx, 13, cedar[4])
        c.px(gx + 1, 15, cream[5])
    # Desktop outer side bevels & front apron
    c.vline(1, 11, 17, wood[2])
    c.vline(30, 11, 17, wood[1])
    c.hline(2, 22, 17, cream[4])
    c.hline(23, 29, 17, cedar[4])
    c.px(1, 18, kuro[1])
    c.hline(2, 29, 18, steel[1])
    c.px(30, 18, kuro[0])

    # Angled Widescreen Monitor (x=6..21, y=3..13)
    # Bezel (x=6..21, y=3..10)
    c.rect(6, 3, 21, 10, kuro[1])
    c.hline(6, 20, 3, kuro[2])
    c.px(13, 3, steel[5])        # webcam lens
    c.vline(21, 3, 10, kuro[0])
    c.hline(6, 21, 10, kuro[0])
    c.px(20, 10, R["teal"][4])   # monitor power LED

    # Screen UI: Left dark code IDE (x=7..12, y=4..9)
    c.rect(7, 4, 12, 8, R["navy"][0])
    c.hline(7, 8, 4, R["teal"][4])
    c.hline(9, 11, 4, cw[4])
    c.hline(8, 10, 5, R["pink"][4])
    c.px(11, 5, R["yellow"][4])
    c.hline(8, 11, 6, R["green"][4])
    c.hline(7, 9, 7, R["blue"][4])
    c.hline(10, 11, 7, R["orange"][4])
    c.hline(8, 10, 8, R["teal"][3])
    c.hline(7, 12, 9, R["blue"][3])  # IDE status bar

    # Screen UI: Right glowing spreadsheet & chart (x=13..20, y=4..9)
    c.rect(13, 4, 20, 9, white[6])
    c.hline(13, 20, 4, R["green"][3])  # sheet header bar
    c.px(14, 4, R["green"][5])
    c.vline(16, 5, 9, cw[3])           # column divider
    c.hline(13, 20, 7, cw[4])          # row divider
    c.hline(14, 15, 6, R["yellow"][5]) # active cell highlight
    c.px(17, 8, R["blue"][4])          # mini bar chart
    c.vline(18, 6, 8, R["teal"][4])
    c.vline(19, 5, 8, R["blue"][3])

    # Monitor Stand (x=11..16, y=11..13)
    c.vline(13, 11, 12, steel[3])
    c.vline(14, 11, 12, steel[5])
    c.hline(11, 16, 12, steel[5])
    c.hline(11, 16, 13, steel[3])

    # Articulated Desk Lamp on Right (x=24..28, y=4..11)
    c.hline(24, 26, 4, steel[5])
    c.hline(24, 27, 5, steel[3])
    c.hline(24, 26, 6, R["yellow"][5])  # warm glowing LED diffuser
    c.px(25, 6, cream[6])
    c.px(27, 6, steel[4])
    c.px(28, 7, steel[5])
    c.px(28, 8, steel[4])
    c.px(27, 9, steel[3])
    c.hline(25, 28, 10, steel[5])
    c.hline(25, 28, 11, steel[2])

    # Warm notepad pool under lamp + mug + keyboard + mouse
    c.rect(23, 13, 26, 15, cream[6])
    c.hline(23, 26, 13, R["yellow"][5])
    c.px(27, 14, R["red"][3])  # pen

    # Ceramic Mug on Left (x=3..5, y=12..15)
    c.rect(3, 12, 5, 15, R["blue"][4])
    c.hline(3, 5, 12, white[6])
    c.px(4, 12, wood[2])
    c.vline(5, 13, 15, R["blue"][2])

    # Keyboard (x=8..17, y=14..16) & Mouse (x=19..21, y=14..16)
    c.rect(8, 14, 17, 16, kuro[2])
    c.hline(9, 16, 14, white[6])
    c.hline(9, 16, 15, cw[4])
    c.px(9, 14, R["teal"][4])
    c.px(16, 15, R["orange"][4])
    c.rect(19, 14, 21, 16, kuro[2])
    c.px(20, 14, white[6])
    c.px(20, 15, cw[4])

    return c


def build_elevator(R: dict[str, list[Color]]) -> Canvas:
    """5. mci-elevator.png (32x32, wall): Commercial Brushed-Steel Elevator Portal."""
    c = Canvas(32, 32)
    stone = R["stone"]
    tile = R["tile"]
    steel = R["steel"]
    cw = R["coolwhite"]
    kuro = R["kuro"]

    # Floor contact shadow
    c.hline(2, 29, 31, R["pavement"][0])

    # Sculpted Stone/Granite Architrave Surround (x=1..30, y=1..30)
    # Stepped crown cornice (y=1, x=2..29)
    c.hline(2, 29, 1, stone[2])
    c.hline(3, 24, 1, stone[5])
    c.hline(25, 28, 1, stone[4])

    # Full granite surround body (x=1..30, y=2..30)
    c.rect(1, 2, 30, 30, stone[4])
    # Outer dark stone contour & sunlit inner bevel
    c.vline(1, 2, 30, stone[1])
    c.vline(2, 2, 29, stone[6])
    c.hline(2, 28, 2, stone[6])
    c.vline(29, 2, 29, stone[3])
    c.vline(30, 2, 30, stone[0])

    # Sculpted granite block mortar joints & subtle mineral speckles
    for jy in (11, 18, 25):
        c.hline(2, 4, jy, stone[2])
        c.hline(27, 29, jy, stone[2])
        c.hline(2, 4, jy + 1, stone[5])
        c.hline(27, 29, jy + 1, stone[4])
    for sx, sy in [(3, 4), (7, 4), (24, 3), (3, 15), (3, 22), (28, 10), (28, 27)]:
        c.px(sx, sy, tile[4])

    # Inner Slate/Tile Chamfered Jamb Frame (x=4..27, y=6..30)
    c.hline(4, 27, 6, tile[2])
    c.vline(4, 6, 30, tile[3])
    c.vline(27, 6, 30, tile[1])

    # Overhead Dark Digital Floor Indicator (x=10..21, y=2..5)
    c.vline(9, 2, 5, tile[1])
    c.vline(22, 2, 5, tile[1])
    c.rect(10, 2, 21, 5, kuro[0])
    # Glowing "▲07" in orange[4..5] / red[4..5]
    # Up arrow ▲ (x=10..12, y=3..4)
    c.px(11, 3, R["red"][5])
    c.px(10, 4, R["red"][4])
    c.px(11, 4, R["orange"][5])
    c.px(12, 4, R["red"][4])
    # Digit "0" (x=14..16, y=2..5)
    c.hline(14, 16, 2, R["orange"][5])
    c.px(14, 3, R["orange"][5])
    c.px(16, 3, R["orange"][4])
    c.px(14, 4, R["orange"][4])
    c.px(16, 4, R["orange"][4])
    c.hline(14, 16, 5, R["orange"][4])
    # Digit "7" (x=18..20, y=2..5)
    c.hline(18, 20, 2, R["orange"][5])
    c.px(20, 3, R["orange"][5])
    c.px(19, 4, R["orange"][4])
    c.px(19, 5, R["orange"][4])

    # Center-Parting Satin Stainless Doors (x=5..26, y=7..30)
    # Recessed transom soffit with downlights (y=7)
    c.hline(5, 26, 7, kuro[1])
    c.hline(9, 10, 7, cw[4])
    c.hline(21, 22, 7, cw[4])

    # Inner steel door jambs (x=5 & x=26)
    c.vline(5, 8, 29, steel[2])
    c.vline(26, 8, 29, steel[1])

    # Satin stainless door panels: Left (x=6..14) & Right (x=16..25), seam at x=15
    for y in range(8, 29):
        for x in range(6, 26):
            if x == 15:
                continue
            d = x + y
            # Diagonal metallic sheen bands
            if d in (21, 22, 34, 35):
                col = steel[6]
            elif d in (20, 23, 33, 36):
                col = cw[4] if x < 15 else steel[5]
            elif x >= 24:
                col = steel[3]
            elif (x + y * 3) % 7 == 0:
                col = steel[3]
            else:
                col = steel[4]
            c.px(x, y, col)

    # Door edge highlights & center parting seam
    c.vline(6, 8, 28, steel[5])
    c.vline(15, 7, 29, kuro[1])   # crisp center parting seam
    c.vline(16, 8, 28, steel[5])  # catch-light on right leaf edge
    c.px(15, 19, kuro[0])         # safety beam eye

    # Grooved Stainless Sill Threshold (y=29..30, x=5..26)
    c.hline(5, 26, 29, steel[5])
    for tx in range(7, 26, 3):
        c.px(tx, 29, steel[2])
    c.hline(5, 26, 30, steel[1])
    c.hline(1, 4, 30, stone[1])
    c.hline(27, 30, 30, stone[0])

    # Right Call-Button Plate (x=27..29, y=16..21)
    c.rect(27, 16, 29, 21, steel[4])
    c.vline(27, 16, 21, steel[5])
    c.vline(29, 16, 21, steel[1])
    c.hline(27, 29, 16, steel[5])
    c.hline(27, 29, 21, steel[1])
    c.px(28, 17, R["orange"][5])  # glowing UP call button
    c.px(28, 18, R["orange"][4])
    c.px(28, 20, cw[4])           # unlit DOWN call button

    return c


def build_reception(R: dict[str, list[Color]]) -> Canvas:
    """6. mci-reception.png (48x32, floor): Lobby Marble-and-Walnut Concierge Reception Counter."""
    c = Canvas(48, 32)
    cw = R["coolwhite"]
    white = R["white"]
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    stone = R["stone"]

    # Soft floor contact shadow following chamfered base
    c.hline(5, 42, 30, R["pavement"][0])
    c.px(3, 29, R["pavement"][0])
    c.px(4, 30, R["pavement"][1])
    c.px(43, 30, R["pavement"][1])
    c.px(44, 29, R["pavement"][0])

    # Chamfered bounds helper per row
    def row_span(y: int) -> tuple[int, int]:
        if y == 8:
            return (5, 42)
        if y == 9:
            return (4, 43)
        if y == 10:
            return (3, 44)
        if y == 11:
            return (2, 45)
        if 12 <= y <= 25:
            return (1, 46)
        if y == 26:
            return (2, 45)
        if y == 27:
            return (3, 44)
        if y == 28:
            return (4, 43)
        return (5, 42)

    # 1. Inner Recessed Walnut Receptionist Deck (x=6..28, y=8..12)
    c.hline(5, 42, 8, dwood[1])
    for y in range(9, 13):
        c.hline(6, 28, y, cedar[2] if y < 11 else dwood[3])
    # Desk notepad & pen on inner deck
    c.rect(22, 10, 25, 11, white[5])
    c.px(26, 10, R["blue"][4])

    # 2. Raised Carrara Marble Transaction Ledge (y=9..16, wrapping wings + front)
    for y in range(9, 16):
        xl, xr = row_span(y)
        for x in range(xl, xr + 1):
            # Inner cutout where lower receptionist deck is exposed
            if y <= 11 and 7 <= x <= 28:
                continue
            if x == xl:
                col = cw[2]
            elif x == xr:
                col = cw[1]
            elif y == 15:
                col = white[6] if 5 <= x <= 41 else cw[4]
            else:
                # Subtle diagonal Carrara marble veining
                v = (x * 2 + y * 3) % 13
                if v == 0:
                    col = cw[2]
                elif v in (1, 7):
                    col = cw[3]
                elif y == 14 and 6 <= x <= 40:
                    col = white[5]
                else:
                    col = cw[5] if x < 36 else cw[4]
            c.px(x, y, col)

    # Inner marble step edge around receptionist well
    c.hline(7, 28, 12, white[6])
    c.vline(29, 9, 12, white[5])
    # Marble front underside bevel (y=16)
    c.hline(1, 46, 16, cw[2])
    c.hline(6, 40, 16, cw[3])
    c.px(1, 16, cw[1])
    c.px(46, 16, cw[0])

    # 3. Dual Receptionist Monitors (x=8..18, y=3..11)
    # Left monitor (x=8..12, y=4..9)
    c.rect(8, 4, 12, 9, kuro[2])
    c.hline(8, 12, 4, steel[4])
    c.vline(8, 5, 9, steel[2])
    c.vline(12, 5, 8, R["teal"][4])  # glowing screen edge sliver
    # Right monitor (x=13..18, y=3..9)
    c.rect(13, 3, 18, 9, kuro[2])
    c.hline(13, 18, 3, steel[5])
    c.vline(18, 4, 9, kuro[0])
    c.vline(13, 4, 8, R["blue"][4])  # glowing UI edge sliver
    c.hline(15, 16, 6, steel[5])     # VESA mount bar
    # Dual monitor stand on inner deck (x=11..15, y=9..11)
    c.vline(13, 9, 11, steel[5])
    c.vline(14, 9, 11, steel[3])
    c.hline(11, 15, 11, kuro[1])
    # Gooseneck concierge mic (x=20, y=8..11)
    c.px(19, 8, kuro[3])
    c.vline(20, 9, 11, steel[3])

    # 4. Brass Call Bell & Floral/Brochure Stand (x=31..41, y=5..12)
    # Brass Call Bell (x=31..33, y=10..12)
    c.px(32, 10, R["yellow"][5])
    c.px(31, 11, R["yellow"][4])
    c.px(32, 11, white[6])
    c.px(33, 11, R["yellow"][2])
    c.hline(31, 33, 12, kuro[1])

    # Lobby Orchid/Floral Vase (x=34..37, y=5..12)
    c.px(35, 5, white[6])
    c.px(36, 5, R["pink"][4])
    c.px(34, 6, R["pink"][5])
    c.px(35, 6, R["foliage"][4])
    c.px(36, 6, white[5])
    c.px(37, 6, R["pink"][3])
    c.px(34, 7, R["foliage"][5])
    c.px(35, 7, R["foliage"][3])
    c.px(36, 7, R["foliage"][4])
    c.px(37, 7, R["foliage"][2])
    c.hline(35, 36, 8, R["foliage"][2])
    c.hline(35, 36, 9, R["yellow"][4])  # brass vase collar
    c.rect(35, 10, 36, 12, R["teal"][3])
    c.px(35, 10, R["teal"][4])
    c.px(36, 12, R["teal"][1])

    # Acrylic Brochure Stand (x=38..41, y=6..12)
    c.hline(38, 40, 6, R["blue"][4])
    c.px(39, 6, white[6])
    c.hline(38, 40, 7, R["blue"][3])
    c.hline(38, 41, 8, R["glass"][5])
    c.hline(39, 41, 9, R["orange"][4])
    c.px(40, 9, R["yellow"][5])
    c.hline(38, 41, 10, R["glass"][4])
    c.hline(38, 41, 11, cw[4])
    c.hline(38, 41, 12, R["glass"][2])

    # 5. Vertical Walnut Slat Front Panel (y=17..26)
    # Shadow line directly under marble overhang
    c.hline(1, 46, 17, dwood[1])
    c.hline(6, 41, 17, dwood[2])

    for y in range(18, 27):
        xl, xr = row_span(y)
        for x in range(xl, xr + 1):
            if x == xl:
                col = dwood[1]
            elif x == xr:
                col = dwood[0]
            elif x <= 5:
                # Left chamfered walnut wing
                col = cedar[3] if x % 2 == 0 else dwood[2]
            elif x >= 42:
                # Right chamfered shadow wing
                col = wood[2] if x % 2 == 0 else dwood[0]
            else:
                # Front vertical walnut slats + warm upward glow near cove
                if x % 2 == 0:
                    if y == 18:
                        col = cedar[4]
                    elif y >= 25:
                        col = cedar[5] if y == 26 else cedar[4]
                    else:
                        col = cedar[3]
                else:
                    col = dwood[2] if y >= 25 else dwood[1]
            c.px(x, y, col)

    # Brushed-brass minimalist lobby emblem centered on slats (x=22..25, y=21..22)
    c.rect(22, 21, 25, 22, R["yellow"][4])
    c.px(22, 21, cream_hi := R["cream"][5])
    c.px(23, 21, cream_hi)
    c.hline(22, 25, 22, R["yellow"][2])

    # 6. Subtle Warm LED Cove Line (y=27) above Dark Stone Kickplate (y=28..29)
    xl27, xr27 = row_span(27)
    for x in range(xl27, xr27 + 1):
        if x in (xl27, xr27):
            c.px(x, 27, wood[1])
        elif x <= 5 or x >= 42:
            c.px(x, 27, R["orange"][3])
        else:
            c.px(x, 27, R["cream"][5] if x % 2 == 0 else R["orange"][4])

    # Dark Stone Kickplate Plinth (y=28..29)
    for y in (28, 29):
        xl, xr = row_span(y)
        for x in range(xl, xr + 1):
            if y == 28 and 6 <= x <= 41 and x % 4 == 0:
                c.px(x, y, stone[2])  # faint warm floor reflection on polished stone
            elif x >= 40 or y == 29:
                c.px(x, y, kuro[0])
            else:
                c.px(x, y, asphalt[1])

    return c


def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("mci-shelf-office.png", build_shelf_office),
        ("mci-filing.png", build_filing),
        ("mci-coffee-station.png", build_coffee_station),
        ("mci-desk-pc.png", build_desk_pc),
        ("mci-elevator.png", build_elevator),
        ("mci-reception.png", build_reception),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = False

    print(f"{'Sprite':<24} {'Size':<8} {'Opaque':>7} {'Colors':>7} {'PV':>4} {'AV':>4} {'Black':>6} {'Status'}")
    print("-" * 76)
    for filename, fn in builders:
        out_path = OUT_DIR / filename
        canvas = fn(ramps)
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            failed = True
        print(
            f"{filename:<24} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status}"
        )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
