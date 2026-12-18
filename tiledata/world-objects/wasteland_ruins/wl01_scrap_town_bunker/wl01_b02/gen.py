#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b02.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b02
Title: 황무지 살롱·고철 주점·정수 교역소 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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
# 1. wl-w01-bar-cnt — 64x32px (4x2, Class B)
# 드럼통 주점 바 카운터 — Welded oil-drum and plank bar counter with chipped mugs and bottles.
# ---------------------------------------------------------------------------
def make_bar_cnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    til = R["tile"]
    mid = R["midori"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    grn = R["green"]
    gls = R["glass"]
    yel = R["yellow"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(31.5, 29.0, 29.0, 2.3, ink[0])

    # --- Three Welded 55-Gallon Oil Drum Pedestals + Corrugated Backing (y=16..28) ---
    # Corrugated iron kick-backing between the drums (x=10..53, y=17..27)
    c.rect(10, 17, 53, 27, kur[0])
    for gx in range(11, 53):
        c.vline(gx, 18, 26, stl[2] if (gx % 3 == 0) else kur[2])

    # Three cylindrical oil drums: Left (rusted red), Center (faded blue), Right (olive/rust)
    drum_specs = [
        (5, 17, [red[1], red[2], red[3], red[4], cha[3]]),
        (26, 38, [til[1], til[2], til[3], til[4], cha[3]]),
        (46, 58, [mid[1], mid[2], mid[3], mid[4], cha[4]]),
    ]
    for dx0, dx1, dcols in drum_specs:
        c.rect(dx0, 17, dx1, 28, kur[0])
        w_in = dx1 - dx0 - 1
        for x in range(dx0 + 1, dx1):
            rel = (x - (dx0 + 1)) / max(1, w_in - 1)
            if rel < 0.22:
                col = dcols[2]
            elif rel < 0.45:
                col = dcols[3]
            elif rel < 0.75:
                col = dcols[1]
            else:
                col = dcols[0]
            c.vline(x, 18, 27, col)
        # Raised horizontal drum rolling hoops (y=20 & y=24) + rust patches
        c.hline(dx0 + 1, dx1 - 1, 20, ibu[4])
        c.hline(dx0 + 1, dx1 - 1, 21, kur[1])
        c.hline(dx0 + 1, dx1 - 1, 24, dcols[4])
        c.hline(dx0 + 1, dx1 - 1, 25, kur[1])
        c.rect(dx0 + 2, 22, dx0 + 4, 23, dcols[4])

    # Welded brass/iron saloon foot-rail pipe across front bottom (x=4..59, y=27..28)
    c.hline(4, 59, 27, cha[5])
    c.hline(4, 59, 28, kur[0])
    for bx in (8, 32, 55):
        c.px(bx, 27, cha[7])

    # --- Thick Patched Scrap-Plank 3/4 Bar Countertop (x=2..61, y=8..17) ---
    c.rect(2, 8, 61, 17, dwd[0])
    # 3/4 Horizontal Plank Top Surface (y=9..14, x=3..60)
    c.rect(3, 9, 60, 14, wod[4])
    c.hline(3, 60, 9, ced[5])   # back-top rim catchlight
    c.vline(3, 9, 14, ced[5])
    c.hline(4, 59, 11, wod[2])  # plank joint seam
    c.hline(4, 59, 13, wod[2])  # plank joint seam
    # Riveted galvanized metal repair patch across right plank (x=37..44, y=9..14)
    c.rect(37, 9, 43, 14, stl[3])
    c.hline(37, 43, 9, ibu[6])
    c.px(38, 10, kur[1])
    c.px(42, 13, kur[1])
    # Crisp 3/4 Front Plank Lip & Bolted Angle-Iron Trim (y=15..17)
    c.hline(3, 60, 15, flw[4])
    c.hline(3, 60, 16, wod[2])
    for rx in range(5, 60, 7):
        c.px(rx, 15, ibu[5])

    # --- Saloon Props on the 3/4 Countertop ---
    # 1) Twin Salvaged Pipe Draft Beer / Moonshine Taps in Center (x=28..35, y=3..12)
    c.rect(28, 9, 35, 12, kur[0])
    c.rect(29, 10, 34, 11, cha[5])  # brass tap base box
    for tx, hcol in ((30, red[3]), (33, cha[7])):
        c.vline(tx, 6, 9, ibu[6])
        c.vline(tx, 3, 5, hcol)     # tall tap pull handles
        c.px(tx - 1, 7, cha[5])     # brass spout

    # 2) Trio of Liquor Bottles on Left (green bottle, tall amber whiskey, squat blue jug: x=8..19)
    # Green glass bottle (x=8..11, y=4..11)
    c.rect(8, 6, 11, 11, kur[0])
    c.rect(9, 7, 10, 10, grn[3])
    c.px(9, 7, grn[5])
    c.rect(9, 4, 10, 6, grn[4])
    c.px(9, 4, cha[6])  # cork
    # Tall amber bottle (x=13..16, y=3..12)
    c.rect(13, 6, 16, 12, kur[0])
    c.rect(14, 7, 15, 11, cha[5])
    c.px(14, 8, yel[5])  # paper label
    c.rect(14, 3, 15, 5, cha[6])

    # 3) Chipped Frothy Tin Mugs (x=21..25, y=7..12 & x=45..49, y=8..13)
    for mx, my in ((21, 7), (45, 8)):
        c.rect(mx, my, mx + 3, my + 4, kur[0])
        c.rect(mx + 1, my + 1, mx + 2, my + 3, ibu[4])
        c.hline(mx + 1, mx + 2, my, wht[6])  # frothy foam head
        c.px(mx + 4, my + 2, ibu[5])         # mug ear handle

    # 4) Right End: Tip Jar of Red Bottle Caps & Folded Bar Rag (x=51..58)
    c.rect(51, 6, 55, 11, kur[0])
    c.rect(52, 7, 54, 10, gls[4])
    c.px(52, 9, red[3])
    c.px(53, 10, cha[6])
    c.px(53, 8, gls[6])
    c.hline(52, 54, 6, ibu[5])
    # Bar rag draped over front-right lip (x=55..59, y=12..16)
    c.rect(55, 12, 58, 16, yel[3])
    c.vline(55, 12, 15, yel[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-bar-wtr — 32x48px (2x3, Class A)
# 정수 물탱크 배급기 — Pressurized steel purified-water tank with hand tap and pressure gauge.
# ---------------------------------------------------------------------------
def make_bar_wtr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    wod = R["wood"]
    flw = R["floorwood"]

    # Ground contact shadow
    c.ellipse(15.5, 44.2, 12.5, 2.6, ink[0])

    # --- Welded 4-Leg Angle-Iron Stand & Wooden Drip Platform (y=32..45, x=5..26) ---
    # Recessed back legs (x=8..9, x=22..23)
    c.vline(8, 33, 41, kur[1])
    c.vline(23, 33, 41, kur[1])
    # Wooden slatted drip grate under tap (x=7..24, y=41..43)
    c.rect(7, 41, 24, 43, kur[0])
    c.hline(8, 23, 41, flw[3])
    c.hline(8, 23, 42, wod[2])
    # Front steel angle-iron legs (x=5..7, x=24..26, y=32..45)
    for lx in (5, 24):
        c.rect(lx, 32, lx + 2, 45, kur[0])
        c.vline(lx + 1, 33, 44, stl[4] if lx < 16 else cha[3])

    # Galvanized catch bucket under water tap (x=13..19, y=38..44)
    c.rect(13, 38, 19, 44, kur[0])
    c.rect(14, 39, 18, 43, ibu[4])
    c.hline(14, 18, 39, gls[5])  # clean water surface inside bucket!
    c.vline(14, 40, 43, ibu[6])

    # --- Bulky Cylindrical Pressurized Purified-Water Tank (x=5..26, y=6..34) ---
    # Top brass relief valve & feed pipe on 3/4 dome (y=2..7)
    c.rect(14, 3, 17, 7, kur[0])
    c.vline(15, 3, 6, cha[6])
    c.px(16, 4, red[3])  # red relief valve knob
    c.hline(10, 14, 4, ibu[5])
    c.vline(10, 4, 8, ibu[4])

    # Tank Cylindrical Body (x=6..25, y=9..33)
    for y in range(9, 34):
        c.px(6, y, kur[0])
        c.px(25, y, kur[0])
        for x in range(7, 25):
            rel = (x - 7) / 17.0
            if rel < 0.18:
                col = ibu[5]
            elif rel < 0.38:
                col = ibu[6]
            elif rel < 0.65:
                col = stl[4]
            elif rel < 0.85:
                col = stl[2]
            else:
                col = stl[1]
            c.px(x, y, col)
    c.hline(7, 24, 34, kur[0])

    # 3/4 Elliptical Domed Tank Top Cap (cx=15.5, cy=9.0, rx=9.5, ry=3.2) — clear 3/4 top!
    c.ellipse(15.5, 9.0, 9.6, 3.3, kur[0])
    c.ellipse(15.5, 9.0, 8.6, 2.4, ibu[5])
    c.ellipse(14.5, 8.6, 6.2, 1.5, ibu[7])
    # Bolted inspection hatch plate on 3/4 dome
    c.rect(13, 7, 18, 9, stl[3])
    c.hline(14, 17, 7, ibu[6])

    # Riveted Horizontal Steel Hoop Straps + Localized Rust Drips (y=13 & y=27)
    for hy in (13, 27):
        c.hline(6, 25, hy, kur[0])
        c.hline(7, 24, hy + 1, stl[3])
        for rx in (8, 12, 16, 20, 23):
            c.px(rx, hy + 1, ibu[6] if rx < 18 else cha[4])
    # Rust patches near lower seam
    c.rect(21, 29, 24, 32, cha[3])
    c.px(22, 28, cha[4])
    c.rect(7, 30, 9, 32, cha[3])

    # Blue Purified-Water Band & Water-Drop Emblem Across Mid-Tank (y=18..24)
    c.rect(7, 19, 24, 23, blu[3])
    c.hline(7, 17, 19, blu[4])
    c.vline(23, 19, 23, blu[1])
    c.vline(24, 19, 23, blu[1])
    # Crisp cyan/white water-drop emblem in center (x=14..17, y=19..23)
    c.px(15, 19, wht[6])
    c.hline(14, 16, 20, gls[6])
    c.rect(14, 21, 17, 22, gls[5])
    c.px(14, 21, wht[6])

    # Vertical Glass Sight-Level Tube on Left Side (x=8..10, y=15..26)
    c.rect(8, 15, 10, 26, kur[0])
    c.vline(9, 16, 18, gls[2])  # air headspace
    c.vline(9, 19, 25, gls[5])  # glowing clean cyan water column!
    c.px(9, 19, wht[6])         # meniscus highlight

    # Round White Analog Pressure Gauge on Upper-Right (x=18..23, y=14..19)
    c.rect(18, 14, 23, 19, kur[0])
    c.rect(19, 15, 22, 18, wht[6])
    c.px(20, 17, kur[2])
    c.px(21, 16, red[3])  # red pressure needle

    # Front Brass Spigot & Red Hand-Wheel Tap Valve (x=14..18, y=29..37)
    c.rect(14, 29, 18, 31, red[3])  # red hand wheel
    c.hline(15, 17, 29, red[4])
    c.rect(15, 31, 17, 35, cha[5])  # brass tap stem & spout
    c.px(16, 36, gls[6])            # clean water droplet!

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-bar-bth — 48x32px (3x2, Class B)
# 찢어진 가죽 살롱 부스 — Patched diner booth seat with bolted steel table and empty glasses.
# ---------------------------------------------------------------------------
def make_bar_bth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    mpl = R["maple"]
    red = R["red"]
    kin = R["kinari"]
    yel = R["yellow"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow spanning left bench, center table pedestal, right bench
    c.ellipse(23.5, 28.8, 22.0, 2.4, ink[0])

    # --- Helper for Facing 3/4 Patched Burgundy-Leather Diner Booth Benches ---
    # Left bench faces right (x=2..15, y=5..28); Right bench faces left (x=32..45, y=5..28)
    # 1) Left Booth Bench (x=2..15, y=5..28)
    c.rect(2, 5, 15, 28, kur[0])
    # 3/4 Top Roll of Backrest (x=3..7, y=6..8) + Inner Quilted Backrest (x=7..9, y=7..17)
    c.rect(3, 6, 8, 8, mpl[4])
    c.hline(3, 7, 6, red[4])  # top-left leather catchlight
    c.rect(3, 9, 6, 27, mpl[2])  # outer side panel of booth
    c.vline(3, 9, 27, mpl[3])
    c.rect(7, 8, 9, 17, mpl[3])  # inner backrest cushion
    c.hline(7, 9, 12, mpl[1])    # upholstery pleat
    # 3/4 Seat Cushion Top Plane (x=7..14, y=17..20)
    c.rect(7, 17, 14, 20, mpl[4])
    c.hline(8, 14, 17, red[4])
    # Silver Duct-Tape X-Patch & Exposed Yellow Foam Tear on Left Seat/Back!
    c.line(8, 10, 10, 12, kin[4])
    c.px(11, 18, yel[4])  # exposed yellow foam
    c.hline(10, 13, 19, kin[4])  # duct tape strip over tear
    # Steel kickplate base under seat (x=7..14, y=21..27)
    c.rect(7, 21, 14, 27, stl[1])
    c.hline(7, 14, 21, ibu[5])

    # 2) Right Booth Bench (x=32..45, y=5..28)
    c.rect(32, 5, 45, 28, kur[0])
    # 3/4 Top Roll of Backrest (x=39..44, y=6..8)
    c.rect(39, 6, 44, 8, mpl[4])
    c.hline(39, 43, 6, red[4])
    # Inner Quilted Backrest Facing Left (x=37..39, y=8..17)
    c.rect(37, 8, 39, 17, mpl[3])
    c.hline(37, 39, 11, mpl[1])
    c.hline(37, 39, 14, mpl[1])
    # Duct-tape repair patch on right backrest
    c.rect(37, 9, 39, 10, kin[4])
    c.px(38, 10, yel[4])
    # Outer right side panel of booth (x=40..44, y=9..27)
    c.rect(40, 9, 44, 27, mpl[1])
    c.vline(40, 9, 27, mpl[2])
    # 3/4 Seat Cushion Top Plane (x=33..39, y=17..20)
    c.rect(33, 17, 39, 20, mpl[3])
    c.hline(33, 38, 17, mpl[4])
    # Steel kickplate base (x=33..39, y=21..27)
    c.rect(33, 21, 39, 27, stl[1])
    c.hline(33, 39, 21, ibu[4])

    # --- Center Bolted Steel Diner Table & Chrome Trim (x=14..33, y=10..29) ---
    # Heavy bolted floor flange & central steel pedestal post (x=20..27, y=19..28)
    c.rect(19, 26, 28, 28, kur[0])
    c.hline(20, 27, 27, stl[3])
    c.rect(22, 19, 25, 26, kur[0])
    c.vline(23, 19, 26, ibu[5])
    c.vline(24, 19, 26, stl[2])

    # 3/4 Rectangular Diner Tabletop (x=14..33, y=10..19)
    c.rect(14, 10, 33, 19, kur[0])
    c.rect(15, 11, 32, 17, stl[4])  # scratched brushed-metal/formica top plane
    c.hline(15, 32, 11, ibu[6])
    c.vline(15, 11, 17, ibu[6])
    # Rust spot & corner bolts on tabletop
    c.rect(27, 15, 30, 16, cha[3])
    for bx, by in ((16, 12), (31, 12), (16, 16), (31, 16)):
        c.px(bx, by, kur[2])
    # Ribbed Chrome Front Edge Molding (y=18)
    c.hline(15, 32, 18, ibu[7])
    for cx_r in range(16, 32, 3):
        c.px(cx_r, 18, stl[3])

    # --- Empty Glasses, Tipped Bottle & Tin Ashtray on Table ---
    # Standing empty glass tumbler (x=17..19, y=8..13)
    c.rect(17, 8, 19, 13, kur[1])
    c.vline(18, 9, 12, gls[5])
    c.px(18, 8, wht[6])
    # Second glass with amber dregs (x=28..30, y=9..14)
    c.rect(28, 9, 30, 14, kur[1])
    c.px(29, 10, gls[6])
    c.px(29, 11, gls[4])
    c.px(29, 12, cha[6])
    # Small tin ashtray / coaster in center (x=22..25, y=13..15)
    c.rect(22, 13, 25, 15, kur[1])
    c.hline(23, 24, 14, cha[4])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-bar-sgn — 48x48px (3x3, Class A)
# 깜빡이는 고철 네온 간판 — Crooked corrugated-metal bar sign frame with glowing amber neon tubing.
# ---------------------------------------------------------------------------
def make_bar_sgn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(23.5, 44.0, 18.5, 2.8, ink[0])

    # --- Weighted Steel H-Beam Floor Skid & Transformer Box (y=31..45) ---
    # Left & Right 3/4 Skid Feet (x=7..15, x=32..40, y=39..44)
    for fx in (7, 32):
        c.rect(fx, 39, fx + 8, 44, kur[0])
        c.rect(fx + 1, 40, fx + 7, 41, stl[4])  # 3/4 top flange
        c.hline(fx + 1, fx + 7, 42, cha[3])
        c.hline(fx + 1, fx + 7, 43, stl[1])
    # Horizontal cross-tie pipe + bolted high-voltage neon transformer box (x=15..32)
    c.rect(14, 40, 33, 42, kur[0])
    c.hline(15, 32, 40, stl[3])
    c.rect(19, 34, 28, 41, kur[0])
    c.rect(20, 35, 27, 36, stl[4])  # 3/4 top of transformer box
    c.rect(20, 37, 27, 40, cha[3])
    c.px(22, 38, yel[5])  # high-voltage spark icon
    c.px(25, 38, aka[6])

    # Twin Rusted Steel Pipe Uprights + Snaking Power Cable (y=27..41)
    for px0 in (10, 35):
        c.rect(px0, 27, px0 + 3, 41, kur[0])
        c.vline(px0 + 1, 28, 40, ibu[5])
        c.vline(px0 + 2, 28, 40, cha[3])
    c.line(23, 34, 13, 29, red[2])  # red HV lead wire

    # --- Crooked Corrugated-Metal Signboard Cabinet (x=3..44, y=3..31) ---
    # Slight crooked tilt: left side sits 2px higher than right side!
    # 1) 3/4 Top Overhanging Rain Hood / Box Roof Plane (x=3..44, y=3..10)
    for x in range(4, 44):
        tilt = (x - 4) // 14  # 0 on left, 1 mid, 2 right -> crooked scrap charm!
        yt = 3 + tilt
        yb = 8 + tilt
        c.px(x, yt, kur[0])
        c.vline(x, yt + 1, yb - 1, ibu[5] if (x % 3 == 0) else stl[3])
        c.px(x, yt + 1, ibu[7] if (x % 3 == 0) else ibu[5])
        c.px(x, yb, cha[4] if (x % 5 < 2) else ibu[6])  # front hood lip
        c.px(x, yb + 1, kur[0])
    c.vline(3, 4, 9, kur[0])
    c.vline(44, 6, 11, kur[0])

    # 2) Corrugated Sign Backing Box (x=5..42, y=9..30)
    for x in range(5, 43):
        tilt = (x - 4) // 14
        y0 = 9 + tilt
        y1 = 28 + tilt
        c.px(x, y1 + 1, kur[0])
        if x in (5, 42):
            c.vline(x, y0, y1, kur[0])
        elif x in (6, 41):
            c.vline(x, y0, y1, cha[3] if x == 41 else stl[4])
        else:
            rib = x % 3
            # Warm dark metal background illuminated in center by amber neon halo!
            for y in range(y0, y1 + 1):
                in_halo = (9 <= x <= 38) and (y0 + 2 <= y <= y1 - 2)
                if in_halo:
                    col = cha[2] if rib == 0 else (cha[1] if rib == 1 else kur[1])
                else:
                    col = stl[2] if rib == 0 else kur[1]
                c.px(x, y, col)
            c.px(x, y1, cha[4] if (x % 4 == 0) else stl[3])  # bottom angle-iron frame

    # --- Glowing Amber & Red-Orange Neon Tubing Mounted on Stand-offs! ---
    # Left Icon: Neon Cocktail / Beer Mug with Foam (x=8..15, y=13..23)
    c.frame(9, 15, 14, 22, aka[5])
    c.vline(9, 16, 21, cha[7])
    c.hline(10, 13, 22, cha[7])
    c.rect(14, 17, 15, 20, aka[6])  # neon mug handle
    # Glowing white-cyan/amber neon froth wave on top of mug
    c.hline(9, 14, 14, aka[7])
    c.px(10, 13, gls[6])
    c.px(12, 13, gls[6])

    # Right Neon Letters: "B A R" in bright amber-gold (`cha[7]`, `aka[7]`) with red neon border arrow!
    # Letter 'B' (x=18..22, y=14..22)
    c.vline(18, 14, 22, aka[7])
    c.hline(18, 21, 14, cha[7])
    c.hline(18, 21, 18, cha[7])
    c.hline(18, 21, 22, aka[6])
    c.vline(22, 15, 17, cha[7])
    c.vline(22, 19, 21, aka[6])

    # Letter 'A' (x=25..29, y=15..23)
    c.vline(25, 16, 23, cha[7])
    c.vline(29, 16, 23, aka[7])
    c.hline(26, 28, 15, aka[7])
    c.hline(26, 28, 19, cha[7])

    # Letter 'R' — slightly flickering dimmer lower leg for gritty wasteland realism! (x=32..36, y=16..24)
    c.vline(32, 16, 24, aka[7])
    c.hline(32, 35, 16, cha[7])
    c.vline(36, 17, 19, cha[6])
    c.hline(32, 35, 20, aka[6])
    c.line(34, 21, 36, 24, cha[4])  # flickering dim tube tail + tiny blue-white spark!
    c.px(37, 24, gls[6])

    # Glowing Red Neon Underline Arrow pointing left toward saloon door (y=25..26, x=17..38)
    c.hline(18, 37, 25, red[4])
    c.hline(19, 36, 26, red[3])
    c.px(17, 25, red[5])
    c.px(18, 24, red[4])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-bar-shf — 48x48px (3x3, Class A)
# 병 진열 선반대 — Makeshift pipe-and-plank shelf lined with dusty glass bottles and tins.
# ---------------------------------------------------------------------------
def make_bar_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    grn = R["green"]
    tel = R["teal"]
    gls = R["glass"]
    yel = R["yellow"]
    kin = R["kinari"]

    # Ground contact shadow
    c.ellipse(23.5, 44.5, 20.5, 2.5, ink[0])

    # --- Recessed Rear Iron Pipe Uprights & Diagonal Wire X-Brace (3/4 depth) ---
    for rpx in (9, 38):
        c.vline(rpx, 4, 42, kur[0])
        c.vline(rpx + 1, 4, 42, stl[2])
    c.line(10, 9, 38, 39, kur[1])
    c.line(38, 9, 10, 39, kur[1])

    # Helper to draw each 3/4 scrap-wood plank shelf + stock items BEFORE front pipe posts
    def draw_plank_shelf(y_top: int) -> None:
        # 5px deep 3/4 plank top + 2px front edge (x=5..42)
        c.rect(5, y_top, 42, y_top + 5, dwd[0])
        c.rect(6, y_top + 1, 41, y_top + 3, wod[3])
        c.hline(6, 41, y_top + 1, flw[4])
        c.hline(6, 41, y_top + 4, ced[4])     # front plank lip highlight
        c.hline(6, 41, y_top + 5, dwd[0])

    # 4 Shelf Tiers (bottom to top so bottles overlap back planks naturally!)
    # --- Tier 4 (Bottom Shelf: y=38..43) ---
    draw_plank_shelf(38)
    # Padlocked steel strongbox (x=10..19, y=33..40), stoneware jug (x=22..27), stacked ration cans (x=30..37)
    c.rect(10, 33, 19, 40, kur[0])
    c.rect(11, 34, 18, 35, stl[4])  # 3/4 lid
    c.rect(11, 36, 18, 39, stl[2])
    c.rect(14, 36, 15, 38, cha[6])  # brass padlock
    # Clay moonshine jug (x=22..27, y=31..40)
    c.rect(22, 33, 27, 40, dwd[0])
    c.rect(23, 34, 26, 39, cha[4])
    c.vline(23, 34, 38, cha[6])
    c.rect(24, 31, 25, 33, cha[5])
    # Stacked red/tin cans (x=30..37, y=33..40)
    for tx, ty, tcol in ((30, 35, red[3]), (34, 35, tel[3]), (32, 32, cha[5])):
        c.rect(tx, ty, tx + 3, ty + 4, kur[0])
        c.hline(tx + 1, tx + 2, ty + 1, ibu[6])
        c.rect(tx + 1, ty + 2, tx + 2, ty + 3, tcol)

    # --- Tier 3 (Lower-Mid Shelf: y=27..32) ---
    draw_plank_shelf(27)
    # Row of colorful dusty liquor bottles (y=20..29)
    bottles_t3 = [
        (10, 21, grn[3], grn[5]),
        (15, 20, cha[4], cha[6]),
        (20, 22, gls[4], gls[6]),
        (25, 20, red[2], red[4]),
        (30, 21, tel[3], tel[5]),
        (34, 22, cha[5], cha[7]),
    ]
    for bx, by, bbody, bhl in bottles_t3:
        c.rect(bx, by + 2, bx + 3, 29, kur[0])
        c.rect(bx + 1, by + 3, bx + 2, 28, bbody)
        c.px(bx + 1, by + 4, bhl)
        c.px(bx + 1, by + 6, yel[4])  # dusty paper label
        c.rect(bx + 1, by, bx + 2, by + 2, bhl)

    # --- Tier 2 (Upper-Mid Shelf: y=16..21) ---
    draw_plank_shelf(16)
    # Squat whiskey decanters, tins, and tall emerald/amber bottles (y=9..18)
    bottles_t2 = [
        (10, 10, cha[5], cha[7]),
        (16, 9, grn[2], grn[4]),
        (21, 11, gls[3], gls[6]),
        (33, 9, cha[4], cha[6]),
    ]
    for bx, by, bbody, bhl in bottles_t2:
        c.rect(bx, by + 2, bx + 3, 18, kur[0])
        c.rect(bx + 1, by + 3, bx + 2, 17, bbody)
        c.px(bx + 1, by + 4, bhl)
        c.px(bx + 2, by + 5, kin[4])
        c.rect(bx + 1, by, bx + 2, by + 2, bhl)
    # Canned Pork & Beans tins in middle of Tier 2 (x=26..32, y=13..18)
    for cx0 in (26, 29):
        c.rect(cx0, 13, cx0 + 2, 18, kur[0])
        c.px(cx0 + 1, 14, ibu[6])
        c.px(cx0 + 1, 15, red[3])
        c.px(cx0 + 1, 16, kin[4])

    # --- Tier 1 (Top Cap Shelf: y=6..11) — unmistakable 3/4 Top Plank + Rooftop Crate & Jug! ---
    draw_plank_shelf(6)
    # Small wooden supply box & glass demijohn sitting on top shelf (y=1..8)
    c.rect(11, 2, 22, 8, dwd[0])
    c.rect(12, 3, 21, 4, flw[4])  # 3/4 top of box
    c.rect(12, 5, 21, 7, wod[3])
    c.hline(14, 19, 6, yel[4])
    # Glass water/booze carboy on top-right (x=28..34, y=1..8)
    c.rect(28, 3, 34, 8, kur[0])
    c.rect(29, 4, 33, 7, gls[4])
    c.vline(29, 4, 6, gls[6])
    c.rect(30, 1, 32, 3, cha[5])

    # --- Foreground Welded Iron-Pipe Vertical Posts & Pipe Flange Clamps (x=5..7 & x=40..42) ---
    for fpx in (5, 40):
        c.rect(fpx, 4, fpx + 2, 45, kur[0])
        c.vline(fpx + 1, 5, 44, ibu[5] if fpx < 24 else cha[4])
        # Pipe T-joint couplings at every shelf level + floor flange
        for jy in (6, 16, 27, 38, 44):
            c.rect(fpx - 1, jy, fpx + 3, jy + 1, kur[0])
            c.hline(fpx, fpx + 2, jy, ibu[6] if fpx < 24 else cha[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-bar-juk — 32x48px (2x3, Class A)
# 개조 주크박스 — Battered retro jukebox patched with duct tape and warm amber glow.
# ---------------------------------------------------------------------------
def make_bar_juk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    dwd = R["darkwood"]
    wod = R["wood"]
    gls = R["glass"]
    kin = R["kinari"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 13.0, 2.5, ink[0])

    # --- Cathedral-Arch Retro Jukebox Cabinet (x=4..27, y=2..45) ---
    # 1) 3/4 Arched Wooden & Chrome Dome Roof Plane (y=2..11, x=5..26)
    for y in range(2, 12):
        shrink = 0
        if y == 2:
            shrink = 6
        elif y == 3:
            shrink = 4
        elif y == 4:
            shrink = 2
        elif y == 5:
            shrink = 1
        xl = 4 + shrink
        xr = 27 - shrink
        c.hline(xl, xr, y, dwd[0])
        if xr - xl >= 2:
            # Upper rows show 3/4 receding walnut/mahogany hood top!
            if y <= 6:
                c.hline(xl + 1, xr - 1, y, cha[4] if y <= 4 else wod[3])
            else:
                c.hline(xl + 1, xr - 1, y, cha[6])
    # Chrome center crest ornament on 3/4 arch top (x=14..17, y=3..8)
    c.rect(14, 3, 17, 7, ibu[6])
    c.vline(15, 3, 7, ibu[7])
    c.px(15, 5, red[4])

    # Main Lower Body Outline (x=4..27, y=10..44)
    c.rect(4, 10, 27, 44, dwd[0])

    # 2) Glowing Amber-Orange Bubble-Tube Side Pilasters (x=5..7 & x=24..26, y=8..39)
    for px0 in (5, 24):
        for py in range(8, 40):
            if py % 6 == 0:
                col = ibu[6]  # chrome band ring around neon tube
            elif py < 18:
                col = cha[7] if px0 == 5 else aka[6]
            elif py < 30:
                col = aka[6] if px0 == 5 else red[4]
            else:
                col = red[3] if (px0 == 24 and py > 34) else cha[5]
            c.hline(px0, px0 + 1, py, col)
            if py % 6 != 0:
                c.px(px0, py, aka[7] if py < 24 else cha[6])

    # 3) Upper Record-Carousel Display Window (x=8..23, y=9..21)
    c.rect(8, 9, 23, 21, kur[0])
    c.rect(9, 10, 22, 20, cha[2])  # warm illuminated amber interior
    c.hline(10, 21, 10, cha[7])    # internal overhead warm tube light
    # Song-title strip cards on upper back wall (x=10..21, y=11..13)
    for sx in (10, 14, 18):
        c.rect(sx, 11, sx + 2, 13, yel[5])
        c.px(sx + 1, 12, red[3])
    # Spinning black 45-RPM vinyl record on turntable platter + chrome tonearm (y=15..19)
    c.ellipse(15.0, 17.5, 4.2, 2.0, kur[0])
    c.px(15, 17, red[4])  # red record center label
    c.line(20, 15, 16, 17, ibu[6])  # chrome tonearm
    # Glass window highlight + diagonal Silver Duct-Tape Patch over cracked corner!
    c.line(10, 11, 12, 13, gls[6])
    c.line(17, 13, 22, 18, kin[4])  # duct tape strip!
    c.line(18, 13, 22, 17, kin[5])

    # 4) Chrome Song-Selector Button Bar & Coin Slot (x=7..24, y=22..26)
    c.rect(7, 22, 24, 26, kur[0])
    c.hline(8, 23, 22, ibu[7])  # crisp 3/4 control shelf lip!
    c.rect(8, 23, 23, 25, stl[3])
    for bx in range(9, 21, 2):
        c.px(bx, 24, red[4] if bx % 4 == 1 else yel[5])
    c.px(22, 24, cha[6])  # bottle-cap / coin slot

    # 5) Illuminated Lower Speaker Grille & Battered Kickplate (x=8..23, y=27..43)
    c.rect(8, 27, 23, 40, kur[0])
    # Warm glowing diamond lattice grille cloth
    for gy in range(28, 40):
        for gx in range(9, 23):
            is_bar = ((gx + gy) % 3 == 0) or ((gx - gy) % 3 == 0)
            if is_bar:
                c.px(gx, gy, ibu[5] if gx < 18 else stl[3])
            else:
                dist = abs(gx - 15.5) + abs(gy - 33.5)
                c.px(gx, gy, aka[6] if dist < 5 else (cha[4] if dist < 9 else kur[1]))
    # Horizontal duct-tape patch holding dented lower corner together (x=5..12, y=36..37)
    c.rect(5, 36, 12, 37, kin[4])
    c.hline(6, 11, 36, kin[5])

    # Bolted steel kickplate base & corner feet (x=4..27, y=41..44)
    c.rect(5, 41, 26, 43, stl[2])
    c.hline(5, 26, 41, ibu[5])
    c.rect(18, 42, 24, 43, cha[3])  # rust scuff

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-bar-pkr — 48x32px (3x2, Class B)
# 포커 탄약통 테이블 — Crate table with scattered playing cards, bottle caps, and tin cups.
# ---------------------------------------------------------------------------
def make_bar_pkr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    mid = R["midori"]
    grn = R["green"]
    yel = R["yellow"]
    wht = R["white"]
    kin = R["kinari"]

    # Ground contact shadow
    c.ellipse(23.5, 28.8, 19.5, 2.4, ink[0])

    # --- Heavy Stenciled Ordnance Crate Pedestal Base (x=11..36, y=19..29) ---
    c.rect(11, 19, 36, 28, dwd[0])
    c.rect(12, 20, 35, 27, wod[3])
    c.hline(12, 35, 23, dwd[2])  # horizontal crate slat seam
    # Vertical corner battens & diagonal wooden brace
    c.rect(12, 20, 14, 27, flw[3])
    c.rect(33, 20, 35, 27, wod[2])
    c.line(15, 26, 32, 21, flw[3])
    # Olive ammo box tucked beside crate left side for wasteland grit (x=6..12, y=22..28)
    c.rect(6, 22, 11, 28, kur[0])
    c.rect(7, 23, 10, 24, mid[4])
    c.rect(7, 25, 10, 27, mid[2])
    c.px(8, 26, yel[4])

    # --- Octagonal / Rounded Scrap-Plank & Faded Green-Canvas 3/4 Poker Tabletop (x=5..42, y=6..20) ---
    # 2px front plank thickness lip (y=18..20)
    c.ellipse(23.5, 14.2, 18.5, 6.4, dwd[0])
    c.ellipse(23.5, 13.8, 17.5, 5.5, wod[2])
    # Upper 3/4 Tabletop Wood Rim (cx=23.5, cy=12.6, rx=18.0, ry=6.0)
    c.ellipse(23.5, 12.6, 18.2, 6.2, dwd[0])
    c.ellipse(23.5, 12.6, 17.2, 5.3, flw[3])
    c.hline(13, 34, 7, ced[5])  # top-back wood catchlight
    c.hline(12, 35, 18, ced[4]) # front wooden rim highlight

    # Tacked-on Faded Olive-Green Baize / Canvas Playing Cloth (cx=23.5, cy=12.6, rx=14.2, ry=4.1)
    c.ellipse(23.5, 12.6, 14.2, 4.1, mid[2])
    c.ellipse(23.0, 12.3, 12.5, 3.3, mid[3])
    # Brass tacks pinning the torn canvas + a duct-tape patch on lower-left felt
    for tx, ty in ((11, 12), (17, 9), (30, 9), (36, 12), (17, 16), (30, 16)):
        c.px(tx, ty, cha[6])
    c.hline(14, 17, 15, kin[4])  # duct tape repair on baize

    # --- Poker Props Scattered on 3/4 Tabletop ---
    # 1) Central Pot of Red & Brass Bottle-Cap Chips! (x=21..26, y=11..14)
    for cx_p, cy_p, pcol in (
        (22, 12, red[4]), (23, 12, cha[7]), (24, 12, red[3]),
        (21, 13, cha[6]), (23, 13, red[4]), (25, 13, cha[7]),
    ):
        c.px(cx_p, cy_p, pcol)

    # 2) Dealt Hands of White Playing Cards Around Table Perimeter
    # Left player hand (2 cards: x=12..16, y=11..13)
    c.rect(12, 11, 14, 13, wht[6])
    c.px(13, 12, red[3])  # heart/diamond pip
    c.rect(15, 12, 17, 14, wht[5])
    c.px(16, 13, kur[1])  # spade/club pip
    # Top-center community flop cards (3 cards: x=19..27, y=9..10)
    for fcx, pip in ((19, red[3]), (22, kur[1]), (25, red[4])):
        c.rect(fcx, 9, fcx + 1, 10, wht[6])
        c.px(fcx + 1, 10, pip)
    # Front-right player hand + blue draw deck (x=28..34, y=12..15)
    c.rect(28, 13, 30, 15, wht[6])
    c.px(29, 14, red[3])
    c.rect(31, 11, 33, 13, R["blue"][3])  # face-down card deck

    # 3) Dented Tin Whiskey Cup (left rim: x=8..11, y=9..13) & Bottle-Stub Candle (right rim: x=35..38, y=6..13)
    c.rect(8, 9, 11, 13, kur[0])
    c.rect(9, 10, 10, 12, ibu[5])
    c.px(9, 10, cha[5])  # whiskey inside cup
    # Stubby wax candle melted onto bottle neck on right edge (x=35..38, y=5..13)
    c.rect(35, 9, 38, 13, kur[0])
    c.rect(36, 10, 37, 12, grn[3])
    c.vline(36, 7, 9, wht[5])
    c.px(36, 5, aka[7])  # bright warm candle flame!
    c.px(36, 6, aka[5])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-bar-stl — 48x48px (3x3, Class A)
# 구리 밀주 증류기 — Salvaged copper-coil moonshine still over a rusted firebox barrel.
# ---------------------------------------------------------------------------
def make_bar_stl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    wht = R["white"]

    # Ground contact shadow under firebox, jug, and condenser crate
    c.ellipse(24.0, 44.2, 21.0, 2.8, ink[0])

    # --- 1) Left: Rusted Perforated Firebox Barrel Base (x=5..22, y=28..44) ---
    for y in range(28, 44):
        c.px(5, y, kur[0])
        c.px(22, y, kur[0])
        for x in range(6, 22):
            rel = (x - 6) / 15.0
            col = cha[3] if rel < 0.35 else (stl[2] if rel < 0.7 else kur[1])
            c.px(x, y, col)
    c.hline(6, 21, 44, kur[0])
    c.hline(6, 21, 33, stl[3])  # barrel hoop
    # Glowing coal firebox cutout door & draft holes (x=9..18, y=35..42)
    c.rect(9, 35, 18, 42, kur[0])
    c.rect(10, 36, 17, 41, red[2])
    c.rect(11, 37, 16, 40, aka[5])
    c.hline(12, 15, 38, aka[7])  # white-hot embers inside firebox!
    c.px(13, 39, cha[7])
    for hx in (7, 20):
        c.px(hx, 37, aka[6])     # glowing side air holes

    # --- 2) Left-Upper: Riveted Hammered Copper Boiler Pot & Onion Dome (x=5..22, y=6..29) ---
    # Cylindrical copper pot sitting on firebox (y=15..28)
    for y in range(15, 29):
        c.px(5, y, dwd[0])
        c.px(22, y, dwd[0])
        for x in range(6, 22):
            rel = (x - 6) / 15.0
            if rel < 0.18:
                col = cha[5]
            elif rel < 0.40:
                col = cha[6]
            elif rel < 0.68:
                col = cha[4]
            else:
                col = cha[2]
            c.px(x, y, col)
    # Specular hammered copper highlight & verdigris patina around rivet seam (y=21)
    c.vline(9, 17, 25, cha[7])
    c.hline(6, 21, 21, cha[3])
    for rx in range(7, 21, 3):
        c.px(rx, 21, cha[7])
        if rx in (13, 19):
            c.px(rx, 22, tel[3])  # green-teal copper oxidation!
    c.hline(6, 21, 28, dwd[0])

    # 3/4 Elliptical Domed Copper Boiler Shoulder & Onion Cap (y=8..16)
    c.ellipse(13.5, 15.0, 8.6, 2.8, dwd[0])
    c.ellipse(13.5, 15.0, 7.6, 2.0, cha[5])
    c.ellipse(12.8, 14.6, 5.2, 1.3, cha[7])
    # Tapered copper vapor onion neck (x=10..17, y=8..14)
    c.rect(10, 9, 17, 14, dwd[0])
    c.rect(11, 10, 16, 14, cha[5])
    c.vline(12, 10, 14, cha[7])
    # Tiny round temperature gauge on boiler shoulder (x=17..20, y=11..14)
    c.rect(17, 11, 20, 14, kur[0])
    c.rect(18, 12, 19, 13, wht[6])
    c.px(19, 12, red[3])

    # --- 3) Overhead Copper Swan-Neck Lyne-Arm Pipe Crossing to Condenser (x=12..36, y=4..16) ---
    c.rect(12, 5, 15, 9, dwd[0])
    c.vline(13, 6, 9, cha[7])
    c.vline(14, 6, 9, cha[5])
    # Arching horizontal-sloped copper pipe (x=13..35, y=4..11)
    for x in range(13, 36):
        py = 5 + (x - 13) // 6
        c.px(x, py - 1, dwd[0])
        c.px(x, py, cha[7] if x < 26 else cha[6])
        c.px(x, py + 1, cha[4])
        c.px(x, py + 2, dwd[0])
    # Pipe plunge elbow entering condenser water bath (x=34..36, y=9..17)
    c.rect(34, 9, 36, 17, dwd[0])
    c.vline(35, 9, 17, cha[6])

    # --- 4) Right: Wooden Stand + Galvanized Water-Cooled Condenser Drum (x=28..43, y=14..44) ---
    # Wooden crate stand at bottom-right (x=28..43, y=34..44)
    c.rect(28, 34, 43, 44, dwd[0])
    c.rect(29, 35, 42, 37, flw[3])  # 3/4 crate top lip
    c.rect(29, 38, 42, 43, wod[3])
    c.hline(29, 42, 40, dwd[2])

    # Galvanized steel cooling drum (x=29..42, y=15..35)
    for y in range(16, 35):
        c.px(29, y, kur[0])
        c.px(42, y, kur[0])
        for x in range(30, 42):
            rel = (x - 30) / 11.0
            col = ibu[5] if rel < 0.3 else (stl[3] if rel < 0.7 else stl[1])
            c.px(x, y, col)
    c.hline(30, 41, 23, ibu[6])  # drum rib
    c.hline(30, 41, 29, cha[4])  # rusty drum rib
    c.hline(30, 41, 35, kur[0])

    # 3/4 Open Water-Filled Top of Condenser Drum Showing Submerged Copper Worm Coil! (y=14..18)
    c.ellipse(35.5, 16.0, 6.6, 2.5, kur[0])
    c.ellipse(35.5, 16.0, 5.6, 1.7, gls[4])
    c.hline(32, 38, 16, cha[6])  # visible top loop of submerged copper coil!
    c.px(33, 15, gls[6])

    # --- 5) Center-Bottom: Copper Distillate Spout & Clear Glass Moonshine Jug (x=22..28, y=31..44) ---
    # Copper worm tail exiting lower-left of condenser drum (x=25..29, y=31..33)
    c.hline(25, 29, 31, dwd[0])
    c.hline(25, 29, 32, cha[6])
    c.hline(25, 29, 33, dwd[0])
    c.px(25, 34, wht[6])  # dripping pure moonshine drop!
    c.px(25, 36, gls[6])
    # Clear glass 1-gallon moonshine jug on ground (x=22..28, y=37..44)
    c.rect(22, 38, 28, 44, kur[0])
    c.rect(23, 39, 27, 43, gls[4])
    c.hline(23, 27, 41, gls[6])  # clear spirit liquid line
    c.vline(23, 39, 43, wht[6])
    c.rect(24, 36, 26, 38, gls[5])  # jug neck
    c.px(27, 38, gls[5])            # glass finger loop handle

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-bar-stl2 — 32x32px (2x2, Class C)
# 철제 바 스툴 세트 — Pair of mismatched bolted metal stools with cracked vinyl tops.
# ---------------------------------------------------------------------------
def make_bar_stl2() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    kin = R["kinari"]
    yel = R["yellow"]

    # Ground contact shadows under the two staggered stools
    c.ellipse(9.5, 25.0, 7.2, 2.2, ink[0])
    c.ellipse(22.0, 28.5, 7.5, 2.3, ink[0])

    # --- Stool 1 (Left-Back: Classic Diner Chrome & Cracked Red Vinyl Round Stool, x=2..16, y=4..25) ---
    # Splayed tubular steel legs + circular foot-ring (y=11..25)
    c.line(7, 11, 4, 24, kur[0])
    c.line(8, 11, 5, 24, ibu[5])
    c.line(12, 11, 15, 24, kur[0])
    c.line(11, 11, 14, 24, stl[3])
    c.vline(9, 12, 22, kur[1])   # recessed 3rd back leg
    c.vline(10, 12, 25, ibu[4])  # front center leg
    # Circular welded steel foot-ring (y=18..19, x=5..14)
    c.hline(5, 14, 18, ibu[6])
    c.hline(5, 14, 19, kur[0])

    # 3/4 Round Chrome-Banded Red Vinyl Cushion (cx=9.5, cy=8.0, rx=6.0, ry=3.3)
    # Chrome side band
    c.ellipse(9.5, 9.2, 6.0, 3.0, kur[0])
    c.ellipse(9.5, 9.0, 5.2, 2.3, ibu[6])
    # Red vinyl 3/4 top plane
    c.ellipse(9.5, 7.5, 5.8, 2.9, kur[0])
    c.ellipse(9.5, 7.5, 4.9, 2.1, red[3])
    c.ellipse(8.6, 7.0, 3.0, 1.2, red[4])
    # Cracked vinyl tear & silver duct-tape strip across right side of cushion
    c.hline(10, 13, 8, kin[4])
    c.px(11, 7, yel[4])

    # --- Stool 2 (Right-Front: Mismatched Square Patched-Leather & Rusted Rebar Stool, x=15..29, y=9..29) ---
    # Recessed back legs (x=18, x=25)
    c.vline(18, 16, 26, kur[1])
    c.vline(25, 16, 26, kur[1])
    # Horizontal bolted angle-iron cross braces (y=22..23)
    c.rect(16, 22, 27, 23, kur[0])
    c.hline(17, 26, 22, cha[4])
    # Front-left & Front-right rusted angle-iron legs (x=16..18, x=26..28, y=16..29)
    c.line(17, 16, 15, 28, kur[0])
    c.line(18, 16, 16, 28, stl[4])
    c.line(26, 16, 28, 28, kur[0])
    c.line(25, 16, 27, 28, cha[3])

    # Square Bolted Brown-Leather Cushion (x=15..28, y=9..16) — distinct 3/4 top + front bolted apron!
    c.rect(15, 9, 28, 16, kur[0])
    # 3/4 Leather Cushion Top Plane (x=16..27, y=10..13)
    c.rect(16, 10, 27, 13, cha[4])
    c.hline(16, 26, 10, cha[6])
    c.vline(16, 10, 13, cha[5])
    # Stitched cross-patch & exposed foam corner on brown leather seat
    c.rect(21, 11, 25, 12, mpl[3])
    c.px(26, 13, yel[4])
    # Bolted Steel Front Seat Frame Apron (y=14..15)
    c.hline(16, 27, 14, stl[3])
    c.hline(16, 27, 15, kur[1])
    for bx in (17, 21, 26):
        c.px(bx, 14, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-bar-mat — 48x32px (3x2, Class D, decal=True)
# 얼룩진 살롱 바닥 매트 — Faded dust-stained entry mat decal with spilled liquid stains.
# ---------------------------------------------------------------------------
def make_bar_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    rft = R["rooftile"]
    sol = R["soil"]
    yel = R["yellow"]
    dwd = R["darkwood"]

    # Flat ground-hugging doormat silhouette (x=4..43, y=5..26) with frayed fringe ends (no drop shadow!)
    c.rect(5, 5, 42, 26, kur[1])
    # Torn missing notch in top-right rubber border for gritty wear
    c.rect(34, 5, 36, 6, None)
    c.px(12, 26, None)

    # Frayed burlap/fiber fringe bristles on left (x=2..4) and right (x=43..45)
    for fy in range(6, 26):
        if fy % 2 == 0:
            c.hline(3, 4, fy, yel[2] if fy % 4 == 0 else sol[3])
            if fy % 6 == 0:
                c.px(2, fy, sol[2])
        if (fy + 1) % 2 == 0:
            c.hline(43, 44, fy, sol[3] if fy % 3 == 0 else yel[1])
            if fy % 5 == 0:
                c.px(45, fy, sol[2])

    # Cracked Dark Rubber Perimeter Ribbing (x=5..42, y=5..26)
    c.frame(5, 5, 42, 26, kur[2])
    c.hline(6, 33, 5, stl[2])  # subtle 1px flush top rim
    c.vline(5, 6, 25, stl[2])

    # Sun-Faded Dusty Maroon & Khaki Woven Coir Center (x=7..40, y=7..24)
    for y in range(7, 25):
        for x in range(7, 41):
            # Woven ribbed mat texture
            weave = (x + y * 2) % 5
            if weave == 0:
                col = rft[3]
            elif weave in (1, 2):
                col = sol[3]
            else:
                col = rft[2]
            # Dusty sand drift patches on upper-left & lower-left
            if (x - 11) ** 2 + (y - 11) ** 2 < 22:
                col = sol[4] if weave < 2 else yel[2]
            c.px(x, y, col)

    # Faded Inner Woven Geometric Saloon Border & Worn Center Motif (x=9..38, y=9..22)
    c.frame(9, 9, 38, 22, yel[2])
    # Faded pixel diamond / star motifs in center of mat (partially obscured by stains)
    for mx in (16, 24, 31):
        c.hline(mx - 1, mx + 1, 15, yel[3])
        c.vline(mx, 14, 16, yel[3])

    # Muddy Wasteland Boot-Print Tracks Walking Across Mat
    for bx, by in ((13, 18), (16, 17), (22, 13), (25, 12)):
        c.rect(bx, by, bx + 1, by + 1, sol[1])

    # Dark Sticky Spilled Whiskey / Oil Stain Bleeding Across Bottom-Right & Onto Floor!
    c.ellipse(32.5, 20.5, 6.8, 4.4, dwd[1])
    c.ellipse(33.0, 21.0, 5.0, 3.2, cha[1])
    c.ellipse(37.5, 25.5, 4.2, 2.4, dwd[1])  # puddle seeped past bottom-right mat edge
    c.ellipse(37.5, 25.5, 2.8, 1.5, cha[2])
    # Subtle wet amber sheen pixels inside liquid spill
    c.px(31, 19, cha[4])
    c.px(32, 19, cha[5])
    c.px(37, 25, cha[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-bar-cnt", 4, 2, "Class B", make_bar_cnt),
    ("wl-w01-bar-wtr", 2, 3, "Class A", make_bar_wtr),
    ("wl-w01-bar-bth", 3, 2, "Class B", make_bar_bth),
    ("wl-w01-bar-sgn", 3, 3, "Class A", make_bar_sgn),
    ("wl-w01-bar-shf", 3, 3, "Class A", make_bar_shf),
    ("wl-w01-bar-juk", 2, 3, "Class A", make_bar_juk),
    ("wl-w01-bar-pkr", 3, 2, "Class B", make_bar_pkr),
    ("wl-w01-bar-stl", 3, 3, "Class A", make_bar_stl),
    ("wl-w01-bar-stl2", 2, 2, "Class C", make_bar_stl2),
    ("wl-w01-bar-mat", 3, 2, "Class D (decal)", make_bar_mat),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b02 Wasteland Saloon, Scrap Bar & Water Post (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(65, 72, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 52, 255))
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
            fill=(36, 43, 52, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 174, 184, 255))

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
