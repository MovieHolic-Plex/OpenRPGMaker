#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b01.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b01
Title: 붕괴된 마천루·폐오피스 잔해 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional sunlight)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[k])), int(round(xs[k + 1])), y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w02-ofc-dsk — 48x32px (3x2, Class B)
# 뒤집힌 사무용 책상 — Overturned steel office desk with spilled drawers and broken monitor.
# ---------------------------------------------------------------------------
def make_ofc_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    gls = R["glass"]
    flw = R["floorwood"]

    # Ground contact shadow beneath overturned desk, spilled drawer & broken monitor
    c.ellipse(24.0, 26.5, 22.0, 3.8, ink[0])
    c.rect(4, 24, 44, 27, ink[0])

    # --- Overturned Steel Office Desk Tipped Onto Its Back Edge (x=4..35, y=4..26) ---
    # Vertical overturned laminate desktop slab acting as rear barrier wall (x=4..34, y=4..12)
    # With 3px top thickness edge (y=4..6) + exposed under-desk steel frame facing front!
    c.rect(4, 4, 34, 24, stl[0])
    c.rect(5, 5, 33, 7, flw[3])  # upturned laminate desktop edge (3/4 top strip)
    c.hline(5, 32, 5, flw[4])
    c.hline(5, 33, 8, kur[0])

    # Left Pedestal Drawer Box lying horizontally on its back — 7px deep 3/4 Top Plane (x=5..18, y=8..15)!
    c.rect(5, 8, 18, 24, stl[0])
    c.rect(6, 9, 17, 14, stl[4])  # exposed steel side wall now facing UP!
    c.hline(6, 16, 9, stl[5])
    c.rect(12, 10, 16, 13, cha[3])  # rust patch on steel pedestal top
    c.hline(6, 17, 15, stl[6])  # crisp 1px front lip
    c.hline(6, 17, 16, kur[0])
    # Front-facing drawer slots (y=17..23, x=6..17): top slot empty/dark, lower drawer hanging half-out
    c.rect(6, 17, 17, 19, kur[0])  # empty drawer cavity
    c.rect(6, 20, 17, 23, stl[2])
    c.hline(9, 14, 21, stl[5])  # chrome pull handle

    # Right Kneehole Cavity & Jutting Tubular Steel Legs Pointing Forward! (x=19..34, y=9..24)
    c.rect(19, 9, 33, 23, ibu[1])
    c.rect(20, 10, 32, 21, kur[1])  # dark underside of desktop
    # Horizontal steel stiffener channel under desktop
    c.hline(20, 32, 14, stl[3])
    c.hline(20, 32, 15, stl[1])
    # Four horizontal steel legs jutting out toward viewer (3/4 foreshortened bars with rubber feet!)
    for lx, ly in ((5, 7), (32, 7), (5, 22), (32, 22)):
        c.rect(lx, ly, lx + 3, ly + 2, stl[3])
        c.hline(lx, lx + 3, ly, stl[5])
        c.px(lx + 3, ly + 1, kur[0])  # black rubber foot cap

    # Spilled Steel Drawer Box Lying on Floor in Front-Left (x=7..19, y=22..29) + Yellowed Folders!
    c.rect(7, 22, 19, 28, stl[0])
    c.rect(8, 22, 18, 25, kur[1])  # open drawer interior
    c.rect(9, 22, 16, 24, yel[4])  # manila folders inside drawer
    c.hline(8, 18, 25, stl[5])  # drawer front top rim
    c.rect(8, 26, 18, 28, stl[3])
    c.hline(11, 15, 27, stl[6])  # drawer handle
    # Spilled white & yellow office papers fanned across floor (x=19..30, y=23..29)
    c.poly([(20, 24), (25, 23), (26, 27), (21, 28)], yel[4])
    c.poly([(24, 25), (29, 26), (28, 29), (23, 28)], crm[5])
    c.px(25, 27, stl[3])

    # --- Smashed Office LCD/CRT Monitor Tumbled on Right Side (x=33..45, y=13..28) ---
    # Monitor casing in 3/4 view (5px deep top casing y=14..18 + cracked glass screen face y=19..26)
    c.rect(34, 14, 45, 27, kur[0])
    c.rect(35, 15, 44, 18, ibu[4])  # 3/4 top plastic housing
    c.hline(35, 43, 15, ibu[6])
    c.hline(35, 44, 18, ibu[6])  # front bezel lip
    c.rect(35, 19, 44, 26, ibu[2])  # bezel
    c.rect(36, 20, 43, 25, gls[0])  # dark dead screen
    # Spiderweb glass crack & cyan glint across monitor screen
    c.line(37, 20, 42, 25, gls[4])
    c.line(42, 21, 38, 24, gls[5])
    c.px(39, 22, gls[6])
    # Snapped monitor stand & tangled black VGA/power cable snaking back to desk
    c.rect(31, 21, 34, 24, kur[2])
    c.line(27, 21, 34, 23, kur[0])
    c.line(29, 22, 33, 25, kur[2])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-ofc-fil — 32x48px (2x3, Class A)
