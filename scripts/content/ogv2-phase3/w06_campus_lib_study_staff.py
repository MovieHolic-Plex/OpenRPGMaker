#!/usr/bin/env python3
"""OGv2 Phase-3 P3-06: Modern Campus — Library, Self-Study, Staff Room & Infirmary (Pure 1-Pass).

Generates 6 locked-palette 3/4 pixel-art sprites into:
  tiledata/modern-campus/ogv2-phase3-campus/pieces/

Targets:
  1. mc-ogv2-lib-rfid-gates.png         (48x32) - Library RFID anti-theft gates & self-loan kiosk
  2. mc-ogv2-lib-compact-stacks.png     (48x48) - High-density hand-crank mobile archive shelves
  3. mc-ogv2-yaja-carrel-row.png        (48x32) - 3-seat partitioned study desk row (야자실/정독실)
  4. mc-ogv2-staff-island-4.png         (64x48) - 4-teacher face-to-face desk island (교무실)
  5. mc-ogv2-infirmary-curtain-beds.png (64x48) - 2-bed infirmary rest bay with privacy curtain (보건실)
  6. mc-ogv2-counseling-tea-set.png     (48x32) - Round oak tea table & sage armchairs on rug (진로상담실)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"

Color = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
        for name, hexes in raw.items()
    }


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


def draw_rfid_pedestal(c: Canvas, R: dict[str, list[Color]], x0: int) -> None:
    """Draw one 10px-wide (x0..x0+9) 3/4 acrylic & brushed-steel RFID gate pedestal."""
    steel = R["steel"]
    cw = R["coolwhite"]
    glass = R["glass"]
    green = R["green"]
    teal = R["teal"]
    white = R["white"]
    kuro = R["kuro"]

    # Floor contact shadow under flared baseplate (x0-1..x0+10, y=29..30)
    c.hline(x0, x0 + 10, 30, R["pavement"][0])
    c.px(x0 - 1, 29, R["pavement"][1])
    c.px(x0 + 10, 29, R["pavement"][0])

    # Flared brushed-steel floor baseplate (x0-1..x0+9, y=26..29)
    c.hline(x0, x0 + 8, 26, steel[5])
    c.rect(x0 - 1, 27, x0 + 9, 28, steel[4])
    c.hline(x0, x0 + 7, 27, cw[4])
    c.px(x0 - 1, 27, steel[2])
    c.px(x0 + 9, 27, steel[1])
    c.px(x0, 28, steel[5])      # anchor bolt left
    c.px(x0 + 7, 28, steel[5])  # anchor bolt right
    c.hline(x0 - 1, x0 + 9, 29, kuro[1])

    # Top 3/4 Sensor Cap with Glowing Green LED Bar (x0..x0+9, y=2..6)
    c.hline(x0 + 1, x0 + 8, 2, steel[2])
    c.rect(x0, 3, x0 + 8, 5, cw[4])
    c.vline(x0, 3, 6, steel[2])
    c.vline(x0 + 9, 3, 6, steel[1])  # 3/4 right-side depth edge
    # Green LED status bar inset across top cap
    c.hline(x0 + 1, x0 + 7, 3, green[3])
    c.hline(x0 + 1, x0 + 7, 4, green[5])
    c.px(x0 + 2, 4, white[6])
    c.px(x0 + 3, 4, white[6])
    c.px(x0 + 7, 4, green[4])
    c.hline(x0 + 1, x0 + 8, 5, cw[5])
    c.hline(x0, x0 + 8, 6, steel[3])

    # Brushed-steel side stiles & 3/4 right cheek (y=7..21)
    c.vline(x0, 7, 25, steel[2])
    c.vline(x0 + 1, 7, 21, cw[4])
    c.vline(x0 + 8, 7, 25, steel[3])
    c.vline(x0 + 9, 7, 25, steel[0])

    # Translucent frosted acrylic core with embedded RFID antenna loop (x0+2..x0+7, y=7..20)
    for y in range(7, 21):
        for x in range(x0 + 2, x0 + 8):
            d = (x - x0) + y
            if d in (12, 13, 19):
                col = white[6]
            elif d in (11, 14, 18, 20):
                col = glass[6]
            elif x == x0 + 7 or y == 7:
                col = glass[3]
            else:
                col = glass[5]
            c.px(x, y, col)

    # Embedded silver-teal RFID coil trace & center transceiver pod
    c.hline(x0 + 3, x0 + 6, 9, teal[3])
    c.hline(x0 + 3, x0 + 6, 18, teal[3])
    c.vline(x0 + 3, 9, 18, teal[4])
    c.vline(x0 + 6, 9, 18, teal[2])
    c.rect(x0 + 4, 13, x0 + 5, 14, steel[5])
    c.px(x0 + 4, 13, green[4])

    # Lower Brushed-Steel Pedestal Skirt (x0+1..x0+8, y=21..25)
    c.hline(x0 + 1, x0 + 8, 21, steel[2])
    c.rect(x0 + 1, 22, x0 + 7, 25, steel[4])
    c.vline(x0 + 1, 22, 25, cw[4])
    c.vline(x0 + 7, 22, 25, steel[3])
    c.hline(x0 + 2, x0 + 6, 23, cw[3])
    c.px(x0 + 4, 24, teal[4])  # lower sync indicator dot


def build_lib_rfid_gates(R: dict[str, list[Color]]) -> Canvas:
    """1. mc-ogv2-lib-rfid-gates.png (48x32): Library RFID security gates & self-loan kiosk."""
    c = Canvas(48, 32)
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    kuro = R["kuro"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    green = R["green"]
    cedar = R["cedar"]
    wood = R["wood"]

    # Low-profile rubberized aisle threshold mat connecting Gate 1 & Gate 2 (x=11..20, y=26..29)
    c.hline(11, 20, 26, R["asphalt"][2])
    c.rect(11, 27, 20, 28, R["asphalt"][1])
    # Subtle green/yellow walk-guide chevrons on aisle mat
    c.hline(14, 17, 27, teal[4])
    c.hline(15, 16, 28, green[4])
    c.hline(11, 20, 29, R["pavement"][0])

    # Twin RFID Pedestals: Gate 1 (x=2..11) and Gate 2 (x=20..29)
    draw_rfid_pedestal(c, R, 2)
    draw_rfid_pedestal(c, R, 20)

    # Compact Self-Loan Touch Kiosk (x=33..45, y=4..30)
    # Floor shadow
    c.hline(33, 46, 30, R["pavement"][0])
    c.px(32, 29, R["pavement"][1])

    # Slanted 3/4 Touch-Screen Head (x=34..44, y=4..13)
    c.hline(35, 43, 4, steel[2])
    c.hline(35, 42, 5, cw[5])
    c.px(43, 5, cw[3])
    c.rect(34, 6, 43, 12, kuro[2])
    c.vline(34, 5, 12, steel[3])
    c.vline(44, 5, 13, steel[1])  # 3/4 right cheek of kiosk head
    # Screen UI (x=35..42, y=6..11) — book check-out graphic, zero letters
    c.rect(35, 6, 42, 11, navy[1])
    c.hline(35, 42, 6, blue[4])       # top header bar
    c.px(41, 6, green[4])             # status indicator
    c.rect(36, 8, 38, 10, white[6])   # scanned book icon card
    c.vline(36, 8, 10, blue[4])       # mini book spine
    c.hline(40, 41, 8, teal[4])       # progress bar
    c.hline(40, 41, 10, R["orange"][4])  # confirm button

    # Scanner overhang hood with red/amber optical scan beam (y=12..13)
    c.hline(34, 43, 12, kuro[1])
    c.hline(35, 42, 13, cw[3])
    c.hline(37, 40, 13, R["red"][4])
    c.px(38, 13, R["orange"][5])

    # 3/4 RFID Book-Scan Shelf Deck with Warm Oak Trim (x=32..45, y=14..18)
    c.vline(32, 15, 18, wood[2])
    c.vline(45, 15, 18, wood[1])
    c.rect(33, 14, 44, 17, cw[5])
    # Illuminated RFID read pad (x=34..41, y=15..17)
    c.rect(34, 15, 41, 17, R["glass"][6])
    c.hline(34, 41, 17, teal[4])
    # Checked-out hardcover library book resting on pad (x=35..40, y=14..16)
    c.rect(35, 14, 39, 16, blue[3])
    c.hline(35, 38, 14, blue[4])
    c.px(37, 15, R["yellow"][5])      # barcode sticker on cover
    c.vline(40, 15, 16, white[6])     # book page block edge
    # NFC student card pad & receipt slot on right of deck (x=42..44)
    c.rect(42, 15, 43, 16, teal[3])
    c.px(42, 15, teal[5])
    c.hline(33, 44, 18, cedar[4])     # warm oak front edge trim

    # Lower Kiosk Pedestal Body (x=33..44, y=19..29)
    c.hline(33, 44, 19, steel[2])
    c.rect(33, 20, 43, 27, cw[4])
    c.vline(33, 20, 27, cw[5])
    c.vline(43, 20, 27, cw[2])
    c.vline(44, 19, 28, steel[1])     # 3/4 right depth panel
    # Receipt printer slot with paper slip peeking out (x=37..40, y=21..22)
    c.hline(36, 40, 21, kuro[1])
    c.rect(37, 22, 39, 23, white[6])
    c.px(39, 23, cw[3])
    # Subtle warm oak front accent inset (x=35..41, y=25..26)
    c.rect(35, 25, 41, 26, cedar[4])
    c.hline(35, 40, 25, cedar[5])
    # Dark steel plinth base (y=28..29)
    c.hline(33, 44, 28, steel[2])
    c.hline(33, 45, 29, kuro[1])

    return c


def draw_handwheel(c: Canvas, R: dict[str, list[Color]], cx: int, cy: int) -> None:
    """Draw a crisp 7x7 3-spoke mobile-shelving rotary handwheel centered at (cx, cy)."""
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]

    # Outer circular dark-steel wheel rim (radius ~3)
    rim_pts = [
        (-1, -3), (0, -3), (1, -3),
        (-2, -2), (2, -2),
        (-3, -1), (3, -1),
        (-3, 0), (3, 0),
        (-3, 1), (3, 1),
        (-2, 2), (2, 2),
        (-1, 3), (0, 3), (1, 3),
    ]
    for dx, dy in rim_pts:
        col = steel[5] if (dx + dy) <= -1 else kuro[2]
        c.px(cx + dx, cy + dy, col)

    # 3 spokes: top (0, -1..-2), down-left (-1..-2, +1), down-right (+1..+2, +1)
    c.vline(cx, cy - 2, cy - 1, cw[4])
    c.px(cx - 1, cy + 1, steel[5])
    c.px(cx - 2, cy + 1, steel[4])
    c.px(cx + 1, cy + 1, steel[4])
    c.px(cx + 2, cy + 1, steel[3])

    # Center chrome hub & outer crank knob
    c.px(cx, cy, white_col := R["white"][6])
    c.px(cx + 1, cy, steel[3])
    c.px(cx + 3, cy + 1, white_col)  # protruding spinner handle knob


def draw_book_bay_row(
    c: Canvas,
    R: dict[str, list[Color]],
    x1: int,
    x2: int,
    y_top: int,
    y_bot: int,
    seed: int,
) -> None:
    """Fill a recessed book bay with varied colorful archive spines & label bands."""
    c.rect(x1, y_top, x2, y_bot, R["darkwood"][1])
    c.hline(x1, x2, y_top, R["darkwood"][0])

    palette_choices = [
        ("blue", 4, 2),
        ("red", 4, 2),
        ("teal", 4, 2),
        ("yellow", 4, 2),
        ("cream", 5, 3),
        ("navy", 4, 2),
        ("green", 4, 2),
        ("orange", 4, 2),
        ("white", 5, 3),
        ("cha", 5, 3),
    ]
    x = x1
    idx = seed
    while x <= x2 - 1:
        rname, hi, lo = palette_choices[idx % len(palette_choices)]
        ramp = R[rname]
        w = 2 if idx % 3 != 0 else 1
        top_off = 1 if (idx % 4 == 1) else 0
        yt = y_top + top_off + 1
        if yt <= y_bot:
            c.vline(x, yt, y_bot, ramp[hi])
            if w == 2 and x + 1 <= x2:
                c.vline(x + 1, yt, y_bot, ramp[lo])
            # White call-number spine tag near bottom or upper third
            if y_bot - yt >= 3:
                ly = y_bot - 1 if idx % 2 == 0 else yt + 1
                c.px(x, ly, R["white"][6])
        x += w
        idx += 1


def build_lib_compact_stacks(R: dict[str, list[Color]]) -> Canvas:
    """2. mc-ogv2-lib-compact-stacks.png (48x48): 2 banked mobile archive shelves on floor rails."""
    c = Canvas(48, 48)
    steel = R["steel"]
    cw = R["coolwhite"]
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    white = R["white"]
    cream = R["cream"]

    # 1. Twin Brushed-Steel Floor Rails spanning full base (x=1..46)
    # Rear track visible on left where Rear Unit rolls (x=1..12, y=28..30)
    c.hline(1, 12, 28, steel[5])
    c.hline(1, 12, 29, kuro[1])
    c.hline(1, 12, 30, R["pavement"][0])

    # Main front continuous floor track assembly (x=1..46, y=43..46)
    c.hline(1, 46, 43, steel[3])
    c.hline(1, 46, 44, cw[4])      # bright steel rail top
    c.hline(1, 46, 45, kuro[1])    # rail channel groove
    c.hline(2, 46, 46, R["pavement"][0])
    # Yellow/amber safety end-stops on rail ends
    c.rect(1, 43, 2, 44, R["yellow"][4])
    c.rect(45, 43, 46, 44, R["yellow"][4])

    # =========================================================================
    # 2. REAR MOBILE BOOKSTACK UNIT (x=2..38, y=2..27) — shifted left on track
    # =========================================================================
    # 3/4 Warm-Oak & Steel Top Canopy (x=2..38, y=2..7)
    c.hline(3, 37, 2, wood[1])
    c.rect(3, 3, 37, 6, cedar[4])
    c.rect(4, 3, 25, 5, cedar[5])
    for gx in (7, 14, 22, 31):
        c.px(gx, 4, cedar[3])
    c.hline(3, 37, 6, cedar[5])
    c.hline(2, 38, 7, steel[2])
    c.vline(2, 3, 7, steel[3])
    c.vline(38, 3, 7, steel[1])

    # Rear Unit Left Front End-Panel with Handwheel #1 (x=2..11, y=8..26)
    c.rect(2, 8, 11, 26, cedar[3])
    c.vline(2, 8, 26, steel[3])
    c.vline(3, 8, 26, cedar[5])    # lit warm-oak bevel
    c.vline(10, 8, 26, wood[2])
    c.vline(11, 8, 26, steel[2])   # steel upright post
    # Upper brass/white range card frame (x=5..8, y=9..11)
    c.rect(5, 9, 8, 11, white[6])
    c.hline(5, 8, 9, R["blue"][3])
    # 3-Spoke Handwheel #1 centered at (6, 17)
    draw_handwheel(c, R, 6, 17)
    # Green aisle-unlocked indicator & steel carriage base (y=25..27)
    c.px(8, 13, R["green"][4])
    c.hline(2, 11, 26, steel[2])
    c.hline(2, 11, 27, kuro[2])
    c.rect(4, 27, 5, 28, steel[4])   # flanged rail wheel left
    c.rect(9, 27, 10, 28, steel[4])  # flanged rail wheel right

    # Rear Unit Colorful Spine Bay visible above Front Unit (x=12..37, y=8..15)
    draw_book_bay_row(c, R, 12, 24, 8, 13, seed=1)
    c.vline(25, 8, 15, steel[3])  # middle bay upright
    draw_book_bay_row(c, R, 26, 36, 8, 13, seed=6)
    c.vline(37, 8, 15, steel[2])
    c.vline(38, 8, 15, steel[0])
    c.hline(12, 37, 14, steel[4])

    # =========================================================================
    # 3. FRONT MOBILE BOOKSTACK UNIT (x=8..45, y=15..43) — shifted right on track
    # =========================================================================
    # Cast shadow of Front Unit onto Rear Unit's left end-panel (x=7, y=16..26)
    c.vline(7, 22, 25, wood[2])

    # 3/4 Warm-Oak & Steel Top Canopy (x=8..45, y=15..20)
    c.hline(9, 44, 15, wood[1])
    c.rect(9, 16, 44, 19, cedar[5])
    c.hline(10, 32, 18, cedar[6])
    for gx in (12, 19, 28, 37):
        c.px(gx, 17, cedar[4])
    # Archive storage box resting on top of Front Unit canopy (x=13..20, y=13..16)
    c.hline(14, 19, 13, cream[6])
    c.rect(13, 14, 20, 16, cream[4])
    c.vline(13, 14, 16, cream[5])
    c.vline(20, 14, 16, R["kinari"][1])
    c.px(16, 15, wood[1])         # finger hole
    c.px(17, 15, R["teal"][3])    # archive label
    c.hline(9, 44, 19, cedar[4])
    c.hline(8, 45, 20, steel[3])
    c.vline(8, 16, 20, steel[3])
    c.vline(45, 16, 20, steel[0])

    # Front Unit Left Open Book Bays (2 columns x 3 tiers: x=9..34, y=21..40)
    c.vline(8, 21, 42, steel[2])
    c.vline(9, 21, 41, steel[4])
    c.vline(22, 21, 40, steel[3])  # center steel shelf divider

    # Tier 1 (y=21..26)
    draw_book_bay_row(c, R, 10, 21, 21, 26, seed=3)
    draw_book_bay_row(c, R, 23, 34, 21, 26, seed=8)
    c.hline(10, 34, 27, steel[4])

    # Tier 2 (y=28..33) with a couple cream archive boxes mixed in
    draw_book_bay_row(c, R, 10, 21, 28, 33, seed=5)
    draw_book_bay_row(c, R, 23, 30, 28, 33, seed=2)
    c.rect(31, 29, 32, 33, cream[5])
    c.rect(33, 29, 34, 33, cream[4])
    c.px(31, 30, R["red"][4])
    c.px(33, 30, R["blue"][4])
    c.hline(10, 34, 34, steel[4])

    # Tier 3 (y=35..40)
    draw_book_bay_row(c, R, 10, 21, 35, 40, seed=7)
    draw_book_bay_row(c, R, 23, 34, 35, 40, seed=4)

    # Front Unit Right End-Panel with 3-Spoke Handwheel #2 (x=35..45, y=21..41)
    c.vline(35, 21, 41, steel[3])
    c.rect(36, 21, 44, 41, cedar[4])
    c.vline(36, 21, 40, cedar[5])
    c.vline(44, 21, 41, wood[2])
    c.vline(45, 21, 42, dwood[0])  # 3/4 right edge contour
    # Recessed oak inner panel (x=37..43, y=22..39)
    c.rect(37, 22, 43, 39, cedar[3])
    # Classification range card holder (x=38..42, y=23..25)
    c.rect(38, 23, 42, 25, white[6])
    c.hline(38, 42, 23, R["teal"][3])
    c.hline(39, 41, 25, cw[3])
    # Red safety brake lock button
    c.px(42, 27, R["red"][4])
    # 3-Spoke Rotary Handwheel #2 centered at (40, 32)
    draw_handwheel(c, R, 40, 32)

    # Heavy Steel Mobile Carriage Base & Flanged Rail Wheels (x=8..45, y=41..43)
    c.hline(8, 45, 41, steel[2])
    c.hline(8, 45, 42, kuro[2])
    for wx in (11, 22, 33, 41):
        c.rect(wx, 42, wx + 2, 43, steel[5])
        c.px(wx + 1, 43, kuro[1])

    return c


def build_yaja_carrel_row(R: dict[str, list[Color]]) -> Canvas:
    """3. mc-ogv2-yaja-carrel-row.png (48x32): 3-seat partitioned study desk row (야자실/정독실)."""
    c = Canvas(48, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cream = R["cream"]
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    navy = R["navy"]
    yellow = R["yellow"]

    # Floor contact shadows under partition legs & 3 chairs
    c.hline(2, 45, 29, R["pavement"][1])
    for cx0 in (6, 20, 34):
        c.hline(cx0, cx0 + 7, 30, R["pavement"][0])

    # 1. High Warm-Oak Overhead Cubby Roof Top Plane (x=2..45, y=1..6)
    c.hline(3, 44, 1, wood[1])
    c.rect(2, 2, 45, 5, cedar[5])
    c.hline(3, 34, 4, cedar[6])
    for gx in (6, 15, 25, 36, 41):
        c.px(gx, 3, cedar[4])
    # Subtle lived-in top prop: small tissue box on center cubby roof (x=22..26, y=0..2)
    c.hline(23, 25, 0, white[6])
    c.rect(22, 1, 26, 2, R["teal"][4])
    c.px(26, 2, R["teal"][2])
    # Front bevel & dark molding of top canopy
    c.hline(3, 44, 5, cedar[6])
    c.hline(2, 45, 6, wood[2])

    # 4 Tall Privacy Side/Divider Wings: x=2..3, 16..17, 30..31, 44..45 (y=2..28)
    dividers = [(2, 3), (16, 17), (30, 31), (44, 45)]
    for xl, xr in dividers:
        c.vline(xl, 2, 28, cedar[4] if xl < 44 else cedar[3])
        c.vline(xr, 2, 28, wood[2] if xr < 45 else dwood[1])
        # Steel floor glide foot
        c.hline(xl, xr, 28, kuro[2])

    # 2. 3 Partitioned Study Bays: (4..15), (18..29), (32..43)
    bays = [(4, 15, 0), (18, 29, 1), (32, 43, 2)]
    for bx1, bx2, b_idx in bays:
        # Upper cubby recessed book/workbook compartment (y=7..10)
        c.rect(bx1, 7, bx2, 10, dwood[1])
        c.hline(bx1, bx2, 7, dwood[0])
        # Stacked & vertical Korean exam workbooks inside overhead cubby
        draw_book_bay_row(c, R, bx1, bx1 + 6, 7, 10, seed=b_idx * 3 + 1)
        # Horizontal stacked workbooks on right side of cubby
        c.hline(bx1 + 8, bx2, 8, white[6])
        c.hline(bx1 + 8, bx2, 9, R["blue"][4] if b_idx != 1 else R["orange"][4])
        c.hline(bx1 + 8, bx2, 10, cream[5])

        # Cubby shelf plank (y=11) + Built-in Warm LED Desk Lamp Bar (y=12)
        c.hline(bx1, bx2, 11, cedar[4])
        c.hline(bx1, bx2, 12, wood[3])
        c.hline(bx1 + 2, bx2 - 2, 12, yellow[5])     # glowing warm LED strip
        c.hline(bx1 + 4, bx2 - 4, 12, cream[6])      # bright warm core

        # Warm sunlit back wall under lamp (y=13..14) with tiny sticky notes
        c.rect(bx1, 13, bx2, 14, cream[5])
        c.hline(bx1 + 1, bx2 - 1, 13, cream[6])
        if b_idx == 0:
            c.px(bx1 + 1, 13, R["pink"][4])
            c.px(bx1 + 3, 13, yellow[4])
        elif b_idx == 1:
            c.px(bx2 - 2, 13, R["green"][4])
            c.px(bx2 - 4, 13, R["blue"][4])
        else:
            c.px(bx1 + 2, 13, yellow[4])

        # 3/4 Study Desktop Surface (y=15..19)
        c.rect(bx1, 15, bx2, 18, cedar[5])
        c.hline(bx1 + 1, bx2 - 1, 16, cedar[6])
        c.hline(bx1, bx2, 19, wood[3])               # desktop front lip
        # Dark recessed knee-well under desk (y=20..27)
        c.rect(bx1, 20, bx2, 27, dwood[0])

    # Individual Study Props on Each Desktop (y=15..18)
    # Bay 1 (x=4..15): Open 2-page exam workbook + red pen + mint tumbler
    c.rect(6, 15, 11, 17, white[6])
    c.vline(8, 15, 17, cw[3])         # center book crease
    c.px(7, 16, R["red"][4])          # red check mark
    c.px(10, 16, yellow[5])           # yellow highlighter line
    c.rect(13, 14, 14, 17, R["teal"][4])  # insulated tumbler
    c.hline(13, 14, 14, white[6])

    # Bay 2 (x=18..29): Stacked problem book + open yellow pad + D-day mini clock
    c.rect(18, 15, 20, 17, R["orange"][4])
    c.hline(18, 20, 17, white[6])
    c.rect(22, 15, 26, 17, cream[6])
    c.hline(22, 26, 15, R["blue"][4])
    c.rect(27, 14, 28, 15, kuro[2])   # tiny desk timer
    c.px(27, 14, white[6])

    # Bay 3 (x=32..43): Thick navy vocabulary book + open notebook + pencil cup
    c.rect(33, 14, 34, 16, R["blue"][3])  # pen cup
    c.px(33, 13, R["red"][4])
    c.px(34, 13, yellow[5])
    c.rect(36, 15, 41, 17, white[6])
    c.vline(38, 15, 17, cw[3])
    c.rect(42, 15, 43, 17, navy[3])

    # 3. 3 Cushioned Study Chairs tucked at each bay (y=18..29)
    chair_xs = [6, 20, 34]
    for idx, cx in enumerate(chair_xs):
        cy_off = 1 if idx == 1 else 0  # center chair pulled out 1px for natural life
        yt = 18 + cy_off
        # Curved padded navy/slate backrest (cx+1..cx+6, yt..yt+5)
        c.hline(cx + 2, cx + 5, yt, navy[4])
        c.rect(cx + 1, yt + 1, cx + 6, yt + 5, navy[3])
        c.vline(cx + 1, yt + 1, yt + 5, navy[4])
        c.vline(cx + 6, yt + 1, yt + 5, navy[1])
        c.hline(cx + 1, cx + 6, yt + 5, navy[1])
        # Cushioned seat pad peeking out on sides & beneath back (cx..cx+7, yt+4..yt+6)
        c.px(cx, yt + 4, navy[2])
        c.px(cx + 7, yt + 4, navy[1])
        c.hline(cx, cx + 7, yt + 6, kuro[2])
        # Center pneumatic column & 5-star caster legs (yt+7..29)
        c.vline(cx + 3, yt + 7, 28, kuro[2])
        c.vline(cx + 4, yt + 7, 28, steel[3])
        c.hline(cx + 1, cx + 6, 28, kuro[2])
        c.px(cx + 1, 29, kuro[1])
        c.px(cx + 3, 29, kuro[1])
        c.px(cx + 6, 29, kuro[1])

    return c


def build_staff_island_4(R: dict[str, list[Color]]) -> Canvas:
    """4. mc-ogv2-staff-island-4.png (64x48): Korean school 교무실 4-teacher desk island."""
    c = Canvas(64, 48)
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    tile = R["tile"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    red = R["red"]
    yellow = R["yellow"]

    # Floor contact shadows under desk pedestals & front chairs
    c.hline(4, 12, 44, R["pavement"][0])
    c.hline(29, 34, 44, R["pavement"][0])
    c.hline(51, 59, 44, R["pavement"][0])
    c.hline(14, 26, 46, R["pavement"][0])
    c.hline(37, 49, 46, R["pavement"][0])

    # 1. North Row Office Chairs peeking behind North desks (y=2..9)
    for ncx, has_cardigan in [(11, False), (42, True)]:
        c.hline(ncx + 2, ncx + 7, 2, steel[4])
        c.rect(ncx + 1, 3, ncx + 8, 8, kuro[2])
        c.vline(ncx + 1, 3, 8, kuro[3])
        c.vline(ncx + 8, 3, 8, kuro[0])
        c.px(ncx, 6, kuro[2])      # left armrest tip
        c.px(ncx + 9, 6, kuro[1])  # right armrest tip
        if has_cardigan:
            # Draped navy teacher cardigan on right chair shoulder
            c.rect(ncx + 5, 3, ncx + 8, 7, navy[3])
            c.hline(ncx + 5, ncx + 7, 3, navy[4])

    # 2. North 2 Teacher Desktops (x=4..31 & x=32..59, y=9..19)
    c.hline(5, 58, 9, wood[2])
    c.rect(4, 10, 59, 18, cedar[5])
    c.hline(5, 58, 11, cedar[6])
    c.vline(4, 10, 35, wood[2])
    c.vline(59, 10, 35, wood[1])
    c.vline(31, 10, 18, cedar[3])  # desk seam between North-Left & North-Right
    c.vline(32, 10, 18, cedar[4])

    # North-Left Desk Props: Tall exam paper stack (x=5..10, y=7..15) + Monitor #1 back (x=11..19, y=11..18)
    c.rect(5, 9, 10, 15, cw[4])
    c.rect(5, 7, 10, 11, white[6])
    c.hline(5, 10, 12, cw[3])
    c.hline(5, 10, 14, cw[2])
    c.hline(7, 8, 8, red[4])       # red paper clip / band on exam stack
    # Monitor #1 (back view facing North teacher, x=11..19, y=11..18)
    c.rect(11, 11, 19, 17, kuro[2])
    c.hline(11, 19, 11, steel[4])
    c.vline(19, 11, 17, kuro[0])
    c.rect(14, 14, 16, 18, steel[4])  # VESA stand spine
    # Standing Attendance Binders on North-Left inner corner (x=22..28, y=9..16)
    draw_book_bay_row(c, R, 22, 28, 9, 16, seed=0)

    # North-Right Desk Props: Attendance Binders (x=34..39) + Monitor #2 back (x=42..50) + Mug & Exam stack (x=52..58)
    draw_book_bay_row(c, R, 34, 39, 9, 16, seed=4)
    # Monitor #2 (back view facing North-Right teacher, x=42..50, y=11..18)
    c.rect(42, 11, 50, 17, kuro[2])
    c.hline(42, 50, 11, steel[4])
    c.vline(50, 11, 17, kuro[0])
    c.rect(45, 14, 47, 18, steel[4])
    # Tall stack of exam papers on North-Right outer corner (x=52..57, y=8..15)
    c.rect(52, 10, 57, 15, cw[3])
    c.rect(52, 8, 57, 11, white[6])
    c.px(54, 9, blue[4])

    # 3. Low Fabric Center Partition with Sticky Notes (x=4..59, y=18..24)
    # Brushed-aluminum top cap rail (y=18)
    c.hline(4, 59, 18, steel[5])
    c.hline(6, 54, 18, cw[5])
    c.px(31, 18, steel[6])  # center T-connector cap
    c.px(32, 18, steel[6])
    # Slate-blue acoustic fabric face (y=19..24)
    for y in range(19, 25):
        for x in range(4, 60):
            if x in (4, 31, 32, 59):
                col = steel[3] if x < 59 else steel[1]
            else:
                col = tile[4] if (x + y) % 2 == 0 else tile[3]
            c.px(x, y, col)
    c.hline(4, 59, 24, tile[1])

    # Sticky Notes & Mini Timetable pinned to Center Partition (visible gaps around South monitors)
    c.rect(6, 20, 7, 21, yellow[5])
    c.rect(9, 20, 10, 21, R["pink"][4])
    c.rect(12, 21, 13, 22, R["green"][4])
    c.rect(28, 19, 30, 22, white[6])   # mini class timetable card
    c.hline(28, 30, 19, blue[4])
    c.rect(33, 20, 34, 21, yellow[5])
    c.rect(35, 21, 36, 22, R["orange"][4])
    c.rect(53, 20, 54, 21, R["pink"][4])
    c.rect(56, 20, 57, 21, yellow[5])

    # 4. South 2 Teacher Desktops (x=4..31 & x=32..59, y=25..35)
    c.rect(4, 25, 59, 34, cedar[5])
    c.hline(5, 50, 33, cedar[6])
    c.vline(31, 25, 34, cedar[3])
    c.vline(32, 25, 34, cedar[4])
    # Front oak bevel & steel apron (y=35..36)
    c.hline(4, 59, 35, cedar[4])
    c.hline(4, 59, 36, steel[2])

    # South-Left Monitor #3 facing South (x=17..26, y=19..27) — Gradebook Spreadsheet UI
    c.rect(17, 19, 26, 25, kuro[1])
    c.hline(17, 25, 19, kuro[3])
    c.rect(18, 20, 25, 24, white[6])
    c.hline(18, 25, 20, R["green"][3])  # gradebook header
    c.vline(21, 21, 24, cw[3])
    c.hline(18, 25, 22, cw[4])
    c.hline(19, 20, 23, yellow[5])
    c.vline(21, 26, 27, steel[4])       # stand neck
    c.hline(19, 23, 27, steel[3])       # stand base

    # South-Right Monitor #4 facing South (x=38..47, y=19..27) — Attendance & Chart UI
    c.rect(38, 19, 47, 25, kuro[1])
    c.hline(38, 46, 19, kuro[3])
    c.rect(39, 20, 46, 24, white[6])
    c.hline(39, 46, 20, blue[4])        # document header
    c.hline(40, 44, 22, cw[3])
    c.vline(44, 22, 24, teal[4])
    c.vline(45, 21, 24, blue[3])
    c.vline(42, 26, 27, steel[4])
    c.hline(40, 44, 27, steel[3])

    # South-Left Desk Props: Tall Exam Paper Stack being graded + Red Grading Pens + Keyboard
    # Tall Exam Stack (x=6..12, y=24..32)
    c.rect(6, 27, 12, 32, cw[3])
    c.hline(6, 12, 29, cw[5])
    c.hline(6, 12, 31, cw[4])
    c.rect(6, 24, 12, 27, white[6])
    c.px(8, 25, red[4])             # red grading circle on top exam sheet!
    c.px(10, 26, red[4])            # red check mark!
    c.hline(7, 11, 27, cw[3])
    # Red grading pen resting beside exam papers (x=13..15, y=30..31)
    c.px(13, 30, red[5])
    c.px(14, 31, red[4])
    c.px(15, 31, red[3])
    # Keyboard & mouse for South-Left teacher (x=18..27, y=29..31)
    c.rect(18, 29, 24, 31, kuro[2])
    c.hline(19, 23, 30, white[6])
    c.rect(26, 29, 27, 31, white[6])

    # South-Right Desk Props: Pen Cup with Red Pens + Keyboard + Stacked Attendance Binders
    c.rect(34, 27, 36, 30, teal[3])   # pen holder cup
    c.px(34, 25, red[4])              # red grading pen 1
    c.px(34, 26, red[3])
    c.px(35, 25, red[5])              # red grading pen 2
    c.px(36, 26, blue[4])             # blue pen
    # Keyboard & mouse for South-Right teacher (x=39..48, y=29..31)
    c.rect(39, 29, 45, 31, kuro[2])
    c.hline(40, 44, 30, white[6])
    c.rect(47, 29, 48, 31, white[6])
    # Stacked Attendance Binders & Grade Ledgers on far right (x=50..57, y=24..32)
    c.rect(50, 28, 57, 32, teal[3])
    c.hline(50, 57, 31, white[6])
    c.rect(50, 26, 57, 28, blue[4])
    c.hline(50, 57, 28, white[5])
    c.rect(51, 24, 56, 26, yellow[4])
    c.px(53, 25, red[4])

    # 5. Under-Desk Steel 3-Drawer Pedestals & Recessed Knee-Wells (y=37..43)
    c.rect(12, 37, 51, 41, R["pavement"][0])  # deep knee-well shadow
    c.rect(30, 37, 33, 43, steel[3])          # center steel support legs
    for px0 in (5, 52):
        c.rect(px0, 37, px0 + 6, 43, cw[3])
        c.vline(px0, 37, 43, steel[2])
        c.vline(px0 + 6, 37, 43, steel[1])
        c.hline(px0 + 1, px0 + 5, 39, steel[2])
        c.hline(px0 + 1, px0 + 5, 41, steel[2])
        c.hline(px0 + 2, px0 + 4, 38, steel[5])
        c.hline(px0 + 2, px0 + 4, 40, steel[5])
        c.hline(px0, px0 + 6, 43, kuro[1])

    # 6. South 2 Office Chairs facing North into the desks (y=34..45)
    for scx in (15, 38):
        # Curved padded dark-charcoal/navy backrest
        c.hline(scx + 2, scx + 8, 34, steel[4])
        c.rect(scx + 1, 35, scx + 9, 41, kuro[2])
        c.vline(scx + 1, 35, 41, kuro[3])
        c.vline(scx + 9, 35, 41, kuro[0])
        c.hline(scx + 2, scx + 8, 41, kuro[1])
        # Armrests on left & right
        c.vline(scx, 37, 40, kuro[3])
        c.vline(scx + 10, 37, 40, kuro[1])
        # Pneumatic cylinder & 5-star caster legs (y=42..45)
        c.vline(scx + 5, 42, 44, steel[4])
        c.hline(scx + 2, scx + 8, 44, kuro[2])
        c.px(scx + 1, 45, kuro[1])
        c.px(scx + 5, 45, kuro[1])
        c.px(scx + 9, 45, kuro[1])

    return c


def draw_infirmary_cot(
    c: Canvas, R: dict[str, list[Color]], x0: int, turn_back: bool
) -> None:
    """Draw a 19px-wide (x0..x0+18) 3/4 school infirmary cot with white & mint bedding."""
    cw = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    teal = R["teal"]
    midori = R["midori"]
    kuro = R["kuro"]

    # Floor contact shadows under 4 caster legs + bed base
    c.hline(x0 + 1, x0 + 17, 45, R["pavement"][0])

    # North White Powder-Coated Tubular Steel Headboard (x0+1..x0+17, y=7..13)
    c.hline(x0 + 2, x0 + 16, 7, cw[5])
    c.vline(x0 + 1, 8, 14, cw[4])
    c.vline(x0 + 17, 8, 14, steel[3])
    c.rect(x0 + 2, 8, x0 + 16, 12, teal[5])   # soothing pastel-mint headboard insert
    c.hline(x0 + 3, x0 + 15, 9, white[6])

    # Plump Crisp White Pillow (x0+3..x0+15, y=10..15)
    c.hline(x0 + 4, x0 + 14, 10, cw[3])
    c.rect(x0 + 3, 11, x0 + 15, 14, white[6])
    c.vline(x0 + 3, 11, 14, cw[5])
    c.vline(x0 + 15, 11, 14, cw[3])
    c.hline(x0 + 4, x0 + 14, 15, cw[4])
    c.hline(x0 + 6, x0 + 12, 13, cw[4])       # soft head-rest indent

    # Mattress Side Borders & Crisp White Top Sheet Cuff (x0+1..x0+17, y=15..20)
    c.vline(x0, 15, 38, cw[3])
    c.vline(x0 + 18, 15, 38, steel[2])        # 3/4 right edge contour
    c.rect(x0 + 1, 16, x0 + 17, 20, white[6])
    c.hline(x0 + 1, x0 + 17, 20, cw[4])       # crisp folded sheet cuff crease

    # Pastel-Mint Blanket / Quilt Top Plane (x0+1..x0+17, y=21..35)
    for y in range(21, 36):
        for x in range(x0 + 1, x0 + 18):
            if x == x0 + 1:
                col = midori[7]
            elif x >= x0 + 16:
                col = teal[3]
            elif y in (26, 31) and (x - x0) % 2 == 0:
                col = teal[4]  # subtle quilted stitch line
            else:
                col = teal[5]
            c.px(x, y, col)

    if turn_back:
        # Turned-back crisp white sheet triangle at upper-left corner of blanket
        c.hline(x0 + 1, x0 + 6, 21, white[6])
        c.hline(x0 + 1, x0 + 5, 22, white[6])
        c.hline(x0 + 1, x0 + 3, 23, cw[5])

    # Tucked Mint Blanket Skirt & White Steel Bed Rail (y=36..39)
    c.hline(x0 + 1, x0 + 17, 36, teal[4])
    c.hline(x0 + 1, x0 + 17, 37, teal[3])
    c.hline(x0 + 1, x0 + 17, 38, cw[4])
    c.hline(x0 + 1, x0 + 17, 39, steel[3])

    # Tubular Steel Footboard Arch (x0+1..x0+17, y=35..41)
    c.hline(x0 + 2, x0 + 16, 35, cw[5])
    c.vline(x0 + 1, 36, 42, cw[5])
    c.vline(x0 + 17, 36, 42, steel[3])
    c.hline(x0 + 2, x0 + 16, 40, cw[4])

    # Medical Clipboard Chart hanging on Cot 1's footboard
    if not turn_back:
        c.rect(x0 + 7, 36, x0 + 11, 40, R["cedar"][4])
        c.hline(x0 + 8, x0 + 10, 36, steel[5])  # metal clip
        c.rect(x0 + 8, 37, x0 + 10, 39, white[6])
        c.px(x0 + 8, 38, teal[4])

    # Tubular Legs & Lockable Medical Casters (y=41..44)
    c.vline(x0 + 2, 41, 43, steel[4])
    c.vline(x0 + 16, 41, 43, steel[3])
    c.rect(x0 + 1, 43, x0 + 3, 44, kuro[2])
    c.px(x0 + 2, 43, cw[4])
    c.rect(x0 + 15, 43, x0 + 17, 44, kuro[2])
    c.px(x0 + 16, 43, cw[3])


def build_infirmary_curtain_beds(R: dict[str, list[Color]]) -> Canvas:
    """5. mc-ogv2-infirmary-curtain-beds.png (64x48): 2-bed infirmary bay + privacy curtain."""
    c = Canvas(64, 48)
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    teal = R["teal"]
    midori = R["midori"]
    kuro = R["kuro"]

    # 1. Overhead Brushed-Aluminum Ceiling Curtain Track (y=0..4)
    for rx in (8, 32, 56):
        c.vline(rx, 0, 2, steel[4])
    # Main rear horizontal track bar (x=3..60, y=2..3)
    c.hline(3, 60, 2, cw[5])
    c.hline(3, 60, 3, steel[3])
    # Center divider ceiling track arm extending forward in 3/4 view (x=31..33, y=3..18)
    c.vline(31, 3, 18, cw[5])
    c.vline(32, 3, 18, steel[4])
    c.vline(33, 3, 18, steel[2])

    # 2. Left Cot (x=3..21) & Right Cot (x=39..57)
    draw_infirmary_cot(c, R, 3, turn_back=False)
    draw_infirmary_cot(c, R, 39, turn_back=True)

    # 3. Bedside Medical Cabinet with Thermometer Kit (x=23..30, y=10..29)
    c.hline(23, 30, 30, R["pavement"][0])
    # Cabinet 3/4 Top Surface (y=13..16)
    c.hline(24, 29, 13, steel[3])
    c.rect(23, 14, 30, 16, white[6])
    c.vline(30, 14, 29, cw[2])
    # Stainless Medical Tray + Non-Contact Thermometer & Antiseptic Bottle (y=10..15)
    c.rect(24, 13, 29, 15, cw[4])
    c.rect(24, 11, 26, 14, white[6])      # upright digital forehead thermometer
    c.px(25, 12, teal[4])                 # LCD screen dot
    c.px(25, 11, R["green"][4])           # ready LED
    c.rect(28, 10, 29, 14, R["glass"][5]) # antiseptic spray bottle
    c.px(28, 10, white[6])
    c.hline(28, 29, 12, R["blue"][4])
    # Cabinet Front Drawer & Door with Green Medical Cross (y=17..29)
    c.hline(23, 29, 17, cw[3])
    c.rect(23, 18, 29, 28, cw[5])
    c.vline(23, 14, 29, cw[3])
    c.hline(24, 28, 20, cw[3])            # drawer seam
    c.hline(25, 27, 19, steel[5])         # drawer pull
    # Crisp 3x3 green infirmary cross emblem on cabinet door (x=25..27, y=23..25)
    c.px(26, 23, R["green"][4])
    c.hline(25, 27, 24, R["green"][4])
    c.px(26, 25, R["green"][4])
    c.hline(23, 30, 29, steel[2])

    # 4. Half-Drawn Pastel-Mint Ceiling-Track Privacy Curtain (x=30..37, y=4..38)
    # Curtain hooks along center track
    for hy in (4, 7, 10, 13, 16):
        c.px(32, hy, steel[6])

    # Ventilated white hospital-mesh header band (y=4..8, x=30..36)
    for y in range(4, 9):
        for x in range(30, 37):
            col = white[6] if (x + y) % 2 == 0 else cw[3]
            c.px(x, y, col)

    # Soft pleated pastel-mint fabric drape hanging down & gathered mid-bay (y=9..37)
    for y in range(9, 38):
        # Slight natural gather taper near middle tie-back (y=22..24) then flare
        xl = 31 if 21 <= y <= 25 else 30
        xr = 36 if 20 <= y <= 26 else 37
        for x in range(xl, xr + 1):
            fold = (x - 30) % 3
            if x == xl:
                col = midori[6]
            elif x == xr:
                col = teal[2]
            elif fold == 0:
                col = midori[7]
            elif fold == 1:
                col = teal[5]
            else:
                col = teal[4]
            c.px(x, y, col)

    # White fabric tie-back strap cinching the half-drawn curtain at y=23
    c.hline(31, 36, 23, white[6])
    c.px(36, 23, cw[4])

    # Scalloped bottom hem & soft floor shadow of curtain (y=37..39)
    for x in range(30, 38):
        hem_y = 37 if x % 2 == 0 else 38
        c.px(x, hem_y, teal[3])
        c.px(x, hem_y + 1, R["pavement"][1])

    # Secondary gathered right-end curtain tie-back on outer track (x=58..61, y=4..27)
    for y in range(4, 28):
        for x in range(58, 61):
            if y < 8:
                col = white[6] if (x + y) % 2 == 0 else cw[3]
            else:
                col = teal[5] if x == 58 else (teal[4] if x == 59 else teal[2])
            c.px(x, y, col)
    c.hline(58, 60, 17, white[6])

    return c


def draw_sage_armchair(
    c: Canvas, R: dict[str, list[Color]], x0: int, facing_right: bool
) -> None:
    """Draw a plush 14px-wide (x0..x0+13) 3/4 sage-green armchair on the counseling rug."""
    midori = R["midori"]
    cedar = R["cedar"]
    wood = R["wood"]
    kinari = R["kinari"]

    # Rug contact shadow under tapered oak legs (y=25)
    c.hline(x0 + 1, x0 + 12, 25, R["cream"][1])

    # Tapered Warm-Oak Legs (y=21..24)
    c.vline(x0 + 2, 21, 24, cedar[4])
    c.vline(x0 + 3, 21, 24, wood[2])
    c.vline(x0 + 10, 21, 24, cedar[3])
    c.vline(x0 + 11, 21, 24, wood[1])

    # Rounded Tufted Sage-Green Backrest (x0+1..x0+12, y=4..13)
    c.hline(x0 + 3, x0 + 10, 4, midori[3])
    c.hline(x0 + 2, x0 + 11, 5, midori[6])
    c.rect(x0 + 1, 6, x0 + 12, 13, midori[5])
    c.vline(x0 + 1, 6, 13, midori[6])
    c.vline(x0 + 12, 6, 13, midori[2])
    # Button-tuft dimples on backrest
    c.px(x0 + 4, 8, midori[3])
    c.px(x0 + 9, 8, midori[3])
    c.px(x0 + 4, 7, midori[7])
    c.px(x0 + 9, 7, midori[6])

    # Cozy Accent Throw Cushion nestled in corner
    if facing_right:
        c.rect(x0 + 3, 10, x0 + 7, 14, kinari[5])
        c.hline(x0 + 3, x0 + 6, 10, R["white"][6])
        c.vline(x0 + 7, 11, 14, kinari[3])
        c.px(x0 + 5, 12, R["orange"][4])
    else:
        c.rect(x0 + 6, 10, x0 + 10, 14, R["yellow"][5])
        c.hline(x0 + 6, x0 + 9, 10, R["cream"][6])
        c.vline(x0 + 10, 11, 14, R["yellow"][3])

    # Plush Seat Cushion Top Plane & Front Piping (x0+3..x0+10, y=14..20)
    c.rect(x0 + 3, 14, x0 + 10, 17, midori[6])
    c.hline(x0 + 4, x0 + 8, 15, midori[7])
    c.hline(x0 + 3, x0 + 10, 18, midori[5])  # plump cushion piping seam
    c.rect(x0 + 2, 19, x0 + 11, 20, midori[3])
    c.hline(x0 + 1, x0 + 12, 21, midori[1])  # under-frame shadow

    # Rolled Left & Right Padded Armrests (x0..x0+2 & x0+11..x0+13, y=10..20)
    # Outer/left arm
    c.hline(x0 + 1, x0 + 2, 10, midori[7])
    c.rect(x0, 11, x0 + 2, 19, midori[5])
    c.vline(x0, 11, 20, midori[3])
    c.hline(x0 + 1, x0 + 2, 18, midori[6])
    c.hline(x0, x0 + 2, 20, midori[2])
    # Inner/right arm
    c.hline(x0 + 11, x0 + 12, 10, midori[6])
    c.rect(x0 + 11, 11, x0 + 13, 19, midori[4])
    c.vline(x0 + 13, 11, 20, midori[1])
    c.hline(x0 + 11, x0 + 13, 20, midori[1])


def build_counseling_tea_set(R: dict[str, list[Color]]) -> Canvas:
    """6. mc-ogv2-counseling-tea-set.png (48x32): Round oak tea table & sage armchairs on rug."""
    c = Canvas(48, 32)
    cream = R["cream"]
    kinari = R["kinari"]
    straw = R["straw"]
    cedar = R["cedar"]
    wood = R["wood"]
    fwood = R["floorwood"]
    white = R["white"]
    foliage = R["foliage"]
    brick = R["brick"]

    # 1. Warm Woven Oatmeal Rug spanning under set (x=3..44, y=13..30)
    c.hline(5, 42, 30, R["pavement"][0])  # subtle floor drop edge
    for y in range(13, 30):
        inset = 2 if y in (13, 29) else (1 if y in (14, 28) else 0)
        xl, xr = 3 + inset, 44 - inset
        for x in range(xl, xr + 1):
            if y in (13, 29) or x in (xl, xr):
                col = cream[2]
            elif y in (14, 28) or x in (xl + 1, xr - 1):
                col = straw[4]
            else:
                # Cozy woven bouclé checker texture
                col = cream[5] if (x + y) % 2 == 0 else kinari[4]
            c.px(x, y, col)

    # Woven cream fringe tassels on left (x=2) & right (x=45) rug edges
    for fy in range(15, 28, 2):
        c.px(2, fy, cream[6])
        c.px(45, fy, cream[4])

    # 2. Left & Right Soft Sage-Green Fabric Armchairs (x=3..16 & x=31..44)
    draw_sage_armchair(c, R, 3, facing_right=True)
    draw_sage_armchair(c, R, 31, facing_right=False)

    # 3. Center Warm Round Oak Tea Table (x=17..30, y=12..27)
    # Rug shadow under crossed oak legs
    c.hline(19, 28, 27, cream[1])
    # Crossed solid-oak legs & stretcher bar (y=21..26)
    c.vline(19, 21, 26, cedar[4])
    c.vline(20, 21, 26, wood[2])
    c.vline(27, 21, 26, cedar[3])
    c.vline(28, 21, 26, wood[1])
    c.hline(20, 27, 24, wood[3])

    # 3/4 Elliptical Round Honey-Oak Tabletop (cx=23.5, cy=16.0, rx=6.8, ry=4.2)
    for y in range(12, 22):
        for x in range(17, 31):
            dx = (x - 23.5) / 6.8
            dy = (y - 16.0) / 4.2
            d2 = dx * dx + dy * dy
            dy_rim = (y - 17.2) / 4.2
            d2_rim = dx * dx + dy_rim * dy_rim
            if d2 <= 1.0:
                if d2 > 0.78 and y <= 14:
                    col = wood[2]
                elif (x + y * 2) % 7 == 0:
                    col = fwood[4]
                elif x <= 25 and y <= 17:
                    col = cedar[6] if y in (15, 16) else cedar[5]
                else:
                    col = cedar[4]
                c.px(x, y, col)
            elif y >= 17 and d2_rim <= 1.0:
                # 2px curved solid-oak tabletop front rim thickness
                c.px(x, y, wood[3] if x < 25 else wood[1])

    # 4. Props on Round Oak Tea Table: Potted Plant + Teacup Tray
    # Leafy green mini potted plant (x=19..22, y=8..15)
    c.px(20, 8, foliage[5])
    c.px(21, 8, foliage[4])
    c.px(19, 9, foliage[6])
    c.px(20, 9, foliage[4])
    c.px(21, 9, foliage[5])
    c.px(22, 9, foliage[3])
    c.px(19, 10, foliage[4])
    c.px(20, 10, foliage[3])
    c.px(21, 10, foliage[6])
    c.px(22, 10, foliage[2])
    c.hline(20, 21, 11, foliage[2])
    # Warm terracotta mini pot (x=20..21, y=12..14)
    c.hline(19, 22, 12, brick[5])
    c.rect(20, 13, 21, 14, brick[4])
    c.px(21, 14, brick[2])
    c.hline(20, 22, 15, wood[3])  # tiny pot shadow on oak table

    # Wooden Teacup Tray with Twin Ceramic Teacups (x=23..29, y=14..18)
    c.rect(23, 15, 29, 18, wood[3])
    c.rect(24, 15, 28, 17, fwood[3])
    # Teacup 1 (x=24..25, y=14..15) with warm herbal tea
    c.hline(24, 25, 14, white[6])
    c.px(25, 14, R["orange"][4])
    c.hline(24, 25, 15, R["coolwhite"][4])
    # Teacup 2 (x=27..28, y=15..16) with warm herbal tea
    c.hline(27, 28, 15, white[6])
    c.px(27, 15, R["orange"][4])
    c.hline(27, 28, 16, R["coolwhite"][4])

    return c


def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("mc-ogv2-lib-rfid-gates.png", build_lib_rfid_gates),
        ("mc-ogv2-lib-compact-stacks.png", build_lib_compact_stacks),
        ("mc-ogv2-yaja-carrel-row.png", build_yaja_carrel_row),
        ("mc-ogv2-staff-island-4.png", build_staff_island_4),
        ("mc-ogv2-infirmary-curtain-beds.png", build_infirmary_curtain_beds),
        ("mc-ogv2-counseling-tea-set.png", build_counseling_tea_set),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = False

    print(
        f"{'Sprite':<36} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6} {'SHA256':<16} {'Status'}"
    )
    print("-" * 102)
    for filename, fn in builders:
        out_path = OUT_DIR / filename
        canvas = fn(ramps)
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            failed = True
        print(
            f"{filename:<36} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {sha} {status}"
        )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
