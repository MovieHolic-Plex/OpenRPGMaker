#!/usr/bin/env python3
"""1-Pass pixel-art generator for WL05 batch wl05_b01.

World: wasteland_ruins / Pack: wl05_convoy_oasis_radio_arena / Batch: wl05_b01
Title: 황무지 무장 호송 차량·버기·연료탱크·수리 램프 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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


def draw_knobby_wheel(c: Canvas, cx: int, cy: int, r: int) -> None:
    """Draw a rugged 3/4 off-road wasteland tire with tread lugs and rusted steel rim."""
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    cha = R["cha"]
    ibu = R["ibushi"]
    c.ellipse(cx, cy, r + 0.4, r + 0.4, kur[0])
    c.ellipse(cx, cy, r - 0.6, r - 0.6, asp[2])
    # Knobby outer tread teeth
    for ang_i in range(0, 360, 45):
        rad = math.radians(ang_i)
        tx = int(round(cx + (r + 0.2) * math.cos(rad)))
        ty = int(round(cy + (r + 0.2) * math.sin(rad)))
        c.px(tx, ty, asp[3] if ty < cy else kur[0])
    # Top-left tire shoulder highlight
    c.px(cx - r + 2, cy - r + 2, asp[4])
    c.px(cx - r + 1, cy - 1, asp[4])
    # Rusted steel rim + lug hub
    hr = max(2, r - 2)
    c.ellipse(cx, cy, hr - 0.2, hr - 0.2, cha[2])
    c.px(cx - 1, cy - 1, ibu[5])
    c.px(cx, cy - 1, stl[4])
    c.px(cx + 1, cy + 1, kur[1])
    c.px(cx, cy, cha[5])


# ---------------------------------------------------------------------------
# 1. wl-w05-cnv-bgy (4x2 = 64x32, Class B)
# Stripped tubular-frame wasteland desert combat buggy with knobby tires,
# rusted roll-cage, and roof rack.
# ---------------------------------------------------------------------------
def make_cnv_bgy() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    asp = R["asphalt"]
    aka = R["aka"]

    # Ground contact shadow beneath chassis
    c.ellipse(32.0, 27.5, 25.0, 2.5, R["ink"][1])

    # Far-side rear & front knobby wheels peeking in 3/4 depth
    c.ellipse(14, 21, 4.2, 4.0, kur[1])
    c.ellipse(47, 21, 4.8, 4.5, kur[1])

    # Tubular lower belly chassis frame & skid plate (x=7..56, y=17..23)
    c.poly([(8, 19), (22, 15), (53, 15), (57, 19), (52, 23), (12, 23)], stl[2])
    c.hline(14, 51, 22, kur[2])
    # Patched olive & rust side armor panel along lower cockpit (x=21..42, y=16..22)
    c.rect(21, 16, 41, 21, mid[2])
    c.hline(22, 40, 16, mid[4])
    c.rect(27, 17, 33, 21, cha[3])
    c.hline(28, 32, 17, cha[5])
    # Painted white skull/number mark on side plate
    c.px(24, 18, yel[5])
    c.px(25, 18, yel[4])
    c.px(24, 19, yel[3])

    # Sloped front nose hood (x=9..22, y=13..19) — visible 3/4 top hood plane!
    c.poly([(10, 16), (18, 12), (24, 12), (21, 18), (10, 18)], cha[4])
    c.hline(16, 23, 12, cha[6])
    c.line(11, 16, 17, 13, cha[5])
    # Spiked front ram-bar & twin harpoon spikes on left nose (x=3..10, y=16..22)
    c.rect(6, 17, 10, 21, stl[3])
    c.hline(3, 7, 17, ibu[6])
    c.hline(4, 7, 20, ibu[5])
    c.px(2, 17, ibu[7])
    c.px(3, 20, stl[5])

    # Open 3/4 Cockpit interior: red bucket seat + steering column (x=23..38, y=10..16)
    c.rect(23, 12, 37, 16, kur[1])
    # Red patched driver seat
    c.rect(31, 10, 35, 15, red[2])
    c.vline(34, 10, 14, red[4])
    # Steering wheel & column
    c.line(23, 15, 26, 12, stl[4])
    c.vline(26, 11, 13, kur[3])

    # Exposed rear V6/V8 combat engine & chrome upward exhaust pipes (x=42..57, y=10..19)
    c.rect(43, 12, 54, 18, stl[2])
    c.rect(45, 10, 52, 13, stl[4])
    c.hline(46, 51, 10, ibu[6])
    c.px(47, 9, red[3])  # red air filter scoop
    c.px(48, 9, red[4])
    # Upward angled chrome exhaust headers at rear right
    c.line(52, 14, 58, 8, ibu[5])
    c.line(54, 15, 60, 9, stl[4])
    c.px(58, 8, kur[1])
    c.px(60, 9, kur[1])

    # Rusted Tubular Roll-Cage & 3/4 Roof Rack (x=19..46, y=5..16)
    # Far roll-bar arch (3/4 depth)
    c.line(20, 12, 25, 6, cha[2])
    c.hline(25, 41, 6, cha[3])
    c.line(41, 6, 45, 12, cha[2])
    # Wire-mesh windshield guard in front of driver
    for wy in range(8, 13):
        for wx in range(20, 25):
            if (wx + wy) % 2 == 0 and wx - 19 >= (12 - wy) // 2:
                c.px(wx, wy, stl[3])
    # Near roll-bar arch (bright top-left lit rusty tube)
    c.line(21, 15, 26, 8, cha[5])
    c.hline(26, 42, 8, cha[6])
    c.line(42, 8, 46, 15, cha[4])
    c.vline(34, 8, 15, cha[4])

    # Roof-rack cargo: flat spare tire + strapped red jerrycan on 3/4 roof plane (y=3..8)
    c.ellipse(31, 6, 4.5, 2.0, asp[2])
    c.ellipse(31, 6, 2.0, 0.9, cha[4])
    c.rect(37, 4, 41, 7, red[3])
    c.hline(37, 40, 4, red[5])
    c.vline(39, 4, 7, yel[4])  # tie-down strap

    # Foreground knobby desert tires (front-left smaller, rear-right oversized)
    draw_knobby_wheel(c, 16, 23, 5)
    draw_knobby_wheel(c, 48, 22, 6)
    # Suspension coil springs visible above wheels
    c.vline(16, 16, 18, red[4])
    c.vline(48, 14, 16, red[4])

    c.outline_silhouette(ink)

    # Emissive twin yellow headlights on nose after outline
    c.rect(8, 14, 9, 15, yel[5])
    c.px(8, 14, R["white"][6])
    c.px(11, 13, aka[7])
    return c


# ---------------------------------------------------------------------------
# 2. wl-w05-cnv-trk (5x3 = 80x48, Class C)
# Welded-steel armored wasteland convoy cargo truck fitted with spiked bumper,
# exhaust stacks, and fuel drums.
# ---------------------------------------------------------------------------
def make_cnv_trk() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    blu = R["blue"]
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]

    # Ground contact shadow
    c.ellipse(41.0, 42.5, 35.0, 3.2, R["ink"][1])

    # Far-side wheels peeking under front axle
    c.ellipse(16, 36, 5.0, 4.5, kur[1])

    # --- Heavy Rear Cargo Bed (x=35..75, y=10..37) in 3/4 Top-Down ---
    # 3/4 Open Top Cargo Bay Plane (x=36..74, y=10..21) packed with fuel drums & crates!
    c.rect(36, 11, 74, 22, kur[1])
    c.hline(36, 74, 10, stl[4])  # back cargo rail top edge
    # Two blue steel fuel drums + one rusted red fuel drum standing inside cargo bed
    for dx, ramp in ((39, blu), (47, blu), (55, red)):
        c.rect(dx, 9, dx + 6, 19, ramp[2])
        c.vline(dx + 1, 9, 19, ramp[4])
        c.ellipse(dx + 3, 9, 3.0, 1.6, ramp[4])
        c.px(dx + 2, 9, R["white"][5])
        c.hline(dx, dx + 6, 13, ibu[4])
    # Wooden ammo/supply crate & olive canvas tarp bundle at rear of bed (x=62..73, y=10..20)
    c.rect(62, 10, 72, 19, wod[3])
    c.rect(63, 10, 71, 14, ced[4])  # crate 3/4 top lid
    c.line(63, 15, 71, 19, ced[3])
    c.rect(65, 12, 73, 20, mid[3])
    c.hline(66, 72, 12, mid[5])

    # Cargo bed front-facing ribbed armored side wall (x=35..75, y=20..36)
    c.rect(35, 20, 75, 35, stl[2])
    c.hline(35, 75, 20, ibu[6])  # top cargo rail lip
    for rx in range(38, 74, 5):
        c.vline(rx, 21, 34, stl[4])
        c.vline(rx + 1, 21, 34, kur[2])
    # Welded rusted armor plates & diagonal yellow/dark hazard chevrons on cargo side
    c.rect(41, 23, 54, 30, cha[3])
    c.frame(41, 23, 54, 30, kur[1])
    c.hline(42, 53, 24, cha[5])
    for hx in range(58, 72):
        for hy in range(24, 29):
            c.px(hx, hy, cha[6] if ((hx + hy) // 2) % 2 == 0 else kur[1])
    # Heavy under-bed steel skirt & saddle fuel tank (x=36..47, y=34..39)
    c.rect(36, 34, 46, 39, cha[2])
    c.hline(37, 45, 35, cha[5])

    # --- Twin Vertical Chrome/Soot Exhaust Stacks Behind Cab (x=32..36, y=4..33) ---
    for sx in (32, 35):
        c.vline(sx, 5, 33, ibu[5])
        c.vline(sx + 1, 5, 33, stl[2])
        c.px(sx, 4, kur[2])
        c.px(sx - 1, 3, stl[3])  # angled stack tip

    # --- Armored Truck Cab (x=18..34, y=9..36) ---
    # 3/4 Cab Roof Plane (x=19..33, y=9..15) with circular roof gunner hatch!
    c.poly([(20, 9), (33, 9), (34, 15), (18, 15)], mid[3])
    c.hline(20, 33, 9, mid[5])
    c.ellipse(26.5, 12.0, 3.8, 2.0, stl[3])
    c.ellipse(26.5, 12.0, 2.4, 1.1, kur[1])
    # Armored slit-visored windshield & side window (y=15..21)
    c.rect(18, 15, 33, 35, mid[2])
    c.rect(18, 16, 24, 21, stl[3])  # front left armored windshield visor
    c.hline(19, 23, 18, kur[0])     # narrow armored vision slit
    c.px(20, 18, R["glass"][5])
    c.rect(26, 16, 31, 21, stl[2])  # side door armored louver window
    c.hline(27, 30, 17, kur[0])
    c.hline(27, 30, 19, kur[0])
    # Cab door seam, rust patch & grab handle (y=22..34)
    c.frame(25, 22, 32, 33, kur[2])
    c.hline(29, 31, 26, ibu[6])
    c.rect(20, 25, 24, 31, cha[3])

    # --- Armored Long Engine Hood & Supercharger Blower (x=8..20, y=20..36) ---
    # 3/4 Hood Top Plane (x=9..20, y=20..25)
    c.poly([(9, 23), (18, 19), (22, 19), (19, 25), (8, 25)], cha[4])
    c.hline(14, 21, 19, cha[6])
    # Chrome supercharger scoop protruding through hood
    c.rect(13, 16, 17, 21, ibu[5])
    c.hline(13, 17, 16, ibu[7])
    c.vline(13, 17, 20, red[4])  # red butterfly intake valves!
    # Vertical armored radiator grille & side louvers (x=8..19, y=25..35)
    c.rect(8, 25, 19, 35, stl[2])
    for gx in range(9, 15, 2):
        c.vline(gx, 26, 33, kur[1])
        c.vline(gx + 1, 26, 33, ibu[4])

    # --- Massive Welded Cowcatcher Spiked Ram Bumper (x=2..11, y=26..39) ---
    c.poly([(3, 37), (8, 26), (11, 26), (11, 38)], stl[3])
    c.line(4, 37, 8, 27, ibu[6])
    for sy in (28, 32, 36):
        c.hline(1, 5, sy, ibu[6])
        c.hline(2, 6, sy + 1, cha[4])

    # Wheel arch cutouts & 3 heavy off-road wheels (front + dual rear tandem axle)
    for wx in (20, 53, 66):
        c.ellipse(wx, 38, 6.8, 6.2, kur[0])
        draw_knobby_wheel(c, wx, 38, 6)

    c.outline_silhouette(ink)

    # Emissive armored headlights & cab roof marker lights after outline
    c.rect(9, 27, 10, 28, yel[5])
    c.px(9, 27, R["white"][6])
    c.px(20, 14, aka[6])
    c.px(23, 14, aka[6])
    return c


# ---------------------------------------------------------------------------
# 3. wl-w05-cnv-mtr (3x2 = 48x32, Class B)
# Rugged welded-scrap wasteland dirt motorcycle with bolted sidecar carrying
# jerrycans and rifle.
# ---------------------------------------------------------------------------
def make_cnv_mtr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    wod = R["wood"]
    ced = R["cedar"]

    # Ground contact shadow under bike + sidecar
    c.ellipse(24.0, 27.5, 19.0, 2.8, R["ink"][1])

    # --- Rear Motorcycle Frame (slightly behind sidecar in 3/4 depth, y=5..25) ---
    # Motorcycle front & rear knobby wheels
    draw_knobby_wheel(c, 10, 21, 5)
    draw_knobby_wheel(c, 37, 21, 5)
    # Extended front dirt-bike forks & handlebars (x=10..18, y=6..21)
    c.line(10, 21, 16, 7, ibu[5])
    c.line(11, 21, 17, 7, stl[3])
    # High front mud fender
    c.hline(7, 13, 14, cha[5])
    c.px(6, 15, cha[4])
    # Handlebars + handguards
    c.hline(14, 19, 6, kur[2])
    c.px(14, 6, cha[5])
    c.px(19, 5, ibu[6])
    # Round front headlight shell
    c.rect(12, 9, 14, 12, stl[3])

    # Rusted teardrop fuel tank (x=17..25, y=10..15) — clear 3/4 top highlight
    c.poly([(17, 13), (19, 10), (25, 11), (25, 15), (17, 15)], cha[4])
    c.hline(19, 24, 10, cha[6])
    c.hline(19, 23, 12, yel[4])  # faded yellow racing stripe
    # Patched leather saddle & rear luggage rack (x=25..39, y=12..16)
    c.rect(25, 13, 33, 15, wod[2])
    c.hline(26, 32, 13, wod[4])
    c.rect(34, 11, 40, 15, mid[2])  # saddlebag/bedroll on rear rack
    c.hline(35, 39, 11, mid[4])
    # Exposed finned engine block & upswept exhaust muffler
    c.rect(18, 15, 26, 21, stl[3])
    for fy in (16, 18, 20):
        c.hline(19, 25, fy, ibu[5])
    c.line(24, 21, 42, 17, ibu[5])
    c.hline(36, 43, 17, cha[4])

    # --- Foreground Bolted Scrap-Steel Sidecar Boat (x=14..36, y=15..27) ---
    # 3/4 Open Top Compartment of Sidecar loaded with jerrycans & rifle!
    c.poly([(14, 20), (19, 16), (34, 16), (35, 21), (14, 21)], kur[1])
    # Red & Olive jerrycans strapped inside sidecar
    c.rect(22, 13, 26, 19, red[3])
    c.hline(22, 26, 13, red[5])
    c.rect(28, 13, 32, 19, mid[3])
    c.hline(28, 32, 13, mid[5])
    # Long scavenger rifle resting diagonally forward out of sidecar nose!
    c.line(31, 17, 13, 12, stl[5])
    c.line(32, 17, 27, 16, ced[3])  # wooden rifle stock
    c.px(12, 12, ibu[7])

    # Sidecar riveted armored hull exterior (x=13..35, y=19..25)
    c.poly([(13, 21), (18, 19), (35, 19), (34, 25), (16, 25)], stl[3])
    c.hline(18, 34, 19, ibu[6])  # sidecar gunwale rim
    c.rect(20, 21, 27, 24, cha[3])  # welded rust patch plate
    for rx in range(17, 34, 4):
        c.px(rx, 20, ibu[7])
    # Foreground sidecar outboard wheel (cx=27, cy=25, r=4)
    draw_knobby_wheel(c, 27, 25, 4)

    c.outline_silhouette(ink)

    # Emissive bike headlight & sidecar marker lens after outline
    c.px(12, 10, yel[5])
    c.px(12, 11, R["white"][6])
    c.px(14, 21, red[4])
    return c


# ---------------------------------------------------------------------------
# 4. wl-w05-cnv-fue (3x3 = 48x48, Class B)
# Weathered steel wasteland fuel storage tank on timber blocks with hand-crank
# pump and rubber hose.
# ---------------------------------------------------------------------------
def make_cnv_fue() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(24.0, 43.0, 20.0, 3.0, R["ink"][1])

    # --- Heavy Timber Crib Blocks Supporting Tank (x=5..33, y=26..42) ---
    for tx in (7, 24):
        # 3/4 stacked railroad-tie timber piers
        c.rect(tx, 27, tx + 7, 41, wod[2])
        c.hline(tx, tx + 7, 27, ced[4])
        c.vline(tx, 27, 41, wod[4])
        c.hline(tx, tx + 7, 32, dwd[1])
        c.hline(tx, tx + 7, 33, ced[3])
        c.hline(tx, tx + 7, 37, dwd[1])
        # Steel cradle saddle strap on top of pier
        c.rect(tx - 1, 25, tx + 8, 27, stl[2])
    # Cross brace plank between timber piers
    c.rect(14, 34, 24, 37, wod[3])
    c.hline(14, 24, 34, ced[3])

    # --- Horizontal Cylindrical Rusted Steel Fuel Storage Tank (x=4..34, y=7..27) ---
    # Main cylinder body shaded from top-left bright steel/rust to bottom shadow
    for ty in range(8, 27):
        t = (ty - 8) / 18.0
        if t < 0.18:
            col = ibu[5]
        elif t < 0.38:
            col = ibu[6]
        elif t < 0.62:
            col = stl[3]
        elif t < 0.82:
            col = stl[2]
        else:
            col = kur[2]
        c.hline(7, 32, ty, col)
    # 3/4 Left rounded endcap dome (lit) & Right endcap
    c.ellipse(7, 17.5, 3.2, 9.2, ibu[4])
    c.ellipse(6.5, 17.0, 2.2, 7.5, ibu[6])
    c.ellipse(32, 17.5, 2.8, 9.2, stl[1])

    # Oxidized rust patches & weld rib bands encircling tank
    c.rect(11, 11, 18, 19, cha[4])
    c.hline(12, 17, 11, cha[6])
    c.rect(23, 18, 30, 24, cha[3])
    for wx in (13, 21, 28):
        c.vline(wx, 8, 26, stl[1])
        c.vline(wx + 1, 8, 25, ibu[5])

    # Faded red hazard stripe & yellow caution stencil along tank front
    c.rect(15, 15, 26, 20, red[2])
    c.hline(15, 26, 15, red[4])
    for sx in (17, 19, 22, 24):
        c.vline(sx, 17, 19, yel[5])

    # Top bolted filler manhole dome & pressure vent cap (x=17..23, y=4..8)
    c.rect(17, 5, 22, 8, stl[3])
    c.ellipse(19.5, 5.0, 3.0, 1.5, ibu[6])
    c.vline(26, 4, 8, cha[4])
    c.hline(25, 27, 4, cha[6])

    # --- Feed Pipe Leading Right to Hand-Crank Rotary Fuel Pump (x=32..43, y=13..43) ---
    c.hline(32, 37, 24, stl[3])
    c.hline(32, 37, 25, kur[2])
    # Concrete mounting pad & red cast-iron pump column
    c.rect(35, 39, 44, 42, R["concrete"][2])
    c.hline(35, 44, 39, R["concrete"][4])
    c.rect(37, 16, 42, 39, red[2])
    c.vline(37, 16, 39, red[4])
    # Circular white liter dial gauge at top of pump (cx=39.5, cy=14)
    c.ellipse(39.5, 13.5, 3.5, 3.5, red[3])
    c.ellipse(39.5, 13.5, 2.3, 2.3, wht[5])
    c.line(39, 14, 41, 12, red[3])  # gauge needle
    # Hand-crank rotary arm on front of pump
    c.hline(34, 38, 22, ibu[5])
    c.vline(34, 22, 25, wod[4])

    # Coiled dark rubber fuel hose looping down + brass nozzle + galvanized drip bucket
    c.line(42, 20, 45, 28, kur[1])
    c.line(45, 28, 43, 35, kur[2])
    c.line(43, 35, 41, 27, kur[1])
    c.line(44, 25, 45, 22, cha[6])  # brass fuel nozzle hooked on side
    # Metal drip bucket at base left of pump (x=29..34, y=36..42)
    c.rect(29, 37, 34, 42, stl[3])
    c.ellipse(31.5, 37.0, 2.6, 1.2, kur[0])
    c.px(31, 37, cha[3])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. wl-w05-cnv-tir (3x2 = 48x32, Class B)
# Stack of dusty treaded truck tires beside a rusted floor jack, lug wrench,
# and oil drip pan.
# ---------------------------------------------------------------------------
def make_cnv_tir() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    sol = R["soil"]

    # Ground contact shadow
    c.ellipse(23.5, 27.5, 19.5, 2.8, R["ink"][1])

    # --- Left: 3-High Stack of Heavy Treaded Truck Tires in 3/4 Top-Down (x=4..22, y=6..28) ---
    for i, ty in enumerate((21, 15, 9)):
        tx = 13 + (1 if i == 2 else 0)
        # Tire sidewall cylinder thickness (5px high)
        for dy in range(5, 0, -1):
            c.ellipse(tx, ty + dy, 8.2, 4.2, kur[1] if dy >= 4 else asp[2])
        # Lugged tread notches across front sidewall
        for lx in range(tx - 7, tx + 8, 2):
            c.vline(lx, ty + 2, ty + 4, kur[0] if (lx % 4 == 0) else asp[3])
        # 3/4 Top tire donut face + dusty desert tan scuffing
        c.ellipse(tx, ty, 8.2, 4.2, asp[3])
        c.ellipse(tx - 0.5, ty - 0.3, 7.2, 3.4, asp[4])
        c.px(tx - 5, ty + 1, sol[3])
        c.px(tx + 4, ty + 2, sol[2])
        # Hollow center wheel well / steel rim inside top tire
        c.ellipse(tx, ty, 4.2, 2.0, kur[0])
        if i == 2:
            c.ellipse(tx, ty + 0.5, 3.2, 1.4, cha[3])
            c.px(tx - 1, ty, ibu[5])

    # Fourth loose tire leaning diagonally against stack (x=19..26, y=12..26)
    c.ellipse(22.5, 19.0, 3.5, 6.8, asp[2])
    c.ellipse(22.0, 19.0, 2.5, 5.8, asp[4])
    c.ellipse(22.5, 19.0, 1.4, 3.2, kur[0])

    # --- Center-Right: Rusted Red Hydraulic Trolley Floor Jack (x=24..41, y=7..27) ---
    # Long angled steel pump handle rising to upper-right (x=34..43, y=5..19)
    c.line(33, 19, 42, 6, ibu[5])
    c.line(34, 19, 43, 6, stl[3])
    c.hline(41, 44, 6, red[4])  # red rubber T-grip
    # Jack chassis body & lifting saddle arm
    c.poly([(24, 23), (27, 19), (36, 18), (37, 24), (25, 25)], red[2])
    c.hline(26, 35, 19, red[4])
    # Raised steel saddle cup on left nose of jack
    c.line(32, 20, 26, 16, stl[4])
    c.ellipse(25.5, 15.5, 2.4, 1.2, ibu[6])
    # Small iron caster wheels on jack corners
    for wx, wy in ((25, 25), (35, 25)):
        c.rect(wx, wy, wx + 2, wy + 1, stl[4])

    # --- Foreground: Crossed 4-Way Lug Wrench & Dark Oil Drip Pan (y=21..29) ---
    # Galvanized rectangular oil drip pan filled with dark slick motor oil (x=33..44, y=22..28)
    c.poly([(34, 24), (37, 21), (45, 21), (43, 27), (34, 27)], ibu[4])
    c.poly([(35, 24), (37, 22), (44, 22), (42, 26), (35, 26)], kur[0])
    c.hline(37, 40, 23, stl[3])  # oily sheen highlight
    # Crossed steel 4-way lug wrench on ground in front (x=22..31, y=25..29)
    c.line(23, 28, 30, 25, ibu[6])
    c.line(24, 25, 29, 29, stl[4])
    c.px(29, 29, yel[4])  # shop rag corner

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. wl-w05-cnv-eng (2x3 = 32x48, Class B)
# Welded steel A-frame wasteland garage engine hoist suspending a grimy V8
# motor block.
# ---------------------------------------------------------------------------
def make_cnv_eng() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(16.0, 43.5, 13.0, 2.5, R["ink"][1])

    # --- 3/4 Base Skid Rails & Caster Legs of A-Frame Gantry (y=36..44) ---
    # Left & right splayed 3/4 base rails receding back-right
    c.line(3, 43, 8, 36, cha[3])
    c.line(4, 43, 9, 36, cha[5])
    c.line(24, 43, 28, 36, cha[3])
    c.line(25, 43, 29, 36, cha[4])
    # Caster wheels at 4 feet
    for fx, fy in ((3, 43), (8, 36), (24, 43), (28, 36)):
        c.rect(fx, fy, fx + 1, fy + 1, stl[4])

    # Oil drip pan on floor directly beneath suspended V8 block (x=11..21, y=38..43)
    c.poly([(11, 42), (13, 39), (22, 39), (20, 42)], stl[3])
    c.poly([(12, 41), (13, 40), (20, 40), (19, 41)], kur[0])
    c.px(15, 40, stl[2])

    # --- Welded Steel A-Frame Vertical Uprights & Top I-Beam (y=3..42) ---
    # Rear upright posts in 3/4 depth
    c.line(8, 36, 7, 7, stl[2])
    c.line(28, 36, 26, 7, stl[1])
    # Foreground A-frame uprights (rusted orange-brown heavy steel channel)
    c.line(4, 42, 5, 6, cha[5])
    c.line(5, 42, 6, 6, cha[3])
    c.line(24, 42, 24, 6, cha[4])
    c.line(25, 42, 25, 6, cha[2])
    # Corner gusset plates with yellow/dark hazard markings at top
    c.poly([(5, 8), (10, 8), (6, 13)], yel[4])
    c.poly([(24, 8), (20, 8), (24, 13)], cha[4])

    # Overhead I-Beam Gantry Crossbar (x=3..28, y=3..8) — clear 3/4 top flange!
    c.rect(3, 4, 28, 7, cha[3])
    c.hline(3, 28, 4, cha[6])
    c.hline(3, 28, 5, cha[4])
    c.hline(3, 28, 7, kur[2])

    # Chain hoist trolley block & hanging iron chains (x=13..19, y=6..18)
    c.rect(13, 6, 18, 10, red[3])
    c.hline(13, 18, 6, red[5])
    # Hand pull-chain loop dangling down right side of hoist
    for cy in range(10, 29, 2):
        c.px(21, cy, ibu[4])
        c.px(21, cy + 1, stl[2])
    # Main load chains V-slinging down to V8 engine lifting hooks
    c.line(15, 10, 12, 18, ibu[6])
    c.line(16, 10, 19, 18, ibu[5])

    # --- Suspended Grimy V8 Engine Block (x=9..22, y=16..34) ---
    # Round chrome/red carburetor air cleaner atop intake manifold (3/4 top plane!)
    c.ellipse(15.5, 18.0, 4.0, 2.0, ibu[6])
    c.ellipse(15.5, 19.0, 3.8, 1.5, red[3])
    # Left & Right angled V8 cylinder-head valve covers (x=9..14 & x=17..22)
    c.poly([(9, 21), (13, 19), (14, 23), (9, 25)], cha[5])   # rusted orange valve cover
    c.hline(10, 13, 20, cha[6])
    c.poly([(17, 19), (22, 21), (22, 25), (17, 23)], cha[4])
    # Cast-iron V8 block core, oil sump pan & front serpentine pulley assembly (y=22..33)
    c.rect(10, 23, 21, 31, stl[2])
    c.rect(12, 31, 19, 33, kur[2])  # oil pan bottom
    # Exhaust header pipes on sides
    for hx in (9, 11, 20, 22):
        c.vline(hx, 24, 28, cha[3])
    # Front crankshaft & alternator belt pulleys + fan blades on front face!
    c.ellipse(15, 29, 2.4, 2.4, ibu[5])
    c.ellipse(13, 25, 1.6, 1.6, stl[4])
    c.ellipse(18, 25, 1.6, 1.6, stl[4])
    c.line(13, 25, 15, 29, kur[0])
    c.line(18, 25, 15, 29, kur[0])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. wl-w05-cnv-wld (2x2 = 32x32, Class B)
# Two-wheel scrap cart strapping rusted oxy-acetylene welding tanks, coiled
# hose, and welder mask.
# ---------------------------------------------------------------------------
def make_cnv_wld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    tel = R["teal"]
    grn = R["green"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 28.0, 11.5, 2.2, R["ink"][1])

    # Far cart wheel peeking left-back
    c.ellipse(8, 23, 3.8, 3.8, kur[2])

    # Scrap steel cart tray & tubular push handle (x=7..25, y=9..27)
    c.line(21, 24, 25, 11, stl[4])
    c.hline(23, 27, 11, cha[5])  # push handle bar
    c.poly([(7, 25), (10, 22), (23, 22), (21, 26)], stl[3])
    c.hline(8, 21, 26, cha[3])

    # --- Twin Strapped Gas Cylinders (Tall Green/Teal Oxygen + Shorter Red Acetylene) ---
    # Left: Tall oxidized teal-green oxygen cylinder (x=9..14, y=4..25)
    c.rect(9, 7, 14, 25, tel[2])
    c.vline(10, 7, 25, tel[4])
    c.vline(11, 7, 25, tel[3])
    c.vline(14, 7, 25, tel[1])
    c.ellipse(11.5, 7.0, 2.6, 1.8, tel[4])
    # Brass top valve + twin round pressure regulator gauges (y=3..6)
    c.vline(11, 4, 6, cha[6])
    c.rect(9, 3, 10, 4, wht[5])
    c.rect(13, 3, 14, 4, wht[5])

    # Right: Shorter rust-crimson acetylene cylinder (x=15..20, y=9..25)
    c.rect(15, 11, 20, 25, red[2])
    c.vline(16, 11, 25, red[4])
    c.vline(17, 11, 25, red[3])
    c.ellipse(17.5, 11.0, 2.6, 1.8, red[4])
    c.vline(17, 8, 10, cha[6])
    c.rect(18, 7, 19, 8, yel[5])  # brass regulator gauge

    # Heavy steel retaining chain strapping both tanks at mid-height (y=16..17)
    for cx_i in range(9, 21):
        c.px(cx_i, 16, ibu[6] if cx_i % 2 == 0 else stl[2])

    # Coiled red & dark oxy-acetylene twin hoses hanging on right hook + brass torch!
    c.ellipse_ring(23.5, 17.5, 3.0, 4.0, red[3], steps=32)
    c.ellipse_ring(23.0, 18.0, 2.2, 3.2, grn[3], steps=24)
    c.line(25, 15, 28, 13, cha[6])  # brass cutting torch tip
    c.px(28, 12, ibu[7])

    # Dark flip-front welder's helmet resting on lower front tray (x=9..15, y=20..26)
    c.ellipse(12.0, 23.0, 3.2, 3.0, kur[2])
    c.ellipse(11.5, 22.0, 2.4, 2.0, stl[3])
    c.rect(10, 22, 13, 23, grn[1])  # dark green shade-10 welding visor glass
    c.px(10, 22, grn[4])

    # Foreground spoked iron cart wheel on right (cx=21, cy=25, r=4)
    c.ellipse(21, 25, 4.2, 4.2, kur[1])
    c.ellipse(21, 25, 3.0, 3.0, stl[3])
    c.px(21, 25, cha[5])
    c.px(20, 23, ibu[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. wl-w05-cnv-bar (3x2 = 48x32, Class B)
# Makeshift wasteland checkpoint barrier built from welded road signs,
# barbed wire, and sandbags.
# ---------------------------------------------------------------------------
def make_cnv_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    blu = R["blue"]
    wod = R["wood"]
    ced = R["cedar"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(24.0, 27.5, 20.5, 2.6, R["ink"][1])

    # Rear angled steel sawhorse legs in 3/4 depth
    c.line(10, 10, 14, 25, cha[2])
    c.line(37, 10, 41, 25, cha[2])

    # --- Base Sandbag Ballast Piles Left & Right (y=20..28) ---
    for bx in (5, 13, 29, 36):
        c.ellipse(bx + 3.0, 25.5, 4.2, 2.2, yel[2])
        c.ellipse(bx + 3.0, 24.8, 3.5, 1.6, yel[3])
        c.hline(bx + 1, bx + 4, 24, yel[4])
    # Second tier sandbags on ends
    for bx in (8, 33):
        c.ellipse(bx + 3.0, 22.8, 3.8, 1.9, yel[3])
        c.hline(bx + 1, bx + 4, 22, yel[4])

    # --- Foreground Welded Rebar A-Frame Legs & Cross Planks (x=5..43, y=8..27) ---
    c.line(9, 9, 5, 27, cha[5])
    c.line(10, 9, 6, 27, cha[3])
    c.line(38, 9, 42, 27, cha[5])
    c.line(39, 9, 43, 27, cha[3])

    # Horizontal weathered timber & angle-iron barrier rails (y=10..21)
    c.rect(4, 10, 43, 14, wod[3])
    c.hline(4, 43, 10, ced[4])  # 3/4 top plank plane
    c.rect(5, 17, 42, 20, stl[2])
    c.hline(5, 42, 17, ibu[5])

    # --- Welded Salvaged Road Signs Plated Across Barrier Front ---
    # 1) Left: Red octagonal STOP sign bolted slightly tilted (x=10..19, y=9..18)
    c.poly([(12, 9), (17, 9), (19, 11), (19, 16), (17, 18), (12, 18), (10, 16), (10, 11)], wht[5])
    c.poly([(12, 10), (17, 10), (18, 11), (18, 16), (17, 17), (12, 17), (11, 16), (11, 11)], red[3])
    c.hline(12, 17, 13, wht[6])  # crisp white 'STOP' glyph pixels
    c.px(13, 14, wht[5])
    c.px(16, 14, wht[5])

    # 2) Center: Yellow-amber diamond hazard warning sign (x=21..30, y=9..19)
    c.poly([(25.5, 8.5), (30.5, 13.5), (25.5, 18.5), (20.5, 13.5)], cha[6])
    c.poly([(25.5, 10.0), (29.0, 13.5), (25.5, 17.0), (22.0, 13.5)], R["aka"][7])
    c.vline(25, 11, 14, kur[0])  # '!' hazard symbol
    c.px(25, 16, kur[0])

    # 3) Right: Dented blue interstate highway shield patch (x=31..39, y=11..19)
    c.rect(32, 11, 38, 18, blu[3])
    c.hline(32, 38, 11, red[3])
    c.hline(33, 37, 14, wht[5])
    c.px(35, 16, wht[5])

    # --- Coiled Razor / Barbed Wire Strung Along Top Crest (x=6..41, y=5..10) ---
    for wx in range(7, 41, 4):
        c.ellipse_ring(wx + 1.5, 7.5, 2.2, 2.5, stl[4], steps=18)
        c.px(wx + 1, 5, ibu[7])  # razor barb glint
        c.px(wx + 3, 7, cha[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. wl-w05-cnv-sgn (2x3 = 32x48, Class B)
# Tall welded-scrap wasteland garage signpost topped with a rusted wheel rim
# and painted wrench icon.
# ---------------------------------------------------------------------------
def make_cnv_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    asp = R["asphalt"]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 44.0, 11.0, 2.5, R["ink"][1])

    # --- Concrete-Filled Truck Tire Weighted Base (x=6..24, y=37..44) ---
    c.ellipse(15.0, 41.5, 8.5, 3.0, asp[2])
    c.ellipse(15.0, 39.5, 8.5, 3.0, asp[3])
    for lx in range(8, 23, 3):
        c.vline(lx, 40, 42, kur[1])
    c.ellipse(15.0, 39.2, 5.2, 1.8, con[4])  # poured concrete core top plane

    # --- Tall Welded I-Beam Mast & Cantilever Sign Arm (x=12..28, y=16..40) ---
    c.rect(13, 16, 16, 39, cha[3])
    c.vline(13, 16, 39, cha[5])
    c.vline(14, 16, 39, stl[3])
    # Diagonal welded rebar brace at foot
    c.line(13, 33, 9, 39, stl[4])
    c.line(16, 33, 20, 39, cha[4])

    # Horizontal exhaust-pipe crossarm projecting right (x=6..28, y=18..20)
    c.rect(6, 18, 28, 19, stl[3])
    c.hline(6, 28, 18, ibu[6])
    c.line(16, 14, 24, 18, cha[5])  # top diagonal guy-rod

    # --- Top Rusted Spoked Wheel-Rim Medallion with Bleached Skull (cx=15, cy=9, r=6) ---
    c.ellipse(15.0, 9.5, 6.2, 6.2, cha[3])
    c.ellipse(15.0, 9.5, 4.6, 4.6, kur[0])
    c.ellipse_ring(15.0, 9.5, 5.6, 5.6, cha[5], steps=36)
    # Wheel spokes behind skull
    c.hline(10, 20, 9, stl[3])
    c.vline(15, 4, 14, stl[3])
    # Bleached bone skull welded to center of wheel hub
    c.rect(13, 7, 17, 10, yel[5])
    c.hline(14, 16, 6, wht[6])
    c.rect(14, 11, 16, 12, yel[4])  # jaw teeth
    c.px(14, 9, kur[0])  # left eye socket
    c.px(16, 9, kur[0])  # right eye socket

    # --- Hanging Corrugated Steel Garage Signboard with Painted Wrench Icon (x=6..28, y=21..32) ---
    # Two short hanging chains
    c.vline(9, 20, 22, ibu[5])
    c.vline(25, 20, 22, ibu[5])
    # Dented rust-red & slate sign plate with 3/4 top edge bevel
    c.rect(6, 22, 28, 32, red[2])
    c.hline(6, 28, 22, ibu[6])
    c.frame(7, 23, 27, 31, cha[5])
    # Bold crisp horizontal/diagonal open-end wrench icon in cream-white!
    c.line(12, 29, 22, 25, wht[6])
    c.line(12, 30, 22, 26, yel[4])
    # Open C-jaws on both ends of wrench
    c.rect(9, 28, 12, 30, wht[6])
    c.px(9, 29, red[2])
    c.rect(22, 24, 25, 26, wht[6])
    c.px(25, 25, red[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. wl-w05-cnv-oil (3x2 = 48x32, Class B, decal=True)
# Flat dark spilled motor-oil slick and dusty tire skid tracks across cracked
# wasteland concrete.
# ---------------------------------------------------------------------------
def make_cnv_oil() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — flat ground decal (NO outline_silhouette box!)
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    til = R["tile"]
    sol = R["soil"]
    cha = R["cha"]

    # 1) Twin Diagonal Dusty Knobby Tire Skid Tracks Crossing Floor
    for offset_y in (0, 9):
        for step in range(42):
            tx = 3 + step
            ty = int(round(5 + offset_y + step * 0.34))
            # Outer dusty rubber track smear (3px wide)
            c.px(tx, ty - 1, sol[2])
            c.px(tx, ty, asp[1])
            c.px(tx, ty + 1, asp[2])
            # Knobby chevron lug stamps every 3px
            if step % 3 == 0:
                c.px(tx, ty - 1, kur[1])
                c.px(tx, ty + 1, kur[1])
            elif step % 3 == 1:
                c.px(tx, ty, kur[0])

    # 2) Irregular Multi-Lobed Viscous Motor-Oil Slick Puddle in Center
    lobes = [
        (22.0, 16.5, 11.5, 6.2),
        (14.5, 18.5, 6.5, 4.0),
        (30.5, 14.5, 6.2, 3.8),
        (26.0, 20.5, 5.5, 3.0),
        (18.0, 12.0, 4.8, 2.6),
    ]
    # Outer greasy stained concrete ring
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx + 1.0, ry + 0.8, asp[1])
    # Main dark viscous oil body
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, kur[0])
    # Deep thickest oil core
    c.ellipse(22.0, 16.5, 8.2, 4.0, ink[0])
    c.ellipse(15.0, 18.5, 4.2, 2.2, ink[0])

    # Subtle Petrochemical Rainbow/Blue-Steel Iridescent Oil Swirl Sheen
    c.hline(17, 23, 14, til[1])
    c.hline(19, 25, 15, til[2])
    c.px(21, 15, stl[4])
    c.px(22, 15, til[4])
    c.hline(25, 29, 18, cha[2])
    c.px(14, 17, til[2])
    c.px(15, 17, stl[3])

    # Satellite oil droplets & splatters around puddle
    for dx, dy, r in ((7, 14, 1.3), (36, 11, 1.5), (38, 22, 1.4), (10, 24, 1.6), (33, 24, 1.1)):
        c.ellipse(dx, dy, r, r * 0.7, kur[0])
        c.px(int(dx), int(dy), ink[0])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w05-cnv-bgy", 4, 2, "Class B", make_cnv_bgy),
    ("wl-w05-cnv-trk", 5, 3, "Class C", make_cnv_trk),
    ("wl-w05-cnv-mtr", 3, 2, "Class B", make_cnv_mtr),
    ("wl-w05-cnv-fue", 3, 3, "Class B", make_cnv_fue),
    ("wl-w05-cnv-tir", 3, 2, "Class B", make_cnv_tir),
    ("wl-w05-cnv-eng", 2, 3, "Class B", make_cnv_eng),
    ("wl-w05-cnv-wld", 2, 2, "Class B", make_cnv_wld),
    ("wl-w05-cnv-bar", 3, 2, "Class B", make_cnv_bar),
    ("wl-w05-cnv-sgn", 2, 3, "Class B", make_cnv_sgn),
    ("wl-w05-cnv-oil", 3, 2, "Class B (decal)", make_cnv_oil),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 352, 410
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WL05 Wasteland Ruins - Batch wl05_b01 Armed Convoy Vehicles, Fuel Tank & Garage Pit (4x QA | wasteland-ruins.json)",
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
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 310
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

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
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 43, 52, 255), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w05-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(164, 174, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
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

    verify_against_catalog("wl05_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
