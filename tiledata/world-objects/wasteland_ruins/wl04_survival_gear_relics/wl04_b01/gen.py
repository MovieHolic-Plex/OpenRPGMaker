#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl04_b01.

World: wasteland_ruins / Wave: wl04_survival_gear_relics / Batch: wl04_b01
Title: 생존 제작대·무기·방어구 공방 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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
# 1. wl-w04-crf-wpn — 64x32px (4x2, Class B)
# 무기 개조 제작대 — Heavy wooden-and-steel gunsmith bench with pegboard, vise, and scope.
# ---------------------------------------------------------------------------
def make_crf_wpn() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    kur = R["kuro"]
    gls = R["glass"]
    mid = R["midori"]
    red = R["red"]

    # Ground contact shadow
    c.rect(3, 29, 60, 30, ink[1])
    c.hline(4, 59, 30, ink[0])

    # Under-bench lower storage shelf (y=25..28)
    c.rect(6, 25, 57, 28, dwd[1])
    c.hline(7, 56, 25, wod[3])
    c.hline(7, 56, 26, wod[2])
    # Red gun-oil tin & rag on lower shelf
    c.rect(45, 22, 49, 26, red[1])
    c.rect(46, 23, 48, 25, red[3])
    c.px(46, 22, stl[5])
    c.rect(14, 23, 22, 26, mid[1])
    c.rect(15, 24, 21, 25, mid[3])

    # Welded steel bench legs (left, center-right, right)
    for lx in (4, 35, 56):
        c.rect(lx, 19, lx + 3, 30, stl[0])
        c.vline(lx + 1, 20, 29, stl[3])
        c.vline(lx + 2, 20, 29, stl[2])
        c.px(lx + 1, 29, cha[3])

    # Front steel apron & gunsmith drawer bank (y=19..24)
    c.rect(8, 19, 34, 25, stl[0])
    c.rect(9, 20, 20, 24, stl[2])
    c.hline(9, 20, 20, stl[3])
    c.hline(13, 16, 22, stl[5])
    c.rect(22, 20, 33, 24, stl[2])
    c.hline(22, 33, 20, stl[3])
    c.hline(26, 29, 22, stl[5])
    c.rect(39, 19, 55, 22, stl[1])
    c.hline(39, 55, 20, stl[2])

    # Rear low pegboard riser (x=4..59, y=1..10)
    c.rect(4, 1, 59, 10, stl[0])
    c.hline(5, 58, 1, stl[4])
    c.rect(6, 2, 57, 9, wod[2])
    for py in (3, 5, 7):
        for px_i in range(8, 56, 3):
            c.px(px_i, py, dwd[0])
    # Hanging wrench, calipers & barrel rod on pegboard
    c.vline(11, 3, 8, stl[5])
    c.px(10, 3, stl[5])
    c.px(12, 3, stl[4])
    c.vline(16, 3, 7, stl[4])
    c.px(16, 7, red[3])
    c.hline(23, 36, 4, kur[2])
    c.hline(23, 34, 5, stl[4])
    c.rect(43, 3, 47, 7, cha[4])
    c.rect(44, 4, 46, 6, cha[6])
    c.vline(52, 3, 8, stl[5])

    # Thick 3/4 plank workbench top plane (x=2..61, y=9..19)
    c.rect(2, 9, 61, 19, dwd[0])
    c.rect(3, 10, 60, 17, wod[4])
    c.hline(3, 60, 10, ced[5])
    c.hline(3, 60, 13, wod[2])  # plank joint
    c.hline(3, 60, 14, ced[4])
    c.hline(3, 60, 18, wod[2])  # front bevel thickness
    # Oil smudge & wood grain highlights
    c.rect(22, 11, 29, 15, wod[3])
    c.hline(7, 15, 11, ced[5])
    c.hline(38, 50, 15, ced[4])

    # Heavy cast-iron gunsmith vise clamped front-left (x=6..15, y=11..21)
    c.rect(6, 12, 14, 18, stl[0])
    c.rect(7, 13, 13, 16, stl[3])
    c.hline(7, 13, 13, stl[5])
    c.rect(8, 17, 12, 21, stl[1])
    c.vline(10, 18, 22, stl[4])
    c.hline(8, 12, 22, stl[5])  # vise T-bar handle

    # Disassembled rifle receiver + barrel clamped in vise (x=10..33, y=11..15)
    c.hline(11, 32, 12, kur[1])
    c.hline(11, 28, 13, stl[4])
    c.hline(26, 33, 13, kur[2])
    # Wooden rifle stock on left of receiver
    c.rect(14, 13, 19, 15, cha[3])
    c.hline(14, 18, 13, cha[5])

    # Precision optical rifle scope + brass cartridges in center-right (x=33..45, y=11..16)
    c.rect(34, 13, 43, 16, kur[0])
    c.hline(35, 42, 14, kur[3])
    c.px(35, 14, gls[5])  # front lens glint
    c.px(42, 14, gls[4])
    c.px(38, 13, stl[5])  # turret dial
    # Scattered brass rounds
    for bx, by in ((29, 16), (31, 16), (45, 15), (46, 16)):
        c.px(bx, by, cha[7])
        c.px(bx + 1, by, cha[5])

    # Olive metal ammo/parts box on right end of bench (x=49..58, y=8..16)
    c.rect(49, 8, 58, 16, mid[0])
    c.rect(50, 9, 57, 11, mid[4])
    c.hline(50, 57, 9, mid[5])
    c.rect(50, 12, 57, 15, mid[2])
    c.hline(52, 55, 10, stl[4])  # carry handle
    c.px(53, 13, cha[6])  # stencil mark

    return c


