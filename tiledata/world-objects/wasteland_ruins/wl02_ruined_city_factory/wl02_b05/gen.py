#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b05.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b05
Title: 버려진 쇼핑몰·슈퍼마켓 잔해 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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
# 1. wl-w02-mal-crt — 32x32px (2x2, Class C)
# 녹슨 쇼핑 카트 무리 — Nested pair of bent rusty wire shopping carts.
# ---------------------------------------------------------------------------
def make_mal_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(16.0, 27.5, 13.0, 2.5, ink[0])

    # Helper to draw one 3/4 wire shopping cart at offset (ox, oy)
    def draw_cart(ox: int, oy: int, rusted: bool) -> None:
        # Lower tubular undercarriage & 4 swivel caster wheels
        for wx, wy in ((ox + 3, oy + 19), (ox + 15, oy + 19), (ox + 5, oy + 17), (ox + 16, oy + 17)):
            c.rect(wx, wy, wx + 2, wy + 2, kur[0])
            c.px(wx + 1, wy + 1, stl[3])
        c.hline(ox + 3, ox + 17, oy + 18, kur[0])
        c.hline(ox + 4, ox + 16, oy + 17, cha[3] if rusted else stl[3])
        # Rear upright stanchions from wheels to push handle
        c.vline(ox + 2, oy + 3, oy + 18, kur[0])
        c.vline(ox + 3, oy + 4, oy + 17, stl[4])

        # Wire Mesh Basket Body (tapered 3/4 trapezoid: x=ox+3..ox+19, y=oy+5..oy+14)
        c.frame(ox + 3, oy + 5, ox + 19, oy + 14, kur[0])
        # Interior dark mesh cavity + checkerboard wire lattice!
        for y in range(oy + 6, oy + 14):
            for x in range(ox + 4, ox + 19):
                if (x + y) % 2 == 0:
                    wcol = cha[4] if (rusted and (x * y) % 3 == 0) else stl[4]
                    c.px(x, y, wcol)
                else:
                    c.px(x, y, kur[1])
        # Bright 3/4 top basket rim loop (y=oy+4..oy+6)
        c.hline(ox + 3, ox + 19, oy + 5, stl[6] if not rusted else cha[5])
        c.hline(ox + 4, ox + 18, oy + 8, stl[5])  # mid horizontal wire rib
        c.hline(ox + 4, ox + 17, oy + 14, cha[3] if rusted else stl[3])
        # Faded Red Plastic Push-Handle Bar & Child Seat Flap at Rear-Left (ox+1..ox+5, oy+3..oy+8)
        c.rect(ox + 1, oy + 3, ox + 4, oy + 5, kur[0])
        c.hline(ox + 2, ox + 3, oy + 4, red[4] if not rusted else red[2])
        c.vline(ox + 5, oy + 6, oy + 10, red[3])  # folded red child-seat back

    # Rear/Left Cart #1 (ox=2, oy=5, heavily rusted & slightly bent)
    draw_cart(2, 5, rusted=True)
    # Front/Right Nested Cart #2 jammed into Cart #1 (ox=9, oy=7)
    draw_cart(9, 7, rusted=False)
    # Extra bent rusted corner bar & stray rust patches on front cart nose
    c.rect(24, 15, 27, 18, cha[3])
    c.px(27, 13, stl[5])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-mal-shf — 64x48px (4x3, Class A)