# 녹슨 철제 파일 캐비닛 — Dented four-drawer steel filing cabinet spilling yellowed folders.
# ---------------------------------------------------------------------------
def make_ofc_fil() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(16.5, 44.2, 12.0, 2.6, ink[0])
    c.rect(5, 43, 26, 45, ink[0])

    # --- Upright 4-Drawer Steel Filing Cabinet Body (x=7..25, y=4..43) ---
    c.rect(7, 4, 25, 43, stl[0])

    # 1) Class A 3/4 Top Plane (6px deep: y=4..10, x=8..24)
    c.rect(8, 5, 24, 10, ibu[4])
    c.hline(8, 23, 5, ibu[6])  # top-left highlight
    c.vline(8, 5, 10, ibu[5])
    # Dent & orange-brown rust patch on top right of cabinet
    c.rect(17, 6, 23, 9, cha[3])
    c.rect(19, 7, 22, 8, cha[4])
    # Loose dusty folder resting crookedly on top of cabinet
    c.rect(10, 6, 15, 8, yel[3])
    c.hline(10, 14, 6, yel[4])
    # Crisp 1px front lip + 1px under-lip crease
    c.hline(8, 24, 10, ibu[6])
    c.hline(8, 24, 11, kur[0])

    # 2) Front Vertical Cabinet Frame & 4 Stacked Drawers (y=12..42)
    c.rect(8, 12, 24, 42, ibu[2])
    c.vline(8, 12, 42, ibu[4])
    c.vline(24, 12, 42, ibu[1])

    # Drawer 1 (top, closed & dented: y=13..19)
    c.rect(9, 13, 23, 19, ibu[3])
    c.frame(9, 13, 23, 19, stl[1])
    c.hline(10, 22, 13, ibu[5])
    c.rect(14, 14, 18, 15, crm[4])  # chrome label holder
    c.hline(13, 19, 17, stl[5])  # pull handle
    c.px(21, 14, kur[1])  # small plunger lock

    # Drawer 2 (slightly ajar by 2px: y=20..26)
    c.rect(9, 20, 23, 26, kur[0])
    c.rect(8, 21, 22, 26, ibu[3])
    c.hline(8, 22, 20, yel[3])  # peeking folder edge inside gap
    c.hline(8, 22, 21, ibu[5])
    c.rect(13, 22, 17, 23, crm[3])
    c.hline(12, 18, 24, stl[5])
    c.rect(19, 23, 22, 26, cha[3])  # rust streak

    # Drawer 4 (bottom, closed & heavily rusted at base: y=35..41 — drawn before overhanging open Drawer 3!)
    c.rect(9, 35, 23, 41, ibu[2])
    c.frame(9, 35, 23, 41, stl[0])
    c.rect(14, 37, 22, 41, cha[2])
    c.rect(16, 38, 21, 40, cha[3])
    c.hline(13, 19, 39, stl[4])

    # Drawer 3 (PULLED WIDE OPEN toward viewer/left in 3/4 depth: x=5..22, y=26..37)!
    # Side steel rails & packed yellowed folders inside open drawer box (y=26..31)
    c.rect(5, 26, 22, 37, stl[0])
    c.rect(6, 27, 21, 31, kur[1])
    # Rows of packed manila folders + white sheets sticking up & spilling over side!
    for fy, col in ((26, yel[4]), (27, crm[5]), (28, yel[3]), (29, yel[5]), (30, crm[4])):
        c.hline(7, 20, fy, col)
    # Cascading loose paper hanging over left rim of open drawer (x=4..8, y=28..34)
    c.poly([(5, 28), (9, 28), (7, 34), (4, 33)], crm[5])
    c.line(5, 29, 7, 33, crm[3])
    # Front face of pulled-out Drawer 3 (x=5..22, y=31..36)
    c.hline(6, 21, 31, ibu[6])  # crisp front lip of open drawer
    c.rect(6, 32, 21, 36, ibu[3])
    c.rect(11, 33, 15, 34, crm[5])  # label card
    c.hline(10, 16, 35, stl[6])  # chrome pull handle
    c.rect(6, 34, 9, 36, cha[3])  # rust corner

    # Spilled manila folder & white document sheet on floor at bottom-left (y=42..46)
    c.poly([(4, 43), (11, 42), (12, 45), (5, 46)], yel[3])
    c.hline(6, 10, 44, crm[5])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-ofc-wtr — 32x48px (2x3, Class A)
