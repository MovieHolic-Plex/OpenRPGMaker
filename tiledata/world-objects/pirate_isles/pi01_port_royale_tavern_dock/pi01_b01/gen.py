#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b01.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b01
Title: 부두 계류장 닻·권양기·화물크레인·보급통·선착장 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "pirate-isles.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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
# 1. pi-w01-dck-crn (3x4 = 48x64, formClass C)
# Timber harbour cargo crane gantry with iron pulley block, coiled hemp rope, and suspended rum crate.
# ---------------------------------------------------------------------------
def make_dck_crn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    sw = R["straw"]
    yl = R["yellow"]
    ch = R["cha"]
    rd = R["red"]

    # 3/4 Heavy cross-timber dock gantry base platform (x=3..26, y=47..59)
    c.poly([(5, 47), (24, 47), (26, 54), (3, 54)], cd[4])
    c.hline(5, 24, 47, cd[5])
    c.rect(3, 55, 26, 59, wd[3])
    c.hline(3, 26, 55, dw[2])
    c.hline(3, 26, 59, dw[1])
    # Plank seams and iron corner plates on base
    for px0 in (9, 15, 21):
        c.vline(px0, 48, 54, wd[3])
        c.vline(px0, 56, 58, dw[2])
    c.rect(3, 55, 6, 58, st[2])
    c.px(4, 56, st[4])
    c.rect(23, 55, 26, 58, st[2])
    c.px(24, 56, st[4])

    # Stone counterweight block on rear-left of crane platform (x=5..10, y=43..51)
    c.poly([(5, 43), (10, 43), (11, 46), (4, 46)], R["stone"][4])
    c.rect(4, 47, 11, 51, R["stone"][2])
    c.hline(4, 11, 47, R["stone"][5])
    c.hline(5, 10, 45, st[2])  # iron strap

    # Diagonal lower knee braces stabilizing main crane mast
    for d in range(8):
        c.hline(6 + d, 8 + d, 52 - d, wd[4])
        c.hline(17 + d, 19 + d, 45 + d, wd[3])

    # Main vertical oak mast column (x=12..17, y=5..54)
    c.rect(12, 5, 17, 54, wd[3])
    c.vline(12, 5, 54, cd[5])
    c.vline(13, 5, 54, wd[5])
    c.vline(16, 5, 54, wd[2])
    c.vline(17, 5, 54, dw[1])
    # Forged iron mast collar bands
    for by in (8, 19, 31, 44, 52):
        c.rect(12, by, 17, by + 1, kr[2])
        c.px(12, by, st[4])
        c.px(13, by, st[5])

    # Geared hand-winch drum mounted across mast middle (x=8..22, y=34..41)
    c.rect(9, 35, 20, 40, kr[2])
    # Wound hemp rope drum center
    for rx_c in range(11, 19):
        shade = 4 if rx_c % 2 == 0 else 3
        c.vline(rx_c, 35, 40, yl[shade])
        c.px(rx_c, 35, sw[5])
    # Iron gear wheel & crank handle on left
    c.ellipse(8.5, 37.5, 2, 3.5, st[3])
    c.vline(6, 33, 38, st[4])
    c.hline(4, 6, 33, cd[4])

    # Coiled golden hemp rope resting at front-right of gantry base (x=18..26, y=50..56)
    c.ellipse(22, 53, 4, 2.5, sw[3])
    c.ellipse(22, 52.5, 3, 1.8, yl[4])
    c.ellipse(22, 52.5, 1.4, 0.8, dw[2])

    # Diagonal timber knee brace supporting upper jib boom (x=17..29, y=12..25)
    for d in range(12):
        c.hline(17 + d, 19 + d, 24 - d, wd[4])
        c.px(17 + d, 23 - d, cd[5])

    # Projecting 3/4 jib boom arm extending upper-right (x=13..42, y=5..13)
    for x in range(14, 42):
        yb = 11 - (x - 14) // 5
        c.vline(x, yb, yb + 3, wd[4])
        c.px(x, yb, cd[5])
        c.px(x, yb + 3, dw[2])
    # Iron tie-rod chain from mast peak (15, 4) to jib tip (39, 7)
    c.rect(13, 3, 16, 5, st[3])
    c.px(14, 2, ch[6])
    c.line(16, 4, 38, 6, st[3])
    # Rope running from winch up along mast and jib to pulley
    c.line(18, 35, 18, 14, sw[4])
    c.line(18, 12, 37, 8, sw[4])

    # Iron jib head bracket & heavy pulley sheave block (x=35..41, y=7..19)
    c.rect(37, 6, 41, 10, kr[2])
    c.px(38, 7, st[5])
    c.vline(38, 10, 13, st[3])
    c.ellipse(38, 15.5, 2.6, 3.2, kr[2])
    c.ellipse(38, 15.5, 1.6, 2.0, st[4])
    c.px(38, 15, ch[6])  # brass axle pin

    # Taut vertical hoist rope & 4-way sling chains holding suspended rum crate
    c.vline(38, 19, 28, sw[4])
    c.vline(37, 19, 28, yl[3])
    c.rect(37, 28, 39, 30, st[4])  # forged iron cargo hook
    c.line(37, 30, 31, 35, sw[3])
    c.line(39, 30, 44, 35, sw[3])

    # Suspended 3/4 stenciled oak rum cargo crate hovering mid-air (x=29..45, y=34..49)
    c.poly([(31, 34), (43, 34), (45, 38), (29, 38)], cd[4])
    c.hline(31, 43, 34, cd[5])
    c.rect(29, 39, 45, 49, wd[4])
    c.frame(29, 39, 45, 49, wd[2])
    c.hline(29, 45, 39, cd[5])
    # Diagonal crate cross-batten & crimson rum stencil mark
    c.line(30, 40, 44, 48, cd[3])
    c.rect(35, 42, 39, 46, rd[2])
    c.px(37, 44, yl[4])
    # Rope cargo sling band around crate belly
    c.vline(33, 35, 49, yl[3])
    c.vline(41, 35, 49, yl[3])

    # Separate ground contact shadows: gantry base + hovering crate drop shadow below!
    c.shadow_under(3, 26, 60, 61, R["stone"][1])
    c.shadow_ellipse(37, 58, 6.5, 2.2, R["stone"][1])

    c.outline_silhouette(ink)
    c.px_if_opaque(38, 15, yl[5])
    c.px_if_opaque(14, 3, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-dck-anc (2x2 = 32x32, formClass B)
# Heavy forged iron galleon anchor with oak stock resting atop coiled rusty anchor chain on timber dock.
# ---------------------------------------------------------------------------
def make_dck_anc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    st = R["steel"]
    kr = R["kuro"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    ch = R["cha"]

    # Coiled rusty cast-iron anchor chain bed on lower dock (x=4..27, y=18..28)
    chain_loops = [
        (8, 25), (12, 26), (16, 26), (20, 25), (24, 23),
        (22, 20), (18, 20), (13, 21), (9, 22), (6, 24),
    ]
    for idx_l, (lx, ly) in enumerate(chain_loops):
        c.ellipse(lx, ly, 2.4, 1.6, kr[1])
        rim_col = ch[3] if idx_l % 3 == 0 else st[3]
        c.ellipse_ring(lx, ly, 2.0, 1.2, rim_col, 20)
        c.px(lx - 1, ly - 1, st[5] if idx_l % 2 == 0 else ch[4])

    # Forged iron anchor top ring shackle (cx=15.5, cy=5)
    c.ellipse_ring(15.5, 5, 3.0, 2.5, kr[2], 32)
    c.ellipse_ring(15.5, 4.8, 2.5, 2.0, st[4], 28)
    c.px(14, 3, st[6])

    # Heavy 3/4 iron-banded oak cross-stock (x=4..27, y=7..13) — slightly tapered ends
    c.poly([(5, 7), (26, 7), (27, 9), (4, 9)], cd[4])
    c.hline(6, 25, 7, cd[5])
    c.rect(4, 10, 27, 12, wd[3])
    c.hline(5, 26, 12, dw[1])
    # Tapered stock tips
    c.px(4, 7, None)
    c.px(27, 7, None)
    # Four forged iron stock bands
    for bx in (8, 12, 19, 23):
        c.rect(bx, 7, bx + 1, 12, kr[2])
        c.px(bx, 7, st[4])
        c.px(bx, 9, st[3])

    # Central heavy forged iron vertical shank (x=14..17, y=7..25)
    c.rect(14, 7, 17, 25, kr[2])
    c.vline(14, 7, 25, st[4])
    c.vline(15, 7, 25, st[3])
    c.vline(17, 7, 25, kr[1])
    # Rust patina speckles on shank
    c.px(15, 15, ch[4])
    c.px(16, 16, ch[3])
    c.px(15, 21, ch[3])

    # Sweeping curved crown & twin broad anchor arms + triangular flukes (x=4..27, y=17..27)
    for dx in range(-10, 11):
        ay = int(round(25 - (dx * dx) * 0.065))
        c.vline(15 + dx, ay, ay + 2, kr[2])
        c.px(15 + dx, ay, st[4] if dx <= 2 else st[3])
        if abs(dx) in (5, 6):
            c.px(15 + dx, ay + 1, ch[4])  # rust patch

    # Left broad triangular iron fluke palm (x=4..9, y=15..20)
    c.poly([(4, 15), (9, 17), (7, 21), (4, 19)], st[3])
    c.line(4, 15, 8, 17, st[5])
    c.px(5, 16, st[6])

    # Right broad triangular iron fluke palm (x=22..27, y=15..20)
    c.poly([(27, 15), (22, 17), (24, 21), (27, 19)], kr[3])
    c.line(22, 17, 27, 15, st[4])
    c.px(25, 18, ch[4])

    # Crown diamond reinforcing boss at bottom center (x=13..18, y=24..27)
    c.poly([(15.5, 23), (18, 25.5), (15.5, 28), (13, 25.5)], st[3])
    c.px(15, 24, st[5])

    c.shadow_under(5, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(14, 3, st[6])
    c.px_if_opaque(5, 16, st[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-dck-cap (2x2 = 32x32, formClass B)
# Heavy vertical oak maritime capstan winch wound with thick braided mooring hawser and removable bars.
# ---------------------------------------------------------------------------
def make_dck_cap() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    sw = R["straw"]
    yl = R["yellow"]
    rt = R["rooftile"]

    # Bolted iron ratchet pawl-ring base plate on dock (cx=15.5, cy=25)
    c.ellipse(15.5, 25, 9.5, 4.0, kr[2])
    c.ellipse(15.5, 24.5, 8.5, 3.3, st[2])
    # Ratchet teeth notches & iron pawls around base ring
    for ang_i in range(0, 12):
        ang = 2.0 * math.pi * ang_i / 12.0
        tx = int(round(15.5 + 7.5 * math.cos(ang)))
        ty = int(round(24.8 + 2.8 * math.sin(ang)))
        c.px(tx, ty, st[4] if ty <= 25 else kr[1])

    # Trailing braided hawser rope leading off front-right from drum bottom
    c.line(19, 23, 28, 26, sw[3])
    c.line(19, 22, 28, 25, yl[4])
    c.px(29, 26, sw[4])

    # Flared vertical ribbed oak capstan barrel (x=10..21, y=10..24)
    for y in range(11, 25):
        flare = 1 if y >= 22 else 0
        c.hline(10 - flare, 21 + flare, y, wd[3])
        c.px(10 - flare, y, cd[4])
        c.px(12, y, wd[5])
        c.px(15, y, dw[2])
        c.px(18, y, wd[2])
        c.px(21 + flare, y, dw[1])

    # Four thick turns of braided golden mooring hawser wound around waist (y=15..21)
    for ry in (15, 17, 19, 21):
        c.hline(9, 22, ry, yl[3])
        c.hline(10, 17, ry, yl[4])
        c.hline(10, 21, ry + 1, sw[2])
        for rx_twist in range(10, 22, 3):
            c.px(rx_twist, ry, sw[5])

    # Four removable oak capstan push-bars radiating in 3/4 X-perspective
    # Back two bars drawn before drumhead cap
    c.line(3, 6, 12, 9, cd[4])
    c.line(3, 7, 12, 10, wd[3])
    c.line(28, 6, 19, 9, cd[4])
    c.line(28, 7, 19, 10, wd[2])
    c.px(2, 6, rt[5])  # brass bar ferrule
    c.px(29, 6, rt[4])

    # Circular 3/4 oak drumhead top crown (cx=15.5, cy=10)
    c.ellipse(15.5, 10.5, 7.2, 3.4, dw[2])
    c.ellipse(15.5, 9.5, 7.2, 3.2, wd[4])
    c.ellipse(15.0, 9.2, 5.8, 2.4, cd[5])
    # Square bar socket mortises around drumhead rim
    for sx in (10, 13, 18, 20):
        c.px(sx, 11, dw[0])
    # Gleaming brass center cap plate on top of drumhead
    c.ellipse(15.5, 9.2, 2.6, 1.3, rt[4])
    c.hline(14, 16, 9, rt[5])

    # Front two projecting capstan push-bars (drawn in front of drumhead)
    c.line(11, 11, 2, 15, cd[5])
    c.line(11, 12, 2, 16, wd[3])
    c.line(20, 11, 29, 15, cd[4])
    c.line(20, 12, 29, 16, wd[2])
    c.px(2, 15, rt[5])
    c.px(29, 15, rt[4])

    c.shadow_under(6, 25, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(15, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-dck-bol (2x2 = 32x32, formClass B)
# Twin tar-weathered wooden harbor mooring bollards looped with figure-eight coiled ship rope.
# ---------------------------------------------------------------------------
def make_dck_bol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    sw = R["straw"]
    yl = R["yellow"]
    ms = R["moss"]

    # Heavy bolted timber dock curb beam at base (x=3..28, y=22..28)
    c.poly([(5, 21), (27, 21), (28, 24), (3, 24)], wd[4])
    c.hline(5, 27, 21, cd[4])
    c.rect(3, 25, 28, 28, dw[2])
    c.hline(3, 28, 25, wd[2])
    # Damp sea-moss flecks and iron bolt heads on dock sill
    for bx in (6, 15, 25):
        c.px(bx, 26, st[4])
    c.px(11, 27, ms[2])
    c.px(12, 27, ms[3])
    c.px(21, 27, ms[2])

    def draw_post(cx: int, y_top: int, y_bot: int) -> None:
        # Cylindrical tarred lower bollard post + iron neck collar + mushroom cap
        for y in range(y_top + 3, y_bot + 1):
            tar_low = y >= y_bot - 3
            c.hline(cx - 3, cx + 3, y, dw[1] if tar_low else wd[3])
            c.px(cx - 3, y, dw[3] if tar_low else cd[4])
            c.px(cx - 2, y, dw[4] if tar_low else wd[4])
            c.px(cx + 2, y, dw[1] if tar_low else dw[2])
            c.px(cx + 3, y, dw[0])
        # Forged iron collar band under cap
        c.hline(cx - 3, cx + 3, y_top + 4, kr[2])
        c.px(cx - 2, y_top + 4, st[4])
        # Flared 3/4 mushroom cap head
        c.ellipse(cx, y_top + 2, 4.2, 2.2, wd[3])
        c.ellipse(cx, y_top + 1, 4.0, 1.9, cd[4])
        c.ellipse(cx - 0.8, y_top + 0.8, 2.5, 1.1, cd[5])

    # Left & right twin mooring bollards
    draw_post(10, 7, 23)
    draw_post(21, 8, 23)

    # Thick figure-eight braided hemp hawser looped around both bollards (y=13..20)
    # Crossing X strands between posts
    c.line(7, 15, 24, 19, sw[3])
    c.line(7, 14, 24, 18, yl[4])
    c.line(7, 19, 24, 15, sw[2])
    c.line(7, 18, 24, 14, yl[3])
    # Front wrap turns hugging left and right bollard waists
    for ry in (14, 16, 18):
        c.hline(6, 13, ry, yl[4] if ry != 18 else sw[3])
        c.px(6, ry, sw[5])
        c.hline(18, 25, ry + 1, yl[3] if ry != 18 else sw[2])
        c.px(18, ry + 1, yl[4])

    # Taut ship mooring line trailing off lower-left edge + coiled tail on lower-right
    c.line(7, 19, 2, 23, yl[4])
    c.line(7, 20, 2, 24, sw[3])
    c.ellipse(24, 23.5, 3.5, 1.8, sw[3])
    c.ellipse(24, 23.2, 2.5, 1.2, yl[4])

    c.shadow_under(3, 28, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-dck-crt (3x2 = 48x32, formClass B)
# Stacked pirate port cargo cluster of stenciled oak crates, bound spice sacks, and hooped rum barrels.
# ---------------------------------------------------------------------------
def make_dck_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["steel"]
    kr = R["kuro"]
    cr = R["cream"]
    sw = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    ch = R["cha"]

    # 1) Back-left large stenciled oak cargo crate (x=4..22, y=8..26)
    c.poly([(6, 8), (20, 8), (22, 13), (4, 13)], cd[4])
    c.hline(6, 20, 8, cd[5])
    c.rect(4, 14, 22, 26, wd[4])
    c.frame(4, 14, 22, 26, wd[2])
    c.hline(5, 21, 14, cd[5])
    # Plank seams + diagonal batten + iron corner brackets
    c.hline(5, 21, 18, wd[2])
    c.hline(5, 21, 22, wd[2])
    c.line(5, 15, 21, 25, cd[3])
    for bx, by in ((4, 14), (21, 14), (4, 25), (21, 25)):
        c.rect(bx, by, bx + 1, by + 1, kr[2])
    # Stenciled black-ink skull/anchor mark on crate
    c.rect(10, 17, 14, 20, dw[1])
    c.px(12, 18, cr[4])

    # 2) Upper-middle smaller smuggling tea/spice box perched atop (x=15..28, y=3..14)
    c.poly([(17, 3), (27, 3), (28, 7), (15, 7)], fw[4])
    c.hline(17, 27, 3, fw[5])
    c.rect(15, 8, 28, 14, fw[3])
    c.frame(15, 8, 28, 14, wd[2])
    c.rect(19, 10, 23, 12, rd[3])  # crimson wax/stencil stamp
    c.px(21, 11, yl[4])

    # 3) Right: Standing iron-hooped oak rum hogshead barrel (x=30..43, y=8..27)
    for y in range(11, 27):
        bulge = 1 if 14 <= y <= 23 else 0
        x0, x1 = 31 - bulge, 42 + bulge
        c.hline(x0, x1, y, ch[4])
        c.px(x0, y, ch[5])
        c.px(x0 + 2, y, ch[6])
        c.px(36, y, wd[3])  # stave seam
        c.px(39, y, ch[3])
        c.px(x1, y, dw[2])
    # Iron barrel hoops
    for hy in (13, 18, 23):
        bulge = 1 if 14 <= hy <= 23 else 0
        c.hline(31 - bulge, 42 + bulge, hy, kr[2])
        c.hline(32 - bulge, 36, hy, st[4])
    # Elliptical 3/4 oak barrel head with cork bung
    c.ellipse(36.5, 10.5, 5.8, 2.5, wd[3])
    c.ellipse(36.5, 10.2, 4.8, 1.9, cd[4])
    c.rect(35, 9, 36, 10, rd[3])  # red wax-sealed bung

    # 4) Foreground-center: Twin plump roped burlap spice/sugar sacks (x=16..34, y=16..28)
    for sx, sy, s_tie in ((21, 22, rd[3]), (29, 23, yl[4])):
        c.ellipse(sx, sy + 1, 5.2, 4.8, sw[2])
        c.ellipse(sx - 1, sy, 4.0, 3.6, cr[3])
        c.ellipse(sx - 1.5, sy - 1, 2.5, 2.2, cr[4])
        # Tied sack neck ear & twine
        c.rect(sx - 2, sy - 5, sx + 1, sy - 4, cr[4])
        c.hline(sx - 2, sx + 1, sy - 3, s_tie)
        # Rope net lashing across sacks
        c.line(sx - 3, sy - 1, sx + 3, sy + 3, sw[4])

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-dck-lnt (2x3 = 32x48, formClass B)
# Weathered timber pier lamppost with iron bracket suspending a glowing warm brass storm lantern.
# ---------------------------------------------------------------------------
def make_dck_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    sw = R["straw"]
    ms = R["moss"]

    # Heavy bolted timber pier collar plinth at base (x=4..15, y=37..44)
    c.poly([(5, 36), (14, 36), (15, 39), (4, 39)], wd[4])
    c.rect(4, 40, 15, 44, dw[2])
    c.hline(4, 15, 40, wd[3])
    # Barnacles & damp green pier moss around base
    for mx, my in ((5, 42), (6, 43), (12, 43), (13, 42), (8, 44)):
        c.px(mx, my, ms[2] if (mx + my) % 2 == 0 else ms[4])
    c.px(7, 43, R["cream"][4])  # pale barnacle

    # Tall weathered square timber pier post (x=7..12, y=6..38)
    c.rect(7, 6, 12, 38, wd[3])
    c.vline(7, 6, 38, cd[5])
    c.vline(8, 6, 38, wd[4])
    c.vline(11, 6, 38, dw[2])
    c.vline(12, 6, 38, dw[1])
    # Coiled hemp rope lashing wrapped around mid-lower post (y=31..35)
    for ry in range(31, 36):
        c.hline(6, 13, ry, yl[3] if ry % 2 == 0 else sw[3])
        c.px(7, ry, yl[4])
    # Post cap pyramid & iron collar bands
    c.poly([(6, 6), (13, 6), (11, 4), (8, 4)], cd[5])
    c.hline(7, 12, 10, kr[2])
    c.hline(7, 12, 18, kr[2])

    # Wrought-iron gallows bracket arm & diagonal scroll brace (x=13..25, y=8..18)
    c.hline(13, 25, 9, kr[2])
    c.hline(13, 24, 8, st[4])
    c.line(13, 17, 21, 9, kr[3])
    c.line(13, 16, 20, 9, st[4])
    c.ellipse_ring(16, 12, 1.6, 1.6, st[3], 16)
    c.px(25, 7, rt[5])  # iron/brass tip finial

    # Iron suspension chain (x=23, y=10..14)
    c.vline(23, 10, 14, st[3])

    # Suspended gleaming brass storm lantern (x=19..27, y=15..29)
    # Brass top ring & domed chimney hood
    c.px(23, 14, rt[5])
    c.poly([(20, 18), (26, 18), (25, 15), (21, 15)], ch[5])
    c.hline(19, 27, 18, rt[5])
    c.hline(21, 23, 16, rt[6])
    # Glowing amber glass lantern chamber (x=20..26, y=19..26)
    c.rect(20, 19, 26, 26, og[3])
    c.rect(21, 20, 25, 25, og[4])
    c.rect(22, 21, 24, 24, yl[4])
    # Brass corner mullions & protective wire guard
    c.vline(20, 19, 26, ch[5])
    c.vline(26, 19, 26, ch[3])
    c.hline(20, 26, 23, ch[4])
    # Flared brass oil reservoir base + bottom finial drop
    c.hline(19, 27, 27, ch[5])
    c.hline(20, 26, 28, ch[4])
    c.px(23, 29, rt[5])

    # Soft ground shadow under post + faint lantern overhang cue
    c.shadow_under(4, 16, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing storm-lantern flame core & warm brass highlights
    c.px_if_opaque(23, 22, R["white"][6])
    c.px_if_opaque(23, 23, yl[5])
    c.px_if_opaque(22, 22, yl[5])
    c.px_if_opaque(24, 22, og[5])
    c.px_if_opaque(21, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-dck-skf (3x2 = 48x32, formClass B)
# Clinker-built wooden harbor rowboat skiff moored with wooden oars, bailer bucket, and coiled line.
# ---------------------------------------------------------------------------
def make_dck_skf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    mp = R["maple"]
    sw = R["straw"]
    yl = R["yellow"]
    rt = R["rooftile"]
    gl = R["glass"]
    st = R["steel"]

    # 3/4 Clinker rowboat hull: pointed bow at left (x=3, y=14), flat angled transom at right (x=43)
    # 1) Upper interior cavity & gunwale outline (y=7..19)
    gunwale_top = [
        (3, 14), (9, 9), (18, 7), (31, 7), (41, 8),
        (43, 16), (34, 19), (20, 19), (10, 18),
    ]
    c.poly(gunwale_top, dw[2])

    # Interior floor planks & curved ribs inside open skiff hull
    inner_cavity = [
        (6, 14), (11, 10), (19, 9), (31, 9), (40, 10),
        (41, 15), (33, 17), (19, 17), (11, 16),
    ]
    c.poly(inner_cavity, wd[2])
    for rx_rib in range(11, 39, 4):
        c.vline(rx_rib, 9, 17, dw[1])

    # Bow deck triangle & brass mooring ring + trailing bow painter rope
    c.poly([(3, 14), (10, 9), (10, 17)], cd[4])
    c.px(4, 14, rt[5])  # brass bow ring
    c.line(3, 15, 2, 20, sw[4])

    # Coiled golden bow mooring line resting on bow grating (x=10..14, y=12..15)
    c.ellipse(12, 13.5, 2.2, 1.5, yl[4])
    c.px(12, 13, sw[3])

    # Two transverse wooden rowing thwarts (benches) + stern seat
    c.rect(17, 8, 20, 18, cd[4])
    c.vline(17, 8, 18, cd[5])
    c.rect(29, 8, 32, 18, cd[4])
    c.vline(29, 8, 18, cd[5])
    c.poly([(38, 9), (41, 9), (42, 16), (38, 16)], cd[3])

    # Small oak bailer bucket with seawater glint on skiff floor (x=23..26, y=13..16)
    c.rect(23, 13, 26, 16, fw[3])
    c.hline(23, 26, 14, st[3])
    c.hline(24, 25, 13, gl[5])

    # Pair of wooden rowboat oars stowed lengthwise across thwarts (x=13..39, y=10..15)
    c.line(13, 11, 38, 10, cd[5])
    c.rect(33, 9, 39, 11, fw[5])  # upper oar paddle blade
    c.px(22, 11, mp[3])  # leather oarlock collar
    c.line(14, 14, 39, 15, cd[4])
    c.rect(13, 13, 18, 15, fw[4])  # lower oar paddle blade (reversed)

    # 2) Exterior clinker-built overlapping hull strakes (front elevation y=16..26)
    for x in range(4, 44):
        # Compute upper front gunwale y and lower keel curve y
        if x < 11:
            t = (x - 4) / 7.0
            y_gun = int(round(15 + 3 * t))
            y_keel = int(round(17 + 8 * t))
        elif x <= 34:
            y_gun = 19
            y_keel = 26
        else:
            t = (x - 34) / 9.0
            y_gun = int(round(19 - 3 * t))
            y_keel = int(round(26 - 3 * t))
        for y in range(y_gun, y_keel + 1):
            dy = y - y_gun
            if dy == 0:
                col = cd[5]  # sunlit gunwale rub-rail
            elif y >= y_keel - 1:
                col = mp[2] if x > 28 else mp[3]  # crimson anti-fouling lower hull
            elif dy % 2 == 1:
                col = wd[4] if x < 30 else wd[3]
            else:
                col = wd[2] if x > 30 else wd[3]
            c.px(x, y, col)

    # Flat angled stern transom face on right (x=41..44, y=9..23)
    c.poly([(41, 9), (44, 11), (44, 21), (41, 23)], dw[2])
    c.vline(43, 12, 22, wd[2])  # rudder pintle iron

    # Upper rear gunwale rim highlight
    c.line(4, 13, 10, 9, cd[5])
    c.hline(11, 39, 7, cd[5])

    c.shadow_under(8, 42, 27, 28, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(4, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-dck-scl (2x2 = 32x32, formClass B)
# Heavy wooden wharf cargo tripod supporting a dangling brass beam scale weighing bullion sacks.
# ---------------------------------------------------------------------------
def make_dck_scl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    rt = R["rooftile"]
    yl = R["yellow"]
    cr = R["cream"]
    sw = R["straw"]
    rd = R["red"]

    # Rear third tripod leg (darker for 3/4 depth, x=15..16, y=5..24)
    c.vline(15, 5, 24, wd[2])
    c.vline(16, 5, 24, dw[2])

    # Left & right heavy timber sheerlegs tripod poles meeting at apex (15, 4)
    for d in range(25):
        xl = 14 - int(d * 0.42)
        xr = 17 + int(d * 0.42)
        y = 4 + d
        c.px(xl, y, cd[5])
        c.px(xl + 1, y, wd[4])
        c.px(xr - 1, y, wd[3])
        c.px(xr, y, dw[2])

    # Rope & iron shackle lashing at tripod apex (x=13..18, y=3..6)
    c.rect(13, 3, 18, 5, sw[4])
    c.hline(14, 17, 4, yl[4])
    c.vline(15, 6, 9, st[4])  # iron swivel hook

    # Gleaming brass cargo balance beam (slightly tilted under heavy bullion, y=9..11)
    c.line(7, 10, 24, 9, rt[5])
    c.line(7, 11, 24, 10, rt[3])
    c.rect(15, 8, 16, 11, rt[6])  # central brass pointer housing

    # Left pan: Twin iron chains suspending wooden cargo platform with bullion & doubloon sacks
    c.line(7, 11, 5, 19, st[3])
    c.line(8, 11, 12, 19, st[3])
    c.hline(4, 13, 20, wd[4])
    c.hline(4, 13, 21, dw[2])
    # Plump bullion sack + open pouch spilling gold doubloons on left pan
    c.ellipse(7.5, 17.5, 2.8, 2.5, cr[3])
    c.ellipse(7.0, 17.0, 1.8, 1.6, cr[5])
    c.hline(6, 8, 15, rd[3])  # red bullion seal tie
    c.ellipse(11, 18.5, 2.0, 1.5, sw[3])
    c.px(10, 18, rt[5])
    c.px(11, 17, yl[5])

    # Right pan: Twin chains suspending brass pan with dark cast-iron cargo weights
    c.line(23, 10, 20, 17, st[3])
    c.line(24, 10, 26, 17, st[3])
    c.ellipse(23.2, 18.5, 3.6, 1.4, rt[4])
    # Octagonal cast-iron 50lb weight block + smaller brass weight
    c.rect(21, 15, 24, 18, kr[2])
    c.hline(21, 23, 15, st[4])
    c.px(22, 14, st[5])  # iron weight ring
    c.rect(25, 16, 26, 18, rt[5])

    c.shadow_under(3, 8, 29, 29, R["stone"][1])
    c.shadow_under(23, 28, 29, 29, R["stone"][1])
    c.shadow_ellipse(15.5, 26, 7, 2, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(15, 9, R["white"][6])
    c.px_if_opaque(11, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-dck-bel (2x3 = 32x48, formClass B)
# Barnacle-flecked timber harbor bell post holding a gleaming brass fog bell with knotted pull-rope.
# ---------------------------------------------------------------------------
def make_dck_bel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    sw = R["straw"]
    ms = R["moss"]
    tl = R["teal"]

    # Timber dock plinth base encrusted with barnacles & green sea moss (x=4..20, y=38..44)
    c.poly([(5, 37), (18, 37), (20, 40), (4, 40)], wd[4])
    c.rect(4, 41, 20, 44, dw[2])
    c.hline(4, 20, 41, wd[3])
    for bx, by, col_b in (
        (5, 42, ms[3]), (6, 43, R["cream"][4]), (8, 43, ms[2]),
        (14, 42, R["cream"][3]), (16, 43, ms[3]), (17, 42, ms[4]),
    ):
        c.px(bx, by, col_b)

    # Sturdy vertical oak belfry main post on left (x=7..12, y=8..39)
    c.rect(7, 8, 12, 39, wd[3])
    c.vline(7, 8, 39, cd[5])
    c.vline(8, 8, 39, wd[4])
    c.vline(11, 8, 39, dw[2])
    c.vline(12, 8, 39, dw[1])
    # Barnacle cluster climbing lower post
    c.px(8, 35, R["cream"][4])
    c.px(9, 36, ms[3])
    c.px(11, 34, R["cream"][3])

    # Cantilevered upper oak cross-arm & diagonal timber knee brace (x=12..25, y=8..18)
    c.rect(12, 8, 25, 11, wd[4])
    c.hline(12, 25, 8, cd[5])
    for d in range(6):
        c.hline(13 + d, 14 + d, 16 - d, wd[3])

    # Small pitched weathered-copper / dark-wood protective belfry hood roof (x=5..27, y=3..8)
    c.poly([(7, 3), (24, 3), (27, 7), (5, 7)], wd[4])
    c.hline(7, 24, 3, cd[5])
    c.hline(5, 27, 7, dw[2])
    # Subtle verdigris sea-patina flecks on belfry roof
    c.px(11, 5, tl[3])
    c.px(19, 5, tl[2])
    c.px(20, 6, tl[3])

    # Forged iron bell yoke bracket (x=17..21, y=11..14)
    c.rect(18, 11, 20, 13, kr[2])
    c.hline(17, 21, 13, st[4])

    # Gleaming flared bronze/brass harbor fog bell (cx=19, y=14..25)
    bell_rows = [
        (14, 2), (15, 3), (16, 3), (17, 4), (18, 4), (19, 4),
        (20, 4), (21, 5), (22, 5), (23, 6), (24, 7),
    ]
    for by, hw in bell_rows:
        for dx in range(-hw, hw + 1):
            x = 19 + dx
            if dx <= -hw // 2:
                col = rt[6] if by < 20 else rt[5]
            elif dx <= 1:
                col = rt[5] if by != 21 else ch[6]
            elif dx < hw - 1:
                col = ch[5]
            else:
                col = ch[3]
            c.px(x, by, col)
    # Engraved sound-bow rim & dark interior shadow under bell lip
    c.hline(13, 25, 23, og[4])
    c.hline(12, 26, 25, ch[3])
    c.hline(14, 24, 25, dw[1])

    # Iron bell clapper ball & knotted hemp pull-rope dangling down (x=19..21, y=26..38)
    c.rect(18, 26, 20, 27, kr[2])
    c.px(18, 26, st[4])
    for ry in range(28, 37):
        rx = 19 if ry < 33 else 20
        c.px(rx, ry, yl[4] if ry % 2 == 0 else sw[4])
    # Monkey's-fist rope knot at bottom of pull cord
    c.rect(19, 37, 21, 38, sw[5])
    c.px(20, 38, yl[3])

    c.shadow_under(4, 21, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gleaming brass specular highlights on fog bell
    c.px_if_opaque(17, 16, R["white"][6])
    c.px_if_opaque(17, 17, yl[5])
    c.px_if_opaque(16, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-dck-net (3x2 = 48x32, formClass B, decal=True)
# Flat sun-dried knotted fishing net with cork floats and rope coils spread over dock planks.
# ---------------------------------------------------------------------------
def make_dck_net() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sw = R["straw"]
    yl = R["yellow"]
    cd = R["cedar"]
    wd = R["wood"]
    ak = R["aka"]
    st = R["steel"]
    fl = R["foliage"]
    ms = R["moss"]
    cr = R["cream"]

    # Organic spread-out coastal fishing net footprint (FLAT FLOOR DECAL — zero box outline/shadow)
    def in_net(x: int, y: int) -> bool:
        dx = (x - 21.0) / 17.5
        dy = (y - 15.5) / 11.0
        pinch = 0.14 * math.sin(x * 0.35) + 0.10 * math.cos(y * 0.45)
        return (dx * dx + dy * dy + pinch) <= 1.0

    # Diagonal diamond twine mesh across flat net spread
    for y in range(3, 28):
        for x in range(4, 40):
            if not in_net(x, y):
                continue
            d1 = (x + y) % 4
            d2 = (x - y) % 4
            if d1 == 0 and d2 == 0:
                c.px(x, y, sw[4])  # twine knot
            elif d1 == 0 or d2 == 0:
                c.px(x, y, sw[2] if (x + y) % 3 == 0 else cd[3])
            elif (x * 5 + y * 3) % 19 == 0:
                # Subtle damp dock stain / frayed twine fiber under mesh
                c.px(x, y, wd[2])

    # Braided headline border rope tracing upper & left scalloped edge + cork floats
    upper_pts = [
        (6, 15), (8, 10), (13, 6), (19, 5), (25, 6), (31, 6), (36, 9), (38, 13),
    ]
    for i in range(len(upper_pts) - 1):
        x0, y0 = upper_pts[i]
        x1, y1 = upper_pts[i + 1]
        c.line(x0, y0, x1, y1, sw[4])
    # Lower lead-line border rope + small lead sinker weights
    lower_pts = [
        (6, 16), (9, 22), (15, 25), (22, 26), (29, 25), (35, 22),
    ]
    for i in range(len(lower_pts) - 1):
        x0, y0 = lower_pts[i]
        x1, y1 = lower_pts[i + 1]
        c.line(x0, y0, x1, y1, cd[3])

    # Warm tan/terracotta cork floats strung along upper headline
    for fx, fy in ((9, 9), (15, 5), (22, 5), (29, 6), (35, 8)):
        c.rect(fx - 1, fy - 1, fx + 1, fy + 1, ak[4])
        c.px(fx - 1, fy - 1, ak[6])
        c.px(fx + 1, fy + 1, wd[2])

    # Small lead sinkers along lower edge
    for lx, ly in ((12, 24), (19, 26), (26, 25)):
        c.rect(lx, ly, lx + 1, ly + 1, st[3])
        c.px(lx, ly, st[5])

    # Tangled dark-green sea kelp / seaweed strands caught in the net
    kelp_paths = [
        [(13, 12), (15, 13), (17, 15), (16, 17), (18, 18)],
        [(24, 14), (26, 15), (27, 17), (25, 19), (27, 20)],
        [(10, 18), (12, 19), (13, 21)],
    ]
    for kp in kelp_paths:
        for i in range(len(kp) - 1):
            c.line(kp[i][0], kp[i][1], kp[i + 1][0], kp[i + 1][1], fl[2])
        c.px(kp[0][0], kp[0][1], ms[4])
        c.px(kp[-1][0], kp[-1][1], fl[4])

    # Small trapped pale seashell & coral starfish fleck on net
    c.rect(20, 12, 21, 13, cr[5])
    c.px(20, 12, cr[6])
    c.px(29, 13, R["brick"][5])
    c.px(28, 14, R["brick"][4])
    c.px(30, 14, R["brick"][4])

    # Flat Flemish-coiled golden hemp rope spiral at lower-right corner (x=33..44, y=16..26)
    c.ellipse(38.5, 21, 5.2, 4.0, wd[2])
    c.ellipse_ring(38.5, 21, 4.5, 3.3, sw[3], 40)
    c.ellipse_ring(38.5, 21, 3.2, 2.3, yl[4], 32)
    c.ellipse_ring(38.5, 21, 1.8, 1.2, sw[4], 20)
    c.px(38, 21, yl[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-dck-crn", 3, 4, "Class C", make_dck_crn),
    ("pi-w01-dck-anc", 2, 2, "Class B", make_dck_anc),
    ("pi-w01-dck-cap", 2, 2, "Class B", make_dck_cap),
    ("pi-w01-dck-bol", 2, 2, "Class B", make_dck_bol),
    ("pi-w01-dck-crt", 3, 2, "Class B", make_dck_crt),
    ("pi-w01-dck-lnt", 2, 3, "Class B", make_dck_lnt),
    ("pi-w01-dck-skf", 3, 2, "Class B", make_dck_skf),
    ("pi-w01-dck-scl", 2, 2, "Class B", make_dck_scl),
    ("pi-w01-dck-bel", 2, 3, "Class B", make_dck_bel),
    ("pi-w01-dck-net", 3, 2, "Class B (decal)", make_dck_net),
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
    cell_w, cell_h = 320, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (13, 23, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b01 Harbor Crane, Anchor & Dock Props (4x QA | pirate-isles.json)",
        fill=(235, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 62, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 86, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 86, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 60, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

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

    verify_against_catalog("pi01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