# 무너진 마트 진열대 — Leaning supermarket gondola shelf with sparse dented cans.
# ---------------------------------------------------------------------------
def make_mal_shf() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    kin = R["kinari"]
    crm = R["cream"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]

    # Ground contact shadow
    c.ellipse(31.5, 44.2, 29.0, 2.6, ink[0])

    # Main 3/4 Double-Bay Supermarket Gondola Shelving Unit (x=4..59, y=4..44)
    c.rect(5, 4, 58, 43, kur[0])

    # 3/4 Top Canopy Cap of Gondola Backboard (y=4..8, x=6..57)
    c.rect(6, 5, 57, 8, kin[4])
    c.hline(6, 57, 5, crm[6])  # top-left catchlight
    c.hline(6, 57, 8, kur[0])
    # Faded aisle category header strip ("AISLE 4" in faded teal/red on top fascia y=9..11)
    c.rect(6, 9, 57, 11, tel[2])
    for tx in (12, 16, 20, 38, 42, 46):
        c.hline(tx, tx + 2, 10, crm[5])

    # Pegboard Steel Backing Wall across Left Bay (x=6..31) & Right Bay (x=32..57), y=12..40
    c.rect(6, 12, 57, 40, kin[2])
    for y in range(13, 40, 2):
        for x in range(8, 56, 3):
            c.px(x, y, kin[0])  # pegboard holes!
    # Vertical steel upright T-posts at left (x=5..7), center (x=31..32), right (x=56..58)
    for ux in (6, 31, 56):
        c.rect(ux, 5, ux + 1, 43, kur[0])
        c.vline(ux, 6, 42, stl[4])
    # Rust water-damage blotch on pegboard backing
    c.rect(22, 14, 27, 19, cha[4])
    c.rect(24, 16, 26, 18, cha[3])

    # Base Deck Plinth Shelf (3/4 deep bottom gondola deck: x=4..59, y=38..44)
    c.rect(4, 38, 59, 44, kur[0])
    c.rect(5, 39, 58, 41, kin[3])
    c.hline(5, 58, 41, crm[5])  # front price-rail lip
    c.rect(5, 42, 58, 43, kur[1])  # dark kickplate recess

    # Left Bay Tiered Shelves: Upper shelf level (y=20..22), Middle shelf level (y=29..31)
    for sy in (20, 29):
        c.rect(6, sy, 31, sy + 2, kur[0])
        c.hline(7, 30, sy, kin[4])
        c.hline(7, 30, sy + 1, red[3])  # faded red supermarket price-tag molding strip!

    # Right Bay Shelves: Upper shelf broken/collapsed diagonally! Lower shelf intact at y=30..32
    c.rect(32, 30, 56, 32, kur[0])
    c.hline(33, 55, 30, kin[4])
    c.hline(33, 55, 31, red[3])
    # Collapsed leaning upper-right shelf tilting from (33, 18) down to (55, 25)!
    c.line(33, 18, 55, 24, kur[0])
    c.line(33, 19, 55, 25, kin[4])
    c.line(33, 20, 55, 26, red[3])
    c.line(33, 21, 55, 27, kur[0])

    # Sparse Looted Dented Tin Cans & Crushed Boxes on Shelves & Floor!
    # Left upper shelf cans (red soup can + blue tin)
    c.rect(10, 16, 12, 19, kur[0])
    c.rect(10, 17, 11, 19, red[3])
    c.px(10, 16, stl[5])
    c.rect(15, 17, 17, 19, blu[3])
    c.px(15, 17, stl[5])
    # Left middle shelf: tipped-over cereal box & dented yellow can
    c.rect(11, 25, 16, 28, kur[0])
    c.rect(12, 26, 15, 28, cha[6])
    c.rect(23, 26, 25, 28, tel[3])
    # Left bottom deck: 2 stacked cans
    c.rect(9, 35, 11, 38, red[4])
    c.px(9, 35, stl[6])
    # Right lower shelf: lone dented blue box
    c.rect(45, 26, 49, 29, kur[0])
    c.rect(46, 27, 48, 29, blu[4])
    # Spilled tin cans tumbled onto floor in front of collapsed right bay (y=43..46)
    c.rect(38, 43, 41, 45, kur[0])
    c.hline(39, 40, 44, red[3])
    c.px(41, 44, stl[5])
    c.rect(46, 44, 49, 46, kur[0])
    c.hline(47, 48, 45, cha[6])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-mal-chk — 64x32px (4x2, Class B)
