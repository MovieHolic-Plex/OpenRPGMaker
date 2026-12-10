#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b02.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b02
Title: 의료실·바이탈 병상·수술 로봇·약제함 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light; Class C flat decal)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def oct_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        fill_col: RGBA | None,
        border_col: RGBA | None = None,
    ) -> None:
        """Chamfered octagonal region with clean 1px 45-degree diagonal outline."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                if dx + dy < cut:
                    continue
                is_edge = dx == 0 or dy == 0 or dx + dy == cut
                if is_edge and border_col is not None:
                    self.px(x, y, border_col)
                elif fill_col is not None:
                    self.px(x, y, fill_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Integer Bresenham line."""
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA, cut: int = 1) -> None:
        """Draw chamfered contact shadow only where pixels are currently transparent."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                if dx + dy >= cut and 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w01-med-biobed (3x2 = 48x32, Class A)
# Porcelain-white sci-fi medical biobed with glowing holographic vitals arch
# over the headrest.
# ---------------------------------------------------------------------------
def make_med_biobed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_under(6, 45, 27, 30, asp[0], cut=2)
    c.shadow_under(8, 44, 29, 30, asp[1], cut=1)

    # Recessed titanium dual-pedestal base (x=9..39, y=23..28)
    c.oct_rect(9, 23, 39, 28, 2, stl[2], stl[0])
    c.hline(11, 37, 24, stl[1])
    # Hydraulic column legs + glowing cyan under-bed deck strip
    c.rect(12, 24, 17, 27, stl[3])
    c.rect(31, 24, 36, 27, stl[3])
    c.hline(13, 16, 25, stl[4])
    c.hline(32, 35, 25, stl[4])
    c.hline(12, 36, 27, tea[4])
    for gx in (15, 21, 27, 33):
        c.px(gx, 27, gls[6])

    # Rear leg of the headrest vitals arch (x=4..15, y=2..11)
    c.oct_rect(3, 2, 16, 11, 2, wht[4], til[1])
    c.oct_rect(4, 3, 15, 7, 1, wht[5], None)
    c.hline(5, 14, 3, wht[6])
    c.hline(6, 13, 5, tea[4])  # top emitter strip

    # Sculpted contoured biobed hull:
    # Front elevation skirt (x=3..44, y=16..24) with tapered foot end
    c.oct_rect(3, 15, 44, 24, 3, wht[3], til[1])
    c.rect(5, 18, 42, 22, wht[4])
    c.hline(6, 41, 18, wht[5])
    c.hline(6, 41, 23, wht[2])

    # Top 3/4 bed plane (x=3..44, y=9..18 -> 10px visible top plane, ~33% height)
    c.oct_rect(3, 9, 44, 18, 3, wht[5], til[2])
    c.hline(6, 41, 10, wht[6])
    c.hline(6, 41, 17, wht[6])  # crisp sunlit front porcelain lip

    # Contoured sterile cyan-coolwhite gel mattress inset (x=6..41, y=10..16)
    c.oct_rect(6, 10, 41, 16, 2, cwh[4], cwh[1])
    c.rect(8, 11, 39, 14, cwh[5])
    c.hline(9, 38, 11, gls[6])
    # Anatomical mattress quilt seams
    for sx in (19, 29, 36):
        c.vline(sx, 11, 15, cwh[3])
        c.vline(sx + 1, 11, 14, wht[6])

    # Raised ergonomic head bolster pillow on left (x=7..14, y=11..15)
    c.oct_rect(7, 11, 14, 15, 1, wht[6], cwh[2])
    c.hline(8, 13, 14, cwh[4])

    # Mid-bed biometric scanner belt arching across mattress (x=23..26, y=10..17)
    c.rect(23, 10, 26, 17, stl[3])
    c.vline(24, 10, 17, wht[5])
    c.vline(25, 11, 16, tea[4])
    c.px(25, 13, gls[6])

    # Front hull instrumentation: recessed vitals mini-console, medical cross & ports
    c.rect(17, 19, 28, 22, stl[1])
    c.hline(18, 23, 20, grn[5])
    c.hline(18, 21, 21, tea[4])
    c.px(25, 20, ora[4])
    c.px(27, 20, gls[6])
    # Teal medical cross badge on front right skirt (x=33..37, y=19..22)
    c.hline(33, 37, 20, tea[4])
    c.vline(35, 19, 22, tea[4])
    c.px(35, 20, wht[6])
    # Oxygen / IV hose couplers on front left skirt
    c.rect(8, 20, 12, 22, stl[2])
    c.px(9, 21, tea[5])
    c.px(11, 21, gls[5])

    # Front pillar of the headrest arch + floating holographic vitals projection
    c.oct_rect(2, 5, 6, 19, 1, wht[5], til[1])
    c.vline(3, 6, 18, wht[6])
    c.vline(4, 7, 16, tea[4])
    c.px(4, 8, gls[6])

    # Glowing Holographic Vitals Display projected over headrest (x=7..21, y=4..12)
    c.oct_rect(7, 4, 21, 12, 1, gls[2], tea[3])
    c.rect(8, 5, 20, 11, gls[1])
    # Corner holo-brackets
    for bx, by in [(7, 5), (8, 4), (20, 4), (21, 5), (7, 11), (8, 12), (20, 12), (21, 11)]:
        c.px(bx, by, gls[6])
    # Crisp green/cyan ECG pulse spike + telemetry bars
    c.hline(9, 11, 9, tea[4])
    c.line(11, 9, 12, 6, grn[5])
    c.line(12, 6, 13, 10, grn[5])
    c.line(13, 10, 14, 8, tea[5])
    c.hline(14, 16, 8, tea[4])
    c.px(12, 6, wht[6])
    # Vitals bar readout on right side of holo-screen
    c.hline(17, 19, 6, gls[6])
    c.hline(17, 18, 8, tea[5])
    c.hline(17, 19, 10, ora[4])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-med-autodoc (3x3 = 48x48, Class A)
# Enclosed transparent surgical pod fitted with articulated white-and-cyan
# robotic medical arms.
# ---------------------------------------------------------------------------
def make_med_autodoc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    blu = R["blue"]
    red = R["red"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(5, 45, 42, 46, asp[0], cut=3)
    c.shadow_under(7, 44, 44, 46, asp[1], cut=2)

    # Heavy sculpted pod lower hull (x=3..44, y=28..44)
    c.oct_rect(3, 28, 44, 44, 3, wht[3], til[1])
    # Titanium floor docking plinth (y=41..43)
    c.rect(6, 41, 41, 43, stl[2])
    c.hline(8, 39, 41, stl[4])
    c.hline(10, 37, 42, tea[4])
    for lx in (13, 19, 28, 34):
        c.px(lx, 42, gls[6])

    # Porcelain front hull elevation (y=29..40)
    c.rect(5, 30, 42, 39, wht[4])
    c.hline(6, 41, 29, wht[6])
    c.hline(5, 42, 30, wht[5])
    c.hline(6, 41, 40, wht[2])
    # Diagonal panel seams on front hull
    c.line(13, 30, 15, 40, wht[2])
    c.line(34, 30, 32, 40, wht[2])

    # Central surgical telemetry console embedded in front hull (x=16..31, y=32..39)
    c.oct_rect(16, 32, 31, 39, 1, stl[2], stl[0])
    c.rect(18, 33, 26, 37, gls[0])
    c.hline(19, 21, 35, tea[4])
    c.px(22, 34, grn[5])
    c.px(23, 36, grn[5])
    c.hline(24, 25, 35, tea[5])
    # Keypad & indicator pips
    c.px(28, 34, grn[5])
    c.px(29, 34, tea[5])
    c.px(28, 36, ora[4])
    c.px(29, 36, wht[6])
    c.hline(19, 29, 38, stl[4])

    # Left hull emergency release handle (crimson) & right hull plasma sight-tubes
    c.rect(7, 33, 11, 37, stl[1])
    c.rect(8, 34, 10, 36, red[3])
    c.hline(8, 10, 34, red[4])
    c.rect(36, 33, 40, 38, stl[1])
    c.vline(37, 34, 37, gls[5])
    c.vline(39, 34, 37, blu[4])
    c.px(37, 34, wht[6])

    # Enclosed Transparent Surgical Canopy & End-Bulkheads (y=12..29)
    # Left & right contoured porcelain end-hoods cradling the dome
    c.oct_rect(3, 14, 10, 29, 2, wht[4], til[1])
    c.rect(4, 15, 8, 22, wht[5])
    c.vline(5, 15, 20, wht[6])
    c.oct_rect(37, 14, 44, 29, 2, wht[3], til[1])
    c.rect(39, 15, 42, 22, wht[4])

    # Curved Cyan Glass Canopy (x=8..39, y=12..29)
    c.oct_rect(8, 12, 39, 29, 3, gls[2], gls[1])
    # Upper 3/4 glass dome top plane (y=13..19)
    c.oct_rect(10, 13, 37, 19, 2, gls[4], None)
    c.hline(12, 35, 13, gls[6])
    c.hline(11, 32, 14, gls[5])

    # Visible interior surgical bed & cyan laser incision grid inside dome (y=21..27)
    c.oct_rect(11, 22, 36, 27, 1, cwh[4], gls[1])
    c.hline(12, 35, 23, cwh[5])
    c.rect(11, 22, 15, 26, wht[6])  # headrest pillow inside pod
    # Surgical laser target crosshairs on mattress
    c.hline(21, 26, 24, tea[5])
    c.vline(23, 22, 26, tea[5])
    c.px(23, 24, wht[6])

    # Specular glass sheen streaks & chrome canopy structural ribs
    c.line(13, 15, 16, 21, gls[6])
    c.line(14, 15, 17, 21, wht[6])
    c.line(31, 16, 34, 22, gls[5])
    for rx in (18, 29):
        c.vline(rx, 13, 28, ibu[5])
        c.px(rx, 14, wht[6])
        c.rect(rx - 1, 27, rx + 1, 29, stl[4])  # airtight canopy latches

    # Overhead Surgical Gantry Bridge (3/4 top plane: x=7..40, y=2..11)
    c.oct_rect(7, 2, 40, 11, 2, wht[5], til[1])
    c.rect(9, 3, 38, 8, wht[6])
    c.hline(9, 38, 10, wht[3])
    # Recessed robotic traverse rail & central glowing quantum optic core
    c.rect(12, 5, 35, 7, stl[2])
    c.hline(13, 34, 5, stl[4])
    c.oct_rect(21, 4, 26, 9, 1, tea[3], stl[1])
    c.rect(22, 5, 25, 8, tea[5])
    c.px(23, 6, wht[6])

    # Twin Articulated White-and-Cyan Robotic Medical Arms
    # Left arm: shoulder (12..16, 8..12) -> elbow (10..13, 15..18) -> wrist (18..20, 21..23)
    c.oct_rect(12, 8, 16, 12, 1, wht[5], stl[1])
    c.px(14, 10, ora[4])
    # Upper arm segment
    c.line(13, 12, 11, 16, stl[1])
    c.line(14, 12, 12, 16, wht[6])
    c.line(15, 12, 13, 16, wht[4])
    # Elbow servo joint
    c.rect(10, 16, 13, 18, stl[4])
    c.px(11, 17, tea[5])
    # Forearm reaching inward toward surgical zone
    c.line(12, 18, 18, 22, wht[6])
    c.line(12, 19, 18, 23, wht[4])
    c.line(13, 19, 17, 23, stl[1])
    # Micro-laser scalpel effector + active cyan surgical beam
    c.rect(18, 21, 20, 23, ibu[6])
    c.px(20, 22, tea[5])
    c.vline(20, 23, 25, tea[5])
    c.px(20, 24, wht[6])

    # Right arm: shoulder (31..35, 8..12) -> elbow (34..37, 16..18) -> wrist (27..29, 21..23)
    c.oct_rect(31, 8, 35, 12, 1, wht[5], stl[1])
    c.px(33, 10, ora[4])
    # Upper arm segment
    c.line(32, 12, 34, 16, wht[6])
    c.line(33, 12, 35, 16, wht[4])
    c.line(34, 12, 36, 16, stl[1])
    # Elbow servo joint
    c.rect(34, 16, 37, 18, stl[4])
    c.px(36, 17, tea[5])
    # Forearm reaching inward
    c.line(35, 18, 29, 22, wht[6])
    c.line(35, 19, 29, 23, wht[4])
    c.line(34, 19, 30, 23, stl[1])
    # Precision optical cautery / nano-injector head
    c.rect(27, 21, 29, 23, ibu[6])
    c.px(27, 23, grn[5])
    c.px(26, 24, tea[5])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-med-mri (3x2 = 48x32, Class A)
# Ring-shaped white medical diagnostic scanner ring with sliding patient exam slab.
# ---------------------------------------------------------------------------
def make_med_mri() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow under ring gantry & right exam pedestal
    c.shadow_under(5, 29, 27, 30, asp[0], cut=2)
    c.shadow_under(28, 46, 26, 29, asp[0], cut=2)
    c.shadow_under(7, 28, 29, 30, asp[1], cut=1)

    # Heavy flared gantry cradle base (x=5..26, y=23..29)
    c.oct_rect(5, 23, 26, 29, 2, wht[3], til[1])
    c.rect(7, 27, 24, 28, stl[2])
    c.hline(9, 22, 28, tea[4])

    # 3/4 Depth Rear-Top Outer Crown of Torus Gantry (cx=14.0, cy=14.0, rx=11.8, ry=12.5)
    # Offset up-left from front ring face to give thick 3/4 cylindrical ring volume!
    c.ellipse(14.0, 14.0, 11.8, 12.5, til[1])
    c.ellipse(14.0, 14.0, 10.8, 11.5, wht[5])
    # Top-left sunlit crown highlight on the 3/4 barrel of the ring
    for y in range(2, 13):
        for x in range(3, 22):
            dx = (x - 13.5) / 10.5
            dy = (y - 13.5) / 11.2
            if 0.45 <= dx * dx + dy * dy <= 0.96 and (x + y) <= 23:
                c.px(x, y, wht[6])
    # Cooling vent louvers & status beacon along top barrel of gantry
    for vx in (10, 12, 14, 16):
        c.px(vx, 3, stl[3])
        c.px(vx, 4, wht[4])
    c.rect(12, 1, 16, 2, tea[4])
    c.hline(13, 15, 1, gls[6])

    # Front Annular Ring Face (cx=16.5, cy=15.5, rx=11.0, ry=12.0)
    c.ellipse(16.5, 15.5, 11.2, 12.2, til[1])
    c.ellipse(16.5, 15.5, 10.2, 11.2, wht[4])
    # Top-left bevel highlight & bottom-right shading on front ring face
    for y in range(4, 28):
        for x in range(6, 28):
            dx = (x - 16.5) / 10.0
            dy = (y - 15.5) / 11.0
            d2 = dx * dx + dy * dy
            if 0.62 <= d2 <= 0.98:
                if dx + dy < -0.25:
                    c.px(x, y, wht[6])
                elif dx + dy < 0.35:
                    c.px(x, y, wht[5])
                else:
                    c.px(x, y, wht[3])

    # Concentric Glowing Cyan Quantum-Coil Ring around the Bore
    c.ellipse(16.5, 15.5, 7.8, 8.6, tea[3])
    c.ellipse(16.5, 15.5, 7.2, 8.0, tea[5])
    c.ellipse(16.5, 15.5, 6.7, 7.4, gls[6])

    # Deep Dark Bore Tunnel (cx=16.5, cy=15.5, rx=6.0, ry=6.6)
    c.ellipse(16.5, 15.5, 6.0, 6.6, gls[0])
    # Inner 3/4 curved tunnel wall visible on left inside the bore
    for y in range(10, 21):
        for x in range(11, 16):
            dx = (x - 16.5) / 5.8
            dy = (y - 15.5) / 6.4
            if dx * dx + dy * dy <= 0.95:
                c.px(x, y, gls[1] if x < 14 else gls[0])
    # Quantum laser scan alignment ticks inside bore
    c.px(16, 10, tea[5])
    c.px(12, 15, tea[4])
    c.px(21, 15, tea[4])

    # Left side operator touch pod mounted on gantry cheek (x=3..7, y=13..18)
    c.oct_rect(3, 13, 7, 18, 1, stl[2], stl[0])
    c.px(5, 14, grn[5])
    c.px(5, 16, ora[4])
    c.px(4, 15, tea[5])

    # Right Hydraulic Support Pedestal for Sliding Exam Slab (x=34..42, y=20..28)
    c.oct_rect(33, 25, 43, 28, 1, stl[2], stl[0])
    c.hline(34, 42, 26, stl[4])
    c.oct_rect(35, 20, 41, 26, 1, wht[3], til[1])
    c.vline(36, 21, 25, wht[5])
    c.px(38, 23, tea[4])

    # Sliding Patient Exam Slab emerging smoothly out of the MRI bore (x=14..45, y=14..21)
    # Lower cantilevered carrier rail (y=18..21)
    c.oct_rect(15, 18, 45, 21, 1, wht[3], til[1])
    c.hline(16, 44, 19, stl[4])  # stainless linear bearing track
    c.hline(17, 43, 20, wht[2])

    # 3/4 Top plane of patient exam slab (x=13..45, y=14..18)
    c.oct_rect(13, 14, 45, 18, 1, wht[5], til[2])
    c.hline(14, 44, 14, wht[6])
    c.hline(14, 44, 18, wht[6])  # front porcelain guard rail
    # Smooth pale-cyan sterile patient pad inset
    c.rect(14, 15, 43, 17, gls[5])
    c.hline(15, 42, 15, gls[6])
    # Moulded headrest cradle inside bore mouth (x=14..19, y=15..17)
    c.rect(14, 15, 18, 17, wht[6])
    c.rect(15, 16, 17, 16, cwh[4])
    # Measurement calibration ticks along front rail
    for tx in range(22, 43, 4):
        c.px(tx, 17, cwh[2])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-med-drug-cab (2x3 = 32x48, Class A)
# Illuminated glass-door cleanroom cabinet lined with glowing blue and green
# med-ampoules.
# ---------------------------------------------------------------------------
def make_med_drug_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow & recessed cleanroom leveling legs
    c.shadow_under(5, 29, 43, 46, asp[0], cut=2)
    c.shadow_under(7, 28, 45, 46, asp[1], cut=1)
    c.rect(5, 42, 9, 45, stl[2])
    c.rect(22, 42, 26, 45, stl[2])
    c.hline(5, 9, 42, stl[4])
    c.hline(22, 26, 42, stl[4])
    c.hline(5, 9, 45, stl[0])
    c.hline(22, 26, 45, stl[0])

    # Stepped Upper Cryo-Chiller Crown (3/4 top plane: x=5..26, y=2..10)
    c.oct_rect(5, 2, 26, 10, 2, wht[5], til[1])
    c.rect(7, 3, 24, 8, wht[6])
    # Recessed heat-exchanger grille on top plane
    c.rect(8, 4, 18, 7, stl[2])
    for gx in range(9, 18, 2):
        c.vline(gx, 4, 7, stl[4])
    # Cryo digital thermostat module on top-right
    c.rect(20, 5, 24, 7, gls[0])
    c.hline(21, 23, 6, tea[5])

    # Main Insulated Cleanroom Cabinet Body (x=3..28, y=9..42)
    c.oct_rect(3, 9, 28, 42, 1, wht[4], til[1])
    # Top bevel valence & full-width glowing sterile status bar (y=9..12)
    c.hline(4, 27, 9, wht[6])
    c.hline(4, 27, 10, wht[5])
    c.rect(5, 11, 26, 12, stl[1])
    c.hline(6, 25, 11, tea[4])
    c.hline(9, 22, 11, tea[5])
    c.px(7, 11, grn[5])
    c.px(24, 11, ora[4])

    # Left & right porcelain vertical stiles catching top-left light
    c.vline(4, 11, 41, wht[5])
    c.vline(27, 11, 41, wht[2])

    # Twin Illuminated Glass Doors (left: x=5..15, right: x=16..26, y=13..35)
    for dx0, dx1 in [(5, 15), (16, 26)]:
        c.rect(dx0, 13, dx1, 35, stl[3])
        c.hline(dx0, dx1, 13, ibu[6])
        # Backlit dark cleanroom cryo-chamber interior
        c.rect(dx0 + 1, 14, dx1 - 1, 34, gls[0])
        c.hline(dx0 + 1, dx1 - 1, 14, gls[3])  # inner top LED wash

    # 4 Stainless Shelves stocked with glowing blue, cyan & emerald nano-ampoules
    shelf_rows = [
        (18, [(6, blu), (8, blu), (10, gls), (12, grn), (18, grn), (20, fol), (22, blu), (24, gls)]),
        (23, [(6, gls), (8, tea), (10, grn), (12, grn), (18, blu), (20, blu), (22, tea), (24, grn)]),
        (28, [(6, grn), (8, fol), (10, blu), (12, gls), (18, tea), (20, gls), (22, grn), (24, fol)]),
        (33, [(6, blu), (8, gls), (10, tea), (12, blu), (18, grn), (20, blu), (22, gls), (24, tea)]),
    ]
    for sy, vials in shelf_rows:
        c.hline(6, 14, sy, ibu[5])
        c.hline(17, 25, sy, ibu[5])
        for vx, ramp in vials:
            hi = ramp[5] if len(ramp) > 5 else ramp[-1]
            mid = ramp[4] if len(ramp) > 4 else ramp[-2]
            lo = ramp[2]
            # 2px wide x 3px tall glowing ampoule with white sterile cap
            c.px(vx, sy - 3, wht[6])
            c.px(vx + 1, sy - 3, ibu[5])
            c.px(vx, sy - 2, hi)
            c.px(vx + 1, sy - 2, mid)
            c.px(vx, sy - 1, mid)
            c.px(vx + 1, sy - 1, lo)

    # Subtle diagonal glass door reflections & central chrome door handles
    c.line(7, 16, 10, 22, gls[6])
    c.line(19, 20, 22, 26, gls[5])
    c.vline(14, 21, 26, ibu[7])
    c.vline(17, 21, 26, ibu[6])

    # Lower Cryo-Compressor & Bio-Lock Narcotic Drawer (y=36..41)
    c.hline(4, 27, 36, stl[2])
    c.rect(5, 37, 26, 41, wht[3])
    c.hline(5, 26, 37, wht[5])
    # Teal medical cross insignia on left
    c.hline(6, 10, 39, tea[4])
    c.vline(8, 38, 40, tea[4])
    c.px(8, 39, wht[6])
    # Biometric cyan lock pad in center
    c.rect(13, 38, 18, 40, stl[1])
    c.px(14, 39, tea[5])
    c.px(15, 39, gls[6])
    c.px(17, 39, grn[5])
    # Stainless compressor louvers on right
    for ly in (38, 40):
        c.hline(20, 25, ly, stl[2])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-med-cart (2x2 = 32x32, Class A)
# Rolling white-and-crimson medical crash cart with monitor screen and
# sterile trays.
# ---------------------------------------------------------------------------
def make_med_cart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    blu = R["blue"]
    red = R["red"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(5, 29, 27, 30, asp[0], cut=2)
    c.shadow_under(7, 28, 29, 30, asp[1], cut=1)

    # Four swivel medical caster wheels (x=6..9 and x=21..24, y=25..29)
    for wx in (6, 21):
        c.rect(wx, 25, wx + 2, 26, ibu[5])
        c.rect(wx, 27, wx + 2, 29, asp[1])
        c.px(wx + 1, 27, asp[3])
        c.px(wx + 3, 27, red[4])  # crimson foot-brake tab

    # Tubular chrome push-handle jutting out on left (x=2..5, y=10..16)
    c.rect(2, 10, 5, 16, stl[1])
    c.vline(3, 11, 15, ibu[7])
    c.px(4, 11, ibu[5])
    c.px(4, 15, ibu[5])

    # Swing-out stainless sterile instrument tray on right (x=25..30, y=11..15)
    c.oct_rect(25, 11, 30, 15, 1, ibu[5], stl[1])
    c.rect(26, 12, 29, 13, blu[4])  # sterile blue surgical drape
    c.px(27, 12, wht[6])  # scalpel glint
    c.px(29, 13, ibu[7])

    # Main Crash Cart Chassis (x=5..25, y=8..26)
    c.oct_rect(5, 8, 25, 26, 1, wht[4], til[1])
    # Corner red impact bumpers at bottom corners
    c.rect(5, 24, 6, 26, red[2])
    c.rect(24, 24, 25, 26, red[2])

    # 3/4 Top Sterile Work Tray (x=5..25, y=8..14 -> ~33% of cart body height)
    c.oct_rect(5, 8, 25, 14, 1, wht[6], til[2])
    c.rect(7, 9, 23, 13, cwh[4])
    c.hline(6, 24, 14, wht[6])  # raised front guard lip

    # Angled Cardiac Defibrillator & ECG Monitor mounted on top-left (x=6..16, y=2..11)
    c.oct_rect(6, 2, 16, 11, 1, wht[5], til[1])
    c.hline(7, 15, 3, wht[6])
    # Dark ECG screen with live green heartbeat trace
    c.rect(8, 4, 14, 8, gls[0])
    c.px(9, 7, tea[4])
    c.px(10, 7, tea[4])
    c.px(11, 5, grn[5])
    c.px(12, 8, grn[5])
    c.px(13, 6, tea[5])
    # Charge indicator & docked crimson shock paddles on side of defib
    c.px(9, 9, ora[4])
    c.px(11, 9, red[4])
    c.px(13, 9, wht[6])
    c.rect(16, 5, 18, 9, red[3])
    c.px(17, 5, red[5])
    c.px(17, 7, ibu[6])

    # Sterile syringes, antiseptic bottle & gauze on right side of top tray (x=19..24, y=6..12)
    c.rect(20, 6, 22, 11, gls[5])
    c.px(21, 5, wht[6])
    c.px(20, 7, gls[6])
    c.rect(22, 9, 23, 12, blu[4])
    c.px(23, 8, ora[4])

    # Front Elevation: Three Crimson-Red Emergency Drawers (x=7..23, y=15..25)
    for dy0, dy1 in [(15, 17), (18, 20), (21, 25)]:
        c.rect(7, dy0, 23, dy1, red[3])
        c.hline(7, 23, dy0, red[4])
        c.hline(7, 23, dy1, red[1])
        # Recessed silver drawer pull handle
        c.hline(13, 17, dy0 + 1, ibu[6])
        c.px(13, dy0 + 1, wht[6])

    # Crisp white medical cross emblem on deep bottom drawer (x=8..10, y=22..24)
    c.hline(8, 10, 23, wht[6])
    c.vline(9, 22, 24, wht[6])

    # Clip-on amber sharps / bio-hazard canister on lower right flank (x=25..28, y=18..24)
    c.rect(25, 18, 28, 24, ora[2])
    c.rect(25, 19, 27, 23, ora[4])
    c.hline(25, 27, 18, red[3])
    c.px(26, 21, ora[1])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-med-desk (3x2 = 48x32, Class A)
# Clean white curved clinic desk with twin medical chart displays and
# DNA scanner.
# ---------------------------------------------------------------------------
def make_med_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    blu = R["blue"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_under(5, 45, 27, 30, asp[0], cut=3)
    c.shadow_under(7, 44, 29, 30, asp[1], cut=2)

    # Curved Porcelain Front Hull & Pedestal Pods (x=3..44, y=15..28)
    c.oct_rect(3, 15, 44, 28, 3, wht[3], til[1])
    # Dark titanium recessed toe-kick plinth
    c.hline(7, 40, 27, stl[2])
    c.hline(8, 39, 28, stl[0])

    # Curved left & right side pedestals (catching top-left sun on left, shaded on right)
    c.rect(4, 17, 12, 26, wht[5])
    c.vline(5, 17, 25, wht[6])
    c.vline(12, 17, 26, cwh[2])
    c.rect(13, 17, 34, 26, wht[4])  # recessed central modesty panel
    c.rect(35, 17, 43, 26, wht[3])
    c.vline(35, 17, 26, cwh[2])

    # Wrap-around glowing cyan LED channel across curved front (y=20..21)
    c.hline(4, 43, 20, gls[5])
    c.hline(13, 34, 20, tea[5])
    c.hline(5, 42, 21, tea[2])

    # Glowing teal medical cross emblem centered on modesty apron (x=21..26, y=22..26)
    c.rect(23, 22, 24, 26, tea[4])
    c.rect(21, 23, 26, 25, tea[4])
    c.rect(23, 23, 24, 25, tea[5])
    c.px(23, 24, wht[6])

    # Curved 3/4 Clinic Desktop Surface (x=2..45, y=8..17 -> 10px visible top plane, ~38% height)
    c.oct_rect(2, 8, 45, 17, 3, wht[5], til[2])
    c.oct_rect(4, 9, 43, 16, 2, wht[6], None)
    c.hline(5, 42, 17, wht[6])  # thick front bevel highlight
    # Cool-slate antibacterial inlaid desk blotter pad
    c.oct_rect(11, 11, 32, 15, 1, cwh[3], cwh[2])
    c.hline(12, 31, 15, cwh[4])

    # Glowing glass patient chart datapad & chrome stylus on blotter
    c.rect(14, 12, 20, 14, gls[5])
    c.hline(15, 19, 13, gls[6])
    c.line(22, 12, 24, 14, ibu[7])

    # Twin Angled Medical Chart Holo-Displays (left: x=6..17, center: x=19..30, y=2..10)
    # Chrome stands anchored to desktop
    c.rect(10, 9, 13, 11, ibu[5])
    c.rect(23, 9, 26, 11, ibu[5])

    # Display 1: Anatomical thorax / vitals scan
    c.oct_rect(6, 2, 17, 9, 1, gls[1], stl[1])
    c.frame(7, 3, 16, 8, gls[3])
    # Ribcage / lung scan icon + green pulse
    c.rect(9, 4, 10, 6, tea[5])
    c.rect(12, 4, 13, 6, tea[5])
    c.vline(11, 4, 7, gls[6])
    c.hline(9, 14, 7, grn[5])
    c.px(15, 4, ora[4])

    # Display 2: Bio-telemetry bar chart & waveform
    c.oct_rect(19, 2, 30, 9, 1, gls[1], stl[1])
    c.frame(20, 3, 29, 8, gls[3])
    c.vline(21, 5, 7, blu[5])
    c.vline(23, 4, 7, tea[5])
    c.vline(25, 6, 7, grn[5])
    c.hline(26, 28, 4, gls[6])
    c.hline(26, 28, 6, ora[4])

    # Cylindrical Illuminated DNA Helix Bio-Scanner on Right (x=34..41, y=2..14)
    # Brushed-steel scanner base pad on desktop (y=12..14)
    c.oct_rect(34, 11, 41, 14, 1, stl[3], stl[1])
    c.hline(35, 40, 12, ibu[6])
    # Transparent glass chamber (x=35..40, y=4..11)
    c.rect(35, 4, 40, 11, gls[1])
    c.vline(35, 4, 11, gls[3])
    c.vline(40, 4, 11, gls[2])
    # Crisp glowing blue/cyan double-helix DNA spiral inside cylinder
    helix_pts = [
        (36, 5, blu[5]), (39, 5, tea[5]),
        (37, 6, wht[6]), (38, 6, tea[5]),
        (38, 7, blu[5]), (37, 7, tea[4]),
        (39, 8, blu[5]), (36, 8, tea[5]),
        (38, 9, wht[6]), (37, 9, blu[5]),
        (36, 10, tea[5]), (39, 10, blu[4]),
    ]
    for hx, hy, hc in helix_pts:
        c.px(hx, hy, hc)
    # Brushed-chrome top scanner cap (x=34..41, y=2..4)
    c.oct_rect(34, 2, 41, 4, 1, ibu[6], stl[1])
    c.hline(36, 39, 2, wht[6])
    c.px(37, 3, tea[5])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-med-decon (3x3 = 48x48, Class A)
# Brushed steel sterilization archway studded with mist nozzles and green
# cleanroom lamps.
# ---------------------------------------------------------------------------
def make_med_decon() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(5, 46, 43, 46, asp[0], cut=2)
    c.shadow_under(7, 45, 45, 46, asp[1], cut=1)

    # Walkable Beveled Stainless Drainage Grate Platform (x=4..43, y=36..45)
    c.oct_rect(4, 36, 43, 45, 2, stl[3], stl[0])
    c.hline(6, 41, 37, stl[5])
    c.hline(6, 41, 43, stl[4])  # front ramp bevel lip
    c.hline(6, 41, 44, stl[1])
    # Green cleanroom step safety markers on ramp
    c.hline(8, 11, 43, grn[4])
    c.hline(36, 39, 43, grn[4])
    # Recessed perforated drainage floor grate between archway pillars (x=13..34, y=38..42)
    c.rect(13, 38, 34, 42, stl[1])
    for gx in range(14, 34, 2):
        c.vline(gx, 38, 42, stl[4])
        c.px(gx, 39, stl[5])
    c.px(19, 40, gls[5])
    c.px(27, 41, gls[5])

    # 3/4 Top HEPA Airshower Roof Manifold (x=5..42, y=2..13 -> 12px visible top plane)
    c.oct_rect(5, 2, 42, 13, 3, stl[4], stl[0])
    c.oct_rect(7, 3, 40, 12, 2, stl[5], None)
    c.hline(9, 38, 3, stl[6])
    # Twin circular HEPA blower fan housings on top plane + connecting chrome duct
    for fcx in (15.0, 32.0):
        c.ellipse(fcx, 7.5, 4.6, 3.2, stl[1])
        c.ellipse(fcx, 7.5, 3.8, 2.5, stl[3])
        c.ellipse(fcx, 7.2, 2.3, 1.5, wht[5])
        c.px(int(fcx) - 1, 7, wht[6])
    c.rect(19, 6, 28, 8, ibu[6])
    c.hline(19, 28, 6, wht[6])
    c.hline(19, 28, 8, stl[2])

    # Overhead Portal Header Beam (x=3..44, y=12..18)
    c.oct_rect(3, 12, 44, 18, 2, stl[3], stl[0])
    c.hline(5, 42, 13, stl[6])
    c.rect(5, 14, 42, 17, stl[4])
    c.hline(5, 42, 18, stl[1])

    # Central cleanroom white placard + twin glowing emerald sterilization beacons
    c.rect(19, 14, 28, 17, wht[5])
    c.hline(21, 26, 15, grn[4])
    c.hline(21, 26, 16, tea[4])
    for lx0 in (11, 33):
        c.rect(lx0, 14, lx0 + 4, 17, grn[1])
        c.rect(lx0 + 1, 15, lx0 + 3, 16, grn[5])
        c.px(lx0 + 1, 15, fol[6])
        c.px(lx0 + 2, 15, wht[6])

    # Left & Right Heavy Chamfered Brushed-Steel Portal Pillars (y=17..42)
    # Left pillar (x=3..14) + inner 3/4 jamb wall (x=12..15)
    c.oct_rect(3, 17, 14, 42, 1, stl[4], stl[0])
    c.vline(4, 18, 41, stl[6])
    c.rect(12, 18, 15, 38, stl[2])  # inner 3/4 depth jamb face
    c.vline(15, 18, 38, stl[0])

    # Right pillar (x=33..44) + inner 3/4 jamb wall (x=32..35)
    c.oct_rect(33, 17, 44, 42, 1, stl[3], stl[0])
    c.vline(36, 18, 41, stl[5])
    c.rect(32, 18, 35, 38, stl[2])  # inner 3/4 depth jamb face
    c.vline(32, 18, 38, stl[0])

    # Vertical emerald cleanroom status light strips & pressure gauges on outer pillars
    for px_bar in (7, 39):
        c.rect(px_bar - 1, 25, px_bar + 1, 39, grn[1])
        c.vline(px_bar, 26, 38, grn[5])
        c.px(px_bar, 26, fol[6])
        c.px(px_bar, 32, fol[6])
    # Pressure dial gauge on left pillar + bio-scan badge on right pillar
    c.rect(6, 20, 9, 23, stl[1])
    c.rect(7, 21, 8, 22, wht[6])
    c.px(8, 21, ora[4])
    c.rect(38, 20, 41, 23, stl[1])
    c.px(39, 21, tea[5])
    c.px(40, 22, grn[5])
    # Horizontal armor seams
    for sy in (24, 33):
        c.hline(4, 11, sy, stl[2])
        c.hline(36, 43, sy, stl[1])

    # Chrome Atomizing Mist Nozzles on Inner Jambs + Crisp Sterile Vapor Jets
    # (Portal center remains transparent walkable opening around sparse vapor wisps!)
    for ny in (20, 25, 30, 35):
        # Left nozzle
        c.px(14, ny, ibu[6])
        c.px(15, ny, wht[6])
        # Right nozzle
        c.px(33, ny, ibu[6])
        c.px(32, ny, wht[6])
        # Delicate crisp pixel mist puffs shooting inward
        c.px(17, ny, gls[6])
        c.px(19, ny + 1, gls[5])
        c.px(30, ny, gls[6])
        c.px(28, ny + 1, gls[5])
    c.px(21, 22, cwh[5])
    c.px(26, 27, cwh[5])
    c.px(22, 32, tea[5])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-med-tank (2x2 = 32x32, Class A)
# Armored steel rack holding twin pressurized medical oxygen and pale-blue
# serum cylinders.
# ---------------------------------------------------------------------------
def make_med_tank() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]
    red = R["red"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(5, 29, 27, 30, asp[0], cut=2)
    c.shadow_under(7, 28, 29, 30, asp[1], cut=1)

    # Rear Armored Roll-Cage Frame (x=4..27, y=2..25)
    c.oct_rect(4, 2, 27, 7, 2, stl[3], stl[0])
    c.hline(6, 25, 3, stl[5])
    c.rect(6, 4, 25, 7, stl[1])  # dark recess behind cylinder valves
    c.rect(4, 6, 5, 25, stl[4])
    c.vline(3, 7, 24, stl[0])
    c.rect(26, 6, 27, 25, stl[2])
    c.vline(28, 7, 24, stl[0])

    # Armored Steel Base Tray (x=3..28, y=24..29)
    c.oct_rect(3, 24, 28, 29, 1, stl[3], stl[0])
    c.hline(4, 27, 24, stl[5])
    c.hline(4, 27, 28, stl[1])
    # Orange impact safety corner bumpers
    c.rect(4, 26, 6, 28, ora[3])
    c.px(4, 26, ora[4])
    c.rect(25, 26, 27, 28, ora[3])
    c.px(25, 26, ora[4])

    # Left Cylinder: Pressurized Medical Oxygen Tank (x=6..14, y=3..24)
    # Brass/copper valve handwheel & pressure dial gauge at top (y=3..6)
    c.hline(8, 12, 3, ora[4])
    c.px(9, 3, ora[5])
    c.rect(9, 4, 11, 6, ibu[5])
    c.rect(12, 4, 13, 5, wht[6])  # round pressure dial
    c.px(13, 4, red[4])
    # 3/4 Green Shoulder Dome (y=6..10)
    c.oct_rect(6, 6, 14, 10, 2, grn[3], grn[0])
    c.rect(8, 7, 11, 9, grn[4])
    c.px(8, 7, fol[6])
    c.px(9, 7, wht[6])
    # Cylindrical Porcelain-White O2 Tank Body (y=10..24)
    o2_cols = [til[1], wht[3], wht[5], wht[6], wht[5], wht[4], wht[3], wht[2], til[1]]
    for i, col in enumerate(o2_cols):
        c.vline(6 + i, 10, 24, col)
    c.hline(7, 13, 10, grn[4])  # curved shoulder seam
    # Green O2 medical cross label on lower half
    c.hline(9, 11, 20, grn[4])
    c.vline(10, 19, 21, grn[4])

    # Right Cylinder: Reinforced Pale-Blue Serum Sight-Tank (x=17..25, y=3..24)
    # Chrome regulator manifold & cyan pressure sensor (y=3..6)
    c.hline(19, 23, 3, ibu[6])
    c.px(20, 3, wht[6])
    c.rect(20, 4, 22, 6, stl[4])
    c.px(18, 4, tea[5])
    # Brushed-steel top dome cap (y=6..9) & bottom collar (y=22..24)
    cap_cols = [stl[0], stl[3], stl[5], ibu[7], stl[5], stl[4], stl[3], stl[2], stl[0]]
    for i, col in enumerate(cap_cols):
        c.vline(17 + i, 6, 9, col)
        c.vline(17 + i, 22, 24, col)
    c.px(17, 6, None)
    c.px(25, 6, None)
    c.hline(18, 24, 6, stl[1])

    # Luminous Pale-Blue Pressurized Serum Glass Column (y=10..21)
    serum_cols = [gls[1], blu[3], gls[4], gls[5], gls[6], gls[5], blu[4], blu[2], gls[1]]
    for i, col in enumerate(serum_cols):
        c.vline(17 + i, 10, 21, col)
    # Elliptical 3/4 liquid top meniscus + rising oxygen/serum micro-bubbles
    c.hline(18, 24, 10, gls[6])
    c.hline(19, 22, 11, wht[6])
    c.px(20, 14, wht[6])
    c.px(21, 19, wht[6])
    # White volume graduation ticks
    for ty in (12, 14, 19, 21):
        c.px(23, ty, gls[6])

    # Mid-Height Armored Steel Clamp Bar strapping both cylinders (x=4..27, y=15..17)
    c.hline(4, 27, 15, stl[5])
    c.hline(4, 27, 16, stl[3])
    c.hline(4, 27, 17, stl[0])
    # Center locking buckle
    c.rect(15, 14, 16, 18, ibu[6])
    c.px(15, 16, ora[4])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-med-screen (3x2 = 48x32, Class A)
# Slim chrome frame projecting a translucent cyan medical privacy barrier.
# ---------------------------------------------------------------------------
def make_med_screen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow under stabilizer T-feet & lower beam
    c.shadow_under(3, 13, 27, 30, asp[0], cut=1)
    c.shadow_under(36, 46, 27, 30, asp[0], cut=1)
    c.shadow_under(9, 41, 27, 29, asp[0], cut=1)

    # Perpendicular 3/4 Chrome Stabilizer T-Feet (left: x=3..11, right: x=36..44, y=24..29)
    for fx0, fx1 in [(3, 11), (36, 44)]:
        c.oct_rect(fx0, 24, fx1, 29, 2, ibu[4], stl[0])
        c.hline(fx0 + 1, fx1 - 1, 25, ibu[6])
        c.px(fx0 + 2, 25, wht[6])
        c.hline(fx0 + 1, fx1 - 1, 28, asp[2])  # non-slip rubber foot pad

    # Upper 3/4 Chrome Emitter Rail (x=7..40, y=3..7)
    c.hline(7, 40, 3, stl[1])
    c.hline(7, 40, 4, ibu[7])  # sunlit top plane of rail
    c.hline(7, 40, 5, ibu[5])
    c.hline(7, 40, 6, stl[3])
    c.hline(8, 39, 7, tea[4])  # downward holo-emitter laser channel

    # Lower Chrome Receiver Rail (x=7..40, y=24..27)
    c.hline(8, 39, 24, tea[4])  # upward holo-receiver laser channel
    c.hline(7, 40, 25, ibu[6])
    c.hline(7, 40, 26, ibu[4])
    c.hline(7, 40, 27, stl[1])

    # Left & Right Vertical Chrome Emitter Pylons (x=5..8 and x=39..42, y=2..27)
    for px0 in (5, 39):
        c.oct_rect(px0, 2, px0 + 3, 27, 1, ibu[5], stl[0])
        c.vline(px0 + 1, 3, 26, ibu[7])
        c.px(px0 + 1, 3, wht[6])
        # Glowing cyan emitter nodes on pylon caps
        c.px(px0 + 1, 5, tea[5])
        c.px(px0 + 2, 5, gls[6])
        c.px(px0 + 1, 23, tea[5])

    # Tri-Panel Translucent Cyan Holographic Privacy Field (y=8..23)
    # 1px air gaps at x=9, x=18, x=29, x=38 let floor tiles peek through for airy holo read!
    panels = [(10, 17), (19, 28), (30, 37)]
    for bx0, bx1 in panels:
        for y in range(8, 24):
            row_col = gls[4] if (y % 2 == 0) else gls[3]
            c.hline(bx0, bx1, y, row_col)
        # Luminous cyan perimeter edge of each projected holo pane
        c.frame(bx0, 8, bx1, 23, gls[5])
        c.px(bx0, 8, wht[6])
        c.px(bx1, 8, gls[6])
        c.px(bx0, 23, tea[5])
        c.px(bx1, 23, tea[5])

    # Micro-emitter hinge nodes on top & bottom rails between bays (x=18, 29)
    for hx in (18, 29):
        c.rect(hx, 4, hx, 7, ibu[7])
        c.rect(hx, 24, hx, 26, ibu[7])
        for hy in (10, 14, 18, 21):
            c.px(hx, hy, tea[3])

    # Diagonal holographic shimmer bands across side bays
    c.line(11, 11, 15, 15, gls[6])
    c.line(12, 16, 16, 20, tea[5])
    c.line(31, 11, 35, 15, gls[6])
    c.line(32, 16, 36, 20, tea[5])

    # Center Bay Crisp Glowing Medical Cross & Pulse Emblem (x=21..26, y=11..20)
    c.rect(23, 12, 24, 19, tea[5])
    c.rect(20, 15, 27, 16, tea[5])
    c.rect(23, 14, 24, 17, gls[6])
    c.rect(22, 15, 25, 16, gls[6])
    c.rect(23, 15, 24, 16, wht[6])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-med-cross-dc (2x2 = 32x32, Class C, decal=True)
# Walkable cleanroom floor decal with crisp glowing medical cross emblem.
# Flat flush deck medallion — zero elevation, zero drop shadow!
# ---------------------------------------------------------------------------
def make_med_cross_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    stl = R["steel"]
    pav = R["pavement"]
    gls = R["glass"]
    tea = R["teal"]

    # Flush octagonal titanium deck trim plate (x=2..29, y=2..29, chamfer cut=7)
    c.oct_rect(2, 2, 29, 29, 7, pav[4], stl[1])
    # Recessed bevel shading: top-left seam dark, bottom-right inner lip sunlit
    c.oct_rect(3, 3, 28, 28, 6, pav[3], None)
    for x in range(9, 23):
        c.px(x, 3, pav[5])
        c.px(x, 28, stl[2])
    for y in range(9, 23):
        c.px(3, y, pav[5])
        c.px(28, y, stl[2])

    # Four recessed deck rivets & N/S/E/W cyan directional guide chevrons
    for rx, ry in [(10, 4), (21, 4), (10, 27), (21, 27), (4, 10), (4, 21), (27, 10), (27, 21)]:
        c.px(rx, ry, stl[2])
    c.hline(15, 16, 3, tea[4])
    c.hline(15, 16, 4, gls[6])
    c.hline(15, 16, 27, gls[6])
    c.hline(15, 16, 28, tea[4])
    c.vline(3, 15, 16, tea[4])
    c.vline(4, 15, 16, gls[6])
    c.vline(27, 15, 16, gls[6])
    c.vline(28, 15, 16, tea[4])

    # Recessed Dark-Glass Cleanroom Light Well (x=5..26, y=5..26, chamfer cut=5)
    c.oct_rect(5, 5, 26, 26, 5, gls[1], stl[1])
    # Inner bottom-right catch-light rim of recessed glass well
    for x in range(11, 21):
        c.px(x, 25, stl[4])
    for y in range(11, 21):
        c.px(25, y, stl[4])
    # Thin octagonal cyan telemetry ring inside glass well
    c.oct_rect(6, 6, 25, 25, 5, None, tea[1])

    # Crisp Symmetric Glowing Medical Cross Emblem (x=8..23, y=8..23)
    # Soft outer cyan halo inside the dark glass well
    c.rect(12, 7, 19, 24, tea[1])
    c.rect(7, 12, 24, 19, tea[1])

    # Main glowing teal cross arms (6px wide arms)
    c.rect(13, 8, 18, 23, tea[3])
    c.rect(8, 13, 23, 18, tea[3])

    # Bright cyan-teal inner core (4px wide)
    c.rect(14, 9, 17, 22, tea[4])
    c.rect(9, 14, 22, 17, tea[4])

    # High-luminance center cross filament (2px wide)
    c.rect(15, 10, 16, 21, tea[5])
    c.rect(10, 15, 21, 16, tea[5])
    c.rect(14, 14, 17, 17, gls[6])
    c.rect(15, 15, 16, 16, wht[6])

    # Subtle flush glass surface diagonal sheen across decal
    c.line(8, 10, 11, 7, gls[3])
    c.line(20, 24, 23, 21, gls[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-med-biobed", 3, 2, "Class A", make_med_biobed),
    ("sf-w01-med-autodoc", 3, 3, "Class A", make_med_autodoc),
    ("sf-w01-med-mri", 3, 2, "Class A", make_med_mri),
    ("sf-w01-med-drug-cab", 2, 3, "Class A", make_med_drug_cab),
    ("sf-w01-med-cart", 2, 2, "Class A", make_med_cart),
    ("sf-w01-med-desk", 3, 2, "Class A", make_med_desk),
    ("sf-w01-med-decon", 3, 3, "Class A", make_med_decon),
    ("sf-w01-med-tank", 2, 2, "Class A", make_med_tank),
    ("sf-w01-med-screen", 3, 2, "Class A", make_med_screen),
    ("sf-w01-med-cross-dc", 2, 2, "Class C (decal)", make_med_cross_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF01 Bridge, Medbay & Lab - Batch sf01_b02 Medbay, Biobed, Autodoc & Pharmacy (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