# 고장난 사무실 정수기 — Cracked plastic water cooler with dusty half-empty blue jug.
# ---------------------------------------------------------------------------
def make_ofc_wtr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    cha = R["cha"]

    # Ground contact shadow + damp water stain beside cooler
    c.ellipse(16.0, 44.2, 11.0, 2.5, ink[0])
    c.ellipse(21.0, 45.0, 5.0, 1.5, R["tarmac"][1])

    # --- 1) Lower Sun-Yellowed Plastic Dispenser Cabinet (x=8..23, y=19..44) ---
    c.rect(8, 19, 23, 44, kur[0])
    # Class A 3/4 Top Collar Plane of Dispenser Cabinet (5px deep: y=19..23, x=9..22)
    c.rect(9, 19, 22, 23, crm[4])
    c.hline(9, 21, 19, crm[5])
    c.ellipse(15.5, 21.0, 4.5, 1.6, crm[2])  # recessed bottle well ring
    c.hline(9, 22, 23, crm[6])  # crisp 1px front lip
    c.hline(9, 22, 24, crm[0])  # 1px under-lip crease

    # Front Vertical Dispenser Body (x=9..22, y=25..43)
    c.rect(9, 25, 22, 43, crm[3])
    c.vline(9, 25, 43, crm[5])  # lit left edge
    c.vline(22, 25, 43, yel[2])  # yellowed shaded right edge
    # Sun-yellowed grime & rust stains on lower plastic housing
    c.rect(15, 34, 21, 43, yel[3])
    c.rect(18, 38, 21, 43, yel[2])

    # Recessed Tap Alcove (x=11..20, y=26..33) with Hot (Red) & Cold (Blue) Spigots + Drip Tray!
    c.rect(11, 26, 20, 33, kur[1])
    c.rect(12, 26, 19, 31, crm[1])
    # Hot & cold push tabs
    c.rect(13, 27, 14, 29, red[3])
    c.px(13, 27, red[4])
    c.rect(17, 27, 18, 29, blu[3])
    c.px(17, 27, blu[4])
    # Removable grey plastic drip tray sticking out slightly in 3/4 (x=10..21, y=32..34)
    c.rect(10, 32, 21, 34, stl[2])
    c.hline(11, 20, 32, stl[4])  # drip grate highlight

    # Cracked Lower Cabinet Front Panel & Louvers (y=36..42)
    c.frame(11, 36, 20, 42, crm[1])
    for ly in (38, 40):
        c.hline(12, 19, ly, kur[2])
    # Diagonal crack across lower plastic door
    c.line(12, 36, 17, 41, kur[0])
    c.px(13, 36, crm[5])

    # Broken side cup-dispenser tube bracket on left wall (x=6..8, y=23..32)
    c.rect(6, 23, 8, 32, stl[1])
    c.vline(7, 24, 31, gls[4])

    # --- 2) Inverted Dusty Half-Empty Blue 5-Gallon Water Jug on Top (x=9..22, y=3..20) ---
    # Molded polycarbonate cylinder with horizontal rib rings & 4px 3/4 top cap!
    c.rect(10, 4, 21, 18, gls[0])
    c.rect(12, 18, 19, 20, gls[1])  # tapered bottle neck seated into collar
    # Upper empty air half of jug (y=5..11): dusty pale blue plastic
    c.rect(11, 5, 20, 11, gls[3])
    c.vline(11, 5, 11, gls[5])
    c.vline(12, 5, 11, gls[4])
    c.vline(20, 5, 11, gls[1])
    # Dust film on top-right shoulder
    c.rect(16, 5, 19, 8, R["tile"][4])

    # Half-Empty Water Meniscus Ellipse at y=11..12 + Deeper Blue Water Below (y=12..18)!
    c.rect(11, 12, 20, 17, blu[2])
    c.vline(11, 12, 17, gls[4])
    c.vline(12, 12, 17, blu[3])
    c.vline(20, 12, 17, blu[0])
    c.hline(11, 20, 12, gls[5])  # bright water surface meniscus ring!
    c.hline(13, 18, 11, gls[4])
    # Horizontal molded structural ribs on jug
    c.hline(11, 20, 8, gls[2])
    c.hline(11, 20, 15, blu[1])

    # 3/4 Elliptical Top Cap of Inverted Jug (4px tall: cx=15.5, cy=4.5, rx=5.5, ry=2.0)
    c.ellipse(15.5, 4.5, 5.6, 2.0, gls[0])
    c.ellipse(15.5, 4.5, 4.7, 1.3, gls[4])
    c.hline(12, 17, 4, gls[6])
    # Crack line down front of plastic jug (leaking dry mineral streak)
    c.line(16, 7, 14, 14, gls[0])
    c.line(17, 7, 15, 14, gls[6])

    # --- 3) Two Fallen Crushed Paper Cups on Floor in Front (y=43..46) ---
    c.rect(6, 43, 9, 45, crm[5])
    c.px(9, 44, kur[1])  # open cup mouth
    c.rect(23, 44, 26, 45, crm[4])
    c.px(23, 44, crm[6])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-ofc-cub — 64x48px (4x3, Class A)