# 부서진 계산대 컨베이어 — Looted checkout lane counter with dead register and scanner.
# ---------------------------------------------------------------------------
def make_mal_chk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    kin = R["kinari"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(31.5, 28.5, 29.5, 2.3, ink[0])

    # Main 3/4 Supermarket Checkout Lane Counter Body (x=3..60, y=10..28)
    c.rect(3, 10, 60, 28, kur[0])

    # 1) 3/4 Top Counter Plane (y=10..18, x=4..59)
    # Stainless steel perimeter bumper trim
    c.rect(4, 11, 59, 18, stl[4])
    c.hline(4, 59, 11, stl[6])
    c.vline(4, 11, 27, stl[5])
    # Left Half: Dusty Black Rubber Conveyor Belt (x=6..31, y=12..17)
    c.rect(6, 12, 31, 17, kur[0])
    c.rect(7, 13, 30, 16, kur[2])
    c.hline(7, 30, 13, kur[3])  # dusty belt sheen
    # Torn diagonal rip across rubber belt + "NEXT CUSTOMER" yellow plastic divider bar
    c.line(15, 13, 18, 16, kur[0])
    c.vline(24, 12, 17, cha[6])
    # Center: Recessed Stainless Flatbed Barcode Laser Scanner Window (x=33..40, y=13..17)
    c.rect(33, 13, 40, 17, stl[5])
    c.rect(34, 14, 39, 16, gls[2])
    c.px(35, 15, red[3])  # dead red laser diode reflection
    c.px(38, 14, gls[6])
    # Right End: Bagging Well Recess (x=51..58, y=12..17)
    c.rect(51, 12, 58, 17, kur[1])
    c.rect(52, 13, 57, 16, stl[2])

    # 2) Dead Boxy POS Cash Register, Popped Cash Drawer & Spilled Receipt Tape (x=40..51, y=3..17)
    # Register base & popped-open empty cash tray jutting forward (x=41..50, y=9..15)
    c.rect(41, 6, 50, 15, kur[0])
    c.rect(42, 7, 49, 12, kin[3])
    c.hline(42, 49, 7, kin[5])
    # Tilted dead customer/cashier LCD monitor head on top (x=42..48, y=2..7)
    c.rect(42, 2, 48, 7, kur[0])
    c.rect(43, 3, 47, 6, gls[0])
    c.line(43, 6, 46, 3, gls[4])
    # Popped-open black plastic coin/bill till drawer jutting out over front counter edge (x=41..49, y=14..19)
    c.rect(41, 14, 49, 19, kur[0])
    c.rect(42, 15, 48, 18, kur[2])
    c.px(43, 16, kur[0])  # empty coin compartments
    c.px(45, 16, kur[0])
    c.px(47, 16, kur[0])
    # Long white paper receipt tape spilling out of printer down front of counter!
    c.vline(40, 11, 23, kin[5])
    c.vline(39, 18, 25, kin[4])
    c.px(38, 25, kin[5])

    # 3) Front Vertical Laminated Checkout Cabinet Wall (y=19..27, x=4..59)
    c.hline(4, 59, 19, kur[0])
    c.rect(5, 20, 58, 26, tel[2])  # faded retro supermarket teal side paneling!
    c.hline(5, 38, 20, tel[3])
    # Stainless kickplate & bumper rail along bottom & middle
    c.hline(5, 58, 23, stl[4])
    c.hline(5, 58, 27, kur[1])
    # Illuminated-dead Lane Number Box ("3") on left front corner (x=7..12, y=20..25)
    c.rect(7, 20, 12, 25, kur[0])
    c.rect(8, 21, 11, 24, cha[6])
    c.px(9, 22, kur[0])
    # Rust & scuff dents along front panel
    c.rect(22, 24, 26, 26, cha[3])
    c.rect(50, 21, 54, 25, cha[3])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-mal-frz — 64x32px (4x2, Class B)
# 열려있는 냉동 진열고 — Rusted supermarket chest freezer with cracked sliding glass.
# ---------------------------------------------------------------------------
def make_mal_frz() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(31.5, 28.5, 29.5, 2.3, ink[0])

    # Main 3/4 Supermarket Island Chest Freezer Body (x=3..60, y=6..28)
    c.rect(3, 6, 60, 28, kur[0])

    # 1) 3/4 Top Freezer Display Rim & Sliding Glass Lids (y=6..16, x=4..59)
    c.rect(4, 7, 59, 16, cwh[4])
    c.hline(4, 59, 7, cwh[5])  # bright top-back enameled rim
    c.vline(4, 7, 27, cwh[4])
    # Dark rubber thermal gasket frame around top well (x=6..57, y=8..15)
    c.frame(6, 8, 57, 15, kur[1])

    # Left Half of Well (x=7..28, y=9..14): Lid Slid Open! Exposing Dark Well & Rusted Wire Divider Baskets
    c.rect(7, 9, 28, 14, kur[0])
    c.rect(8, 9, 27, 14, kur[1])
    for wx in range(10, 27, 4):
        c.vline(wx, 9, 14, stl[3] if wx != 18 else cha[4])  # wire freezer basket dividers
    c.hline(8, 27, 11, stl[2])
    # Spoiled thawed carton remnant inside open freezer basket
    c.rect(12, 12, 15, 14, red[2])

    # Right Half of Well (x=29..56, y=9..14): Overlapping Cracked Sliding Tempered Glass Lids!
    c.rect(29, 9, 56, 14, gls[2])
    c.frame(29, 9, 43, 14, stl[4])  # slid-over inner glass frame
    c.frame(43, 9, 56, 14, stl[3])
    # Diagonal specular glare + jagged spiderweb cracks on right glass pane
    c.line(31, 13, 35, 10, gls[5])
    c.line(46, 10, 53, 13, gls[6])
    c.line(52, 10, 47, 14, kur[0])
    c.px(50, 12, gls[6])

    # 2) Front Vertical Enameled Freezer Wall, Bumper Rail & Compressor Louvers (y=17..27)
    # Blue plastic supermarket frozen-food price/trim strip along front lip (y=16..17)
    c.hline(4, 59, 16, blu[3])
    c.hline(4, 59, 17, kur[0])
    # White enameled front body (y=18..27, x=5..58)
    c.rect(5, 18, 58, 27, cwh[3])
    c.hline(5, 58, 18, cwh[4])
    # Gray rubber cart-bumper guard rail across mid-front (y=22..23)
    c.hline(4, 59, 22, kur[2])
    c.hline(4, 59, 23, stl[2])

    # Left Compressor Access Panel with Louver Grille & Digital Thermometer (x=7..18, y=19..26)
    c.rect(7, 19, 17, 26, kur[1])
    for ly in (20, 22, 24):
        c.hline(8, 16, ly, stl[2])
    # Dead temperature readout window
    c.rect(20, 19, 24, 21, kur[0])
    c.px(21, 20, red[3])

    # Heavy Orange-Brown Rust Streaks Bleeding from Seams & Bottom Edge
    c.rect(31, 18, 34, 21, cha[4])
    c.vline(32, 21, 26, cha[3])
    c.rect(47, 24, 53, 27, cha[3])
    c.hline(48, 52, 26, cha[2])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-mal-mnq — 32x48px (2x3, Class A)
# 쓰러진 마네킹 옷걸이 — Tilted clothing rack with cracked dusty store mannequin.
# ---------------------------------------------------------------------------
def make_mal_mnq() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    kin = R["kinari"]
    crm = R["cream"]
    red = R["red"]
    nav = R["navy"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(15.5, 44.2, 13.0, 2.5, ink[0])

    # --- Left/Rear: Chrome Boutique Garment Rack with Tattered Hanging Clothes (x=3..20, y=10..44) ---
    # Base caster rail feet (x=3..19, y=41..44)
    c.rect(3, 41, 19, 43, kur[0])
    c.hline(4, 18, 42, stl[4])
    c.px(4, 44, kur[1])
    c.px(18, 44, kur[1])
    # Left & right vertical chrome rack uprights (slightly tilted right at top)
    c.vline(5, 11, 41, kur[0])
    c.vline(6, 11, 41, stl[5])
    c.vline(17, 12, 41, kur[0])
    c.vline(18, 12, 41, stl[3])
    # Top chrome garment rail bar (x=4..20, y=10..12)
    c.hline(4, 20, 10, kur[0])
    c.hline(4, 20, 11, stl[6])
    c.hline(4, 20, 12, kur[0])

    # Two Tattered Boutique Garments on Wire Hangers (y=12..34)
    # Garment 1: Faded crimson coat/dress with ragged torn hem (x=6..11, y=13..33)
    c.px(8, 12, stl[5])  # hanger hook
    c.rect(6, 14, 11, 32, kur[0])
    c.rect(7, 15, 10, 31, red[2])
    c.vline(7, 15, 30, red[3])
    c.px(8, 32, None)  # moth-eaten / torn hem notch
    c.px(10, 33, red[2])
    # Garment 2: Dusty navy jacket hanging beside it (x=12..17, y=14..30)
    c.px(14, 12, stl[5])
    c.rect(12, 15, 16, 29, kur[0])
    c.rect(13, 16, 15, 28, nav[2])
    c.vline(13, 16, 27, nav[3])

    # --- Right/Foreground: Tilted Dusty Cracked Store Mannequin on Rusted Stand (x=15..29, y=5..45) ---
    # Round rusted steel mannequin base plate (cx=22.5, cy=43.5, rx=5.5, ry=2.0)
    c.ellipse(22.5, 43.5, 5.8, 2.0, kur[0])
    c.ellipse(22.5, 43.3, 4.8, 1.3, cha[3])
    c.px(20, 43, stl[4])
    # Leaning steel support rod rising from base to hip (22,43 -> 21,27)
    c.line(22, 42, 21, 27, kur[0])
    c.line(23, 42, 22, 27, stl[4])

    # Fiberglass Mannequin Pelvis, Waisted Torso & Shoulders tilted at slight angle (x=17..27, y=13..28)
    c.rect(18, 14, 26, 27, kur[0])
    c.rect(19, 15, 25, 26, kin[3])
    c.vline(19, 15, 25, crm[5])  # top-left highlight on sculpted torso
    c.vline(25, 16, 26, kin[1])  # right side shadow
    # Sculpted waist taper
    c.px(18, 21, None)
    c.px(19, 21, kur[0])
    c.px(26, 21, None)
    c.px(25, 21, kur[0])
    # Tattered dusty teal/ochre boutique scarf draped diagonally across mannequin chest
    c.line(19, 15, 24, 20, cha[5])
    c.line(19, 16, 23, 20, cha[4])
    # Dark jagged crack across fiberglass abdomen & broken left arm socket!
    c.line(20, 22, 24, 25, kur[0])
    c.rect(16, 15, 18, 18, kur[0])  # armless shoulder socket joint
    c.px(17, 16, kin[1])
    # Right dangling articulated mannequin arm (x=26..28, y=16..27)
    c.vline(27, 16, 26, kur[0])
    c.vline(26, 16, 26, kin[2])

    # Tilted Faceless Oval Fiberglass Mannequin Head with Crack (x=19..25, y=6..13)
    c.ellipse(22.0, 9.5, 3.3, 4.0, kur[0])
    c.ellipse(22.0, 9.5, 2.3, 3.0, kin[4])
    c.px(21, 7, crm[6])
    c.line(22, 8, 23, 11, kur[0])  # head crack

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-mal-esc — 64x48px (4x3, Class A)
# 멈춘 에스컬레이터 계단 — Stalled metal escalator segment with shattered glass balustrade.
# ---------------------------------------------------------------------------
def make_mal_esc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    cha = R["cha"]
    con = R["concrete"]

    # Ground contact shadow
    c.ellipse(31.5, 43.8, 29.5, 3.0, ink[0])

    # --- 3/4 Ascending Escalator Segment (Lower Landing at Front-Left -> Upper Steps Rising Back-Right) ---
    # Concrete & Steel Side Truss Under-Structure on Right/Front (x=8..58, y=18..43)
    for x in range(10, 58):
        t = (x - 10) / 47.0
        y_top_truss = int(round(34 - t * 20))
        y_bot_truss = int(round(43 - t * 11))
        c.vline(x, y_top_truss, y_bot_truss, stl[2])
        c.px(x, y_top_truss, kur[0])
        c.px(x, y_bot_truss, kur[0])
    # Rust & panel seams on stainless side truss cladding
    for sx in (20, 32, 44):
        c.vline(sx, 24, 39, kur[1])
    c.rect(35, 31, 40, 35, cha[3])

    # Lower Stainless Comb-Plate Landing Platform at Front-Left (x=4..22, y=33..43)
    c.rect(4, 34, 22, 43, kur[0])
    c.rect(5, 35, 21, 41, stl[4])
    c.hline(5, 21, 35, stl[6])
    # Yellow/black comb-plate safety border teeth at x=20..21
    for yy in range(35, 42):
        c.px(20, yy, cha[6] if yy % 2 == 0 else kur[0])
    c.hline(5, 21, 42, stl[2])

    # Eight Ascending Ribbed Dark-Steel Escalator Steps rising from left (x=18, y=35) to upper-right (x=54, y=13)
    for s_idx in range(8):
        sx0 = 17 + s_idx * 4
        sy0 = 34 - s_idx * 3
        # Each step is 14px deep in 3/4 Y-span (back balustrade to front balustrade)
        # Step tread (top horizontal grooved plate) + step riser (vertical front face)
        c.rect(sx0, sy0 - 7, sx0 + 5, sy0 + 4, kur[0])
        # Tread top with cleated metal grooves & yellow safety step border
        for gy in range(sy0 - 6, sy0 + 3):
            c.hline(sx0 + 1, sx0 + 4, gy, stl[3] if gy % 2 == 0 else kur[2])
        c.vline(sx0 + 1, sy0 - 6, sy0 + 2, cha[5])  # yellow step-edge demarcation line
        # Debris / rubble sitting on stalled step #3
        if s_idx == 3:
            c.rect(sx0 + 2, sy0 - 2, sx0 + 4, sy0, con[4])

    # --- Back/Upper Balustrade Wall with Thick Black Handrail (y shifted -11px behind front balustrade) ---
    for x in range(8, 56):
        t = max(0.0, (x - 14) / 40.0)
        hy = int(round(23 - t * 19))
        # Tempered glass back panel (mostly intact with one crack)
        c.vline(x, hy + 2, hy + 8, gls[2] if x % 9 != 0 else stl[4])
        # Thick black rubber moving handrail loop on top
        c.px(x, hy, kur[0])
        c.px(x, hy + 1, kur[3])

    # --- Front/Lower Balustrade with Shattered Tempered-Glass Panels & Black Rubber Handrail! ---
    for x in range(10, 59):
        t = max(0.0, (x - 16) / 40.0)
        hy = int(round(34 - t * 19))
        # Thick black rubber handrail belt along top (continuous) + curved newel loop at left x=8..11
        c.px(x, hy, kur[0])
        c.px(x, hy + 1, kur[4])
        c.px(x, hy + 2, kur[1])
        # Middle section (x=28..43): SHATTERED missing glass gap with jagged shards at bottom/sides!
        if 28 <= x <= 43:
            if x in (28, 29, 42, 43) or (x % 3 == 0):
                c.vline(x, hy + 6, hy + 9, gls[5])
                c.px(x, hy + 5, gls[6])
        else:
            # Intact dusty tempered glass balustrade with diagonal glare & cracks
            c.vline(x, hy + 3, hy + 9, gls[3])
            if (x + hy) % 7 == 0:
                c.px(x, hy + 5, gls[6])
        # Lower stainless deck molding strip below glass
        c.px(x, hy + 10, stl[5])
        c.px(x, hy + 11, kur[0])

    # Curved front-left handrail newel end-loop (x=7..10, y=34..41)
    c.rect(7, 35, 10, 41, kur[0])
    c.vline(8, 36, 40, kur[3])
    # Scattered shattered glass shards on lower landing comb-plate
    for gx, gy in ((11, 38), (14, 39), (16, 37)):
        c.px(gx, gy, gls[6])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-mal-fnt — 64x48px (4x3, Class A)
# 말라붙은 쇼핑몰 분수대 — Dry cracked stone mall fountain basin filled with rubble.
# ---------------------------------------------------------------------------
def make_mal_fnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    asp = R["asphalt"]
    mos = R["moss"]
    cha = R["cha"]
    stl = R["steel"]

    # Ground contact shadow
    c.ellipse(31.5, 42.5, 29.5, 4.5, ink[0])

    # Outer 3/4 Elliptical Stone Fountain Basin Wall (Front vertical skirt + Top wide sit-coping rim)
    # Front stone wall thickness (cy shifted down to 28..33, rx=28, ry=13)
    for dy in range(6, 0, -1):
        col = kur[0] if dy in (6, 1) else (stn[2] if dy > 3 else stn[3])
        c.ellipse(31.5, 26.5 + dy, 28.5, 12.5, col)
    # Vertical masonry block joints & cracks along front stone skirt (y=35..43)
    for jx in (14, 23, 32, 41, 50):
        c.vline(jx, 37, 42, stn[0])
    # Jagged breach crack on front-right coping wall (x=42..46, y=32..42)
    c.line(43, 33, 45, 41, kur[0])
    c.line(44, 34, 46, 41, stn[1])

    # 3/4 Wide Carved Stone Coping Rim Top Plane (cx=31.5, cy=26.5, rx=28.5, ry=12.5)
    c.ellipse(31.5, 26.5, 28.5, 12.5, kur[0])
    c.ellipse(31.5, 26.5, 27.3, 11.5, stn[4])
    c.ellipse(31.0, 26.0, 26.5, 10.8, stn[5])  # top-left lit coping surface

    # Sunken Dry Fountain Basin Interior Floor (cx=31.5, cy=27.0, rx=23.0, ry=8.8)
    c.ellipse(31.5, 27.0, 23.2, 9.0, kur[0])
    # Inner back rim vertical drop shadow visible at top of basin (y=18..22)
    c.ellipse(31.5, 27.5, 22.2, 8.0, stn[1])
    # Dry cracked dark basin floor coated in dried moss/algae stain rings
    c.ellipse(31.5, 28.2, 21.5, 7.0, asp[2])
    c.ellipse(31.5, 28.4, 17.5, 5.4, mos[1])
    c.ellipse(31.5, 28.5, 14.0, 4.0, asp[1])
    # Floor cracks & rusted brass water-jet ring nozzles inside dry basin
    c.line(15, 27, 23, 30, kur[0])
    c.line(39, 26, 46, 29, kur[0])
    for nx, ny in ((18, 28), (24, 32), (39, 32), (45, 28)):
        c.px(nx, ny, cha[4])

    # Rubble Chunks & Fallen Ceiling Masonry Inside Dry Basin!
    for rx, ry, rw in ((14, 25, 4), (40, 28, 5), (21, 29, 3), (36, 24, 3)):
        c.rect(rx, ry, rx + rw, ry + 2, kur[0])
        c.rect(rx + 1, ry, rx + rw - 1, ry + 1, con[4])
        c.px(rx + 1, ry, con[5])

    # Central Cracked Two-Tier Carved Stone Fountain Pedestal & Upper Bowl (cx=31.5, y=7..29)
    # Lower octagonal pedestal column rising from dry basin center (x=27..36, y=20..29)
    c.rect(27, 20, 36, 29, kur[0])
    c.rect(28, 21, 35, 28, stn[3])
    c.vline(28, 21, 28, stn[5])
    c.vline(35, 21, 28, mos[2])  # mossy stain on pedestal base

    # Mid Sculpted Stone Tier Bowl (cx=31.5, cy=18.5, rx=9.5, ry=3.8) — chipped on right!
    c.ellipse(31.5, 19.5, 9.5, 3.6, kur[0])
    c.ellipse(31.5, 18.5, 9.5, 3.6, stn[4])
    c.ellipse(31.5, 18.3, 7.5, 2.4, asp[1])  # dry upper bowl hollow
    # Missing broken chunk on right lip of mid bowl (x=38..41, y=17..19)
    c.rect(38, 17, 41, 19, stn[1])
    c.px(38, 18, kur[0])

    # Upper Finial Column & Broken Rusted Iron Spout Pipe at Apex (x=29..34, y=8..18)
    c.rect(29, 11, 34, 18, kur[0])
    c.rect(30, 12, 33, 17, stn[4])
    c.vline(30, 12, 17, stn[6])
    # Bent rusted central fountain nozzle pipe jutting from cracked top
    c.vline(31, 8, 11, kur[0])
    c.vline(32, 8, 11, cha[4])
    c.px(33, 8, stl[4])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-mal-ksk — 48x48px (3x3, Class A)
# 파손된 안내 키오스크 — Smashed hexagonal mall information booth with tattered awning.
# ---------------------------------------------------------------------------
def make_mal_ksk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    mpl = R["maple"]
    crm = R["cream"]
    kin = R["kinari"]
    wod = R["wood"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(23.5, 44.0, 20.5, 3.0, ink[0])

    # --- Lower 3/4 Hexagonal Information Booth Counter Base (y=26..44, x=6..41) ---
    # Three visible facets of hexagon: Left angled facet (x=7..14), Center front facet (x=15..32), Right angled facet (x=33..40)
    c.rect(7, 27, 40, 42, kur[0])
    c.rect(14, 28, 33, 44, kur[0])

    # Left angled counter wall (x=8..14, y=28..41 — lit top-left!)
    c.rect(8, 28, 14, 41, tel[3])
    c.vline(8, 28, 41, tel[4])
    # Center front counter wall (x=15..32, y=29..43) with faded "INFO / ?" badge
    c.rect(15, 29, 32, 43, tel[2])
    c.frame(17, 32, 30, 41, kur[1])
    # Faded cream "?" / "i" information emblem in center panel (x=22..25, y=34..39)
    c.rect(22, 33, 25, 40, nav_col := R["navy"][2])
    c.px(23, 34, crm[6])
    c.vline(23, 36, 39, crm[6])
    c.vline(24, 36, 39, crm[5])
    # Right angled counter wall (x=33..39, y=28..41 — shaded!)
    c.rect(33, 28, 39, 41, tel[1])
    c.rect(35, 36, 38, 40, cha[3])  # water/rust damage

    # 3/4 Hexagonal Wood-Laminate Countertop Ledge (y=25..28, x=6..41)
    c.rect(6, 26, 41, 28, kur[0])
    c.hline(7, 40, 26, wod[5])
    c.hline(14, 33, 27, wod[4])
    c.hline(14, 33, 28, kur[0])

    # --- Middle Smashed Glass Booth Enclosure & Dark Looted Interior (y=15..26, x=8..39) ---
    c.rect(9, 15, 38, 25, kur[1])  # dark booth interior
    # Dead tilted CRT info monitor & scattered mall flyers inside booth
    c.rect(18, 20, 24, 25, kur[0])
    c.rect(19, 21, 23, 24, gls[1])
    c.rect(27, 23, 31, 25, crm[4])  # brochure stack

    # Four Vertical Steel Corner Mullion Posts supporting Canopy (x=8, 15, 32, 39)
    for mx in (8, 15, 32, 39):
        c.vline(mx, 14, 26, kur[0])
        c.vline(mx + 1 if mx < 24 else mx - 1, 15, 25, stl[4])

    # Shattered Glass Window Remnants in Left, Center, and Right Facets!
    # Left facet partially intact cracked glass
    c.rect(10, 16, 14, 24, gls[2])
    c.line(10, 17, 13, 22, gls[5])
    # Center facet smashed wide open — only jagged glass teeth clinging to top & bottom corners!
    for gx in (17, 19, 29, 31):
        c.vline(gx, 16, 18, gls[5])
        c.vline(gx, 23, 25, gls[4])
    c.px(18, 17, gls[6])

    # --- Upper 3/4 Hexagonal Striped Fabric Canopy Awning with Tattered Scallops (y=3..17, x=4..43) ---
    # Conical 6-rib striped red-and-cream mall kiosk roof tapering to central finial at (23.5, 4)
    for y in range(4, 15):
        t = (y - 4) / 10.0
        half_w = int(round(3 + t * 16.5))
        xl = 23 - half_w
        xr = 24 + half_w
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            # Radial awning stripe index around apex (23.5, 3)
            dx = x - 23.5
            stripe = int((dx / max(2.0, half_w)) * 4.5 + 5) % 2 == 0
            if dx < -half_w * 0.35:
                col = red[3] if stripe else crm[5]  # lit left slope
            elif dx < half_w * 0.35:
                col = red[2] if stripe else kin[3]  # center front slope
            else:
                col = mpl[2] if stripe else kin[1]  # shaded right slope
            c.px(x, y, col)
    # Metal finial knob at awning peak
    c.rect(23, 2, 24, 4, kur[0])
    c.px(23, 3, stl[5])

    # Tattered Hanging Front Valance Scallops along y=14..17 (x=5..42) with torn missing gap!
    c.hline(5, 42, 14, kur[0])
    for x in range(6, 42):
        if 23 <= x <= 27:
            # Ripped-off awning flap hanging down crookedly on right edge of tear!
            if x == 27:
                c.vline(27, 15, 19, mpl[3])
            continue
        stripe = ((x // 3) % 2 == 0)
        scol = red[3] if stripe else kin[4]
        if x > 32:
            scol = mpl[2] if stripe else kin[2]
        c.vline(x, 15, 16 + (x % 2), scol)
        c.px(x, 17 + (x % 2), kur[0])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-mal-bnn — 32x48px (2x3, Class A)
# 찢어진 세일 현수막 스탠드 — Toppled promotional banner frame with faded red sale cloth.
# ---------------------------------------------------------------------------
def make_mal_bnn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(16.0, 44.0, 12.0, 2.5, ink[0])

    # Weighted Rectangular Steel Retail Pedestal Base (tilted/cocked at floor: x=6..24, y=40..45)
    c.rect(6, 40, 24, 44, kur[0])
    c.rect(7, 41, 23, 43, stl[3])
    c.hline(7, 23, 41, stl[5])
    c.rect(18, 42, 22, 43, cha[3])  # rust corner

    # Bent Leaning Chrome Support Mast & Snapped Top Crossbar (leaning from base x=15 up-left to x=11, y=4)
    c.line(15, 40, 11, 5, kur[0])
    c.line(16, 40, 12, 5, stl[5])
    # Angled top aluminum hanger arm (tilted down to right: (6, 5) -> (25, 9))
    c.line(6, 5, 25, 9, kur[0])
    c.line(6, 6, 25, 10, stl[6])

    # Tattered Faded Crimson Promotional "SALE %" Cloth Banner Draping Asymmetrically (y=6..38)
    for y in range(7, 38):
        # Top slopes with bent crossbar; right corner unhooked & sagging!
        y_start = 6 + (1 if y > 15 else 0)
        xl = 7 + (y - 7) // 12
        xr = 24 - (1 if y > 26 else 0)
        # Torn diagonal rip cutting into lower half of banner (y >= 29)
        if y >= 31:
            # Split into two ragged fluttering tails!
            # Left tail
            if y < 37:
                c.hline(xl, 14 - (y - 31) // 2, y, mpl[2])
                c.px(xl, y, kur[0])
                c.px(14 - (y - 31) // 2, y, kur[0])
            # Right longer tail
            c.hline(17 + (y - 31) // 3, xr, y, mpl[1])
            c.px(17 + (y - 31) // 3, y, kur[0])
            c.px(xr, y, kur[0])
            continue

        if y < y_start:
            continue
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            # Cloth fold shading
            if x < xl + 4:
                col = red[3]
            elif x < xr - 4:
                col = red[2] if (x + y // 4) % 5 != 0 else mpl[3]
            else:
                col = mpl[2]
            c.px(x, y, col)

    # Top yellow/gold promotional header stripe on cloth
    c.line(8, 8, 23, 11, cha[6])

    # Bold Faded Cream/Yellow "%" Discount Graphic & "SALE" Block Bars on Cloth (y=13..27)
    # Large "%" symbol in center (x=12..20, y=14..22)
    c.rect(12, 14, 14, 16, crm[5])  # upper-left circle of %
    c.px(13, 15, red[2])
    c.line(19, 14, 12, 22, cha[7])  # bold diagonal slash of %
    c.line(20, 14, 13, 22, crm[5])
    c.rect(18, 20, 20, 22, crm[4])  # lower-right circle of %
    c.px(19, 21, mpl[2])
    # Faded block text bars below % (y=25..27)
    for bx in (10, 14, 18):
        c.rect(bx, 25, bx + 2, 27, cha[6])

    # Lower snapped aluminum bottom weight rod dangling crookedly from right tail (x=15..25, y=37..39)
    c.line(15, 36, 25, 39, kur[0])
    c.line(15, 37, 25, 40, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-mal-til — 48x32px (3x2, Class D, decal=true)
# 깨진 대리석 몰 타일 — Cracked checkerboard shopping mall floor tile decal.
# ---------------------------------------------------------------------------
def make_mal_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    con = R["concrete"]
    kin = R["kinari"]
    crm = R["cream"]
    til = R["tile"]
    kaw = R["kawara"]

    # Flat Irregular Patch of 6x6px Mall Atrium Checkerboard Marble Tiles (7 cols x 4 rows)
    # Grid origin at (x=3, y=4), each marble tile = 6x6px -> spans x=3..44, y=4..27
    missing_cells = {
        (0, 0), (6, 0), (0, 3), (6, 3),  # ragged outer corners omitted (transparent)
        (5, 0), (1, 3),                  # extra organic ragged edge cutouts
    }
    popped_mortar_cells = {
        (2, 1), (4, 2),                  # popped-out missing tiles exposing dark mortar bed!
    }

    for gy in range(4):
        for gx in range(7):
            if (gx, gy) in missing_cells:
                continue
            x0 = 3 + gx * 6
            y0 = 4 + gy * 6
            x1 = x0 + 5
            y1 = y0 + 5

            # Grout border around tile
            c.rect(x0, y0, x1, y1, asp[1])

            if (gx, gy) in popped_mortar_cells:
                # Exposed recessed dark cement mortar subfloor with combed adhesive ridges
                c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, asp[0])
                c.hline(x0 + 1, x1 - 1, y0 + 2, asp[2])
                c.hline(x0 + 1, x1 - 1, y0 + 4, asp[2])
                continue

            is_light = ((gx + gy) % 2 == 0)
            if is_light:
                # Dusty Cream/Kinari Marble Tile
                c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, kin[3])
                c.hline(x0 + 1, x1 - 1, y0 + 1, crm[5])  # subtle marble edge gleam
                # Faint diagonal marble vein
                c.px(x0 + 2, y0 + 3, kin[2])
                c.px(x0 + 3, y0 + 2, kin[2])
            else:
                # Slate Blue-Grey Mall Terrazzo/Marble Tile
                c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, til[2])
                c.hline(x0 + 1, x1 - 1, y0 + 1, kaw[4])
                c.px(x0 + 3, y0 + 3, til[3])

    # Crisp Hairline Fracture Cracks cutting across multiple tiles
    c.line(11, 7, 17, 13, asp[0])
    c.line(28, 11, 36, 17, kur[1])
    c.line(21, 18, 25, 24, asp[0])

    # Loose Broken Marble Tile Shards & Dust Crumbs scattered around ragged perimeter
    c.rect(40, 7, 42, 8, kin[3])
    c.px(40, 7, crm[5])
    c.rect(6, 23, 8, 24, til[2])
    c.px(19, 12, kin[4])  # shard resting inside popped mortar pit
    c.px(29, 19, con[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-mal-crt", 2, 2, "Class C", make_mal_crt),
    ("wl-w02-mal-shf", 4, 3, "Class A", make_mal_shf),
    ("wl-w02-mal-chk", 4, 2, "Class B", make_mal_chk),
    ("wl-w02-mal-frz", 4, 2, "Class B", make_mal_frz),
    ("wl-w02-mal-mnq", 2, 3, "Class A", make_mal_mnq),
    ("wl-w02-mal-esc", 4, 3, "Class A", make_mal_esc),
    ("wl-w02-mal-fnt", 4, 3, "Class A", make_mal_fnt),
    ("wl-w02-mal-ksk", 3, 3, "Class A", make_mal_ksk),
    ("wl-w02-mal-bnn", 2, 3, "Class A", make_mal_bnn),
    ("wl-w02-mal-til", 3, 2, "Class D (decal)", make_mal_til),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b05 Looted Ruined Shopping Mall (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify_sprite: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) colors={rep.unique_colors}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
