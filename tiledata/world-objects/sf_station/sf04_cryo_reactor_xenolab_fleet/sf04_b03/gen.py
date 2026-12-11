#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b03.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b03
Title: 외계생물·식물 연구실 배양 수조·표본관·수경재배 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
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


# ---------------------------------------------------------------------------
# 1. sf-w04-xen-tnk (2x3 = 32x48, formClass B)
# Tall backlit cyan-liquid sci-fi glass specimen tank suspending a glowing bioluminescent alien organism.
# ---------------------------------------------------------------------------
def make_xen_tnk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    pnk = R["pink"]
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy 3/4 Octagonal Bio-Containment Base Plinth (x=4..27, y=35..44)
    c.chamfer_rect(4, 35, 27, 44, 3, kur[2])
    c.chamfer_rect(5, 35, 26, 38, 2, cwh[4])
    c.hline(7, 24, 35, whi[5])
    c.hline(6, 25, 39, ibu[6])
    c.rect(10, 40, 21, 43, kur[1])
    c.hline(6, 25, 44, kur[1])

    # Upper 3/4 Cylindrical Cap & Life-Support Feed Pipe (x=5..26, y=3..11)
    c.chamfer_rect(5, 5, 26, 11, 2, cwh[4])
    c.ellipse(15.5, 6.5, 9.0, 2.5, whi[5])
    c.rect(13, 3, 18, 6, stl[4])
    c.hline(14, 17, 3, whi[6])
    c.hline(6, 25, 10, whi[6])
    c.hline(6, 25, 11, stl[3])

    # Left & Right thin steel frame tie-rods + glass cylinder body (x=6..25, y=12..35)
    c.vline(6, 12, 35, stl[4])
    c.vline(25, 12, 35, stl[2])
    c.rect(7, 12, 24, 35, gls[3])

    c.outline_silhouette(ink)
    c.shadow_under(5, 28, 45, 46, asp[0])

    # Post-outline glowing cyan nutrient column & bioluminescent alien tentacle specimen!
    c.rect(7, 12, 24, 35, tel[2])
    c.rect(9, 12, 22, 35, gls[4])
    c.rect(11, 12, 20, 35, tel[4])
    # Top liquid meniscus ring
    c.hline(8, 23, 13, gls[6])

    # Bioluminescent Alien Medusoid Organism (glowing magenta-pink bell + emerald/white core + curling tentacles)
    c.ellipse(15.5, 19.5, 4.2, 3.4, pnk[3])
    c.ellipse(15.2, 19.0, 3.0, 2.2, pnk[4])
    c.rect(14, 18, 16, 19, pnk[5])
    c.px(15, 18, whi[6])   # glowing neural core
    c.px(14, 20, grn[5])
    c.px(17, 20, grn[5])
    # Four sinuous bioluminescent tentacles trailing down in nutrient fluid (y=22..32)
    for ty in range(22, 32):
        sway = (ty % 3) - 1
        c.px(12 + sway, ty, pnk[4])
        c.px(14 - sway, ty, pnk[5] if ty < 28 else tel[5])
        c.px(17 + sway, ty, pnk[4])
        c.px(19 - sway, ty, grn[5] if ty % 2 == 0 else pnk[3])

    # Rising oxygen micro-bubbles & curved glass specular highlight
    for bx, by in ((10, 31), (11, 26), (20, 29), (21, 16), (13, 15)):
        c.px(bx, by, whi[6])
    c.vline(8, 14, 33, gls[6])
    c.vline(9, 15, 22, whi[6])
    # Base bio-telemetry bar & amber biohazard pip
    c.hline(12, 17, 41, grn[5])
    c.px(19, 41, org[5])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-xen-hyd (3x3 = 48x48, formClass B)
