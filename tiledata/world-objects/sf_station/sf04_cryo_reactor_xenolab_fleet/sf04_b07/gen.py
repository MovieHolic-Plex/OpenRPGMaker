#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b07.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b07
Title: 승무원 생활구·우주 식당·합성음식기·캡슐침대·라운지 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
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
PACK_DIR = BATCH_DIR.parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
CATALOG_PATH = PACK_DIR / "catalog.json"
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
                raise ValueError(f"Pure black forbidden in ramp: {name}")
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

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
# 1. sf-w04-hab-bdt (3x3 = 48x48, Class B)
# Sleek white-and-cobalt double-deck sci-fi crew sleeping pod bunks with glowing reading strips.
# ---------------------------------------------------------------------------
def make_hab_bdt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Main 3/4 Double-Deck Capsule Pod Module (x=3..44, y=3..43)
    c.chamfer_rect(3, 3, 44, 43, 2, cwh[3])

    # 7px deep 3/4 Porcelain-White Top Roof Plane (y=3..9)
    c.chamfer_rect(4, 3, 43, 9, 1, cwh[4])
    c.hline(5, 42, 3, cwh[3])
    # Cobalt accent stripes & air-exchange vents on roof plane
    c.rect(5, 4, 10, 8, blu[3])
    c.rect(37, 4, 42, 8, blu[2])
    c.rect(15, 5, 32, 7, stl[3])
    c.hline(4, 43, 9, whi[6])   # crisp front roof lip
    c.hline(4, 43, 10, stl[2])  # overhang seam

    # Left & Right Sculpted Porcelain Housing Pillars
    c.vline(3, 5, 41, whi[5])
    c.rect(37, 11, 44, 42, cwh[2])  # ladder & control column on right

    # Upper & Lower Capsule Sleeping Berths (x=6..35, upper y=11..23, lower y=27..39)
    for by0, by1, has_shutter in ((11, 23, True), (27, 39, False)):
        # Chamfered capsule alcove recess
        c.chamfer_rect(6, by0, 35, by1, 2, ink[0])
        c.rect(7, by0 + 1, 34, by1 - 4, nav[1])  # dark padded acoustic interior wall
        # 3/4 Cobalt mattress & crisp white crew pillow on left
        c.rect(7, by1 - 4, 34, by1 - 1, blu[3])
        c.hline(7, 34, by1 - 4, blu[4])
        c.rect(8, by1 - 5, 13, by1 - 3, whi[5])   # crew pillow
        c.hline(8, 13, by1 - 5, whi[6])
        c.rect(16, by1 - 4, 32, by1 - 2, blu[2])  # quilted blanket
        # Partial ribbed privacy shutter pulled partway on upper pod
        if has_shutter:
            c.rect(25, by0 + 1, 34, by1 - 1, ibu[4])
            for sy in range(by0 + 2, by1 - 1, 2):
                c.hline(25, 34, sy, stl[2])
            c.vline(25, by0 + 1, by1 - 1, whi[5])
        # Front porcelain capsule sill lip
        c.hline(7, 34, by1, whi[5])

    # Middle divider fascia between bunks (y=24..26)
    c.rect(4, 24, 36, 26, cwh[4])
    c.hline(5, 35, 25, blu[3])

    # Chrome Vertical Access Ladder mounted on right column (x=38..42, y=11..42)
    c.vline(38, 11, 42, ibu[6])
    c.vline(42, 11, 42, stl[4])
    for ry in range(14, 41, 4):
        c.hline(39, 41, ry, whi[5])
        c.hline(39, 41, ry + 1, kur[2])

    # Base plinth (y=41..43)
    c.rect(4, 41, 43, 43, stl[3])
    c.hline(5, 36, 41, ibu[5])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 45, 44, 46, asp[0])

    # --- Post-outline glowing reading strips & berth occupancy indicators ---
    c.hline(9, 23, 12, gls[6])
    c.hline(12, 19, 12, whi[6])
    c.hline(9, 31, 28, gls[6])
    c.hline(13, 25, 28, whi[6])
    # Berth status pips on left pillar
    c.px(4, 15, grn[5])
    c.px(4, 31, tel[5])
    # Base ambient cyan trim strip
    c.hline(8, 34, 42, gls[5])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-hab-rep (2x3 = 32x48, Class B)
