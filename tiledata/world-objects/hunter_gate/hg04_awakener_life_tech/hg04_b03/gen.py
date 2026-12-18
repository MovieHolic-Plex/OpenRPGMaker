#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG04 batch hg04_b03.

World: hunter_gate / Category: hg04_awakener_life_tech / Batch: hg04_b03
Title: 암시장·불법 헌터 브로커 아지트 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "hunter-gate.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            inset = max(0, cut - min(y - y0, y1 - y))
            self.hline(x0 + inset, x1 - inset, y, col)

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
                if min(y1, y2) <= y < max(y1, y2):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w04-blk-dor — 48x48 (3x3, Class A)
# 비밀 아지트 철제 금고문 (Reinforced dark steel basement vault door with glowing keypad)
# ---------------------------------------------------------------------------
def make_blk_dor() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 45, 43, 46, kur[0])

    # 3/4 Reinforced Concrete-and-Steel Bulkhead Top Plane (x=4..43, y=4..11 — 8px visible top!)
    c.chamfer_rect(4, 4, 43, 11, 2, kur[0])
    c.rect(5, 5, 42, 9, con[2])
    c.hline(6, 41, 5, con[4])
    c.hline(5, 42, 10, kur[2])
    # Caged red security strobe beacon mounted on top-center of lintel (x=22..25, y=1..5)
    c.rect(22, 1, 25, 5, kur[0])
    c.rect(23, 2, 24, 4, red[4])
    c.px(23, 2, red[5])

    # Outer Riveted Blast Frame & Concrete Side Jambs (x=4..43, y=11..44)
    c.rect(4, 11, 43, 44, kur[0])
    c.rect(5, 12, 9, 43, con[2])
    c.rect(38, 12, 42, 43, con[1])
    c.vline(5, 12, 43, con[3])

    # Recessed Heavy Armored Steel Vault Door Frame (x=10..37, y=13..43)
    c.rect(10, 13, 37, 43, kur[1])
    c.chamfer_rect(12, 15, 33, 42, 2, kur[0])
    c.chamfer_rect(13, 16, 32, 41, 2, ibu[3])
    c.vline(13, 17, 40, stl[4])
    # Rivets around blast door perimeter
    for ry in range(17, 41, 5):
        c.px(14, ry, stl[5])
        c.px(31, ry, kur[2])
    # Twin heavy hinge barrels on left jamb (x=10..12)
    for hy in (19, 34):
        c.rect(10, hy, 12, hy + 4, kur[0])
        c.vline(11, hy + 1, hy + 3, stl[5])

    # 4-Spoke Chrome Vault Locking Handwheel in Center of Door (cx=22, cy=28)
    c.ellipse(22, 28, 5, 5, kur[0])
    c.ellipse(22, 28, 4, 4, stl[5])
    c.ellipse(22, 28, 2.2, 2.2, ibu[2])
    c.hline(18, 26, 28, stl[6])
    c.vline(22, 24, 32, stl[6])
    c.px(22, 28, wht[6])

    # Glowing Electronic Biometric Keypad Lock mounted on Right Jamb (x=35..40, y=24..33)
    c.rect(35, 24, 40, 33, kur[0])
    c.rect(36, 25, 39, 27, gls[5])  # cyan biometric scanner screen
    c.px(36, 25, wht[6])
    # Keypad LED matrix + armed red status light
    for ky in (29, 31):
        c.px(36, ky, tel[5])
        c.px(38, ky, tel[4])
    c.px(39, 25, red[4])

    # Heavy steel threshold ramp at bottom (x=9..38, y=42..44)
    c.rect(9, 42, 38, 44, kur[0])
    c.hline(10, 37, 43, ibu[4])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w04-blk-crt — 48x32 (3x2, Class C)
