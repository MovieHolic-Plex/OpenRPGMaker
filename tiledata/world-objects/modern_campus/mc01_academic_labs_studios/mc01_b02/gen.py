#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b02.

Slug: mc01_academic_labs_studios / Batch: mc01_b02
Title: 화학·생물 실험실 실험대·현미경·시약장·흄후드 (10)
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

from objectgen_v2.palette import load_palette  # noqa: E402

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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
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
# 1. mc-w01-sci-tbl (4x2 = 64x32, Class B)
# Heavy dark-slate chemical lab workbench with brass gas valves, stainless
# sink basin, and test-tube rack.
# ---------------------------------------------------------------------------
def make_sci_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ku = R["kuro"]
    ap = R["asphalt"]
    ib = R["ibushi"]
    cw = R["coolwhite"]
    st = R["steel"]
    yl = R["yellow"]
    cd = R["cedar"]
    gl = R["glass"]
    gn = R["green"]
    bl = R["blue"]
    rd = R["red"]
    tl = R["teal"]
    wh = R["white"]
    sh = ap[0]

    # Lower steel-and-enamel laboratory cabinetry (x=4..59, y=18..28)
    c.rect(4, 18, 59, 27, ib[4])
    c.hline(4, 59, 18, ku[1])  # under-slab eave shadow
    c.rect(4, 27, 59, 28, ku[1])  # chemical-resistant rubber toe-kick

    # Left & Right 2-drawer + cupboard pedestals, center plumbing/knee bay
    for px0, px1 in ((6, 22), (41, 57)):
        c.rect(px0, 19, px1, 21, cw[3])
        c.hline(px0 + 5, px1 - 5, 20, st[2])
        c.rect(px0, 22, px1, 26, cw[2])
        c.frame(px0, 22, px1, 26, ib[3])
        c.hline(px0 + 5, px1 - 5, 24, st[2])
    # Center sink access double doors + AC power outlet strip (x=24..39)
    c.rect(24, 19, 39, 26, ib[3])
    c.vline(31, 19, 26, ib[1])
    c.rect(26, 20, 29, 21, wh[5])  # duplex lab AC socket
    c.px(27, 20, ku[1])
    c.px(28, 20, ku[1])

    # Heavy Acid-Resistant Dark-Slate 3/4 Tabletop (x=2..61, y=7..17)
    c.rect(2, 7, 61, 15, ku[2])
    c.hline(2, 61, 7, ku[4])   # sunlit top-back bevel
    c.vline(2, 7, 15, ku[3])
    c.rect(4, 8, 59, 14, ap[2])
    # Subtle matte slate mineral sheen
    c.hline(6, 22, 9, ap[3])
    c.hline(40, 56, 12, ap[3])
    # Thick epoxy-slate front overhang lip (y=16..17)
    c.hline(2, 61, 16, ku[3])
    c.hline(2, 61, 17, ku[1])

    # Central Recessed Stainless-Steel Lab Sink Basin (x=26..37, y=9..14)
    c.rect(26, 9, 37, 14, st[4])
    c.rect(27, 10, 36, 13, st[1])
    c.hline(27, 36, 10, ku[0])
    c.px(31, 12, st[4])  # drain strainer
    # Tall gooseneck chrome laboratory water faucet (x=31..34, y=3..9)
    c.vline(31, 4, 9, st[5])
    c.hline(32, 33, 3, st[6])
    c.vline(34, 4, 6, st[4])
    c.px(29, 8, st[5])  # cold tap wing
    c.px(34, 8, st[5])

    # Twin Brass Bunsen Gas Turret Valves (x=21 and x=42, y=7..10)
    for gx in (21, 42):
        c.rect(gx, 9, gx + 1, 10, yl[3])
        c.px(gx, 8, yl[5])
        c.px(gx - 1, 8, yl[4])  # angled brass nozzle
        c.px(gx + 2, 8, yl[3])

    # Left: Wooden Test-Tube Rack holding 4 colorful reagent tubes (x=7..17, y=5..13)
    c.rect(7, 9, 17, 10, cd[4])
    c.rect(7, 12, 17, 13, cd[3])
    c.vline(7, 9, 13, cd[5])
    c.vline(17, 9, 13, cd[2])
    tubes = [(9, rd[4]), (11, bl[4]), (13, gn[4]), (15, yl[4])]
    for tx, tcol in tubes:
        c.vline(tx, 6, 11, gl[5])
        c.vline(tx, 8, 11, tcol)
        c.px(tx, 6, wh[6])

    # Right: Erlenmeyer conical flask + beaker on slate top (x=47..57, y=5..13)
    # Conical flask with glowing cyan copper-sulfate reagent
    c.vline(49, 5, 7, gl[5])
    c.poly([(49, 7), (50, 7), (52, 12), (47, 12)], gl[4])
    c.poly([(48, 9), (51, 9), (52, 12), (47, 12)], tl[3])
    # Small beaker with amber solution
    c.rect(54, 8, 57, 12, gl[4])
    c.rect(55, 10, 56, 12, yl[3])

    c.outline_silhouette(ku[0], 1, 2, 62, 29)
    c.shadow_under(4, 61, 29, 30, sh)

    # Bright liquid/glass specular glints AFTER outline
    c.px(48, 11, tl[5])
    c.px(49, 5, wh[6])
    c.px(32, 3, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-sci-hud (3x3 = 48x48, Class B)
# Laboratory fume hood cabinet with clear sliding sash window, glowing
# interior light, and boiling flasks.
# ---------------------------------------------------------------------------
def make_sci_hud() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cw = R["coolwhite"]
    ib = R["ibushi"]
    st = R["steel"]
    ku = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    og = R["orange"]
    tl = R["teal"]
    gn = R["green"]
    yl = R["yellow"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Top exhaust duct collar & 3/4 fume hood roof slab (x=5..42, y=2..8)
    c.rect(18, 1, 29, 4, st[3])
    c.hline(18, 29, 1, st[5])
    c.rect(5, 4, 42, 8, cw[4])
    c.hline(5, 42, 4, cw[5])
    c.vline(5, 4, 8, cw[5])

    # Upper control header fascia (x=5..42, y=9..11)
    c.rect(5, 9, 42, 11, cw[3])
    c.rect(31, 9, 39, 10, ku[1])  # airflow monitor display

    # Fume Hood Side Piers (x=5..7 & x=40..42, y=12..29)
    c.rect(5, 12, 7, 29, cw[4])
    c.vline(5, 12, 29, cw[5])
    c.rect(40, 12, 42, 29, cw[2])

    # Illuminated Interior Extraction Chamber (x=8..39, y=12..28)
    c.rect(8, 12, 39, 26, cw[4])
    # Horizontal exhaust baffle slots along rear chamber wall
    c.hline(10, 37, 15, ib[3])
    c.hline(10, 37, 22, ib[3])
    # Dark slate interior work deck inside hood (y=26..28)
    c.rect(8, 26, 39, 28, ku[2])

    # Apparatus inside chamber:
    # Left: Ring stand + Bunsen flame heating round-bottom boiling orange flask (x=12..21, y=15..27)
    c.vline(13, 14, 27, st[3])
    c.hline(12, 18, 27, st[2])
    c.hline(13, 19, 21, st[4])
    c.vline(17, 24, 27, st[4])  # Bunsen burner tube
    c.ellipse(17.5, 19.5, 3.0, 2.6, gl[5])
    c.ellipse(17.5, 20.2, 2.5, 1.8, og[3])
    c.vline(17, 15, 17, gl[5])  # flask neck + condenser tube curving right
    c.line(18, 15, 24, 18, gl[5])

    # Right: Receiving Erlenmeyer flask with emerald green distillate + tall beaker (x=25..36)
    c.poly([(25, 18), (26, 18), (28, 26), (23, 26)], gl[4])
    c.poly([(24, 22), (27, 22), (28, 26), (23, 26)], gn[3])
    c.rect(32, 20, 36, 26, gl[4])
    c.rect(33, 22, 35, 26, tl[3])

    # Clear Vertical-Sliding Tempered Glass Sash Window (half-lowered: y=12..22)
    # Tinted upper glass sheen + diagonal reflections + steel sash grab handle at y=22
    for gx in range(8, 40):
        c.px(gx, 12, gl[3])
    c.line(11, 20, 18, 13, wh[6])
    c.line(12, 20, 19, 13, gl[6])
    c.line(28, 20, 34, 14, wh[6])
    c.rect(8, 21, 39, 22, st[4])  # sliding sash bottom rail & handle
    c.hline(18, 29, 22, ku[2])

    # Aerodynamic dark-slate airfoil sill & worktop ledge (x=4..43, y=29..30)
    c.hline(4, 43, 29, ku[3])
    c.hline(4, 43, 30, ku[1])

    # Lower Acid/Flammable Base Storage Cabinet (x=5..42, y=31..44)
    c.rect(5, 31, 42, 44, ib[4])
    c.vline(5, 31, 44, cw[3])
    c.rect(7, 32, 22, 42, cw[3])
    c.frame(7, 32, 22, 42, ib[3])
    c.rect(25, 32, 40, 42, cw[3])
    c.frame(25, 32, 40, 42, ib[3])
    # Door handles & yellow flammable warning diamond
    c.vline(20, 35, 38, st[2])
    c.vline(27, 35, 38, st[2])
    c.poly([(13, 35), (15, 37), (13, 39), (11, 37)], yl[4])
    c.px(13, 37, rd[3])
    c.rect(6, 43, 41, 44, ku[1])

    c.outline_silhouette(ku[0], 3, 0, 44, 45)
    c.shadow_under(6, 44, 45, 46, sh)

    # Glowing interior hood fluorescent light, Bunsen flame, boiling bubbles & digital airflow LED AFTER outline
    c.hline(10, 37, 12, wh[6])
    c.hline(11, 36, 13, gl[6])
    c.px(17, 23, tl[5])   # blue-cyan Bunsen flame core
    c.px(17, 22, og[5])   # flame tip
    c.px(17, 19, og[5])   # glowing boiling orange liquid
    c.px(18, 18, wh[6])   # vapor bubble
    c.px(25, 24, gn[5])   # emerald flask glow
    c.hline(32, 35, 10, gn[4])  # safe airflow green LED bar
    c.px(37, 10, tl[5])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-sci-mic (1x2 = 16x32, Class A)
# Detailed white-and-steel binocular laboratory microscope beside a tray of
# glass specimen slides.
# ---------------------------------------------------------------------------
def make_sci_mic() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    gl = R["glass"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    pk = R["pink"]
    cd = R["cedar"]
    sh = R["asphalt"][0]

    # Heavy white enamel microscope base foot (x=2..10, y=24..28)
    c.rect(2, 25, 10, 28, cw[3])
    c.hline(2, 10, 24, wh[6])
    c.hline(2, 9, 25, cw[5])
    c.hline(2, 10, 28, st[2])
    # Substage illuminator lamp dome at x=5..7, y=23..24
    c.rect(5, 23, 7, 24, ku[2])

    # Curved ergonomic white C-arm backbone on left-back (x=2..4, y=11..24)
    c.rect(2, 12, 4, 24, cw[4])
    c.vline(2, 12, 24, wh[6])
    c.vline(4, 13, 24, cw[2])
    # Coarse & fine coaxial focus knob wheel (x=2..4, y=20..22)
    c.rect(2, 20, 4, 22, ku[2])
    c.px(3, 21, st[5])

    # Black mechanical XY specimen stage (x=3..10, y=18..19) + glass slide
    c.rect(3, 18, 10, 19, ku[1])
    c.hline(4, 9, 17, gl[5])  # glass microscope slide on stage

    # Upper optical head & revolving chrome objective turret (x=4..9, y=10..16)
    c.rect(3, 10, 8, 13, cw[5])
    c.hline(3, 8, 10, wh[6])
    c.rect(5, 13, 8, 14, st[4])  # revolving nosepiece
    # Three color-banded objective lenses pointing at stage
    c.vline(5, 15, 16, st[5])
    c.px(5, 15, rd[3])
    c.vline(7, 15, 16, st[4])
    c.px(7, 15, yl[4])
    c.px(8, 15, bl[4])

    # Angled twin black binocular eyepieces jutting top-right (x=6..10, y=6..10)
    c.line(6, 10, 8, 6, ku[2])
    c.line(7, 10, 9, 6, ku[3])
    c.line(8, 10, 10, 7, ku[1])
    c.px(8, 6, gl[5])
    c.px(10, 7, gl[4])

    # Wooden tray of stained glass specimen slides on right (x=11..14, y=20..28)
    c.rect(11, 20, 14, 28, cd[3])
    c.vline(11, 20, 28, cd[5])
    for sy, scol in ((21, pk[4]), (23, bl[4]), (25, rd[4]), (27, yl[4])):
        c.hline(12, 13, sy, gl[6])
        c.px(12, sy, scol)

    c.outline_silhouette(ku[0], 0, 4, 15, 29)
    c.shadow_under(2, 15, 29, 30, sh)

    # Glowing condenser light beam under specimen slide AFTER outline
    c.px(6, 23, yl[5])
    c.px(6, 17, wh[6])
    c.px(7, 17, pk[4])
    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-sci-cab (2x3 = 32x48, Class B)
# Glass-front steel chemical storage cabinet lined with amber, cobalt, and
# emerald reagent bottles.
# ---------------------------------------------------------------------------
def make_sci_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cw = R["coolwhite"]
    ib = R["ibushi"]
    st = R["steel"]
    ku = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    og = R["orange"]
    bl = R["blue"]
    gn = R["green"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # 3/4 Top Steel Slab (x=4..27, y=3..8)
    c.rect(4, 3, 27, 8, cw[4])
    c.hline(4, 27, 3, cw[5])
    c.vline(4, 3, 8, cw[5])
    c.rect(6, 4, 25, 7, cw[3])
    c.hline(4, 27, 9, ib[4])

    # Main Steel Cabinet Outer Frame (x=4..27, y=10..44)
    c.rect(4, 10, 27, 44, cw[3])
    c.vline(4, 10, 44, cw[5])
    c.vline(27, 10, 44, ib[3])

    # Twin Glass-Front Doors (left x=6..15, right x=16..25, y=11..37)
    for dx0, dx1 in ((6, 14), (17, 25)):
        c.rect(dx0, 12, dx1, 36, ku[1])  # dark interior behind glass
        # 3 interior steel shelves at y=18, 24, 30
        for sy in (18, 24, 30):
            c.hline(dx0, dx1, sy, st[4])

    # Colorful Apothecary Reagent Bottles on 4 shelves (amber, cobalt, emerald)!
    # Shelf 1 (y=13..17)
    bottles_s1 = [(7, og[3], og[4]), (10, bl[3], bl[5]), (13, gn[2], gn[4]), (18, bl[2], bl[4]), (21, og[2], og[4]), (23, gn[3], gn[5])]
    for bx, b_col, b_hi in bottles_s1:
        c.rect(bx, 14, bx + 1, 17, b_col)
        c.px(bx, 13, b_hi)
        c.px(bx, 15, wh[6])  # chemical formula label

    # Shelf 2 (y=19..23)
    bottles_s2 = [(7, gn[2], gn[4]), (10, og[3], og[5]), (12, og[2], og[4]), (18, gn[3], gn[5]), (20, bl[3], bl[5]), (23, og[3], og[4])]
    for bx, b_col, b_hi in bottles_s2:
        c.rect(bx, 20, bx + 1, 23, b_col)
        c.px(bx, 19, wh[5])  # ground glass stopper
        c.px(bx, 21, wh[6])

    # Shelf 3 (y=25..29)
    bottles_s3 = [(7, bl[2], bl[4]), (11, gn[2], gn[4]), (18, og[2], og[4]), (22, bl[3], bl[5])]
    for bx, b_col, b_hi in bottles_s3:
        c.rect(bx, 26, bx + 2, 29, b_col)
        c.px(bx + 1, 25, b_hi)
        c.hline(bx, bx + 1, 27, wh[6])

    # Shelf 4 (y=31..35): Large amber & emerald stock jugs
    for bx, b_col, b_hi in ((7, og[2], og[4]), (11, bl[2], bl[4]), (18, gn[2], gn[4]), (22, og[3], og[4])):
        c.rect(bx, 32, bx + 2, 35, b_col)
        c.px(bx + 1, 31, wh[5])
        c.px(bx, 33, yl[4])  # hazard label

    # Diagonal glass pane specular sheen & center steel door mullions (x=15..16)
    c.line(7, 21, 12, 16, gl[5])
    c.line(18, 27, 23, 22, gl[5])
    c.rect(15, 11, 16, 37, cw[4])
    c.vline(15, 11, 37, ib[2])
    # Chrome lock latch
    c.rect(14, 23, 17, 25, st[5])
    c.px(15, 24, ku[1])

    # Lower Spill-Containment Drawer & Hazard Placard (y=38..43)
    c.rect(6, 38, 25, 42, ib[4])
    c.hline(6, 25, 38, cw[4])
    c.hline(13, 18, 40, st[2])
    # Yellow caution triangle badge
    c.px(9, 39, yl[4])
    c.hline(8, 10, 40, yl[4])
    c.rect(5, 43, 26, 44, ku[2])

    c.outline_silhouette(ku[0], 3, 2, 28, 45)
    c.shadow_under(5, 29, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-sci-skl (1x3 = 16x48, Class A)
# Articulated classroom human skeleton anatomical model hanging from a
# wheeled chrome stand.
# ---------------------------------------------------------------------------
def make_sci_skl() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    cr = R["cream"]
    wh = R["white"]
    sn = R["stone"]
    st = R["steel"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Wheeled 5-star chrome stand base (y=41..45) + rear chrome hanging rod (x=11)
    c.hline(3, 13, 43, st[4])
    c.hline(5, 11, 42, st[5])
    for wx in (3, 7, 13):
        c.px(wx, 44, ku[2])
        c.px(wx, 45, ku[1])
    c.vline(11, 4, 42, st[4])
    c.vline(12, 5, 42, st[2])
    # Top suspension arm hooking skeleton cranium (x=7..11, y=3..4)
    c.hline(7, 11, 3, st[5])
    c.px(7, 4, st[6])

    # Cranium & Mandible Skull (x=5..9, y=5..10)
    c.rect(5, 5, 9, 8, cr[5])
    c.hline(6, 8, 5, wh[6])
    c.px(6, 7, ku[0])  # left eye orbit
    c.px(8, 7, ku[0])  # right eye orbit
    c.rect(6, 9, 8, 10, cr[4])  # jaw / teeth
    c.px(7, 9, sn[3])

    # Cervical spine & Clavicle collarbones (y=11..12)
    c.px(7, 11, cr[4])
    c.hline(4, 10, 12, cr[5])

    # Ribcage & Sternum (x=5..9, y=13..19)
    c.vline(7, 13, 21, cr[5])  # sternum / thoracic spine
    for ry in (13, 15, 17, 19):
        c.hline(5, 9, ry, cr[5])
        c.px(5, ry, wh[6])
        c.px(9, ry, cr[3])
    for ry in (14, 16, 18):
        c.px(6, ry, ku[1])  # intercostal hollow
        c.px(8, ry, ku[1])

    # Articulated Arms (Humerus + Radius/Ulna + Hand bones, x=3 and x=10, y=13..27)
    c.vline(3, 13, 19, cr[5])
    c.px(3, 20, sn[3])  # elbow joint
    c.vline(3, 21, 26, cr[4])
    c.px(3, 27, cr[5])  # left hand
    c.vline(10, 13, 19, cr[3])
    c.px(10, 20, sn[2])
    c.vline(10, 21, 26, cr[3])
    c.px(10, 27, cr[4])

    # Lumbar Spine & Butterfly Pelvis Ilium (x=5..9, y=20..25)
    c.px(7, 21, cr[4])
    c.rect(5, 22, 9, 24, cr[5])
    c.px(7, 23, ku[1])  # pelvic foramen
    c.px(5, 25, cr[4])
    c.px(9, 25, cr[3])

    # Femur, Patella Knee, Tibia/Fibula & Skeletal Feet (x=5..6 & x=8..9, y=26..39)
    c.vline(5, 26, 32, cr[5])
    c.px(5, 33, wh[6])  # left patella
    c.vline(5, 34, 38, cr[4])
    c.hline(4, 5, 39, cr[5])  # left foot

    c.vline(9, 26, 32, cr[4])
    c.px(9, 33, cr[5])  # right patella
    c.vline(9, 34, 38, cr[3])
    c.hline(9, 10, 39, cr[4])  # right foot

    c.outline_silhouette(ku[0], 1, 2, 14, 46)
    c.shadow_ellipse(8.5, 45.0, 5.5, 1.8, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-sci-frg (2x3 = 32x48, Class B)
# White upright laboratory specimen refrigerator with digital temperature
# readout and biohazard sticker.
# ---------------------------------------------------------------------------
def make_sci_frg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cw = R["coolwhite"]
    wh = R["white"]
    ib = R["ibushi"]
    st = R["steel"]
    ku = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gn = R["green"]
    bl = R["blue"]
    gl = R["glass"]
    sh = R["asphalt"][0]

    # 3/4 White Enamel Top Compressor Housing (x=4..27, y=3..8)
    c.rect(4, 3, 27, 8, cw[4])
    c.hline(4, 27, 3, wh[6])
    c.vline(4, 3, 8, wh[6])
    c.rect(6, 4, 25, 7, cw[5])
    # Top ventilation slots
    for vx in range(8, 24, 3):
        c.hline(vx, vx + 1, 5, cw[2])

    # Digital Controller Header Fascia (x=4..27, y=9..12)
    c.rect(4, 9, 27, 12, cw[3])
    c.rect(11, 10, 21, 11, ku[1])  # LED temperature screen bezel

    # Upright Insulated Refrigerator Door & Body (x=4..27, y=13..40)
    c.rect(4, 13, 27, 40, cw[5])
    c.vline(4, 13, 40, wh[6])   # sunlit left door edge
    c.vline(27, 13, 40, cw[2])  # shaded right cheek
    c.hline(5, 26, 13, wh[6])
    c.frame(5, 13, 26, 39, cw[3])  # magnetic door gasket line

    # Brushed-steel vertical grab bar handle on left side (x=7..8, y=19..31)
    c.rect(7, 19, 8, 31, st[4])
    c.vline(7, 19, 31, st[6])
    c.px(8, 20, ku[2])
    c.px(8, 30, ku[2])

    # Small upper inspection window showing chilled blue/green sample racks (x=12..23, y=16..23)
    c.rect(12, 16, 23, 23, ku[2])
    c.rect(13, 17, 22, 22, gl[2])
    c.hline(13, 22, 20, st[4])  # wire shelf inside
    c.rect(14, 18, 16, 19, bl[4])
    c.rect(18, 18, 20, 19, gn[4])
    c.rect(15, 21, 19, 22, tl[4])
    c.line(13, 21, 17, 17, gl[6])  # frosty glass glint

    # High-contrast Orange/Yellow Biohazard Warning Sticker on lower door (x=14..21, y=26..32)
    c.poly([(17.5, 26), (21, 32), (14, 32)], og[4])
    c.poly([(17.5, 27), (20, 31), (15, 31)], yl[4])
    c.px(17, 29, ku[0])
    c.px(18, 29, ku[0])
    c.px(17, 30, og[3])
    # Blue cryo-storage label beside sticker
    c.rect(14, 34, 21, 36, bl[3])
    c.hline(15, 20, 35, wh[6])

    # Lower Compressor Louver Grille & Leveling Feet (y=41..44)
    c.rect(4, 41, 27, 44, ib[3])
    for ly in (42, 43):
        c.hline(7, 24, ly, ku[1])

    c.outline_silhouette(ku[0], 3, 2, 28, 45)
    c.shadow_under(5, 29, 45, 46, sh)

    # Glowing cyan -20C digital temperature readout & green power LED AFTER outline
    c.hline(13, 17, 10, tl[5])
    c.hline(14, 17, 11, gl[6])
    c.px(20, 10, gn[4])
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-sci-stl (1x1 = 16x16, Class A)
# Round chrome-legged laboratory stool with dark slate padded swivel seat.
# ---------------------------------------------------------------------------
def make_sci_stl() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    ku = R["kuro"]
    ap = R["asphalt"]
    st = R["steel"]
    wh = R["white"]
    sh = ap[0]

    # Four splayed chrome legs + circular footrest ring (y=7..14)
    c.line(6, 7, 3, 13, st[4])
    c.line(7, 7, 5, 14, st[5])
    c.line(8, 7, 10, 14, st[3])
    c.line(9, 7, 12, 13, st[2])
    # Central swivel spindle
    c.vline(7, 7, 11, st[5])
    # Chrome footrest hoop at y=10..11
    c.hline(4, 11, 11, st[4])
    c.hline(5, 9, 10, st[5])
    # Rubber leg caps
    for fx, fy in ((3, 13), (5, 14), (10, 14), (12, 13)):
        c.px(fx, fy, ku[1])

    # Round 3/4 Padded Dark-Slate Vinyl Swivel Seat (cx=7.5, cy=4.8, rx=5.0, ry=2.4)
    c.ellipse(7.5, 5.6, 5.0, 2.3, ku[1])  # front/bottom cushion thickness
    c.ellipse(7.5, 4.6, 5.0, 2.3, ku[3])  # top vinyl plane
    c.ellipse(7.0, 4.2, 3.4, 1.4, ap[4])  # top-left vinyl sheen
    c.px(5, 4, wh[4])

    c.outline_silhouette(ku[0], 1, 1, 14, 15)
    c.shadow_ellipse(8.0, 14.2, 5.2, 1.4, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-sci-shw (1x3 = 16x48, Class A)
# Bright yellow emergency lab eye-wash bowl and overhead pull-handle safety
# shower pipe.
# ---------------------------------------------------------------------------
def make_sci_shw() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    gn = R["green"]
    wh = R["white"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Floor mounting flange around standpipe (x=6..12, y=42..45)
    c.ellipse(9.0, 43.8, 3.6, 1.6, yl[2])
    c.ellipse(9.0, 43.2, 3.0, 1.2, yl[4])

    # Tall high-visibility yellow vertical standpipe on right-center (x=8..10, y=4..43)
    c.rect(8, 4, 10, 43, yl[3])
    c.vline(8, 4, 43, yl[5])
    c.vline(10, 4, 43, og[2])
    # Pipe coupling collars
    for cy_p in (14, 29, 38):
        c.hline(8, 10, cy_p, st[4])

    # Overhead shower pipe bend & flared yellow deluge showerhead bell (x=2..10, y=3..9)
    c.hline(5, 10, 3, yl[4])
    c.hline(5, 9, 4, yl[3])
    c.vline(5, 4, 5, yl[4])
    # Flared conical yellow shower bell at x=2..8, y=6..9
    c.poly([(4, 6), (6, 6), (8, 9), (2, 9)], yl[4])
    c.line(4, 6, 2, 9, yl[5])
    c.hline(2, 8, 9, og[3])

    # Hanging chrome triangular pull-rod handle on right (x=11..13, y=5..18)
    c.hline(10, 12, 5, st[4])
    c.vline(12, 6, 15, st[5])
    c.hline(11, 13, 18, st[5])
    c.line(12, 15, 11, 18, st[5])
    c.line(12, 15, 13, 18, st[3])

    # Green Safety Cross Sign Plaque mounted on standpipe (x=7..11, y=18..22)
    c.rect(7, 18, 11, 22, gn[3])
    c.hline(8, 10, 20, wh[6])
    c.vline(9, 19, 21, wh[6])

    # Mid-height Round 3/4 Bright-Yellow Eye-Wash Basin Bowl (cx=5.5, cy=26.5)
    c.hline(6, 8, 28, st[4])  # drain elbow into standpipe
    c.ellipse(5.5, 27.5, 4.2, 2.3, og[3])
    c.ellipse(5.5, 26.2, 4.4, 2.1, yl[4])
    c.ellipse(5.5, 26.2, 3.2, 1.3, st[2])  # recessed basin interior
    # Twin green/chrome aerated eye-wash nozzles + push paddle
    c.px(4, 26, gn[4])
    c.px(7, 26, gn[4])
    c.px(2, 29, st[5])  # push flag paddle

    c.outline_silhouette(ku[0], 0, 2, 15, 46)
    c.shadow_ellipse(9.5, 44.5, 4.5, 1.6, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-sci-crt (2x2 = 32x32, Class B)
# Two-tier stainless lab utility cart carrying Erlenmeyer flasks, graduated
# cylinders, and safety goggles.
# ---------------------------------------------------------------------------
def make_sci_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    gl = R["glass"]
    gn = R["green"]
    pk = R["pink"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear swivel casters
    for wx in (8, 23):
        c.rect(wx, 25, wx + 1, 27, ku[2])

    # Lower Stainless-Steel Lipped Shelf (x=6..26, y=20..24)
    c.rect(6, 20, 26, 23, st[4])
    c.hline(6, 26, 20, st[6])
    c.hline(6, 26, 24, st[2])
    # Lab safety goggles (cyan lens + blue strap) & white squirt wash bottles on lower shelf
    c.rect(8, 19, 13, 21, bl[3])
    c.rect(9, 20, 12, 21, gl[6])
    c.rect(17, 18, 19, 22, wh[6])
    c.px(18, 17, bl[4])
    c.rect(21, 18, 23, 22, wh[5])
    c.px(22, 17, pk[4])

    # Tubular chrome corner posts & left push handle (x=3..5, y=9..14)
    for px_c in (6, 25):
        c.rect(px_c, 12, px_c + 1, 26, st[4])
        c.vline(px_c, 12, 26, cw[5])
    c.hline(3, 5, 10, cw[5])
    c.hline(3, 5, 13, st[3])
    c.vline(3, 10, 13, wh[6])

    # Upper 3/4 Lipped Stainless-Steel Tray (x=5..27, y=9..14)
    c.rect(5, 9, 27, 13, st[5])
    c.rect(7, 10, 25, 12, st[4])
    c.hline(5, 27, 9, cw[5])
    c.hline(5, 27, 13, st[6])
    c.hline(5, 27, 14, st[2])

    # Front caster wheels (y=27..28)
    for wx in (6, 25):
        c.rect(wx, 27, wx + 1, 28, ku[1])
        c.px(wx, 27, st[5])

    # Glassware on upper stainless tray:
    # 1. Erlenmeyer flask with emerald green reagent (x=8..12, y=5..11)
    c.vline(10, 5, 7, gl[5])
    c.poly([(10, 7), (10, 7), (12, 11), (8, 11)], gl[5])
    c.poly([(9, 9), (11, 9), (12, 11), (8, 11)], gn[3])

    # 2. Erlenmeyer flask with magenta-pink phenolphthalein indicator (x=14..18, y=6..11)
    c.vline(16, 6, 7, gl[5])
    c.poly([(16, 7), (16, 7), (18, 11), (14, 11)], gl[5])
    c.poly([(15, 9), (17, 9), (18, 11), (14, 11)], pk[3])

    # 3. Tall pair of graduated measuring cylinders on right (x=20..24, y=3..11)
    c.rect(20, 3, 21, 11, gl[5])
    c.rect(20, 6, 21, 11, tl[3])
    c.hline(19, 22, 11, gl[6])
    c.rect(23, 5, 24, 11, gl[4])
    c.rect(23, 8, 24, 11, bl[4])

    c.outline_silhouette(ku[0], 2, 2, 28, 29)
    c.shadow_under(6, 28, 29, 30, sh)

    # Bright chemical & glass highlights AFTER outline
    c.px(9, 10, gn[5])
    c.px(15, 10, pk[5])
    c.px(20, 4, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-sci-prd (3x2 = 48x32, Class B, hang=True)
# Large laminated periodic table of elements wall chart with color-coded
# element blocks.
# ---------------------------------------------------------------------------
def make_sci_prd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    gn = R["green"]
    tl = R["teal"]
    pk = R["pink"]

    # Central hanging cord & metal eyelet peaking at top center (x=21..26, y=2..4)
    c.line(23, 2, 19, 4, st[4])
    c.line(24, 2, 28, 4, st[3])
    c.hline(23, 24, 2, st[6])

    # Top & Bottom Black Wooden Scroll Dowels (x=3..44, y=4..5 and y=27..28)
    c.rect(3, 4, 44, 5, ku[2])
    c.hline(3, 44, 4, ku[4])
    c.rect(3, 27, 44, 28, ku[2])
    c.hline(3, 44, 27, ku[3])

    # Crisp Laminated Poster Sheet (x=4..43, y=6..26)
    c.rect(4, 6, 43, 26, wh[6])
    c.vline(43, 6, 26, cw[4])
    c.hline(4, 43, 26, cw[4])
    # Subtle diagonal laminate gloss reflection
    c.line(12, 20, 26, 6, wh[5])

    # Header Title Bar & Color Legend (y=7..8)
    c.hline(15, 32, 7, ku[2])

    # Unmistakable 18-Group Periodic Table Silhouette (x=6..41, each group = 2px wide -> 36px!)
    # Rows (periods 1..7) at y=9..10 (P1), y=11..12 (P2-3), y=13..19 (P4-7)
    # Period 1: H (leftmost x=6..7) and He (rightmost x=40..41)
    c.rect(6, 9, 7, 10, gn[4])    # Hydrogen
    c.rect(40, 9, 41, 10, tl[4])  # Helium

    # Periods 2 & 3 (y=11..13): s-block cols 1-2 (x=6..9) + p-block cols 13-18 (x=30..41)
    c.rect(6, 11, 7, 13, rd[3])    # Alkali metals (Li, Na)
    c.rect(8, 11, 9, 13, og[4])    # Alkaline earth (Be, Mg)
    c.rect(30, 11, 31, 13, gn[3])  # Boron/Al
    c.rect(32, 11, 35, 13, gn[4])  # C, N, O nonmetals
    c.rect(36, 11, 37, 13, yl[4])  # O / S
    c.rect(38, 11, 39, 13, pk[4])  # Halogens (F, Cl)
    c.rect(40, 11, 41, 13, tl[4])  # Noble gases (Ne, Ar)

    # Periods 4..7 (y=14..20): Full 18-column span including d-block transition metals valley (x=10..29)
    c.rect(6, 14, 7, 20, rd[3])    # Alkali
    c.rect(8, 14, 9, 20, og[4])    # Alkaline earth
    c.rect(10, 14, 29, 20, bl[4])  # d-block Transition Metals (blue)
    c.rect(30, 14, 33, 20, gn[3])  # Post-transition metals
    c.rect(34, 14, 37, 20, yl[4])  # Metalloids / chalcogens
    c.rect(38, 14, 39, 20, pk[4])  # Halogens
    c.rect(40, 14, 41, 20, tl[4])  # Noble gases

    # Crisp white cell grid dividers so individual element tiles read cleanly!
    for gy in (11, 14, 16, 18):
        c.hline(6, 41, gy, wh[5])
    for gx in range(8, 41, 2):
        for gy in range(9, 21):
            if c.buf[gy, gx, 3] == 255 and tuple(c.buf[gy, gx, :3]) != wh[6][:3]:
                if gy in (10, 13, 17, 20):
                    c.px(gx, gy, cw[4])

    # Detached 2-Row Lanthanide & Actinide f-block strip at bottom (x=12..39, y=22..25)
    c.rect(12, 22, 39, 23, pk[3])
    c.rect(12, 24, 39, 25, og[3])
    for gx in range(14, 39, 2):
        c.px(gx, 22, wh[5])
        c.px(gx, 24, wh[5])

    # Wall-mounted chart (hang=True): zero ground shadow
    c.outline_silhouette(ku[0], 2, 1, 45, 29)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-sci-tbl", 4, 2, "Class B", make_sci_tbl),
    ("mc-w01-sci-hud", 3, 3, "Class B", make_sci_hud),
    ("mc-w01-sci-mic", 1, 2, "Class A", make_sci_mic),
    ("mc-w01-sci-cab", 2, 3, "Class B", make_sci_cab),
    ("mc-w01-sci-skl", 1, 3, "Class A", make_sci_skl),
    ("mc-w01-sci-frg", 2, 3, "Class B", make_sci_frg),
    ("mc-w01-sci-stl", 1, 1, "Class A", make_sci_stl),
    ("mc-w01-sci-shw", 1, 3, "Class A", make_sci_shw),
    ("mc-w01-sci-crt", 2, 2, "Class B", make_sci_crt),
    ("mc-w01-sci-prd", 3, 2, "Class B (hang)", make_sci_prd),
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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b02 Chemistry & Biology Lab (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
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
        stage_zone_h = 268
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

        short_id = item_id.replace("mc-w01-", "")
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
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("mc01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
