#!/usr/bin/env python3
"""1-Pass pixel-art generator for WL05 batch wl05_b02.

World: wasteland_ruins / Pack: wl05_convoy_oasis_radio_arena / Batch: wl05_b02
Title: 황무지 오아시스 정수탑·풍력터빈·태양광·선인장·온실 (10)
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
# 1. wl-w05-oas-wtr (3x4 = 48x64, Class C)
# Stilted rusted corrugated-metal wasteland water purification tower dripping
# clear cyan water into tank.
# ---------------------------------------------------------------------------
def make_oas_wtr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    gls = R["glass"]
    blu = R["blue"]
    wod = R["wood"]
    ced = R["cedar"]
    con = R["concrete"]

    # Ground contact shadow
    c.ellipse(24.0, 59.5, 19.5, 3.0, R["ink"][1])

    # Rear recessed steel legs & cross-brace (3/4 depth)
    c.line(15, 32, 11, 55, stl[1])
    c.line(31, 32, 35, 55, stl[1])
    c.line(14, 36, 33, 52, kur[2])
    c.line(32, 36, 13, 52, kur[2])

    # Foreground X-bracing & mid horizontal girder (y=33..58)
    c.line(11, 34, 35, 56, cha[3])
    c.line(35, 34, 11, 56, stl[3])
    c.hline(9, 37, 45, stl[3])
    c.hline(9, 37, 46, kur[2])

    # Foreground splayed I-beam stilts + concrete footing blocks
    for side, (xt, xb) in enumerate(((12, 7), (33, 38))):
        for y in range(32, 58):
            t = (y - 32) / 26.0
            lx = int(round(xt + (xb - xt) * t))
            c.px(lx, y, stl[4] if side == 0 else stl[3])
            c.px(lx + 1, y, cha[4] if y % 6 in (0, 1) else stl[2])
    for fx in (5, 36):
        c.rect(fx, 57, fx + 5, 60, con[3])
        c.hline(fx, fx + 5, 57, con[5])

    # --- Lower Cyan Settling Catch-Tank & Filter Pipe on Right Base (x=26..42, y=46..60) ---
    c.rect(28, 49, 41, 59, blu[2])
    c.vline(29, 49, 59, blu[4])
    c.vline(30, 49, 59, blu[3])
    c.hline(28, 41, 54, ibu[4])
    # Open 3/4 top rim of catch basin brimming with clear cyan purified water!
    c.ellipse(34.5, 49.0, 6.6, 2.5, ibu[5])
    c.ellipse(34.5, 49.0, 5.4, 1.7, gls[5])
    c.hline(32, 37, 49, gls[6])

    # Copper/rusted feed pipe descending from main tank bottom into catch basin
    c.vline(24, 33, 43, cha[4])
    c.vline(25, 33, 43, cha[6])
    c.hline(24, 34, 43, cha[5])
    c.vline(34, 43, 46, cha[5])

    # --- Timber & Steel Catwalk Deck Around Tank Base (x=6..41, y=29..33) ---
    c.rect(6, 29, 41, 32, wod[3])
    c.hline(6, 41, 29, ced[4])
    c.hline(6, 41, 32, stl[4])
    # Rusted handrail posts around catwalk
    for px_i in (7, 15, 31, 40):
        c.vline(px_i, 24, 29, cha[4])
    c.hline(7, 40, 24, ibu[5])

    # --- Cylindrical Corrugated-Metal Purification Tank Body (x=10..37, y=8..29) ---
    for x in range(10, 38):
        t = (x - 10) / 27.0
        if t < 0.18:
            base = ibu[4]
        elif t < 0.42:
            base = ibu[6]
        elif t < 0.68:
            base = stl[3]
        elif t < 0.85:
            base = stl[2]
        else:
            base = kur[2]
        c.vline(x, 9, 28, base)
    # Horizontal corrugation ridges & rust bands across tank cylinder
    for ry in range(11, 28, 3):
        c.hline(11, 36, ry, stl[2])
        c.hline(12, 24, ry + 1, ibu[7] if ry % 6 == 2 else ibu[5])
    # Oxidized rust patch plates & steel hoop bands
    c.rect(13, 15, 19, 22, cha[4])
    c.hline(13, 19, 15, cha[6])
    c.hline(10, 37, 14, cha[3])
    c.hline(10, 37, 23, cha[3])

    # Vertical Glowing Clear-Cyan Sight-Glass Filter Tube on Front (x=23..26, y=12..26)
    c.rect(23, 12, 26, 26, kur[1])
    c.vline(24, 13, 25, gls[5])
    c.vline(25, 14, 25, gls[4])

    # --- 3/4 Conical Rusted Sheet-Metal Roof Cap & Vent Finial (y=2..10) ---
    c.poly([(23.5, 3.0), (39.0, 9.0), (8.0, 9.0)], stl[3])
    c.poly([(23.5, 3.0), (24.0, 9.0), (8.0, 9.0)], ibu[5])
    c.line(23, 3, 11, 9, ibu[7])
    c.poly([(23.5, 3.0), (31.0, 9.0), (26.0, 9.0)], cha[4])  # rust roof wedge
    c.hline(8, 39, 9, ibu[6])
    c.vline(23, 1, 3, cha[5])

    c.outline_silhouette(ink)

    # Crisp falling cyan water droplets & sight-glass highlights after outline
    c.px(24, 14, gls[6])
    c.px(24, 19, gls[6])
    c.px(34, 47, gls[6])
    c.px(35, 48, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 2. wl-w05-oas-wnd (3x5 = 48x80, Class C)
# Tall scavenged-steel lattice wasteland wind turbine spinning patched
# scrap-metal rotor blades.
# ---------------------------------------------------------------------------
def make_oas_wnd() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    con = R["concrete"]
    blu = R["blue"]

    # Ground contact shadow
    c.ellipse(24.0, 75.5, 17.5, 2.8, R["ink"][1])

    # --- Base Concrete Anchors & Charge-Controller Battery Box (y=65..77) ---
    for fx in (10, 32):
        c.rect(fx, 73, fx + 5, 76, con[3])
        c.hline(fx, fx + 5, 73, con[5])
    # Salvaged battery & inverter cabinet bolted at tower base (x=17..30, y=67..75)
    c.rect(17, 67, 30, 75, mid[2])
    c.rect(18, 67, 29, 69, mid[4])  # 3/4 top lid
    c.rect(19, 71, 23, 74, blu[3])  # blue truck battery
    c.px(26, 71, R["green"][4])     # charging LED

    # --- Tall Tapered 4-Leg Steel Lattice Mast (y=26..74) ---
    # Rear lattice legs in 3/4 depth
    c.line(22, 27, 15, 72, stl[1])
    c.line(26, 27, 31, 72, stl[1])
    # Diagonal X-lattice bracing tiers up the tower
    tiers = [28, 36, 45, 54, 63, 72]
    for i in range(len(tiers) - 1):
        y_a, y_b = tiers[i], tiers[i + 1]
        xa_l = int(round(20 - (y_a - 27) * 0.18))
        xa_r = int(round(27 + (y_a - 27) * 0.18))
        xb_l = int(round(20 - (y_b - 27) * 0.18))
        xb_r = int(round(27 + (y_b - 27) * 0.18))
        c.line(xa_l, y_a, xb_r, y_b, stl[2])
        c.line(xa_r, y_a, xb_l, y_b, cha[3] if i % 2 == 0 else stl[3])
        c.hline(xa_l, xa_r, y_a, stl[4])
    # Foreground main angled steel legs
    for y in range(27, 74):
        xl = int(round(20 - (y - 27) * 0.18))
        xr = int(round(27 + (y - 27) * 0.18))
        c.px(xl, y, ibu[5])
        c.px(xl + 1, y, stl[3])
        c.px(xr, y, cha[4] if y % 7 < 2 else stl[3])
        c.px(xr - 1, y, stl[1])
    # Red power cable spiraling down mast into base inverter box
    for cy_i in range(30, 67, 6):
        c.line(23, cy_i, 24, cy_i + 4, red[3])

    # --- Dynamo Nacelle Housing & Scrap Tail-Fin Vane (x=19..42, y=20..27) ---
    # Sheet-metal airplane-tail directional vane projecting back-right
    c.poly([(29, 23), (42, 18), (44, 24), (30, 25)], cha[4])
    c.line(30, 23, 42, 19, cha[6])
    c.poly([(37, 20), (42, 18), (43, 22), (38, 23)], yel[4])  # aviation tail stripe
    # Heavy cylindrical generator nacelle (3/4 top + side)
    c.rect(19, 21, 30, 26, mid[2])
    c.hline(19, 30, 21, mid[5])
    c.hline(19, 30, 22, mid[4])
    c.vline(24, 21, 26, cha[4])

    # --- 3 Salvaged Airplane-Wing Scrap Rotor Blades Radiating from Hub (cx=20, cy=23) ---
    hx, hy = 20, 23
    # Blade 1: Sweeping UP-LEFT (to (5, 4))
    c.poly([(hx - 1, hy - 1), (hx + 2, hy - 2), (8, 3), (4, 6)], ibu[5])
    c.line(hx, hy - 2, 7, 4, ibu[7])
    c.poly([(10, 6), (7, 4), (5, 6), (8, 9)], red[3])  # red wingtip warning band
    c.poly([(14, 12), (12, 9), (10, 11), (12, 14)], cha[4])  # riveted rust patch

    # Blade 2: Sweeping UP-RIGHT (to (40, 8))
    c.poly([(hx + 1, hy - 1), (hx + 2, hy + 2), (41, 10), (38, 6)], stl[4])
    c.line(hx + 1, hy - 1, 38, 7, ibu[6])
    c.poly([(35, 8), (38, 6), (40, 9), (37, 11)], red[4])
    c.poly([(28, 14), (32, 11), (33, 14), (29, 17)], yel[4])

    # Blade 3: Sweeping DOWN-LEFT-SOUTH (to (13, 45))
    c.poly([(hx - 2, hy + 1), (hx + 1, hy + 2), (16, 45), (12, 44)], stl[3])
    c.line(hx - 1, hy + 2, 13, 44, ibu[5])
    c.poly([(13, 39), (17, 40), (16, 44), (12, 43)], red[3])
    c.rect(15, 31, 18, 34, cha[4])

    # Central bolted nose-cone spinner hub (cx=20, cy=23)
    c.ellipse(hx, hy, 3.2, 3.2, cha[4])
    c.ellipse(hx - 0.5, hy - 0.5, 2.0, 2.0, cha[6])
    c.px(hx - 1, hy - 1, yel[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. wl-w05-oas-sol (3x2 = 48x32, Class B)
# Angled salvaged blue photovoltaic solar array wired to weathered truck
# batteries on dusty frame.
# ---------------------------------------------------------------------------
def make_oas_sol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    blu = R["blue"]
    nav = R["navy"]
    cwh = R["coolwhite"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(24.0, 28.0, 20.5, 2.5, R["ink"][1])

    # --- Welded Rebar A-Frame Tilt Rack & Rear Struts (x=5..43, y=8..28) ---
    for sx in (8, 24, 40):
        c.line(sx, 8, sx + 2, 25, cha[3])   # rear strut
        c.line(sx, 21, sx - 2, 27, cha[5])  # front foot
    c.hline(6, 41, 25, stl[3])  # lower battery tray rail

    # --- Two Weathered Truck Batteries & Charge Box Under Front Lower Edge (y=21..28) ---
    for bx, col_top in ((10, red[3]), (20, yel[4])):
        c.rect(bx, 22, bx + 7, 27, kur[2])
        c.hline(bx, bx + 7, 22, stl[4])
        c.px(bx + 1, 22, red[4])
        c.px(bx + 5, 22, blu[4])
        c.hline(bx + 1, bx + 6, 24, col_top)
    # Red & black cables snaking from array junction to batteries
    c.line(31, 20, 26, 23, red[4])
    c.line(33, 20, 17, 23, kur[1])

    # --- Tilted 3-Panel Salvaged Blue Photovoltaic Array (x=4..43, y=5..21) ---
    # Aluminum outer frame tilted in 3/4 view (top back edge y=5..6, bottom front lip y=20..21)
    c.poly([(7, 5), (43, 5), (40, 20), (4, 20)], cwh[4])
    c.hline(4, 40, 21, stl[2])  # 3/4 panel thickness lip

    # 3 Distinct Solar Module Sub-Panels Separated by Aluminum Mullions
    panel_spans = [(6, 17), (18, 29), (30, 41)]
    for idx, (px0, px1) in enumerate(panel_spans):
        for py in range(6, 20):
            sh = (20 - py) // 5  # parallelogram 3/4 tilt shift
            x_a = px0 + sh - 1
            x_b = px1 + sh - 1
            # Deep photovoltaic blue gradient (brighter upper-left, deeper lower-right)
            base_col = blu[3] if py < 11 else (blu[2] if py < 16 else nav[2])
            c.hline(x_a, x_b, py, base_col)
            # Crisp photovoltaic cell grid lines (horizontal every 4px + silver vertical busbars)
            if py in (10, 14, 18):
                c.hline(x_a, x_b, py, nav[1])
            for vx in (x_a + 3, x_a + 8):
                if x_a <= vx <= x_b:
                    c.px(vx, py, blu[5] if py % 4 != 0 else cwh[5])

        # Diagonal sky specular reflection across cells
        if idx in (0, 2):
            c.line(px0 + 2, 16, px0 + 8, 8, blu[5])
            c.line(px0 + 3, 16, px0 + 9, 8, cwh[5])
        else:
            # Middle panel has salvaged crack lines + tan duct-tape corner patch!
            c.line(21, 8, 25, 13, cwh[5])
            c.line(25, 13, 28, 12, blu[5])
            c.rect(25, 15, 29, 18, yel[3])
            c.hline(25, 29, 15, yel[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. wl-w05-oas-grh (4x2 = 64x32, Class B)
# Patched plastic-and-rebar wasteland micro-greenhouse nurturing precious
# bright green tomato plants. (CRITICAL: organic multi-lobed leaf clusters!)
# ---------------------------------------------------------------------------
def make_oas_grh() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    sol = R["soil"]
    grn = R["green"]
    lwn = R["lawn"]
    fol = R["foliage"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    red = R["red"]
    blu = R["blue"]

    # Ground contact shadow
    c.ellipse(31.5, 28.5, 28.0, 2.4, R["ink"][1])

    # --- Raised Scrap-Plank & Corrugated Planter Bed (x=4..56, y=18..28) ---
    # Irrigated dark loam soil interior visible in 3/4 top view (y=17..22)
    c.rect(6, 17, 54, 22, sol[1])
    for sx in range(8, 53, 5):
        c.hline(sx, sx + 2, 19, sol[2])

    # --- Organic Multi-Lobed Tomato Leaf Clusters & Stakes Inside Greenhouse! ---
    # 4 distinct lush bush clusters at x=12, 23, 35, 46 — sculpted from irregular 2-3px leaf tufts!
    plant_xs = [12, 23, 35, 46]
    for px_c in plant_xs:
        # Thin rebar/bamboo garden stake rising behind vine
        c.vline(px_c, 9, 20, cha[4])
        # Irregular multi-lobed organic leaf tufts (NEVER smooth circles!)
        tufts = [
            (px_c - 3, 18, fol[2]), (px_c + 2, 18, grn[1]),
            (px_c - 4, 16, grn[2]), (px_c - 1, 16, lwn[2]), (px_c + 3, 16, grn[2]),
            (px_c - 2, 14, lwn[4]), (px_c + 1, 14, grn[3]), (px_c + 4, 15, lwn[2]),
            (px_c - 3, 13, grn[4]), (px_c, 12, lwn[5]), (px_c + 2, 13, grn[3]),
            (px_c - 1, 11, grn[5]),
        ]
        for lx, ly, lcol in tufts:
            c.px(lx, ly, lcol)
            c.px(lx + 1, ly, lcol)
            if (lx + ly) % 2 == 0:
                c.px(lx, ly + 1, grn[2])
        # Bright ripening red & amber cherry tomatoes nestled in foliage!
        c.px(px_c - 2, 15, red[4])
        c.px(px_c + 2, 17, red[3])
        c.px(px_c + 1, 13, R["aka"][6])

    # --- Arched Rebar Hoop-House Ribs & Patched Plastic Sheeting (x=5..55, y=5..21) ---
    # Translucent plastic canopy on left (x=6..21) and right (x=38..54), rolled-up center flap (x=21..38)
    # so the center tomato vines shine directly in crisp natural greens while left/right show plastic tint!
    for y in range(6, 21):
        arch_inset = max(0, int((13 - y) * 0.45)) if y < 13 else 0
        # Left plastic bay (x=6+inset .. 20)
        for x in range(6 + arch_inset, 21):
            if c.get_alpha(x, y) == 0 or y < 12:
                c.px(x, y, gls[6] if (x + y) % 7 == 0 else cwh[3])
            elif (x + y) % 3 == 0:
                c.px(x, y, gls[5])  # semi-sheer plastic shimmer over leaves
        # Right plastic bay (x=39 .. 54-inset)
        for x in range(39, 55 - arch_inset):
            if c.get_alpha(x, y) == 0 or y < 12:
                c.px(x, y, gls[6] if (x - y) % 7 == 0 else cwh[3])
            elif (x + y) % 3 == 0:
                c.px(x, y, gls[5])

    # Rolled-up plastic tarp bundle tied along top center ridge (x=20..39, y=6..8)
    c.rect(20, 6, 39, 8, cwh[4])
    c.hline(21, 38, 6, cwh[5])
    # Duct-tape X patch on right plastic sheet
    c.rect(44, 9, 48, 12, yel[3])
    c.hline(44, 48, 9, yel[4])

    # 5 Rusted Rebar Arched Hoop Ribs Framing Tunnel (x=6, 19, 30, 41, 54)
    for rx in (6, 19, 30, 41, 54):
        c.line(rx, 21, rx + 2, 8, cha[4])
        c.line(rx + 2, 8, rx + 4, 6, cha[5])
    c.hline(9, 54, 5, cha[5])  # top rebar ridge spine

    # Front Planter Box Wall (x=4..55, y=21..28): weathered planks + corrugated steel patch
    c.rect(4, 21, 55, 27, wod[3])
    c.hline(4, 55, 21, ced[4])
    c.hline(4, 55, 24, wod[1])
    c.rect(25, 22, 36, 27, stl[3])
    for gx in range(26, 36, 2):
        c.vline(gx, 22, 27, R["ibushi"][5])

    # Small blue watering can sitting at right end of greenhouse (x=56..61, y=20..27)
    c.rect(56, 22, 60, 27, blu[3])
    c.hline(56, 60, 22, blu[5])
    c.line(56, 24, 54, 21, blu[4])  # spout

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. wl-w05-oas-cac (2x3 = 32x48, Class B)
# Ribbed desert wasteland saguaro cactus cluster accented with thorny ridges
# and tiny amber desert blooms.
# ---------------------------------------------------------------------------
def make_oas_cac() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    sol = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    mid = R["midori"]
    mos = R["moss"]
    fol = R["foliage"]
    yel = R["yellow"]
    aka = R["aka"]
    pnk = R["pink"]

    # Ground contact shadow & rocky desert sand mound (y=39..45)
    c.ellipse(16.0, 43.5, 12.5, 2.6, R["ink"][1])
    c.ellipse(15.5, 42.0, 11.0, 2.8, sol[2])
    c.ellipse(15.0, 41.2, 9.5, 2.0, ear[3])
    # Desert rocks at base
    c.rect(5, 40, 9, 43, stn[2])
    c.hline(6, 8, 40, stn[4])

    # --- Tall Ribbed Central Saguaro Trunk (x=12..19, y=6..42) ---
    c.rect(12, 8, 19, 42, mid[3])
    c.ellipse(15.5, 8.0, 3.8, 2.5, mid[4])
    # Vertical pleated cactus ribs (top-left lit rib -> deep flute grooves -> shaded right rib)
    c.vline(12, 8, 41, mid[5])
    c.vline(13, 7, 42, mos[4])
    c.vline(14, 7, 42, mid[2])  # pleated groove
    c.vline(15, 7, 42, mid[4])  # center lit ridge
    c.vline(16, 7, 42, fol[1])  # deep flute groove
    c.vline(17, 7, 42, mid[3])
    c.vline(18, 8, 42, mid[1])
    c.vline(19, 9, 41, fol[0])

    # --- Left Upturned Saguaro Arm (x=5..12, y=15..29) ---
    c.rect(6, 25, 12, 29, mid[3])
    c.hline(6, 11, 25, mid[5])
    c.rect(5, 15, 9, 28, mid[3])
    c.ellipse(7.0, 15.0, 2.2, 1.8, mid[5])
    c.vline(5, 15, 27, mos[4])
    c.vline(7, 15, 28, mid[2])
    c.vline(8, 15, 28, mid[4])
    c.vline(9, 16, 28, mid[1])

    # --- Right Higher Upturned Saguaro Arm (x=19..26, y=11..24) ---
    c.rect(19, 20, 25, 24, mid[2])
    c.hline(20, 24, 20, mid[4])
    c.rect(22, 11, 26, 23, mid[3])
    c.ellipse(24.0, 11.0, 2.2, 1.8, mid[4])
    c.vline(22, 11, 22, mid[5])
    c.vline(24, 11, 23, fol[1])
    c.vline(26, 12, 22, mid[1])

    # --- Foreground Small Ribbed Barrel Cactus at Lower Right (x=20..27, y=34..42) ---
    c.ellipse(23.5, 38.0, 3.8, 4.2, mid[3])
    c.vline(21, 35, 41, mos[4])
    c.vline(23, 34, 41, fol[1])
    c.vline(24, 34, 41, mid[4])
    c.vline(26, 35, 41, mid[1])

    # Crisp protruding thorny spine tufts along cactus ribs
    for sy in range(10, 40, 5):
        c.px(11, sy, yel[4])
        c.px(20, sy + 2, yel[3])
    for sy in (17, 22):
        c.px(4, sy, yel[4])
    for sy in (13, 18):
        c.px(27, sy, yel[3])

    c.outline_silhouette(ink)

    # Vivid amber & desert-pink cactus flowers crowning the 3 saguaro tips + barrel cactus!
    for fx, fy in ((14, 5), (17, 6), (7, 13), (24, 9)):
        c.px(fx, fy, aka[7])
        c.px(fx + 1, fy, aka[5])
        c.px(fx, fy + 1, pnk[4])
    c.px(23, 33, pnk[5])
    c.px(24, 34, aka[6])
    return c


# ---------------------------------------------------------------------------
# 6. wl-w05-oas-tre (4x4 = 64x64, Class C)
# Gnarled wind-beaten wasteland oasis palm tree crowned with jagged dusty-green
# irregular fronds.
# CRITICAL FOLIAGE RULE: Jagged/serrated arching fronds (NEVER smooth ovals)!
# ---------------------------------------------------------------------------
def draw_serrated_palm_frond(
    c: Canvas,
    x0: float,
    y0: float,
    ctrl_x: float,
    ctrl_y: float,
    x1: float,
    y1: float,
    spine_col: RGBA,
    upper_blade_col: RGBA,
    lower_blade_col: RGBA,
    tip_col: RGBA,
    blade_len: int = 5,
) -> None:
    """Sculpt one arching palm frond with individual serrated pinnae leaflets & tattered gaps."""
    steps = 22
    pts: list[tuple[int, int]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        px = mt * mt * x0 + 2 * mt * t * ctrl_x + t * t * x1
        py = mt * mt * y0 + 2 * mt * t * ctrl_y + t * t * y1
        pts.append((int(round(px)), int(round(py))))

    # Draw individual serrated pinnae leaflets jutting off the arching spine (every 2 steps -> crisp gaps!)
    for i in range(2, steps, 2):
        sx, sy = pts[i]
        nx_p, ny_p = pts[min(steps, i + 1)]
        px_p, py_p = pts[max(0, i - 1)]
        dx = nx_p - px_p
        dy = ny_p - py_p
        mag = max(1.0, math.hypot(dx, dy))
        # Normal vectors + backward droop sweep so each leaflet is a sharp jagged needle/blade
        ux, uy = -dy / mag, dx / mag
        t_frac = i / steps
        taper = 1.0 - abs(t_frac - 0.42) * 1.15
        bl = max(2, int(round(blade_len * max(0.35, taper))))

        # Hanging/drooping lower pinna blade (sharp serrated tooth)
        for k in range(1, bl + 1):
            bx = int(round(sx + (ux * 0.45) * k + (dx / mag) * (k * 0.25)))
            by = int(round(sy + abs(uy) * k + k * 0.55))
            col = tip_col if (k == bl and i > steps - 6) else lower_blade_col
            c.px(bx, by, col)

        # Upper serrated pinna blade (shorter spiky tooth on sunlit side of midrib)
        ubl = max(1, bl - 2)
        for k in range(1, ubl + 1):
            bx = int(round(sx - (ux * 0.5) * k + (dx / mag) * (k * 0.3)))
            by = int(round(sy - abs(uy) * 0.6 * k - k * 0.35))
            col = tip_col if (k == ubl and i % 4 == 0) else upper_blade_col
            c.px(bx, by, col)

    # Draw crisp arching midrib spine + split jagged tip
    for i, (sx, sy) in enumerate(pts):
        c.px(sx, sy, tip_col if i >= steps - 2 else spine_col)


def make_oas_tre() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"][0]
    sol = R["soil"]
    ear = R["earth"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    stw = R["straw"]
    yel = R["yellow"]
    mid = R["midori"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]

    # Ground contact shadow + cracked oasis dirt root mound (y=54..61)
    c.ellipse(32.0, 58.5, 17.0, 3.0, R["ink"][1])
    c.ellipse(31.0, 57.0, 12.0, 2.6, sol[2])
    c.ellipse(30.5, 56.2, 9.0, 1.8, ear[3])
    # Spiky desert grass tuft & root flare stones at base
    c.line(20, 57, 18, 53, mid[4])
    c.line(21, 57, 21, 54, mos[4])
    c.line(40, 57, 42, 54, mid[3])

    # --- Gnarled Wind-Bent Ringed Fibrous Palm Trunk (y=21..57) ---
    for y in range(21, 58):
        t = (y - 21) / 36.0
        # Wind-bent S-curve: leans left at mid-height, flares out at roots, rises to crown (31, 20)
        cx_t = 31.0 - 4.2 * math.sin(t * math.pi) + 1.5 * t
        half_w = 2.2 + 2.4 * (t ** 1.4)
        x_l = int(round(cx_t - half_w))
        x_r = int(round(cx_t + half_w))
        is_ring = (y % 3 == 0)
        for x in range(x_l, x_r + 1):
            rel = (x - x_l) / max(1, x_r - x_l)
            if is_ring:
                col = dwd[2] if rel > 0.4 else wod[2]
            else:
                if rel < 0.28:
                    col = ced[4]
                elif rel < 0.58:
                    col = wod[4]
                elif rel < 0.82:
                    col = wod[2]
                else:
                    col = dwd[1]
            c.px(x, y, col)
        # Jagged bark fiber notches jutting 1px off trunk rings every 3px!
        if y % 3 == 1 and 24 <= y <= 53:
            c.px(x_l - 1, y, wod[3])
            c.px(x_r + 1, y, dwd[2])

    # --- Shaggy Skirt of Dead Sun-Bleached Hanging Fronds Under Crown (y=20..31) ---
    skirt_spikes = [
        (30, 21, 24, 30, yel[2]),
        (29, 21, 26, 32, stw[2]),
        (31, 22, 29, 33, wod[4]),
        (32, 22, 34, 32, yel[1]),
        (33, 21, 37, 30, stw[1]),
    ]
    for sx0, sy0, sx1, sy1, scol in skirt_spikes:
        c.line(sx0, sy0, sx1, sy1, scol)
        c.line(sx0, sy0 + 1, (sx0 + sx1) // 2, sy1 - 2, wod[3])

    # --- 10 Arching Jagged/Serrated Palm Fronds Radiating from Crown Hub (31, 19) ---
    # 1) Back/lower deeply shadowed fronds first (depth layer)
    back_fronds = [
        (31, 19, 17, 13, 6, 23, 5),    # far left-low
        (31, 19, 45, 13, 57, 23, 5),   # far right-low
        (31, 18, 22, 7, 11, 11, 4),    # back upper-left
        (31, 18, 41, 7, 52, 12, 4),    # back upper-right
    ]
    for x0, y0, cx_f, cy_f, x1, y1, bl in back_fronds:
        draw_serrated_palm_frond(
            c, x0, y0, cx_f, cy_f, x1, y1,
            spine_col=mid[3],
            upper_blade_col=mid[2],
            lower_blade_col=fol[1],
            tip_col=yel[2],
            blade_len=bl,
        )

    # Hanging desert date/nut clusters tucked right under frond crown (y=20..25)
    for dx, dy in ((27, 21), (34, 21)):
        c.px(dx, dy, cha[5])
        c.px(dx + 1, dy, cha[4])
        c.px(dx, dy + 1, cha[6])
        c.px(dx + 1, dy + 1, cha[3])
        c.px(dx, dy + 2, cha[4])

    # 2) Mid & Sunlit Foreground Serrated Arching Fronds (sweeping wide & drooping sharply)
    front_fronds = [
        # Sweeping wide left-down
        (31, 19, 16, 17, 4, 30, mid[5], mos[4], mid[3], yel[3], 6),
        # Sweeping wide right-down
        (32, 19, 47, 17, 59, 30, mid[4], mid[4], mid[2], yel[2], 6),
        # High sunlit upper-left arch
        (30, 18, 17, 5, 5, 15, mos[5], mid[6], mid[4], yel[4], 5),
        # High upper-right arch
        (32, 18, 45, 5, 57, 16, mid[5], mos[4], mid[3], yel[3], 5),
        # Top crest wind-bent frond
        (31, 18, 28, 3, 19, 5, mos[5], mid[6], grn[3], yel[4], 4),
        # Foreground center-front drooping frond (3/4 forward depth!)
        (31, 20, 25, 23, 17, 34, mid[5], grn[4], mid[3], yel[3], 5),
        (32, 20, 39, 23, 46, 33, mid[4], mos[4], mid[2], yel[2], 5),
    ]
    for x0, y0, cx_f, cy_f, x1, y1, sp_c, up_c, lo_c, tp_c, bl in front_fronds:
        draw_serrated_palm_frond(c, x0, y0, cx_f, cy_f, x1, y1, sp_c, up_c, lo_c, tp_c, bl)

    # Fibrous crown heart knot where all midribs meet
    c.rect(29, 17, 33, 20, mid[4])
    c.px(30, 17, mos[5])
    c.px(32, 19, mid[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. wl-w05-oas-pmp (2x2 = 32x32, Class B)
# Weathered cast-iron hand water pump mounted over concrete cistern filling
# plastic water jugs.
# ---------------------------------------------------------------------------
def make_oas_pmp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    mid = R["midori"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 28.0, 13.0, 2.4, R["ink"][1])

    # --- Raised 3/4 Concrete Cistern Slab & Iron Manhole Cover (x=3..28, y=19..28) ---
    c.poly([(6, 19), (26, 19), (29, 24), (3, 24)], con[4])
    c.hline(6, 26, 19, con[5])
    c.rect(3, 24, 29, 27, con[2])
    c.hline(3, 29, 24, con[3])
    # Cracks + rusted iron cistern inspection lid on left of slab
    c.ellipse(9.0, 22.0, 3.2, 1.5, cha[3])
    c.px(8, 22, cha[5])
    c.line(15, 24, 17, 27, con[0])

    # --- Weathered Cast-Iron Pitcher Hand Water Pump (x=11..18, y=5..22) ---
    # Bolted pump base flange
    c.ellipse(14.5, 21.5, 3.0, 1.4, cha[3])
    # Cast-iron pump stand column (faded teal-green paint + rust)
    c.rect(13, 10, 16, 21, mid[3])
    c.vline(13, 10, 21, mid[5])
    c.vline(16, 10, 21, cha[3])
    # Upper wide pump cylinder head & cap (y=6..11)
    c.rect(12, 7, 17, 11, mid[4])
    c.ellipse(14.5, 7.0, 3.0, 1.4, mid[5])
    c.vline(14, 5, 7, ibu[5])  # plunger rod
    # Curved long iron pump handle sweeping left-down (x=5..14, y=5..16)
    c.line(14, 6, 8, 9, cha[5])
    c.line(8, 9, 5, 15, cha[4])
    c.px(5, 15, cha[6])  # weighted handle ball
    # Spout projecting right over jug (x=17..20, y=12..14)
    c.hline(17, 20, 12, mid[4])
    c.hline(17, 20, 13, cha[3])

    # --- Two Plastic Water Jugs (Blue 5-gal jug catching stream + spare white jug) ---
    # Spare white square jerrycan behind-right (x=23..27, y=15..22)
    c.rect(23, 16, 27, 22, wht[4])
    c.vline(23, 16, 22, wht[6])
    c.px(25, 15, red[3] if (red := R["red"]) else wht[5])

    # Foreground translucent blue water jug directly under spout (x=18..23, y=16..24)
    c.rect(18, 18, 23, 24, blu[3])
    c.vline(19, 18, 24, gls[5])
    c.hline(18, 23, 21, blu[2])
    c.rect(19, 16, 22, 17, blu[4])

    c.outline_silhouette(ink)

    # Clear cyan water stream pouring from spout into blue jug + splash after outline!
    c.vline(20, 14, 17, gls[5])
    c.px(20, 15, gls[6])
    c.px(19, 17, wht[6])
    return c


# ---------------------------------------------------------------------------
# 8. wl-w05-oas-dry (3x2 = 48x32, Class B)
# Crooked pipe clothesline strung between scrap posts hanging patched desert
# cloaks and canteens.
# ---------------------------------------------------------------------------
def make_oas_dry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    til = R["tile"]
    ced = R["cedar"]
    stn = R["stone"]
    red = R["red"]

    # Ground contact shadows under the two end posts + subtle cloth shadow
    c.ellipse(7.0, 28.0, 4.5, 1.8, R["ink"][1])
    c.ellipse(41.0, 28.0, 4.5, 1.8, R["ink"][1])
    c.ellipse(24.0, 28.5, 13.0, 1.4, R["ink"][1])

    # --- Left & Right Crooked Scrap-Pipe T-Posts Anchored in Stones (y=5..28) ---
    # Left post leaning slightly outward
    c.line(7, 27, 6, 6, cha[5])
    c.line(8, 27, 7, 6, stl[3])
    c.line(4, 7, 9, 5, ibu[5])   # 3/4 angled top crossbar
    c.rect(5, 25, 9, 28, stn[3])
    # Right post
    c.line(40, 27, 41, 6, cha[4])
    c.line(41, 27, 42, 6, stl[2])
    c.line(39, 7, 44, 5, ibu[5])
    c.rect(39, 25, 43, 28, stn[2])

    # Sagging braided rope clothesline strung across posts (x=7..41, y=7..10)
    for x in range(7, 42):
        t = (x - 24.0) / 17.0
        ry = int(round(9.5 - 2.2 * (t * t)))
        c.px(x, ry, yel[3])

    # --- Hanging Item 1: Patched Desert Nomad Cloak / Poncho (x=10..19, y=9..24) ---
    c.poly([(10, 9), (18, 10), (19, 23), (15, 24), (12, 22), (9, 24)], yel[3])
    c.vline(11, 10, 22, yel[4])
    c.vline(14, 11, 23, yel[2])  # cloth fold shadow
    c.rect(13, 15, 16, 18, cha[4])  # stitched rust-brown leather patch
    c.hline(10, 18, 21, red[3])     # faded red woven border stripe
    # Wooden clothespins
    c.px(11, 8, ced[5])
    c.px(17, 9, ced[5])

    # --- Hanging Item 2: Faded Blue-Slate Work Tunic (x=21..29, y=10..22) ---
    c.poly([(21, 10), (29, 10), (31, 14), (29, 15), (28, 22), (22, 22), (21, 15), (19, 14)], til[3])
    c.vline(22, 10, 21, til[5])
    c.vline(26, 11, 21, til[2])
    c.rect(24, 15, 26, 17, yel[2])  # cream patch
    c.px(22, 9, ced[5])
    c.px(28, 9, ced[5])

    # --- Hanging Item 3: Two Strapped Metal & Leather Water Canteens (x=32..38, y=9..21) ---
    # First round canteen (leather-wrapped with steel cap)
    c.vline(33, 9, 13, cha[3])
    c.ellipse(33.5, 16.5, 2.6, 3.0, cha[4])
    c.ellipse(33.0, 16.0, 1.6, 1.8, cha[6])
    c.px(33, 13, ibu[6])
    # Second olive/steel canteen slightly higher
    c.vline(37, 8, 12, cha[3])
    c.rect(36, 12, 38, 17, stl[4])
    c.vline(36, 12, 17, ibu[6])
    c.px(37, 11, red[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. wl-w05-oas-bth (3x3 = 48x48, Class B)
# Tattered canvas-shaded corrugated-iron water rationing booth stacked with
# sealed blue water jugs.
# ---------------------------------------------------------------------------
def make_oas_bth() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(24.0, 43.5, 20.5, 2.8, R["ink"][1])

    # Rear booth interior shade + back shelf of stacked blue water jugs (x=9..38, y=15..26)
    c.rect(9, 15, 38, 26, kur[1])
    # Back row of sealed blue 5-gallon water jugs inside booth
    for jx in (12, 19, 26):
        c.rect(jx, 18, jx + 5, 25, blu[3])
        c.vline(jx + 1, 18, 25, gls[5])
        c.rect(jx + 1, 16, jx + 4, 17, blu[5])
    # Corner pipe posts supporting canopy
    for px_i in (7, 40):
        c.vline(px_i, 13, 27, cha[4])
        c.vline(px_i + 1, 13, 27, stl[2])

    # --- 3/4Wooden Plank Countertop & Foreground Jugs/Ledger (x=5..42, y=25..29) ---
    c.rect(5, 25, 42, 28, wod[3])
    c.hline(5, 42, 25, ced[4])
    c.hline(5, 42, 26, ced[3])
    # Foreground ration jugs + tin funnel on right end of counter (x=32..40, y=19..26)
    c.rect(33, 20, 38, 26, blu[4])
    c.vline(34, 20, 26, gls[6])
    c.px(35, 19, wht[6])
    # Open ration ledger book on left counter
    c.rect(10, 24, 16, 26, wht[4])
    c.px(12, 25, blu[3])

    # --- Corrugated-Iron Booth Front Wall with Painted Water-Drop Emblem (x=6..41, y=29..42) ---
    for gx in range(6, 42):
        rib = (gx - 6) % 3
        col = ibu[5] if rib == 0 else (stl[3] if rib == 1 else stl[1])
        c.vline(gx, 29, 42, col)
    # Rusted patch plate on left
    c.rect(8, 32, 15, 40, cha[3])
    c.hline(8, 15, 32, cha[5])
    # White & cyan painted water-drop rationing sign board in center (x=19..29, y=31..40)
    c.rect(19, 31, 29, 40, wht[5])
    c.frame(19, 31, 29, 40, blu[3])
    # Crisp cyan water droplet icon on sign
    c.px(24, 33, blu[4])
    c.hline(23, 25, 34, blu[4])
    c.rect(22, 35, 26, 37, blu[3])
    c.hline(23, 25, 38, blu[2])
    c.px(23, 35, gls[6])

    # --- Slanted 3/4 Tattered Patched Canvas Sun-Canopy Roof (x=3..44, y=4..16) ---
    c.poly([(7, 4), (41, 4), (44, 13), (3, 13)], yel[3])
    # Bleached canvas rib stripes & orange-tan patch on 3/4 roof plane
    for sx in range(8, 42, 6):
        c.line(sx, 4, sx - 2, 13, yel[4])
        c.line(sx + 3, 4, sx + 1, 13, yel[2])
    c.poly([(24, 6), (34, 6), (33, 11), (23, 11)], org[3])
    c.hline(24, 34, 6, org[4])
    # Tattered hanging front valance fringe (y=13..16)
    for fx in range(4, 44):
        fh = 15 if (fx % 5 in (0, 1, 2)) else (16 if fx % 7 == 0 else 14)
        c.vline(fx, 13, fh, yel[2] if fx % 4 == 0 else org[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. wl-w05-oas-pdl (3x2 = 48x32, Class B, decal=True)
# Flat shallow desert oasis water puddle ringed by wet mud and tiny green
# grass tufts.
# ---------------------------------------------------------------------------
def make_oas_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — flat ground decal (NO outline_silhouette box!)
    sol = R["soil"]
    ear = R["earth"]
    tel = R["teal"]
    gls = R["glass"]
    grn = R["green"]
    lwn = R["lawn"]
    stn = R["stone"]

    lobes = [
        (24.0, 16.5, 14.5, 7.5),
        (13.5, 18.0, 7.5, 4.8),
        (34.5, 15.0, 7.5, 4.5),
        (28.0, 21.0, 6.5, 3.6),
    ]
    # 1) Outer dry-to-damp mud transition ring
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx + 2.5, ry + 1.8, ear[1])
    # 2) Dark wet oasis mud shoreline
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx + 1.2, ry + 0.9, sol[1])
    # 3) Shallow clear teal oasis water shelf
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, tel[2])
    # 4) Mid-depth cool cyan water + deeper northern shaded bank lip (3/4 basin feel)
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy + 0.5, rx - 1.6, ry - 1.0, gls[3])
    c.ellipse(24.0, 16.8, 9.5, 4.2, gls[4])

    # Crisp horizontal water-surface sun glints (`2-5px` Beodeul water glint rule)
    c.hline(18, 22, 14, gls[6])
    c.hline(25, 28, 16, gls[5])
    c.hline(12, 15, 18, gls[5])
    c.hline(32, 35, 14, gls[6])
    c.px(22, 19, gls[6])

    # Two smooth wet river pebbles resting on puddle margin
    c.rect(35, 19, 37, 20, stn[3])
    c.px(35, 19, stn[5])
    c.rect(15, 22, 16, 23, stn[2])

    # Tiny jagged 2-4px green desert grass tufts sprouting along damp mud rim
    tuft_roots = [(9, 13), (18, 9), (32, 9), (41, 13), (11, 23), (29, 25)]
    for gx, gy in tuft_roots:
        c.line(gx, gy, gx - 1, gy - 2, grn[2])
        c.line(gx + 1, gy, gx + 1, gy - 3, lwn[4])
        c.px(gx + 2, gy - 1, lwn[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w05-oas-wtr", 3, 4, "Class C", make_oas_wtr),
    ("wl-w05-oas-wnd", 3, 5, "Class C", make_oas_wnd),
    ("wl-w05-oas-sol", 3, 2, "Class B", make_oas_sol),
    ("wl-w05-oas-grh", 4, 2, "Class B", make_oas_grh),
    ("wl-w05-oas-cac", 2, 3, "Class B", make_oas_cac),
    ("wl-w05-oas-tre", 4, 4, "Class C", make_oas_tre),
    ("wl-w05-oas-pmp", 2, 2, "Class B", make_oas_pmp),
    ("wl-w05-oas-dry", 3, 2, "Class B", make_oas_dry),
    ("wl-w05-oas-bth", 3, 3, "Class B", make_oas_bth),
    ("wl-w05-oas-pdl", 3, 2, "Class B (decal)", make_oas_pdl),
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
    cell_w, cell_h = 360, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WL05 Wasteland Ruins - Batch wl05_b02 Oasis Water Tower, Wind Turbine, Solar, Palm & Greenhouse (4x QA | wasteland-ruins.json)",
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
        stage_zone_h = 328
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

    verify_against_catalog("wl05_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