# Three-tier white sci-fi hydroponic bay growing bright emerald lettuce and glowing purple alien pods.
# ---------------------------------------------------------------------------
def make_xen_hyd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    pnk = R["pink"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Clean 3/4 White Sci-Fi Hydroponic Frame & Base Reservoir (x=3..44, y=3..44)
    # 3/4 Top Canopy Hood (y=3..8)
    c.poly([(6, 3), (41, 3), (44, 7), (3, 7)], cwh[4])
    c.hline(6, 41, 3, whi[5])
    c.hline(3, 44, 7, whi[6])

    # Left & Right clean white vertical uprights with cyan water sight-tubes (y=8..43)
    c.rect(3, 8, 7, 44, cwh[4])
    c.vline(3, 8, 44, whi[5])
    c.rect(40, 8, 44, 44, cwh[3])
    # Lower nutrient reservoir base (x=3..44, y=38..44)
    c.rect(7, 38, 40, 44, cwh[3])
    c.hline(7, 40, 38, whi[5])
    c.rect(12, 40, 35, 43, kur[2])

    # Three 3/4 Hydroponic Grow Troughs (y=16..19, y=27..30, y=36..39)
    trough_ys = [16, 27, 37]
    for ty in trough_ys:
        c.rect(7, ty, 40, ty + 3, cwh[4])
        c.hline(8, 39, ty, stl[2])      # dark hydroponic channel slot
        c.hline(7, 40, ty + 1, whi[6])  # front white lip
        c.hline(7, 40, ty + 3, stl[3])

    # Backboard dark slate panel so glowing plants & UV grow-lights pop crisply!
    c.rect(8, 8, 39, 15, kur[1])
    c.rect(8, 20, 39, 26, kur[1])
    c.rect(8, 31, 39, 36, kur[1])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 45, 46, asp[0])

    # Post-outline UV/Magenta LED Grow-Light Strips + Emerald Lettuce & Glowing Purple Alien Pods!
    for ly in (8, 20, 31):
        c.hline(9, 38, ly, pnk[5])
        for wx in range(11, 38, 5):
            c.px(wx, ly, whi[6])

    # Populate each tier with clustered emerald lettuce heads & glowing purple/pink alien pods
    for tier_idx, ty in enumerate(trough_ys):
        by = ty
        for px0 in (10, 16, 22, 28, 34):
            is_alien = ((px0 // 6 + tier_idx) % 2 == 1)
            if not is_alien:
                # Clustered emerald space-lettuce rosette (no circular gradient balls)
                c.rect(px0 - 1, by - 3, px0 + 2, by - 1, fol[3])
                c.rect(px0, by - 4, px0 + 1, by - 2, grn[4])
                c.px(px0 - 1, by - 3, grn[5])
                c.px(px0 + 1, by - 4, grn[5])
                c.px(px0 + 2, by - 2, fol[5])
            else:
                # Bioluminescent purple-magenta alien bulb pod on emerald stem
                c.vline(px0, by - 2, by, fol[4])
                c.vline(px0 + 1, by - 2, by, grn[4])
                c.rect(px0 - 1, by - 4, px0 + 2, by - 2, nav[3])
                c.rect(px0, by - 5, px0 + 1, by - 3, pnk[4])
                c.px(px0, by - 5, pnk[5])
                c.px(px0 + 1, by - 4, whi[6])

    # Vertical cyan nutrient tubes on frame uprights & reservoir gauge
    c.vline(5, 10, 39, gls[6])
    c.vline(42, 10, 39, tel[5])
    c.hline(15, 28, 41, tel[5])
    c.hline(30, 33, 41, grn[5])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-xen-tbl (4x2 = 64x32, formClass B)
# Clean white xenobiology lab bench with holographic DNA scanner, petri dishes, and glowing rock sample.
# ---------------------------------------------------------------------------
def make_xen_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Clean 3/4 Porcelain-White Lab Workbench (x=2..61, y=9..28)
    # 8px deep 3/4 Sterile Tabletop Plane (y=9..16) + crisp 1px front edge (y=17)
    c.chamfer_rect(2, 9, 61, 28, 1, cwh[3])
    c.rect(3, 9, 60, 16, cwh[5])
    c.hline(3, 60, 9, cwh[4])
    c.hline(3, 60, 17, whi[6])
    c.hline(3, 60, 18, stl[3])

    # Front cabinet pedestals & center knee recess (y=19..28)
    c.rect(3, 19, 17, 27, cwh[4])    # left drawer bank
    c.hline(5, 15, 22, stl[3])
    c.hline(5, 15, 25, stl[3])
    c.rect(18, 19, 44, 27, kur[1])   # center recessed legroom bay
    c.rect(45, 19, 60, 27, cwh[3])   # right sample centrifuge cabinet
    c.rect(48, 21, 57, 25, gls[2])
    c.hline(3, 60, 28, kur[2])

    # Benchtop Prop 1 (Left, x=7..16, y=3..14): Sci-Fi C-Arm Holographic Microscope
    c.rect(7, 12, 15, 14, stl[4])
    c.rect(8, 4, 10, 12, cwh[4])
    c.hline(8, 14, 4, whi[6])
    c.rect(12, 5, 14, 8, kur[2])

    # Benchtop Prop 2 (Center-Right, x=35..46, y=7..15): Containment Tray + Craggy Alien Crystal Rock
    c.rect(35, 12, 46, 15, stl[3])
    c.poly([(37, 13), (39, 8), (43, 9), (45, 13)], kur[3])

    # Benchtop Prop 3 (Right, x=49..58, y=4..14): Holographic DNA Scanner Pad & Screen
    c.rect(49, 12, 58, 14, kur[2])
    c.rect(50, 4, 57, 11, gls[2])

    c.outline_silhouette(ink)
    c.shadow_under(3, 60, 29, 30, asp[0])

    # Post-outline glowing microscope laser, petri dishes, alien rock crystals & DNA holo screen!
    # Microscope cyan scan cone & glowing slide
    c.vline(13, 9, 11, gls[6])
    c.hline(11, 14, 12, whi[6])

    # Three glowing petri dishes in center of bench (x=20..32, y=11..15)
    for px0, py0, pcol in ((20, 11, grn[5]), (26, 10, pnk[4]), (24, 13, tel[5])):
        c.rect(px0, py0, px0 + 3, py0 + 2, gls[5])
        c.rect(px0 + 1, py0 + 1, px0 + 2, py0 + 1, pcol)

    # Radiant cyan & magenta alien crystals erupting from dark asteroid sample (x=38..44, y=7..12)
    c.vline(40, 7, 11, gls[6])
    c.px(40, 7, whi[6])
    c.vline(42, 8, 12, pnk[5])
    c.px(38, 10, tel[5])
    c.px(43, 10, gls[6])

    # Right Holo-DNA Analyzer Screen (x=50..57, y=4..11)
    c.rect(50, 4, 57, 11, gls[1])
    c.frame(50, 4, 57, 11, gls[5])
    for hy in range(5, 11):
        off = hy % 2
        c.px(52 + off, hy, gls[6])
        c.px(55 - off, hy, tel[5])
    c.px(53, 7, whi[6])
    # Centrifuge window & under-bench cyan strip
    c.hline(49, 56, 23, gls[6])
    c.hline(19, 43, 19, tel[5])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-xen-dom (3x2 = 48x32, formClass B)
# Pressurized steel-rimmed hemispherical glass alien-flora dome housing glowing turquoise mushrooms.
# ---------------------------------------------------------------------------
def make_xen_dom() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    pnk = R["pink"]
    soi = R["soil"]
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy 3/4 Pressurized Octagonal Steel Base Pedestal (x=5..42, y=18..28)
    c.chamfer_rect(5, 18, 42, 28, 4, kur[2])
    c.chamfer_rect(6, 18, 41, 21, 3, stl[4])
    c.hline(9, 38, 18, cwh[5])
    c.hline(8, 39, 22, ibu[6])
    # Amber bio-seal clamps & pressure readout on pedestal front
    for cx in (10, 36):
        c.rect(cx, 23, cx + 2, 26, org[4])
    c.rect(18, 23, 29, 26, kur[1])
    c.hline(8, 39, 28, kur[1])

    # Hemispherical Reinforced Glass Dome (cx=23.5, cy=18.0, rx=16.5, ry=13.5 for y <= 18)
    for y in range(4, 19):
        for x in range(7, 41):
            dx = (x - 23.5) / 16.5
            dy = (y - 18.0) / 13.5
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, gls[2])
    # Top pressure relief valve cap on apex of dome (x=21..26, y=3..5)
    c.rect(21, 3, 26, 5, stl[4])
    c.hline(22, 25, 3, whi[6])

    c.outline_silhouette(ink)
    c.shadow_under(6, 42, 29, 30, asp[0])

    # Post-outline glowing alien terrarium soil & bioluminescent turquoise mushrooms inside dome!
    for y in range(5, 18):
        for x in range(8, 40):
            dx = (x - 23.5) / 15.3
            dy = (y - 18.0) / 12.3
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, gls[1] if y < 15 else soi[1])
    c.hline(10, 37, 17, soi[2])

    # Three glowing turquoise/cyan & magenta-spotted alien mushrooms inside dome
    mushrooms = [
        (16, 13, 3, tel[5], gls[6]),
        (24, 10, 4, tel[5], whi[6]),
        (31, 14, 2, grn[5], tel[5]),
    ]
    for mx, my, mr, cap_col, spot_col in mushrooms:
        # Pale bioluminescent stalk
        c.rect(mx, my + 1, mx + 1, 16, gls[5])
        # Umbrella cap
        c.ellipse(mx + 0.5, my, mr + 0.5, 2.0, cap_col)
        c.px(mx - 1, my, spot_col)
        c.px(mx + 1, my - 1, whi[6])
        c.px(mx + 2, my, pnk[5])

    # Floating glowing spore motes & crisp curved glass dome reflection arc
    for sx, sy in ((13, 10), (20, 8), (29, 9), (34, 11)):
        c.px(sx, sy, whi[6])
    for i in range(12):
        ang = math.pi + 0.35 + i * 0.08
        rx = int(round(23.5 + 14.5 * math.cos(ang)))
        ry = int(round(18.0 + 11.5 * math.sin(ang)))
        c.px(rx, ry, whi[6] if i < 6 else gls[6])
    # Front base telemetry strip
    c.hline(20, 27, 24, tel[5])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-xen-dna (2x3 = 32x48, formClass B)
