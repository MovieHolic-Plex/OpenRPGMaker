#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b01.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b01
Title: 동면 캡슐실 수직·수평 동면포드·생체모니터·해동콘솔 (10)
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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
# 1. sf-w04-cry-pod (2x3 = 32x48, formClass B)
# Sleek metallic vertical sci-fi cryosleep stasis pod with frosted glass chamber and glowing cyan mist.
# ---------------------------------------------------------------------------
def make_cry_pod() -> Canvas:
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
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy octagonal floor pedestal base (x=4..27, y=37..44)
    c.chamfer_rect(5, 37, 26, 44, 3, kur[2])
    c.chamfer_rect(6, 37, 25, 40, 2, stl[4])
    c.hline(8, 23, 37, stl[5])
    c.hline(6, 25, 41, ibu[6])
    c.hline(6, 25, 43, kur[1])
    # Side cryo umbilical pipes feeding pod base
    c.rect(3, 33, 5, 40, stl[3])
    c.vline(3, 34, 39, cwh[4])
    c.rect(26, 33, 28, 40, stl[2])

    # Main vertical capsule armored shell (x=6..25, y=4..38)
    # 3/4 top dome cap (y=4..10)
    c.chamfer_rect(7, 4, 24, 10, 3, cwh[4])
    c.chamfer_rect(9, 4, 22, 7, 2, whi[5])
    c.rect(12, 3, 19, 5, stl[4])  # top cryo injector manifold cap
    c.hline(13, 18, 3, whi[6])
    c.hline(8, 23, 9, whi[6])     # crisp front dome brow
    c.hline(8, 23, 10, kur[1])

    # Vertical porcelain-white & slate side armor cheeks (y=10..37)
    c.rect(6, 10, 25, 37, cwh[3])
    c.rect(6, 11, 8, 36, cwh[4])
    c.vline(6, 11, 36, whi[5])
    c.rect(23, 11, 25, 36, cwh[2])
    c.vline(25, 11, 36, stl[2])
    # Clamping latches along pod sides
    for ly in (15, 23, 31):
        c.rect(6, ly, 8, ly + 1, stl[3])
        c.rect(23, ly, 25, ly + 1, stl[2])

    # Lower front control kickplate (x=8..23, y=35..38)
    c.rect(8, 35, 23, 38, kur[2])
    c.hline(9, 22, 35, ibu[5])

    # Frosted stasis chamber backing before outline
    c.chamfer_rect(9, 11, 22, 34, 2, gls[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 28, 45, 46, asp[0])

    # Post-outline glowing frosted cyan stasis chamber, mist, and life-signs
    c.chamfer_rect(9, 11, 22, 34, 2, gls[3])
    c.chamfer_rect(10, 12, 21, 33, 1, gls[4])
    # Faint crew stasis silhouette inside cyan mist (head & shoulders)
    c.ellipse(15.5, 16.5, 2.5, 2.8, gls[2])
    c.chamfer_rect(12, 20, 19, 29, 2, gls[2])
    # Swirling glowing cyan cryo-mist & frosted ice crystals
    c.ellipse(15.5, 26.5, 4.5, 4.0, gls[5])
    c.hline(11, 19, 28, gls[6])
    c.hline(12, 20, 31, gls[6])
    c.hline(13, 18, 32, whi[6])
    # Frosted specular glass highlights along top-left curved pane
    c.vline(10, 14, 26, gls[6])
    c.vline(11, 13, 19, whi[6])
    c.px(12, 12, whi[6])
    c.px(20, 14, gls[6])
    # Right frame vertical bio-status LEDs & base status strip
    c.px(24, 13, grn[5])
    c.px(24, 15, tel[5])
    c.px(24, 17, gls[6])
    c.px(24, 19, org[5])
    c.hline(11, 20, 37, gls[6])
    c.hline(14, 17, 42, tel[5])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-cry-bed (3x2 = 48x32, formClass B)
# Horizontal armored white-and-slate hypersleep chamber with curved transparent dome and cyan status bar.
# ---------------------------------------------------------------------------
def make_cry_bed() -> Canvas:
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
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy recessed slate pedestal base (x=6..41, y=23..28)
    c.chamfer_rect(6, 23, 41, 28, 2, kur[2])
    c.hline(8, 39, 27, stl[3])
    c.hline(8, 39, 28, kur[1])

    # Main horizontal armored porcelain-white & steel sarcophagus hull (x=3..44, y=8..25)
    c.chamfer_rect(3, 8, 44, 25, 3, cwh[3])
    # 3/4 Top rim deck around canopy (y=8..18)
    c.chamfer_rect(4, 8, 43, 18, 2, cwh[4])
    c.hline(6, 41, 8, whi[5])
    # Left armoured head-end manifold cap (x=3..8, y=9..18)
    c.rect(4, 9, 8, 17, whi[5])
    c.rect(5, 11, 7, 15, stl[4])
    # Right angled foot-end telemetry console hood (x=37..43, y=9..18)
    c.rect(37, 9, 43, 17, ibu[5])
    c.rect(38, 10, 42, 15, kur[1])

    # Front vertical armor elevation (y=19..25)
    c.hline(5, 42, 18, whi[6])   # crisp 1px top-front bevel
    c.hline(4, 43, 19, stl[3])
    c.rect(4, 20, 43, 24, cwh[3])
    # Recessed dark-titanium service panel & coolant couplings in front wall
    c.rect(11, 20, 35, 24, kur[2])
    c.rect(6, 21, 9, 23, stl[3])
    c.rect(37, 21, 40, 23, stl[2])

    # Curved glass canopy dome silhouette (x=9..36, y=6..17)
    c.chamfer_rect(9, 6, 36, 17, 3, gls[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 43, 29, 30, asp[0])

    # Post-outline glowing frosted canopy interior, headrest, cyan mist, and telemetry
    c.chamfer_rect(9, 7, 36, 17, 2, gls[3])
    c.chamfer_rect(10, 8, 35, 16, 2, gls[4])
    # Ergonomic white cryo pillow & subtle sleeper form inside chamber
    c.rect(11, 10, 14, 14, cwh[5])
    c.rect(16, 11, 29, 14, gls[2])
    # Glowing cyan stasis mist & curved dome specular glass arc
    c.hline(15, 33, 14, gls[5])
    c.hline(18, 31, 15, gls[6])
    c.hline(12, 33, 8, whi[6])
    c.hline(11, 26, 9, gls[6])
    # Canopy rib arches
    c.vline(20, 7, 17, stl[5])
    c.vline(28, 7, 17, stl[5])
    # Foot-end mini telemetry readout (x=38..42, y=10..15)
    c.hline(39, 41, 11, grn[5])
    c.hline(39, 42, 13, gls[6])
    c.px(41, 14, org[5])
    # Front recessed glowing cyan status bar (x=14..32, y=22)
    c.hline(14, 32, 22, gls[5])
    c.hline(17, 28, 22, gls[6])
    c.hline(21, 24, 22, whi[6])
    c.px(12, 22, grn[5])
    c.px(34, 22, org[5])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-cry-con (3x2 = 48x32, formClass B)
# Angled sci-fi cryobay monitoring terminal displaying glowing green heartbeat waveforms and blue telemetry.
# ---------------------------------------------------------------------------
def make_cry_con() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Console chassis & monitor hood (x=3..44, y=3..28)
    c.chamfer_rect(4, 3, 43, 14, 2, kur[2])
    # 4px deep 3/4 Top Monitor Hood Plane (y=3..6)
    c.chamfer_rect(5, 3, 42, 6, 1, ibu[5])
    c.rect(5, 4, 11, 6, cwh[4])
    c.rect(36, 4, 42, 6, cwh[3])
    c.hline(5, 42, 6, whi[5])

    # 3/4 Sloped Operator Control Deck (x=3..44, y=14..28)
    c.chamfer_rect(3, 14, 44, 28, 2, cwh[3])
    c.rect(4, 14, 43, 18, cwh[4])
    c.vline(4, 14, 18, whi[5])
    c.hline(4, 43, 18, whi[6])   # crisp desk front edge
    c.hline(4, 43, 19, kur[1])

    # Front vertical armored console apron & knee bay (y=20..28)
    c.rect(4, 20, 13, 27, cwh[3])
    c.rect(34, 20, 43, 27, cwh[2])
    c.rect(14, 20, 33, 27, kur[1])
    c.hline(4, 43, 27, stl[4])
    c.hline(5, 42, 28, kur[1])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline dark-glass screens with glowing green ECG waveform & blue cryo telemetry
    # Left/Center ECG Screen (x=6..26, y=7..13)
    c.rect(6, 7, 26, 13, ink)
    c.hline(7, 25, 11, grn[1])
    ecg_y = [11, 11, 10, 11, 8, 12, 9, 11, 11, 10, 11, 7, 12, 9, 11, 11, 10, 11, 11]
    for i, ey in enumerate(ecg_y):
        wx = 7 + i
        c.vline(wx, min(ey, 11), max(ey, 11), grn[4])
        c.px(wx, ey, whi[6] if ey <= 8 else grn[5])

    # Right Cryo Telemetry Screen (x=28..41, y=7..13)
    c.rect(28, 7, 41, 13, ink)
    for bx, bh, col_b in ((30, 4, blu[4]), (32, 5, gls[5]), (34, 3, blu[5]), (36, 5, gls[6]), (38, 4, tel[5])):
        c.vline(bx, 13 - bh, 12, col_b)
        c.px(bx, 13 - bh, whi[6])
    c.px(40, 8, org[5])

    # Desk touchpads, thaw dial & status LEDs (y=15..17)
    c.rect(6, 15, 16, 17, kur[1])
    c.hline(7, 12, 15, grn[5])
    c.hline(7, 15, 16, tel[4])
    c.rect(19, 15, 28, 17, gls[1])
    c.hline(20, 27, 16, gls[6])
    c.rect(31, 15, 40, 17, kur[1])
    c.px(33, 16, org[5])
    c.px(35, 16, whi[6])
    c.px(38, 16, gls[6])

    # Under-desk cyan strip & side diagnostic slits
    c.hline(15, 32, 20, gls[5])
    c.hline(6, 11, 23, tel[5])
    c.hline(36, 41, 23, gls[5])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-cry-tnk (3x3 = 48x48, formClass B)
# Cluster of three cylindrical silver-and-cyan liquid-nitrogen cryogenic coolant tanks with frosted pipes.
# ---------------------------------------------------------------------------
def make_cry_tnk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy 3/4 steel containment skid platform (x=3..44, y=35..44)
    c.poly([(6, 34), (41, 34), (44, 39), (3, 39)], stl[4])
    c.hline(6, 41, 34, cwh[4])
    c.rect(3, 40, 44, 44, kur[2])
    c.hline(3, 44, 40, ibu[6])
    # Caution ticks on skid front
    for hx in range(6, 42, 6):
        c.rect(hx, 41, hx + 2, 43, org[4])

    # Overhead frosted interconnecting header pipe behind/above tanks (x=9..38, y=3..7)
    c.rect(10, 4, 37, 6, cwh[4])
    c.hline(10, 37, 4, whi[6])
    c.hline(10, 37, 6, stl[3])

    # Helper for each vertical cylindrical LN2 tank (left, right, then overlapping center-front)
    def draw_tank(x0: int, x1: int, y_top: int, y_bot: int) -> None:
        w_t = x1 - x0
        cx = (x0 + x1) / 2.0
        # Cylindrical vertical body with sunlit-left to shadowed-right metallic shading
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(w_t, 1)
            if rel < 0.18:
                col = cwh[4]
            elif rel < 0.42:
                col = whi[5]
            elif rel < 0.70:
                col = cwh[3]
            elif rel < 0.88:
                col = stl[4]
            else:
                col = stl[2]
            c.vline(x, y_top + 3, y_bot - 2, col)
        # 3/4 Domed top & bottom caps
        c.ellipse(cx, y_top + 3, w_t / 2.0, 3.0, cwh[4])
        c.ellipse(cx - 0.8, y_top + 2.5, w_t / 2.0 - 1.5, 2.0, whi[6])
        c.ellipse(cx, y_bot - 2, w_t / 2.0, 2.5, stl[3])
        # Dark reinforcement bands & frost rime patches
        for by in (y_top + 8, y_bot - 8):
            c.hline(x0, x1, by, kur[2])
            c.hline(x0 + 1, x1 - 1, by + 1, gls[5])
        # Riser stem to top header
        ix = int(round(cx))
        c.rect(ix - 1, 5, ix + 1, y_top + 2, stl[4])
        c.vline(ix - 1, 5, y_top + 2, whi[5])
        # Frost rime accumulation at tank base
        c.hline(x0 + 1, x1 - 1, y_bot - 2, gls[6])
        c.hline(x0 + 2, x1 - 2, y_bot - 3, whi[6])

    draw_tank(5, 16, 8, 38)
    draw_tank(31, 42, 8, 38)
    draw_tank(17, 30, 9, 40)

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 45, 46, asp[0])

    # Post-outline glowing cyan liquid-N2 level gauges, valve wheels & pressure dial
    for gx, gy0, gy1 in ((10, 18, 29), (23, 19, 31), (36, 18, 29)):
        c.rect(gx, gy0, gx + 1, gy1, gls[1])
        c.vline(gx, gy0 + 2, gy1, gls[5])
        c.vline(gx + 1, gy0 + 4, gy1, gls[6])
        c.px(gx, gy0 + 2, whi[6])
    # Red & cyan shutoff handwheels + center pressure dial
    c.rect(10, 8, 12, 10, red[4])
    c.px(11, 9, whi[6])
    c.rect(35, 8, 37, 10, tel[5])
    c.px(36, 9, whi[6])
    c.rect(22, 12, 25, 15, whi[6])
    c.px(23, 13, red[4])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-cry-lkr (2x3 = 32x48, formClass B)
# Twin illuminated metallic sci-fi crew EVA gear lockers showing folded white spacesuit inside.
# ---------------------------------------------------------------------------
def make_cry_lkr() -> Canvas:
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
    org = R["orange"]
    asp = R["asphalt"]

    # Twin tall locker cabinet body (x=3..28, y=3..44)
    # 6px deep 3/4 Top Roof Plane (y=3..8)
    c.poly([(5, 3), (26, 3), (28, 8), (3, 8)], ibu[5])
    c.hline(5, 26, 3, cwh[4])
    c.hline(3, 28, 8, whi[6])
    c.hline(7, 13, 5, stl[3])
    c.hline(18, 24, 5, stl[3])

    # Front cabinet elevation (x=3..28, y=9..44)
    c.rect(3, 9, 28, 44, stl[3])
    c.vline(3, 9, 44, cwh[4])
    c.vline(15, 9, 43, kur[2])
    c.vline(16, 9, 43, stl[4])
    c.vline(28, 9, 44, kur[2])
    c.hline(3, 28, 42, ibu[5])
    c.hline(4, 27, 44, kur[1])

    # Left Bay (x=5..14, y=11..40): Illuminated glass EVA suit bay
    c.rect(5, 11, 14, 40, gls[2])
    # Right Bay (x=17..26, y=11..40): Brushed porcelain-steel smart locker door
    c.rect(17, 11, 26, 40, cwh[3])
    c.vline(17, 11, 40, cwh[5])
    for vy in (14, 16, 18, 35, 37):
        c.hline(19, 24, vy, stl[3])

    c.outline_silhouette(ink)
    c.shadow_under(4, 29, 45, 46, asp[0])

    # Post-outline glowing backlit EVA spacesuit inside Left Bay (x=5..14, y=11..40)
    c.rect(5, 11, 14, 40, gls[1])
    c.hline(5, 14, 11, whi[6])  # overhead cabinet LED bar
    c.hline(5, 14, 12, gls[6])
    # Upper shelf (y=20) with white & cyan-visor EVA helmet (y=13..19)
    c.hline(5, 14, 20, stl[5])
    c.ellipse(9.5, 16.5, 3.2, 3.0, whi[5])
    c.rect(8, 15, 12, 17, gls[5])
    c.px(9, 15, whi[6])
    # Hanging white EVA spacesuit torso, orange life-support chest rig & boots (y=22..39)
    c.rect(7, 22, 12, 33, whi[5])
    c.vline(6, 23, 30, cwh[3])  # left sleeve
    c.vline(13, 23, 30, cwh[2])  # right sleeve
    c.rect(8, 24, 11, 27, org[4])  # chest life-support pack
    c.px(9, 25, gls[6])
    c.vline(8, 34, 39, cwh[4])
    c.vline(11, 34, 39, cwh[3])
    # Subtle glass reflection streak on left bay pane
    c.vline(5, 13, 38, gls[5])

    # Right door glowing biometric touchpad & status LED
    c.rect(18, 23, 20, 27, kur[1])
    c.px(19, 24, gls[6])
    c.px(19, 26, grn[5])
    c.hline(21, 24, 12, tel[5])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-cry-crt (2x2 = 32x32, formClass B)
# Compact hovering metallic sci-fi medbay utility trolley stocked with glowing cyan revival ampoules.
# ---------------------------------------------------------------------------
def make_cry_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Hovering trolley chassis (airborne y=5..24, hover shadow at y=28..30)
    # Left push handle & drone optical sensor pod (x=3..6, y=6..15)
    c.rect(4, 6, 6, 15, stl[4])
    c.hline(3, 6, 6, whi[5])

    # Upper 3/4 Sterile Med Tray (x=6..27, y=7..15)
    c.chamfer_rect(6, 7, 27, 15, 1, cwh[4])
    c.rect(8, 8, 25, 12, stl[2])
    c.hline(6, 27, 13, whi[6])
    c.hline(6, 27, 14, cwh[2])

    # Corner vertical struts connecting upper & lower trays (y=14..22)
    c.rect(7, 14, 9, 22, stl[3])
    c.rect(24, 14, 26, 22, stl[2])

    # Lower 3/4 Equipment Shelf & Hover Thruster Pods (x=6..27, y=17..24)
    c.chamfer_rect(6, 17, 27, 23, 1, cwh[3])
    c.rect(10, 18, 16, 21, org[4])   # amber defibrillator med-case
    c.rect(18, 18, 23, 21, tel[3])   # bio-gel pack
    c.hline(7, 26, 22, stl[4])
    # Twin anti-grav hover thruster pods underneath (y=23..24)
    c.rect(8, 23, 12, 24, kur[2])
    c.rect(21, 23, 25, 24, kur[2])

    c.outline_silhouette(ink)

    # Disconnected ground hover shadow + cyan anti-grav glow (2px air gap!)
    c.shadow_ellipse(16.5, 29.0, 9.5, 1.5, asp[0])
    c.hline(8, 12, 25, gls[6])
    c.hline(9, 11, 25, whi[6])
    c.hline(21, 25, 25, gls[6])
    c.hline(22, 24, 25, whi[6])

    # Post-outline glowing cyan revival ampoules, syringe & red cross badge on upper tray
    for ax in (9, 12, 15, 18):
        c.rect(ax, 6, ax + 1, 11, gls[5])
        c.px(ax, 7, whi[6])
        c.px(ax + 1, 6, stl[5])
    # Auto-injector syringe & green bio-gel vial on right of upper tray
    c.hline(21, 24, 9, whi[6])
    c.px(20, 9, gls[6])
    c.rect(22, 10, 24, 11, grn[5])
    # Drone optical eye & med-cross emblem
    c.px(4, 8, gls[6])
    c.px(13, 19, whi[6])
    c.hline(15, 19, 14, red[4])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-cry-scn (3x3 = 48x48, formClass B)
# Sci-fi white-and-steel bio-scanner arch doorway emitting a crisp horizontal cyan laser grid.
# ---------------------------------------------------------------------------
def make_cry_scn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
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

    # Low 3/4 beveled steel walk-through threshold platform (x=5..42, y=38..44)
    c.poly([(8, 38), (39, 38), (42, 41), (5, 41)], stl[4])
    c.hline(8, 39, 38, stl[5])
    c.rect(5, 42, 42, 44, kur[2])
    c.hline(5, 42, 42, ibu[6])
    # Recessed scan pad in center of threshold
    c.rect(16, 39, 31, 41, kur[1])

    # Left & Right Armored Porcelain-White Bio-Scanner Pillars (y=9..41)
    # Left Pillar (x=5..13)
    c.rect(5, 9, 13, 41, cwh[4])
    c.vline(5, 9, 41, whi[5])
    c.rect(11, 11, 13, 40, stl[3])
    # Right Pillar (x=34..42)
    c.rect(34, 9, 42, 41, cwh[3])
    c.rect(34, 11, 36, 40, stl[3])
    c.vline(42, 9, 41, stl[2])

    # Heavy 3/4 Top Arch Header Bridge (x=5..42, y=2..12)
    c.chamfer_rect(5, 2, 42, 12, 2, cwh[4])
    c.chamfer_rect(6, 2, 41, 6, 1, whi[5])  # 3/4 sunlit arch roof plane
    c.rect(15, 3, 32, 5, stl[4])            # top sensor hump
    c.hline(6, 41, 7, whi[6])               # front brow highlight
    c.rect(14, 8, 33, 11, kur[2])           # overhead readout bezel

    c.outline_silhouette(ink)
    c.shadow_under(5, 43, 45, 46, asp[0])

    # Post-outline glowing header telemetry, pillar emitters & open-air cyan laser scan grid!
    c.hline(17, 30, 9, grn[5])
    c.hline(20, 27, 10, gls[6])
    for py in range(15, 37, 4):
        c.px(12, py, gls[6])
        c.px(35, py, gls[6])
        c.px(8, py, tel[4])
        c.px(39, py, tel[4])

    # Active horizontal cyan bio-scan laser curtain spanning open doorway (x=14..33)
    c.hline(14, 33, 23, gls[6])
    c.hline(14, 33, 24, whi[6])
    c.hline(14, 33, 25, tel[5])
    # Secondary dashed upper/lower laser grid lines
    for lx in range(15, 33, 2):
        c.px(lx, 18, gls[5])
        c.px(lx, 30, gls[5])
    # Glowing cyan foot-marker chevrons on threshold pad
    c.rect(19, 39, 21, 40, tel[5])
    c.rect(26, 39, 28, 40, tel[5])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-cry-pip (3x2 = 48x32, formClass B)
# Industrial cryogenic cooling manifold module with pressure gauges and bright cyan frost valves.
# ---------------------------------------------------------------------------
def make_cry_pip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy bolted deck support frame (x=4..43, y=23..28)
    c.rect(4, 23, 43, 28, kur[2])
    c.hline(4, 43, 23, ibu[5])
    c.rect(6, 7, 10, 24, stl[3])   # left stanchion
    c.rect(37, 7, 41, 24, stl[2])  # right stanchion

    # Upper & Lower horizontal frost-coated cryogenic header pipes (x=3..44)
    for py0 in (8, 17):
        c.rect(3, py0, 44, py0 + 4, stl[4])
        c.hline(3, 44, py0, whi[5])
        c.hline(3, 44, py0 + 1, cwh[4])
        c.hline(3, 44, py0 + 4, stl[2])
        # Pipe flange collars
        for fx in (11, 23, 35):
            c.rect(fx, py0 - 1, fx + 1, py0 + 5, ibu[6])

    # Three vertical cryo distribution risers (x=14..16, 23..25, 31..33, y=5..24)
    for rx in (14, 23, 31):
        c.rect(rx, 5, rx + 2, 24, cwh[4])
        c.vline(rx, 5, 24, whi[5])

    # Round pressure gauge housings at top of risers (y=3..7)
    for gx in (13, 30):
        c.rect(gx, 3, gx + 4, 7, stl[3])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline pressure gauge faces, bright cyan frost valves & cryo vapor wisps!
    for gx in (13, 30):
        c.rect(gx + 1, 4, gx + 3, 6, whi[6])
        c.px(gx + 2, 5, red[4])

    # Bright cyan frost-rimmed valve handwheels at x=15, 24, 32
    for vx, vy in ((15, 13), (24, 13), (32, 13)):
        c.ellipse(vx, vy, 2.3, 2.3, tel[5])
        c.ellipse(vx, vy, 1.3, 1.3, gls[6])
        c.px(vx, vy, whi[6])

    # Frosted rime patches & subtle cyan-white cryo mist wisps rising above center relief valve
    c.hline(16, 22, 9, gls[6])
    c.hline(26, 30, 18, gls[6])
    for mx, my, mcol in ((24, 2, whi[6]), (23, 3, gls[6]), (25, 3, gls[5]), (26, 1, gls[6]), (22, 1, gls[5])):
        c.px(mx, my, mcol)
    c.px(8, 25, org[5])
    c.px(39, 25, tel[5])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-cry-mon (3x2 = 48x32, formClass B, hang=True)
# Wall-mounted dark-glass sci-fi telemetry screen showing six glowing cyan cryopod life-sign bars.
# ---------------------------------------------------------------------------
def make_cry_mon() -> Canvas:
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
    org = R["orange"]

    # Wall-mount upper bulkhead brackets (hang=True: zero floor drop shadow!)
    for bx in (9, 34):
        c.rect(bx, 1, bx + 4, 3, stl[3])
        c.hline(bx + 1, bx + 3, 2, whi[5])

    # Wide Wall-Mounted Monitor Chassis (x=3..44, y=3..28)
    c.chamfer_rect(3, 3, 44, 28, 2, kur[2])
    # 4px deep 3/4 Top Bezel Hood (y=3..6)
    c.chamfer_rect(4, 3, 43, 6, 1, ibu[5])
    c.rect(4, 4, 10, 6, cwh[4])
    c.rect(37, 4, 43, 6, cwh[3])
    c.hline(4, 43, 6, whi[6])
    # Side & bottom titanium bezels
    c.rect(4, 7, 5, 27, cwh[4])
    c.rect(42, 7, 43, 27, cwh[2])
    c.hline(4, 43, 27, stl[4])

    c.outline_silhouette(ink)

    # Post-outline dark-glass screen displaying 6 glowing cyan cryopod life-sign cards (3x2 grid)
    c.rect(6, 7, 41, 26, ink)
    pod_slots = [
        (7, 8, True),
        (19, 8, True),
        (31, 8, True),
        (7, 17, True),
        (19, 17, False),  # Slot 5: amber thaw-sequence alert for visual interest
        (31, 17, True),
    ]
    for sx, sy, is_nominal in pod_slots:
        c.rect(sx, sy, sx + 9, sy + 7, gls[0])
        c.frame(sx, sy, sx + 9, sy + 7, gls[2] if is_nominal else org[3])
        # Mini vertical pod icon on left of card
        c.rect(sx + 1, sy + 2, sx + 2, sy + 5, gls[6] if is_nominal else org[5])
        c.px(sx + 1, sy + 2, whi[6])
        # Glowing life-sign bars & vitals pip on right of card
        c.hline(sx + 4, sx + 8, sy + 2, gls[6] if is_nominal else org[5])
        c.hline(sx + 4, sx + 7, sy + 4, tel[5] if is_nominal else org[4])
        c.hline(sx + 4, sx + 8, sy + 5, grn[5] if is_nominal else whi[6])

    # Lower bezel status LEDs
    c.px(10, 27, grn[5])
    c.px(12, 27, gls[6])
    c.px(36, 27, org[5])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-cry-grd (3x2 = 48x32, formClass B, decal=True)
# Flat brushed-steel sci-fi floor vent grating rimmed with yellow-and-black caution stripes.
# ---------------------------------------------------------------------------
def make_cry_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    lan = R["lane"]
    pav = R["pavement"]
    org = R["orange"]
    gls = R["glass"]

    # Flat flush floor decal (NO vertical wall, NO cast shadow, NO dark silhouette box)
    # Outer recessed deck plate (x=2..45, y=3..28)
    c.chamfer_rect(2, 3, 45, 28, 3, tar[1])

    # Yellow-and-charcoal diagonal caution hazard stripe border (3px wide rim)
    for y in range(4, 28):
        for x in range(3, 45):
            in_outer = True
            dy_t, dy_b = y - 4, 27 - y
            ins = max(0, 2 - min(dy_t, dy_b))
            if x < 3 + ins or x > 44 - ins:
                in_outer = False
            if not in_outer:
                continue
            if 6 <= x <= 41 and 7 <= y <= 24:
                continue
            stripe = ((x + y) // 3) % 2 == 0
            c.px(x, y, org[4] if stripe else tar[0])

    # Inner recessed brushed-steel drainage grating frame (x=6..41, y=7..24)
    c.rect(6, 7, 41, 24, lan[3])
    c.hline(6, 41, 7, tar[1])
    c.vline(6, 7, 24, tar[1])
    c.rect(7, 8, 40, 23, tar[0])

    # 3 Grating bays separated by brushed-steel cross-beams (x=18, x=29)
    for bay_x0, bay_x1 in ((8, 17), (19, 28), (30, 39)):
        for gy in range(9, 23, 2):
            c.hline(bay_x0, bay_x1, gy, lan[2])
            c.hline(bay_x0 + 1, bay_x1 - 1, gy + 1, gls[2] if (gy % 4 == 1) else tar[0])
        # Subtle cryogenic frost glint along middle grate bars
        c.px(bay_x0 + 2, 13, gls[4])
        c.px(bay_x1 - 2, 17, gls[4])

    c.rect(18, 8, 18, 23, pav[3])
    c.rect(29, 8, 29, 23, pav[3])
    # Corner recessed deck bolts
    for bx, by in ((7, 8), (40, 8), (7, 23), (40, 23)):
        c.px(bx, by, pav[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-cry-pod", 2, 3, "Class B", make_cry_pod),
    ("sf-w04-cry-bed", 3, 2, "Class B", make_cry_bed),
    ("sf-w04-cry-con", 3, 2, "Class B", make_cry_con),
    ("sf-w04-cry-tnk", 3, 3, "Class B", make_cry_tnk),
    ("sf-w04-cry-lkr", 2, 3, "Class B", make_cry_lkr),
    ("sf-w04-cry-crt", 2, 2, "Class B", make_cry_crt),
    ("sf-w04-cry-scn", 3, 3, "Class B", make_cry_scn),
    ("sf-w04-cry-pip", 3, 2, "Class B", make_cry_pip),
    ("sf-w04-cry-mon", 3, 2, "Class B (hang)", make_cry_mon),
    ("sf-w04-cry-grd", 3, 2, "Class B (decal)", make_cry_grd),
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
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b01 Cryosleep Bay (4x QA + 1x | hunter-gate.json)",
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

    verify_against_catalog("sf04_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