# 밀수 아티팩트 개봉 상자 (Pried-open black smuggling crate revealing contraband crystals)
# ---------------------------------------------------------------------------
def make_blk_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 45, 27, 30, kur[0])

    # Lower Ribbed Tactical Smuggling Crate Body (x=6..41, y=12..28)
    c.rect(6, 12, 41, 28, kur[0])
    c.rect(7, 15, 40, 27, kur[2])
    # Reinforced vertical steel ribs & red black-market stencil emblem on front
    for rx in (8, 17, 30, 39):
        c.rect(rx, 15, rx + 1, 27, ibu[3] if rx < 25 else kur[3])
    # Red contraband hazard stencil on center front panel (x=21..26, y=19..24)
    c.frame(21, 19, 26, 24, red[3])
    c.line(21, 19, 26, 24, red[4])

    # Open 3/4 Interior Foam Cavity Brimming with Glowing Contraband Crystals (x=8..39, y=9..16)!
    c.rect(8, 9, 39, 15, kur[1])
    # Jagged glowing cyan & violet raw mana crystals protruding from crate foam!
    crystals = [
        ([(12, 14), (15, 7), (18, 14)], tel[5], wht[6]),
        ([(18, 15), (22, 6), (26, 15)], gls[6], wht[6]),
        ([(25, 14), (29, 8), (32, 14)], pnk[4], pnk[5]),
        ([(31, 15), (35, 9), (37, 15)], tel[4], gls[6]),
    ]
    for pts, main_c, hi_c in crystals:
        c.poly(pts, main_c)
        c.line(pts[0][0] + 1, pts[0][1], pts[1][0], pts[1][1], hi_c)

    # Pried-Open Crate Lid shifted askew to back-left (x=3..35, y=3..11 — clear 3/4 top plane!)
    c.poly([(5, 3), (34, 2), (36, 9), (3, 10)], kur[0])
    c.poly([(6, 4), (33, 3), (35, 8), (4, 9)], ibu[3])
    c.line(6, 4, 33, 3, ibu[5])
    for lx in (11, 20, 29):
        c.vline(lx, 4, 8, kur[2])

    # Steel Crowbar resting across front-right rim of crate (x=33..45, y=11..25)
    c.line(34, 12, 44, 24, stl[5])
    c.line(35, 12, 44, 23, red[3])  # red painted crowbar shaft
    c.hline(32, 34, 12, stl[6])     # hooked claw tip

    return c


# ---------------------------------------------------------------------------
# 3. hg-w04-blk-srv — 48x48 (3x3, Class A)
# 불법 해킹 서버 뱅크 (Cluttered dark server rack tangled with cables & red warning LEDs)
# ---------------------------------------------------------------------------
def make_blk_srv() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    red = R["red"]
    org = R["orange"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 44, 43, 46, kur[0])

    # Twin Adjoined 3/4 Underground Server Racks (left rack x=5..23, right rack x=24..42, y=4..44)
    # 3/4 Top Roof Plane (y=4..11) with cooling fans & makeshift router box
    c.rect(5, 4, 42, 11, kur[0])
    c.rect(6, 5, 41, 9, ibu[3])
    c.hline(6, 40, 5, ibu[5])
    # Exhaust fan circles on left roof + blinking black-box router on right roof
    c.ellipse(12, 7, 3, 1.5, kur[1])
    c.ellipse(19, 7, 3, 1.5, kur[1])
    c.rect(28, 2, 37, 8, kur[1])
    c.hline(29, 36, 3, ibu[4])
    c.px(30, 6, red[4])
    c.px(32, 6, tel[5])
    c.vline(35, 0, 3, stl[5])  # stub antenna on router

    # Front Server Rack Elevation (x=5..42, y=11..44)
    c.rect(5, 11, 42, 44, kur[0])
    c.vline(6, 12, 43, ibu[3])
    c.vline(23, 12, 43, ibu[2])
    c.vline(24, 12, 43, ibu[3])
    c.vline(41, 12, 43, kur[2])

    # Stacked Blade Servers inside Left Bay (x=7..22) & Right Bay (x=25..40)
    for sy in range(13, 41, 4):
        # Left bay server blade
        c.rect(7, sy, 22, sy + 2, kur[2])
        c.hline(7, 22, sy, kur[1])
        c.px(8, sy + 1, red[4] if sy % 8 != 1 else org[4])
        c.px(10, sy + 1, red[5] if sy in (17, 29) else tel[4])
        for vx in range(13, 21, 2):
            c.px(vx, sy + 1, kur[0])

        # Right bay server blade (skip y=21..27 for embedded hacker terminal monitor!)
        if not (21 <= sy <= 26):
            c.rect(25, sy, 40, sy + 2, kur[2])
            c.px(26, sy + 1, red[4])
            c.px(28, sy + 1, org[4] if sy % 3 == 0 else red[3])
            for vx in range(31, 39, 2):
                c.px(vx, sy + 1, kur[0])

    # Rack-Mounted Hacker Terminal Monitor in Right Bay (x=26..39, y=20..27)
    c.rect(26, 20, 39, 27, kur[0])
    c.rect(27, 21, 38, 26, gls[1])
    c.hline(28, 35, 22, red[4])     # "ALERT / BREACH" header bar
    c.hline(28, 37, 24, tel[5])     # terminal code lines
    c.hline(28, 33, 25, gls[6])

    # Tangled Spaghetti Patch Cables draping across front & pooling on floor!
    cables = [
        ([(11, 15), (15, 23), (23, 27), (27, 24)], red[4]),
        ([(19, 18), (22, 30), (18, 39), (14, 44)], blu[4]),
        ([(36, 15), (39, 28), (43, 38), (41, 45)], org[4]),
        ([(21, 33), (26, 37), (31, 44)], tel[4]),
    ]
    for pts, ccol in cables:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], ccol)

    return c


