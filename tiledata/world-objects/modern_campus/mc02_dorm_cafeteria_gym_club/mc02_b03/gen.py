#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b03.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b03
Title: 학생식당 배식대·식권기·단체 테이블·퇴식구 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mc-w02-caf-srv (5x2 = 80x32, Class C)
# Long brushed-steel campus cafeteria serving line with sneeze guard, steam trays of curry, rice, and soup.
# ---------------------------------------------------------------------------
def make_caf_srv() -> Canvas:
    c = Canvas(5, 2)  # 80x32
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]
    cd = R["cedar"]
    og = R["orange"]
    yl = R["yellow"]
    fw = R["floorwood"]
    fl = R["foliage"]
    rd = R["red"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Lower Brushed-Stainless & Birch-Clad Front Cabinet (x=3..76, y=17..28)
    c.rect(3, 17, 76, 28, st[3])
    # Warm birch decorative customer front panels in 4 bays
    for bx0, bx1 in ((6, 21), (24, 38), (41, 55), (58, 73)):
        c.rect(bx0, 19, bx1, 26, cd[4])
        c.hline(bx0, bx1, 19, cd[5])
        c.hline(bx0, bx1, 26, cd[2])
    c.rect(3, 27, 76, 28, ku[2])  # dark recessed kick-plate

    # 3/4 Steam-Table Bain-Marie Top Deck (x=3..76, y=8..14 -> 7px deep stainless top)
    c.rect(3, 8, 76, 14, st[4])
    c.hline(3, 76, 8, st[6])

    # Four Inset Gastronorm Steam Pans:
    # Pan 1 (x=7..21): Fluffy white steamed rice + scoop
    c.rect(7, 9, 21, 13, st[2])
    c.rect(8, 10, 20, 12, wh[6])
    c.px(11, 11, cr[5])
    c.px(16, 10, cr[5])
    c.line(19, 10, 21, 8, st[6])  # rice paddle handle

    # Pan 2 (x=25..39): Rich golden-amber Japanese/Korean curry with carrot & potato cubes
    c.rect(25, 9, 39, 13, st[2])
    c.rect(26, 10, 38, 12, og[2])
    c.hline(27, 37, 11, og[3])
    c.px(29, 11, og[4])
    c.px(33, 10, yl[4])
    c.px(35, 11, rd[4])

    # Pan 3 (x=42..56): Crispy golden fried tonkatsu cutlets & shredded cabbage
    c.rect(42, 9, 56, 13, st[2])
    c.rect(43, 10, 55, 12, fw[3])
    for kx in (44, 47, 50):
        c.vline(kx, 10, 12, fw[5])
    c.rect(52, 10, 55, 12, fl[5])

    # Pan 4 (x=60..72): Steaming miso/doenjang soup vat + ladle
    c.rect(60, 9, 72, 13, st[2])
    c.rect(61, 10, 71, 12, og[3])
    c.px(64, 11, fl[5])  # green onion bits
    c.px(68, 11, wh[6])  # tofu cube
    c.line(70, 10, 72, 8, st[6])

    # Customer 3-Rail Chrome Tray-Slide Ledge running across front (x=2..77, y=15..17)
    c.rect(2, 15, 77, 16, st[5])
    c.hline(2, 77, 15, wh[5])
    c.hline(2, 77, 17, st[1])
    # One stainless meal tray resting on customer slide rail (x=12..21, y=14..16)
    c.rect(12, 14, 21, 16, st[6])
    c.rect(13, 14, 16, 15, wh[6])
    c.rect(17, 14, 20, 15, og[4])

    # Overhead Clear Glass Sneeze-Guard Canopy & Stainless Top Shelf (x=4..75, y=3..9)
    c.rect(4, 3, 75, 4, st[5])
    c.hline(4, 75, 3, st[6])
    # Translucent-look crisp glass sneeze-guard band + diagonal reflections
    c.hline(5, 74, 5, gl[4])
    c.hline(5, 74, 6, gl[5])
    for rx in (11, 29, 48, 66):
        c.line(rx, 7, rx + 2, 5, gl[6])
    # Chrome sneeze-guard stanchions
    for px_s in (5, 23, 40, 58, 74):
        c.vline(px_s, 4, 9, st[5])

    c.outline_silhouette(st[0], 0, 1, 79, 30)
    c.shadow_under(4, 77, 29, 30, sh)

    # Warm overhead heat-lamp glow pixels under sneeze-guard canopy drawn AFTER outline
    for lx in (14, 32, 49, 66):
        c.hline(lx - 1, lx + 1, 5, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-caf-tbl (4x2 = 64x32, Class B)
# Long laminated cafeteria dining table with attached benches and stainless meal trays.
# ---------------------------------------------------------------------------
def make_caf_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cr = R["cream"]
    cd = R["cedar"]
    st = R["steel"]
    bl = R["blue"]
    wh = R["white"]
    og = R["orange"]
    rd = R["red"]
    fl = R["foliage"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Attached Rear Blue Bench Seat peeking behind table (x=7..56, y=4..7)
    c.rect(7, 4, 56, 6, bl[4])
    c.hline(7, 56, 4, bl[5])
    c.hline(7, 56, 6, bl[2])

    # Tubular Steel Underframe Legs & Bench Struts (y=17..28)
    for lx in (11, 31, 51):
        c.rect(lx, 17, lx + 2, 28, st[3])
        c.vline(lx, 17, 28, st[5])

    # Wide 3/4 Cream-Laminate Dining Tabletop with Birch Trim (x=4..59, y=7..17 -> 11px top plane)
    c.rect(4, 7, 59, 16, cr[5])
    c.rect(5, 8, 58, 15, cr[6])
    c.frame(4, 7, 59, 16, cd[4])
    c.hline(4, 59, 7, cd[5])
    c.hline(4, 59, 17, cd[2])

    # Stainless 5-Compartment Meal Trays & Drinks on Tabletop:
    # Front-left tray (x=9..18, y=11..15)
    c.rect(9, 11, 18, 15, st[5])
    c.rect(10, 13, 13, 14, wh[6])  # rice
    c.rect(14, 13, 17, 14, og[3])  # curry
    c.px(11, 12, rd[4])            # kimchi
    c.px(14, 12, fl[5])            # salad
    c.rect(19, 11, 20, 13, bl[4])  # cup

    # Back-center tray (x=26..35, y=8..12)
    c.rect(26, 8, 35, 12, st[5])
    c.rect(27, 9, 30, 11, wh[6])
    c.rect(31, 9, 34, 11, yl[4])
    c.px(36, 9, yl[5])

    # Front-right tray (x=43..52, y=11..15)
    c.rect(43, 11, 52, 15, st[5])
    c.rect(44, 13, 47, 14, wh[6])
    c.rect(48, 13, 51, 14, rd[3])
    c.px(45, 12, fl[5])
    c.px(49, 12, yl[4])

    # Attached Front Molded Blue Bench Seat (x=6..57, y=21..26 -> 4px 3/4 seat top + 2px front lip)
    c.rect(6, 21, 57, 24, bl[4])
    c.hline(6, 57, 21, bl[5])
    c.rect(6, 25, 57, 26, bl[2])
    # Moulded seat divider grooves for 3 seats
    c.vline(23, 21, 25, bl[3])
    c.vline(40, 21, 25, bl[3])
    # Front bench foot struts touching floor (y=27..29)
    for fx in (11, 31, 51):
        c.rect(fx, 27, fx + 2, 29, st[4])

    c.outline_silhouette(st[0], 2, 2, 61, 30)
    c.shadow_under(6, 59, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-caf-ksk (1x3 = 16x48, Class A)
# Tall self-service campus meal-ticket kiosk with illuminated menu screen and receipt slot.
# ---------------------------------------------------------------------------
def make_caf_ksk() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    bl = R["blue"]
    gl = R["glass"]
    og = R["orange"]
    rd = R["red"]
    fl = R["foliage"]
    yl = R["yellow"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # Heavy Flared Dark-Steel Floor Pedestal Plate (x=1..14, y=42..45)
    c.rect(1, 43, 14, 45, ku[2])
    c.hline(2, 13, 42, st[4])

    # Tall Kiosk Chassis with 4px 3/4 Top Plane (x=2..13, y=3..42)
    c.rect(2, 3, 13, 6, cw[5])
    c.hline(2, 13, 3, wh[6])
    c.rect(2, 7, 13, 42, cw[4])
    c.vline(2, 4, 42, wh[6])
    c.vline(13, 4, 42, cw[2])

    # Blue top marquee header ("TICKET")
    c.rect(3, 7, 12, 8, bl[4])

    # Large Portrait Touchscreen Bezel (x=3..12, y=9..27)
    c.rect(3, 9, 12, 27, ku[1])
    c.rect(4, 10, 11, 25, wh[6])

    # Payment & Receipt Module below screen (x=3..12, y=29..36)
    c.rect(4, 29, 11, 35, st[3])
    # Card reader bezel on right (x=9..10, y=30..32)
    c.rect(9, 30, 10, 32, ku[1])
    # Receipt printer slot on left + white meal ticket sticking out (x=5..7, y=31..34)
    c.hline(5, 7, 31, ku[0])
    c.rect(5, 32, 7, 34, wh[6])
    c.px(6, 33, cw[3])

    # Lower access panel door (x=4..11, y=37..41)
    c.frame(4, 37, 11, 41, cw[2])
    c.px(10, 39, st[4])

    c.outline_silhouette(ku[0], 0, 1, 15, 46)
    c.shadow_under(2, 14, 45, 46, sh)

    # Illuminated Touchscreen UI Tiles & Reader LEDs drawn AFTER outline
    c.hline(4, 11, 10, bl[4])
    # 2x3 colorful lunch photo buttons on illuminated menu screen
    tiles = [
        (5, 12, og[4]), (8, 12, rd[4]),
        (5, 16, fl[5]), (8, 16, yl[4]),
        (5, 20, bl[4]), (8, 20, og[3]),
    ]
    for tx, ty, tcol in tiles:
        c.rect(tx, ty, tx + 1, ty + 1, tcol)
    # Glowing green "PAY / ORDER" bar at bottom of screen
    c.hline(5, 10, 24, gr[4])
    c.px(9, 30, gl[6])  # NFC card reader cyan LED
    c.px(6, 29, rd[4])  # QR scanner red dot
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-caf-trp (2x2 = 32x32, Class B)
# Rolling stainless tray and cutlery dispenser rack stacked with clean cafeteria trays and spoon bins.
# ---------------------------------------------------------------------------
def make_caf_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    wh = R["white"]
    cd = R["cedar"]
    bl = R["blue"]
    tl = R["teal"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Four Swivel Caster Wheels at base (y=27..29)
    for wx in (6, 24):
        c.rect(wx, 27, wx + 1, 29, ku[2])
        c.px(wx, 27, st[5])

    # Stainless Cart Body & Open Lower Tumbler Shelf (x=4..27, y=10..27)
    c.rect(4, 10, 27, 26, st[3])
    c.vline(4, 10, 26, st[5])
    c.vline(27, 10, 26, st[2])
    # Open lower recess storing colorful plastic water cups (x=6..25, y=19..25)
    c.rect(6, 19, 25, 24, st[1])
    for cx_t, tcol in ((8, bl[4]), (11, bl[5]), (14, tl[4]), (17, tl[5]), (20, wh[5]), (23, wh[6])):
        c.rect(cx_t, 21, cx_t + 1, 24, tcol)
    c.hline(4, 27, 25, st[5])

    # Left Bay: Tall Nested Stack of Clean Stainless Meal Trays (x=5..15, y=6..17)
    for ty in range(8, 18, 2):
        c.hline(5, 15, ty, st[6])
        c.hline(5, 15, ty + 1, st[3])
    # Top tray 3/4 view showing stamped 5-compartment indentations (x=5..15, y=6..11)
    c.rect(5, 6, 15, 11, st[5])
    c.frame(5, 6, 15, 11, wh[6])
    c.rect(6, 7, 8, 8, st[3])
    c.rect(9, 7, 11, 8, st[3])
    c.rect(12, 7, 14, 8, st[3])
    c.rect(6, 9, 10, 10, st[4])
    c.rect(11, 9, 14, 10, st[4])

    # Right Bay: Raised Angled Cutlery & Napkin Caddy Rack (x=16..26, y=4..16)
    c.rect(16, 5, 26, 16, st[4])
    c.frame(16, 5, 26, 16, st[5])
    # Upper row: 2 angled bins with silver spoons/forks & wooden chopsticks
    c.rect(17, 6, 20, 9, ku[2])
    c.vline(18, 4, 8, wh[6])
    c.vline(19, 4, 8, st[6])
    c.rect(22, 6, 25, 9, ku[2])
    c.vline(23, 4, 8, cd[5])
    c.vline(24, 4, 8, cd[6])
    # Lower row: White paper napkin dispenser & straw bin
    c.rect(17, 11, 21, 15, st[5])
    c.rect(18, 12, 20, 14, wh[6])
    c.rect(22, 11, 25, 15, ku[2])
    c.hline(23, 24, 12, tl[5])

    c.outline_silhouette(st[0], 2, 2, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-caf-ret (3x2 = 48x32, Class B)
# Stainless cafeteria dish-return window counter with rubber tray belt and food waste chute.
# ---------------------------------------------------------------------------
def make_caf_ret() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["steel"]
    ku = R["kuro"]
    gl = R["glass"]
    tl_r = R["tile"]
    wh = R["white"]
    bl = R["blue"]
    gr = R["green"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Upper Dishwashing Room Pass-Through Window on Right (x=16..44, y=3..12)
    c.rect(16, 3, 44, 12, st[4])
    c.hline(16, 44, 3, st[6])
    # Dark tiled kitchen interior + hanging translucent PVC splash strips
    c.rect(18, 5, 42, 11, tl_r[1])
    for sx in range(19, 42, 3):
        c.vline(sx, 5, 10, gl[4])
        c.vline(sx + 1, 5, 10, gl[3])

    # 3/4 Countertop Deck: Left Waste Chute Module (x=3..15) + Right Rubber Conveyor Belt (x=16..44)
    c.rect(3, 10, 15, 16, st[5])
    c.hline(3, 15, 10, st[6])
    # Circular rubber-collared food waste chute
    c.ellipse(9.0, 13.0, 3.8, 2.0, ku[2])
    c.ellipse(9.0, 13.0, 2.6, 1.2, ku[0])
    # Cup liquid dump grid beside chute
    c.rect(13, 11, 14, 15, st[2])

    # Motorized Charcoal Rubber Tray Conveyor Belt (x=16..44, y=11..16)
    c.rect(16, 11, 44, 16, ku[2])
    for bx in range(17, 44, 3):
        c.vline(bx, 11, 15, ku[1])
    c.hline(16, 44, 11, st[4])
    c.hline(16, 44, 16, st[5])

    # Used stainless trays & bowls riding along conveyor belt
    for tx0 in (19, 32):
        c.rect(tx0, 12, tx0 + 7, 15, st[5])
        c.frame(tx0, 12, tx0 + 7, 15, st[6])
        c.rect(tx0 + 1, 13, tx0 + 3, 14, wh[6])  # empty porcelain bowl
        c.px(tx0 + 5, 13, og[3])

    # Lower Brushed-Steel Cabinet & Color-Coded Recycling Doors (x=3..44, y=17..28)
    c.rect(3, 17, 44, 28, st[3])
    c.hline(3, 44, 17, st[2])
    # Left food-waste bin door + green/blue sorting badges
    c.rect(5, 19, 14, 26, st[4])
    c.hline(7, 12, 20, gr[3])
    # Right double service doors under conveyor
    c.rect(17, 19, 29, 26, st[4])
    c.rect(31, 19, 42, 26, st[4])
    c.hline(19, 24, 20, bl[4])
    c.rect(3, 27, 44, 28, ku[2])

    c.outline_silhouette(st[0], 1, 1, 46, 30)
    c.shadow_under(4, 45, 29, 30, sh)

    # Conveyor run green LED & stop red button drawn AFTER outline
    c.px(16, 18, gr[5])
    c.px(18, 18, R["red"][4])
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-caf-wtr (2x2 = 32x32, Class B)
# Wide stainless steel cafeteria self-serve water station with cup dispenser and drip grate.
# ---------------------------------------------------------------------------
def make_caf_wtr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    wh = R["white"]
    ku = R["kuro"]
    bl = R["blue"]
    gl = R["glass"]
    sh = R["asphalt"][0]

    # 3/4 Brushed-Stainless Water Station Top Deck (x=4..27, y=4..8)
    c.rect(4, 4, 27, 8, st[5])
    c.hline(4, 27, 4, st[6])
    c.vline(4, 4, 8, st[6])

    # Twin Vertical Paper/Steel Cup Dispenser Cylinders on Left Top (x=6..11, y=2..9)
    for cx_d in (6, 10):
        c.rect(cx_d, 2, cx_d + 2, 8, st[4])
        c.vline(cx_d, 2, 8, wh[6])
        c.hline(cx_d, cx_d + 2, 2, wh[5])

    # Main Stainless Chiller Body (x=4..27, y=9..28)
    c.rect(4, 9, 27, 28, st[4])
    c.vline(4, 9, 28, st[6])
    c.vline(27, 9, 28, st[2])

    # Recessed Dark Dispensing Alcove (x=7..24, y=10..19)
    c.rect(7, 10, 24, 19, ku[1])
    c.hline(7, 24, 10, ku[0])
    # Left nozzle: Chilled water push-paddle & stream; Center: Ice chute; Right: Ambient water tap
    c.rect(10, 11, 12, 13, bl[4])
    c.vline(11, 14, 15, bl[5])
    c.rect(15, 11, 17, 13, st[5])
    c.rect(20, 11, 22, 13, wh[5])
    # Filled clear water cup sitting under left chilled nozzle
    c.rect(10, 15, 12, 18, gl[5])
    c.vline(10, 15, 18, wh[6])

    # Slatted Stainless Drip-Tray Grate (x=6..25, y=18..20)
    c.rect(6, 18, 25, 20, st[5])
    for gx in range(7, 25, 2):
        c.px(gx, 19, ku[1])

    # Lower Chiller Louvered Service Door (x=6..25, y=22..27)
    c.frame(6, 22, 25, 27, st[2])
    for ly in (23, 25):
        c.hline(9, 22, ly, st[2])
        c.hline(9, 22, ly + 1, st[5])
    c.rect(4, 28, 27, 28, ku[2])

    c.outline_silhouette(st[0], 2, 0, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)

    # Glowing cyan "COLD / ICE" status LEDs drawn AFTER outline
    c.px(11, 9, gl[6])
    c.px(16, 9, wh[6])
    c.px(21, 9, R["green"][5])
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-caf-mnu (3x2 = 48x32, Class B, hang=True)
# Backlit wall-mounted cafeteria menu board displaying daily lunch sets and prices.
# ---------------------------------------------------------------------------
def make_caf_mnu() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    og = R["orange"]
    rd = R["red"]
    gr = R["green"]
    yl = R["yellow"]
    fl = R["foliage"]
    fw = R["floorwood"]

    # hang=True: Wall-mounted backlit menu lightbox, ZERO floor cast shadow!
    # Top wall-mount hanger brackets
    c.rect(9, 3, 11, 5, st[3])
    c.rect(36, 3, 38, 5, st[3])

    # Angled Dark-Aluminum Lightbox Casing with 2px 3/4 Top Bevel (x=2..45, y=5..26)
    c.rect(2, 5, 45, 6, ku[4])
    c.hline(2, 45, 5, st[5])
    c.rect(2, 7, 45, 26, ku[1])
    c.frame(2, 7, 45, 26, ku[3])

    # Three Illuminated Daily Set Menu Panels:
    panels = [
        (4, 16, og[4], og[3]),   # Set A: Curry Katsu
        (18, 29, rd[4], rd[3]),  # Set B: Spicy Ramen
        (31, 43, gr[4], fl[4]),  # Set C: Salad & Grill
    ]
    for idx, (px0, px1, hcol, fcol) in enumerate(panels):
        c.rect(px0, 8, px1, 24, cr[6])
        # Colored header banner
        c.rect(px0, 8, px1, 10, hcol)
        # Food bowl photograph thumbnail inside white card (y=12..18)
        mx = (px0 + px1) // 2
        c.ellipse(mx, 15.0, 4.2, 2.6, ku[2])
        c.ellipse(mx, 14.8, 3.4, 2.0, fcol)
        if idx == 0:
            c.rect(mx - 2, 14, mx, 15, wh[6])  # rice half
            c.px(mx + 1, 14, fw[4])            # cutlet
        elif idx == 1:
            c.hline(mx - 2, mx + 1, 14, yl[4])  # noodles
            c.px(mx + 1, 15, wh[6])             # boiled egg
        else:
            c.px(mx - 1, 14, rd[4])             # cherry tomato
            c.px(mx + 1, 15, yl[4])             # corn
        # Text description & price rows (y=20..23)
        c.hline(px0 + 1, px1 - 4, 20, ku[3])
        c.hline(px0 + 1, px1 - 5, 22, ku[4])

    c.outline_silhouette(ku[0], 0, 1, 47, 28)

    # Crisp glowing backlit headers, warm price tags & LED light-strip highlights drawn AFTER outline
    for px0, px1, _hcol, _fcol in panels:
        c.hline(px0 + 1, px0 + 4, 9, wh[6])
        c.hline(px1 - 3, px1 - 1, 22, og[4])
        c.hline(px0 + 1, px1 - 1, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-caf-sld (3x2 = 48x32, Class B)
# Chilled glass-hooded cafeteria salad and side-dish bar stocked with fresh greens, kimchi, and fruit bowls.
# ---------------------------------------------------------------------------
def make_caf_sld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    fl = R["foliage"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Birch-Slatted Chilled Base Cabinet (x=4..43, y=17..28)
    c.rect(4, 17, 43, 27, cd[3])
    for sx in range(6, 42, 3):
        c.vline(sx, 18, 26, cd[4])
        c.vline(sx + 1, 18, 26, cd[5])
    # Recessed refrigeration compressor grille & digital temp display on bottom-right
    c.rect(32, 22, 41, 26, ku[1])
    c.rect(4, 27, 43, 28, ku[2])

    # Wide 3/4 Crushed-Ice Chilled Well & Tray Rails (x=3..44, y=9..16)
    c.rect(3, 9, 44, 16, st[5])
    c.rect(5, 10, 42, 15, gl[6])  # sparkling crushed ice bed
    for ix in range(6, 42, 3):
        c.px(ix, 10 + (ix % 2), wh[6])

    # Eight Colorful Chilled Salad, Kimchi & Fruit Bowls in 2x4 Grid:
    bowls = [
        (8, 11, fl[4], fl[6]),    # crispy lettuce greens
        (16, 11, fl[3], rd[4]),   # garden salad + tomatoes
        (24, 11, rd[3], rd[4]),   # cubed radish kimchi
        (32, 11, yl[4], yl[5]),   # sweet corn / pineapple
        (39, 11, wh[5], wh[6]),   # yogurt dressing
        (11, 14, rd[2], rd[4]),   # napa kimchi
        (20, 14, og[4], og[5]),   # mandarin orange segments
        (29, 14, pk[3], pk[5]),   # berry fruit mix
        (37, 14, fl[5], yl[4]),   # broccoli & pasta salad
    ]
    for bx, by, c_fill, c_hi in bowls:
        c.ellipse(bx, by, 2.8, 1.5, wh[5])
        c.ellipse(bx, by, 2.0, 1.0, c_fill)
        c.px(bx - 1, by, c_hi)

    # Double-Sloped Clear Glass Canopy Hood Overhead (x=4..43, y=3..9)
    c.rect(5, 3, 42, 4, st[5])
    c.hline(5, 42, 3, st[6])
    c.poly([(5, 4), (42, 4), (44, 7), (3, 7)], gl[4])
    c.hline(4, 43, 5, gl[5])
    for gx in (10, 24, 37):
        c.line(gx, 7, gx + 2, 5, gl[6])
    # Corner chrome canopy posts
    for px_p in (5, 42):
        c.vline(px_p, 4, 10, st[5])

    c.outline_silhouette(wd[0], 1, 1, 46, 30)
    c.shadow_under(5, 44, 29, 30, sh)

    # Under-canopy cool white LED strip & cyan chiller temperature readout drawn AFTER outline
    for lx in range(8, 40, 4):
        c.px(lx, 5, wh[6])
    c.hline(34, 36, 24, gl[6])
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-caf-chr (1x2 = 16x32, Class A)
# Neat stack of four colorful molded plastic and steel cafeteria chairs.
# ---------------------------------------------------------------------------
def make_caf_chr() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    st = R["steel"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    bl = R["blue"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Stacked Chrome Sled Chair Legs (x=3..12, y=18..29)
    for lx in (3, 12):
        c.vline(lx, 18, 29, st[5] if lx == 3 else st[4])
        c.vline(lx + (1 if lx == 3 else -1), 19, 28, st[3])
        c.px(lx, 29, ku[2])
    # Rear sled legs slightly recessed
    c.vline(5, 19, 26, st[2])
    c.vline(10, 19, 26, st[2])

    # Four Nested Pastel Molded Polypropylene Shells (bottom to top: sky-blue, coral-pink, mint-teal, sunny-yellow)
    shells = [
        (17, bl[3], bl[5]),  # chair 1 (lowest in stack)
        (15, pk[3], pk[5]),  # chair 2
        (13, tl[3], tl[5]),  # chair 3
        (11, yl[3], yl[5]),  # chair 4 (top of stack)
    ]
    # Nested backrests (x=4..11, rising from y=3..13)
    for idx, (sy, c_mid, c_hi) in enumerate(shells):
        by_top = 10 - idx * 2  # 10, 8, 6, 4
        c.rect(4, by_top, 11, by_top + 4, c_mid)
        c.hline(5, 10, by_top, c_hi)
        # Hand-hold slot in top backrest
        if idx == 3:
            c.hline(7, 8, by_top + 1, yl[1])

    # Nested 3/4 Contoured Seat Shells (x=3..12)
    for idx, (sy, c_mid, c_hi) in enumerate(shells):
        if idx < 3:
            # Visible stacked front/side lip of lower chairs
            c.rect(3, sy + 2, 12, sy + 3, c_mid)
            c.hline(4, 11, sy + 2, c_hi)
        else:
            # Full 3/4 top seat plane of topmost yellow chair (y=10..14)
            c.rect(3, 10, 12, 14, yl[4])
            c.hline(4, 11, 14, yl[5])
            c.hline(4, 11, 10, yl[2])

    c.outline_silhouette(st[0], 1, 2, 14, 30)
    c.shadow_under(3, 13, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-caf-cnd (2x2 = 32x32, Class B)
# Small wooden cafeteria condiment caddy station holding sauce bottles, napkins, and chopsticks.
# ---------------------------------------------------------------------------
def make_caf_cnd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    dw = R["darkwood"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # Birch-Wood Stand Lower Body with Open Supply Cubby (x=4..27, y=15..29)
    c.rect(4, 15, 27, 28, cd[3])
    c.vline(4, 15, 28, cd[5])
    c.vline(27, 15, 28, cd[2])
    # Open lower storage shelf holding spare white napkin packs & stacked bowls (x=6..25, y=18..25)
    c.rect(6, 18, 25, 25, wd[1])
    c.rect(7, 20, 14, 25, wh[5])
    c.hline(7, 14, 20, wh[6])
    c.hline(8, 13, 22, tl[4])  # wet-wipe pack label
    c.rect(17, 21, 23, 25, cr[5])
    c.hline(17, 23, 21, cr[6])
    c.hline(6, 25, 26, cd[5])
    c.rect(5, 28, 7, 29, cd[3])
    c.rect(24, 28, 26, 29, cd[2])

    # 3/4 Recessed Wooden Caddy Top Tray (x=4..27, y=9..15 -> 7px top plane with gallery lip)
    c.rect(4, 9, 27, 15, cd[4])
    c.rect(5, 10, 26, 13, cd[2])
    c.hline(4, 27, 9, cd[6])
    c.hline(4, 27, 14, cd[5])

    # Condiments & Utensils arranged on Top Tray:
    # 1) Red ketchup squeeze bottle (x=6..8, y=5..12)
    c.rect(6, 7, 8, 12, rd[3])
    c.vline(6, 7, 12, rd[4])
    c.px(7, 5, rd[5])
    c.px(7, 6, wh[6])

    # 2) Yellow mustard squeeze bottle (x=10..12, y=5..12)
    c.rect(10, 7, 12, 12, yl[4])
    c.vline(10, 7, 12, yl[5])
    c.px(11, 5, yl[5])
    c.px(11, 6, wh[6])

    # 3) Soy sauce / salt shaker pair (x=13..15, y=7..12)
    c.rect(13, 8, 14, 12, dw[2])
    c.hline(13, 14, 7, rd[4])
    c.rect(15, 9, 16, 12, wh[6])
    c.px(15, 8, st[5])

    # 4) Chrome tabletop napkin dispenser (x=17..21, y=7..12)
    c.rect(17, 7, 21, 12, st[5])
    c.rect(18, 8, 20, 11, wh[6])

    # 5) Wooden cup bristling with bamboo chopsticks (x=22..25, y=4..12)
    c.rect(22, 8, 25, 12, wd[4])
    c.vline(22, 8, 12, cd[4])
    for cx_s in (22, 23, 24, 25):
        c.vline(cx_s, 4 + (cx_s % 2), 7, cr[5] if cx_s % 2 == 0 else cd[6])

    c.outline_silhouette(wd[0], 2, 2, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-caf-srv", 5, 2, "Class C", make_caf_srv),
    ("mc-w02-caf-tbl", 4, 2, "Class B", make_caf_tbl),
    ("mc-w02-caf-ksk", 1, 3, "Class A", make_caf_ksk),
    ("mc-w02-caf-trp", 2, 2, "Class B", make_caf_trp),
    ("mc-w02-caf-ret", 3, 2, "Class B", make_caf_ret),
    ("mc-w02-caf-wtr", 2, 2, "Class B", make_caf_wtr),
    ("mc-w02-caf-mnu", 3, 2, "Class B (hang)", make_caf_mnu),
    ("mc-w02-caf-sld", 3, 2, "Class B", make_caf_sld),
    ("mc-w02-caf-chr", 1, 2, "Class A", make_caf_chr),
    ("mc-w02-caf-cnd", 2, 2, "Class B", make_caf_cnd),
]


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 368, 404
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b03 Student Cafeteria & Serving Line (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc02_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
