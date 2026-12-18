#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Cyberpunk City batch cp03_b05.

World: cyberpunk_city / Wave: cp03_slum_transit_vehicles / Batch: cp03_b05
Title: 물류 항만·컨테이너 야드·자동 크레인 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + neon accents)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if ((x - cx) / max(rx, 0.1)) ** 2 + ((y - cy) / max(ry, 0.1)) ** 2 <= 1.0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_iso_casting(c: Canvas, x: int, y: int, light: bool = True) -> None:
    """Draw a 4x3 ISO container corner twist-lock casting."""
    stl = R["steel"]
    kur = R["kuro"]
    c.rect(x, y, x + 3, y + 2, stl[4] if light else stl[2])
    c.hline(x, x + 3, y, stl[5] if light else stl[3])
    c.hline(x, x + 3, y + 2, stl[1])
    c.rect(x + 1, y + 1, x + 2, y + 1, kur[0])


# ---------------------------------------------------------------------------
# 1. cp-w03-prt-cnt-b (4x3 = 64x48, Class A)
# Corrugated dark-blue shipping container stamped with crisp corporate serial markings.
# ---------------------------------------------------------------------------
def make_prt_cnt_b() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    blu = R["blue"]
    nav = R["navy"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    gls = R["glass"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow strip (bottom-right bias from top-left light)
    c.rect(3, 45, 62, 46, kur[0])
    c.hline(4, 62, 46, asp[0])
    c.vline(62, 19, 45, asp[0])

    # Outer dark indigo-slate container silhouette (x=2..61, y=3..45)
    c.rect(2, 3, 61, 45, nav[0])

    # --- 1) 3/4 Top Roof Plane (y=3..18, 16px deep visible horizontal roof) ---
    c.rect(3, 4, 60, 17, nav[2])
    # Top longitudinal perimeter frame rails
    c.hline(3, 60, 3, ink[0])
    c.hline(6, 57, 4, blu[4])
    c.hline(6, 57, 5, blu[3])
    c.hline(6, 57, 17, nav[1])
    c.vline(2, 3, 18, ink[0])
    c.vline(61, 3, 18, ink[0])
    c.vline(3, 5, 17, blu[3])
    c.vline(60, 5, 17, nav[1])

    # Transverse roof corrugation ribs (x=6..57, y=6..16)
    for x in range(6, 58):
        phase = (x - 6) % 4
        if phase == 0:
            c.vline(x, 6, 16, blu[4])  # sunlit left ridge shoulder
            c.px(x, 6, blu[5])
        elif phase == 1:
            c.vline(x, 6, 16, blu[3])  # ridge crown
        elif phase == 2:
            c.vline(x, 6, 16, nav[2])  # right slope
        else:
            c.vline(x, 6, 16, nav[1])  # trough shadow

    # Aerial drone-ID stencil patch on roof (x=15..35, y=8..14)
    c.rect(15, 8, 35, 14, nav[1])
    c.frame(15, 8, 35, 14, blu[2])
    # Crisp roof ID glyph blocks "MC-08"
    # M
    c.vline(17, 9, 13, cwh[4])
    c.vline(21, 9, 13, cwh[4])
    c.px(18, 10, cwh[4])
    c.px(19, 11, cwh[4])
    c.px(20, 10, cwh[4])
    # C
    c.vline(23, 9, 13, cwh[4])
    c.hline(24, 25, 9, cwh[4])
    c.hline(24, 25, 13, cwh[4])
    # -
    c.hline(27, 28, 11, gls[5])
    # 0
    c.frame(30, 9, 32, 13, cwh[4])
    c.px(33, 9, gls[5])
    c.px(33, 13, gls[5])

    # Active GPS / RFID roof transponder pod (x=47..53, y=8..13)
    c.rect(47, 8, 53, 13, kur[1])
    c.rect(48, 9, 52, 12, stl[2])
    c.hline(48, 52, 9, stl[4])
    c.rect(49, 10, 50, 11, gls[6])
    c.px(51, 10, tea[4])

    # Roof ISO corner castings (all 4 corners of the 3/4 top face)
    draw_iso_casting(c, 2, 3, light=True)
    draw_iso_casting(c, 58, 3, light=True)
    draw_iso_casting(c, 2, 16, light=True)
    draw_iso_casting(c, 58, 16, light=False)

    # --- 2) Front Structural Header, Sill & Forklift Pockets (y=18..45) ---
    # Bright chiseled front roof eaves edge (y=18..20)
    c.hline(6, 57, 18, blu[5])
    c.hline(6, 57, 19, blu[3])
    c.hline(3, 60, 20, nav[0])

    # Left vertical corner post (x=2..5, y=19..43) & Right door-end post (x=54..61, y=19..43)
    c.rect(3, 21, 5, 42, blu[2])
    c.vline(3, 21, 42, blu[4])
    c.vline(5, 21, 42, nav[1])

    # Corrugated front side wall (x=6..53, y=21..42)
    for x in range(6, 54):
        phase = (x - 6) % 4
        if phase == 0:
            col_hi, col_lo = blu[4], blu[3]
        elif phase == 1:
            col_hi, col_lo = blu[3], blu[2]
        elif phase == 2:
            col_hi, col_lo = nav[2], nav[1]
        else:
            col_hi, col_lo = nav[1], nav[0]
        c.vline(x, 21, 33, col_hi)
        c.vline(x, 34, 42, col_lo)
        # Top under-eave cast shadow row y=21
        c.px(x, 21, nav[0] if phase in (2, 3) else nav[1])

    # Heavy bottom chassis sill rail & forklift pockets (y=42..45)
    c.rect(3, 42, 60, 44, nav[1])
    c.hline(3, 60, 42, blu[2])
    c.hline(2, 61, 45, ink[0])
    draw_iso_casting(c, 2, 42, light=False)
    draw_iso_casting(c, 58, 42, light=False)

    # Dual reinforced forklift pockets (x=18..25 and x=36..43, y=42..44)
    for fx in (18, 36):
        c.rect(fx, 42, fx + 7, 44, stl[2])
        c.hline(fx, fx + 7, 42, stl[4])
        c.rect(fx + 1, 43, fx + 6, 44, kur[0])

    # --- 3) Right-End Locking Bar Assembly & Smart Seal (x=54..60, y=21..41) ---
    c.rect(54, 21, 60, 41, nav[1])
    c.vline(54, 21, 41, nav[0])
    # Two galvanized vertical locking bars
    for lx in (56, 59):
        c.vline(lx, 21, 41, stl[5])
        c.px(lx, 22, stl[6])
        c.px(lx, 40, stl[3])
        # Cam keepers & hinge brackets
        for hy in (23, 31, 39):
            c.hline(lx - 1, lx, hy, stl[3])
    # Glowing amber electronic customs bolt-seal on locking handle
    c.rect(55, 33, 58, 35, kur[1])
    c.px(56, 34, yel[5])
    c.px(57, 34, org[4])

    # --- 4) Stamped Megacorp Emblem Plate & ISO Serial Block ---
    # Welded flat corporate logo plate (x=9..33, y=24..35)
    c.rect(9, 24, 33, 35, nav[0])
    c.rect(10, 25, 32, 34, nav[1])
    c.hline(10, 32, 25, blu[3])
    c.vline(10, 25, 34, blu[3])

    # Neon-cyan corporate hex/chevron emblem on left of plate (x=12..18, y=27..32)
    c.hline(13, 17, 27, gls[5])
    c.hline(13, 17, 32, tea[4])
    c.vline(12, 28, 31, gls[6])
    c.vline(18, 28, 31, gls[4])
    c.rect(14, 29, 16, 30, whi[6])
    c.px(15, 28, gls[6])

    # Crisp pixel lettering "KRONOS" / megacorp logotype + cyan underline (x=20..30)
    for gx in (20, 23, 26, 29):
        c.vline(gx, 27, 30, whi[6])
    c.px(21, 28, cwh[4])
    c.px(21, 29, whi[5])
    c.px(24, 27, whi[6])
    c.px(24, 29, cwh[4])
    c.vline(27, 27, 30, cwh[4])
    c.px(30, 27, whi[6])
    c.px(30, 30, whi[6])
    c.hline(20, 30, 32, gls[5])
    c.hline(20, 26, 33, blu[4])

    # Upper-right ISO serial stencil block ("KRNU 804219 [6]" + "42G1", x=37..51, y=23..32)
    c.rect(37, 23, 51, 31, nav[1])
    # Owner code + serial digits
    for sx in (38, 40, 42, 45, 47, 49):
        c.vline(sx, 24, 26, whi[5])
    # Boxed check-digit [6]
    c.frame(50, 23, 52, 27, gls[5])
    c.px(51, 25, whi[6])
    # Size/type code row + weight data lines
    c.hline(38, 41, 28, yel[4])
    c.hline(43, 48, 28, cwh[3])
    c.hline(38, 46, 30, cwh[2])

    # Smart telemetry beacon strip on lower right panel (x=38..45, y=35..38)
    c.rect(38, 35, 45, 38, kur[1])
    c.px(39, 36, gls[6])
    c.px(40, 36, tea[4])
    c.hline(42, 44, 36, org[4])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w03-prt-cnt-o (4x3 = 64x48, Class A)
# Industrial safety-orange refrigerated cargo container with front cooling unit.
# ---------------------------------------------------------------------------
def make_prt_cnt_o() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    roo = R["rooftile"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    blu = R["blue"]
    pnk = R["pink"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 45, 62, 46, kur[0])
    c.hline(4, 62, 46, asp[0])
    c.vline(62, 19, 45, asp[0])

    # Outer container silhouette (x=2..61, y=3..45)
    c.rect(2, 3, 61, 45, kur[0])

    # --- 1) 3/4 Top Roof Plane (y=3..18) ---
    # Left Integrated Reefer Machinery Roof (x=3..20, y=4..17)
    c.rect(3, 4, 20, 17, stl[2])
    c.hline(6, 20, 4, stl[4])
    c.vline(3, 4, 17, stl[4])
    c.vline(20, 4, 17, kur[1])
    # Top exhaust fan vent & cryo coolant pipes
    c.rect(6, 6, 13, 13, kur[1])
    c.ellipse(9.5, 9.5, 3.2, 3.0, kur[0])
    c.px(9, 8, stl[4])
    c.px(10, 11, stl[3])
    c.px(8, 10, stl[3])
    c.px(11, 9, stl[4])
    # Braided copper/amber refrigerant manifold lines & glowing cryo beacon
    c.vline(16, 6, 15, org[3])
    c.vline(17, 6, 15, yel[4])
    c.rect(14, 14, 18, 16, kur[1])
    c.rect(15, 15, 16, 15, gls[6])

    # Right Insulated Safety-Orange Cargo Roof (x=21..60, y=4..17)
    c.rect(21, 4, 60, 17, org[3])
    c.hline(21, 57, 4, org[5])
    c.hline(21, 57, 5, org[4])
    c.hline(21, 57, 17, org[2])
    # Insulated thermal roof seam joints every 6px
    for rx in range(26, 57, 6):
        c.vline(rx, 5, 16, org[2])
        c.vline(rx + 1, 5, 16, org[4])

    # White solar-reflective cryo roof strip & hazmat diamond (x=28..52, y=8..13)
    c.rect(28, 8, 52, 13, cwh[4])
    c.hline(28, 52, 8, whi[6])
    c.hline(28, 52, 13, cwh[2])
    # Roof hazmat diamond stencil
    c.px(33, 9, red[3])
    c.hline(32, 34, 10, red[4])
    c.hline(32, 34, 11, yel[4])
    c.px(33, 12, yel[4])
    # Stenciled "CRYO-2" roof code
    for tx in (38, 41, 44, 47, 50):
        c.vline(tx, 9, 12, kur[2])
    c.hline(38, 39, 9, kur[2])
    c.hline(47, 48, 11, org[3])

    # Roof ISO corner castings
    draw_iso_casting(c, 2, 3, light=True)
    draw_iso_casting(c, 58, 3, light=True)
    draw_iso_casting(c, 2, 16, light=True)
    draw_iso_casting(c, 58, 16, light=False)

    # --- 2) Front Reefer Cooling Unit Housing (x=3..20, y=19..42) ---
    c.hline(3, 20, 18, stl[5])
    c.rect(3, 19, 20, 42, kur[2])
    c.frame(3, 19, 20, 42, stl[2])
    c.vline(20, 19, 42, kur[0])

    # Large circular condenser fan grille (x=5..13, y=21..30)
    c.rect(5, 21, 13, 30, kur[1])
    c.ellipse(9.0, 25.5, 4.0, 4.0, kur[0])
    # Fan blades & center hub
    c.hline(6, 12, 25, stl[2])
    c.vline(9, 22, 29, stl[2])
    c.px(7, 23, stl[3])
    c.px(11, 28, stl[3])
    c.px(11, 23, stl[3])
    c.px(7, 28, stl[3])
    c.rect(8, 25, 9, 26, stl[5])
    # Protective wire louver bars across fan
    for gy in (23, 25, 27, 29):
        c.hline(5, 13, gy, kur[2])
    c.rect(8, 25, 9, 26, stl[5])

    # Digital Cryo-Controller & Neon Temp Readout (x=14..19, y=21..30)
    c.rect(14, 21, 19, 30, kur[0])
    c.rect(15, 22, 18, 25, gls[1])
    # Glowing "-24C" cyan readout pixels
    c.hline(15, 18, 23, gls[6])
    c.px(16, 24, whi[6])
    c.px(18, 24, tea[5])
    # Status LEDs (green OK, amber defrost, magenta link)
    c.px(15, 27, grn[4])
    c.px(17, 27, yel[5])
    c.px(18, 27, pnk[4])
    c.hline(15, 18, 29, stl[3])

    # Lower compressor bay, coiled high-voltage power cord & drain pipes (x=5..19, y=32..41)
    c.rect(5, 32, 19, 41, kur[1])
    for vy in (33, 35, 37):
        c.hline(6, 12, vy, stl[2])
    # Coiled yellow/magenta shore-power plug & cable
    c.rect(14, 33, 18, 38, yel[4])
    c.rect(15, 34, 17, 37, kur[0])
    c.px(18, 39, pnk[4])
    c.px(17, 40, red[4])

    # --- 3) Front Safety-Orange Insulated Hazmat Cargo Body (x=21..60, y=18..42) ---
    c.hline(21, 57, 18, yel[5])     # bright top-left lit front eave edge
    c.hline(21, 57, 19, org[4])
    c.hline(21, 60, 20, roo[2])

    # Smooth-clad insulated reefer panels (6px wide vertical sandwich panels)
    for x in range(21, 55):
        rel = (x - 21) % 6
        if rel == 0:
            c.vline(x, 21, 38, org[1])  # crisp panel gasket seam
        elif rel == 1:
            c.vline(x, 21, 33, org[4])  # lit bevel next to seam
            c.vline(x, 34, 38, org[3])
        else:
            c.vline(x, 21, 31, org[3])
            c.vline(x, 32, 38, org[2])
        c.px(x, 21, org[2] if rel > 0 else roo[1])

    # Right stainless steel door-frame & dual cam-lock bars (x=55..60, y=21..41)
    c.rect(55, 21, 60, 41, org[2])
    c.vline(55, 21, 41, roo[1])
    for lx in (57, 59):
        c.vline(lx, 21, 41, stl[5])
        c.px(lx, 22, whi[6])
        for hy in (24, 31, 38):
            c.px(lx - 1, hy, stl[3])

    # High-vis Black & Yellow Hazard Chevron Band along lower wall skirt (x=21..54, y=39..41)
    for x in range(21, 55):
        for y in range(39, 42):
            stripe = ((x + (y - 39)) // 3) % 2 == 0
            c.px(x, y, yel[4] if stripe else kur[1])
    c.hline(21, 54, 38, kur[0])

    # Bottom heavy steel chassis rail & forklift pockets (y=42..45)
    c.rect(3, 42, 60, 44, kur[2])
    c.hline(3, 60, 42, stl[3])
    c.hline(2, 61, 45, ink[0])
    draw_iso_casting(c, 2, 42, light=False)
    draw_iso_casting(c, 58, 42, light=False)
    for fx in (23, 41):
        c.rect(fx, 42, fx + 7, 44, stl[3])
        c.rect(fx + 1, 43, fx + 6, 44, kur[0])

    # --- 4) NFPA Hazmat Diamond Placard & Serial Stencils on Orange Wall ---
    # 4-color NFPA Hazmat Diamond (center x=29, y=28; span x=25..33, y=24..32)
    c.rect(25, 24, 33, 32, kur[0])
    c.rect(26, 25, 32, 31, whi[6])
    # Top quadrant: Red flammability
    c.rect(28, 25, 30, 27, red[4])
    # Left quadrant: Blue health/cryo
    c.rect(26, 27, 28, 29, blu[3])
    # Right quadrant: Yellow reactivity
    c.rect(30, 27, 32, 29, yel[5])
    # Bottom quadrant: White special hazard
    c.rect(28, 29, 30, 31, whi[6])
    c.px(29, 28, kur[0])

    # Stenciled white/dark placard & serial block (x=36..52, y=23..35)
    c.rect(36, 23, 52, 30, kur[1])
    c.frame(36, 23, 52, 30, cwh[4])
    # "HZOU 319044" + orange bio/cryo warning bar
    for sx in (38, 40, 42, 45, 47, 49, 51):
        c.vline(sx, 25, 27, whi[6])
    c.hline(38, 44, 28, yel[5])
    c.hline(46, 51, 28, gls[5])

    # Lower telemetry / cryo pressure gauge pod (x=36..44, y=32..36)
    c.rect(36, 32, 44, 36, kur[1])
    c.rect(37, 33, 39, 35, gls[5])
    c.px(38, 34, whi[6])
    c.hline(41, 43, 33, grn[4])
    c.hline(41, 43, 35, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w03-prt-pal (2x2 = 32x32, Class A)
# Shrink-wrapped stack of high-tech polymer freight boxes on a composite pallet.
# ---------------------------------------------------------------------------
def make_prt_pal() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    til = R["tile"]
    blu = R["blue"]
    nav = R["navy"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    gls = R["glass"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 30, 30, kur[0])
    c.hline(4, 30, 30, asp[0])

    # --- 1) Heavy Composite Smart Pallet Base (x=2..29, y=22..29) ---
    c.rect(2, 22, 29, 29, kur[0])
    # Visible 3/4 pallet top deck edge (y=22..24)
    c.hline(3, 28, 22, til[4])
    c.hline(3, 28, 23, til[3])
    c.hline(3, 28, 24, kur[2])
    # Front pallet deck stringer & 3 block feet + 2 dark forklift tunnels (y=25..28)
    c.hline(3, 28, 25, til[2])
    c.hline(3, 28, 28, til[1])
    # Left foot (x=3..7), Center smart-block (x=13..18), Right foot (x=24..28)
    for bx0, bx1 in ((3, 7), (13, 18), (24, 28)):
        c.rect(bx0, 26, bx1, 28, til[2])
        c.vline(bx0, 26, 28, til[3])
    # Forklift entry openings (x=8..12, x=19..23)
    c.rect(8, 26, 12, 28, ink[0])
    c.rect(19, 26, 23, 28, ink[0])
    # Glowing amber RFID transponder embedded in center pallet block
    c.rect(15, 26, 16, 27, org[4])
    c.px(15, 26, yel[5])

    # --- 2) Tiered Polymer Freight Boxes (x=3..28, y=3..23) ---
    # Lower-Left Dark Navy Polymer Case (x=3..15, y=13..23)
    c.rect(3, 13, 15, 23, kur[0])
    c.rect(4, 14, 14, 22, nav[2])
    c.hline(4, 14, 14, blu[3])
    c.vline(4, 14, 22, blu[3])
    # Molded structural ribs & orange latch
    c.rect(6, 16, 8, 21, nav[1])
    c.rect(10, 16, 12, 21, nav[1])
    c.rect(8, 15, 10, 16, org[4])

    # Lower-Right Industrial Tan/Cream Freight Case (x=15..28, y=13..23)
    c.rect(15, 13, 28, 23, kur[0])
    c.rect(16, 14, 27, 22, crm[3])
    c.hline(16, 27, 14, crm[5])
    c.hline(16, 27, 22, crm[1])
    # Barcode label & dark recessed handle
    c.rect(18, 16, 22, 18, whi[6])
    c.px(19, 17, kur[1])
    c.px(21, 17, kur[1])
    c.rect(24, 16, 26, 17, kur[1])
    c.px(25, 20, tea[4])

    # Upper-Left Tall Tech Crate (x=4..16, y=3..14) — distinct 3/4 top lid (y=3..8) + front (y=9..13)
    c.rect(4, 3, 16, 14, kur[0])
    # 3/4 Top molded lid (y=4..8)
    c.rect(5, 4, 15, 8, blu[3])
    c.hline(5, 15, 4, blu[5])
    c.vline(5, 4, 8, blu[4])
    c.rect(7, 5, 13, 7, blu[2])
    c.hline(7, 13, 5, nav[1])
    # Front face (y=9..13)
    c.hline(5, 15, 9, blu[4])
    c.rect(5, 10, 15, 13, blu[2])
    c.rect(7, 10, 10, 12, whi[5])
    c.px(8, 11, kur[1])
    c.px(13, 11, gls[6])

    # Upper-Right Stepped Polymer Tote (x=16..27, y=5..14) — 3/4 top lid (y=5..9) + front (y=10..13)
    c.rect(16, 5, 27, 14, kur[0])
    c.rect(17, 6, 26, 9, stl[4])
    c.hline(17, 26, 6, stl[6])
    c.rect(19, 7, 24, 8, stl[3])
    c.hline(17, 26, 10, stl[5])
    c.rect(17, 11, 26, 13, stl[3])
    c.hline(19, 24, 11, org[4])
    c.px(25, 12, gls[6])

    # --- 3) Taut Translucent Cyan-Sheen Shrink-Wrap Film & Tension Straps ---
    # Vertical high-tensile yellow/cyan banding straps (x=9 and x=22) over crates & top lids
    c.vline(9, 4, 22, yel[4])
    c.px(9, 4, yel[5])
    c.px(9, 9, yel[5])
    c.vline(22, 6, 22, yel[4])
    c.px(22, 6, yel[5])
    c.px(22, 10, yel[5])

    # Taut shrink-wrap edge contour bridging the stepped upper crates (x=16, y=4 -> x=27, y=6)
    c.px(17, 4, gls[4])
    c.px(18, 5, gls[5])
    # Outer vertical film tension highlights along left & right wrap edges
    c.vline(4, 9, 22, gls[4])
    c.vline(27, 10, 22, gls[3])

    # Diagonal specular polymer wrap highlights across front faces
    wrap_glints = [
        (6, 11, gls[5]), (7, 12, whi[6]), (8, 13, gls[5]),
        (11, 16, gls[5]), (12, 17, whi[6]), (13, 18, gls[6]), (14, 19, gls[4]),
        (18, 12, gls[5]), (19, 13, whi[6]), (20, 14, gls[5]),
        (23, 17, gls[4]), (24, 18, gls[6]), (25, 19, whi[6]), (26, 20, gls[4]),
    ]
    for wx, wy, wcol in wrap_glints:
        c.px(wx, wy, wcol)

    # Horizontal shrink-wrap gather crease across mid-waist (y=14..15)
    c.hline(5, 8, 15, gls[4])
    c.hline(16, 21, 15, gls[5])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w03-prt-gate (4x3 = 64x48, Class A)
# Industrial security checkpoint barrier arm with glowing green-red cargo scanner.
# ---------------------------------------------------------------------------
def make_prt_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadows under left and right portal pedestals (no shadow across open lane!)
    c.rect(3, 44, 21, 46, kur[0])
    c.hline(4, 21, 46, asp[0])
    c.rect(48, 43, 61, 45, kur[0])
    c.hline(49, 61, 45, asp[0])

    # --- 1) Overhead 3/4 Cargo Scanner Gantry Cross-Arch (x=4..60, y=2..14) ---
    c.rect(4, 3, 60, 14, kur[0])
    # 3/4 Top Plane of Scanner Gantry Beam (y=4..8)
    c.rect(5, 4, 59, 8, stl[3])
    c.hline(5, 59, 4, stl[5])
    c.vline(5, 4, 8, stl[5])
    # Roof sensor blisters & ribbed access plates
    for px0 in (14, 26, 38):
        c.rect(px0, 5, px0 + 7, 7, stl[2])
        c.hline(px0, px0 + 7, 5, stl[4])
    # Top-left amber/red rotating strobe beacon (x=7..10, y=1..4)
    c.rect(7, 1, 10, 4, kur[0])
    c.rect(8, 2, 9, 3, org[4])
    c.px(8, 2, yel[5])
    # Top-right comms whip & cyan beacon (x=54..57, y=1..4)
    c.rect(54, 1, 57, 4, kur[0])
    c.rect(55, 2, 56, 3, gls[6])

    # Front Fascia of Overhead Gantry with Dual Green / Red Cargo Scanner Matrix (y=9..14)
    c.hline(5, 59, 9, stl[5])
    c.rect(5, 10, 59, 13, kur[1])
    # Left Green "PASS / SCAN OK" LED array (x=17..26, y=10..12)
    c.rect(17, 10, 26, 12, grn[1])
    c.hline(18, 25, 11, grn[4])
    c.px(20, 10, grn[5])
    c.px(21, 11, whi[6])
    c.px(22, 12, grn[5])
    # Center X-Ray / Terahertz Downward Laser Emitter Bar (x=28..36, y=10..13)
    c.rect(28, 10, 36, 13, gls[2])
    c.hline(29, 35, 11, gls[6])
    c.hline(30, 34, 12, whi[6])
    c.hline(29, 35, 13, tea[4])
    # Right Red "HALT / HAZMAT SCAN" LED array (x=38..47, y=10..12)
    c.rect(38, 10, 47, 12, red[1])
    c.hline(39, 46, 11, red[4])
    c.px(42, 11, whi[6])
    c.px(41, 10, red[5])
    c.px(43, 12, red[5])

    # --- 2) Left Scanner Tower & Motorized Barrier Gearbox Pedestal (x=3..20, y=14..45) ---
    # Main tower column (x=4..14, y=14..44)
    c.rect(4, 14, 14, 44, kur[0])
    c.rect(5, 15, 13, 39, til[2])
    c.vline(5, 15, 39, til[4])
    c.vline(6, 15, 39, til[3])
    c.vline(13, 15, 39, kur[2])
    # Vertical side-scan laser slit facing inward (x=13..14, y=17..26)
    c.vline(13, 17, 26, gls[5])
    c.vline(12, 18, 25, tea[3])
    # Security camera pod under left arch corner (x=15..18, y=15..17)
    c.rect(15, 15, 18, 17, kur[1])
    c.px(18, 16, red[4])
    c.px(17, 15, stl[4])

    # Protruding 3/4 Barrier Drive Gearbox Cabinet (x=10..20, y=26..44)
    c.rect(10, 26, 20, 44, kur[0])
    # 3/4 Top lid of gearbox (y=27..29)
    c.rect(11, 27, 19, 29, org[4])
    c.hline(11, 19, 27, yel[5])
    # Front face of gearbox (y=30..40)
    c.rect(11, 30, 19, 40, org[3])
    c.vline(11, 30, 40, org[4])
    # Circular boom-arm pivot hub (x=14..18, y=31..35)
    c.rect(14, 31, 18, 35, kur[1])
    c.rect(15, 32, 17, 34, stl[4])
    c.px(16, 33, whi[6])
    # Access panel & status LEDs on lower gearbox
    c.rect(12, 37, 17, 39, kur[2])
    c.px(13, 38, grn[4])
    c.px(15, 38, red[4])

    # Left yellow-black hazard bumper plinth (x=3..20, y=40..44)
    c.rect(3, 40, 20, 44, kur[0])
    for x in range(4, 20):
        for y in range(41, 44):
            c.px(x, y, yel[4] if ((x + y) // 2) % 2 == 0 else kur[1])

    # --- 3) Right Scanner Receiver Pillar & Boom Catch Fork (x=48..60, y=14..43) ---
    c.rect(49, 14, 60, 43, kur[0])
    c.rect(50, 15, 59, 38, til[2])
    c.vline(50, 15, 38, til[3])
    c.vline(58, 15, 38, til[1])
    c.vline(59, 15, 38, kur[2])
    # Inward-facing vertical cargo X-ray detector array (x=50..51, y=16..35)
    c.vline(50, 16, 28, gls[5])
    c.vline(51, 16, 28, tea[3])
    # Traffic light indicator panel on front of right pillar (x=53..57, y=17..26)
    c.rect(53, 17, 57, 26, kur[0])
    c.rect(54, 18, 56, 20, red[4])
    c.px(55, 19, red[5])
    c.rect(54, 23, 56, 25, grn[4])
    c.px(55, 24, grn[5])

    # Boom-arm catch fork bracket protruding left from right pillar (x=46..49, y=31..36)
    c.rect(46, 31, 49, 36, kur[0])
    c.hline(47, 49, 32, yel[4])
    c.hline(47, 49, 35, yel[3])

    # Right yellow-black hazard bumper plinth (x=48..60, y=39..43)
    c.rect(48, 39, 60, 43, kur[0])
    for x in range(49, 60):
        for y in range(40, 43):
            c.px(x, y, yel[4] if ((x + y) // 2) % 2 == 0 else kur[1])

    # --- 4) Horizontal Striped Checkpoint Barrier Arm (x=18..48, y=31..35) ---
    c.hline(18, 48, 31, kur[0])
    c.hline(18, 48, 35, kur[0])
    for x in range(18, 49):
        band = ((x - 18) // 4) % 2 == 0
        c.px(x, 32, red[5] if band else whi[6])
        c.px(x, 33, red[4] if band else cwh[4])
        # Under-boom glowing red/green LED safety strip (y=34)
        if x < 33:
            c.px(x, 34, grn[4] if x % 2 == 0 else grn[2])
        else:
            c.px(x, 34, red[4] if x % 2 == 0 else red[2])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w03-prt-booth (3x3 = 48x48, Class A)
# Compact armored glass-windowed gatehouse booth with roof floodlight.
# ---------------------------------------------------------------------------
def make_prt_booth() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    til = R["tile"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    pnk = R["pink"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 45, 44, 46, kur[0])
    c.hline(6, 44, 46, asp[0])
    c.vline(44, 20, 45, asp[0])

    # --- 1) Overhanging Armored Roof & Roof Floodlight (x=4..43, y=2..18) ---
    c.rect(4, 5, 43, 18, kur[0])
    # 3/4 Top Roof Deck (x=5..42, y=6..15)
    c.rect(5, 6, 42, 15, kaw[3])
    c.hline(5, 42, 6, stl[5])
    c.vline(5, 6, 15, stl[4])
    c.hline(5, 42, 15, kaw[2])
    # Standing-seam roof ribs
    for rx in (12, 19, 26, 33, 39):
        c.vline(rx, 7, 14, kaw[2])
        c.vline(rx + 1, 7, 14, kaw[4])

    # Roof back-left compact HVAC unit (x=7..16, y=4..11)
    c.rect(7, 4, 16, 11, kur[0])
    c.rect(8, 5, 15, 8, stl[4])
    c.hline(8, 15, 5, stl[5])
    c.rect(9, 6, 12, 7, kur[1])
    c.rect(8, 9, 15, 10, stl[2])
    c.px(14, 6, tea[4])

    # Roof back-right whip antenna & strobe (x=37..40, y=1..9)
    c.vline(39, 1, 8, stl[4])
    c.px(39, 1, red[4])
    c.rect(36, 7, 38, 9, kur[1])
    c.px(37, 8, org[4])

    # Prominent Roof Twin-Pod LED Yard Floodlight Assembly (x=19..33, y=8..16)
    c.rect(19, 8, 33, 15, kur[0])
    # 3/4 top heatsink hoods of twin floodlight pods
    c.rect(20, 9, 25, 11, stl[3])
    c.hline(20, 25, 9, stl[5])
    c.rect(27, 9, 32, 11, stl[3])
    c.hline(27, 32, 9, stl[5])
    # Blinding white-cyan forward projector lenses (y=12..14)
    c.rect(20, 12, 25, 14, gls[5])
    c.rect(21, 12, 24, 13, whi[6])
    c.rect(27, 12, 32, 14, gls[5])
    c.rect(28, 12, 31, 13, whi[6])

    # Roof front fascia overhang (y=16..18) with cyan/amber corner clearance LEDs
    c.hline(5, 42, 16, stl[5])
    c.hline(5, 42, 17, kaw[2])
    c.hline(6, 8, 17, org[4])
    c.hline(39, 41, 17, org[4])
    c.hline(19, 33, 17, gls[5])  # subtle floodlight spill on front fascia

    # --- 2) Armored Booth Cabin Body (x=6..42, y=19..45) ---
    c.rect(6, 19, 42, 45, kur[0])
    # Heavy chamfered gunmetal steel corner posts & framing
    c.rect(7, 19, 41, 44, til[2])
    c.vline(7, 19, 43, stl[4])
    c.vline(8, 19, 43, til[3])
    c.vline(41, 19, 43, kur[2])
    # Under-roof shadow line
    c.hline(7, 41, 19, kur[1])

    # --- 3) Armored Ballistic Glass Windows & Lit Interior Console (y=20..32) ---
    # Wide front dispatcher window (x=10..28, y=20..32)
    c.rect(10, 20, 28, 32, kur[0])
    c.rect(11, 21, 27, 31, gls[1])
    # Interior glowing dispatch monitors & telemetry displays visible inside booth!
    c.rect(13, 24, 18, 28, kur[0])
    c.rect(14, 25, 17, 27, gls[5])
    c.px(15, 26, whi[6])
    c.rect(20, 25, 24, 28, kur[0])
    c.rect(21, 26, 23, 27, org[4])
    c.px(22, 26, yel[5])
    # Interior desk shelf & mug silhouette (y=29..31)
    c.hline(11, 27, 29, stl[3])
    c.rect(11, 30, 27, 31, kur[2])
    # Ballistic glass mullion bar & crisp diagonal specular reflections
    c.vline(19, 21, 31, kur[1])
    c.line(12, 24, 15, 21, gls[5])
    c.line(13, 25, 16, 22, whi[6])
    c.line(22, 29, 26, 25, gls[4])
    # Transaction speak-thru grille & narrow counter shelf below window (x=11..27, y=32..33)
    c.hline(10, 28, 32, stl[5])
    c.hline(10, 28, 33, stl[2])

    # Right Armored Sliding Dispatch Door with Upper Window (x=31..39, y=20..42)
    c.rect(31, 20, 39, 42, kur[0])
    c.rect(32, 21, 38, 41, stl[2])
    c.vline(32, 21, 41, stl[3])
    # Door ballistic porthole window (x=33..37, y=22..30)
    c.rect(33, 22, 37, 30, kur[0])
    c.rect(34, 23, 36, 29, gls[2])
    c.px(34, 24, gls[5])
    c.px(35, 23, whi[5])
    c.px(35, 27, pnk[4])
    # Door handle & RFID badge reader (x=29..30, y=31..35)
    c.vline(33, 33, 36, stl[5])
    c.rect(29, 32, 30, 35, kur[1])
    c.px(29, 33, grn[5])
    c.px(29, 34, gls[5])

    # --- 4) Lower Armored Skirt, Stencil & Hazard Plinth (y=34..45) ---
    # Ribbed armor plate under main window (x=10..28, y=34..39)
    c.rect(10, 34, 28, 39, til[1])
    c.frame(10, 34, 28, 39, til[3])
    # Crisp booth ID plate "YD-05" + cyan accent bar
    c.rect(12, 35, 21, 38, kur[1])
    for lx in (13, 15, 18, 20):
        c.vline(lx, 36, 37, whi[6])
    c.px(16, 36, org[4])
    # Louvered vent on right of skirt (x=23..27)
    c.hline(23, 26, 35, kur[0])
    c.hline(23, 26, 37, kur[0])

    # Yellow-black hazard bumper stripe along base (x=7..41, y=41..42)
    for x in range(7, 42):
        if 31 <= x <= 39:
            continue  # door threshold remains steel
        for y in (41, 42):
            c.px(x, y, yel[4] if ((x + y) // 2) % 2 == 0 else kur[1])

    # Heavy diamond-plate steel base threshold & rubber weather seal (x=5..43, y=43..45)
    c.rect(5, 43, 43, 45, kur[0])
    c.hline(6, 42, 43, stl[4])
    c.hline(6, 42, 44, stl[2])
    for dx in range(7, 42, 3):
        c.px(dx, 43, whi[5])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w03-prt-rack (4x3 = 64x48, Class A)
# Heavy blue-and-orange industrial warehouse racking loaded with crates.
# ---------------------------------------------------------------------------
def make_prt_rack() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    grn = R["green"]
    crm = R["cream"]
    ced = R["cedar"]
    woo = R["wood"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow strip along rack footprint
    c.rect(3, 45, 61, 46, kur[0])
    c.hline(4, 61, 46, asp[0])

    # --- 1) Back 3/4 Rack Uprights, Diagonal Truss Bracing & Back Beams ---
    # 3 upright columns (left x=3..6, center x=30..33, right x=57..60)
    # Back upright posts sit slightly inset/higher (y=2..39) to convey true 3/4 rack depth!
    for ux in (5, 32, 59):
        c.rect(ux - 1, 2, ux + 1, 40, nav[0])
        c.vline(ux, 3, 39, nav[2])
    # Side 3/4 depth horizontal & diagonal truss braces connecting back post to front post
    for ux in (3, 30, 57):
        for ty in (5, 16, 27, 37):
            c.hline(ux, ux + 3, ty, nav[2])
        c.line(ux + 1, 10, ux + 3, 6, blu[2])
        c.line(ux + 1, 22, ux + 3, 18, blu[2])
        c.line(ux + 1, 34, ux + 3, 30, blu[2])

    # Back orange step-beams (y=5, y=18, y=31) visible behind cargo
    for by in (5, 18, 31):
        c.hline(6, 57, by, org[1])
        c.hline(6, 57, by + 1, org[2])

    # Wire-mesh / steel deck grate bars inside each 3/4 shelf level
    for dy in (7, 10, 20, 23, 34, 37):
        c.hline(6, 57, dy, kur[1])

    # --- 2) Cargo on Tier 3 (Top Shelf: 3/4 tops y=2..9, fronts y=9..12 above front beam y=13..14) ---
    # A. Left Bay, Slot 1: Shrink-wrapped blue/cyan tech pallet (x=8..18, y=3..12)
    c.rect(8, 3, 18, 12, kur[0])
    c.rect(9, 4, 17, 7, blu[4])     # 3/4 top face
    c.hline(9, 17, 4, gls[5])       # wrap sheen on top edge
    c.rect(9, 8, 17, 12, blu[2])    # front face
    c.vline(13, 4, 12, yel[4])      # yellow tension strap
    c.rect(10, 9, 12, 11, whi[6])   # shipping label

    # B. Left Bay, Slot 2: Twin wooden export crates (x=20..29, y=4..12)
    c.rect(20, 4, 29, 12, kur[0])
    c.rect(21, 5, 28, 7, ced[5])    # 3/4 top lid
    c.hline(21, 28, 5, ced[6])
    c.rect(21, 8, 28, 12, ced[3])   # front slats
    c.hline(21, 28, 10, woo[2])
    c.vline(24, 5, 12, woo[2])      # divider between twin crates
    c.px(22, 9, whi[5])

    # C. Right Bay, Slot 1: Large silver-steel cyber-module case (x=35..47, y=2..12)
    c.rect(35, 2, 47, 12, kur[0])
    c.rect(36, 3, 46, 7, stl[4])    # 3/4 top lid with ribs
    c.hline(36, 46, 3, stl[6])
    c.hline(38, 44, 5, stl[2])
    c.rect(36, 8, 46, 12, stl[3])   # front face
    c.rect(38, 9, 41, 11, kur[1])
    c.px(39, 10, gls[6])            # glowing cyan telemetry LED
    c.px(44, 10, org[4])

    # D. Right Bay, Slot 2: Twin yellow hazmat chemical drums on skid (x=49..56, y=4..12)
    for dx in (49, 53):
        c.rect(dx, 4, dx + 3, 12, kur[0])
        c.hline(dx + 1, dx + 2, 5, yel[5])  # circular drum top
        c.rect(dx + 1, 6, dx + 2, 12, yel[3])
        c.vline(dx + 1, 6, 12, yel[4])
        c.hline(dx + 1, dx + 2, 9, kur[1])  # dark drum band

    # --- 3) Cargo on Tier 2 (Middle Shelf: 3/4 tops y=16..20, fronts y=21..26 above beam y=27..28) ---
    # A. Left Bay, Slot 1: Stacked orange industrial parts totes (x=8..17, y=17..26)
    c.rect(8, 17, 17, 26, kur[0])
    c.rect(9, 18, 16, 20, org[4])   # 3/4 top rim & dark bin interior
    c.rect(10, 19, 15, 19, kur[1])
    c.rect(9, 21, 16, 26, org[3])
    c.hline(9, 16, 23, kur[0])      # stack seam between 2 totes
    c.px(11, 22, whi[6])
    c.px(11, 25, whi[6])

    # B. Left Bay, Slot 2: Dark Megacorp server/avionics cases with magenta & cyan LEDs (x=19..29, y=17..26)
    c.rect(19, 17, 29, 26, kur[0])
    c.rect(20, 18, 28, 20, kur[3])  # 3/4 top face
    c.hline(20, 28, 18, stl[4])
    c.rect(20, 21, 28, 26, kur[2])  # front face
    c.px(21, 22, pnk[5])
    c.px(22, 22, gls[6])
    c.hline(24, 27, 22, stl[4])
    c.hline(20, 28, 24, kur[0])
    c.px(21, 25, grn[4])

    # C. Right Bay, Slot 1: Wrapped cleanroom white cartons (x=35..45, y=16..26)
    c.rect(35, 16, 45, 26, kur[0])
    c.rect(36, 17, 44, 20, cwh[5])  # 3/4 top
    c.hline(36, 44, 17, whi[6])
    c.rect(36, 21, 44, 26, cwh[3])  # front
    c.vline(40, 17, 26, tea[4])     # teal strap
    c.hline(37, 39, 22, blu[3])
    c.px(42, 23, gls[5])

    # D. Right Bay, Slot 2: Steel wire-cage parts basket (x=47..56, y=18..26)
    c.rect(47, 18, 56, 26, kur[0])
    c.frame(48, 19, 55, 26, stl[4])
    c.rect(49, 20, 54, 25, ced[4])  # cartons visible inside wire mesh!
    for mx in (50, 52, 54):
        c.vline(mx, 19, 26, stl[3])
    c.hline(48, 55, 23, stl[3])

    # --- 4) Cargo on Tier 1 (Bottom Floor Bay: y=31..44 between uprights) ---
    # A. Left Bay, Slot 1: Heavy wood pallet + banded grey crate (x=8..19, y=32..44)
    c.rect(8, 32, 19, 44, kur[0])
    c.rect(9, 33, 18, 35, stl[4])   # 3/4 top
    c.rect(9, 36, 18, 41, stl[2])   # front
    c.vline(11, 33, 41, kur[1])
    c.vline(16, 33, 41, kur[1])
    c.rect(12, 37, 15, 39, whi[5])
    # Wood pallet under crate (y=42..44)
    c.hline(9, 18, 42, ced[5])
    c.hline(9, 18, 43, woo[3])
    c.rect(12, 43, 15, 44, kur[0])

    # B. Left Bay, Slot 2 (x=21..29): Intentionally semi-open slot with low pallet skid so 3/4 rack depth shows!
    c.rect(21, 39, 28, 44, kur[0])
    c.rect(22, 40, 27, 41, ced[4])
    c.hline(22, 27, 42, woo[3])
    c.rect(24, 43, 25, 44, kur[0])

    # C. Right Bay: Wide double-pallet dark-blue steel cargo container (x=35..55, y=32..44)
    c.rect(35, 32, 55, 44, kur[0])
    c.rect(36, 33, 54, 35, nav[3])  # 3/4 top face
    c.hline(36, 54, 33, blu[4])
    c.rect(36, 36, 54, 41, nav[2])  # corrugated front
    for cx in range(38, 53, 3):
        c.vline(cx, 36, 41, blu[3])
        c.vline(cx + 1, 36, 41, nav[1])
    c.rect(42, 37, 48, 39, kur[1])
    c.hline(43, 46, 38, gls[5])
    c.px(47, 38, org[4])
    # Composite pallet base (y=42..44)
    c.hline(36, 54, 42, stl[3])
    c.hline(36, 54, 43, kur[2])
    c.rect(40, 43, 43, 44, kur[0])
    c.rect(47, 43, 50, 44, kur[0])

    # --- 5) Front Safety-Orange Step Beams & Teardrop-Punched Blue Front Uprights ---
    # Front horizontal orange step beams (Tier 3: y=13..14, Tier 2: y=27..28)
    for by in (13, 27):
        c.rect(6, by, 57, by + 2, kur[0])
        c.hline(6, 57, by, org[5])
        c.hline(6, 57, by + 1, org[3])
        # Crisp white warehouse slot barcode stickers on front orange beams
        for lx in (11, 23, 39, 50):
            c.hline(lx, lx + 3, by + 1, whi[6])
            c.px(lx + 1, by + 1, kur[1])

    # Three Front Blue Upright Columns (x=3..5, x=30..32, x=57..59, y=5..45)
    for ux in (3, 30, 57):
        c.rect(ux, 5, ux + 2, 45, nav[0])
        c.vline(ux, 6, 41, blu[4])
        c.vline(ux + 1, 6, 41, blu[3])
        c.vline(ux + 2, 6, 41, nav[1])
        c.hline(ux, ux + 2, 5, blu[5])  # top cap of front post
        # Punched teardrop slot holes every 3px down the blue column
        for py in range(8, 41, 3):
            c.px(ux + 1, py, nav[0])
        # High-vis yellow bolted column-protector boot at base (y=41..45)
        c.rect(ux - 1 if ux > 3 else ux, 41, ux + 3 if ux < 57 else ux + 2, 45, kur[0])
        c.rect(ux, 42, ux + 2, 44, yel[4])
        c.hline(ux, ux + 2, 42, yel[5])
        c.px(ux + 1, 44, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w03-prt-conv (4x2 = 64x32, Class A)
# Motorized steel warehouse roller conveyor carrying barcode-scanned parcels.
# ---------------------------------------------------------------------------
def make_prt_conv() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    kur = R["kuro"]
    til = R["tile"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    org = R["orange"]
    yel = R["yellow"]
    ced = R["cedar"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadows under the 3 H-leg supports & motor housing
    for sx0, sx1 in ((4, 11), (28, 36), (45, 60)):
        c.rect(sx0, 29, sx1, 30, kur[0])
        c.hline(sx0 + 1, sx1, 30, asp[0])

    # --- 1) Support H-Legs & Under-Slung Servo Drive Motor (y=21..29) ---
    for lx in (5, 30, 55):
        # Back leg post (slightly offset right/up in 3/4)
        c.rect(lx + 2, 19, lx + 4, 27, kur[1])
        # Front leg post & bolted floor footplate
        c.rect(lx, 21, lx + 3, 29, kur[0])
        c.vline(lx + 1, 22, 28, til[3])
        c.vline(lx + 2, 22, 28, til[2])
        c.hline(lx - 1, lx + 4, 29, stl[3])
        # Yellow safety toe-kick band
        c.hline(lx + 1, lx + 2, 28, yel[4])

    # Under-slung electric drive motor & belt guard housing (x=45..54, y=21..28)
    c.rect(45, 21, 54, 28, kur[0])
    c.rect(46, 22, 53, 27, org[3])
    c.hline(46, 53, 22, org[4])
    # Cooling fins on motor cylinder
    for fy in (24, 26):
        c.hline(47, 51, fy, kur[1])
    c.rect(51, 23, 53, 26, stl[4])

    # Longitudinal under-frame tie rod
    c.hline(8, 45, 25, kur[1])
    c.hline(8, 45, 26, stl[1])

    # --- 2) 3/4 Top Motorized Steel Roller Bed (x=2..61, y=7..18) ---
    c.rect(2, 7, 61, 22, kur[0])
    # Back steel side-guard rail (y=7..8) with yellow end-caps
    c.hline(3, 60, 7, stl[5])
    c.hline(3, 60, 8, stl[2])
    c.rect(2, 7, 4, 9, yel[4])
    c.rect(59, 7, 61, 9, yel[4])

    # Galvanized Cylindrical Rollers across x=4..59, y=9..16 (2px pitch per roller!)
    for rx in range(4, 60, 2):
        c.vline(rx, 9, 16, stl[5])      # lit left/top cylinder crest
        c.px(rx, 9, stl[6])             # specular end glint
        c.vline(rx + 1, 9, 16, kur[2])  # dark gap/shadow between rollers
        c.px(rx + 1, 12, stl[3])

    # --- 3) Front C-Channel Side Rail, E-Stop & PLC Control Pod (x=2..61, y=17..22) ---
    c.hline(3, 60, 17, stl[6])          # bright front guard rail lip
    c.rect(3, 18, 60, 21, til[2])       # industrial blue-slate steel channel
    c.hline(3, 60, 18, blu[3])
    c.hline(3, 60, 21, til[1])
    c.rect(2, 17, 4, 21, yel[4])        # front-left yellow bumper cap
    c.px(3, 17, yel[5])
    c.rect(59, 17, 61, 21, yel[4])      # front-right yellow bumper cap
    c.px(60, 17, yel[5])

    # Roller axle bolt studs along front rail
    for bx in range(6, 58, 4):
        c.px(bx, 19, stl[4])

    # Emergency-Stop button (x=14..16, y=18..20)
    c.rect(14, 18, 16, 20, yel[4])
    c.px(15, 19, red[4])

    # Smart PLC Sensor Controller Box (x=28..36, y=18..23)
    c.rect(28, 18, 36, 23, kur[0])
    c.rect(29, 19, 35, 22, kur[2])
    c.px(30, 20, grn[5])
    c.px(32, 20, gls[6])
    c.px(34, 20, pnk[4])
    c.hline(30, 34, 21, stl[3])

    # --- 4) Three 3/4 Freight Parcels Riding on the Rollers ---
    # Parcel A (Left, x=8..18, y=4..14): Corrugated Kraft Carton with Barcode Sticker
    c.rect(8, 4, 18, 14, kur[0])
    c.rect(9, 5, 17, 9, ced[5])     # 3/4 top lid
    c.hline(9, 17, 5, crm[5])
    c.hline(9, 17, 7, blu[3])       # blue packing tape strip across top seam
    c.rect(9, 10, 17, 13, ced[3])   # front face
    c.vline(13, 10, 11, blu[3])     # tape tab folding down front
    c.rect(10, 11, 12, 12, whi[6])  # shipping barcode tag
    c.px(11, 11, kur[1])

    # Parcel B (Center under Scanner, x=27..36, y=6..15): Dark Megacorp Tote + Active Laser Line!
    c.rect(27, 6, 36, 15, kur[0])
    c.rect(28, 7, 35, 10, nav[3])   # 3/4 top lid
    c.hline(28, 35, 7, blu[4])
    c.rect(29, 8, 33, 9, whi[6])    # top barcode label
    c.px(30, 8, kur[1])
    c.px(32, 8, kur[1])
    c.rect(28, 11, 35, 14, nav[2])  # front face
    c.px(34, 12, gls[6])

    # Parcel C (Right, x=44..54, y=4..14): Express Tech Parcel (cool-steel + safety orange stripe)
    c.rect(44, 4, 54, 14, kur[0])
    c.rect(45, 5, 53, 9, cwh[4])    # 3/4 top lid
    c.hline(45, 53, 5, whi[6])
    c.rect(47, 6, 50, 8, whi[6])
    c.px(48, 7, kur[1])
    c.rect(45, 10, 53, 13, cwh[2])  # front face
    c.hline(45, 53, 11, org[4])     # orange express priority band

    # --- 5) Overhead U-Frame Laser Barcode Scanner Bridge (x=25..38, y=1..19) ---
    # Back upright leg of scanner arch (x=26..27, y=2..8)
    c.rect(26, 2, 27, 8, kur[0])
    c.vline(27, 3, 7, stl[3])
    # Overhead 3/4 scanner head hood (x=26..37, y=1..5)
    c.rect(26, 1, 37, 5, kur[0])
    c.rect(27, 2, 36, 3, stl[4])
    c.hline(27, 36, 2, stl[6])
    # Glowing green/cyan scan-confirm LED bar on scanner head (y=4)
    c.hline(28, 31, 4, grn[5])
    c.hline(32, 35, 4, gls[6])
    # Front upright leg of scanner arch clamping onto front conveyor rail (x=35..37, y=4..19)
    c.rect(35, 4, 37, 19, kur[0])
    c.vline(36, 5, 18, stl[4])
    c.px(36, 10, org[4])

    # Crisp Red/Magenta Laser Scan Fan & Beam Strike across Parcel B!
    c.px(31, 5, red[4])
    c.hline(30, 32, 6, pnk[4])
    c.hline(28, 35, 8, red[5])      # bright laser line sweeping across top of Parcel B
    c.px(31, 8, whi[6])             # intense laser specular hotspot on barcode!

    return c


# ---------------------------------------------------------------------------
# 8. cp-w03-prt-scale (3x2 = 48x32, Class A)
# Flush diamond-plate industrial weighbridge wired to a glowing numeric readout.
# ---------------------------------------------------------------------------
def make_prt_scale() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadows under weighbridge platform & readout pedestal
    c.rect(3, 28, 35, 29, kur[0])
    c.hline(4, 35, 29, asp[0])
    c.rect(37, 27, 45, 28, kur[0])

    # --- 1) Low-Profile 3/4 Weighbridge Platform (x=2..34, y=10..28) ---
    c.rect(2, 10, 34, 28, kur[0])
    # Outer heavy pit-frame rim (x=3..33, y=11..24)
    c.rect(3, 11, 33, 24, stl[4])
    c.hline(3, 33, 11, stl[5])
    c.vline(3, 11, 24, stl[5])
    # Dark 1px floating load-cell perimeter gap around inner weighing plate
    c.frame(4, 12, 32, 23, kur[0])

    # 3/4 Diamond-Plate Steel Weighing Deck (x=5..31, y=13..22)
    c.rect(5, 13, 31, 22, stl[2])
    c.hline(5, 31, 13, stl[3])
    c.vline(5, 13, 22, stl[3])
    # Crisp staggered checker/diamond-plate specular pattern
    for y in range(14, 22, 2):
        offset = 0 if ((y - 14) // 2) % 2 == 0 else 2
        for x in range(6 + offset, 31, 4):
            c.px(x, y, stl[5])
            c.px(x + 1, y, stl[1])

    # 4 recessed load-cell corner calibration bolts & yellow pallet-target L-marks
    for bx, by in ((6, 14), (30, 14), (6, 21), (30, 21)):
        c.px(bx, by, ibu[6])
    # Painted yellow pallet alignment L-corners on deck
    c.hline(8, 10, 14, yel[4])
    c.vline(8, 14, 16, yel[4])
    c.hline(26, 28, 14, yel[4])
    c.vline(28, 14, 16, yel[4])
    c.hline(8, 10, 21, yel[4])
    c.vline(8, 19, 21, yel[4])
    c.hline(26, 28, 21, yel[4])
    c.vline(28, 19, 21, yel[4])

    # Front beveled approach ramp & high-vis yellow-black safety edge (x=3..33, y=24..27)
    c.hline(3, 33, 24, stl[5])
    for x in range(3, 34):
        stripe = ((x - 3) // 3) % 2 == 0
        c.px(x, 25, yel[4] if stripe else kur[1])
        c.px(x, 26, yel[3] if stripe else kur[0])
    # Four load-cell rubber/steel foot pads at bottom y=27..28
    for fx in (4, 13, 22, 31):
        c.rect(fx, 27, fx + 2, 28, stl[3])

    # --- 2) Armored Flex Conduit Cable Connecting Deck to Pedestal (x=34..38, y=23..26) ---
    c.rect(34, 24, 38, 26, kur[0])
    c.px(34, 25, yel[4])  # yellow strain-relief gland
    c.px(35, 25, stl[4])
    c.px(36, 25, kur[2])
    c.px(37, 25, stl[4])

    # --- 3) Upright Digital Weight Readout Pedestal & Glowing Display (x=35..46, y=2..27) ---
    # Bolted steel pedestal baseplate (x=37..44, y=23..27)
    c.rect(37, 23, 44, 27, kur[0])
    c.rect(38, 24, 43, 26, stl[3])
    c.hline(38, 43, 24, stl[5])
    c.px(38, 26, ibu[6])
    c.px(43, 26, ibu[6])

    # Vertical tubular steel column (x=39..42, y=13..23)
    c.rect(39, 13, 42, 23, kur[0])
    c.vline(40, 13, 23, stl[5])
    c.vline(41, 13, 23, stl[2])

    # Angled 3/4 Digital Readout Console Head (x=35..46, y=2..13)
    c.rect(35, 2, 46, 13, kur[0])
    # 3/4 Top sun-visor hood (y=3..5)
    c.rect(36, 3, 45, 5, til[3])
    c.hline(36, 45, 3, stl[5])
    c.px(45, 3, org[4])  # top corner status beacon
    # Dark high-contrast display bezel (x=36..45, y=6..12)
    c.rect(36, 6, 45, 12, gls[0])
    # Glowing bright cyan-white numeric weight digits ("248" + amber "KG")
    # Digit '2' (x=37..38, y=7..10)
    c.hline(37, 38, 7, gls[6])
    c.px(38, 8, whi[6])
    c.px(37, 9, gls[6])
    c.hline(37, 38, 10, gls[5])
    # Digit '4' (x=40..41, y=7..10)
    c.vline(40, 7, 8, gls[6])
    c.hline(40, 41, 9, whi[6])
    c.vline(41, 7, 10, gls[6])
    # Digit '8' (x=43..44, y=7..10)
    c.rect(43, 7, 44, 10, gls[6])
    c.px(43, 8, whi[6])
    c.px(44, 9, tea[5])

    # Bottom status bar inside display: green ZERO/LOCK LEDs + amber KG tag (y=11)
    c.px(37, 11, grn[5])
    c.px(39, 11, red[4])
    c.hline(42, 44, 11, yel[5])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w03-prt-light (2x3 = 32x48, Class A)
# Wheeled generator mast raising four blinding white-cyan construction floodlights.
# ---------------------------------------------------------------------------
def make_prt_light() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    kur = R["kuro"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow under wheeled generator trailer & front outrigger
    c.rect(4, 44, 28, 46, kur[0])
    c.hline(5, 28, 46, asp[0])

    # --- 1) Top Quad-Pod Blinding White-Cyan LED Floodlight Array (x=3..28, y=1..15) ---
    # Center mast-top amber warning strobe (x=15..16, y=1..3)
    c.rect(14, 1, 17, 3, kur[0])
    c.px(15, 2, yel[5])
    c.px(16, 2, org[4])

    # Horizontal steel mounting yoke & side tilt brackets (x=5..26, y=13..15)
    c.rect(5, 13, 26, 15, kur[0])
    c.hline(6, 25, 14, stl[4])
    c.rect(13, 8, 18, 15, kur[0])
    c.vline(15, 4, 15, stl[4])
    c.vline(16, 4, 15, stl[2])

    # Four Armored High-Output LED Floodlight Pods (2x2 Bank: Left x=3..13, Right x=18..28; Upper y=2..7, Lower y=8..13)
    pods = [
        (3, 2, 13, 7),
        (18, 2, 28, 7),
        (3, 8, 13, 13),
        (18, 8, 28, 13),
    ]
    for x0, y0, x1, y1 in pods:
        c.rect(x0, y0, x1, y1, kur[0])
        # 3/4 Top finned aluminum heatsink hood (y0+1)
        c.hline(x0 + 1, x1 - 1, y0 + 1, stl[4])
        for fx in range(x0 + 2, x1 - 1, 2):
            c.px(fx, y0 + 1, stl[5])
        # Glowing electric-cyan reflector bezel (y0+2 .. y1-1)
        c.rect(x0 + 1, y0 + 2, x1 - 1, y1 - 1, gls[5])
        c.hline(x0 + 1, x1 - 1, y1 - 1, tea[4])
        # Blinding white-cyan dual COB LED emitter cores
        c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, whi[6])
        c.px(x0 + 4, y0 + 3, gls[6])
        c.px(x1 - 4, y0 + 3, cwh[5])

    # --- 2) Telescoping Galvanized Mast & Spiral Power Cable (x=12..19, y=15..30) ---
    # Upper inner mast stage (y=15..21)
    c.rect(14, 15, 17, 21, kur[0])
    c.vline(15, 15, 21, stl[6])
    c.vline(16, 15, 21, stl[3])
    # Winch / locking collar with safety-orange pin (x=13..18, y=21..23)
    c.rect(13, 21, 18, 23, kur[0])
    c.hline(14, 17, 22, stl[4])
    c.px(18, 22, org[4])
    c.px(19, 22, yel[5])
    # Lower outer mast stage (x=13..18, y=23..30)
    c.rect(13, 23, 18, 30, kur[0])
    c.vline(14, 23, 30, stl[5])
    c.vline(15, 23, 30, stl[4])
    c.vline(16, 23, 30, stl[2])
    c.vline(17, 23, 30, kur[2])

    # Coiled heavy power cable spiraling down left of mast (x=11..13, y=16..29)
    for cy in (17, 20, 24, 27):
        c.px(12, cy, kur[0])
        c.px(12, cy + 1, yel[4])
        c.px(13, cy + 1, kur[1])

    # --- 3) Wheeled Mobile Generator Cart Base (x=3..28, y=29..46) ---
    # Exhaust stack cap on back-left of generator roof (x=8..10, y=27..30)
    c.rect(8, 27, 10, 30, kur[0])
    c.px(9, 28, stl[4])
    c.px(9, 29, stl[2])

    # Generator Enclosure Body (x=6..25, y=29..43)
    c.rect(6, 29, 25, 43, kur[0])
    # 3/4 Top Hood of Sound-Attenuated Generator (x=7..24, y=30..34)
    c.rect(7, 30, 24, 34, org[4])
    c.hline(7, 24, 30, yel[5])
    c.vline(7, 30, 34, org[5])
    # Dark steel fuel cap & top service hatch around mast base
    c.rect(19, 31, 22, 33, stl[3])
    c.px(10, 32, kur[1])

    # Front Elevation of Generator Cabinet (x=7..24, y=35..42)
    c.hline(7, 24, 35, org[5])
    c.rect(7, 36, 24, 40, org[3])
    # Left dark louvered cooling intake grille (x=8..14, y=36..39)
    c.rect(8, 36, 14, 39, kur[1])
    c.hline(9, 13, 37, stl[2])
    c.hline(9, 13, 39, stl[2])
    # Right digital telemetry & breaker control panel (x=16..23, y=36..39)
    c.rect(16, 36, 23, 39, kur[0])
    c.rect(17, 37, 20, 38, gls[5])
    c.px(18, 37, whi[6])
    c.px(22, 37, grn[5])
    c.px(22, 38, red[4])

    # Yellow-black hazard stripe along lower chassis skirt (x=7..24, y=41..42)
    for x in range(7, 25):
        stripe = ((x - 7) // 2) % 2 == 0
        c.px(x, 41, yel[4] if stripe else kur[1])
        c.px(x, 42, yel[3] if stripe else kur[0])

    # Rugged Rubber Tires on Left (x=3..6, y=37..45) & Right (x=25..28, y=37..45)
    for wx in (3, 25):
        c.rect(wx, 37, wx + 3, 45, kur[0])
        c.rect(wx + 1, 38, wx + 2, 44, kur[2])
        # Tire tread notches & steel wheel hub
        c.px(wx + 1, 39, kur[1])
        c.px(wx + 1, 43, kur[1])
        c.rect(wx + 1, 41, wx + 2, 42, stl[4])
        # Fender lip above tire
        c.hline(wx, wx + 3, 37, stl[3])

    # Front fold-down stabilizer jack foot & tow tongue (x=13..18, y=43..46)
    c.rect(13, 43, 18, 46, kur[0])
    c.rect(14, 43, 17, 45, stl[3])
    c.hline(13, 18, 45, yel[4])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w03-prt-lane (3x2 = 48x32, Class C, decal=true)
# Walkable weathered dock concrete painted with crisp yellow bay number and arrow.
# Flat ground decal: zero upright 3D box elevation, zero drop shadow, calm concrete base.
# ---------------------------------------------------------------------------
def make_prt_lane() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    con = R["concrete"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    lan = R["lane"]
    yel = R["yellow"]
    org = R["orange"]
    tea = R["teal"]
    gls = R["glass"]

    # --- 1) Flat Weathered Dock Concrete Slab Patch (organic chamfered perimeter, alpha=0 outside) ---
    c.rect(3, 3, 44, 28, pav[1])
    c.rect(4, 2, 43, 29, pav[1])
    c.rect(2, 4, 45, 27, pav[1])

    # Subtle weathered irregular edge chips so decal blends organically onto port tarmac/concrete
    for nx, ny in [
        (2, 4), (2, 14), (2, 15), (2, 27),
        (45, 4), (45, 18), (45, 27),
        (14, 2), (15, 2), (33, 2),
        (11, 29), (28, 29), (29, 29),
    ]:
        c.px(nx, ny, None)

    # Inner weathered concrete dock slab surface (calm figure-ground value range)
    c.rect(4, 4, 43, 27, pav[2])
    c.hline(5, 42, 3, con[1])
    c.vline(3, 5, 26, con[1])

    # Concrete expansion-joint seam & subtle tire-scuff tracks
    c.vline(29, 3, 28, pav[0])
    c.vline(30, 3, 28, pav[1])
    c.hline(3, 44, 15, pav[1])
    # Faint rubber forklift tire tracks crossing vertically (x=11..13, x=22..24)
    for ty in range(3, 28, 2):
        c.px(12, ty, tar[2])
        c.px(23, ty, tar[2])
    # Subtle concrete aggregate & oil-drop patina
    for sx, sy, scol in [
        (7, 12, con[2]), (18, 7, pav[1]), (25, 23, tar[1]), (26, 23, asp[2]),
        (34, 6, con[2]), (41, 22, pav[1]), (16, 25, con[2]), (38, 12, tar[2]),
    ]:
        c.px(sx, sy, scol)

    # Flush-embedded AGV magnetic guidance transponder pucks in expansion seam (x=29..30)
    c.rect(29, 8, 30, 9, tea[2])
    c.px(29, 8, gls[4])
    c.rect(29, 22, 30, 23, tea[2])
    c.px(29, 22, gls[4])

    # --- 2) Dashed Safety-Yellow Bay Boundary Lines (top y=4..5, bottom y=26..27) ---
    for seg_x in (5, 12, 19, 26, 33, 39):
        x_end = min(42, seg_x + 4)
        c.hline(seg_x, x_end, 4, yel[4])
        c.hline(seg_x, x_end, 5, yel[3])
        c.hline(seg_x, x_end, 26, yel[4])
        c.hline(seg_x, x_end, 27, yel[3])
    # Chipped paint flecks across tire tracks on boundary dashes
    c.px(12, 4, pav[2])
    c.px(23, 26, tar[2])
    c.px(35, 5, org[3])

    # --- 3) Stenciled Yellow Bay Number "B-05" (x=6..26, y=9..21) ---
    # Drawn with authentic 1px stencil bridges & subtle dock-wear chips!
    # 'B' (x=6..10, y=9..21)
    c.rect(6, 9, 7, 21, yel[4])
    c.hline(8, 9, 9, yel[4])
    c.hline(8, 9, 15, yel[4])
    c.hline(8, 9, 21, yel[3])
    c.vline(10, 10, 14, yel[4])
    c.vline(10, 16, 20, yel[3])
    c.px(8, 9, pav[2])   # authentic stencil bridge gap!
    c.px(8, 21, pav[2])  # stencil bridge gap!

    # '-' hyphen (x=12..13, y=15)
    c.hline(12, 13, 15, yel[4])

    # '0' (x=15..19, y=9..21)
    c.rect(15, 10, 16, 20, yel[4])
    c.rect(18, 10, 19, 20, yel[3])
    c.hline(16, 18, 9, yel[4])
    c.hline(16, 18, 21, yel[3])
    c.px(17, 9, pav[2])   # top stencil bridge gap
    c.px(17, 21, pav[2])  # bottom stencil bridge gap

    # '5' (x=21..25, y=9..21)
    c.hline(21, 25, 9, yel[4])
    c.hline(21, 25, 10, yel[4])
    c.rect(21, 11, 22, 15, yel[4])
    c.hline(21, 24, 15, yel[4])
    c.rect(24, 16, 25, 20, yel[3])
    c.hline(21, 24, 21, yel[3])
    c.px(23, 15, pav[2])  # stencil bridge gap
    # Subtle tire scuff across '5'
    c.px(23, 9, yel[2])
    c.px(22, 21, pav[2])

    # --- 4) Crisp Yellow Dock Loading Directional Arrow (x=33..41, y=8..22) ---
    # Bold upward cargo-bay entry arrow + lower chevron bar
    # Arrowhead (y=8..13, center x=37)
    c.px(37, 8, yel[5])
    c.hline(36, 38, 9, yel[4])
    c.hline(35, 39, 10, yel[4])
    c.hline(34, 40, 11, yel[4])
    c.hline(33, 41, 12, yel[3])
    c.hline(33, 35, 13, yel[3])
    c.hline(39, 41, 13, yel[3])
    # Arrow shaft (x=36..38, y=13..19, separated by 1px stencil gap at y=14)
    c.hline(36, 38, 13, yel[4])
    # y=14 left as pav[2] stencil bridge gap!
    c.rect(36, 15, 38, 19, yel[4])
    c.vline(38, 15, 19, yel[3])
    # Tail stencil bar (x=35..39, y=21..22)
    c.hline(35, 39, 21, yel[4])
    c.hline(35, 39, 22, yel[3])
    c.px(37, 17, org[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w03-prt-cnt-b", 4, 3, "Class A", make_prt_cnt_b),
    ("cp-w03-prt-cnt-o", 4, 3, "Class A", make_prt_cnt_o),
    ("cp-w03-prt-pal", 2, 2, "Class A", make_prt_pal),
    ("cp-w03-prt-gate", 4, 3, "Class A", make_prt_gate),
    ("cp-w03-prt-booth", 3, 3, "Class A", make_prt_booth),
    ("cp-w03-prt-rack", 4, 3, "Class A", make_prt_rack),
    ("cp-w03-prt-conv", 4, 2, "Class A", make_prt_conv),
    ("cp-w03-prt-scale", 3, 2, "Class A", make_prt_scale),
    ("cp-w03-prt-light", 2, 3, "Class A", make_prt_light),
    ("cp-w03-prt-lane", 3, 2, "Class C (decal)", make_prt_lane),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp03_slum_transit_vehicles - Batch cp03_b05 Logistics Port & Container Yard (4x QA + 1x | fable-city.json)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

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