# ---------------------------------------------------------------------------
# 4. hg-w04-blk-tbl — 48x32 (3x2, Class B)
# 현금·마정석 거래 테이블 (Metal folding table piled with cash bundles, scale & blue shards)
# ---------------------------------------------------------------------------
def make_blk_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    mid = R["midori"]
    grn = R["green"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    wht = R["white"]

    # Ground contact shadow under folding legs
    c.shadow_under(5, 44, 28, 30, kur[0])

    # Tubular Steel Folding Legs + Diagonal Wishbone Braces (y=17..29)
    for lx in (6, 40):
        c.rect(lx, 17, lx + 1, 29, kur[0])
        c.vline(lx, 18, 28, stl[4])
    c.line(7, 23, 13, 17, ibu[3])
    c.line(40, 23, 34, 17, ibu[3])
    c.hline(8, 39, 21, kur[1])  # under-table stretcher bar

    # Broad 3/4 Scuffed Brushed-Metal Folding Tabletop (x=3..44, y=7..17 — 11px visible top!)
    c.chamfer_rect(3, 7, 44, 17, 1, kur[0])
    c.rect(4, 8, 43, 15, ibu[3])
    c.hline(4, 42, 8, ibu[5])
    c.hline(4, 43, 16, ibu[2])  # front folding table lip

    # --- Prop 1 (Left): Open Silver Aluminum Case + Banded Cash Stacks (x=6..18, y=2..14) ---
    # Open vertical lid at back (x=6..16, y=2..8)
    c.rect(6, 2, 16, 8, kur[0])
    c.rect(7, 3, 15, 7, stl[4])
    c.hline(7, 15, 3, stl[6])
    # Base tray filled with green banknote bundles + loose stack beside case
    c.rect(6, 8, 16, 13, kur[1])
    for bx, by in [(7, 9), (12, 9), (17, 11)]:
        c.rect(bx, by, bx + 3, by + 2, grn[3])
        c.hline(bx, bx + 3, by, mid[5])
        c.vline(bx + 1, by, by + 2, wht[5])  # white paper currency strap!

    # --- Prop 2 (Center): Digital Precision Scale Weighing Raw Blue Shards (x=22..30, y=9..15) ---
    c.rect(22, 10, 30, 15, kur[0])
    c.rect(23, 11, 29, 13, stl[5])  # stainless weighing pan
    c.hline(24, 27, 14, tel[5])     # glowing cyan digital gram readout
    # Glowing blue crystal shard being weighed on pan
    c.rect(25, 9, 27, 11, gls[6])
    c.px(26, 9, wht[6])
    c.px(27, 10, blu[4])

    # --- Prop 3 (Right): Dark Velvet Pouch Spilling Sapphire & Cyan Mana Shards (x=33..41, y=8..15) ---
    c.ellipse(38, 11, 3, 2.5, kur[1])
    c.px(36, 11, org[4])  # drawstring cord
    for sx, sy, scol in [(33, 12, gls[6]), (35, 13, blu[4]), (34, 11, wht[6]), (37, 14, tel[5])]:
        c.rect(sx, sy, sx + 1, sy + 1, scol)

    return c


# ---------------------------------------------------------------------------
# 5. hg-w04-blk-shf — 48x48 (3x3, Class A)
# 장물 아티팩트 진열 선반 (Dim steel storage shelf packed with unlabeled vials, blades & masks)
# ---------------------------------------------------------------------------
def make_blk_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    red = R["red"]
    pnk = R["pink"]
    tel = R["teal"]
    gls = R["glass"]
    crm = R["cream"]
    org = R["orange"]
    dw = R["darkwood"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 44, 43, 46, kur[0])

    # Bolted Dark Angle-Iron Rack Frame + 3/4 Top Shelf Deck (x=4..43, y=5..45)
    # 3/4 Top Shelf Surface (y=6..12)
    c.rect(4, 6, 43, 12, kur[0])
    c.rect(5, 7, 42, 10, ibu[3])
    c.hline(5, 41, 7, ibu[5])
    c.hline(5, 42, 11, kur[2])

    # Contraband Props on Top Deck: Strapped Tarp Bundle + Locked Ammo Box (y=2..9)
    c.chamfer_rect(8, 2, 21, 9, 2, dw[1])
    c.chamfer_rect(9, 3, 20, 8, 1, dw[3])
    c.vline(13, 3, 8, org[3])       # rope strap
    c.vline(16, 3, 8, org[3])
    c.rect(27, 3, 38, 9, kur[0])
    c.rect(28, 4, 37, 8, ibu[2])
    c.px(32, 6, org[4])             # brass padlock on ammo tin

    # Rack Backing Shadow & Vertical Angle-Iron Corner Posts (y=12..44)
    c.rect(5, 12, 42, 43, kur[1])
    for px in (4, 42):
        c.rect(px, 6, px + 1, 45, kur[0])
        c.vline(px, 7, 44, ibu[4] if px == 4 else ibu[2])

    # Middle Steel Shelf Plank (y=25..27) & Bottom Steel Shelf Plank (y=41..43)
    for sy in (25, 41):
        c.hline(5, 42, sy, ibu[4])
        c.hline(5, 42, sy + 1, kur[2])
        c.hline(5, 42, sy + 2, kur[0])

    # --- Middle Bay Props (y=14..24): Unlabeled Glowing Potions + Eerie Cursed Oni Mask ---
    # 4 Unlabeled Contraband Vials (left-center, x=8..22)
    vial_specs = [(8, red[4], red[2]), (12, tel[5], tel[3]), (16, pnk[4], pnk[2]), (20, gls[6], R["blue"][3])]
    for vx, vhi, vlo in vial_specs:
        c.rect(vx, 18, vx + 2, 24, vlo)
        c.vline(vx, 19, 23, vhi)
        c.px(vx + 1, 17, crm[4])  # wax/cork stopper
    # Bone-White Cursed Artifact Mask on Stand (right, x=28..38, y=14..24)
    c.chamfer_rect(29, 15, 37, 23, 2, crm[4])
    c.hline(30, 36, 15, crm[5])
    c.px(29, 14, org[4])  # tiny horn left
    c.px(37, 14, org[3])  # tiny horn right
    c.px(31, 18, red[4])  # glowing red eye
    c.px(35, 18, red[4])  # glowing red eye
    c.hline(31, 35, 21, kur[0])

    # --- Lower Bay Props (y=29..40): Cursed Relic Blade + Forbidden Violet Orb + Drum ---
    # Wrapped dark dagger/wakizashi on horizontal rack (x=8..24, y=32..38)
    c.vline(10, 35, 40, dw[2])
    c.vline(21, 35, 40, dw[2])
    c.hline(8, 23, 34, kur[0])
    c.hline(9, 13, 33, red[3])      # crimson hilt wrap
    c.hline(14, 23, 33, stl[5])     # glinting blade edge
    c.px(14, 33, org[4])
    # Glowing Violet-Blue Forbidden Core Sphere on Pedestal (x=28..35, y=32..40)
    c.rect(29, 38, 34, 40, ibu[3])
    c.ellipse(31.5, 35, 3, 3, pnk[2])
    c.ellipse(31.2, 34.8, 2, 2, pnk[4])
    c.px(30, 34, wht[6])
    # Small hazard canister at x=37..40
    c.rect(37, 33, 40, 40, ibu[2])
    c.hline(37, 40, 36, org[4])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w04-blk-jam — 32x48 (2x3, Class A)
# 신호 교란 재머 안테나 랙 (Boxy black electronic signal-jammer bristling with antennas)
# ---------------------------------------------------------------------------
def make_blk_jam() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    red = R["red"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]

    # Ground contact shadow
    c.shadow_under(5, 28, 43, 46, kur[0])

    # Ruggedized Military-Black Electronic Jammer Chassis (x=5..26, y=16..44)
    # 3/4 Top RF Manifold Deck (y=16..22 — 7px visible top!)
    c.chamfer_rect(5, 16, 26, 22, 2, kur[0])
    c.rect(6, 17, 25, 20, ibu[3])
    c.hline(7, 24, 17, ibu[5])
    c.hline(6, 25, 21, kur[2])

    # Bristling Array of 5 Stubby & Whip Directional Jammer Antennas on Top Deck (y=2..18)!
    antennas = [
        (8, 5, True),    # tall left whip
        (12, 8, False),  # thick stubby dipole
        (16, 2, True),   # tall central master jammer mast
        (20, 9, False),  # thick stubby dipole
        (24, 6, True),   # tall right whip
    ]
    for ax, ay_top, is_whip in antennas:
        # Brass/steel SMA base nut on top deck
        c.rect(ax - 1, 16, ax + 1, 18, org[4])
        if is_whip:
            c.vline(ax, ay_top, 16, stl[4])
            c.px(ax, ay_top, red[4])  # pulsing red RF jammer tip!
        else:
            c.rect(ax - 1, ay_top, ax, 16, kur[1])
            c.vline(ax - 1, ay_top, 15, ibu[4])
            c.hline(ax - 1, ax, ay_top + 1, red[3])

    # Side directional microwave patch panel clipped to right side (x=26..29, y=22..29)
    c.rect(26, 22, 29, 29, kur[0])
    c.rect(27, 23, 28, 28, stl[5])

    # Front Chassis Face: Spectrum Interference Oscilloscope + Heat-Sink Fins (x=5..26, y=22..44)
    c.rect(5, 22, 26, 44, kur[0])
    c.rect(6, 23, 25, 43, kur[2])
    # Corner rubber shock bumpers
    for bx in (5, 24):
        c.rect(bx, 22, bx + 2, 25, kur[1])
        c.rect(bx, 41, bx + 2, 44, kur[1])

    # Red/Amber RF Interference Waveform Screen (x=8..23, y=24..30)
    c.rect(8, 24, 23, 30, kur[0])
    for wx in range(9, 23):
        wy = 27 + ((wx * 3) % 3 - 1)
        c.px(wx, wy, org[5] if wx % 2 == 0 else red[4])
    c.px(10, 25, tel[5])

    # Toggle switches & heavy vertical aluminum heat-sink fins below (y=32..42)
    for sx in (9, 13, 17, 21):
        c.px(sx, 32, red[4] if sx < 15 else org[4])
        c.px(sx, 33, stl[5])
    for fx in range(8, 24, 2):
        c.vline(fx, 35, 42, kur[0])
        c.vline(fx + 1, 35, 42, ibu[3])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w04-blk-id — 48x32 (3x2, Class B)
# 위조 라이선스 제작 데스크 (Cluttered broker desk with card printer, laminator & monitor)
# ---------------------------------------------------------------------------
def make_blk_id() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dw = R["darkwood"]
    wod = R["wood"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    pnk = R["pink"]
    org = R["orange"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 45, 28, 30, kur[0])

    # Broker Workbench Steel Pedestal Drawers & Legs (x=4..43, y=18..29)
    c.rect(4, 18, 10, 29, kur[0])
    c.rect(5, 19, 9, 28, kur[2])
    # Right locking filing drawer unit holding blank cards
    c.rect(31, 18, 43, 29, kur[0])
    c.rect(32, 19, 42, 23, kur[2])
    c.rect(32, 24, 42, 28, kur[2])
    c.hline(35, 39, 21, stl[4])
    c.hline(35, 39, 26, stl[4])

    # 3/4 Dark Laminate Workbench Top Plane (x=3..44, y=9..18 — 10px visible top!)
    c.chamfer_rect(3, 9, 44, 18, 1, dw[0])
    c.rect(4, 10, 43, 16, dw[3])
    c.hline(4, 42, 10, wod[3])
    c.hline(4, 43, 17, dw[1])

    # --- Prop 1 (Left): Forgery Software LCD Monitor (x=5..19, y=2..13) ---
    c.rect(10, 10, 14, 13, kur[1])
    c.rect(5, 2, 19, 10, kur[0])
    c.rect(6, 3, 18, 9, gls[1])
    # Fake Hunter ID template on screen (portrait box + forged rank seal)
    c.rect(7, 4, 10, 8, blu[4])
    c.px(8, 5, wht[6])
    c.hline(12, 17, 5, tel[5])
    c.hline(12, 16, 7, pnk[4])

    # --- Prop 2 (Center): PVC Smart-Card Thermal Printer Ejecting Forged Hunter ID (x=21..31, y=5..15) ---
    c.rect(21, 5, 31, 13, kur[0])
    c.rect(22, 6, 30, 9, ibu[4])    # 3/4 top cover of card printer
    c.hline(23, 29, 6, stl[5])
    c.rect(22, 10, 30, 12, kur[2])
    c.px(23, 10, tel[5])
    # Freshly printed white-and-blue Hunter License card sticking out front slot (y=12..15)!
    c.rect(24, 12, 28, 15, wht[6])
    c.hline(24, 28, 12, blu[4])
    c.px(25, 14, org[4])            # forged gold hologram chip!

    # --- Prop 3 (Right): UV Hologram Authenticator Lamp + Blank PVC Cards & Laminator (x=33..42, y=6..15) ---
    c.rect(34, 7, 41, 11, ibu[3])
    c.frame(34, 7, 41, 11, kur[0])
    c.hline(35, 40, 9, pnk[4])      # glowing violet UV inspection tube!
    # Scattered blank white PVC cards on desk corner
    c.rect(34, 13, 37, 15, wht[5])
    c.rect(38, 12, 41, 14, wht[6])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w04-blk-cag — 48x48 (3x3, Class A)
# 암시장 철망 보관 우리 (Padlocked wire-mesh basement cage stacked with contraband drums)
# ---------------------------------------------------------------------------
def make_blk_cag() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow + dark cage floor pan
    c.shadow_under(5, 44, 43, 46, kur[0])
    c.rect(4, 12, 43, 44, kur[0])
    c.rect(5, 36, 42, 43, kur[1])

    # --- Interior Contraband Cargo (drawn BEFORE front wire mesh so bars cross cleanly in front!) ---
    # Back interior shadow
    c.rect(6, 13, 41, 37, kur[0])

    # Left Sealed Blue Bio-Mana Contraband Drum (x=8..19, y=18..41)
    c.rect(8, 19, 19, 41, blu[2])
    c.vline(9, 19, 41, blu[4])
    c.vline(18, 19, 41, blu[1])
    c.ellipse(13.5, 19, 5.5, 2, blu[4])
    c.hline(8, 19, 26, org[4])
    c.hline(8, 19, 34, org[3])
    # Glowing cyan mana ooze seam on drum top
    c.px(15, 19, tel[5])
    c.px(16, 20, tel[4])

    # Center-Right Stacked Dark Drum + Strapped Smuggling Crate (x=22..39, y=17..41)
    c.rect(22, 22, 32, 41, ibu[2])
    c.vline(23, 22, 41, ibu[4])
    c.hline(22, 32, 30, red[3])
    c.ellipse(27, 22, 5, 1.8, ibu[4])
    # Small glowing contraband box perched atop right stack (x=27..39, y=28..41)
    c.rect(28, 29, 39, 41, kur[2])
    c.rect(29, 29, 38, 32, ibu[3])
    c.hline(31, 36, 35, tel[5])

    # --- 3/4 Welded Wire-Mesh Cage Roof Top Plane (x=4..43, y=5..12 — 8px visible mesh roof!) ---
    c.rect(4, 5, 43, 12, kur[0])
    for y in range(6, 12):
        for x in range(5, 43):
            if x % 3 == 0 or y % 2 == 0:
                c.px(x, y, ibu[3] if y == 6 else kur[2])
            else:
                c.px(x, y, kur[0])
    c.frame(4, 5, 43, 12, ibu[4])

    # --- Front Welded Wire-Mesh Door & Angle-Iron Posts (x=4..43, y=12..44) ---
    # Heavy steel frame stiles & center door split (x=23..24)
    for vx in (4, 5, 23, 24, 42, 43):
        c.vline(vx, 5, 44, ibu[4] if vx in (4, 24) else kur[1])
    c.hline(4, 43, 12, stl[5])
    c.hline(4, 43, 43, ibu[3])

    # Semi-transparent pixel wire-grid bars across front (every 4px X, every 4px Y — cargo clearly readable!)
    for gx in range(8, 42, 4):
        if gx not in (23, 24):
            for gy in range(13, 43):
                if gy % 2 == 0:
                    c.px(gx, gy, ibu[3])
    for gy in range(16, 42, 5):
        for gx in range(6, 42):
            if gx % 2 == 0:
                c.px(gx, gy, kur[3])

    # Heavy Steel Chain + Gleaming Brass Padlock + Red Warning Sign on Front Door!
    c.line(21, 26, 26, 28, stl[5])
    c.line(21, 28, 26, 26, stl[4])
    c.rect(23, 27, 25, 30, org[4])  # brass padlock
    c.px(23, 27, wht[6])
    # Red "RESTRICTED" warning plaque on left mesh panel (x=9..17, y=15..19)
    c.rect(9, 15, 17, 19, kur[0])
    c.rect(10, 16, 16, 18, red[3])
    c.hline(11, 15, 17, wht[5])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w04-blk-sgn — 32x48 (2x3, Class A)
# 깜빡이는 뒷골목 네온 표지 (Dim violet-and-red flickering back-alley neon broker sign)
# ---------------------------------------------------------------------------
def make_blk_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    con = R["concrete"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    nav = R["navy"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(6, 27, 43, 46, kur[0])

    # Heavy Concrete Ballast Block & Steel Stand Base + Transformer Box (x=6..25, y=36..44)
    c.chamfer_rect(6, 38, 25, 44, 2, kur[0])
    c.chamfer_rect(7, 39, 24, 41, 1, con[2])  # 3/4 concrete ballast top
    c.rect(7, 42, 24, 43, con[1])
    # Twin dark steel legs & humming neon transformer box at base
    c.rect(9, 32, 11, 40, kur[1])
    c.rect(20, 32, 22, 40, kur[1])
    c.rect(13, 36, 18, 40, ibu[2])
    c.px(14, 37, red[4])
    # Tangled power cord trailing on right
    c.line(18, 39, 26, 42, kur[1])

    # Weathered Back-Alley Neon Sign Box + 3/4 Rain Hood Top (x=5..26, y=5..33)
    c.chamfer_rect(5, 5, 26, 10, 1, kur[0])
    c.rect(6, 6, 25, 8, ibu[4])     # 3/4 metal rain visor top plane!
    c.hline(7, 24, 6, stl[5])

    # Dark Matte Signboard Housing (x=6..25, y=9..33)
    c.rect(6, 9, 25, 33, kur[0])
    c.rect(7, 10, 24, 32, nav[0])

    # Neon Outer Tube Border (left/top bright violet-pink, bottom-right dimmed/flickering!)
    c.hline(8, 21, 11, pnk[4])
    c.vline(8, 11, 29, pnk[4])
    c.px(8, 11, wht[6])
    # Flickering/dimmed lower-right neon segment for gritty back-alley look!
    c.vline(23, 12, 23, pnk[3])
    c.vline(23, 25, 31, brk[1])     # dead flickering corner tube
    c.hline(9, 17, 31, pnk[4])
    c.hline(19, 23, 31, brk[2])

    # Glowing Crimson-and-Violet Broker Emblem inside Sign: Crossed Dagger & All-Seeing Eye!
    # Neon violet eye oval (y=14..20)
    c.hline(12, 19, 15, pnk[4])
    c.hline(12, 19, 19, pnk[3])
    c.px(10, 17, pnk[4])
    c.px(11, 16, pnk[4])
    c.px(11, 18, pnk[3])
    c.px(21, 17, pnk[3])
    c.px(20, 16, pnk[4])
    c.px(20, 18, pnk[2])
    # Blazing crimson pupil/vertical dagger piercing down through eye (x=15..16, y=13..28)
    c.hline(13, 18, 22, red[4])     # dagger crossguard
    c.vline(15, 13, 28, red[5])
    c.vline(16, 13, 28, red[3])
    c.px(15, 17, wht[6])            # hot neon center core!
    c.px(15, 22, wht[6])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w04-blk-flr — 48x32 (3x2, Class D, decal=True)
# 얼룩진 지하 콘크리트 바닥 (Flat stained dark basement concrete floor decal)
# ---------------------------------------------------------------------------
def make_blk_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    asp = R["asphalt"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]

    # Flat walkable stained concrete basement floor patch — ZERO drop shadow, organic worn edges
    mask: set[tuple[int, int]] = set()
    for y in range(2, 30):
        for x in range(2, 46):
            # Chamfered weathered concrete patch contour
            dx = max(0, 5 - x, x - 42)
            dy = max(0, 4 - y, y - 27)
            chip = ((x * 5 + y * 9) % 7 == 0)
            if dx + dy <= (1 if chip else 2):
                mask.add((x, y))

    for x, y in mask:
        # Calm low-contrast concrete base
        n = ((x // 3) * 7 + (y // 2) * 11) % 6
        col = tar[2] if n < 3 else (tar[3] if n < 5 else pav[1])
        # Damp dark oil/moisture stain puddle around (cx=18, cy=17)
        d_oil = ((x - 18) / 8.5) ** 2 + ((y - 17) / 5.5) ** 2
        if d_oil <= 1.0:
            col = asp[0] if d_oil < 0.55 else tar[0]
        c.px(x, y, col)

    # Hairline cracked concrete expansion joints across slab
    c.hline(3, 44, 15, tar[0])
    c.vline(28, 3, 28, tar[0])
    # Branching hairline crack from joint
    c.line(28, 10, 34, 7, asp[1])
    c.line(13, 15, 9, 21, asp[1])

    # Small Recessed Iron Basement Floor Drain Grate at (x=33..39, y=19..24)
    c.rect(33, 19, 39, 24, asp[0])
    c.frame(33, 19, 39, 24, tar[3])
    for gx in (35, 37):
        c.vline(gx, 20, 23, tar[2])

    # Tiny spilled contraband mana-crystal dust flecks near oil stain
    for sx, sy, sc in [(21, 13, gls[3]), (23, 14, tel[2]), (22, 12, tel[3])]:
        c.px(sx, sy, sc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w04-blk-dor", 3, 3, "Class A", make_blk_dor),
    ("hg-w04-blk-crt", 3, 2, "Class C", make_blk_crt),
    ("hg-w04-blk-srv", 3, 3, "Class A", make_blk_srv),
    ("hg-w04-blk-tbl", 3, 2, "Class B", make_blk_tbl),
    ("hg-w04-blk-shf", 3, 3, "Class A", make_blk_shf),
    ("hg-w04-blk-jam", 2, 3, "Class A", make_blk_jam),
    ("hg-w04-blk-id", 3, 2, "Class B", make_blk_id),
    ("hg-w04-blk-cag", 3, 3, "Class A", make_blk_cag),
    ("hg-w04-blk-sgn", 2, 3, "Class A", make_blk_sgn),
    ("hg-w04-blk-flr", 3, 2, "Class D (decal)", make_blk_flr),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG04 Awakener Life & Tech - Batch hg04_b03 Black-Market Broker Hideout (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 36), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 20),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) colors={rep.unique_colors}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