# ---------------------------------------------------------------------------
# 2. wl-w04-crf-arm — 64x32px (4x2, Class B)
# 방어구 용접 작업대 — Steel armor-crafting table with riveted plates, torch, and helmet.
# ---------------------------------------------------------------------------
def make_crf_arm() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    aka = R["aka"]

    # Ground contact shadow
    c.rect(3, 29, 61, 30, ink[1])
    c.hline(4, 60, 30, ink[0])

    # Heavy I-beam steel legs & cross-brace
    for lx in (5, 50):
        c.rect(lx, 18, lx + 4, 30, stl[0])
        c.vline(lx + 1, 19, 29, stl[3])
        c.vline(lx + 2, 19, 29, stl[2])
        c.vline(lx + 3, 19, 29, cha[3])
    c.rect(9, 25, 50, 27, stl[0])
    c.hline(10, 49, 26, stl[2])

    # Red oxy-acetylene gas cylinder strapped on right side (x=54..61, y=10..29)
    c.rect(54, 12, 60, 29, red[0])
    c.rect(55, 13, 59, 28, red[2])
    c.vline(56, 13, 28, red[4])
    c.vline(55, 14, 27, red[3])
    c.rect(56, 9, 58, 12, cha[5])  # brass regulator valve
    c.px(56, 9, cha[7])
    c.px(59, 10, stl[5])  # pressure gauge
    c.hline(54, 60, 20, stl[3])  # mounting strap

    # Steel table front apron with hazard chevrons (x=4..54, y=18..22)
    c.rect(4, 18, 54, 22, stl[0])
    c.rect(5, 19, 53, 21, stl[2])
    for hx in range(8, 26, 4):
        c.px(hx, 19, cha[6])
        c.px(hx + 1, 19, cha[6])
        c.px(hx + 1, 20, cha[6])
        c.px(hx + 2, 20, cha[6])
        c.px(hx + 2, 19, kur[1])
        c.px(hx + 3, 20, kur[1])
    # Hanging C-clamp on front rail
    c.rect(35, 20, 38, 25, cha[4])
    c.px(36, 22, stl[1])
    c.px(36, 23, stl[1])

    # 3/4 Diamond-plate steel tabletop (x=3..54, y=7..18)
    c.rect(3, 7, 54, 18, stl[0])
    c.rect(4, 8, 53, 17, ibu[3])
    c.hline(4, 53, 8, stl[5])
    c.vline(4, 8, 17, stl[4])
    # Diamond-plate pixel stipple & welding burn scorch
    for ty in range(10, 17, 2):
        for tx in range(7, 51, 4):
            c.px(tx + (ty % 4), ty, stl[4])
    c.ellipse(26, 13, 5.5, 2.5, kur[2])
    c.ellipse(26, 13, 3.0, 1.5, cha[2])

    # Riveted scrap shoulder/chest armor plate on left (x=7..23, y=8..16)
    c.rect(7, 9, 22, 15, stl[0])
    c.rect(8, 10, 21, 14, stl[4])
    c.hline(9, 20, 9, stl[5])
    c.hline(10, 19, 8, stl[6])
    # Rivets & leather buckle straps
    for rx in (9, 13, 17, 20):
        c.px(rx, 11, cha[6])
        c.px(rx, 14, cha[4])
    c.vline(11, 9, 15, cha[2])
    c.vline(18, 9, 15, cha[2])
    c.px(11, 12, stl[6])

    # Salvaged riveted combat/welding helmet in center (x=28..38, y=5..15)
    c.ellipse(33, 10, 5.2, 4.8, stl[0])
    c.ellipse(33, 10, 4.2, 3.8, ibu[4])
    c.ellipse(32, 8, 2.5, 1.8, stl[6])
    # Dark welding visor slit
    c.rect(30, 11, 36, 13, kur[0])
    c.hline(31, 35, 12, gls[3])
    c.px(32, 12, gls[5])
    c.px(30, 10, cha[5])
    c.px(36, 10, cha[5])

    # Oxy-acetylene welding torch + dual hoses to gas tank (x=41..56)
    c.line(48, 14, 55, 11, red[3])
    c.line(49, 15, 56, 12, tel[3])
    c.rect(43, 12, 48, 14, cha[5])
    c.hline(40, 43, 12, stl[5])
    # Tiny bright pilot flame tip
    c.px(39, 12, gls[6])
    c.px(38, 12, aka[7])
    c.px(39, 11, gls[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w04-crf-chm — 48x32px (3x2, Class B)
# 화학·약품 조합 실험대 — Salvaged table holding glass flasks, burner, tubing, and pill jars.
# ---------------------------------------------------------------------------
def make_crf_chm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    cnc = R["concrete"]
    cwh = R["coolwhite"]
    wht = R["white"]
    wod = R["wood"]
    dwd = R["darkwood"]
    gls = R["glass"]
    fol = R["foliage"]
    grn = R["green"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    cha = R["cha"]

    # Ground contact shadow
    c.rect(3, 29, 44, 30, ink[1])
    c.hline(4, 43, 30, ink[0])

    # Lower wooden shelf with glass reagent carboys (y=24..28)
    c.rect(6, 25, 41, 28, dwd[1])
    c.hline(7, 40, 26, wod[3])
    # Jugs underneath
    c.rect(11, 21, 15, 26, gls[1])
    c.rect(12, 22, 14, 25, gls[3])
    c.px(12, 22, gls[5])
    c.rect(32, 22, 37, 26, cha[2])
    c.rect(33, 23, 36, 25, aka[4])

    # Salvaged wood/steel legs & front medical drawer (y=18..30)
    for lx in (4, 41):
        c.rect(lx, 18, lx + 2, 30, dwd[0])
        c.vline(lx + 1, 19, 29, wod[3])
    c.rect(7, 18, 40, 22, dwd[0])
    c.rect(8, 19, 23, 21, wod[2])
    c.rect(25, 19, 39, 21, cwh[3])
    # Red medical cross on right drawer
    c.hline(31, 33, 20, red[3])
    c.vline(32, 19, 21, red[3])

    # 3/4 Salvaged ceramic/stainless lab tabletop (x=2..45, y=9..18)
    c.rect(2, 9, 45, 18, stl[0])
    c.rect(3, 10, 44, 16, cwh[3])
    c.hline(3, 44, 10, wht[5])
    c.hline(3, 44, 17, cnc[2])
    # Chemical spill stains on tile top
    c.ellipse(19, 14, 3.0, 1.3, fol[4])
    c.px(29, 15, cha[4])

    # Ring stand & spirit burner on left (x=6..15, y=2..15)
    c.rect(6, 13, 12, 15, stl[1])
    c.vline(7, 2, 14, stl[2])
    c.hline(7, 13, 7, stl[3])
    # Spirit burner & blue-orange flame
    c.rect(10, 12, 13, 14, cha[5])
    c.px(11, 11, aka[6])
    c.px(12, 11, gls[5])
    c.px(11, 10, aka[7])

    # Round boiling flask with glowing green reagent (x=9..15, y=3..10)
    c.ellipse(12, 7, 3.2, 2.8, gls[1])
    c.ellipse(12, 7.5, 2.3, 1.8, fol[4])
    c.hline(11, 13, 7, fol[6])
    c.px(10, 6, gls[6])
    c.rect(11, 3, 13, 5, gls[3])

    # Condenser glass tubing arcing into amber Erlenmeyer flask (x=13..26)
    c.hline(13, 20, 3, gls[5])
    c.line(20, 3, 23, 8, gls[4])
    c.vline(23, 8, 10, gls[5])
    # Erlenmeyer conical flask with warm amber tonic (x=20..26, y=9..15)
    c.vline(22, 9, 11, gls[2])
    c.vline(24, 9, 11, gls[2])
    c.px(23, 10, gls[5])
    c.line(22, 11, 20, 15, gls[1])
    c.line(24, 11, 26, 15, gls[1])
    c.hline(20, 26, 15, gls[1])
    c.hline(21, 25, 14, aka[5])
    c.hline(22, 24, 13, aka[6])
    c.px(22, 12, gls[6])

    # Wooden test-tube rack (x=28..36, y=7..14)
    c.rect(28, 10, 36, 14, wod[1])
    c.hline(29, 35, 11, cha[5])
    for tx, tcol in ((30, red[4]), (32, blu[4]), (34, grn[4])):
        c.vline(tx, 7, 13, tcol)
        c.px(tx, 7, gls[6])

    # Amber pill jars with white screw caps on right (x=38..43, y=9..15)
    c.rect(38, 10, 40, 15, cha[2])
    c.rect(38, 11, 40, 14, aka[5])
    c.hline(38, 40, 9, wht[5])
    c.rect(41, 11, 43, 15, cha[2])
    c.px(42, 13, aka[6])
    c.hline(41, 43, 11, wht[5])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w04-crf-amm — 48x32px (3x2, Class B)
# 탄약 재장전 프레스대 — Compact bench mounted with red brass-casing reloading press and tins.
# ---------------------------------------------------------------------------
def make_crf_amm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    red = R["red"]
    cha = R["cha"]
    kur = R["kuro"]
    gls = R["glass"]
    mid = R["midori"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 44, 30, ink[1])
    c.hline(4, 43, 30, ink[0])

    # Heavy timber reloading bench legs & spent-brass crate underneath
    for lx in (4, 40):
        c.rect(lx, 18, lx + 3, 30, dwd[0])
        c.vline(lx + 1, 19, 29, wod[4])
        c.vline(lx + 2, 19, 29, wod[2])
    c.rect(8, 25, 39, 27, dwd[1])
    c.hline(8, 39, 25, wod[3])
    # Wooden box overflowing with gleaming brass casings below (x=22..35, y=21..27)
    c.rect(22, 22, 35, 27, dwd[0])
    c.rect(23, 23, 34, 26, wod[3])
    for bx in range(24, 34, 2):
        c.px(bx, 22, cha[7])
        c.px(bx + 1, 22, cha[5])

    # Front timber apron (x=4..43, y=18..21)
    c.rect(4, 18, 43, 21, dwd[0])
    c.rect(5, 19, 42, 20, wod[3])

    # Thick 3/4 butcher-block top plane (x=2..45, y=10..18)
    c.rect(2, 10, 45, 18, dwd[0])
    c.rect(3, 11, 44, 16, flw[4])
    c.hline(3, 44, 11, flw[5])
    c.hline(3, 44, 14, flw[3])
    c.hline(3, 44, 17, wod[2])

    # Brass cartridge loading block on left (x=5..12, y=12..16)
    c.rect(5, 12, 12, 16, dwd[1])
    for by in (12, 14):
        for bx in (6, 8, 10, 11):
            c.px(bx, by, cha[7])
            c.px(bx, by + 1, cha[5])

    # Iconic Red Cast-Iron O-Frame Reloading Press bolted front-center (x=14..22, y=1..22)
    # Powder hopper cylinder on very top (y=1..6)
    c.rect(16, 1, 20, 6, gls[1])
    c.rect(17, 2, 19, 3, gls[5])
    c.rect(17, 4, 19, 5, asp[1])  # dark smokeless powder fill
    c.hline(16, 20, 1, red[3])
    # Red O-frame body & lower mounting bracket
    c.rect(14, 6, 21, 16, red[0])
    c.rect(15, 7, 20, 15, red[3])
    c.vline(15, 7, 15, red[4])
    c.rect(17, 9, 19, 13, flw[3])  # O-frame window showing steel ram
    c.vline(18, 7, 15, stl[5])     # steel reloading ram + brass shell
    c.px(18, 11, cha[7])
    c.rect(15, 16, 20, 21, red[1])
    c.vline(16, 16, 20, red[3])
    # Angled press pull-lever handle with black ball grip (x=20..26, y=13..20)
    c.line(20, 16, 25, 12, stl[5])
    c.line(20, 17, 25, 13, stl[2])
    c.rect(24, 10, 26, 12, kur[1])
    c.px(24, 10, kur[4])

    # Powder scale in center-right (x=27..33, y=11..15)
    c.rect(27, 12, 33, 15, tel[0])
    c.rect(28, 13, 32, 14, tel[3])
    c.hline(27, 33, 11, cha[6])
    c.px(33, 11, cha[7])  # brass pan

    # Red & olive smokeless powder tins on right (x=35..43, y=7..16)
    c.rect(35, 8, 39, 15, red[0])
    c.rect(36, 9, 38, 14, red[3])
    c.px(37, 11, cha[7])
    c.px(37, 7, stl[5])
    c.rect(39, 10, 43, 16, mid[0])
    c.rect(40, 11, 42, 15, mid[3])
    c.hline(40, 42, 10, mid[5])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w04-crf-lth — 48x32px (3x2, Class B)
# 가죽·천 재봉 작업대 — Manual sewing station with leather hides, spools, and awl tools.
# ---------------------------------------------------------------------------
def make_crf_lth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    kin = R["kinari"]
    red = R["red"]
    blu = R["blue"]
    mid = R["midori"]
    strw = R["straw"]

    # Ground contact shadow
    c.rect(3, 29, 44, 30, ink[1])
    c.hline(4, 43, 30, ink[0])

    # Wooden legs + cast-iron treadle wheel & foot pedal underneath (y=18..30)
    for lx in (4, 41):
        c.rect(lx, 18, lx + 2, 30, dwd[0])
        c.vline(lx + 1, 19, 29, wod[3])
    # Cast-iron treadle flywheel & pedal grate (x=9..23, y=20..28)
    c.ellipse(13, 23, 3.2, 3.2, kur[1])
    c.ellipse(13, 23, 1.8, 1.8, ink[1])
    c.px(13, 23, cha[5])
    c.rect(11, 27, 21, 28, kur[2])
    c.hline(12, 20, 27, kur[4])
    # Rolled canvas & fabric bolts on right lower rack (x=26..40, y=23..28)
    c.hline(25, 41, 26, wod[2])
    c.rect(27, 23, 34, 25, strw[3])
    c.hline(27, 34, 23, strw[4])
    c.rect(33, 24, 39, 26, mid[3])
    c.hline(33, 39, 24, mid[4])

    # Front wooden table apron (x=4..43, y=18..20)
    c.rect(4, 18, 43, 20, dwd[0])
    c.hline(5, 42, 19, wod[3])

    # 3/4 Cedar/oak tailor tabletop (x=2..45, y=9..18)
    c.rect(2, 9, 45, 18, dwd[0])
    c.rect(3, 10, 44, 16, ced[4])
    c.hline(3, 44, 10, ced[5])
    c.hline(3, 44, 13, ced[3])
    c.hline(3, 44, 17, wod[2])

    # Vintage cast-iron hand-crank sewing machine on left (x=7..20, y=3..15)
    c.rect(7, 13, 19, 15, kur[0])
    c.hline(8, 18, 14, kur[2])
    # Vertical pillar, overarm, and needle head
    c.rect(16, 4, 19, 13, kur[0])
    c.vline(17, 5, 12, kur[3])
    c.rect(8, 4, 18, 7, kur[0])
    c.hline(9, 17, 5, kur[3])
    c.px(13, 5, cha[6])  # gold filigree accent
    c.px(15, 5, cha[6])
    c.rect(8, 7, 10, 10, kur[1])
    c.vline(9, 10, 13, stl[5])  # needle + presser foot
    # Spoked hand-crank wheel on right of machine (x=20..22, y=5..10)
    c.vline(20, 5, 10, stl[4])
    c.vline(21, 6, 9, kur[1])
    c.px(22, 8, cha[5])

    # Draped tan wasteland beast leather hide overlapping front edge (x=21..38, y=10..22)
    c.rect(22, 11, 36, 17, cha[2])
    c.rect(23, 11, 35, 16, cha[4])
    c.rect(24, 11, 33, 14, cha[5])
    c.rect(25, 17, 34, 21, cha[2])
    c.rect(26, 17, 33, 20, cha[3])
    # White whip-stitch line & patch on leather
    for sx in range(25, 32, 2):
        c.px(sx, 13, kin[4])
    c.rect(29, 14, 32, 16, aka[4])

    # Thread spools & stitching awl/shears on right (x=37..43, y=7..16)
    for sx, scol in ((38, red[3]), (41, blu[4])):
        c.rect(sx, 7, sx + 1, 11, scol)
        c.hline(sx, sx + 1, 7, ced[5])
        c.hline(sx, sx + 1, 11, ced[4])
    c.px(40, 9, kin[4])
    c.px(40, 10, kin[3])
    # Shears & wooden-handle awl
    c.line(37, 15, 41, 13, stl[5])
    c.px(42, 13, cha[5])
    c.px(43, 13, cha[4])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w04-crf-sml — 32x48px (2x3, Class A)
# 고철 소형 용해로 — Brick-and-drum scrap smelter glowing with molten metal crucible.
# ---------------------------------------------------------------------------
def make_crf_sml() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    brk = R["brick"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(16, 44, 13.5, 2.8, ink[1])
    c.ellipse(16, 44.5, 11.5, 2.0, ink[0])

    # Rear-right vertical exhaust chimney pipe (x=22..26, y=2..16)
    c.rect(22, 3, 26, 16, kur[0])
    c.vline(23, 4, 15, ibu[3])
    c.vline(24, 4, 15, ibu[2])
    c.vline(25, 4, 15, kur[1])
    c.hline(21, 27, 3, ibu[4])  # chimney cap lip
    c.px(23, 8, cha[3])

    # Left side blower duct & hand-crank fan housing (x=1..7, y=27..39)
    c.ellipse(4, 31, 3.2, 3.5, stl[0])
    c.ellipse(4, 31, 2.2, 2.5, stl[3])
    c.px(4, 31, cha[5])
    c.rect(4, 34, 8, 38, stl[0])
    c.hline(5, 8, 35, stl[4])
    c.hline(5, 8, 36, stl[2])

    # Main cylindrical brick-and-drum furnace body (x=6..25, y=15..43)
    c.rect(6, 17, 25, 42, brk[0])
    c.ellipse(15.5, 41, 9.8, 3.2, brk[0])
    c.ellipse(15.5, 40.5, 8.8, 2.5, brk[2])

    # Refractory brick courses + rusted drum casing bands
    for by in range(19, 41):
        for bx in range(7, 25):
            shade = brk[3] if bx < 13 else (brk[2] if bx < 20 else brk[1])
            if (by - 19) % 4 == 0 or (bx + ((by // 4) * 3)) % 6 == 0:
                shade = brk[0] if bx > 18 else brk[1]
            c.px(bx, by, shade)

    # Heavy riveted iron drum bands wrapping top, middle, and base
    for band_y in (21, 29, 40):
        c.hline(6, 25, band_y, kur[0])
        c.hline(7, 24, band_y + 1, stl[2])
        c.hline(8, 15, band_y + 1, stl[4])
        c.px(9, band_y + 1, cha[4])
        c.px(21, band_y + 1, cha[3])

    # Glowing arched firebox stoking door at lower front (x=10..20, y=31..39)
    c.rect(10, 32, 20, 39, kur[0])
    c.hline(11, 19, 31, kur[0])
    c.rect(11, 33, 19, 38, red[3])
    c.rect(12, 34, 18, 37, red[5])
    c.hline(13, 17, 35, aka[7])
    c.px(15, 36, yel[5])
    # Iron grate bars across glowing embers
    for gx in (13, 15, 17):
        c.vline(gx, 33, 38, kur[0])

    # Distinct 3/4 Top Refractory Collar + Molten Metal Crucible (y=10..20)
    c.ellipse(15.5, 15.5, 10.2, 4.8, brk[0])
    c.ellipse(15.5, 15.5, 9.2, 3.9, brk[3])
    c.ellipse(14.5, 14.8, 8.2, 3.2, brk[4])
    # Dark interior furnace pit
    c.ellipse(15.5, 15.5, 6.8, 2.8, red[2])
    # Graphite crucible lip rising from center with blazing molten metal
    c.ellipse(15.5, 14.8, 5.2, 2.3, kur[1])
    c.ellipse(15.5, 14.8, 4.1, 1.7, red[4])
    c.ellipse(15.5, 14.8, 3.0, 1.2, aka[6])
    c.hline(14, 17, 15, yel[5])
    c.px(15, 14, yel[5])

    # Cast iron ingot mold + freshly cooled steel ingot at right base (x=23..30, y=40..45)
    c.rect(23, 41, 30, 45, kur[0])
    c.rect(24, 42, 29, 44, stl[4])
    c.hline(24, 28, 42, stl[6])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w04-crf-blp — 48x48px (3x3, Class A)
# 설계도 거치 이젤 보드 — Tilted drafting frame pinned with faded blue mechanical schematics.
# ---------------------------------------------------------------------------
def make_crf_blp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    blu = R["blue"]
    nvy = R["navy"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    red = R["red"]
    cha = R["cha"]
    aka = R["aka"]

    # Ground contact shadow
    c.rect(6, 44, 41, 45, ink[1])
    c.hline(8, 39, 45, ink[0])

    # Rear center A-frame support leg (x=22..25, y=31..43)
    c.rect(22, 31, 25, 43, dwd[0])
    c.vline(23, 32, 42, wod[2])

    # Front left & right angled timber easel legs + lower crossbar (y=29..45)
    for lx in (9, 36):
        c.rect(lx, 30, lx + 3, 45, dwd[0])
        c.vline(lx + 1, 31, 44, wod[4])
        c.vline(lx + 2, 31, 44, wod[2])
    c.rect(12, 38, 36, 40, dwd[0])
    c.hline(12, 36, 39, wod[3])

    # Wire basket on lower crossbar holding rolled cyan blueprint tubes (x=15..32, y=33..39)
    c.frame(16, 35, 31, 39, stl[2])
    c.rect(18, 33, 21, 38, blu[3])
    c.vline(19, 33, 37, blu[5])
    c.rect(23, 34, 26, 38, blu[2])
    c.vline(24, 34, 37, blu[4])
    c.rect(27, 33, 29, 38, yel[4])

    # Tilted 3/4 Drafting Board with visible top thickness (x=5..42, y=6..30)
    c.rect(5, 6, 42, 30, dwd[0])
    # Top 3/4 thickness bevel of wooden board
    c.rect(6, 7, 41, 8, ced[5])
    # Main wooden drawing surface
    c.rect(6, 9, 41, 28, wod[4])
    c.vline(6, 9, 28, ced[4])
    # Protruding front pencil/tool ledge (x=4..43, y=28..31)
    c.rect(4, 28, 43, 31, dwd[0])
    c.hline(5, 42, 29, ced[5])
    c.hline(5, 42, 30, wod[3])
    # Ruler & red pencil on ledge
    c.hline(11, 24, 29, cha[6])
    c.hline(29, 35, 29, red[4])

    # Pinned large pre-war blue mechanical schematic sheet (x=8..35, y=10..26)
    c.rect(8, 10, 35, 26, nvy[1])
    c.rect(9, 11, 34, 25, blu[2])
    # Subtle grid & crisp white-cyan border frame
    c.frame(10, 12, 33, 24, blu[4])
    # Schematic gear / engine cross-section diagram in pale cyan-white
    c.ellipse(18, 18, 4.2, 4.2, blu[5])
    c.ellipse(18, 18, 2.5, 2.5, blu[2])
    c.px(18, 18, cwh[5])
    c.hline(13, 23, 18, cwh[4])
    c.vline(18, 13, 23, cwh[4])
    # Technical callout boxes & dimension lines on right side of blueprint
    c.rect(25, 14, 31, 17, blu[1])
    c.frame(25, 14, 31, 17, cwh[4])
    c.hline(25, 31, 20, cwh[4])
    c.hline(25, 29, 22, blu[5])
    # Red thumbtacks at corners
    for tx, ty in ((9, 11), (34, 11), (9, 25)):
        c.px(tx, ty, red[4])
    # Torn curled bottom-right corner
    c.px(34, 25, wod[3])
    c.px(33, 25, blu[4])

    # Small yellowed note pinned top-right overlapping blueprint (x=33..40, y=11..17)
    c.rect(33, 11, 40, 17, cha[2])
    c.rect(34, 12, 39, 16, yel[4])
    c.px(36, 11, red[4])
    c.hline(35, 38, 14, cha[3])
    c.hline(35, 37, 15, cha[3])

    # Clamp-on gooseneck drafting lamp at top-left (x=7..15, y=2..8)
    c.rect(7, 5, 9, 7, stl[2])
    c.vline(8, 3, 5, stl[4])
    c.hline(9, 12, 2, stl[4])
    c.rect(12, 3, 15, 5, stl[3])
    c.hline(12, 15, 5, aka[7])  # warm bulb light

    return c


# ---------------------------------------------------------------------------
# 8. wl-w04-crf-chg — 32x32px (2x2, Class C)
# 배터리·에너지 셀 충전기 — Compact salvaged charger dock with green-amber indicator LEDs.
# ---------------------------------------------------------------------------
def make_crf_chg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    grn = R["green"]
    fol = R["foliage"]
    aka = R["aka"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.rect(3, 28, 28, 29, ink[1])
    c.hline(5, 27, 29, ink[0])

    # Thick coiled power cable & copper alligator clamp on left floor (x=1..8, y=22..29)
    c.line(5, 22, 2, 25, kur[1])
    c.hline(2, 6, 26, kur[0])
    c.hline(3, 7, 28, kur[2])
    c.px(7, 28, red[4])
    c.px(8, 28, cha[6])

    # Main heavy steel charger chassis (x=5..27, y=7..28)
    c.rect(5, 7, 27, 28, stl[0])
    # 3/4 Top deck (y=8..16)
    c.rect(6, 8, 26, 16, ibu[4])
    c.hline(6, 26, 8, stl[5])
    c.vline(6, 8, 16, stl[5])

    # Left side of top deck: cooling fins + analog voltmeter dial (x=7..13, y=9..15)
    for fy in (9, 11):
        c.hline(7, 13, fy, kur[1])
    c.rect(7, 12, 13, 15, kur[1])
    c.rect(8, 13, 12, 14, wht[5])
    c.px(10, 13, red[4])  # red needle
    c.px(9, 14, red[3])

    # Two cylindrical energy cells docked vertically in right bays (x=15..25, y=4..15)
    # Cell 1 (x=15..19): 100% charged green fusion cell
    c.rect(15, 5, 19, 14, kur[0])
    c.hline(16, 18, 5, stl[5])
    c.rect(16, 7, 18, 12, grn[3])
    c.vline(16, 7, 12, fol[6])
    c.hline(16, 18, 13, kur[2])

    # Cell 2 (x=21..25): charging amber energy cell
    c.rect(21, 6, 25, 14, kur[0])
    c.hline(22, 24, 6, cha[6])
    c.rect(22, 8, 24, 12, red[4])
    c.vline(22, 8, 12, aka[7])
    c.hline(22, 24, 13, kur[2])

    # Front control face (x=6..26, y=17..27)
    c.rect(6, 17, 26, 27, ibu[2])
    c.hline(6, 26, 17, stl[3])
    # Hazard stripe trim across upper front
    for hx in range(7, 26):
        c.px(hx, 18, cha[6] if (hx // 2) % 2 == 0 else kur[1])

    # Status LED indicators (green + amber + red) & toggle switches
    c.rect(7, 20, 14, 25, kur[1])
    c.px(8, 21, grn[5])
    c.px(10, 21, aka[6])
    c.px(12, 21, red[4])
    c.vline(9, 23, 24, stl[5])
    c.vline(12, 23, 24, stl[4])

    # Right front ventilation louvers & rust scuffs
    for ly in (21, 23, 25):
        c.hline(17, 24, ly, kur[0])
        c.hline(17, 24, ly + 1, ibu[3])
    c.px(25, 26, cha[3])
    c.px(6, 26, cha[4])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w04-crf-tol — 32x48px (2x3, Class A)
# 붉은 철제 공구함 캐비닛 — Battered red rolling mechanic tool chest with chrome handles.
# ---------------------------------------------------------------------------
def make_crf_tol() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    cha = R["cha"]
    wht = R["white"]
    blu = R["blue"]

    # Ground contact shadow & 4 heavy swivel caster wheels (y=42..46)
    c.rect(4, 44, 27, 46, ink[1])
    for wx in (6, 23):
        c.rect(wx, 42, wx + 2, 45, kur[0])
        c.px(wx + 1, 42, stl[4])
        c.px(wx + 1, 44, kur[3])

    # Lower rolling cabinet body (x=4..27, y=23..42)
    c.rect(4, 23, 27, 42, red[0])
    # 3/4 Step ledge around upper chest (y=23..25)
    c.rect(5, 24, 26, 25, red[4])
    c.hline(5, 26, 24, red[5])
    # Front painted red cabinet panel
    c.rect(5, 26, 26, 41, red[2])
    c.vline(5, 26, 41, red[3])

    # Lower cabinet drawers (top closed, middle slightly ajar showing wrenches!, bottom deep)
    # Drawer 1 (y=27..29)
    c.rect(7, 27, 24, 29, red[3])
    c.hline(8, 23, 28, stl[5])
    # Drawer 2 — pulled forward 2px in 3/4 view (x=6..25, y=31..35)
    c.rect(6, 30, 25, 35, red[0])
    c.rect(7, 30, 24, 31, kur[1])  # open drawer interior
    c.hline(9, 15, 30, stl[5])     # glinting wrench inside
    c.px(18, 30, cha[6])
    c.rect(7, 32, 24, 34, red[3])
    c.hline(8, 23, 33, wht[5])     # bright chrome handle
    # Drawer 3 (y=36..40)
    c.rect(7, 36, 24, 40, red[1])
    c.rect(7, 37, 24, 39, red[2])
    c.hline(8, 23, 38, stl[5])

    # Upper mechanic chest with open 3/4 top tool tray + raised lid (x=6..25, y=3..23)
    # Raised open red lid at rear (y=3..9)
    c.rect(6, 3, 25, 9, red[0])
    c.rect(7, 4, 24, 8, red[2])
    c.hline(7, 24, 4, red[4])
    # Faded mechanic sticker inside lid
    c.rect(17, 5, 22, 7, wht[4])
    c.hline(18, 21, 6, blu[3])

    # 3/4 Open top tray compartment (x=5..26, y=9..14)
    c.rect(5, 9, 26, 23, red[0])
    c.rect(6, 10, 25, 13, kur[1])
    c.hline(6, 25, 9, red[4])
    c.hline(6, 25, 14, red[4])
    # Tools visible in top tray
    c.hline(8, 15, 11, stl[5])
    c.px(8, 12, red[4])
    c.hline(18, 23, 12, stl[6])

    # Upper chest 2 narrow drawers (y=15..22)
    c.rect(6, 15, 25, 22, red[2])
    for dy in (16, 19):
        c.rect(8, dy, 23, dy + 1, red[3])
        c.hline(9, 22, dy + 1, stl[5])
        c.px(10, dy + 1, wht[6])

    # Rust chips & battered steel scratches
    for rx, ry in ((5, 39), (6, 40), (25, 27), (26, 40), (6, 20)):
        c.px(rx, ry, cha[3])
    c.px(25, 40, stl[3])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w04-crf-mat — 48x32px (3x2, Class D, decal=true)
# 고무 공방 작업 매트 — Flat ribbed rubber workshop floor mat decal with scattered bolts.
# ---------------------------------------------------------------------------
def make_crf_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    asp = R["asphalt"]
    trm = R["tarmac"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]

    # Flat ground-plane anti-fatigue rubber mat (x=2..45, y=4..27) — low-contrast walkable decal
    c.rect(3, 4, 44, 27, asp[0])
    c.rect(2, 5, 45, 26, asp[0])
    c.rect(3, 5, 44, 26, asp[2])

    # Beveled outer safety rim with worn muted hazard ticks along top & bottom edges
    c.hline(4, 43, 5, trm[3])
    c.hline(4, 43, 26, asp[1])
    for hx in range(6, 41, 4):
        c.px(hx, 6, yel[2])
        c.px(hx + 1, 6, yel[1])
        c.px(hx + 1, 25, yel[1])
        c.px(hx + 2, 25, cha[3])

    # Interior ribbed rubber workshop surface (x=5..42, y=8..23)
    c.rect(5, 8, 42, 23, asp[1])
    for ry in range(9, 23, 2):
        c.hline(6, 41, ry, trm[2])
        # Anti-fatigue drainage holes every 6px
        for hx in range(8 + (ry % 4), 40, 6):
            c.px(hx, ry + 1, asp[0])

    # Worn chewed-off top-right corner notch & bottom-left wear tear
    c.rect(41, 4, 45, 7, None)
    c.px(40, 4, None)
    c.px(40, 5, asp[0])
    c.px(41, 8, asp[0])
    c.rect(2, 24, 4, 27, None)
    c.px(5, 26, asp[0])

    # Subtle dark oil stain patch in left-center
    c.ellipse(16, 15, 4.5, 2.5, asp[0])
    c.ellipse(16, 15, 2.5, 1.4, ink[0])

    # Scattered small dropped bolts, washer & brass nut on/near mat corners
    c.px(35, 12, stl[4])
    c.px(36, 12, stl[2])
    c.px(11, 20, cha[5])
    c.px(28, 18, stl[3])
    c.px(43, 24, stl[4])
    c.px(44, 24, asp[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w04-crf-wpn", 4, 2, "Class B", make_crf_wpn),
    ("wl-w04-crf-arm", 4, 2, "Class B", make_crf_arm),
    ("wl-w04-crf-chm", 3, 2, "Class B", make_crf_chm),
    ("wl-w04-crf-amm", 3, 2, "Class B", make_crf_amm),
    ("wl-w04-crf-lth", 3, 2, "Class B", make_crf_lth),
    ("wl-w04-crf-sml", 2, 3, "Class A", make_crf_sml),
    ("wl-w04-crf-blp", 3, 3, "Class A", make_crf_blp),
    ("wl-w04-crf-chg", 2, 2, "Class C", make_crf_chg),
    ("wl-w04-crf-tol", 2, 3, "Class A", make_crf_tol),
    ("wl-w04-crf-mat", 3, 2, "Class D (decal)", make_crf_mat),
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
        "Wasteland Ruins wl04_survival_gear_relics - Batch wl04_b01 Survival Crafting Workbenches (4x QA + 1x | wasteland-ruins.json)",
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

        short_id = item_id.replace("wl-w04-", "")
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