# Illuminated brushed-steel sci-fi food replicator dispenser recess glowing blue beam over a meal tray.
# ---------------------------------------------------------------------------
def make_hab_rep() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    grn = R["green"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Brushed-Steel & Porcelain Galley Replicator Tower (x=4..27, y=3..43)
    c.chamfer_rect(4, 3, 27, 43, 2, ibu[4])
    # 6px deep 3/4 Top Hood Surface (y=3..8)
    c.chamfer_rect(5, 3, 26, 8, 1, cwh[4])
    c.hline(6, 25, 3, stl[4])
    c.rect(9, 5, 22, 7, stl[3])
    c.hline(5, 26, 8, whi[6])
    c.hline(5, 26, 9, kur[2])

    # Upper Menu Selection Panel Frame (x=6..25, y=10..15)
    c.rect(6, 10, 25, 15, kur[1])
    c.vline(4, 9, 42, cwh[5])
    c.vline(27, 9, 42, stl[3])

    # Deep Illuminated Matter-Synthesis Alcove (x=6..25, y=17..30)
    c.rect(6, 17, 25, 30, ink[0])
    c.rect(7, 18, 24, 28, gls[1])
    # Overhead synthesis emitter array nozzle (x=10..21, y=17..18)
    c.rect(10, 17, 21, 18, stl[4])
    # 3/4 Dispenser counter shelf (y=29..30) + meal tray with hot meal & coffee mug!
    c.hline(6, 25, 29, ibu[6])
    c.hline(6, 25, 30, stl[3])
    c.rect(9, 27, 22, 28, cwh[4])    # metallic meal tray
    c.rect(10, 26, 15, 27, whi[6])   # dinner plate
    c.hline(11, 14, 26, org[4])      # synthesized entrée
    c.px(13, 25, grn[4])             # garnish
    c.rect(18, 25, 20, 27, cwh[5])   # hot coffee mug

    # Lower Nutrient Cartridge Storage Cabinet (x=5..26, y=31..43)
    c.rect(5, 31, 26, 42, cwh[3])
    c.rect(7, 33, 24, 40, stl[3])
    c.vline(15, 33, 40, kur[2])      # twin cabinet door seam
    c.vline(14, 35, 37, whi[5])      # left handle
    c.vline(17, 35, 37, whi[5])      # right handle
    c.hline(5, 26, 43, kur[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 28, 44, 46, asp[0])

    # --- Post-outline glowing blue replicator synthesis beam & menu icons ---
    # Menu screen icons (coffee cup, meal bar, cyan readouts)
    c.rect(7, 11, 11, 14, blu[2])
    c.hline(8, 10, 12, gls[6])
    c.hline(13, 20, 11, tel[5])
    c.hline(13, 18, 13, gls[5])
    c.px(23, 12, grn[5])
    c.px(23, 14, org[5])

    # Shimmering Blue/Cyan Matter-Synthesis Beam Cone over meal tray!
    c.hline(11, 20, 18, whi[6])
    for by in range(19, 25):
        spread = (by - 18) // 2
        c.hline(13 - spread, 18 + spread, by, gls[5] if by % 2 == 0 else blu[4])
        c.vline(15, 19, 24, gls[6])
        c.vline(16, 19, 24, whi[6])
    # Sparkle synthesis motes around plate & mug
    c.px(11, 24, whi[6])
    c.px(19, 23, gls[6])
    c.px(15, 25, tel[5])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-hab-tbl (4x2 = 64x32, Class B)
# Rounded white-and-slate sci-fi mess hall dining table with bolted seats and glowing beverage mugs.
# ---------------------------------------------------------------------------
def make_hab_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # 1) Two Rear Bolted Cobalt Swivel Seats peeking behind table (x=14..23 and x=40..49, y=3..9)
    for sx0 in (14, 40):
        c.chamfer_rect(sx0, 3, sx0 + 9, 8, 2, blu[3])
        c.hline(sx0 + 2, sx0 + 7, 3, blu[4])
        c.hline(sx0 + 1, sx0 + 8, 6, whi[5])

    # Floor Tie-Down Spine Beam & Central Table Pedestal (x=14..49, y=18..26)
    c.rect(27, 18, 36, 26, kur[2])
    c.rect(29, 19, 34, 25, stl[3])
    c.hline(16, 47, 24, stl[3])  # bolted floor outrigger bar for seats

    # 2) Large Rounded 3/4 Porcelain-White & Slate Mess Tabletop (x=9..54, y=7..19)
    c.chamfer_rect(9, 7, 54, 19, 4, kur[2])
    # 10px visible 3/4 Top Dining Surface (y=7..16)
    c.chamfer_rect(10, 7, 53, 16, 3, cwh[4])
    c.hline(13, 50, 7, cwh[3])
    c.chamfer_rect(14, 9, 49, 14, 2, cwh[5])
    # Recessed slate utility channel along center of table (x=18..45, y=11..12)
    c.rect(18, 11, 45, 12, stl[3])

    # Meal Trays & Mugs placed on tabletop
    # Upper-left meal tray (x=16..24, y=8..10) + front-right meal tray (x=38..46, y=13..15)
    c.rect(16, 8, 23, 10, ibu[4])
    c.rect(17, 8, 20, 9, whi[6])
    c.px(18, 9, org[4])
    c.rect(38, 13, 45, 15, ibu[4])
    c.rect(40, 13, 43, 14, whi[6])
    # Two insulated sci-fi beverage mugs (x=26..28, y=8..10 and x=34..36, y=13..15)
    c.rect(26, 8, 28, 10, kur[2])
    c.rect(34, 13, 36, 15, kur[2])

    # Crisp 1px Rounded Front Tabletop Lip (y=17) & Under-Apron (y=18..19)
    c.hline(12, 51, 17, whi[6])
    c.hline(12, 51, 18, stl[3])

    # 3) Two Front Bolted Cobalt-and-White Crew Seats in 3/4 foreground (x=13..23 and x=40..50, y=19..28)
    for sx0 in (13, 40):
        # Bolted deck pedestal stem
        c.rect(sx0 + 3, 24, sx0 + 7, 28, stl[3])
        c.hline(sx0 + 2, sx0 + 8, 27, ibu[5])
        # 3/4 Cushioned Seat Pad (y=19..24)
        c.chamfer_rect(sx0, 19, sx0 + 10, 24, 2, blu[3])
        c.hline(sx0 + 2, sx0 + 8, 19, blu[4])
        c.hline(sx0 + 1, sx0 + 9, 23, whi[5])

    c.outline_silhouette(kur[0])
    c.shadow_under(10, 54, 28, 30, asp[0])

    # --- Post-outline glowing beverage mugs & recessed center table LED strip ---
    c.hline(20, 43, 11, gls[5])
    c.px(31, 11, whi[6])
    c.px(32, 11, whi[6])
    # Glowing cyan energy drink & warm amber synth-coffee inside the two mugs!
    c.hline(26, 27, 8, gls[6])
    c.px(27, 9, tel[5])
    c.hline(34, 35, 13, org[5])
    c.px(35, 14, gls[5])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-hab-sof (3x2 = 48x32, Class B)
# Sleek curved cobalt-and-silver futuristic observation lounge sofa with glowing base trim.
# ---------------------------------------------------------------------------
def make_hab_sof() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Curved Wrap-Around Brushed-Silver Outer Shell (x=3..44, y=5..27)
    c.chamfer_rect(3, 5, 44, 27, 4, ibu[4])
    # 5px 3/4 Top Backrest Roll in Brushed Silver & Cobalt (y=5..9)
    c.chamfer_rect(5, 5, 42, 9, 3, cwh[4])
    c.hline(8, 39, 5, ibu[5])
    c.hline(7, 40, 6, whi[5])

    # Curved Wrap-Around Side Armrests (left x=4..10, right x=37..43, y=8..23)
    c.chamfer_rect(4, 8, 10, 23, 2, cwh[4])
    c.vline(4, 10, 21, whi[6])
    c.chamfer_rect(37, 8, 43, 23, 2, cwh[3])

    # Plush 3-Section Cobalt-Blue Lounge Backrest Upholstery (x=9..38, y=8..15)
    c.rect(9, 8, 38, 15, nav[2])
    c.rect(10, 8, 37, 14, blu[3])
    c.hline(10, 37, 8, blu[4])
    # Quilted 3-cushion vertical seams
    c.vline(19, 8, 15, nav[1])
    c.vline(28, 8, 15, nav[1])

    # Deep 6px 3/4 Cobalt Seat Cushion Deck (x=9..38, y=15..21)
    c.rect(9, 15, 38, 20, blu[3])
    c.hline(10, 37, 16, blu[4])  # sunlit seat bolster top
    c.vline(19, 15, 20, nav[1])
    c.vline(28, 15, 20, nav[1])
    c.hline(9, 38, 21, blu[5])   # crisp front cushion piping

    # Sculpted Silver Lower Apron & Recessed Underglow Plinth (y=22..27)
    c.rect(5, 22, 42, 24, cwh[3])
    c.hline(6, 41, 24, whi[5])
    c.rect(6, 25, 41, 27, kur[1])

    c.outline_silhouette(kur[0])
    c.shadow_under(5, 44, 28, 30, asp[0])

    # --- Post-outline glowing cyan base underglow strip & armrest pips ---
    c.hline(8, 39, 26, gls[5])
    c.hline(13, 34, 26, gls[6])
    c.hline(20, 27, 26, whi[6])
    c.px(6, 15, tel[5])
    c.px(41, 15, tel[5])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-hab-vnd (2x3 = 32x48, Class B)
# Brightly lit cyberpunk-clean space-station ration and glowing energy-drink vending machine.
# ---------------------------------------------------------------------------
def make_hab_vnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    pnk = R["pink"]
    grn = R["green"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Tall 3/4 Porcelain-and-Cobalt Vending Machine Cabinet (x=4..27, y=3..43)
    c.chamfer_rect(4, 3, 27, 43, 1, cwh[3])
    # 6px deep 3/4 Top Roof Cap (y=3..8)
    c.rect(5, 3, 26, 8, cwh[4])
    c.hline(5, 26, 3, stl[4])
    c.rect(5, 4, 8, 7, blu[3])
    c.rect(23, 4, 26, 7, blu[2])
    c.hline(5, 26, 8, whi[6])

    # Top Header Marquee Box (x=5..26, y=9..12)
    c.rect(5, 9, 26, 12, blu[1])
    c.vline(4, 8, 42, whi[5])
    c.vline(27, 8, 42, stl[3])

    # Large Illuminated Showcase Window on left (x=6..20, y=14..32)
    c.rect(6, 14, 20, 32, ink[0])
    c.rect(7, 15, 19, 31, gls[1])
    # 3 metal display shelves inside glass
    for sy in (20, 25, 30):
        c.hline(7, 19, sy, ibu[5])

    # Right Payment & Selection Touch Strip (x=22..25, y=14..32)
    c.rect(22, 14, 25, 32, kur[1])

    # Lower Armored Dispensing Hopper Flap (x=6..20, y=35..40)
    c.rect(6, 35, 20, 40, kur[1])
    c.rect(7, 36, 19, 39, stl[2])
    c.hline(7, 19, 36, ibu[5])
    c.hline(5, 26, 42, stl[3])
    c.hline(5, 26, 43, kur[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 28, 44, 46, asp[0])

    # --- Post-outline glowing marquee, neon energy-drink cans & touch keypad ---
    # Illuminated top marquee logo strip
    c.hline(7, 24, 10, gls[6])
    c.hline(9, 16, 11, tel[5])
    c.hline(19, 23, 11, pnk[4])
    c.px(11, 10, whi[6])

    # Row 1 (y=16..19): Glowing cyan & emerald energy-drink cans
    for cx, col1, col2 in ((8, gls[6], tel[5]), (11, gls[6], tel[5]), (14, grn[5], grn[4]), (17, grn[5], grn[4])):
        c.rect(cx, 17, cx + 1, 19, col2)
        c.px(cx, 17, whi[6])
        c.px(cx + 1, 17, col1)

    # Row 2 (y=21..24): Neon pink/berry & amber electrolyte bottles
    for cx, col1 in ((8, pnk[4]), (11, pnk[5]), (14, org[4]), (17, org[5])):
        c.rect(cx, 22, cx + 1, 24, col1)
        c.px(cx, 21, whi[6])

    # Row 3 (y=26..29): Silver-and-blue space ration packs
    for cx in (8, 12, 16):
        c.rect(cx, 27, cx + 2, 29, cwh[5])
        c.hline(cx, cx + 2, 28, blu[4])

    # Payment NFC pad & selection buttons
    c.rect(23, 16, 24, 18, gls[6])
    c.px(23, 21, grn[5])
    c.px(24, 21, tel[5])
    c.px(23, 24, org[5])
    c.hline(23, 24, 28, pnk[4])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-hab-dsk (3x2 = 48x32, Class B)
# Compact metallic crew-quarters study desk with glowing transparent tablet and tiny starship model.
# ---------------------------------------------------------------------------
def make_hab_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # 1) 3/4 Study Desk Body: 8px Top Surface (y=8..15) + Front Edge (y=16) + Pedestal/Leg (y=17..27)
    # Left 2-drawer storage pedestal (x=4..16, y=17..27)
    c.rect(4, 17, 16, 27, cwh[3])
    c.vline(4, 17, 27, whi[5])
    c.rect(6, 18, 14, 21, stl[3])
    c.hline(9, 11, 19, whi[5])
    c.rect(6, 23, 14, 26, stl[3])
    c.hline(9, 11, 24, whi[5])
    # Rear modesty panel & right sleek A-frame leg (x=17..43, y=17..27)
    c.rect(17, 17, 37, 21, kur[2])
    c.rect(38, 17, 43, 27, stl[3])
    c.vline(38, 17, 27, ibu[5])

    # 8px deep 3/4 Brushed-Platinum & Porcelain Desk Worktop (x=3..44, y=8..16)
    c.chamfer_rect(3, 8, 44, 16, 1, cwh[4])
    c.hline(4, 43, 8, stl[4])
    c.vline(3, 9, 15, whi[5])
    c.rect(6, 10, 27, 14, stl[3])  # recessed dark desk blotter mat
    c.hline(4, 43, 16, whi[6])     # crisp 1px front desk bullnose

    # 2) Transparent Holo-Tablet on angled stand on left-center of desk (x=9..20, y=4..12)
    c.rect(12, 11, 17, 12, ibu[5])  # metallic dock base
    c.rect(9, 4, 20, 10, gls[2])    # glass tablet slab

    # Personal desk cup (x=23..25, y=10..12)
    c.rect(23, 10, 25, 12, cwh[5])
    c.px(24, 10, org[4])

    # 3) Miniature Starship Display Model on stand on right side of desk (x=30..41, y=4..13)
    c.hline(33, 38, 13, ibu[5])     # display stand base
    c.vline(35, 9, 12, stl[4])      # stand stem
    # Sleek delta-wing miniature starship angled upper-right!
    c.line(31, 8, 40, 5, whi[6])    # sleek white fuselage spine
    c.line(31, 9, 39, 6, cwh[4])
    c.line(33, 6, 38, 10, blu[3])   # cobalt swept wings
    c.px(32, 7, ibu[5])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 17, 28, 29, asp[0])
    c.shadow_under(38, 44, 28, 29, asp[0])

    # --- Post-outline glowing transparent holo-tablet UI & starship model nacelle pips ---
    c.frame(9, 4, 20, 10, gls[5])
    c.hline(10, 19, 4, whi[6])
    c.hline(11, 16, 6, gls[6])
    c.hline(11, 18, 8, tel[5])
    c.px(18, 6, org[5])
    # Tiny glowing cyan warp-nacelle pips on miniature starship model!
    c.px(31, 9, gls[6])
    c.px(33, 10, tel[5])
    # Desk under-lip ambient cyan strip
    c.hline(17, 37, 17, gls[5])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-hab-gym (3x2 = 48x32, Class B)
# Futuristic white-and-cyan zero-G resistance harness treadmill with glowing fitness HUD.
# ---------------------------------------------------------------------------
def make_hab_gym() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # 1) Low-Profile 3/4 Running Deck Base (x=4..44, y=17..27)
    c.chamfer_rect(4, 17, 44, 27, 2, cwh[4])
    c.hline(6, 42, 17, cwh[3])
    # Dark slatted 3/4 shock-absorbing treadmill belt (x=11..41, y=18..23)
    c.rect(11, 18, 41, 23, kur[1])
    for bx in range(13, 40, 3):
        c.vline(bx, 18, 23, kur[2])
    # Porcelain front side rail & crisp deck edge (y=24..27)
    c.hline(5, 43, 24, whi[6])
    c.rect(5, 25, 43, 27, stl[3])

    # 2) Front-Left Angled Fitness Console Stanchion & HUD Mast (x=5..16, y=4..21)
    # Rear upright strut (x=7..9, y=7..18) & front upright strut (x=6..9, y=10..24)
    c.rect(6, 8, 10, 23, cwh[4])
    c.vline(6, 8, 23, whi[5])
    # Angled 3/4 Fitness HUD Console Head (x=4..16, y=4..10)
    c.chamfer_rect(4, 4, 16, 10, 1, cwh[5])
    c.rect(6, 5, 14, 8, kur[1])
    c.hline(5, 15, 9, whi[6])

    # 3) Zero-G Waist Resistance Harness Ring & Bungee Tethers (x=19..33, y=10..23)
    # Left/rear & right/front bungee anchor arms rising from deck rails
    c.line(21, 18, 23, 12, stl[4])
    c.line(31, 18, 29, 12, stl[4])
    c.vline(21, 19, 24, ibu[5])
    c.vline(31, 19, 24, ibu[5])
    # Padded 3/4 elliptical zero-G waist harness ring floating over center of belt
    c.ellipse_ring(26.0, 12.5, 5.2, 2.2, blu[3], steps=48)
    c.hline(22, 30, 14, cwh[5])

    c.outline_silhouette(kur[0])
    c.shadow_under(5, 45, 28, 30, asp[0])

    # --- Post-outline glowing fitness HUD telemetry & cyan deck pace strip ---
    c.hline(7, 13, 6, gls[6])
    c.px(9, 6, whi[6])
    c.hline(7, 11, 7, grn[5])
    c.px(13, 7, org[5])
    # Glowing cyan zero-G tension nodes & deck side pace strip
    c.px(21, 19, gls[6])
    c.px(31, 19, gls[6])
    c.hline(10, 40, 26, tel[5])
    c.hline(18, 32, 26, gls[6])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-hab-plt (2x3 = 32x48, Class B)
# Sleek illuminated metallic sci-fi station planter cylinder growing a lush green oxygen-fern tree.
# ---------------------------------------------------------------------------
def make_hab_plt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    sol = R["soil"]
    wd = R["wood"]
    asp = R["asphalt"]

    # 1) Top 3/4 Cylindrical Brushed-Steel Grow-Light Canopy (x=6..25, y=3..9)
    c.chamfer_rect(6, 3, 25, 9, 2, ibu[4])
    c.hline(8, 23, 3, stl[3])
    c.rect(8, 4, 23, 7, cwh[4])
    c.hline(7, 24, 8, whi[6])

    # 2) Clear Cylindrical Glass Bio-Chamber (x=6..25, y=9..32)
    c.rect(7, 9, 24, 32, gls[1])
    c.vline(6, 9, 32, gls[4])    # left curved glass edge
    c.vline(25, 9, 32, gls[3])   # right curved glass edge
    c.vline(15, 9, 12, stl[3])   # rear slim support strut

    # Organic Multi-Lobed Oxygen-Fern Tree inside cylinder (NEVER a lollipop ball!)
    # Slender woody stem (x=15..16, y=24..31)
    c.rect(15, 24, 16, 31, wd[3])
    c.vline(15, 25, 31, wd[4])
    # Overlapping clustered emerald fern fronds across 5 tones
    clusters = [
        (15, 19, 5.2, 3.8, fol[2]),
        (11, 21, 3.5, 2.6, fol[2]),
        (20, 21, 3.5, 2.6, fol[1]),
        (13, 15, 3.8, 2.8, fol[3]),
        (18, 16, 3.6, 2.6, fol[2]),
        (15, 13, 3.2, 2.2, fol[4]),
        (11, 18, 2.6, 2.0, grn[3]),
        (19, 19, 2.6, 2.0, fol[3]),
        (14, 17, 3.0, 2.2, grn[4]),
    ]
    for cx, cy, rx, ry, col in clusters:
        c.ellipse(cx, cy, rx, ry, col)
    # Crisp sunlit fern frond tufts on upper-left lobes
    for fx, fy in ((13, 12), (14, 12), (11, 15), (12, 14), (10, 18), (15, 16), (17, 15)):
        c.px(fx, fy, grn[5])
    for fx, fy in ((18, 22), (20, 22), (14, 22)):
        c.px(fx, fy, fol[1])

    # Dark hydro-soil bed visible at base of glass (y=30..32)
    c.hline(8, 23, 31, sol[2])
    c.hline(9, 22, 30, sol[3])

    # 3) Lower 3/4 Cylindrical Porcelain-and-Steel Planter Base (x=5..26, y=32..43)
    c.chamfer_rect(5, 32, 26, 43, 2, cwh[3])
    c.hline(6, 25, 32, whi[6])   # crisp planter rim
    c.vline(6, 33, 41, whi[5])
    c.vline(25, 33, 41, stl[3])
    c.rect(9, 35, 22, 39, kur[1])  # O2 scrubber readout panel
    c.hline(6, 25, 42, stl[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(5, 27, 44, 46, asp[0])

    # --- Post-outline glowing overhead grow-lamp, glass reflection & O2 telemetry ---
    c.hline(9, 22, 9, whi[6])
    c.hline(10, 21, 10, gls[6])
    # Crisp diagonal glass cylinder specular highlight
    c.vline(8, 12, 27, gls[5])
    c.vline(8, 14, 19, whi[6])
    # O2 purity emerald & cyan bars on base
    c.hline(11, 17, 36, grn[5])
    c.hline(11, 20, 38, tel[5])
    c.px(19, 36, whi[6])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-hab-win (4x2 = 64x32, Class B, hang=true)
# Heavy riveted sci-fi observation viewport window framing deep space stars and glowing cyan nebula.
# ---------------------------------------------------------------------------
def make_hab_win() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    ink = R["ink"]

    # Heavy Riveted Octagonal Titanium Bulkhead Viewport Frame (x=2..61, y=2..28) — hang=true!
    c.chamfer_rect(2, 2, 61, 28, 4, stl[3])
    # 4px 3/4 Upper Frame Bevel & Bulkhead Rivets (y=2..5)
    c.chamfer_rect(3, 2, 60, 6, 3, ibu[5])
    c.hline(6, 57, 2, stl[4])
    c.hline(5, 58, 5, whi[5])
    for rx in range(8, 57, 8):
        c.px(rx, 3, whi[6])
        c.px(rx, 27, ibu[6])

    # Left & Right Outer Bezel Cheek Plates + Twin Structural Mullion Struts (x=18, x=45)
    c.vline(3, 6, 25, cwh[4])
    c.rect(6, 6, 57, 25, ink[0])  # deep space void inside armored frame
    # Angled reinforced steel mullions creating 3 panoramic observation bays
    c.rect(18, 6, 19, 25, stl[2])
    c.vline(18, 6, 25, ibu[4])
    c.rect(44, 6, 45, 25, stl[2])
    c.vline(44, 6, 25, ibu[4])

    # Lower 3/4 Viewport Sill Ledge (y=26..28)
    c.hline(5, 58, 26, whi[5])
    c.hline(5, 58, 27, stl[3])

    c.outline_silhouette(kur[0])
    # Subtle 1px bulkhead cast shadow directly beneath wall frame (no floor shadow!)
    c.hline(6, 57, 30, kur[1])

    # --- Post-outline glowing deep-space cyan nebula, distant planet & twinkling stars ---
    # Deep indigo cosmos gradient pockets
    c.ellipse(31.0, 15.0, 11.0, 6.0, nav[1])
    c.ellipse(12.0, 18.0, 5.0, 4.0, nav[1])
    c.ellipse(51.0, 13.0, 5.0, 4.0, nav[2])

    # Sweeping Glowing Cyan & Violet-Pink Nebula Ribbon across center & left panes!
    nebula_bands = [
        (10, 20, 13, 18, blu[2]),
        (21, 18, 27, 15, gls[3]),
        (25, 16, 34, 12, tel[3]),
        (32, 13, 41, 11, pnk[2]),
        (47, 12, 54, 15, blu[3]),
    ]
    for x0, y0, x1, y1, ncol in nebula_bands:
        c.line(x0, y0, x1, y1, ncol)
        c.line(x0, y0 + 1, x1, y1 + 1, ncol)
    # Bright cyan ionized nebula core filament in center viewport
    c.line(23, 18, 35, 12, gls[5])
    c.line(26, 16, 32, 13, tel[5])
    c.px(29, 15, gls[6])
    c.px(30, 14, whi[6])
    c.px(36, 12, pnk[4])

    # Distant Crescent Ice-Moon in right pane (cx=51, cy=17)
    c.ellipse(51.0, 17.0, 3.0, 3.0, blu[2])
    c.ellipse(50.3, 16.3, 2.2, 2.2, gls[5])
    c.px(49, 15, whi[6])

    # Crisp Twinkling Deep-Space Starfield across all 3 panes (skip mullions 18..19, 44..45)
    stars = [
        (8, 9, whi[6]), (14, 11, gls[6]), (11, 22, nav[5]), (15, 16, whi[6]),
        (22, 9, whi[6]), (27, 21, gls[6]), (33, 8, nav[5]), (39, 19, whi[6]),
        (41, 9, tel[5]), (24, 12, gls[5]), (36, 22, nav[4]),
        (48, 9, whi[6]), (55, 11, gls[6]), (53, 22, whi[6]), (47, 21, nav[5]),
    ]
    for sx, sy, scol in stars:
        c.px(sx, sy, scol)
    # 4-point starflare on brightest star at (22, 9)
    c.px(21, 9, gls[5])
    c.px(23, 9, gls[5])
    c.px(22, 8, gls[5])
    c.px(22, 10, gls[5])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-hab-rug (3x2 = 48x32, Class B, decal=true)
# Flat sleek slate-and-teal hexagonal-weave sci-fi crew lounge floor mat.
# ---------------------------------------------------------------------------
def make_hab_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    pav = R["pavement"]
    lan = R["lane"]
    til = R["tile"]
    tel = R["teal"]
    gls = R["glass"]

    # Flat Walkable Chamfered Lounge Mat (x=2..45, y=3..28) — NO vertical wall, NO drop shadow!
    c.chamfer_rect(2, 3, 45, 28, 4, tar[1])
    c.chamfer_rect(3, 4, 44, 27, 3, pav[2])   # sleek brushed border binding
    c.chamfer_rect(5, 6, 42, 25, 2, tar[2])   # calm woven interior field

    # Tessellated Hexagonal Honeycomb Weave Pattern inside (x=6..41, y=7..24)
    # Hex cells of width 6, height 4, staggered every row by 3px; calm low-contrast palette!
    hex_centers: list[tuple[int, int, bool]] = []
    for row_idx, cy in enumerate(range(9, 24, 4)):
        x_off = 9 if (row_idx % 2 == 0) else 12
        for cx in range(x_off, 40, 6):
            is_accent = ((cx + cy) % 5 == 0) or (21 <= cx <= 27 and 12 <= cy <= 19)
            hex_centers.append((cx, cy, is_accent))

    for cx, cy, is_accent in hex_centers:
        fill_col = til[2] if is_accent else tar[3]
        hi_col = tel[2] if is_accent else tar[4]
        c.hline(cx - 1, cx + 1, cy - 1, hi_col)
        c.hline(cx - 2, cx + 2, cy, fill_col)
        c.hline(cx - 1, cx + 1, cy + 1, fill_col)

    # Subtle corner stitch pips on mat binding
    for bx, by in ((6, 5), (41, 5), (6, 26), (41, 26)):
        c.px(bx, by, lan[2])

    c.outline_silhouette(tar[0])

    # Calm muted-teal weave highlights on center medallion hexes (walkable floor-safe contrast)
    c.hline(22, 25, 15, tel[3])
    c.hline(22, 25, 16, gls[3])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-hab-bdt", 3, 3, "Class B", make_hab_bdt),
    ("sf-w04-hab-rep", 2, 3, "Class B", make_hab_rep),
    ("sf-w04-hab-tbl", 4, 2, "Class B", make_hab_tbl),
    ("sf-w04-hab-sof", 3, 2, "Class B", make_hab_sof),
    ("sf-w04-hab-vnd", 2, 3, "Class B", make_hab_vnd),
    ("sf-w04-hab-dsk", 3, 2, "Class B", make_hab_dsk),
    ("sf-w04-hab-gym", 3, 2, "Class B", make_hab_gym),
    ("sf-w04-hab-plt", 2, 3, "Class B", make_hab_plt),
    ("sf-w04-hab-win", 4, 2, "Class B (hang)", make_hab_win),
    ("sf-w04-hab-rug", 3, 2, "Class B (decal)", make_hab_rug),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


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


def _boxes_overlap(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    max_h_px = max(ht * 16 for _, _, ht, _, _ in generated)
    stage_zone_h = max(216, max_h_px * 4 + 20)
    footer_h = max(68, max_h_px + 24)
    cell_w = 320
    cell_h = 16 + stage_zone_h + footer_h
    hdr_h = 36

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b07 Crew Quarters, Mess & Lounge (4x QA + 1x | hunter-gate.json)",
        fill=(233, 239, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 32, 42, 255),
            outline=(66, 76, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (35, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(51, 59, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(73, 82, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(73, 82, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 111, 123, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        if _boxes_overlap(box4, box1):
            raise ValueError(f"{item_id}: 4x box {box4} overlaps 1x inset {box1}")
        draw.rectangle(list(box1), fill=(35, 43, 54, 255), outline=(102, 111, 123, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 239, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}) pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}")

    verify_against_catalog("sf04_b07", generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