# Sleek vertical sci-fi gene-sequencer tower projecting a bright glowing cyan DNA double helix.
# ---------------------------------------------------------------------------
def make_xen_dna() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    grn = R["green"]
    asp = R["asphalt"]

    # 3/4 Gene-Sequencer Pedestal Base (x=4..27, y=31..44)
    c.chamfer_rect(4, 31, 27, 44, 2, cwh[3])
    c.chamfer_rect(5, 31, 26, 36, 1, cwh[4])
    c.hline(6, 25, 36, whi[6])
    c.rect(7, 38, 24, 42, kur[2])
    c.hline(5, 26, 44, kur[1])

    # Sleek C-Frame Left Tower Spine (x=4..9, y=4..32) & Overhanging Top Emitter Hood (x=4..26, y=3..9)
    c.rect(4, 4, 9, 32, cwh[4])
    c.vline(4, 4, 32, whi[5])
    c.vline(9, 9, 31, stl[3])
    c.chamfer_rect(4, 3, 26, 9, 1, cwh[4])
    c.rect(5, 3, 25, 6, whi[5])
    c.hline(5, 25, 8, whi[6])
    c.hline(10, 25, 9, kur[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 28, 45, 46, asp[0])

    # Post-outline emitter lenses & rotating 3D glowing cyan DNA Double Helix in open bay (x=11..25, y=10..30)!
    c.hline(14, 22, 9, gls[6])
    c.ellipse(18.0, 33.5, 5.0, 1.5, gls[5])
    c.hline(15, 21, 33, whi[6])

    # Twisting double-helix strands + base-pair rungs
    for y in range(10, 31):
        phase = (y - 10) * 0.48
        x_a = int(round(18.0 + 4.2 * math.sin(phase)))
        x_b = int(round(18.0 - 4.2 * math.sin(phase)))
        # Base-pair horizontal rung every 2px
        if y % 2 == 0 and abs(x_a - x_b) >= 2:
            xa0, xb0 = min(x_a, x_b) + 1, max(x_a, x_b) - 1
            c.hline(xa0, xb0, y, pnk[4] if (y % 4 == 0) else tel[4])
        # Back strand then front blazing cyan-white strand
        if math.cos(phase) >= 0:
            c.px(x_b, y, tel[5])
            c.px(x_a, y, whi[6] if abs(math.sin(phase)) > 0.7 else gls[6])
        else:
            c.px(x_a, y, tel[5])
            c.px(x_b, y, whi[6] if abs(math.sin(phase)) > 0.7 else gls[6])

    # Spine status pips & base readout
    c.px(6, 13, grn[5])
    c.px(6, 16, gls[6])
    c.hline(9, 18, 40, gls[6])
    c.hline(20, 22, 40, grn[5])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-xen-cab (2x3 = 32x48, formClass B)
# Frosted-glass sci-fi bio-sample refrigerator stocked with glowing green, blue, and amber tubes.
# ---------------------------------------------------------------------------
def make_xen_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Tall 3/4 Clean White & Brushed-Steel Bio-Sample Cryo Refrigerator (x=3..28, y=3..44)
    c.poly([(5, 3), (26, 3), (28, 8), (3, 8)], cwh[4])
    c.hline(5, 26, 3, whi[5])
    c.hline(3, 28, 8, whi[6])

    # Front cabinet body (y=9..44)
    c.rect(3, 9, 28, 44, cwh[3])
    c.vline(3, 9, 44, whi[5])
    c.vline(28, 9, 44, stl[3])
    # Top digital thermostat header bar (y=9..12)
    c.rect(5, 9, 26, 11, kur[2])
    # Lower compressor vent grille (y=41..43)
    c.rect(6, 41, 25, 43, kur[2])
    c.hline(7, 24, 42, stl[4])
    # Frosted glass door backing (x=6..25, y=13..39)
    c.rect(6, 13, 25, 39, gls[2])

    c.outline_silhouette(ink)
    c.shadow_under(4, 29, 45, 46, asp[0])

    # Post-outline frosted glass interior stocked with glowing green, blue & amber vial racks!
    c.rect(6, 13, 25, 39, gls[1])
    c.hline(6, 25, 13, whi[6])  # interior cold LED light bar

    # Shelf 1 (y=21): Glowing Emerald-Green Bio-Samples
    c.hline(6, 25, 21, stl[5])
    for vx in (8, 11, 14, 17, 20):
        c.rect(vx, 16, vx + 1, 20, grn[5])
        c.px(vx, 16, whi[6])

    # Shelf 2 (y=29): Glowing Sapphire-Blue & Cyan Serum Vials
    c.hline(6, 25, 29, stl[5])
    for vx in (8, 11, 14, 17, 20):
        c.rect(vx, 24, vx + 1, 28, blu[5] if vx % 2 == 0 else gls[6])
        c.px(vx, 24, whi[6])

    # Shelf 3 (y=38): Glowing Amber-Gold Mutagen Tubes
    c.hline(6, 25, 38, stl[5])
    for vx in (8, 12, 16, 20):
        c.rect(vx, 32, vx + 2, 37, org[4])
        c.vline(vx, 32, 37, org[5])
        c.px(vx, 32, whi[6])

    # Frosted door vertical grab handle & thermostat cyan readout
    c.vline(24, 22, 31, whi[6])
    c.vline(6, 15, 37, gls[5])
    c.hline(8, 14, 10, gls[6])
    c.px(23, 10, grn[5])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-xen-bot (2x2 = 32x32, formClass B)
# Charging deck platform holding a compact wheeled sci-fi planetary sample-collector rover.
# ---------------------------------------------------------------------------
def make_xen_bot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # 3/4 Chamfered Steel Inductive Charging Deck Platform (x=3..28, y=20..28)
    c.chamfer_rect(3, 20, 28, 28, 3, kur[2])
    c.chamfer_rect(4, 20, 27, 25, 2, stl[3])
    c.hline(6, 25, 26, ibu[6])
    # Amber corner dock guides
    c.rect(5, 21, 7, 22, org[4])
    c.rect(24, 21, 26, 22, org[4])

    # Compact 4-Wheeled Planetary Sample-Collector Rover parked in 3/4 view (x=7..24, y=5..24)
    # Rear & Front rugged tread wheels (left-front x=7..11, right-front x=19..23, y=19..24)
    for wx0 in (7, 19):
        c.rect(wx0, 18, wx0 + 4, 23, kur[1])
        c.rect(wx0 + 1, 19, wx0 + 3, 22, stl[4])
    # Rover white-and-amber armored chassis body (x=8..23, y=11..19)
    c.chamfer_rect(8, 11, 23, 19, 1, cwh[4])
    c.rect(9, 11, 16, 15, whi[5])       # 3/4 sunlit rover hood
    c.rect(9, 16, 22, 18, org[4])       # amber planetary rover bumper stripe
    # Rear sample containment canister (x=9..14, y=8..13)
    c.rect(9, 8, 14, 13, gls[3])
    c.hline(9, 14, 8, stl[5])
    # Raised optical camera mast on front-right (x=18..23, y=4..11)
    c.vline(20, 7, 11, stl[4])
    c.rect(18, 4, 23, 7, cwh[5])
    # Front micro-scoop claw (x=23..26, y=15..18)
    c.rect(23, 15, 26, 17, stl[4])

    c.outline_silhouette(ink)
    c.shadow_under(4, 28, 29, 30, asp[0])

    # Post-outline glowing rover camera eyes, glowing green alien sample in canister & dock ring!
    c.px(20, 5, gls[6])
    c.px(22, 5, whi[6])
    c.rect(10, 9, 13, 12, gls[5])
    c.rect(11, 10, 12, 11, grn[5])      # glowing green bio-core inside rover tank
    c.hline(12, 19, 25, grn[5])         # active charging pad status bar
    c.px(15, 25, whi[6])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-xen-shw (2x3 = 32x48, formClass B)
# Glass-walled sci-fi decontamination air-shower chamber with glowing green status arch.
# ---------------------------------------------------------------------------
def make_xen_shw() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Slotted 3/4 Steel Drainage Floor Base (x=4..27, y=38..44)
    c.chamfer_rect(4, 38, 27, 44, 2, kur[2])
    c.chamfer_rect(5, 38, 26, 41, 1, stl[4])
    for gx in range(8, 24, 3):
        c.vline(gx, 39, 40, kur[1])
    c.hline(5, 26, 42, ibu[6])

    # Porcelain-White Corner Mullion Pillars (x=5..7 & x=24..26, y=10..39)
    c.rect(5, 10, 7, 39, cwh[4])
    c.vline(5, 10, 39, whi[5])
    c.rect(24, 10, 26, 39, cwh[3])

    # Glass Chamber Backdrop (x=8..23, y=11..38)
    c.rect(8, 11, 23, 38, gls[2])

    # Heavy 3/4 Top HEPA Filtration Canopy Arch (x=4..27, y=3..11)
    c.chamfer_rect(4, 3, 27, 11, 2, cwh[4])
    c.chamfer_rect(5, 3, 26, 7, 1, whi[5])
    c.rect(10, 4, 21, 6, stl[4])        # top HEPA blower unit
    c.hline(5, 26, 8, whi[6])

    c.outline_silhouette(ink)
    c.shadow_under(5, 28, 45, 46, asp[0])

    # Post-outline glowing emerald-green status arch & active blue-cyan decontamination mist!
    c.hline(6, 25, 10, grn[5])
    c.hline(11, 20, 10, whi[6])
    c.px(6, 11, grn[4])
    c.px(25, 11, grn[4])

    # Translucent-look cyan glass chamber + mist spray nozzles from both walls
    c.rect(8, 12, 23, 38, gls[3])
    c.vline(15, 12, 38, gls[5])         # center sliding glass door seam
    for ny in (16, 23, 30):
        # Silver inner air-jet nozzles + crisp cyan/white mist plumes
        c.px(7, ny, whi[6])
        c.px(24, ny, whi[6])
        c.line(8, ny, 12, ny + 2, gls[6])
        c.line(23, ny, 19, ny + 2, gls[6])
        c.px(11, ny + 1, whi[6])
        c.px(20, ny + 1, whi[6])
        c.px(14, ny + 3, tel[5])
        c.px(17, ny + 3, tel[5])

    # Specular glass reflection streak on front-left pane
    c.vline(9, 14, 36, whi[6])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-xen-mon (3x2 = 48x32, formClass B, hang=True)
# Wall-mounted glowing cyan xenobiology display screen illustrating alien anatomy telemetry.
# ---------------------------------------------------------------------------
def make_xen_mon() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    grn = R["green"]
    org = R["orange"]

    # Upper bulkhead mounting brackets (hang=True: zero floor shadow!)
    for bx in (9, 34):
        c.rect(bx, 1, bx + 4, 3, stl[3])
        c.hline(bx + 1, bx + 3, 2, whi[5])

    # Wall-Mounted Xenobiology Display Bezel (x=3..44, y=3..28)
    c.chamfer_rect(3, 3, 44, 28, 2, kur[2])
    c.chamfer_rect(4, 3, 43, 6, 1, cwh[4])
    c.hline(5, 42, 3, whi[5])
    c.hline(4, 43, 6, whi[6])
    c.rect(4, 7, 5, 27, cwh[4])
    c.rect(42, 7, 43, 27, cwh[3])
    c.hline(4, 43, 27, ibu[5])

    c.outline_silhouette(ink)

    # Post-outline Dark-Glass Xenobiology Anatomy Hologram Chart (x=6..41, y=7..26)
    c.rect(6, 7, 41, 26, ink)
    # Subtle scan-grid frame on left anatomy viewport (x=7..27, y=8..25)
    c.frame(7, 8, 27, 25, gls[1])

    # Glowing Cyan Wireframe Alien Organism Anatomy Diagram (cephalopod/arthropod specimen)
    c.ellipse(17.0, 12.5, 4.0, 3.0, gls[5])     # alien cranium carapace
    c.ellipse(17.0, 12.5, 2.0, 1.5, pnk[5])     # highlighted pink neural core
    c.px(17, 12, whi[6])
    # Ribbed thorax & bioluminescent organ nodes (y=16..20)
    for ry in (16, 18, 20):
        c.hline(13, 21, ry, tel[5])
    c.vline(17, 15, 21, whi[6])
    c.px(17, 18, org[5])
    # Splayed lower appendages (y=21..24)
    c.line(15, 21, 11, 24, gls[5])
    c.line(17, 21, 17, 24, gls[6])
    c.line(19, 21, 23, 24, gls[5])
    # Callout leader lines pointing to cranium & thorax
    c.hline(21, 25, 12, whi[6])
    c.hline(22, 25, 18, org[5])

    # Right-side Genetic & Bio-Telemetry Data Column (x=29..40, y=8..25)
    c.rect(29, 8, 40, 25, gls[0])
    c.hline(30, 39, 10, gls[6])
    c.hline(30, 37, 12, tel[5])
    c.hline(30, 38, 15, pnk[4])
    c.hline(30, 36, 17, grn[5])
    # Mini bar chart at bottom right
    for bx, bh, col_b in ((31, 4, tel[5]), (33, 5, gls[6]), (35, 3, grn[5]), (37, 5, pnk[4]), (39, 2, org[5])):
        c.vline(bx, 24 - bh, 23, col_b)
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-xen-spl (2x2 = 32x32, formClass B, decal=True)
# Flat glowing neon-green alien bio-slime spill on metallic sci-fi deck plating.
# ---------------------------------------------------------------------------
def make_xen_spl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]
    whi = R["white"]
    gls = R["glass"]
    stl = R["steel"]

    # Flat organic alien slime puddle decal (NO box frame, NO drop shadow, NO dark silhouette outline!)
    lobes = [
        (15.5, 16.5, 8.5, 5.8),
        (10.0, 14.5, 4.8, 3.6),
        (21.5, 18.0, 5.2, 3.8),
        (14.0, 21.0, 4.5, 3.0),
        (19.5, 12.5, 4.0, 2.8),
    ]
    # Outer dark emerald wet sheen edge
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, grn[2])
    # Mid rich emerald bio-gel body
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 1.1, ry - 0.9, lwn[5])
    # Inner glowing neon-green bioluminescent core pools
    c.ellipse(15.0, 16.0, 5.5, 3.4, grn[4])
    c.ellipse(10.5, 14.5, 2.5, 1.8, grn[4])
    c.ellipse(21.0, 18.0, 3.0, 2.0, grn[4])
    c.ellipse(15.5, 15.8, 3.2, 1.9, grn[5])
    c.ellipse(20.8, 17.8, 1.6, 1.1, grn[5])

    # Satellite splatter droplets around main puddle
    for dx, dy, r_d in ((5, 19, 1.4), (26, 13, 1.5), (25, 23, 1.2), (8, 9, 1.1)):
        c.ellipse(dx, dy, r_d, r_d * 0.8, fol[4])
        c.px(int(dx), int(dy), grn[5])

    # Glossy wet specular highlights & bubbling slime blisters
    for hx, hy in ((13, 14), (14, 14), (17, 16), (20, 17), (10, 14)):
        c.px(hx, hy, whi[6])

    # Tiny dropped cracked glass sample vial resting at upper-left edge of spill (x=6..10, y=11..13)
    c.rect(6, 11, 9, 12, gls[5])
    c.px(6, 11, stl[4])   # vial cap
    c.px(8, 11, whi[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-xen-tnk", 2, 3, "Class B", make_xen_tnk),
    ("sf-w04-xen-hyd", 3, 3, "Class B", make_xen_hyd),
    ("sf-w04-xen-tbl", 4, 2, "Class B", make_xen_tbl),
    ("sf-w04-xen-dom", 3, 2, "Class B", make_xen_dom),
    ("sf-w04-xen-dna", 2, 3, "Class B", make_xen_dna),
    ("sf-w04-xen-cab", 2, 3, "Class B", make_xen_cab),
    ("sf-w04-xen-bot", 2, 2, "Class B", make_xen_bot),
    ("sf-w04-xen-shw", 2, 3, "Class B", make_xen_shw),
    ("sf-w04-xen-mon", 3, 2, "Class B (hang)", make_xen_mon),
    ("sf-w04-xen-spl", 2, 2, "Class B (decal)", make_xen_spl),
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
    cell_w, cell_h = 340, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b03 Xenobiology & Hydroponics Lab (4x QA + 1x | hunter-gate.json)",
        fill=(228, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 32, 46, 255),
            outline=(58, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 240
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(154, 170, 192, 255))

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

    verify_against_catalog("sf04_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
