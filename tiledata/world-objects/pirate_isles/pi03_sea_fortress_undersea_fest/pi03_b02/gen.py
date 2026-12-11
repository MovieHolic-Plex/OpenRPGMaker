#!/usr/bin/env python3
"""1-Pass pixel-art generator for Pirate Isles PI03 batch pi03_b02.

Slug: pi03_sea_fortress_undersea_fest / Batch: pi03_b02
Title: 해저 유적·인어 신전 산호기둥·진주제단·수중아치 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, underwater top-left caustics)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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


def draw_coral_sprig(c: Canvas, bx: int, by: int, dir_x: int, ramp: list[RGBA], h: int = 6) -> None:
    """Draw a branching staghorn coral tuft anchored at (bx, by)."""
    c.line(bx, by, bx + dir_x * 2, by - h, ramp[3])
    c.line(bx + dir_x, by - 2, bx + dir_x * 4, by - h + 1, ramp[2])
    c.line(bx, by - 3, bx - dir_x * 2, by - h + 2, ramp[4])
    c.px(bx + dir_x * 2, by - h, ramp[5])
    c.px(bx + dir_x * 4, by - h + 1, ramp[4])
    c.px(bx - dir_x * 2, by - h + 2, ramp[5])


# ---------------------------------------------------------------------------
# 1. pi-w03-sea-pil (2x4 = 32x64, formClass C)
# Fluted ancient marble underwater ruin column entwined with pink coral and swaying kelp fronds.
# ---------------------------------------------------------------------------
def make_sea_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    cw = R["coolwhite"]
    ti = R["tile"]
    tl = R["teal"]
    pk = R["pink"]
    fl = R["foliage"]
    yl = R["yellow"]

    # Stepped 3/4 sea-marble temple plinth base (x=5..26, y=50..59)
    c.poly([(7, 50), (24, 50), (26, 53), (5, 53)], cw[4])
    c.hline(7, 24, 50, cw[5])
    c.rect(5, 53, 26, 59, cw[3])
    c.rect(17, 53, 26, 59, ti[4])
    c.hline(5, 26, 53, cw[4])
    c.hline(5, 26, 59, ti[2])
    # Moulded torus ring collar at base of column shaft (y=47..50)
    c.ellipse(15.5, 49, 7.5, 2.2, cw[3])
    c.ellipse(15.0, 48.5, 6.5, 1.6, cw[5])

    # Fluted Marble Column Shaft (x=9..22, y=12..48)
    for y in range(12, 49):
        for x in range(9, 23):
            # Vertical fluting ribs across cylindrical marble curvature
            if x in (9, 10):
                col = cw[5]
            elif x in (11, 14, 17):
                col = cw[2] if x == 17 else cw[3]  # recessed flute grooves
            elif x in (12, 13, 15, 16):
                col = cw[4]
            elif x in (18, 19):
                col = ti[5]
            elif x == 20:
                col = ti[3]  # right flute groove
            else:
                col = ti[4]
            c.px(x, y, col)

    # Ancient weathered stone crack & chipped notch on right edge (y=26..29)
    c.line(13, 26, 20, 28, ti[2])
    c.line(14, 27, 19, 29, cw[5])
    c.px(22, 27, None)
    c.px(22, 28, None)
    c.px(21, 27, ti[2])

    # Carved Ionic Scroll Volute Capital & 3/4 Top Abacus Slab (x=5..26, y=4..13)
    c.poly([(7, 4), (24, 4), (26, 7), (5, 7)], cw[5])
    c.hline(5, 26, 7, cw[3])
    c.rect(6, 8, 25, 11, cw[4])
    c.hline(10, 21, 12, ti[3])
    # Twin Ionic spiral volute eyes on left (cx=8,cy=10) & right (cx=23,cy=10)
    for vx, shade_hi, shade_lo in ((8, cw[5], ti[3]), (23, cw[4], ti[2])):
        c.ellipse(vx, 10, 2.5, 2.5, shade_hi)
        c.ellipse_ring(vx, 10, 2, 2, shade_lo, 16)
        c.px(vx, 10, yl[4])

    # Spiraling serrated emerald kelp ribbon wrapping column shaft (y=17..52)
    kelp_pts = [
        (8, 49), (10, 46), (13, 43), (17, 40), (21, 37), (23, 34),
        (21, 31), (17, 29), (13, 26), (10, 23), (8, 20), (11, 17),
    ]
    for idx in range(len(kelp_pts) - 1):
        x0, y0 = kelp_pts[idx]
        x1, y1 = kelp_pts[idx + 1]
        c.line(x0, y0, x1, y1, fl[3])
        c.line(x0, y0 + 1, x1, y1 + 1, fl[2])
        # Serrated leaf notches along kelp ribbon
        c.px(x0 - 1 if idx % 2 == 0 else x0 + 1, y0 - 1, fl[5])
    # Free swaying serrated frond tip on upper-left (x=5..9, y=15..22)
    c.line(8, 20, 5, 16, fl[4])
    c.px(5, 15, fl[5])
    c.px(6, 18, fl[3])

    # Branching pink staghorn coral clusters at plinth base & mid-shaft
    draw_coral_sprig(c, 7, 54, -1, pk, h=7)
    draw_coral_sprig(c, 23, 55, 1, pk, h=6)
    draw_coral_sprig(c, 21, 38, 1, pk, h=5)
    # Turquoise sea-patina moss at base
    c.hline(8, 14, 58, tl[3])
    c.px(10, 57, tl[4])

    c.shadow_under(5, 26, 60, 61, ti[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w03-sea-alt (3x3 = 48x48, formClass B)
# Sculpted mother-of-pearl sea-temple altar cradling a radiant glowing pearl orb in a giant clam cradle.
# ---------------------------------------------------------------------------
def make_sea_alt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kn = R["kinari"]
    cw = R["coolwhite"]
    ti = R["tile"]
    tl = R["teal"]
    gl = R["glass"]
    pk = R["pink"]
    yl = R["yellow"]
    wh = R["white"]

    # Stepped Octagonal Sea-Temple Altar Pedestal (x=6..41, y=32..43)
    c.poly([(10, 32), (37, 32), (41, 36), (6, 36)], cw[4])
    c.hline(10, 37, 32, cw[5])
    c.rect(6, 36, 41, 43, ti[4])
    c.rect(8, 36, 32, 43, cw[3])
    c.hline(6, 41, 36, yl[4])  # Gilded temple collar band
    c.hline(6, 41, 43, ti[2])
    # Aquamarine wave relief panels set into front pedestal
    for px0 in (10, 21, 31):
        c.rect(px0, 38, px0 + 6, 41, tl[2])
        c.hline(px0 + 1, px0 + 5, 39, tl[4])
        c.px(px0 + 3, 39, gl[5])

    # GIANT SCALLOPED UPPER CLAM SHELL FAN (x=7..40, y=4..25)
    cx_s, cy_s = 23.5, 24.0
    for y in range(4, 26):
        for x in range(7, 41):
            dx = (x - cx_s) / 16.5
            dy = (y - cy_s) / 19.5
            r2 = dx * dx + dy * dy
            if dy <= 0.05 and r2 <= 1.0:
                ang = math.atan2(-dy, dx)  # 0..pi across fan
                rib_wave = math.sin(ang * 9.0)
                if r2 > 0.90 + 0.08 * rib_wave:
                    continue
                # Outer scalloped shell lip vs iridescent pink/aqua inner nacre
                if r2 > 0.72:
                    col = kn[5] if (x < 24 and rib_wave > 0) else (kn[3] if rib_wave > 0 else kn[2])
                elif r2 > 0.42:
                    col = pk[5] if rib_wave > 0.15 else (kn[4] if x < 24 else pk[3])
                else:
                    col = gl[5] if rib_wave > 0 else tl[4]
                c.px(x, y, col)

    # LOWER OPEN 3/4 CLAM BOWL CRADLE (x=7..40, y=23..33)
    c.ellipse(23.5, 27, 16.5, 5.8, kn[3])
    c.ellipse(23.5, 26, 15.0, 4.8, kn[5])
    c.ellipse(23.5, 25.5, 13.0, 3.8, pk[4])
    c.ellipse(23.5, 25.5, 10.5, 2.8, tl[3])
    # Scalloped front shell ribs on lower bowl lip (y=29..33)
    for rx in range(10, 39, 4):
        c.vline(rx, 29, 32, kn[4] if rx < 26 else kn[2])
        c.px(rx + 2, 31, kn[1])

    # Small flanking pink coral & gilded conch offerings at shell corners
    draw_coral_sprig(c, 7, 35, -1, pk, h=6)
    draw_coral_sprig(c, 40, 35, 1, pk, h=6)
    c.rect(11, 31, 13, 33, yl[4])
    c.rect(34, 31, 36, 33, yl[3])

    # RADIANT GIANT PEARL ORB resting in center of clam cradle (cx=23.5, cy=22.5, r=5.5)
    # Outer cyan/aqua aura ring inside shell hollow
    c.ellipse(23.5, 22.5, 6.8, 5.8, gl[5])
    # Pearl sphere body
    c.ellipse(23.5, 22.5, 5.2, 5.2, cw[3])
    c.ellipse(23.0, 22.0, 4.3, 4.3, kn[5])
    c.ellipse(22.5, 21.5, 3.0, 3.0, cw[5])

    c.shadow_under(6, 41, 44, 45, ti[0])
    c.outline_silhouette(ink)

    # Post-outline radiant glowing pearl core & bioluminescent shimmer sparkles (STRICT RULE 3)
    c.ellipse(22.2, 21.2, 1.8, 1.8, wh[6])
    for gx, gy in ((17, 22), (30, 22), (23, 16), (19, 18), (28, 18)):
        c.px_if_opaque(gx, gy, gl[6])
    c.px_if_opaque(21, 20, wh[6])
    c.px_if_opaque(25, 24, gl[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w03-sea-thr (3x3 = 48x48, formClass B)
# Regal underwater coral-and-pearlescent-stone sea king throne flanked by gilded tridents.
# ---------------------------------------------------------------------------
def make_sea_thr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cw = R["coolwhite"]
    kn = R["kinari"]
    ti = R["tile"]
    tl = R["teal"]
    gl = R["glass"]
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]

    # Two-stepped Sea-Marble & Gold Royal Dais (x=5..42, y=36..44)
    c.poly([(8, 36), (39, 36), (42, 40), (5, 40)], cw[4])
    c.hline(8, 39, 36, cw[5])
    c.rect(5, 40, 42, 44, ti[3])
    c.rect(7, 40, 34, 44, cw[3])
    c.hline(5, 42, 40, yl[4])
    # Royal aquamarine carpet runner flowing down front dais steps (x=18..29, y=34..44)
    c.poly([(19, 34), (28, 34), (30, 44), (17, 44)], tl[2])
    c.vline(18, 36, 44, yl[4])
    c.vline(29, 36, 44, yl[3])
    c.rect(20, 37, 27, 43, tl[3])

    # DRAMATIC BRANCHING PINK & CRIMSON CORAL CROWN CREST behind backrest (x=9..38, y=3..20)
    coral_branches = [
        (17, 14, 11, 6), (11, 6, 9, 4), (13, 8, 14, 4),
        (20, 12, 18, 3), (23, 11, 24, 3), (27, 12, 29, 4),
        (30, 14, 36, 6), (36, 6, 38, 4), (34, 8, 33, 4),
    ]
    for x0, y0, x1, y1 in coral_branches:
        c.line(x0, y0, x1, y1, rd[3] if x0 > 24 else pk[3])
        c.line(x0 - 1, y0, x1 - 1, y1, pk[4] if x0 <= 26 else pk[2])
        c.px(x1, y1, pk[5])

    # High Scallop-Carved Pearlescent Throne Backrest (x=14..33, y=8..28)
    c.ellipse(23.5, 19, 9.5, 11.0, kn[3])
    c.ellipse(23.0, 18.5, 8.2, 9.8, kn[4])
    # Gold border & turquoise seashell fan inlay on backrest
    c.ellipse_ring(23.5, 19, 8.8, 10.2, yl[4], 48)
    for ang_i in (-2, -1, 0, 1, 2):
        c.line(23, 25, 23 + ang_i * 3, 12 + abs(ang_i), tl[3] if ang_i >= 0 else tl[4])
    # Golden sea-crown emblem at top of backrest (x=21..26, y=10..13)
    c.rect(21, 11, 26, 12, yl[4])
    c.px(21, 10, yl[5])
    c.px(23, 9, yl[5])
    c.px(26, 10, yl[4])

    # 3/4 Sea-Velvet Throne Seat Cushion & Pearlescent Base Box (x=14..33, y=26..37)
    c.poly([(15, 26), (32, 26), (34, 30), (13, 30)], tl[4])
    c.hline(15, 32, 26, gl[5])
    c.rect(14, 31, 33, 37, cw[3])
    c.hline(14, 33, 31, yl[4])
    c.rect(18, 33, 29, 36, tl[2])

    # Scrolled Nacre-and-Gold Shell Armrests (left x=11..15, right x=32..36, y=21..37)
    for ax0, ax1, hi in ((11, 15, kn[5]), (32, 36, kn[3])):
        c.rect(ax0, 23, ax1, 37, kn[3] if ax0 > 20 else kn[4])
        c.hline(ax0, ax1, 23, hi)
        c.ellipse((ax0 + ax1) * 0.5, 23, 2.5, 2.0, yl[4])
        c.vline(ax0 if ax0 < 20 else ax1, 24, 36, yl[3])

    # TWIN FLANKING GILDED SEA-KING TRIDENTS (left x=6..10, right x=37..41, y=6..39)
    for tx in (8, 39):
        # Golden trident shaft
        c.vline(tx, 12, 39, yl[4])
        c.vline(tx + 1 if tx < 20 else tx - 1, 12, 39, ch[4])
        # Trident crossbar & 3 barbed golden prongs (y=6..14)
        c.hline(tx - 2, tx + 2, 13, yl[4])
        c.hline(tx - 2, tx + 2, 14, ch[4])
        c.vline(tx - 2, 8, 13, yl[4])
        c.vline(tx, 6, 13, yl[5])
        c.vline(tx + 2, 8, 13, yl[3])
        c.px(tx - 3, 9, yl[4])
        c.px(tx + 3, 9, ch[5])

    c.shadow_under(5, 42, 45, 45, ti[0])
    c.outline_silhouette(ink)

    # Post-outline glowing cyan sea-gems on trident collars & throne crown
    c.px(8, 13, gl[6])
    c.px(39, 13, gl[6])
    c.px(23, 11, wh[6])
    c.px(24, 11, gl[6])
    c.px_if_opaque(8, 6, wh[6])
    c.px_if_opaque(39, 6, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w03-sea-st (2x4 = 32x64, formClass C)
# Weathered turquoise-patina underwater statue of a bearded sea deity wielding a bronze trident.
# ---------------------------------------------------------------------------
def make_sea_st() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    ms = R["moss"]
    tl = R["teal"]
    ti = R["tile"]
    st = R["stone"]
    cw = R["coolwhite"]
    pk = R["pink"]
    yl = R["yellow"]
    ch = R["cha"]
    gl = R["glass"]

    # Tall Carved Atlantean Pedestal Base (x=6..24, y=45..59)
    c.poly([(8, 45), (22, 45), (24, 48), (6, 48)], ms[4])
    c.hline(8, 22, 45, cw[4])
    c.rect(6, 48, 24, 59, ti[3])
    c.rect(7, 48, 18, 59, ms[2])
    c.hline(6, 24, 48, ms[4])
    c.hline(6, 24, 57, ms[3])
    c.hline(6, 24, 59, ti[1])
    # Carved sunken wave scroll panel on pedestal front (x=9..21, y=50..55)
    c.rect(9, 50, 21, 55, ti[2])
    for wx in range(10, 21, 3):
        c.px(wx, 52, tl[4])
        c.px(wx + 1, 53, tl[3])
    # Small pink reef coral growing at pedestal foot
    draw_coral_sprig(c, 7, 59, -1, pk, h=5)

    # WEATHERED TURQUOISE-PATINA SEA DEITY STATUE (x=8..22, y=7..45)
    # Swirling sea-foam & scaled merman/robe lower base (y=32..45)
    c.poly([(11, 31), (19, 31), (22, 45), (8, 45)], ms[2])
    c.poly([(11, 31), (16, 31), (17, 45), (9, 45)], ms[3])
    #Diagonal carved robe folds & patina highlights
    c.line(11, 32, 9, 44, ms[5])
    c.line(14, 32, 12, 44, tl[4])
    c.line(17, 33, 19, 44, ti[2])
    c.line(15, 35, 16, 44, ms[4])

    # Heroic sculpted chest, shoulder toga drape & belt (x=9..21, y=19..31)
    c.rect(10, 20, 19, 31, ms[3])
    c.rect(11, 20, 15, 29, ms[4])
    c.vline(10, 20, 29, ms[5])
    # Diagonal sea-god sash & golden shell belt clasp
    c.line(10, 20, 18, 29, tl[4])
    c.hline(11, 19, 30, tl[2])
    c.rect(14, 29, 16, 31, yl[3])
    # Left arm resting on hip / sea-cloak (x=7..10, y=21..29)
    c.rect(8, 21, 10, 28, ms[4])
    c.vline(8, 21, 27, ms[5])
    # Right arm raised outward gripping the bronze trident shaft (x=19..24, y=19..24)
    c.line(19, 22, 24, 20, ms[3])
    c.line(19, 23, 24, 21, ms[2])

    # Bearded Sea-God Head & Spiked Sea-King Crown (x=11..18, y=7..20)
    c.rect(12, 11, 17, 17, ms[4])
    c.px(13, 13, ti[1])  # deep-set statue eye shadow
    c.px(16, 13, ti[1])
    c.vline(14, 13, 15, ms[5])  # nose bridge
    # Flowing forked Poseidon beard cascading over chest (x=11..18, y=15..22)
    c.poly([(11, 15), (18, 15), (17, 22), (15, 20), (13, 22)], ms[4])
    c.vline(12, 16, 21, cw[4])
    c.vline(14, 16, 20, ms[5])
    c.vline(16, 16, 21, ms[3])
    # Patina-and-gold spiked sea crown (y=7..11)
    c.hline(11, 18, 10, tl[4])
    c.px(11, 8, ms[5])
    c.px(14, 7, yl[4])
    c.px(15, 8, ms[5])
    c.px(18, 8, tl[4])

    # TALL BRONZE TRIDENT held upright on right (x=21..27, y=3..46)
    c.vline(24, 11, 46, ch[5])
    c.vline(25, 11, 46, ch[3])
    # Ornate bronze crossbar & 3 sharp trident tines (y=3..12)
    c.hline(21, 27, 11, yl[4])
    c.hline(22, 26, 12, ch[4])
    c.vline(21, 5, 11, yl[4])
    c.vline(24, 3, 11, yl[5])
    c.vline(27, 5, 11, ch[5])
    c.px(20, 6, yl[4])
    c.px(28, 6, ch[4])

    c.shadow_under(6, 25, 60, 61, ti[0])
    c.outline_silhouette(ink)

    # Post-outline bronze trident tip & glowing sea-gem collar glint
    c.px_if_opaque(24, 3, R["white"][6])
    c.px(24, 11, gl[6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w03-sea-arc (4x4 = 64x64, formClass C)
# Carved aquamarine-veined sunken stone archway etched with glowing cyan sea-rune glyphs.
# ---------------------------------------------------------------------------
def make_sea_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"][0]
    ti = R["tile"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    pk = R["pink"]
    fl = R["foliage"]
    yl = R["yellow"]
    wh = R["white"]

    # Stepped Atlantean Pediment & 3/4 Sunlit Entablature Lintel (x=4..59, y=4..19)
    # Central stepped temple pediment crest (x=18..45, y=4..9)
    c.poly([(22, 4), (41, 4), (46, 9), (17, 9)], cw[4])
    c.hline(22, 41, 4, cw[5])
    c.rect(19, 6, 44, 9, ti[4])
    # Wide 3/4 top stone cornice ledge (x=4..59, y=9..12)
    c.poly([(6, 9), (57, 9), (59, 12), (4, 12)], cw[4])
    c.hline(6, 48, 9, cw[5])
    # Carved Atlantean frieze entablature (x=5..58, y=13..19)
    c.rect(5, 13, 58, 19, ti[4])
    c.rect(5, 13, 36, 19, ti[5])
    c.hline(5, 58, 13, yl[3])
    c.hline(5, 58, 19, ti[2])
    # Weathered sunken ruin chip on upper-right cornice corner (x=54..59, y=9..12)
    c.rect(56, 9, 59, 11, None)
    draw_coral_sprig(c, 53, 12, 1, pk, h=6)

    # TWIN FLUTED ATLANTEAN PORTAL PILLARS (left x=6..19, right x=44..57, y=20..59)
    for px0, px1, is_left in ((6, 19, True), (44, 57, False)):
        base_col = ti[4] if is_left else ti[3]
        hi_col = cw[4] if is_left else ti[5]
        c.rect(px0, 20, px1, 53, base_col)
        c.vline(px0, 20, 53, hi_col)
        c.vline(px1, 20, 53, ti[2])
        # Recessed dark rune channel down center of each pillar (width 6px)
        rx0 = px0 + 4
        c.rect(rx0, 22, rx0 + 5, 51, ti[1])
        c.frame(rx0 - 1, 21, rx0 + 6, 52, ti[5] if is_left else ti[4])
        # Horizontal ashlar stone joints
        for jy in (28, 36, 44):
            c.hline(px0, rx0 - 1, jy, ti[2])
            c.hline(rx0 + 6, px1, jy, ti[2])
        # Stepped wide pillar plinth base (y=53..60)
        c.poly([(px0 - 1, 53), (px1 + 1, 53), (px1 + 2, 55), (px0 - 2, 55)], hi_col)
        c.rect(px0 - 2, 55, px1 + 2, 60, ti[3] if is_left else ti[2])
        c.hline(px0 - 2, px1 + 2, 60, ti[1])

    # Archway Corbelled Soffit & 3/4 Inner Left Jamb Depth (open center x=20..43, y=20..60)
    # Stepped Atlantean arch shoulders (y=20..27)
    c.poly([(20, 20), (28, 20), (20, 28)], ti[3])
    c.poly([(43, 20), (35, 20), (43, 28)], ti[2])
    # 3/4 Inner left pillar thickness wall (x=20..22, y=26..59)
    c.rect(20, 26, 22, 59, ti[2])
    c.vline(22, 26, 59, ti[1])
    # Golden trident keystone medallion centered at arch crown (x=29..34, y=14..21)
    c.poly([(28, 14), (35, 14), (34, 22), (29, 22)], cw[4])
    c.frame(29, 15, 34, 21, yl[4])

    # Reef coral & serrated kelp growing around sunken pillar bases
    draw_coral_sprig(c, 5, 58, -1, pk, h=7)
    draw_coral_sprig(c, 57, 59, 1, pk, h=6)
    # Small swaying kelp shoot at left inner base
    c.line(18, 60, 16, 51, fl[3])
    c.px(15, 53, fl[5])
    c.px(17, 55, fl[4])
    c.px(16, 50, fl[5])

    c.shadow_under(4, 22, 61, 62, ti[0])
    c.shadow_under(42, 59, 61, 62, ti[0])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOWING CYAN ATLANTEAN SEA-RUNE GLYPHS & KEYSTONE ORB (STRICT RULE 3)
    def draw_rune_glyph(rx: int, ry: int, kind: int) -> None:
        # Soft teal glow halo inside dark rune channel + crisp bright cyan-white rune strokes
        c.rect(rx, ry, rx + 3, ry + 5, tl[2])
        if kind == 0:
            # Trident-wave rune
            c.vline(rx + 1, ry, ry + 5, gl[6])
            c.px(rx, ry + 1, gl[5])
            c.px(rx + 3, ry + 1, gl[5])
            c.hline(rx, rx + 3, ry + 3, tl[5])
            c.px(rx + 1, ry + 2, wh[6])
        elif kind == 1:
            # Diamond-spiral sea rune
            c.hline(rx + 1, rx + 2, ry, gl[6])
            c.vline(rx, ry + 1, ry + 3, gl[5])
            c.vline(rx + 3, ry + 1, ry + 3, tl[5])
            c.hline(rx + 1, rx + 2, ry + 4, gl[6])
            c.px(rx + 1, ry + 2, wh[6])
        else:
            # Chevron current rune
            c.line(rx, ry + 1, rx + 2, ry, gl[6])
            c.line(rx, ry + 3, rx + 3, ry + 2, tl[5])
            c.line(rx + 1, ry + 5, rx + 3, ry + 4, gl[6])
            c.px(rx + 2, ry + 2, wh[6])

    for idx, ry in enumerate((24, 33, 42)):
        draw_rune_glyph(11, ry, idx)
        draw_rune_glyph(49, ry, (idx + 1) % 3)

    # Glowing frieze wave-runes across top lintel (y=15..17)
    for lx in (10, 16, 22, 38, 44, 50):
        c.hline(lx, lx + 3, 16, tl[4])
        c.px(lx + 1, 15, gl[6])
        c.px(lx + 2, 16, wh[6])
    # Keystone radiant cyan gem
    c.rect(31, 17, 32, 19, gl[6])
    c.px(31, 17, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w03-sea-hrp (2x3 = 32x48, formClass B)
# Ornate curved coral-and-gold underwater mermaid harp strung with shimmering pearl-like strings.
# ---------------------------------------------------------------------------
def make_sea_hrp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    pk = R["pink"]
    kn = R["kinari"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    ti = R["tile"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]

    # Scalloped Mother-of-Pearl & Gilded Shell Pedestal Base (x=6..26, y=37..44)
    c.ellipse(16, 41, 10, 3.2, kn[3])
    c.ellipse(16, 40, 9, 2.6, kn[5])
    c.hline(8, 24, 43, yl[3])
    c.hline(9, 23, 39, yl[4])
    for sx in range(9, 24, 3):
        c.vline(sx, 40, 42, pk[3] if sx % 2 == 0 else kn[4])

    # Delicate Shimmering Pearl Strings (drawn BEFORE frame edges so endpoints tuck cleanly into neck & soundbox!)
    string_xs = [11, 13, 15, 17, 19, 21]
    for idx, sx in enumerate(string_xs):
        y_top = 8 + idx
        y_bot = 37 - idx * 2
        c.vline(sx, y_top, y_bot, gl[5] if idx % 2 == 0 else cw[4])

    # LEFT FOREPILLAR: Tall Sculpted Pink-Coral & Gold Column with Seahorse/Volute Scroll Crown (x=6..10, y=5..39)
    for y in range(7, 39):
        curve_x = 7 + int(round(1.2 * math.sin((y - 7) / 31.0 * math.pi)))
        c.px(curve_x, y, pk[5])
        c.px(curve_x + 1, y, pk[3])
        c.px(curve_x + 2, y, yl[4] if y % 4 != 0 else ch[4])
    # Golden shell scroll volute at top-left crown (x=5..11, y=4..9)
    c.ellipse(8, 6.5, 3.0, 2.5, yl[4])
    c.ellipse(8, 6.5, 1.8, 1.5, pk[4])
    c.px(7, 5, yl[5])
    # Coral branches sprouting gently off outer left pillar
    c.line(7, 18, 5, 15, pk[4])
    c.px(5, 14, pk[5])
    c.line(8, 28, 5, 26, pk[3])

    # TOP S-CURVED GILDED HARMONIC NECK (x=9..25, y=5..15)
    for x in range(9, 25):
        t = (x - 9) / 15.0
        yn = int(round(6 + 6.5 * (t * t) - 1.5 * math.sin(t * math.pi * 1.5)))
        c.px(x, yn, yl[5])
        c.px(x, yn + 1, yl[4])
        c.px(x, yn + 2, ch[4])
        if x in string_xs:
            c.px(x, yn + 1, cw[5])  # Pearl tuning pegs!

    # RIGHT ANGLED NACRE & TURQUOISE RESONATOR SOUNDBOX (x=14..26, y=13..39)
    c.poly([(22, 13), (26, 14), (19, 39), (14, 38)], kn[4])
    c.poly([(24, 14), (26, 14), (19, 39), (17, 39)], tl[3])
    c.line(22, 13, 14, 38, yl[4])
    c.line(26, 14, 19, 39, ch[4])
    # Golden wave & gem inlays along soundbox
    for sy_off in (18, 24, 30, 35):
        sx_mid = 23 - (sy_off - 14) // 4
        c.px(sx_mid, sy_off, yl[4])

    c.shadow_under(7, 25, 45, 45, ti[0])
    c.outline_silhouette(ink)

    # Post-outline luminous pearl beads along the harp strings (STRICT RULE 3)
    for idx, sx in enumerate(string_xs):
        y_mid1 = 13 + idx
        y_mid2 = 20 + idx // 2
        c.px_if_opaque(sx, y_mid1, wh[6])
        if y_mid2 < 35 - idx * 2:
            c.px_if_opaque(sx, y_mid2, gl[6])
    c.px_if_opaque(7, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w03-sea-amp (2x2 = 32x32, formClass B)
# Cluster of barnacle-crusted ancient terracotta amphora vases half-buried in seabed sand.
# ---------------------------------------------------------------------------
def make_sea_amp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    bk = R["brick"]
    rt = R["rooftile"]
    ak = R["aka"]
    cr = R["cream"]
    sw = R["straw"]
    cw = R["coolwhite"]
    ti = R["tile"]
    tl = R["teal"]
    pk = R["pink"]
    fl = R["foliage"]

    # Rippled Seabed Sand Mound Base (x=3..28, y=21..29)
    c.ellipse(16, 25.5, 12.5, 3.8, sw[2])
    c.ellipse(15.5, 25.0, 11.0, 3.0, cr[3])
    c.hline(7, 22, 24, cr[4])

    # 1) Tall Upright Terracotta Amphora at Back-Left (x=6..16, y=4..24)
    # Twin curved ceramic ear handles
    c.ellipse_ring(7, 9, 2, 3, bk[3], 20)
    c.ellipse_ring(15, 9, 2, 3, bk[2], 20)
    # Pointed-base amphora belly & narrow neck
    c.ellipse(11, 15, 4.8, 6.8, bk[3])
    c.ellipse(10, 14, 3.2, 5.2, bk[5])
    c.rect(9, 6, 13, 10, bk[3])
    c.vline(10, 6, 10, bk[5])
    # Flared ceramic lip & dark hollow interior mouth (3/4 top ellipse)
    c.ellipse(11, 5.5, 3.0, 1.4, bk[5])
    c.hline(10, 12, 5, ink)
    # Ancient Greek dark cobalt wave band around shoulder
    c.hline(7, 15, 13, ti[1])
    c.hline(7, 15, 14, bk[2])
    c.px(9, 13, cw[4])
    c.px(12, 13, cw[4])

    # 2) Tilted Half-Buried Shipwreck Amphora Leaning Right (x=14..27, y=11..26)
    c.ellipse(20, 19, 5.5, 5.0, ak[3])
    c.ellipse(19, 18, 4.0, 3.6, ak[5])
    # Tilted neck & open dark mouth facing upper-right (x=22..27, y=12..17)
    c.poly([(21, 15), (25, 12), (27, 15), (23, 18)], ak[4])
    c.ellipse(26, 14, 1.6, 2.2, ak[5])
    c.vline(26, 13, 15, ink)
    # Upper handle loop on tilted amphora
    c.line(18, 14, 22, 12, ak[5])
    c.line(22, 12, 23, 14, ak[4])

    # 3) Small Barnacle-Crusted Jar Nestled Front-Left (x=6..14, y=18..27)
    c.ellipse(10, 23, 3.8, 3.5, rt[3])
    c.ellipse(9, 22, 2.4, 2.2, rt[5])
    c.hline(8, 12, 19, rt[5])
    c.hline(9, 11, 19, ink)

    # Calcareous Pale Barnacle Clusters, Pink Reef Coral & Sea-Moss
    for bx, by in ((12, 17), (13, 18), (11, 19), (18, 21), (19, 22), (21, 21)):
        c.px(bx, by, cw[5] if (bx + by) % 2 == 0 else cw[3])
    draw_coral_sprig(c, 16, 24, -1, pk, h=5)
    c.line(22, 25, 24, 20, fl[3])
    c.px(25, 21, fl[5])
    c.hline(14, 21, 25, tl[2])

    c.shadow_under(5, 27, 29, 30, ti[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. pi-w03-sea-orb (2x3 = 32x48, formClass B)
# Twisted coral pedestal cradling a glowing bioluminescent cyan sea-lantern glass orb.
# ---------------------------------------------------------------------------
def make_sea_orb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    pk = R["pink"]
    rd = R["red"]
    ti = R["tile"]
    tl = R["teal"]
    gl = R["glass"]
    ms = R["moss"]
    yl = R["yellow"]
    wh = R["white"]

    # Reef Rock & Shell Seabed Base (x=6..25, y=38..44)
    c.ellipse(15.5, 41.5, 9.5, 3.0, ti[2])
    c.ellipse(15.0, 40.5, 8.2, 2.5, ti[4])
    c.hline(9, 21, 39, ms[4])
    draw_coral_sprig(c, 8, 42, -1, pk, h=5)
    draw_coral_sprig(c, 23, 42, 1, pk, h=4)

    # Twisted Double-Helix Pink-Coral & Verdigris Pedestal Stem (x=11..20, y=20..39)
    for y in range(20, 40):
        t = (y - 20) / 19.0
        ox = int(round(2.3 * math.sin(t * math.pi * 2.2)))
        # Strand A (pink living coral)
        xa = 15 + ox
        c.px(xa - 1, y, pk[4])
        c.px(xa, y, pk[3])
        c.px(xa + 1, y, rd[2])
        # Strand B (turquoise patina stone)
        xb = 16 - ox
        c.px(xb - 1, y, tl[4])
        c.px(xb, y, tl[2])

    # Four Branching Coral Cradle Prongs gripping the Glass Orb (x=7..24, y=13..21)
    c.line(13, 21, 8, 15, pk[4])
    c.line(14, 21, 9, 16, pk[3])
    c.line(18, 21, 23, 15, pk[3])
    c.line(17, 21, 22, 16, rd[2])

    # BIOLUMINESCENT CYAN SEA-LANTERN GLASS ORB (cx=15.5, cy=13.0, r=6.8)
    c.ellipse(15.5, 13.0, 6.8, 6.8, gl[2])
    c.ellipse(15.5, 13.0, 5.8, 5.8, tl[3])
    c.ellipse(15.0, 12.5, 4.6, 4.6, gl[4])
    # Golden shell crown finial atop glass orb (x=13..18, y=4..6)
    c.hline(13, 18, 6, yl[4])
    c.rect(14, 4, 17, 5, yl[4])
    c.px(15, 3, yl[5])

    # Front short coral cradle claws overlapping lower glass rim
    c.line(14, 21, 12, 18, pk[5])
    c.line(17, 21, 19, 18, pk[3])

    c.shadow_under(6, 25, 45, 45, ti[0])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOWING BIOLUMINESCENT JELLYFISH & SPECULAR GLASS HIGHLIGHTS (STRICT RULE 3)
    # Glowing jellyfish bell inside orb (x=13..18, y=9..13)
    c.ellipse(15.5, 11.0, 2.8, 2.0, gl[6])
    c.hline(14, 17, 10, wh[6])
    c.hline(13, 18, 11, wh[6])
    c.hline(13, 18, 12, tl[5])
    # Trailing glowing jellyfish tentacles inside cyan orb (y=13..17)
    for tx, ty_end in ((14, 16), (15, 17), (17, 16)):
        c.vline(tx, 13, ty_end, gl[6])
    c.px(15, 15, wh[6])
    # Crisp top-left curved glass reflection glint
    c.px(11, 9, wh[6])
    c.px(12, 8, gl[6])
    c.px(11, 10, gl[6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w03-sea-kel (2x4 = 32x64, formClass C)
# Tall billowing cluster of serrated emerald underwater giant kelp stalks with air bladders.
# STRICT RULE 3: Serrated organic swaying fronds (NEVER smooth ovals).
# ---------------------------------------------------------------------------
def make_sea_kel() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    fl = R["foliage"]
    lw = R["lawn"]
    gn = R["green"]
    yl = R["yellow"]
    ti = R["tile"]
    pk = R["pink"]

    def draw_serrated_frond(
        sx: int,
        sy: int,
        dir_x: int,
        length: int,
        droop: int,
        bright: bool,
    ) -> None:
        """Sculpt an organic curved kelp blade with sawtooth serrations & basal gas bladder."""
        # Round golden-emerald pneumatocyst (air bladder) where blade joins stipe!
        bx = sx + dir_x
        c.rect(bx, sy - 1, bx + dir_x, sy, yl[4] if bright else gn[4])
        c.px(bx, sy - 1, yl[5] if bright else gn[5])

        # Curved central midrib & serrated sawtooth ribbon margins
        for step in range(1, length + 1):
            t = step / max(1, length)
            fx = sx + dir_x * (step + 1)
            # Wave undulation + natural current arch
            fy = int(round(sy - 2.2 * math.sin(t * math.pi) + droop * (t * t)))
            w_half = 2 if (0.18 < t < 0.72) else 1
            # Sawtooth serration teeth every 2px along upper & lower margins!
            tooth_up = 1 if (step % 2 == 1 and step < length) else 0
            tooth_dn = 1 if (step % 3 == 0 and step < length - 1) else 0

            top_col = fl[5] if bright else lw[4]
            mid_col = fl[4] if bright else fl[3]
            bot_col = fl[2] if bright else fl[1]

            for dy in range(-w_half - tooth_up, w_half + tooth_dn + 1):
                if dy < 0:
                    col = fl[6] if (bright and dy == -w_half - tooth_up and tooth_up) else top_col
                elif dy == 0:
                    col = mid_col
                else:
                    col = bot_col
                c.px(fx, fy + dy, col)
        # Tapered whipping frond tip
        tip_x = sx + dir_x * (length + 2)
        tip_y = int(round(sy + droop)) + 1
        c.px(tip_x, tip_y, fl[5] if bright else lw[4])

    # Seabed reef rock & tangled kelp holdfast roots (x=6..25, y=54..60)
    c.poly([(8, 55), (23, 55), (25, 59), (6, 59)], ti[2])
    c.poly([(9, 54), (19, 54), (21, 57), (8, 57)], ti[3])
    draw_coral_sprig(c, 23, 58, 1, pk, h=5)

    # THREE SINUOUS S-CURVING GIANT KELP STIPES (stalks) swaying in ocean current:
    # Back-right stalk (y=10..56), Left stalk (y=6..56), Center hero stalk (y=3..57)
    stalk_specs = [
        (20, 11, 56, 1.2, False),  # Right stalk
        (10, 7, 56, 0.0, True),    # Left sunlit stalk
        (15, 4, 57, 2.2, True),    # Center tallest hero stalk
    ]

    for base_x, y_top, y_bot, phase, is_bright in stalk_specs:
        stipe_xs: dict[int, int] = {}
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / max(1, y_bot - y_top)
            sx = int(round(base_x + 2.4 * math.sin(t * math.pi * 2.2 + phase)))
            stipe_xs[y] = sx
            c.px(sx, y, lw[4] if is_bright else fl[3])
            c.px(sx + 1, y, fl[2] if is_bright else fl[1])

        # Alternating serrated fronds & golden air-bladders climbing each stalk
        dir_toggle = -1 if base_x <= 15 else 1
        for fy in range(y_top + 4, y_bot - 5, 6):
            sx = stipe_xs[fy]
            # Keep fronds comfortably inside 32px width with natural sway
            max_len = (sx - 3) if dir_toggle < 0 else (28 - sx)
            flen = max(4, min(8, max_len - 1))
            droop = 1 if fy < 26 else 2
            draw_serrated_frond(sx, fy, dir_toggle, flen, droop, bright=(is_bright and dir_toggle < 0 or fy < 22))
            dir_toggle *= -1

        # Crown serrated apical frond plume curving up from stalk apex
        apex_x = stipe_xs[y_top]
        c.line(apex_x, y_top, apex_x + 2, y_top - 2, fl[5])
        c.px(apex_x + 1, y_top - 2, fl[6])
        c.px(apex_x + 3, y_top - 1, lw[5])

    # Root holdfast tendrils gripping the reef rock (y=54..59)
    for rx in (9, 12, 15, 18, 21):
        c.line(rx, 54, rx - 1 if rx < 15 else rx + 1, 59, fl[2])

    c.shadow_under(6, 25, 60, 61, ti[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. pi-w03-sea-mos (3x3 = 48x48, formClass B, decal=True)
# Flat ancient sunken turquoise-and-gold mosaic floor medallion depicting waves and sea serpents.
# STRICT RULE 3: decal=True -> flat walkable floor decal, NO black/ink silhouette box or drop shadow!
# ---------------------------------------------------------------------------
def make_sea_mos() -> Canvas:
    c = Canvas(3, 3)  # 48x48, flat walkable floor medallion (decal=True)
    ti = R["tile"]
    tl = R["teal"]
    gl = R["glass"]
    cr = R["cream"]
    yl = R["yellow"]
    ch = R["cha"]
    ms = R["moss"]
    sw = R["straw"]

    cx, cy = 23.5, 23.5
    rx_max, ry_max = 20.5, 19.5

    # Flat ancient circular mosaic floor medallion laid in 2x2 stone tesserae with fine grout lines
    for y in range(3, 45):
        for x in range(3, 45):
            dx = (x - cx) / rx_max
            dy = (y - cy) / ry_max
            r = math.sqrt(dx * dx + dy * dy)
            if r > 1.0:
                continue

            # Authentic weathered ruin breaks along outer edge (irregular missing tesserae notches)
            ang = math.atan2(dy, dx)
            chip = (
                (r > 0.88 and 0.55 < ang < 0.92)
                or (r > 0.90 and -2.35 < ang < -1.95)
                or (r > 0.92 and 2.5 < ang < 2.8)
            )
            if chip:
                continue

            # Tesserae grout grid (subtle 1px stone mortar seam between small 3x3 mosaic tiles)
            is_grout = (x % 3 == 0) or (y % 3 == 0)

            if r > 0.87:
                # Outer weathered limestone curb ring
                col = ti[2] if is_grout else (cr[3] if (x + y < 48) else cr[2])
            elif r > 0.74:
                # Golden & ochre mosaic border band
                col = ti[2] if is_grout else (yl[3] if ((x // 3 + y // 3) % 2 == 0) else ch[5])
            elif r > 0.56:
                # Cresting scroll-wave ring in lagoon turquoise & deep sea-slate
                wave = math.sin(ang * 8.0 + r * 7.0)
                if is_grout:
                    col = ti[2]
                elif wave > 0.15:
                    col = tl[3] if x < 26 else tl[2]
                else:
                    col = ti[3]
            else:
                # Inner deep aquamarine sea field
                col = ti[2] if is_grout else (ti[3] if ((x // 2 + y // 2) % 2 == 0) else tl[1])
            c.px(x, y, col)

    # Coiled Golden & Emerald Sea-Serpent + Waves Mosaic Motif inside central medallion (r <= 0.54)
    # Coiled C-shaped sea-serpent arc wrapping around center (radius ~7.5px)
    for i in range(44):
        ang = -0.6 + 4.5 * (i / 43.0)
        rad = 7.4 - 0.8 * (i / 43.0)
        sx = int(round(cx + rad * math.cos(ang)))
        sy = int(round(cy + rad * math.sin(ang)))
        c.rect(sx - 1, sy - 1, sx + 1, sy + 1, tl[4] if i % 3 != 0 else yl[3])
        c.px(sx, sy, yl[4] if i % 4 == 0 else gl[5])
    # Sea-serpent crested head at upper-right of inner ring (x=28..31, y=17..20)
    c.rect(28, 17, 30, 19, yl[4])
    c.px(29, 16, ch[6])
    c.px(30, 18, ti[1])  # mosaic serpent eye

    # Central Golden Compass / Trident Medallion Star (cx=23.5, cy=23.5)
    c.rect(22, 22, 25, 25, yl[3])
    c.hline(19, 28, 23, yl[4])
    c.hline(19, 28, 24, ch[5])
    c.vline(23, 19, 28, yl[4])
    c.vline(24, 19, 28, ch[5])
    c.rect(23, 23, 24, 24, cr[5])

    # Subtle seabed sand & sea-moss patches resting gently over one corner of sunken mosaic
    c.ellipse(34, 33, 3.5, 2.2, sw[3])
    c.ellipse(33, 33, 2.2, 1.4, cr[3])
    c.ellipse(13, 34, 2.5, 1.5, ms[2])
    c.px(13, 34, ms[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w03-sea-pil", 2, 4, "Class C", make_sea_pil),
    ("pi-w03-sea-alt", 3, 3, "Class B", make_sea_alt),
    ("pi-w03-sea-thr", 3, 3, "Class B", make_sea_thr),
    ("pi-w03-sea-st", 2, 4, "Class C", make_sea_st),
    ("pi-w03-sea-arc", 4, 4, "Class C", make_sea_arc),
    ("pi-w03-sea-hrp", 2, 3, "Class B", make_sea_hrp),
    ("pi-w03-sea-amp", 2, 2, "Class B", make_sea_amp),
    ("pi-w03-sea-orb", 2, 3, "Class B", make_sea_orb),
    ("pi-w03-sea-kel", 2, 4, "Class C", make_sea_kel),
    ("pi-w03-sea-mos", 3, 3, "Class B (decal)", make_sea_mos),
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
    cell_w, cell_h = 360, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI03 Sea Fortress, Undersea & Fest - Batch pi03_b02 Undersea Ruins & Mermaid Temple (4x QA | pirate-isles.json)",
        fill=(232, 246, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 36, 54, 255),
            outline=(60, 92, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (32, 50, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(43, 63, 85, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 94, 120, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 94, 120, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 132, 158, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 48, 68, 255), outline=(102, 138, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(235, 247, 253, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 190, 210, 255))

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
            f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi03_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
