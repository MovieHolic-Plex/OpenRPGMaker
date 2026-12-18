#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b04.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b04
Title: 폐쇄된 지하철·철도 차량기지 (10)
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
# 1. wl-w02-sub-car — 64x48px (4x3, Class A)
# 탈선한 지하철 전동차 선두 — Tilted rusted subway car nose with cracked windshield and graffiti.
# ---------------------------------------------------------------------------
def make_sub_car() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]
    pnk = R["pink"]
    tel = R["teal"]
    con = R["concrete"]

    # Ground contact shadow & broken ballast gravel under derailed bogie
    c.ellipse(31.5, 43.8, 29.5, 3.0, ink[0])
    c.rect(5, 42, 58, 45, kur[0])

    # Derailed Underframe Bogie Wheels & Rusted Coupler Knuckle at front-right (y=37..44)
    for wx in (11, 23):
        c.ellipse(wx, 41.5, 3.5, 3.2, kur[0])
        c.ellipse(wx, 41.5, 2.5, 2.2, stl[2])
        c.px(wx, 41, cha[4])
    # Front-right heavy coupler knuckle & air brake hoses (x=47..59, y=38..43)
    c.rect(47, 38, 59, 43, kur[0])
    c.rect(48, 39, 57, 42, cha[3])
    c.hline(49, 56, 39, stl[4])

    # --- 3/4 Derailed Subway Car Body (Side wall x=4..38 + Angled Front Cab Nose x=38..59) ---
    # Slight 1-2px forward-right cant/tilt by stepping roof & beltline down toward front nose!
    # 1) Corrugated Stainless Roof Plane (x=5..56, y=3..12)
    c.rect(5, 4, 55, 13, kur[0])
    for y in range(5, 12):
        col = ibu[7] if y in (5, 6) else (stl[5] if y < 9 else stl[4])
        c.hline(6, 54 - (y - 5) // 2, y, col)
    # Rooftop HVAC air-conditioner pod (x=10..26, y=2..7)
    c.rect(10, 2, 26, 7, kur[0])
    c.rect(11, 3, 25, 6, stl[4])
    c.hline(11, 25, 3, stl[6])
    for fx in (14, 18, 22):
        c.rect(fx - 1, 4, fx + 1, 5, kur[1])  # roof fan grilles
    c.rect(28, 5, 33, 7, cha[4])  # roof rust patch

    # 2) Left 3/4 Side Body Wall of Subway Car (x=4..38, y=12..40)
    c.rect(4, 12, 38, 40, kur[0])
    c.rect(5, 13, 37, 39, stl[4])
    # Corrugated horizontal stainless fluting ribs along lower & upper side body
    for cy in (14, 29, 31, 36, 38):
        c.hline(5, 37, cy, stl[5])
        c.hline(5, 37, cy + 1, stl[2])
    # Transit Line Blue Belt Stripe along waist (y=26..28, x=5..37)
    c.rect(5, 26, 37, 28, blu[3])
    c.hline(5, 37, 26, blu[4])
    # Side Passenger Window + Half-Jammed Sliding Pocket Door (x=7..35, y=16..25)
    # Window (x=7..17, y=16..24)
    c.rect(7, 16, 17, 24, kur[0])
    c.rect(8, 17, 16, 23, gls[1])
    c.line(9, 22, 13, 18, gls[5])  # cracked glass glint
    # Jammed half-open sliding door (x=21..33, y=15..38)
    c.rect(21, 15, 33, 38, kur[0])
    c.rect(22, 16, 26, 37, kur[1])  # dark open doorway gap!
    c.rect(27, 16, 32, 37, stl[3])  # jammed right door leaf
    c.rect(28, 17, 31, 23, gls[2])

    # Bold Wasteland Spray-Paint Graffiti Tag across Side Skirt (x=7..24, y=28..37)
    # Bubble letters in faded neon pink & teal with dark outline
    c.rect(7, 29, 20, 36, kur[0])
    c.rect(8, 30, 11, 35, pnk[3])
    c.px(9, 31, pnk[5])
    c.rect(12, 29, 15, 34, tel[4])
    c.px(13, 30, tel[5])
    c.rect(16, 31, 19, 35, cha[6])
    c.px(10, 36, pnk[2])  # paint drip

    # 3) Front 3/4 Tilted Cab Nose Face (x=38..58, y=11..40)
    c.rect(38, 11, 58, 40, kur[0])
    c.rect(39, 12, 57, 39, stl[3])
    c.vline(39, 12, 39, stl[5])  # bright nose corner bevel
    # Illuminated-dead Destination Rollsign Box above cab windows (x=42..54, y=12..15)
    c.rect(42, 12, 54, 15, kur[0])
    c.rect(43, 13, 53, 14, kur[1])
    c.hline(44, 48, 13, cha[6])  # faded amber route numbers
    c.px(51, 13, red[3])

    # Twin Front Cab Windshields + Center Gangway Emergency Door (y=16..26)
    # Left cab windshield (x=40..45, y=16..25) — smashed spiderweb crack!
    c.rect(40, 16, 45, 25, kur[0])
    c.rect(41, 17, 44, 24, gls[1])
    c.line(41, 18, 44, 23, gls[5])
    c.px(43, 19, gls[6])
    # Center front emergency door (x=46..50, y=16..35)
    c.rect(46, 16, 50, 35, kur[0])
    c.rect(47, 17, 49, 34, stl[2])
    c.rect(47, 18, 49, 23, gls[0])
    # Right cab windshield (x=51..56, y=17..25)
    c.rect(51, 17, 56, 25, kur[0])
    c.rect(52, 18, 55, 24, gls[1])
    c.px(53, 19, gls[4])

    # Front Transit Blue & Red Hazard Band + Twin Headlights & Anticlimber Bumper (y=26..39)
    c.rect(39, 27, 45, 29, blu[3])
    c.rect(51, 27, 57, 29, blu[2])
    # Twin round headlights (dead glass + one cracked red tail lens)
    c.rect(40, 31, 43, 33, kur[0])
    c.rect(41, 31, 42, 32, gls[4])
    c.rect(53, 31, 56, 33, kur[0])
    c.px(54, 32, red[3])
    # Heavy ribbed anticlimber steel bumper & rust corrosion along nose bottom
    c.rect(38, 36, 58, 40, kur[0])
    c.hline(39, 57, 37, stl[4])
    c.hline(39, 57, 38, cha[3])
    c.rect(41, 34, 44, 36, cha[4])  # rust patch under headlight
    # Broken concrete rubble chunk propped against derailed front corner
    c.rect(34, 39, 41, 44, kur[0])
    c.rect(35, 40, 40, 43, con[3])
    c.hline(35, 39, 40, con[5])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-sub-trn — 64x32px (4x2, Class B)
# 고장난 지하철 개찰구 열 — Row of corroded metal turnstiles with jammed barrier arms.
# ---------------------------------------------------------------------------
def make_sub_trn() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    red = R["red"]
    cha = R["cha"]
    blu = R["blue"]

    # Ground contact shadow across the 3 faregate pedestals
    for px0 in (4, 25, 46):
        c.ellipse(px0 + 6.5, 28.5, 8.0, 2.2, ink[0])
    c.hline(5, 58, 28, ink[0])

    # Three Brushed-Steel Subway Faregate Cabinets (x=4..17, x=25..38, x=46..59)
    pedestals = [4, 25, 46]
    for idx, px0 in enumerate(pedestals):
        px1 = px0 + 13
        # Outer silhouette
        c.rect(px0, 6, px1, 28, kur[0])
        # 3/4 Slanted Stainless Top Deck (y=7..12)
        c.rect(px0 + 1, 7, px1 - 1, 12, stl[5])
        c.hline(px0 + 1, px1 - 1, 7, stl[6])
        c.vline(px0 + 1, 7, 27, stl[5])
        # Transit card NFC reader pad on front-top bevel (y=10..12)
        c.rect(px0 + 4, 9, px1 - 4, 11, kur[0])
        c.rect(px0 + 5, 10, px1 - 5, 11, blu[2] if idx != 1 else cha[5])
        c.hline(px0 + 1, px1 - 1, 13, kur[0])  # crisp 3/4 top-to-front crease

        # Front Vertical Brushed-Steel Cabinet Face (y=14..27)
        c.rect(px0 + 1, 14, px1 - 1, 27, stl[3])
        c.vline(px1 - 1, 14, 27, stl[1])
        # Dark LED arrow / X status display panel on upper front (y=15..18)
        c.rect(px0 + 3, 15, px1 - 3, 18, kur[0])
        c.rect(px0 + 4, 16, px1 - 4, 17, kur[1])
        if idx == 1:
            # Jammed red X error light still faintly visible / reflector
            c.px(px0 + 6, 16, red[4])
            c.px(px0 + 7, 17, red[4])
        else:
            c.px(px0 + 6, 16, cha[5])
        # Ticket slot & lower stainless kickplate + rust corrosion
        c.hline(px0 + 5, px1 - 5, 20, kur[0])
        c.rect(px0 + 1, 25, px1 - 1, 27, stl[1])
        if idx == 0:
            c.rect(px0 + 8, 21, px0 + 11, 24, cha[3])
        elif idx == 2:
            c.rect(px0 + 2, 22, px0 + 5, 25, cha[4])

    # Lane 1 (x=18..24): Jammed Stainless Tripod Turnstile Arms!
    c.rect(17, 16, 19, 20, kur[0])  # hub turret
    c.px(18, 18, stl[5])
    # Horizontal blocking bar across lane + angled bent drop bar
    c.hline(18, 24, 17, kur[0])
    c.hline(18, 24, 18, stl[6])
    c.line(18, 19, 23, 24, stl[4])
    c.line(18, 20, 22, 24, kur[0])

    # Lane 2 (x=39..45): Jammed Cracked Red/Acrylic Flap Barrier Wings!
    # Left flap stuck open/crooked, right flap jammed across aisle
    c.rect(39, 15, 42, 24, kur[0])
    c.rect(40, 16, 41, 23, red[3])
    c.px(40, 17, red[5])
    c.rect(42, 17, 45, 25, kur[0])
    c.rect(43, 18, 44, 24, gls[3])
    c.px(43, 19, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-sub-bnc — 48x32px (3x2, Class B)
# 부서진 승강장 벤치 — Cracked fiberglass-and-steel station bench coated in grime.
# ---------------------------------------------------------------------------
def make_sub_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(23.5, 28.0, 21.0, 2.2, ink[0])

    # Steel Pedestal Legs & Horizontal Support Beam under Seats (y=20..28)
    for lx in (8, 37):
        c.rect(lx, 20, lx + 3, 28, kur[0])
        c.vline(lx + 1, 21, 27, stl[4])
        c.hline(lx - 1, lx + 4, 27, kur[0])
        c.hline(lx, lx + 3, 27, cha[3])  # rusted floor flange
    # Heavy horizontal steel spine beam (x=5..42, y=20..22)
    c.rect(5, 20, 42, 22, kur[0])
    c.hline(6, 41, 21, stl[3])

    # Four Molded Fiberglass Subway Platform Bucket Seats (alternating faded transit blue & orange-red)
    seat_x = [4, 14, 24, 34]
    for idx, sx in enumerate(seat_x):
        sx1 = sx + 9
        is_blue = (idx % 2 == 0)
        hi = blu[4] if is_blue else red[4]
        mid = blu[3] if is_blue else red[3]
        lo = blu[2] if is_blue else red[2]
        shd = blu[1] if is_blue else red[1]

        # Seat Backrest (3/4 upright curved shell: y=7..15)
        c.rect(sx, 7, sx1, 20, kur[0])
        c.rect(sx + 1, 8, sx1 - 1, 14, mid)
        c.hline(sx + 1, sx1 - 1, 8, hi)  # top rim highlight
        c.vline(sx + 1, 8, 19, hi)
        # Molded recessed backrest scoop
        c.rect(sx + 2, 10, sx1 - 2, 13, lo)

        # Seat Pan (3/4 horizontal bucket scoop: y=15..19)
        c.hline(sx + 1, sx1 - 1, 15, shd)  # seat crease
        c.rect(sx + 1, 16, sx1 - 1, 19, mid)
        c.rect(sx + 2, 16, sx1 - 2, 17, lo)  # sunken seat well
        c.hline(sx + 1, sx1 - 1, 19, hi)  # rolled front fiberglass lip

        # Seat 2 (idx == 2): smashed/missing corner chunk & jagged crack!
        if idx == 2:
            c.rect(sx + 5, 7, sx1, 10, None)  # broken-off upper-right backrest ear
            c.px(sx + 5, 10, kur[0])
            c.px(sx + 6, 11, kur[0])
            c.line(sx + 5, 11, sx + 3, 16, kur[0])  # dark crack down shell
        # Grime & rust stains on seats
        if idx in (0, 3):
            c.rect(sx + 3, 17, sx + 5, 18, cha[3])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-sub-map — 48x48px (3x3, Class A)
# 빛바랜 노선도 안내판 — Backlit-dead transit route map stand with cracked acrylic cover.
# ---------------------------------------------------------------------------
def make_sub_map() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]
    kin = R["kinari"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(23.5, 44.2, 19.5, 2.3, ink[0])

    # Twin Freestanding Steel Legs & Bolted Base Feet (x=7..11 and x=36..40, y=34..45)
    for lx in (7, 36):
        c.rect(lx - 1, 42, lx + 5, 44, kur[0])
        c.hline(lx, lx + 4, 43, stl[3])
        c.rect(lx, 6, lx + 4, 43, kur[0])
        c.vline(lx + 1, 7, 42, stl[5])
        c.vline(lx + 2, 7, 42, stl[3])
        c.vline(lx + 3, 7, 42, cha[3])  # rusted inner post edge

    # Main 3/4 Backlit-Dead Directory Frame Housing (x=7..40, y=4..35)
    c.rect(7, 4, 40, 35, kur[0])
    # 3/4 Overhanging Top Canopy Bar of Kiosk (y=4..8, x=7..40)
    c.rect(8, 5, 39, 8, stl[4])
    c.hline(8, 39, 5, stl[6])
    c.hline(8, 39, 8, kur[0])

    # Navy-Blue Metro Header Banner Strip ("METRO MAP": y=9..12, x=9..38)
    c.rect(9, 9, 38, 12, nav[2])
    c.hline(11, 13, 10, blu[5])  # circular metro logo badge
    c.hline(11, 13, 11, blu[4])
    for tx in range(16, 35, 3):
        c.hline(tx, tx + 1, 10, kin[4])
    c.hline(9, 38, 13, kur[0])

    # Faded Off-White Transit Map Board Interior (x=9..38, y=14..33)
    c.rect(9, 14, 38, 33, kin[3])
    # Grimy darkened edges where fluorescent backlight died
    c.frame(9, 14, 38, 33, kin[1])
    # Winding pale slate river band cutting diagonally across city map
    c.line(10, 27, 24, 24, gls[4])
    c.line(24, 24, 37, 29, gls[4])
    c.line(10, 28, 24, 25, gls[3])

    # Interlocking Colored Subway Route Lines & Transfer Station Dots!
    # Line 1: Blue horizontal/diagonal trunk
    c.hline(11, 36, 20, blu[3])
    # Line 2: Red vertical/loop line
    c.vline(21, 15, 31, red[3])
    c.line(21, 16, 31, 16, red[3])
    # Line 3: Green diagonal crosstown line
    c.line(12, 31, 33, 15, grn[3])
    # Line 4: Amber circle/branch line
    c.vline(30, 17, 31, cha[5])
    # White transfer station dots
    for sx, sy in ((21, 20), (26, 20), (30, 20), (21, 25), (16, 28)):
        c.px(sx, sy, kin[5])

    # Cracked Acrylic Cover Glare & Missing Lower-Right Broken Acrylic Shard!
    c.line(12, 16, 17, 21, gls[6])  # specular glass reflection streak
    # Spiderweb crack radiating from impact at (28, 23)
    c.line(28, 23, 23, 17, kur[1])
    c.line(28, 23, 35, 21, kur[1])
    c.line(28, 23, 26, 31, kur[1])
    c.px(28, 23, kin[5])
    # Lower frame sill (y=34..35) with rust stain
    c.hline(8, 39, 34, stl[3])
    c.rect(31, 33, 35, 34, cha[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-sub-swt — 32x48px (2x3, Class A)
# 수동 선로 전환 레버 — Cast-iron railway switch stand with rusted red target vane.
# ---------------------------------------------------------------------------
def make_sub_swt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    dwd = R["darkwood"]
    red = R["red"]
    crm = R["cream"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(15.5, 44.0, 12.5, 2.5, ink[0])

    # Twin Heavy Timber Headblock Ties & Connecting Switch Throw Rod at Base (x=3..28, y=38..45)
    for ty in (39, 43):
        c.rect(3, ty, 28, ty + 2, dwd[0])
        c.hline(4, 27, ty, wod[4])
        c.hline(4, 27, ty + 1, wod[2])
    # Steel tie-rod jutting left toward tracks
    c.hline(1, 12, 41, kur[0])
    c.hline(1, 12, 42, stl[3])

    # Bolted Cast-Iron Bell-Housing Switch Mechanism Pedestal (x=10..21, y=29..41)
    c.rect(10, 31, 21, 41, kur[0])
    c.rect(11, 32, 20, 40, stl[2])
    c.hline(11, 20, 32, stl[4])
    c.vline(12, 32, 40, stl[4])
    c.rect(16, 35, 19, 39, cha[3])  # cast-iron rust patina

    # Angled Weighted Throw Lever Arm & Counterweight Ball hanging to right (x=16..27, y=27..38)
    c.line(16, 33, 24, 28, kur[0])
    c.line(16, 34, 24, 29, stl[5])
    # Heavy yellow/rusted cast-iron counterweight ball at lever tip (x=23..27, y=26..30)
    c.rect(23, 26, 27, 30, kur[0])
    c.rect(24, 27, 26, 29, cha[6])
    c.px(24, 27, cha[7])

    # Tall Vertical Steel Signal Mast (x=14..17, y=4..31)
    c.rect(14, 4, 17, 31, kur[0])
    c.vline(15, 5, 31, stl[5])
    c.vline(16, 5, 31, cha[3])

    # Prominent Rusted Red-and-White Railway Target Vane / Arrow Disc (x=6..25, y=10..21)
    # Bowtie / double-chevron metal target vane plate
    c.rect(7, 11, 24, 20, kur[0])
    c.rect(8, 12, 23, 19, red[3])
    c.hline(8, 23, 12, red[4])
    # Crisp white reflector border / center horizontal bar with rust chips
    c.frame(9, 13, 22, 18, crm[5])
    c.rect(10, 14, 21, 17, red[2])
    c.hline(11, 20, 15, crm[6])
    # Rust spots eating into red vane
    c.rect(19, 16, 22, 18, cha[3])
    c.px(10, 13, cha[4])

    # Top Cast-Iron Switch Lantern Box with Dead Glass Lens (x=12..19, y=3..9)
    c.rect(12, 3, 19, 9, kur[0])
    c.hline(13, 18, 3, stl[5])
    c.rect(13, 4, 18, 8, kur[2])
    c.rect(14, 5, 17, 7, red[4])  # red signal bullseye lens
    c.px(14, 5, red[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-sub-tik — 32x48px (2x3, Class A)
# 파손된 승차권 발매기 — Battered ticket kiosk with smashed screen and pried coin box.
# ---------------------------------------------------------------------------
def make_sub_tik() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    blu = R["blue"]
    gls = R["glass"]
    cha = R["cha"]
    red = R["red"]
    kin = R["kinari"]

    # Ground contact shadow + spilled coins/receipt paper in front
    c.ellipse(15.5, 44.5, 12.0, 2.5, ink[0])

    # Main 3/4 Tall Steel Ticket Vending Machine Cabinet (x=5..26, y=3..44)
    c.rect(5, 3, 26, 44, kur[0])

    # 3/4 Top Roof Plane (y=3..8, x=6..25)
    c.rect(6, 4, 25, 8, til[4])
    c.hline(6, 25, 4, stl[6])
    c.vline(6, 4, 43, stl[5])
    c.hline(6, 25, 8, kur[0])

    # Upper Transit Blue Header Strip ("TICKETS": y=9..12, x=7..24)
    c.rect(7, 9, 24, 12, blu[3])
    c.hline(7, 24, 9, blu[4])
    for tx in (9, 13, 17, 21):
        c.hline(tx, tx + 1, 11, kin[5])

    # Front Upper Face (y=13..27): Smashed CRT Touchscreen + Bill/Coin Slots
    c.rect(7, 13, 25, 27, til[2])
    c.vline(25, 9, 43, til[1])
    # Smashed dark glass CRT screen (x=8..18, y=14..22)
    c.rect(8, 14, 18, 22, kur[0])
    c.rect(9, 15, 17, 21, gls[0])
    # Jagged hole & glass cracks
    c.line(9, 15, 16, 20, gls[4])
    c.line(16, 15, 11, 21, gls[5])
    c.rect(12, 17, 14, 19, kur[0])  # punched-in center hole
    c.px(11, 17, gls[6])

    # Right control column: coin slot, red cancel button, bill acceptor (x=20..23, y=15..23)
    c.rect(20, 15, 23, 23, stl[3])
    c.px(21, 16, red[4])
    c.hline(20, 22, 19, kur[0])  # bill slot
    c.px(21, 21, cha[6])

    # Ticket Dispensing Hopper Tray (x=9..21, y=24..26) with hanging paper ticket strip
    c.rect(9, 24, 21, 26, kur[0])
    c.hline(10, 20, 25, kur[2])
    c.rect(12, 25, 14, 28, kin[4])  # dangling jammed paper ticket

    # Lower Service Vault: Pried-Open Steel Coin Box Door & Dark Looted Cavity (y=28..43)
    c.hline(6, 25, 28, kur[0])
    c.rect(7, 29, 24, 43, stl[2])
    # Dark pried-open coin vault recess (x=9..19, y=30..41)
    c.rect(9, 30, 19, 41, kur[0])
    c.rect(10, 31, 18, 40, kur[1])
    # Dangling red/amber wires inside looted vault
    c.line(12, 31, 14, 37, red[3])
    c.line(15, 31, 13, 38, cha[6])
    # Bent steel vault door hanging crookedly off right hinge (x=18..26, y=30..42)
    c.rect(18, 30, 26, 42, kur[0])
    c.rect(19, 31, 25, 41, stl[3])
    c.vline(19, 31, 41, stl[5])  # crowbar-bent bright edge
    c.rect(21, 35, 24, 39, cha[3])  # rust patch

    # Scattered coins & crumpled ticket on floor at y=44..45
    c.px(11, 44, cha[6])
    c.px(14, 45, cha[7])
    c.hline(16, 18, 44, kin[3])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-sub-spl — 48x48px (3x3, Class A)
# 대형 전력 케이블 드럼 — Oversized wooden spool wound with thick black tunnel power cable.
# ---------------------------------------------------------------------------
def make_sub_spl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    cha = R["cha"]

    # Ground contact shadow + wooden chock wedges under drum flanges
    c.ellipse(23.5, 43.2, 20.0, 3.0, ink[0])

    # Right Circular Wooden Spool Flange (back/right cheek: cx=33, cy=23, rx=8, ry=19)
    c.ellipse(33.0, 23.0, 8.2, 19.2, dwd[0])
    c.ellipse(33.0, 23.0, 7.2, 18.2, wod[2])
    c.ellipse(33.0, 23.0, 6.2, 17.0, wod[3])

    # Thick Coiled Black High-Voltage Tunnel Power Cable Core between Flanges (x=15..33, y=7..39)
    c.rect(15, 7, 33, 39, kur[0])
    for x in range(16, 33):
        # Vertical cable coil ridges every 3px!
        coil_pos = (x - 16) % 3
        for y in range(8, 39):
            ry = (y - 8) / 30.0
            if coil_pos == 0:
                col = kur[0]  # groove between cable turns
            elif ry < 0.18:
                col = kur[5] if coil_pos == 1 else kur[4]  # top specular rubber sheen!
            elif ry < 0.48:
                col = kur[3] if coil_pos == 1 else kur[2]
            elif ry < 0.78:
                col = kur[2] if coil_pos == 1 else kur[1]
            else:
                col = kur[0]
            c.px(x, y, col)

    # Left 3/4 Foreground Circular Wooden Spool Flange (cx=14.5, cy=23.0, rx=9.0, ry=19.5)
    c.ellipse(14.5, 23.0, 9.2, 19.5, dwd[0])
    c.ellipse(14.5, 23.0, 8.2, 18.4, flw[3])
    c.ellipse(14.2, 22.5, 7.0, 17.0, flw[4])
    # Radial plank seams across wooden spool cheek
    c.hline(7, 22, 15, wod[2])
    c.hline(6, 22, 23, dwd[2])
    c.hline(7, 22, 31, wod[2])
    c.vline(14, 5, 41, wod[2])
    # Heavy rusted steel center axle washer plate & dark axle bore hole (cx=14.5, cy=23)
    c.ellipse(14.5, 23.0, 3.4, 5.8, kur[0])
    c.ellipse(14.5, 23.0, 2.5, 4.6, stl[3])
    c.ellipse(14.5, 23.0, 1.3, 2.5, kur[0])
    # Four tie-rod bolt heads around wooden flange
    for bx, by in ((11, 12), (18, 12), (11, 34), (18, 34)):
        c.rect(bx, by, bx + 1, by + 1, stl[4])
    # Stenciled hazard yellow marking on wooden cheek
    c.rect(9, 18, 10, 21, cha[6])

    # Loose Heavy Black Power Cable End Snaking off Spool onto Ground (x=22..44, y=37..45)
    c.rect(24, 38, 36, 41, kur[0])
    c.hline(25, 35, 39, kur[4])
    c.hline(25, 35, 40, kur[2])
    c.rect(35, 40, 43, 43, kur[0])
    c.hline(36, 42, 41, kur[4])
    c.hline(36, 42, 42, kur[2])
    # Stripped copper conductor strands fanning out at cut cable tip (x=43..45, y=40..43)
    c.px(43, 40, cha[6])
    c.px(44, 41, cha[7])
    c.px(44, 42, cha[5])

    # Timber wheel chock wedged at front-left base (x=17..23, y=40..43)
    c.rect(17, 40, 23, 43, dwd[0])
    c.rect(18, 41, 22, 42, flw[3])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-sub-fan — 48x48px (3x3, Class A)
# 터널 대형 환기 팬 — Circular steel ventilation fan housing with stalled rusted blades.
# ---------------------------------------------------------------------------
def make_sub_fan() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    stl = R["steel"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(23.5, 44.5, 21.5, 2.4, ink[0])

    # Heavy Square Concrete & Bolted Steel Tunnel Fan Cowling Block (x=4..43, y=3..44)
    c.rect(4, 3, 43, 44, kur[0])
    # 3/4 Top Duct Roof Plane (y=3..8, x=5..42)
    c.rect(5, 4, 42, 8, con[4])
    c.hline(5, 42, 4, con[5])
    c.vline(5, 4, 43, con[4])
    # Steel structural flange ribs on top duct
    for rx in (13, 24, 34):
        c.vline(rx, 4, 8, stl[3])
        c.vline(rx + 1, 4, 8, stl[5])
    c.hline(5, 42, 9, kur[0])

    # Front Concrete & Riveted Steel Frame Face (y=10..43, x=5..42)
    c.rect(5, 10, 42, 43, con[2])
    c.vline(42, 10, 43, con[1])
    # Yellow/black hazard corner chevrons at bottom base corners
    for hx in range(6, 13):
        c.px(hx, 41, cha[6] if hx % 2 == 0 else kur[0])
        c.px(hx, 42, cha[5] if hx % 2 == 1 else kur[0])
    for hx in range(35, 42):
        c.px(hx, 41, cha[6] if hx % 2 == 0 else kur[0])
        c.px(hx, 42, cha[5] if hx % 2 == 1 else kur[0])

    # Circular Riveted Steel Fan Shroud Ring & Deep Dark Intake Tunnel (cx=23.5, cy=26.5, r=15.5)
    c.ellipse(23.5, 26.5, 16.0, 15.5, kur[0])
    c.ellipse(23.5, 26.5, 15.0, 14.5, stl[3])
    # Top-left lit outer shroud crescent
    for ang in range(180, 290, 8):
        rad = math.radians(ang)
        rx = int(round(23.5 + 14.2 * math.cos(rad)))
        ry = int(round(26.5 + 13.7 * math.sin(rad)))
        c.px(rx, ry, stl[5])
    # Dark cavernous intake bore
    c.ellipse(23.5, 26.5, 12.8, 12.3, kur[0])
    c.ellipse(24.2, 27.0, 11.8, 11.3, kur[1])

    # Six Stalled Wide Angled Rusted Steel Turbine Fan Blades radiating from center (23.5, 26.5)
    for b_idx in range(6):
        base_deg = b_idx * 60 + 18
        for r_step in range(4, 12):
            for w_off in (-10, -4, 2, 8):
                rad = math.radians(base_deg + w_off + r_step * 1.4)
                bx = int(round(23.5 + r_step * math.cos(rad)))
                by = int(round(26.5 + r_step * math.sin(rad)))
                if w_off == -10:
                    bcol = stl[5]  # leading blade edge highlight
                elif w_off == -4:
                    bcol = stl[3] if b_idx % 2 == 0 else cha[4]
                elif w_off == 2:
                    bcol = cha[3] if b_idx in (1, 4) else stl[2]
                else:
                    bcol = kur[0]
                c.px(bx, by, bcol)

    # Central Conical Rusted Nose Spinner Hub (cx=23.5, cy=26.5, r=4)
    c.ellipse(23.5, 26.5, 4.2, 4.2, kur[0])
    c.ellipse(23.5, 26.5, 3.2, 3.2, cha[4])
    c.ellipse(22.8, 25.8, 1.8, 1.8, cha[6])
    c.px(22, 25, stl[6])

    # Partially Torn Protective Steel Crossbar Mesh over Front Shroud
    c.hline(10, 37, 26, stl[2])
    c.vline(23, 13, 24, stl[2])  # lower vertical bar snapped off!
    c.line(23, 31, 25, 38, cha[3])  # bent broken lower guard rod

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-sub-hnd — 48x32px (3x2, Class B)
# 철로 점검 수동 궤도차 — Rusted hand-pump railway trolley cart with wooden deck.
# ---------------------------------------------------------------------------
def make_sub_hnd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(23.5, 28.2, 20.5, 2.3, ink[0])

    # Four Flanged Cast-Iron Railway Wheels (front pair cx=12, 35; rear peeks behind)
    for wx in (12, 35):
        c.ellipse(wx, 25.0, 4.2, 4.0, kur[0])
        c.ellipse(wx, 25.0, 3.2, 3.0, stl[3])
        c.ellipse(wx, 25.0, 1.8, 1.8, kur[1])
        c.px(wx, 25, cha[5])  # rusted axle cap
        c.px(wx - 2, 23, stl[5])  # wheel flange rim glint

    # Dark Steel Underframe Chassis & Brake Bar (x=5..42, y=20..24)
    c.rect(5, 20, 42, 23, kur[0])
    c.hline(6, 41, 21, stl[2])
    c.hline(6, 41, 22, cha[3])

    # 3/4 Planked Wooden Trolley Deck Platform (x=4..43, y=13..20)
    c.rect(4, 13, 43, 20, dwd[0])
    c.rect(5, 14, 42, 18, flw[3])
    c.hline(5, 42, 14, flw[4])  # top-back lit wood edge
    # Individual vertical/angled deck plank seams
    for px_s in range(9, 41, 4):
        c.vline(px_s, 14, 18, wod[2])
    c.hline(5, 42, 19, wod[3])  # front plank thickness edge

    # Small Rusted Red Tool Box resting on Left Side of Deck (x=6..14, y=10..16)
    c.rect(6, 10, 14, 16, kur[0])
    c.rect(7, 11, 13, 15, red[2])
    c.hline(7, 13, 11, red[4])

    # Central Cast-Iron A-Frame Fulcrum Tower (x=19..28, y=6..17)
    c.line(19, 17, 23, 7, kur[0])
    c.line(20, 17, 23, 8, stl[4])
    c.line(28, 17, 24, 7, kur[0])
    c.line(27, 17, 24, 8, cha[3])
    c.rect(22, 6, 25, 9, kur[0])
    c.rect(23, 7, 24, 8, cha[5])  # center pivot bearing
    # Vertical connecting pump rod down into deck gear slot
    c.vline(26, 9, 17, stl[3])

    # Tilted Seesaw Pump Walking-Beam & Twin Wooden Crossbar Handles (left high y=3, right low y=9)
    c.line(11, 4, 36, 10, kur[0])
    c.line(11, 5, 36, 11, stl[5])
    c.line(11, 6, 36, 12, cha[3])
    # Left raised wooden T-handle bar (x=9..13, y=2..6)
    c.rect(9, 2, 13, 5, dwd[0])
    c.hline(10, 12, 3, flw[5])
    c.hline(10, 12, 4, flw[3])
    # Right lowered wooden T-handle bar (x=34..38, y=9..12)
    c.rect(34, 9, 38, 12, dwd[0])
    c.hline(35, 37, 10, flw[5])
    c.hline(35, 37, 11, flw[3])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-sub-trk — 64x32px (4x2, Class D, decal=true)
# 녹슨 폐철로 선로 조각 — Flat weathered steel rail tracks and cracked wooden sleepers decal.
# ---------------------------------------------------------------------------
def make_sub_trk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stn = R["stone"]
    pav = R["pavement"]
    stl = R["steel"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    mos = R["moss"]

    # Flat Crushed-Stone Ballast Gravel Bed with ragged natural edges (x=2..61, y=4..27)
    for y in range(4, 28):
        margin = 2 + int(2.5 * abs(math.sin(y * 0.7)))
        if y in (4, 27):
            margin += 4
        for x in range(margin, 64 - margin):
            hval = (x * 17 + y * 31) % 11
            if y in (4, 5, 26, 27) or x in (margin, 63 - margin):
                col = pav[0]
            elif hval < 3:
                col = pav[1]
            elif hval < 7:
                col = stn[2]
            elif hval < 10:
                col = pav[3]
            else:
                col = stn[4]
            c.px(x, y, col)

    # Eight Flat Weathered & Cracked Wooden Railway Sleepers / Ties across Ballast
    tie_xs = [5, 13, 21, 29, 37, 45, 53]
    for idx, tx in enumerate(tie_xs):
        y0 = 5 if idx != 3 else 6  # tie #3 slightly shifted/broken
        y1 = 26 if idx != 5 else 25
        c.rect(tx, y0, tx + 4, y1, dwd[0])
        c.rect(tx + 1, y0 + 1, tx + 3, y1 - 1, wod[2])
        c.vline(tx + 1, y0 + 1, y1 - 1, flw[2])
        # Split wood grain cracks on ties
        if idx in (1, 3, 5):
            c.vline(tx + 2, y0 + 3, y0 + 9, dwd[0])
        if idx == 3:
            # Snapped middle sleeper gap!
            c.rect(tx, 14, tx + 4, 16, pav[1])

    # Two Parallel Horizontal Rusted Steel I-Rails (upper rail y=9..11, lower rail y=20..22)
    for ry in (9, 20):
        # Broken jagged ends at left x=2..3 and right x=60..61
        c.hline(2, 61, ry - 1, kur[0])
        c.hline(1, 61, ry, stl[5])      # bright worn steel rail crown
        c.hline(2, 62, ry + 1, cha[4])  # rusted rail web
        c.hline(2, 61, ry + 2, kur[0])  # dark rail base shadow
        # Rust corrosion interrupts along steel crown
        for rx_r in (15, 16, 33, 34, 35, 50):
            c.px(rx_r, ry, cha[5])

        # Iron Tie-Plates & Spikes clamping rails to each wooden sleeper
        for tx in tie_xs:
            c.px(tx, ry - 1, cha[3])
            c.px(tx + 4, ry - 1, cha[3])
            c.px(tx, ry + 2, kur[1])
            c.px(tx + 4, ry + 2, kur[1])

    # Bolted Fishplate Rail Splice Joint at x=32..36 on lower rail
    c.rect(32, 20, 36, 22, cha[3])
    c.px(33, 21, stl[5])
    c.px(35, 21, stl[5])

    # Sparse Wasteland Moss / Dry Weeds sprouting between ballast stones
    for mx, my in ((10, 15), (11, 16), (42, 7), (43, 8), (49, 24), (25, 16)):
        c.px(mx, my, mos[2])
        c.px(mx, my - 1, mos[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-sub-car", 4, 3, "Class A", make_sub_car),
    ("wl-w02-sub-trn", 4, 2, "Class B", make_sub_trn),
    ("wl-w02-sub-bnc", 3, 2, "Class B", make_sub_bnc),
    ("wl-w02-sub-map", 3, 3, "Class A", make_sub_map),
    ("wl-w02-sub-swt", 2, 3, "Class A", make_sub_swt),
    ("wl-w02-sub-tik", 2, 3, "Class A", make_sub_tik),
    ("wl-w02-sub-spl", 3, 3, "Class A", make_sub_spl),
    ("wl-w02-sub-fan", 3, 3, "Class A", make_sub_fan),
    ("wl-w02-sub-hnd", 3, 2, "Class B", make_sub_hnd),
    ("wl-w02-sub-trk", 4, 2, "Class D (decal)", make_sub_trk),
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
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b04 Derailed Subway & Rail Depot (4x QA + 1x | wasteland-ruins.json)",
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
