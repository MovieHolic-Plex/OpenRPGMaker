#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b05.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b05
Title: 태양광·풍력 발전 전초기지 (10)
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w03-pwr-sol — 64x48px (4x3, Class A)
# 대형 태양광 패널 어레이 — Angled weathered photovoltaic solar array on steel strut frame.
# ---------------------------------------------------------------------------
def make_pwr_sol() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    ert = R["earth"]
    red = R["red"]
    kur = R["kuro"]

    # Ground contact shadow & concrete anchor footings
    c.rect(5, 41, 58, 45, ink[1])
    for fx in (7, 28, 49):
        c.rect(fx, 40, fx + 7, 46, ink[0])
        c.rect(fx + 1, 41, fx + 6, 43, con[4])
        c.hline(fx + 1, fx + 6, 41, con[5])
        c.rect(fx + 1, 44, fx + 6, 45, con[2])
        c.px(fx + 2, 42, stl[5])
        c.px(fx + 5, 42, stl[2])

    # Sandy dust drifts blown against footings
    for dx, dy in ((6, 44), (15, 45), (27, 45), (36, 44), (48, 45), (57, 44)):
        c.px(dx, dy, ert[3])
        c.px(dx + 1, dy, ert[2])

    # Rear tall steel support legs peeking at top & under-deck cross-braces
    for lx in (10, 31, 52):
        # Rear strut tip peeking behind upper frame edge
        c.rect(lx, 4, lx + 2, 8, ink[0])
        c.vline(lx + 1, 5, 7, stl[4])
        # Lower front support legs from panel deck down to concrete pads
        c.rect(lx - 1, 33, lx + 2, 42, ink[0])
        c.vline(lx, 34, 41, stl[4])
        c.vline(lx + 1, 34, 41, stl[2])
        # Diagonal brace strut behind front leg
        c.line(lx + 1, 39, lx + 5, 33, ink[0])
        c.line(lx + 1, 38, lx + 4, 33, cha[3])

    # Horizontal steel torque-tube beam under array
    c.rect(8, 36, 55, 38, ink[0])
    c.hline(9, 54, 37, stl[3])
    c.hline(18, 23, 37, cha[4])
    c.hline(41, 45, 37, cha[3])

    # DC combiner box & armored red/black conduit under right bay
    c.rect(42, 34, 47, 40, ink[0])
    c.rect(43, 35, 46, 39, cha[4])
    c.px(44, 36, red[4])
    c.line(45, 40, 48, 44, kur[1])
    c.line(44, 40, 46, 44, red[3])

    # Tilted 3/4 solar array frame (trapezoidal perspective: top slightly narrower than front lip)
    # Top edge y=7 (x=6..57), bottom front edge y=32 (x=3..60), plus 3px front thickness lip y=33..35
    c.polygon([(6, 7), (57, 7), (60, 32), (3, 32)], ink[0])
    c.polygon([(7, 8), (56, 8), (59, 31), (4, 31)], stl[5])
    # Shaded right bezel edge
    c.line(56, 8, 59, 31, stl[3])
    # Distinct 3/4 front vertical bezel thickness face (y=32..35)
    c.rect(3, 32, 60, 35, ink[0])
    c.hline(4, 59, 33, stl[4])
    c.hline(4, 59, 34, stl[2])
    for rx in (9, 21, 32, 43, 54):
        c.px(rx, 33, cha[4])

    # Three photovoltaic sub-panels across the deck
    panels = [
        (8, 22, 6, 21),    # Left sub-panel (top x0..x1, bot x0..x1)
        (24, 39, 23, 40),  # Center sub-panel
        (41, 55, 42, 58),  # Right sub-panel
    ]
    for p_idx, (tx0, tx1, bx0, bx1) in enumerate(panels):
        for y in range(9, 31):
            t = (y - 9) / 21.0
            xl = int(round(tx0 + (bx0 - tx0) * t))
            xr = int(round(tx1 + (bx1 - tx1) * t))
            c.px(xl - 1, y, ink[0])
            c.px(xr + 1, y, stl[3])
            for x in range(xl, xr + 1):
                # Diagonal sky sheen across silicon wafers
                diag = (x - xl) * 0.65 + (y - 9)
                if (y - 9) % 5 == 0:
                    col = cwh[3]  # horizontal cell busbar
                elif (x - xl) % 5 == 0:
                    col = blu[4]  # vertical silver grid trace
                elif 7 <= diag <= 11:
                    col = gls[4] if diag < 9.5 else blu[4]
                elif diag < 7:
                    col = blu[2] if (x + y) % 3 == 0 else nav[3]
                else:
                    col = nav[2] if y < 22 else nav[1]
                c.px(x, y, col)

        # Weathering per panel
        if p_idx == 0:
            # Blown desert sand dust patch at bottom-left corner
            c.hline(7, 13, 29, yel[2])
            c.hline(6, 15, 30, ert[3])
            c.px(9, 28, yel[3])
        elif p_idx == 2:
            # Shattered spiderweb crack in upper-right panel glass
            cx_k, cy_k = 49, 15
            c.px(cx_k, cy_k, cwh[5])
            c.line(cx_k, cy_k, cx_k - 4, cy_k - 3, gls[5])
            c.line(cx_k, cy_k, cx_k + 4, cy_k - 2, cwh[4])
            c.line(cx_k, cy_k, cx_k + 3, cy_k + 4, gls[5])
            c.line(cx_k, cy_k, cx_k - 3, cy_k + 3, gls[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-pwr-trb — 48x64px (3x4, Class A)
# 고철 풍력 발전기 기둥 — Salvaged metal mast with three-blade generator nacelle.
# ---------------------------------------------------------------------------
def make_pwr_trb() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    cwh = R["coolwhite"]
    til = R["tile"]

    # Ground shadow & heavy concrete anchor foundation (y=52..61)
    c.ellipse(24, 58, 17, 3.5, ink[1])
    c.rect(14, 52, 33, 60, ink[0])
    c.rect(15, 53, 32, 56, con[4])
    c.hline(15, 32, 53, con[5])
    c.rect(15, 57, 32, 59, con[2])
    # Flanged steel mast boot with gusset plates
    c.polygon([(19, 47), (28, 47), (31, 54), (16, 54)], ink[0])
    c.polygon([(20, 48), (27, 48), (29, 53), (18, 53)], cha[3])
    c.vline(21, 48, 53, stl[4])
    c.vline(25, 48, 53, stl[2])

    # Guy-wire anchor stakes on left & right + taut steel cables up to collar y=34
    for gx in (5, 41):
        c.rect(gx, 54, gx + 2, 59, ink[0])
        c.vline(gx + 1, 55, 58, cha[4])
    c.line(6, 55, 21, 34, stl[3])
    c.line(42, 55, 26, 34, stl[2])

    # Tall salvaged tubular steel mast (x=21..26, y=19..49)
    c.rect(21, 19, 26, 49, ink[0])
    for y in range(20, 49):
        c.px(22, y, stl[5])
        c.px(23, y, ibu[5])
        c.px(24, y, ibu[3])
        c.px(25, y, stl[2])
    # Welded pipe-joint collars & rust streaks + climbing rungs
    for cy in (27, 34, 42):
        c.rect(20, cy, 27, cy + 2, ink[0])
        c.hline(21, 26, cy + 1, cha[4] if cy == 34 else stl[4])
    for ry in range(24, 47, 5):
        c.hline(19, 20, ry, ink[0])
        c.px(19, ry, stl[4])
        c.hline(27, 28, ry + 2, ink[0])
        c.px(28, ry + 2, stl[3])
    # Red power cable spiralling down mast
    for sy in range(21, 51, 4):
        c.px(23, sy, red[4])
        c.px(24, sy + 1, red[3])

    # Salvaged sheet-metal tail vane extending up-right behind nacelle (x=29..43, y=8..18)
    c.polygon([(28, 15), (42, 9), (44, 15), (29, 18)], ink[0])
    c.polygon([(29, 15), (41, 10), (43, 14), (29, 17)], aka[5])
    c.line(30, 15, 41, 10, aka[6])
    c.line(34, 12, 35, 16, cha[3])  # bolted scrap seam

    # Generator nacelle housing in 3/4 view (x=16..31, y=12..20)
    c.rect(16, 12, 31, 20, ink[0])
    # Top plane of nacelle
    c.rect(17, 13, 30, 15, til[5])
    c.hline(17, 30, 13, cwh[4])
    # Cylindrical side wall of nacelle with cooling vents
    c.rect(17, 16, 30, 19, til[3])
    c.hline(17, 30, 19, til[1])
    for vx in (22, 24, 26, 28):
        c.vline(vx, 16, 18, ink[1])

    # Three asymmetrical salvaged turbine blades radiating from front spinner hub (cx=18, cy=16)
    # Blade 1: sweeping up-left to (4, 3)
    c.polygon([(17, 15), (19, 13), (6, 2), (3, 4)], ink[0])
    c.polygon([(17, 14), (18, 13), (6, 3), (4, 4)], cwh[4])
    c.line(6, 3, 17, 13, cwh[5])
    c.polygon([(6, 3), (8, 5), (6, 6), (4, 4)], red[4])

    # Blade 2: sweeping up-right to (34, 2)
    c.polygon([(19, 14), (21, 16), (35, 4), (33, 2)], ink[0])
    c.polygon([(19, 15), (20, 15), (34, 4), (33, 3)], stl[5])
    c.polygon([(31, 5), (34, 4), (33, 3), (30, 4)], red[4])

    # Blade 3: sweeping down-left in foreground to (9, 34)
    c.polygon([(16, 17), (19, 18), (11, 35), (8, 33)], ink[0])
    c.polygon([(17, 18), (18, 18), (10, 34), (9, 33)], cwh[3])
    c.line(17, 18, 9, 33, cwh[5])
    c.polygon([(9, 31), (11, 32), (10, 34), (9, 33)], yel[4])

    # Nose cone spinner hub at (18, 16)
    c.ellipse(18, 16, 3.2, 3.2, ink[0])
    c.ellipse(18, 16, 2.2, 2.2, aka[5])
    c.px(17, 15, aka[7])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-pwr-bat — 48x48px (3x3, Class A)
# 축전지 뱅크 보관함 — Corrugated metal battery bank shed with thick red power cables.
# ---------------------------------------------------------------------------
def make_pwr_bat() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]
    yel = R["yellow"]
    kur = R["kuro"]

    # Ground shadow & concrete/steel pallet base (y=38..45)
    c.rect(3, 40, 45, 45, ink[1])
    c.rect(4, 38, 40, 44, ink[0])
    c.rect(5, 39, 39, 40, con[4])
    c.rect(5, 41, 39, 43, con[2])
    for vx in (9, 21, 33):
        c.rect(vx, 41, vx + 3, 43, ink[0])

    # Corrugated metal shed body (x=5..39, y=7..39)
    # 1) Distinct 3/4 sloped corrugated roof plane (y=6..17)
    c.polygon([(7, 6), (37, 6), (40, 16), (4, 16)], ink[0])
    for y in range(7, 16):
        t = (y - 7) / 8.0
        xl = int(round(7 - 2 * t))
        xr = int(round(37 + 2 * t))
        for x in range(xl, xr + 1):
            rib = (x - 5) % 4
            if rib == 0:
                col = ibu[6]
            elif rib == 1:
                col = ibu[5]
            elif rib == 2:
                col = ibu[4]
            else:
                col = ibu[3]
            c.px(x, y, col)
    # Roof front eave lip & rust patch + small exhaust vent cap
    c.rect(4, 16, 40, 18, ink[0])
    c.hline(5, 39, 17, stl[4])
    c.rect(12, 10, 17, 13, cha[3])
    c.hline(13, 16, 11, cha[4])
    c.rect(28, 4, 33, 8, ink[0])
    c.rect(29, 5, 32, 7, stl[5])
    c.hline(29, 32, 5, stl[6])

    # 2) Shed front wall (x=5..39, y=18..38)
    c.rect(5, 18, 39, 38, ink[0])
    c.rect(6, 19, 38, 37, ibu[3])
    # Left closed louvered door (x=7..20, y=20..36)
    c.frame(7, 20, 20, 36, ink[0])
    c.rect(8, 21, 19, 35, stl[3])
    c.vline(8, 21, 35, stl[4])
    # Louver vents
    for ly in (23, 25, 27):
        c.hline(10, 17, ly, ink[0])
        c.hline(10, 17, ly + 1, stl[4])
    # High-voltage yellow hazard plaque on left door
    c.rect(11, 30, 16, 34, ink[0])
    c.rect(12, 31, 15, 33, yel[4])
    c.px(13, 31, yel[5])
    c.px(14, 32, red[4])

    # Right open battery-rack bay (x=22..37, y=20..36) showing 2 shelves of deep-cycle cells!
    c.rect(22, 20, 37, 36, ink[0])
    c.rect(23, 21, 36, 35, kur[1])
    # Steel shelf divider
    c.hline(23, 36, 28, stl[4])
    for shelf_y in (22, 29):
        for bx in (24, 28, 32):
            c.rect(bx, shelf_y, bx + 3, shelf_y + 5, blu[2])
            c.hline(bx, bx + 3, shelf_y, blu[4])
            c.px(bx, shelf_y, red[4])       # + terminal
            c.px(bx + 2, shelf_y, tel[4])   # LED charge bar
        # Copper busbar linking cells
        c.hline(24, 35, shelf_y + 1, cha[6])

    # Thick armored RED & BLACK power cables snaking out right gland onto ground (x=38..46, y=27..44)
    c.rect(38, 26, 41, 31, ink[0])
    c.rect(39, 27, 40, 30, cha[5])
    # Twin heavy red cables + black ground cable
    for step in range(14):
        cy = 29 + step
        cx_r = min(45, 40 + (step // 2))
        c.rect(cx_r - 1, cy, cx_r + 2, cy + 1, ink[0])
        c.px(cx_r, cy, red[5] if step < 7 else red[4])
        c.px(cx_r + 1, cy, red[3])
        c.px(cx_r - 1, min(44, cy + 1), kur[2])
    c.hline(41, 46, 43, red[4])
    c.hline(40, 46, 44, ink[0])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-pwr-pyl — 48x64px (3x4, Class A)
# 송전 분배 철탑 — Rusted lattice steel power pylon with ceramic insulators.
# ---------------------------------------------------------------------------
def make_pwr_pyl() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    ert = R["earth"]

    # 3/4 Four-corner concrete pier footings (rear pair higher y=50..55, front pair y=55..61)
    for fx, fy in ((13, 50), (31, 50)):
        c.rect(fx, fy, fx + 4, fy + 5, ink[0])
        c.rect(fx + 1, fy + 1, fx + 3, fy + 4, con[2])
        c.hline(fx + 1, fx + 3, fy + 1, con[4])

    # Rear lattice legs (darker steel for crisp 3D depth)
    c.line(15, 50, 22, 7, stl[1])
    c.line(33, 50, 25, 7, stl[1])

    # Front concrete pier footings & ground dust
    c.rect(8, 59, 39, 61, ink[1])
    for fx in (9, 34):
        c.rect(fx, 54, fx + 5, 61, ink[0])
        c.rect(fx + 1, 55, fx + 4, 57, con[4])
        c.hline(fx + 1, fx + 4, 55, con[5])
        c.rect(fx + 1, 58, fx + 4, 60, con[2])
        c.px(fx - 1, 60, ert[3])
        c.px(fx + 6, 60, ert[2])

    # Front tapered steel angle-iron legs rising from (11, 54) & (36, 54) to crown (21, 5) & (26, 5)
    levels = [54, 45, 36, 27, 18, 10, 5]

    def leg_x(y_val: float) -> tuple[int, int]:
        t = (54.0 - y_val) / 49.0
        xl = int(round(11 + 10 * t))
        xr = int(round(36 - 10 * t))
        return xl, xr

    # Draw X-bracing lattice bays between levels
    for i in range(len(levels) - 1):
        yb = levels[i]
        yt = levels[i + 1]
        bl, br = leg_x(yb)
        tl, tr = leg_x(yt)
        c.line(bl, yb, tr, yt, ink[0])
        c.line(br, yb, tl, yt, ink[0])
        c.line(bl + 1, yb, tr, yt + 1, cha[3] if i % 2 == 1 else stl[3])
        c.line(br - 1, yb, tl, yt + 1, stl[3])
        # Horizontal tie girder
        c.hline(tl, tr, yt, ink[0])
        c.hline(tl, tr, yt + 1, cha[4] if i == 2 else stl[4])

    # Bold outer front legs with top-left highlight & rust joints
    for y in range(5, 55):
        xl, xr = leg_x(y)
        c.px(xl - 1, y, ink[0])
        c.px(xl, y, cha[4] if y in (27, 28, 44, 45) else stl[5])
        c.px(xl + 1, y, ink[0])
        c.px(xr - 1, y, ink[0])
        c.px(xr, y, cha[3] if y in (19, 20, 36, 37) else stl[3])
        c.px(xr + 1, y, ink[0])

    # Pole-mounted grey transformer drum strapped mid-tower (x=19..28, y=34..42)
    c.rect(19, 34, 28, 42, ink[0])
    c.ellipse(23.5, 34.5, 4.2, 1.5, stl[5])
    c.rect(20, 35, 27, 41, stl[3])
    c.vline(21, 35, 41, stl[5])
    c.vline(26, 35, 41, stl[2])

    # Two wide horizontal cross-arms (upper y=12..15, lower y=24..27) + ceramic bell insulators
    arms = [
        (7, 40, 12, [8, 39]),
        (3, 44, 24, [5, 13, 34, 42]),
    ]
    for ax0, ax1, ay, ins_xs in arms:
        # Tapered truss top + front bar
        c.rect(ax0, ay, ax1, ay + 3, ink[0])
        c.hline(ax0 + 1, ax1 - 1, ay + 1, stl[5])
        c.hline(ax0 + 1, ax1 - 1, ay + 2, cha[3])
        # Diagonal brace struts up to tower
        tl, tr = leg_x(ay - 4)
        c.line(ax0 + 3, ay, tl, ay - 4, stl[3])
        c.line(ax1 - 3, ay, tr, ay - 4, stl[2])
        # Hanging glass/ceramic bell insulator strings
        for ix in ins_xs:
            c.rect(ix - 1, ay + 3, ix + 1, ay + 9, ink[0])
            for by in range(ay + 4, ay + 9):
                c.px(ix, by, gls[5] if (by - ay) % 2 == 0 else cwh[4])
                if (by - ay) % 2 == 0:
                    c.px(ix - 1, by, gls[4])
                    c.px(ix + 1, by, gls[3])

    # Drooping jumper cables linking upper & lower insulator tips
    c.line(8, 21, 5, 33, kur[1])
    c.line(39, 21, 42, 33, kur[1])
    # Lightning rod spike at crown
    c.vline(23, 1, 5, ink[0])
    c.vline(24, 2, 5, stl[5])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-pwr-rel — 48x32px (3x2, Class B)
# 전력 케이블 릴 수레 — Wheeled steel reel dispensing armored black power cable.
# ---------------------------------------------------------------------------
def make_pwr_rel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    ced = R["cedar"]
    wod = R["wood"]
    yel = R["yellow"]
    red = R["red"]

    # Ground shadow
    c.rect(4, 26, 43, 29, ink[1])

    # Dispensed armored black power cable snaking onto ground to front-right + heavy plug
    c.rect(26, 23, 39, 27, ink[0])
    c.hline(27, 38, 24, kur[4])
    c.hline(27, 38, 25, kur[2])
    c.px(31, 24, yel[4])
    c.px(35, 24, yel[4])
    # Industrial brass & red 3-phase connector plug resting at (39..45, 24..28)
    c.rect(39, 23, 45, 28, ink[0])
    c.rect(40, 24, 42, 27, red[4])
    c.hline(40, 42, 24, red[5])
    c.rect(43, 25, 44, 26, cha[6])

    # Tubular steel push-handle frame on left (x=2..11, y=8..25)
    c.rect(2, 8, 8, 11, ink[0])
    c.hline(3, 7, 9, aka[5])
    c.line(6, 10, 11, 24, ink[0])
    c.line(7, 10, 12, 24, aka[4])

    # Large horizontal cable spool drum in 3/4 view (x=10..34, y=3..23)
    # Wound coils of thick armored black cable across drum core (x=13..31, y=5..21)
    c.rect(13, 4, 31, 22, ink[0])
    for cx_w in range(14, 31, 3):
        for y in range(5, 22):
            ny = (y - 13.0) / 8.5
            if ny < -0.5:
                col = kur[4]
            elif ny < 0.0:
                col = kur[5] if (cx_w % 2 == 0) else kur[4]
            elif ny < 0.45:
                col = kur[2]
            else:
                col = kur[1]
            c.px(cx_w, y, col)
            if cx_w + 1 <= 30:
                c.px(cx_w + 1, y, kur[max(0, kur.index(col) - 1)])
        if cx_w + 2 <= 30:
            c.vline(cx_w + 2, 5, 21, ink[0])
    # Yellow voltage band tags on wound cable
    c.px(18, 9, yel[4])
    c.px(26, 12, yel[4])

    # Right spool wooden/steel flange rim (cx=32, cy=13)
    c.ellipse(32, 13, 3.0, 9.8, ink[0])
    c.ellipse(31.6, 13, 2.0, 8.8, wod[3])
    c.ellipse(31.3, 13, 1.3, 8.0, ced[4])

    # Left circular spool flange face visible in 3/4 view (cx=12, cy=13, rx=4.2, ry=9.8)
    c.ellipse(12, 13, 4.2, 9.8, ink[0])
    c.ellipse(12, 13, 3.2, 8.8, ced[3])
    c.ellipse(11.7, 12.6, 2.4, 7.2, ced[4])
    # Steel rim band & central axle hub + crank
    c.ellipse(12, 13, 1.6, 2.6, ink[0])
    c.px(12, 13, stl[5])

    # Front A-frame support strut & right stabilizer foot
    c.line(12, 13, 10, 26, ink[0])
    c.line(13, 14, 11, 26, stl[4])
    c.line(12, 13, 16, 26, ink[0])
    c.rect(33, 19, 36, 28, ink[0])
    c.vline(34, 20, 27, aka[4])

    # Heavy knobby rubber cart wheels at bottom (cx=13, cy=25) & rear-right (cx=29, cy=25)
    for wx in (13, 29):
        c.ellipse(wx, 25, 3.8, 3.8, ink[0])
        c.ellipse(wx, 25, 2.8, 2.8, kur[2])
        c.ellipse(wx, 25, 1.3, 1.3, stl[4])
        c.px(wx, 25, stl[6])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-pwr-trf — 48x32px (3x2, Class B)
# 구리 코일 승압 변압기 — Open-frame salvaged copper-coil transformer box on concrete pad.
# ---------------------------------------------------------------------------
def make_pwr_trf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    red = R["red"]

    # Concrete equipment pad base (x=3..44, y=23..30)
    c.rect(3, 23, 44, 30, ink[0])
    c.rect(4, 24, 43, 26, con[4])
    c.hline(4, 43, 24, con[5])
    c.rect(4, 27, 43, 29, con[2])
    for bx in (6, 41):
        c.px(bx, 25, stl[5])
        c.px(bx, 28, con[1])

    # Left & right vertical oil-cooling radiator fins (x=5..9 & x=38..42, y=11..24)
    for fx0 in (5, 38):
        c.rect(fx0, 11, fx0 + 4, 24, ink[0])
        for fx in (fx0 + 1, fx0 + 3):
            c.vline(fx, 12, 23, ibu[4] if fx0 == 5 else ibu[3])
            c.px(fx, 12, stl[5])
        c.vline(fx0 + 2, 12, 23, ink[1])

    # Open-frame laminated silicon-steel transformer core yoke (x=9..38, y=7..24)
    c.rect(9, 7, 38, 24, ink[0])
    # Distinct 3/4 top yoke plane (y=8..11)
    c.rect(10, 8, 37, 11, stl[4])
    c.hline(10, 37, 8, stl[6])
    c.hline(10, 37, 10, ibu[3])
    # Bottom clamping channel sitting on concrete pad
    c.rect(10, 22, 37, 23, stl[3])
    # Central iron core pillar
    c.rect(22, 12, 25, 22, ibu[2])
    c.vline(23, 12, 21, stl[4])

    # Dual fat exposed COPPER COIL windings in left (x=12..21) & right (x=26..35) windows!
    for wx0 in (12, 26):
        c.rect(wx0 - 1, 12, wx0 + 9, 21, ink[0])
        for y in range(12, 22):
            for dx in range(9):
                x = wx0 + dx
                # Cylindrical metallic copper shading + vertical wire turns
                if dx in (0, 8):
                    col = cha[3]
                elif dx in (1, 2):
                    col = aka[6] if (x + y) % 2 == 0 else cha[6]
                elif dx == 3:
                    col = aka[7] if y < 17 else cha[7]
                elif dx in (4, 5):
                    col = cha[5]
                else:
                    col = cha[4] if y < 18 else cha[2]
                c.px(x, y, col)
        # Insulating paper tape band across middle of coil
        c.hline(wx0, wx0 + 8, 16, yel[3])
        c.hline(wx0 + 1, wx0 + 4, 16, yel[4])

    # Three ribbed ceramic high-voltage bushings rising from top yoke (x=14, 23, 33, y=1..8)
    for bx in (14, 23, 33):
        c.rect(bx - 2, 2, bx + 2, 8, ink[0])
        for by in range(3, 8):
            if by % 2 == 1:
                c.hline(bx - 1, bx + 1, by, cwh[5])
                c.px(bx + 1, by, cwh[3])
            else:
                c.px(bx, by, cwh[3])
        # Brass terminal stud at tip
        c.vline(bx, 1, 2, cha[7])

    # Front yellow lightning hazard tag & braided copper ground strap on right
    c.rect(22, 18, 25, 21, yel[4])
    c.px(23, 19, red[4])
    c.line(37, 22, 41, 26, cha[6])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-pwr-mtr — 32x48px (2x3, Class A)
# 전압 계측 분전함 — Weathered steel junction box with analog voltmeter and switches.
# ---------------------------------------------------------------------------
def make_pwr_mtr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    til = R["tile"]
    con = R["concrete"]
    cha = R["cha"]
    wht = R["white"]
    red = R["red"]
    grn = R["green"]
    aka = R["aka"]
    yel = R["yellow"]
    kur = R["kuro"]

    # Ground shadow & twin concrete post footings (y=39..45)
    c.rect(4, 41, 27, 45, ink[1])
    for px0 in (6, 22):
        c.rect(px0, 33, px0 + 3, 44, ink[0])
        c.vline(px0 + 1, 34, 40, stl[4])
        c.vline(px0 + 2, 34, 40, stl[2])
        c.rect(px0 - 1, 40, px0 + 4, 45, ink[0])
        c.rect(px0, 41, px0 + 3, 44, con[3])
        c.hline(px0, px0 + 3, 41, con[4])

    # Bundled steel conduit pipes & black cable loop beneath box (y=34..43)
    c.rect(12, 34, 15, 43, ink[0])
    c.vline(13, 35, 42, cha[5])
    c.vline(14, 35, 42, stl[3])
    c.line(17, 34, 20, 41, kur[1])
    c.line(18, 34, 21, 41, kur[2])

    # Main junction cabinet body (x=4..27, y=6..34)
    c.rect(4, 6, 27, 34, ink[0])
    # Distinct 3/4 sloped rain-hood top plane (y=7..12)
    c.rect(5, 7, 26, 11, stl[4])
    c.hline(5, 26, 7, stl[6])
    c.hline(5, 26, 8, stl[5])
    c.hline(4, 27, 12, ink[0])
    # Rust patches on hood
    c.rect(19, 8, 23, 10, cha[4])
    c.px(20, 8, cha[5])

    # Recessed industrial blue-grey enamel front door (x=5..26, y=13..33)
    c.rect(5, 13, 26, 33, til[3])
    c.vline(5, 13, 33, til[4])
    c.hline(5, 26, 33, til[1])
    c.frame(7, 14, 24, 31, til[1])

    # Twin analog circular voltmeter & ammeter dials (y=15..22)
    for dx in (11, 19):
        c.ellipse(dx, 18.5, 3.3, 3.3, ink[0])
        c.ellipse(dx, 18.5, 2.3, 2.3, wht[5])
        c.px(dx, 19, ink[1])
        c.px(dx - 1 if dx == 11 else dx + 1, 18, red[4])  # red meter needle!

    # Pilot status LEDs (green OK, glowing amber load)
    c.px(9, 24, grn[5])
    c.px(10, 24, grn[3])
    c.px(13, 24, aka[6])
    c.px(14, 24, aka[4])

    # Row of metal toggle breaker switches + yellow warning stripe
    for sx in (9, 12, 15, 18):
        c.rect(sx, 26, sx + 1, 28, ink[0])
        c.px(sx, 26, stl[6])
    c.hline(9, 19, 30, yel[4])
    c.px(11, 30, kur[1])
    c.px(15, 30, kur[1])

    # Heavy red knife-switch disconnect handle mounted on right side of box (x=27..30, y=17..25)
    c.rect(27, 18, 29, 24, ink[0])
    c.vline(28, 19, 23, stl[4])
    c.rect(27, 15, 30, 18, ink[0])
    c.rect(28, 16, 29, 17, red[4])
    c.px(28, 16, red[5])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-pwr-lad — 32x48px (2x3, Class A)
# 정비용 철제 작업 사다리 — Rolling steel maintenance step-ladder with handrail.
# ---------------------------------------------------------------------------
def make_pwr_lad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    aka = R["aka"]
    cha = R["cha"]
    kur = R["kuro"]

    # Ground shadow & rolling base frame (x=3..28, y=38..45)
    c.rect(4, 42, 28, 45, ink[1])
    # 4 caster wheels (2 rear at y=39, 2 front at y=43 for 3/4 depth)
    for wx, wy in ((8, 39), (25, 39), (5, 43), (22, 43)):
        c.rect(wx - 1, wy - 1, wx + 2, wy + 2, ink[0])
        c.rect(wx, wy, wx + 1, wy + 1, kur[2])
        c.px(wx, wy - 1, stl[5])

    # Base steel rectangle bars in 3/4 parallelogram
    c.line(5, 41, 22, 41, ink[0])
    c.line(5, 42, 22, 42, stl[4])
    c.line(8, 37, 25, 37, stl[2])
    c.line(5, 41, 8, 37, stl[3])
    c.line(22, 41, 25, 37, stl[3])

    # Rear vertical tower uprights supporting top platform (x=18..26, y=14..41)
    for ux, col_u in ((19, stl[3]), (25, stl[4])):
        c.vline(ux - 1, 14, 40, ink[0])
        c.vline(ux, 14, 40, col_u)
        c.vline(ux + 1, 14, 40, ink[0])
    # Cross-brace X on rear uprights
    c.line(20, 20, 24, 35, stl[2])
    c.line(24, 20, 20, 35, cha[3])

    # Top safety handrail cage in weathered safety orange-yellow (x=15..27, y=3..15)
    # Rear rail & front rail
    c.frame(17, 3, 27, 13, ink[0])
    c.hline(18, 26, 4, aka[5])
    c.vline(26, 4, 13, aka[5])
    c.frame(14, 6, 24, 16, ink[0])
    c.hline(15, 23, 7, aka[6])
    c.vline(15, 7, 15, aka[6])
    c.vline(23, 7, 15, aka[5])
    c.line(15, 7, 18, 4, aka[6])
    c.line(23, 7, 26, 4, aka[6])

    # Top diamond-plate steel work platform (x=14..27, y=14..18)
    c.polygon([(17, 13), (27, 13), (24, 17), (14, 17)], ink[0])
    c.polygon([(18, 14), (26, 14), (23, 16), (15, 16)], stl[5])
    c.hline(15, 23, 16, stl[6])
    c.hline(14, 24, 18, stl[2])

    # Angled climbing stair stringers & safety handrails sloping down-left to front base
    # Back stair stringer & handrail
    c.line(17, 14, 7, 38, stl[2])
    c.line(17, 5, 7, 29, aka[4])
    c.vline(7, 29, 38, aka[4])

    # 5 horizontal non-slip steel step treads (distinct bright top plane + dark front lip!)
    steps = [
        (13, 21, 20),
        (11, 19, 25),
        (9, 17, 30),
        (7, 15, 35),
        (5, 13, 39),
    ]
    for sx0, sx1, sy in steps:
        c.rect(sx0, sy - 1, sx1, sy + 2, ink[0])
        c.hline(sx0 + 1, sx1 - 1, sy, stl[5])
        c.px(sx0 + 2, sy, stl[6])
        c.px(sx0 + 5, sy, stl[6])
        c.hline(sx0 + 1, sx1 - 1, sy + 1, stl[2])

    # Foreground stair stringer & safety orange handrail
    c.line(15, 17, 5, 41, ink[0])
    c.line(16, 17, 6, 41, stl[4])
    c.line(14, 7, 4, 31, ink[0])
    c.line(15, 7, 5, 31, aka[6])
    c.rect(4, 31, 6, 41, ink[0])
    c.vline(5, 31, 40, aka[5])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-pwr-arc — 64x48px (4x3, Class A)
# 전선 지지 아치 게이트 — Steel pipe gantry arching insulated cables across a path.
# ---------------------------------------------------------------------------
def make_pwr_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    gls = R["glass"]
    kur = R["kuro"]

    # Left & right concrete bollard bases leaving central walkable path (x=15..48) open!
    for bx in (3, 50):
        c.rect(bx - 1, 41, bx + 11, 45, ink[1])
        c.rect(bx, 35, bx + 10, 44, ink[0])
        # 3/4 top face of concrete pier
        c.rect(bx + 1, 36, bx + 9, 38, con[4])
        c.hline(bx + 1, bx + 9, 36, con[5])
        # Front face of concrete pier with hazard stripes
        c.rect(bx + 1, 39, bx + 9, 43, con[2])
        for hx in range(bx + 1, bx + 9, 2):
            c.px(hx, 40, yel[4])
            c.px(hx + 1, 41, yel[4])

    # Vertical twin-pipe lattice gantry legs on left (x=5..11) and right (x=52..58)
    for lx in (5, 52):
        # Rear pipe column
        c.rect(lx + 4, 9, lx + 6, 36, ink[0])
        c.vline(lx + 5, 10, 35, stl[2])
        # Front pipe column
        c.rect(lx, 11, lx + 3, 37, ink[0])
        c.vline(lx + 1, 12, 36, stl[5])
        c.vline(lx + 2, 12, 36, stl[3])
        # Horizontal rungs & rust patches between front/rear pipes
        for ry in range(14, 35, 5):
            c.hline(lx + 3, lx + 4, ry, cha[4] if ry % 2 == 0 else stl[3])
        c.rect(lx + 1, 24, lx + 2, 27, cha[4])

    # Angled knee-braces supporting overhead arch corners
    c.line(8, 18, 16, 11, ink[0])
    c.line(8, 17, 15, 11, stl[4])
    c.line(55, 18, 47, 11, ink[0])
    c.line(55, 17, 48, 11, stl[3])

    # Overhead arched steel pipe truss gantry spanning x=5..58, y=3..13
    # Distinct 3/4 top cable-tray plane (y=3..7) + front truss face (y=8..11)
    c.polygon([(8, 3), (55, 3), (58, 7), (5, 7)], ink[0])
    c.polygon([(9, 4), (54, 4), (57, 6), (6, 6)], ibu[5])
    c.hline(9, 54, 4, stl[6])
    # Heavy red & black power conduits lying along top tray plane
    c.hline(9, 54, 5, red[4])
    c.hline(8, 55, 6, kur[2])

    # Front truss girder bar (y=7..12)
    c.rect(5, 7, 58, 12, ink[0])
    c.hline(6, 57, 8, stl[5])
    c.hline(6, 57, 11, stl[3])
    # Open truss triangles along front girder
    for tx in range(8, 54, 6):
        c.rect(tx, 9, tx + 3, 10, ibu[2])
        c.px(tx + 4, 9, cha[4])

    # Central amber clearance beacon lamp mounted front-center of arch (x=30..33, y=6..11)
    c.rect(29, 6, 34, 11, ink[0])
    c.rect(30, 7, 33, 10, aka[6])
    c.px(31, 7, yel[5])

    # Hanging ceramic insulators & festooned catenary loops of heavy insulated cables (y=12..19)
    hooks = [11, 22, 32, 42, 52]
    for hx in hooks:
        c.rect(hx - 1, 12, hx + 1, 14, ink[0])
        c.px(hx, 13, gls[5])
    for i in range(len(hooks) - 1):
        x0, x1 = hooks[i], hooks[i + 1]
        span = x1 - x0
        for dx in range(span + 1):
            t = dx / span
            sag = int(round(4.0 * math.sin(math.pi * t)))
            cy = 14 + sag
            c.px(x0 + dx, cy, kur[1])
            c.px(x0 + dx, cy + 1, ink[0])
            if dx % 2 == 0:
                c.px(x0 + dx, cy - 1, red[3] if i % 2 == 0 else kur[3])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-pwr-pad — 48x32px (3x2, Class D, decal=True)
# 접지 콘크리트 패드 — Flat cracked concrete equipment pad decal with anchor bolts.
# ---------------------------------------------------------------------------
def make_pwr_pad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    cha = R["cha"]
    ert = R["earth"]

    # Feathered sandy wasteland dirt skirt around weathered concrete equipment pad (NO box border)
    for y in range(2, 30):
        for x in range(2, 46):
            wob = 0.9 * math.sin(x * 0.55 + y * 0.8) + 0.7 * math.cos(x * 0.9 - y * 0.4)
            in_skirt = (3 + wob <= x <= 44 - wob) and (3 + wob * 0.6 <= y <= 28 - wob * 0.6)
            in_slab = (5 + wob * 0.4 <= x <= 42 - wob * 0.4) and (5 + wob * 0.3 <= y <= 26 - wob * 0.3)
            if in_slab:
                # Calm walkable concrete surface
                if y <= 6:
                    col = con[4]
                elif y >= 25:
                    col = pav[2]
                else:
                    col = con[3] if (x * 5 + y * 3) % 7 != 0 else pav[3]
                c.px(x, y, col)
            elif in_skirt:
                col = ert[3] if (x + y) % 2 == 0 else ert[2]
                c.px(x, y, col)

    # Subtle oil/grease equipment stain in center & expansion joint groove
    c.ellipse(24, 15.5, 6.5, 4.0, pav[2])
    c.ellipse(24, 15.5, 3.8, 2.2, asp[2])
    c.hline(6, 41, 15, pav[2])
    c.vline(24, 6, 25, pav[2])

    # Branching hairline cracks across concrete slab
    c.line(13, 6, 17, 13, pav[1])
    c.line(14, 6, 18, 13, con[4])
    c.line(33, 25, 29, 19, pav[1])
    c.line(34, 25, 30, 19, con[4])

    # Four rusted steel corner mounting baseplates with anchor bolt studs
    for px0, py0 in ((8, 7), (35, 7), (8, 20), (35, 20)):
        c.rect(px0, py0, px0 + 4, py0 + 3, stl[2])
        c.hline(px0, px0 + 4, py0, stl[3])
        c.px(px0 + 1, py0 + 1, stl[5])
        c.px(px0 + 3, py0 + 2, cha[4])

    # Copper grounding rod collar & braided copper ground strap at bottom-center
    c.rect(22, 21, 26, 24, asp[1])
    c.rect(23, 22, 25, 23, cha[5])
    c.px(23, 22, cha[6])
    c.hline(24, 29, 23, cha[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-pwr-sol", 4, 3, "Class A", make_pwr_sol),
    ("wl-w03-pwr-trb", 3, 4, "Class A", make_pwr_trb),
    ("wl-w03-pwr-bat", 3, 3, "Class A", make_pwr_bat),
    ("wl-w03-pwr-pyl", 3, 4, "Class A", make_pwr_pyl),
    ("wl-w03-pwr-rel", 3, 2, "Class B", make_pwr_rel),
    ("wl-w03-pwr-trf", 3, 2, "Class B", make_pwr_trf),
    ("wl-w03-pwr-mtr", 2, 3, "Class A", make_pwr_mtr),
    ("wl-w03-pwr-lad", 2, 3, "Class A", make_pwr_lad),
    ("wl-w03-pwr-arc", 4, 3, "Class A", make_pwr_arc),
    ("wl-w03-pwr-pad", 3, 2, "Class D (decal)", make_pwr_pad),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b05 Solar & Wind Power Outpost (4x QA + 1x | wasteland-ruins.json)",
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

        short_id = item_id.replace("wl-w03-", "")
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
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