# 덩굴 덮인 파티션 칸막이 — Collapsed fabric office cubicle wall tangled with dry creepers.
# ---------------------------------------------------------------------------
def make_ofc_cub() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    til = R["tile"]
    gls = R["glass"]
    mid = R["midori"]
    mos = R["moss"]
    wod = R["wood"]
    yel = R["yellow"]
    pnk = R["pink"]
    crm = R["cream"]
    cha = R["cha"]

    # Ground contact shadow under L-shaped cubicle partition & collapsed right panel
    c.ellipse(31.0, 42.5, 28.5, 3.8, ink[0])
    c.rect(5, 40, 58, 43, ink[0])

    # --- 1) Left Perpendicular Return Wing Panel (gives true 3/4 structural L-depth! x=5..14, y=7..43) ---
    # Steel stabilizer T-foot at bottom-left
    c.rect(4, 41, 15, 43, stl[0])
    c.hline(5, 14, 41, stl[4])
    # 3/4 Top Aluminum Cap of Left Return Wing (running front-to-back: x=6..13, y=7..14)
    c.rect(6, 7, 13, 42, stl[0])
    c.rect(7, 8, 12, 13, stl[4])
    c.hline(7, 12, 8, stl[6])
    c.vline(7, 8, 13, stl[5])
    c.hline(7, 12, 14, stl[6])  # front lip of return post
    # Front end-cap trim & fabric face of left wing (x=7..12, y=15..41)
    c.rect(7, 15, 12, 41, kaw[3])
    c.vline(7, 15, 41, stl[4])
    c.vline(12, 15, 41, stl[2])

    # --- 2) Main Upright Center-Left Cubicle Wall Bay (x=13..39, y=7..42) ---
    c.rect(13, 7, 39, 42, stl[0])
    # 5px deep 3/4 Top Aluminum Trim Cap (y=7..11, x=14..38)
    c.rect(14, 8, 38, 11, stl[4])
    c.hline(14, 37, 8, stl[6])
    c.hline(14, 38, 11, stl[5])
    c.hline(14, 38, 12, kur[0])

    # Upper Frosted Glass Transom Window Strip (x=15..37, y=13..19) — right half shattered!
    c.rect(15, 13, 37, 19, kur[0])
    c.rect(15, 13, 27, 19, gls[3])
    c.line(16, 14, 21, 18, gls[5])
    c.line(26, 13, 23, 19, gls[0])  # crack edge
    # Broken glass shard teeth in right half of transom (x=28..37)
    c.poly([(28, 13), (31, 13), (28, 17)], gls[4])
    c.poly([(35, 19), (37, 15), (37, 19)], gls[3])
    c.hline(14, 38, 20, stl[3])  # middle aluminum mullion bar

    # Padded Acoustic Slate-Blue Fabric Panel Face (x=15..37, y=21..39)
    c.rect(15, 21, 37, 39, kaw[3])
    # Woven fabric texture & grime stain near bottom
    for fy in range(22, 39, 2):
        for fx in range(16 + (fy % 4 == 0), 37, 3):
            c.px(fx, fy, til[3] if fy < 33 else kaw[2])
    c.rect(28, 34, 37, 39, kaw[2])
    # Baseboard raceway cover with ripped-open ethernet/power outlet socket (y=39..41)
    c.rect(14, 39, 38, 41, stl[2])
    c.rect(21, 39, 24, 40, kur[0])
    c.px(23, 41, cha[5])  # dangling wire

    # Tacked Sticky Notes & Faded Memo Pinned to Cubicle Fabric!
    c.rect(17, 23, 19, 25, yel[4])
    c.px(17, 23, yel[5])
    c.rect(21, 24, 23, 26, pnk[4])
    c.rect(18, 28, 23, 32, crm[4])  # pinned calendar/memo sheet
    c.hline(19, 22, 29, R["red"][3])

    # Center vertical aluminum connector post (x=38..40, y=7..42, bent at top where right bay snapped!)
    c.rect(38, 7, 40, 42, stl[1])
    c.vline(39, 8, 41, stl[4])
    c.rect(36, 41, 42, 43, stl[2])  # middle T-foot

    # --- 3) Collapsed / Leaning Right Cubicle Wall Section (x=40..59, y=14..43) ---
    # Snapped off upper hinge and leaning diagonally down-right onto floor!
    c.poly([(41, 14), (58, 19), (56, 42), (40, 39)], stl[0])
    # 4px 3/4 top aluminum rim of tilted panel
    c.poly([(41, 15), (57, 20), (57, 23), (41, 18)], stl[4])
    c.line(41, 15, 57, 20, stl[6])
    # Torn fabric face of collapsed right panel
    c.poly([(41, 19), (56, 24), (55, 41), (41, 38)], kaw[2])
    c.poly([(43, 21), (54, 25), (53, 38), (42, 36)], kaw[3])
    # Diagonal tear in fabric exposing dark acoustic foam core
    c.line(46, 25, 51, 34, kur[0])
    c.line(47, 25, 52, 34, cha[2])

    # --- 4) Tangled Dry Wasteland Creepers & Vines Draped Over Top & Panels! ---
    # Woody dry vine stems snaking over top aluminum rail and down center post
    vine_stems = [
        ((10, 9), (19, 12)),
        ((19, 12), (27, 22)),
        ((27, 22), (31, 33)),
        ((25, 8), (37, 11)),
        ((37, 11), (44, 21)),
        ((44, 21), (49, 31)),
    ]
    for (x0, y0), (x1, y1) in vine_stems:
        c.line(x0, y0, x1, y1, wod[2])
        c.px((x0 + x1) // 2, (y0 + y1) // 2, wod[4])

    # Leafy dry olive-green creeper clusters (`midori` & `moss`, 2-4px organic clusters, no round blobs)
    leaf_clusters = [
        (12, 10), (16, 11), (21, 13), (25, 18), (29, 25),
        (34, 9), (38, 13), (41, 17), (46, 23), (51, 29), (31, 34)
    ]
    for lx, ly in leaf_clusters:
        c.rect(lx - 1, ly - 1, lx + 2, ly + 1, mid[1])
        c.px(lx - 1, ly - 1, mid[5])
        c.px(lx, ly - 1, mid[4])
        c.px(lx + 1, ly, mos[3])
        c.px(lx, ly + 1, mid[2])
        if (lx + ly) % 2 == 0:
            c.px(lx - 2, ly, mos[4])
            c.px(lx + 2, ly + 1, mid[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-ofc-srv — 32x48px (2x3, Class A)
# 타버린 서버 랙 캐비닛 — Open charred server tower rack with dangling ribbon cables.
# ---------------------------------------------------------------------------
def make_ofc_srv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    mid = R["midori"]

    # Ground contact shadow
    c.ellipse(16.0, 44.2, 12.5, 2.6, ink[0])
    c.rect(5, 43, 27, 45, ink[0])

    # --- Main Charred 19-Inch Server Tower Rack (x=5..26, y=3..43) ---
    c.rect(5, 3, 26, 43, kur[0])

    # 1) Class A 3/4 Top Roof Plane (6px deep: y=3..9, x=6..25)
    c.rect(6, 4, 25, 9, kur[3])
    c.hline(6, 24, 4, kur[5])  # top-left gunmetal highlight
    c.vline(6, 4, 9, kur[4])
    # Top exhaust fan grille & black soot burn ring around right fan!
    c.rect(9, 5, 14, 8, kur[1])
    c.px(11, 6, stl[3])
    c.rect(16, 5, 22, 8, kur[0])  # charred fan blowout
    c.px(18, 6, cha[2])
    c.px(20, 7, cha[1])
    # Crisp 1px front bezel lip + 1px under-lip shadow
    c.hline(6, 25, 9, kur[6])
    c.hline(6, 25, 10, kur[0])

    # 2) Open Rack Vertical Side Rails (x=6..8 & x=23..25, y=11..42) with square mounting holes
    c.rect(6, 11, 8, 42, kur[2])
    c.vline(6, 11, 42, kur[4])
    c.rect(23, 11, 25, 42, kur[1])
    for ry in range(13, 41, 4):
        c.px(7, ry, stl[4])
        c.px(24, ry, stl[2])

    # 3) Stacked 1U/2U Server Blades & Scorched Burnout Cavity Inside Rack (x=9..22, y=11..41)
    c.rect(9, 11, 22, 41, kur[0])

    # Upper intact-but-dead server units (y=12..19)
    c.rect(9, 12, 22, 15, stl[2])
    c.hline(9, 22, 12, stl[4])
    for dx in range(10, 18, 2):
        c.vline(dx, 13, 14, kur[1])  # drive bays
    c.px(20, 13, aka[5])  # dim fault LED
    c.rect(9, 16, 22, 19, kur[2])
    c.hline(9, 21, 16, kur[4])
    c.px(11, 17, mid[4])

    # Mid-rack CHARRED BURNOUT CAVITY (y=20..29): melted chassis, soot & exposed copper coils!
    c.rect(9, 20, 22, 29, kur[0])
    c.poly([(9, 21), (19, 23), (17, 27), (9, 26)], kur[1])  # sagging melted blade tray
    c.px(12, 24, cha[4])  # exposed burnt copper transformer
    c.px(13, 24, cha[5])
    c.px(16, 22, cha[3])
    # Soot streaks climbing up from burnout cavity
    c.vline(15, 17, 20, kur[0])
    c.vline(17, 16, 20, kur[1])

    # Lower patch-panel & battery UPS unit at bottom of rack (y=30..41)
    c.rect(9, 30, 22, 33, stl[1])
    for px_p in range(10, 22, 2):
        c.px(px_p, 31, kur[0])  # RJ45 jack ports
    c.rect(9, 35, 22, 41, kur[2])
    c.hline(9, 22, 35, stl[3])
    c.rect(17, 37, 21, 40, cha[2])  # rust at bottom UPS corner

    # Bent unlatched mesh side/door remnant jutting slightly on right (x=26..28, y=12..39)
    c.rect(26, 13, 28, 39, kur[1])
    c.vline(27, 14, 38, kur[3])

    # 4) Tangled Grey Ribbon Cables & Red/Blue/Amber Patch Wires Spilling Out Onto Floor!
    # Wide grey IDE/SCSI ribbon cable draping from y=25 down to floor at x=10..14, y=45
    for ry in range(25, 45):
        rx = 12 - (1 if ry > 33 else 0) + (1 if ry > 40 else 0)
        c.px(rx, ry, stl[4])
        c.px(rx + 1, ry, stl[3])
        c.px(rx + 2, ry, stl[1])
    c.rect(11, 44, 15, 45, kur[2])  # plastic ribbon connector plug on floor

    # Colored patch cords dangling & pooling on floor
    c.line(18, 31, 21, 40, blu[3])
    c.line(21, 40, 24, 44, blu[4])
    c.line(15, 31, 17, 39, red[3])
    c.line(17, 39, 19, 45, red[4])
    c.line(20, 26, 22, 35, cha[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-ofc-tbl — 64x32px (4x2, Class B)
# 부서진 회의실 테이블 — Split laminated conference table covered in ceiling plaster dust.
# ---------------------------------------------------------------------------
def make_ofc_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    con = R["concrete"]
    crm = R["cream"]
    cha = R["cha"]

    # Ground contact shadow beneath broken two-part conference table
    c.ellipse(32.0, 26.5, 29.0, 3.6, ink[0])
    c.rect(5, 24, 58, 27, ink[0])

    # Outer Left & Right Steel Slab Pedestal Legs (x=6..10 & x=53..57, y=17..27)
    for lx in (6, 53):
        c.rect(lx, 17, lx + 4, 27, stl[0])
        c.rect(lx + 1, 18, lx + 3, 26, stl[2])
        c.vline(lx + 1, 18, 26, stl[4])
        c.hline(lx - 1, lx + 5, 27, stl[1])  # floor foot bar

    # --- 1) Left Broken Half of Walnut Conference Table (x=3..30, slanting down into V-collapse at x=30!) ---
    # 10px deep 3/4 Top Plane sloping gently from y=6..16 at left to y=10..20 at center split!
    for x in range(4, 31):
        drop = max(0, (x - 14) // 4)
        yt = 6 + drop
        yb = 16 + drop
        c.px(x, yt, dwd[0])
        for y in range(yt + 1, yb):
            if y == yt + 1:
                col = flw[3]
            elif (x + y * 3) % 7 == 0:
                col = wod[2]
            else:
                col = flw[2]
            c.px(x, y, col)
        # Crisp 1px front laminate lip + 2px front apron thickness
        c.px(x, yb, flw[4])
        c.px(x, yb + 1, wod[1])
        c.px(x, yb + 2, dwd[0])
    c.vline(3, 6, 18, dwd[0])
    c.vline(4, 7, 16, flw[4])

    # --- 2) Right Broken Half of Conference Table (x=33..60, slanting up from V-split at x=33 to right x=60!) ---
    for x in range(33, 60):
        drop = max(0, (48 - x) // 4)
        yt = 6 + drop
        yb = 16 + drop
        c.px(x, yt, dwd[0])
        for y in range(yt + 1, yb):
            if y == yt + 1:
                col = flw[3]
            elif (x + y * 2) % 6 == 0:
                col = wod[2]
            else:
                col = flw[2]
            c.px(x, y, col)
        c.px(x, yb, flw[3])
        c.px(x, yb + 1, dwd[2])
        c.px(x, yb + 2, dwd[0])
    c.vline(60, 6, 18, dwd[0])

    # Jagged Splintered Wood Core at the Center V-Fracture Gap (x=29..34, y=10..25)!
    for y in range(11, 23):
        jx_l = 30 - (y % 2)
        jx_r = 33 + ((y + 1) % 2)
        c.px(jx_l, y, cha[5])  # raw pale splintered particleboard core!
        c.px(jx_l + 1, y, ink[0])
        c.px(jx_r - 1, y, ink[0])
        c.px(jx_r, y, cha[4])

    # --- 3) Heavy Ceiling Plaster Dust & Fallen Acoustic Ceiling Tile Chunks Across Tabletop! ---
    # Dusty grey-white plaster patches dusting both halves + heavy chunk that smashed the center!
    c.ellipse(16.0, 11.5, 6.5, 2.5, con[4])
    c.ellipse(15.5, 11.2, 4.2, 1.5, con[5])
    c.ellipse(47.0, 11.5, 7.0, 2.6, con[4])
    c.ellipse(46.5, 11.0, 4.5, 1.6, crm[5])

    # Large broken ceiling concrete/plaster chunk wedged right in the collapsed V-center (x=27..36, y=15..23)
    c.poly([(28, 16), (35, 15), (36, 21), (31, 24), (27, 21)], con[0])
    c.poly([(29, 16), (34, 16), (35, 20), (31, 22), (28, 20)], con[3])
    c.hline(29, 34, 16, con[5])
    c.px(31, 18, con[6])

    # Office clutter left on table: dark folder binder on left (x=8..13, y=9..13) & tipped coffee mug on right (x=52..55, y=10..13)
    c.rect(8, 9, 12, 13, R["navy"][1])
    c.hline(8, 11, 9, R["navy"][3])
    c.rect(52, 10, 54, 12, crm[6])
    c.px(54, 11, kur[1])

    # Scattered plaster dust crumbs on floor around fracture (y=25..28)
    for px_d, py_d in ((25, 26), (29, 27), (35, 27), (38, 26)):
        c.px(px_d, py_d, con[4])
        c.px(px_d + 1, py_d, con[3])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-ofc-bm — 64x32px (4x2, Class B)
# 추락한 철골 H빔 잔해 — Twisted rusted steel I-beam resting across concrete rubble.
# ---------------------------------------------------------------------------
def make_ofc_bm() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    pav = R["pavement"]
    cha = R["cha"]
    mpl = R["maple"]

    # Ground contact shadow across rubble bed & fallen steel girder
    c.ellipse(32.0, 25.5, 29.5, 4.2, ink[0])

    # --- 1) Crushed Skyscraper Concrete Rubble Mound Supporting the Girder (left & right beds) ---
    # Left concrete slab chunk (x=4..23, y=15..27) with protruding rebar
    c.poly([(5, 18), (15, 15), (23, 19), (21, 26), (6, 26)], con[0])
    c.poly([(6, 18), (15, 16), (22, 19), (20, 24), (7, 24)], con[2])
    c.hline(8, 16, 17, con[4])  # 3/4 top facets of broken concrete
    c.hline(10, 18, 18, con[3])
    # Right concrete rubble pile (x=37..58, y=16..28)
    c.poly([(38, 19), (49, 16), (58, 20), (56, 27), (39, 27)], con[0])
    c.poly([(39, 19), (49, 17), (57, 20), (55, 25), (40, 25)], pav[3])
    c.hline(43, 52, 18, con[5])
    c.line(55, 22, 60, 23, cha[3])  # rebar sticking out of right rubble

    # --- 2) Heavy Rusted Structural Steel H-Beam / I-Beam Girder (x=3..59, y=5..24) ---
    # Angled gently from upper-left (y=6) down-right (y=11) with twisted sheared end on right!
    for x in range(4, 56):
        y_off = (x - 4) // 10  # gentle 5px slope across 52px span -> crisp stepped pixel lines
        # Top Flange of H-beam (6px deep 3/4 Top Plane: y = 6+y_off .. 11+y_off)
        yt = 6 + y_off
        c.px(x, yt, kur[0])
        for dy in range(1, 6):
            # Rusted red-oxide structural steel primer (`mpl`/`cha`) mixed with raw steel sheen
            is_rust = ((x * 5 + dy * 7) % 9) < 5
            if dy == 1:
                col = cha[5] if is_rust else stl[5]
            elif dy < 5:
                col = mpl[3] if is_rust else stl[3]
            else:
                col = cha[6] if is_rust else stl[5]  # crisp 1px front lip of top flange!
            c.px(x, yt + dy, col)
        # Rivet bolt line along top flange
        if x % 5 == 2:
            c.px(x, yt + 2, stl[6])
            c.px(x, yt + 4, kur[1])

        # Recessed Vertical Center Web of I-Beam (y = 12+y_off .. 17+y_off)
        c.px(x, yt + 6, kur[0])  # deep shadow under top flange overhang
        for wy in range(yt + 7, yt + 11):
            c.px(x, wy, cha[1] if (x + wy) % 3 == 0 else stl[1])

        # Protruding Lower Flange 3/4 Ledge & Front Edge (y = 17+y_off .. 20+y_off)
        c.px(x, yt + 11, cha[4] if (x % 4 != 0) else stl[4])  # lit upper shelf of bottom flange!
        c.px(x, yt + 12, mpl[2])
        c.px(x, yt + 13, kur[0])

    # Left End Cross-Section of I-Beam (x=3..5, y=6..19): clearly shows classic 'I' / 'H' profile!
    c.hline(3, 5, 6, stl[5])
    c.hline(3, 5, 11, stl[4])
    c.vline(4, 6, 19, stl[4])  # vertical web end
    c.vline(3, 7, 18, kur[0])
    c.hline(3, 5, 17, stl[5])
    c.hline(3, 5, 18, cha[3])

    # Twisted / Torn Sheared Right End & Bolted Steel Gusset Splice Plate (x=51..60, y=11..24)
    c.rect(48, 15, 53, 21, stl[2])  # bolted splice plate on web
    for bx in (49, 52):
        for by in (16, 19):
            c.px(bx, by, stl[5])
    # Bent & curled torn steel flanges at x=55..60
    c.poly([(55, 11), (60, 9), (59, 14), (55, 16)], cha[4])
    c.line(55, 11, 60, 9, stl[6])  # bright sheared steel tear edge
    c.poly([(55, 19), (60, 22), (58, 24), (54, 22)], mpl[3])

    # Extra chunks of broken concrete resting in foreground (y=24..28)
    c.rect(25, 24, 29, 27, con[1])
    c.hline(25, 28, 24, con[4])
    c.rect(31, 25, 34, 27, pav[2])
    c.px(32, 25, con[5])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-ofc-cop — 48x32px (3x2, Class B)
# 고장난 대형 복사기 — Dust-coated office photocopier with popped-open paper tray.
# ---------------------------------------------------------------------------
def make_ofc_cop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow under copier & spilled paper sheets
    c.ellipse(24.0, 27.2, 20.5, 3.0, ink[0])
    c.rect(6, 25, 42, 28, ink[0])

    # --- Main Office Photocopier Cabinet (x=7..36, y=4..27) ---
    # Caster wheels peeking under bottom corners
    c.rect(8, 26, 10, 28, kur[1])
    c.rect(33, 26, 35, 28, kur[1])

    c.rect(7, 4, 36, 26, kur[0])

    # 1) Class B Automatic Document Feeder (ADF) & Scanner Platen Lid — 8px deep 3/4 Top Plane (y=4..11)
    # Slightly propped ajar on right, exposing a glowing-tinted green glass scanner strip at y=11!
    c.rect(8, 4, 35, 10, crm[3])
    c.hline(8, 34, 4, crm[5])  # top-back highlight
    c.vline(8, 4, 10, crm[5])
    # Raised ADF paper feeder tray chute on left half of top lid (x=9..23, y=3..8)
    c.rect(9, 3, 23, 8, kin[1])
    c.rect(10, 4, 22, 7, crm[4])
    c.hline(10, 21, 4, crm[6])
    c.rect(18, 5, 23, 7, kin[2])  # ADF feed slope
    # Heavy plaster dust patch settled on top right of scanner lid
    c.rect(26, 6, 33, 9, yel[3])
    # Exposed Cracked Greenish Scanner Platen Glass Seam under ajar lid (y=10..11, x=14..34)
    c.hline(14, 34, 10, kur[0])
    c.hline(16, 34, 11, gls[4])
    c.hline(22, 31, 11, tel[4])

    # Control Console Ledge along front-top of copier (x=8..35, y=12..14)
    c.rect(8, 12, 35, 13, kin[3])
    c.rect(24, 12, 33, 13, kur[2])  # dark angled LCD/keypad control strip
    c.px(26, 12, gls[3])  # dead mini LCD
    c.px(27, 12, gls[4])
    c.px(30, 12, tel[3])  # green start key
    c.px(32, 12, red[3])  # red stop key
    c.hline(8, 35, 14, kur[0])  # crisp top-to-front crease

    # 2) Front Vertical Body: Toner Door + Paper Cassette Drawers (y=15..25, x=8..35)
    c.rect(8, 15, 35, 25, kin[2])
    c.vline(8, 15, 25, crm[4])
    c.vline(35, 15, 25, kin[0])

    # Upper front toner/drum service cover (x=10..25, y=15..20) — cracked ajar with black toner smudge!
    c.frame(10, 15, 25, 20, kur[1])
    c.rect(11, 16, 24, 19, crm[2])
    c.rect(15, 17, 19, 18, kin[0])  # recessed grip pocket
    c.vline(25, 16, 21, kur[0])  # black toner powder spill streak
    c.px(24, 20, kur[1])

    # Right front vertical cabinet panel (x=27..34, y=15..24) with vents & dust
    c.rect(27, 15, 34, 24, yel[2])
    for vy in (17, 19, 21):
        c.hline(29, 33, vy, kur[2])

    # Lower Paper Tray 1: POPPED OPEN Forward/Left (x=9..25, y=21..27) + Side Bypass Tray Open on Right!
    c.rect(9, 21, 25, 27, kur[0])
    c.rect(10, 21, 24, 23, wht[5])  # stack of white A4 copy paper visible inside popped drawer!
    c.hline(10, 24, 24, crm[5])  # popped drawer front lip
    c.rect(10, 25, 24, 26, kin[2])
    c.hline(15, 19, 25, kur[2])  # tray handle

    # Right Side Bypass Feeder Tray Popped Open with Jammed Paper Sheet! (x=36..43, y=13..22)
    c.poly([(36, 16), (43, 13), (43, 16), (36, 20)], kin[0])
    c.line(36, 16, 43, 13, crm[4])
    # Jammed white copy sheet sticking crookedly out of side rollers
    c.poly([(36, 14), (41, 11), (42, 14), (37, 16)], wht[5])

    # Loose spilled copy paper sheets on floor in front & right (y=26..30)
    c.poly([(13, 28), (19, 27), (20, 29), (14, 30)], wht[5])
    c.poly([(36, 26), (42, 25), (43, 28), (37, 29)], crm[5])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-ofc-saf — 32x32px (2x2, Class C)
# 강제 개방된 철제 금고 — Heavy steel office safe with torch-cut door hanging open.
# ---------------------------------------------------------------------------
def make_ofc_saf() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    crm = R["cream"]
    yel = R["yellow"]

    # Ground contact shadow under heavy safe & swung-open vault door
    c.ellipse(16.5, 26.2, 13.5, 3.5, ink[0])
    c.rect(4, 25, 29, 27, ink[0])

    # --- 1) Main Heavy Cast-Steel Safe Box (x=4..22, y=5..26) ---
    c.rect(4, 5, 22, 26, kur[0])
    # Short heavy cast-iron corner feet
    c.rect(5, 25, 7, 27, ibu[1])
    c.rect(19, 25, 21, 27, ibu[1])

    # 6px deep 3/4 Top Armor Plate (y=5..10, x=5..21)
    c.rect(5, 6, 21, 10, ibu[4])
    c.hline(5, 20, 6, ibu[6])  # top-left bevel catchlight
    c.vline(5, 6, 10, ibu[5])
    # Rivets & rust spot on safe top
    for rx in (6, 20):
        c.px(rx, 7, stl[6])
        c.px(rx, 9, stl[6])
    c.rect(14, 7, 18, 9, cha[3])
    c.hline(5, 21, 10, ibu[6])  # crisp 1px front lip
    c.hline(5, 21, 11, kur[0])

    # Thick Armored Front Frame Surround & Dark Looted Interior Cavity (x=5..21, y=12..25)
    c.rect(5, 12, 21, 25, ibu[2])
    c.vline(5, 12, 25, ibu[4])
    # Thick double-stepped vault jamb (x=7..19, y=13..23)
    c.rect(7, 13, 19, 23, kur[0])
    c.hline(7, 19, 18, stl[2])  # internal steel shelf divider
    # Remaining loot/clutter inside safe: small lockbox on upper shelf + spilled documents below
    c.rect(9, 15, 13, 17, cha[3])
    c.hline(9, 12, 15, cha[5])
    c.rect(10, 20, 16, 22, yel[4])
    c.hline(8, 19, 23, stl[3])  # bottom steel sill

    # --- 2) Heavy Torch-Cut Safe Door Hanging Swung Open on Right Hinges! (x=20..29, y=9..27) ---
    # Heavy barrel hinges on right post (x=20..22, y=13 & y=22)
    c.rect(20, 13, 22, 15, stl[4])
    c.rect(20, 21, 22, 23, stl[4])

    # Angled open steel vault door slab jutting forward-right (x=21..29, y=10..27)
    c.poly([(21, 11), (29, 9), (29, 25), (21, 27)], kur[0])
    c.poly([(22, 12), (28, 10), (28, 24), (22, 26)], ibu[3])
    c.line(21, 11, 28, 9, ibu[6])  # thick top edge of open safe door!
    # Three heavy chrome locking bolts protruding from left edge of open door!
    for by in (14, 18, 22):
        c.hline(19, 21, by, stl[5])
        c.px(19, by + 1, stl[2])

    # Jagged Scorched Oxy-Torch Slag Cut Scar & Melted Combination Dial on Door Face!
    # Scorched black & molten-rust slag ring around torch-cut hole (x=23..27, y=15..21)
    c.rect(23, 15, 27, 21, kur[0])
    c.frame(23, 15, 27, 21, cha[2])
    c.px(24, 15, aka[5])  # cooled orange slag bead
    c.px(26, 20, cha[5])
    c.px(23, 18, aka[4])
    # Crooked brass dial & bent T-handle beside cut
    c.rect(25, 13, 27, 14, cha[6])

    # Spilled yellowed bond certificate / cash paper on floor in front of safe (y=25..29)
    c.poly([(9, 26), (15, 25), (16, 28), (10, 29)], crm[5])
    c.hline(11, 14, 27, R["midori"][4])  # faded green banknote tint

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-ofc-gls — 48x32px (3x2, Class D, decal=true)
# 깨진 유리 파편 바닥 — Flat shattered window glass and office paper debris decal.
# ---------------------------------------------------------------------------
def make_ofc_gls() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gls = R["glass"]
    til = R["tile"]
    con = R["concrete"]
    pav = R["pavement"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]

    # Subtle dusty plaster/grit patches anchoring the shattered window glass field (no rectangle border)
    grit_patches = [
        (15.0, 16.0, 10.5, 5.5),
        (28.0, 15.0, 12.0, 6.0),
        (22.0, 20.5, 11.0, 4.5),
    ]
    for cx, cy, rx, ry in grit_patches:
        c.ellipse(cx, cy, rx, ry, pav[2])
    # Trim edges with organic cutouts & calm concrete dust variation
    for y in range(7, 26):
        for x in range(4, 44):
            if c.buf[y, x, 3] == 255:
                h = ((x // 2) * 13 + (y // 2) * 29) % 5
                c.px(x, y, pav[3] if h in (0, 1) else (con[2] if h == 2 else pav[2]))

    # Angular Shattered Skyscraper Curtain-Wall Glass Shards (tinted blue-teal tempered glass)
    shards = [
        ([(7, 14), (14, 11), (12, 17)], gls[3], (8, 14, 13, 12)),
        ([(16, 9), (23, 11), (19, 15), (15, 13)], gls[4], (16, 10, 22, 11)),
        ([(26, 10), (34, 8), (31, 14)], gls[3], (27, 10, 33, 9)),
        ([(33, 15), (41, 13), (38, 19), (32, 18)], gls[4], (34, 15, 40, 14)),
        ([(11, 20), (18, 19), (16, 24)], gls[3], (12, 20, 17, 19)),
        ([(21, 17), (27, 16), (25, 22), (20, 21)], til[4], (22, 17, 26, 17)),
        ([(29, 21), (36, 20), (33, 25)], gls[3], (30, 21, 35, 20)),
    ]
    for pts, fill_col, (lx0, ly0, lx1, ly1) in shards:
        # 1px dark glass underside shadow edge
        c.poly([(px_i, py_i + 1) for px_i, py_i in pts], pav[1])
        c.poly(pts, fill_col)
        c.line(lx0, ly0, lx1, ly1, gls[5])

    # Tiny sparkling glass splinters scattered around outer perimeter
    for sx, sy, scol in (
        (5, 17, gls[4]), (9, 9, gls[5]), (19, 7, gls[4]), (38, 10, gls[5]),
        (42, 17, gls[4]), (39, 23, gls[5]), (23, 25, gls[4]), (8, 23, gls[5]),
    ):
        c.px(sx, sy, scol)
        c.px(sx + 1, sy, til[3])

    # Three Scattered Torn Office Paper Sheets & Folder Remnant
    # Sheet 1 (upper-left skewed memo, x=11..17, y=13..17)
    c.poly([(11, 14), (16, 13), (17, 16), (12, 17)], crm[4])
    c.hline(13, 15, 15, kin[1])
    # Sheet 2 (lower-center yellowing spreadsheet page, x=23..30, y=18..23)
    c.poly([(23, 19), (29, 18), (30, 22), (24, 23)], yel[4])
    c.hline(25, 28, 20, yel[2])
    c.hline(25, 27, 21, yel[2])
    # Sheet 3 (right torn white report corner, x=35..40, y=16..20)
    c.poly([(35, 17), (39, 16), (40, 19), (36, 20)], kin[4])
    c.hline(36, 38, 18, kin[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-ofc-dsk", 3, 2, "Class B", make_ofc_dsk),
    ("wl-w02-ofc-fil", 2, 3, "Class A", make_ofc_fil),
    ("wl-w02-ofc-wtr", 2, 3, "Class A", make_ofc_wtr),
    ("wl-w02-ofc-cub", 4, 3, "Class A", make_ofc_cub),
    ("wl-w02-ofc-srv", 2, 3, "Class A", make_ofc_srv),
    ("wl-w02-ofc-tbl", 4, 2, "Class B", make_ofc_tbl),
    ("wl-w02-ofc-bm", 4, 2, "Class B", make_ofc_bm),
    ("wl-w02-ofc-cop", 3, 2, "Class B", make_ofc_cop),
    ("wl-w02-ofc-saf", 2, 2, "Class C", make_ofc_saf),
    ("wl-w02-ofc-gls", 3, 2, "Class D (decal)", make_ofc_gls),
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
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b01 Collapsed Skyscraper & Ruined Office (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(66, 76, 87, 255),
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

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 174, 184, 255))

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
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
