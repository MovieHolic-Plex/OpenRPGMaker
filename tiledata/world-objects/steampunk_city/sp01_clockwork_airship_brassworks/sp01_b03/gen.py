#!/usr/bin/env python3
"""1-Pass pixel-art generator for SP01 batch sp01_b03.

World: steampunk_city / Wave: sp01_clockwork_airship_brassworks / Batch: sp01_b03
Title: 빅토리아 증기 거리 가스등·증기차·시계탑·카페·자동판매기 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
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
# 1. sp-w01-cty-car (4x2 = 64x32, formClass B)
# Polished burgundy-and-brass Victorian steam horseless carriage with spoked wheels, lanterns, and smokestack.
# ---------------------------------------------------------------------------
def make_cty_car() -> Canvas:
    c = Canvas(4, 2)  # 64x32 (car-side standard: 57px length x=4..60)
    ink = R["ink"][0]
    mp = R["maple"]
    rd = R["red"]
    br = R["yellow"]
    cp = R["orange"]
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Far-side wheels peeking in 3/4 depth
    c.ellipse(14.0, 23.0, 4.2, 4.2, kr[1])
    c.ellipse(45.0, 23.0, 4.6, 4.6, kr[1])

    # Rear vertical copper steam boiler trunk & tall brass smokestack (x=50..59, y=4..23)
    c.rect(51, 11, 58, 22, cp[3])
    c.hline(51, 58, 11, cp[5])  # 3/4 top boiler lid
    c.vline(52, 12, 21, cp[4])
    c.hline(51, 58, 16, br[4])  # brass boiler strap
    c.rect(54, 4, 56, 11, br[3])  # brass exhaust smokestack
    c.vline(54, 4, 11, br[5])
    c.hline(53, 57, 4, cp[4])

    # 3/4 Folding dark-leather calash carriage hood over rear passenger salon (x=33..51, y=5..15)
    c.poly([(34, 14), (36, 6), (48, 6), (51, 14)], dw[3])
    c.hline(36, 48, 6, wd[4])     # sunlit 3/4 roof top plane
    c.hline(36, 48, 7, dw[4])
    c.hline(35, 49, 8, dw[3])
    # Brass landau folding hinge bars on hood side
    c.line(38, 13, 45, 9, br[4])
    c.px(45, 9, br[5])

    # Front riveted copper condenser/boiler nose hood (x=8..22, y=12..22)
    c.rect(9, 12, 22, 15, cp[4])  # 3/4 top hood plane
    c.hline(10, 21, 12, cp[5])
    c.rect(8, 15, 22, 22, cp[3])
    c.vline(8, 15, 21, br[4])     # brass radiator grille bezel
    c.vline(9, 16, 20, kr[2])
    c.vline(15, 12, 21, br[4])    # brass hood strap
    c.rect(11, 9, 12, 12, br[5])  # brass radiator whistle ornament

    # Slanted framed cyan glass windscreen & brass steering column (x=21..27, y=7..15)
    c.poly([(21, 14), (23, 7), (25, 7), (23, 14)], gl[5])
    c.line(23, 7, 21, 14, br[5])
    c.line(26, 12, 24, 15, br[4])
    c.hline(25, 27, 11, wd[4])    # steering wheel rim

    # Tufted leather open front bench & polished burgundy coachwork body (x=21..51, y=11..23)
    c.rect(28, 11, 33, 15, wd[3])  # tufted brown leather driver seat
    c.hline(28, 33, 11, wd[5])
    c.rect(21, 15, 51, 23, mp[3])
    c.hline(22, 50, 15, rd[4])     # top burgundy coach door rail
    c.hline(22, 50, 18, br[4])     # gilded brass coachwork pinstripe!
    c.vline(34, 15, 22, mp[1])     # coach door seam
    c.px(36, 17, br[5])            # brass door handle

    # Sweeping Victorian curved iron/burgundy mudguard fenders & running board (y=19..24)
    c.hline(21, 41, 23, kr[2])
    c.hline(22, 40, 22, br[3])     # brass step running board
    c.ellipse_ring(16.0, 24.0, 6.2, 5.5, mp[4], steps=32)
    c.ellipse_ring(46.5, 24.0, 6.8, 6.0, mp[4], steps=32)
    c.rect(10, 25, 23, 30, None)
    c.rect(40, 25, 54, 30, None)

    # Front brass carriage headlamp lantern & cowcatcher bumper (x=4..9, y=13..23)
    c.rect(5, 13, 8, 17, br[4])
    c.hline(5, 8, 13, cp[4])
    c.line(4, 22, 8, 20, br[4])
    c.hline(4, 8, 22, st[4])

    # Foreground spoked Victorian brass-and-rubber carriage wheels (front cx=16, rear cx=46.5)
    for wcx, wr in ((16.0, 4.8), (46.5, 5.3)):
        # Dark rubber tire outer ring
        for y in range(int(24 - wr - 1), int(24 + wr + 2)):
            for x in range(int(wcx - wr - 1), int(wcx + wr + 2)):
                d = math.hypot(x - wcx, y - 24.0)
                if wr - 1.3 <= d <= wr:
                    c.px(x, y, kr[1] if y > 24 else st[2])
                elif d < wr - 1.3:
                    c.px(x, y, kr[0])
        # 8 gleaming brass spokes + central hub cap
        for s in range(8):
            ang = 2.0 * math.pi * s / 8.0
            sx = int(round(wcx + (wr - 1.4) * math.cos(ang)))
            sy = int(round(24.0 + (wr - 1.4) * math.sin(ang)))
            c.line(int(wcx), 24, sx, sy, br[4])
        c.ellipse(wcx, 24.0, 1.5, 1.5, br[5])

    c.shadow_under(7, 56, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Warm brass headlamp beam + white steam puff from rear smokestack!
    c.px(5, 15, br[5])
    c.px(6, 15, wh[6])
    c.px(5, 16, cp[5])
    for sx, sy, scol in ((56, 2, cw[4]), (57, 1, wh[5]), (59, 1, wh[6]), (58, 2, cw[5])):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 2. sp-w01-cty-lmp (2x4 = 32x64, formClass C)
# Tall ornate dark-iron and brass streetlamp branching into twin warm-glowing etched glass gas globes.
# ---------------------------------------------------------------------------
def make_cty_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    cp = R["orange"]
    cr = R["cream"]
    wh = R["white"]

    # Octagonal cast-iron & brass sidewalk pedestal base (x=11..20, y=48..60)
    c.rect(11, 56, 20, 59, kr[2])
    c.hline(11, 20, 56, st[4])  # 3/4 top plinth step
    c.rect(12, 49, 19, 55, kr[2])
    c.vline(13, 49, 55, st[4])
    c.vline(14, 49, 55, st[2])
    c.hline(12, 19, 48, br[4])  # brass molding collar
    c.hline(12, 19, 55, br[3])

    # Tall fluted cast-iron column with brass rings & ladder rest crossbar (x=14..17, y=17..48)
    c.rect(14, 17, 17, 48, kr[2])
    c.vline(14, 17, 47, ib[5])
    c.vline(15, 17, 47, st[3])
    for ry in (38, 28, 19):
        c.hline(13, 18, ry, br[4])
        c.px(14, ry, br[5])
    # Horizontal brass ladder-bar / street sign scroll arm at y=26
    c.hline(10, 21, 26, br[4])
    c.px(10, 25, br[5])
    c.px(21, 25, br[3])

    # Central brass gear finial spire rising between twin arms (x=14..17, y=4..17)
    c.ellipse(15.5, 14.0, 2.8, 2.8, br[4])
    c.px(15, 14, kr[1])
    c.vline(15, 4, 12, br[5])
    c.vline(16, 5, 12, cp[4])

    # Ornate S-curved wrought-iron & brass twin branching arms (x=5..26, y=10..21)
    # Left branch arching up to (6, 11) and supporting hanging/mounted gas globe (x=3..10, y=13..23)
    c.line(14, 19, 10, 13, st[4])
    c.line(10, 13, 6, 11, ib[5])
    c.line(14, 22, 9, 20, br[3])  # decorative under-scroll
    # Right branch arching up to (25, 11)
    c.line(17, 19, 21, 13, st[3])
    c.line(21, 13, 25, 11, st[4])
    c.line(17, 22, 22, 20, br[3])

    # Twin hexagonal copper-domed gas lantern housings (left cx=6.5, right cx=24.5, y=12..24)
    for lcx in (6, 24):
        # Pagoda copper cap
        c.poly([(lcx - 3, 15), (lcx, 12), (lcx + 4, 15)], cp[4])
        c.hline(lcx - 2, lcx + 2, 14, br[5])
        # Brass lantern cage frame + bottom finial drop
        c.rect(lcx - 2, 16, lcx + 3, 21, br[3])
        c.hline(lcx - 1, lcx + 2, 22, cp[3])
        c.px(lcx, 23, br[4])

    c.shadow_under(11, 21, 60, 61, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Warm golden-ivory gaslight mantles shining inside both etched globes!
    for lcx in (6, 24):
        c.rect(lcx - 1, 16, lcx + 2, 20, cp[5])
        c.rect(lcx, 17, lcx + 1, 19, br[5])
        c.px(lcx, 17, wh[6])
        c.px(lcx + 1, 18, cr[6])
    return c


# ---------------------------------------------------------------------------
# 3. sp-w01-cty-fnt (3x3 = 48x48, formClass B)
# Sculpted limestone-and-brass steampunk city square fountain spouting sparkling turquoise water arcs.
# ---------------------------------------------------------------------------
def make_cty_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    sn = R["stone"]
    cr = R["cream"]
    br = R["yellow"]
    cp = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]

    # Sculpted 3/4 octagonal limestone outer fountain basin (cx=23.5, cy=32.5, rx=19.5, ry=9.5)
    # Front vertical carved ashlar stone skirt (y=32..43)
    for y in range(32, 44):
        hw = int(round(19.2 * math.sqrt(max(0.15, 1.0 - ((y - 32) / 14.0) ** 2))))
        for x in range(24 - hw, 24 + hw):
            nx = (x - (24 - hw)) / max(1, 2 * hw)
            col = sn[5] if nx < 0.25 else (sn[4] if nx < 0.6 else (sn[3] if nx < 0.85 else sn[2]))
            if (x - 6) % 7 == 0 and y >= 35:
                col = sn[2]  # vertical ashlar stone joint
            c.px(x, y, col)
    # Embossed brass gear relief plaques around front limestone curb
    for bx in (13, 23, 33):
        c.rect(bx, 37, bx + 2, 39, br[4])
        c.px(bx + 1, 38, cp[3])

    # 3/4 Top carved limestone coping rim (cx=23.5, cy=31.5, rx=19.5, ry=8.2)
    c.ellipse(23.5, 31.5, 19.5, 8.2, sn[5])
    c.ellipse(23.0, 31.0, 18.8, 7.6, cr[5])
    # Sparkling turquoise pool water inside basin (rx=16.2, ry=6.0)
    c.ellipse(23.5, 31.8, 16.2, 6.0, tl[2])
    c.ellipse(23.2, 31.5, 14.8, 5.2, tl[3])
    c.ellipse_ring(23.5, 31.8, 11.5, 3.8, gl[5], steps=48)

    # Central brass-and-limestone clockwork fountain pedestal rising from pool (x=19..28, y=5..33)
    c.rect(20, 22, 27, 32, sn[4])
    c.vline(21, 22, 32, cr[5])
    # Submerged brass gear collar at base of column
    c.ellipse(23.5, 31.0, 5.5, 2.0, br[4])

    # Upper 3/4 sculpted copper-and-brass catch bowl (cx=23.5, cy=19.5, rx=9.5, ry=3.6)
    c.ellipse(23.5, 20.5, 9.5, 3.8, cp[3])
    c.ellipse(23.5, 19.2, 9.5, 3.4, br[4])
    c.ellipse(23.5, 19.2, 7.5, 2.4, tl[4])

    # Top brass clockwork sphere & pressure nozzle spire (x=21..26, y=5..19)
    c.rect(22, 11, 25, 19, br[3])
    c.vline(22, 11, 19, br[5])
    c.ellipse(23.5, 9.5, 3.2, 3.2, cp[4])
    c.px(22, 8, br[5])
    c.rect(23, 5, 24, 7, br[5])

    c.shadow_under(7, 41, 43, 45, sn[1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW & WATER JETS: Arching turquoise & white water jets + cascading curtains!
    # Top fountain plume arching left & right into upper bronze bowl
    top_arcs = [
        [(23, 5), (21, 3), (18, 5), (16, 10), (16, 18)],
        [(24, 5), (26, 3), (29, 5), (31, 10), (31, 18)],
        [(23, 4), (23, 2), (24, 3)],
    ]
    for pts in top_arcs:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], gl[5])
        c.px(pts[1][0], pts[1][1], wh[6])
    # Overflowing water streams cascading from upper bowl down into main pool + white splash foam!
    for wx in (15, 19, 28, 32):
        c.vline(wx, 21, 31, gl[5] if wx < 24 else tl[4])
        c.px(wx, 24, wh[6])
        c.px(wx, 31, wh[6])
        c.px(wx - 1, 32, gl[6])
    c.hline(19, 28, 34, gl[6])
    return c


# ---------------------------------------------------------------------------
# 4. sp-w01-cty-ksk (3x3 = 48x48, formClass B)
# Green-patina copper-domed Victorian newsstand booth stacked with gazettes, pocket watches, and brass lamp.
# ---------------------------------------------------------------------------
def make_cty_ksk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    md = R["midori"]
    tl = R["teal"]
    br = R["yellow"]
    cp = R["orange"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]

    # 3/4 Green-patina ribbed copper Victorian dome roof (x=6..41, y=2..19)
    for y in range(6, 18):
        t = (y - 6) / 11.0
        hw = int(round(4 + 13.5 * math.sin(0.5 * math.pi * min(1.0, t * 1.12))))
        for x in range(24 - hw, 24 + hw):
            nx = (x - (24 - hw)) / max(1, 2 * hw)
            is_rib = (x - 24) % 5 == 0
            if is_rib:
                col = cp[3] if nx < 0.6 else br[2]  # bronze standing-seam dome ribs!
            else:
                col = md[6] if (nx < 0.28 and y < 13) else (md[5] if nx < 0.52 else (md[3] if nx < 0.8 else md[2]))
            c.px(x, y, col)
    # Brass dome finial spire (x=22..25, y=2..6)
    c.rect(22, 5, 25, 6, br[4])
    c.vline(23, 2, 5, br[5])
    c.px(24, 3, cp[4])

    # Overhanging ornate brass gear-frieze cornice eave (x=6..41, y=17..20)
    c.rect(6, 17, 41, 19, br[3])
    c.hline(7, 40, 17, br[5])
    for gx in range(8, 40, 3):
        c.px(gx, 18, cp[4])
    c.hline(7, 40, 20, dw[2])

    # Open 3/4 Victorian newsstand showcase window & corner posts (x=8..39, y=20..31)
    c.rect(8, 20, 39, 30, dw[1])  # warm dark interior
    # Corner mahogany pillars
    for px0 in (8, 37):
        c.rect(px0, 20, px0 + 2, 30, wd[3])
        c.vline(px0, 20, 30, cd[4])
    # Clipped broadsheet newspapers hanging from upper wire + glittering brass pocket watches!
    for nx0 in (12, 18, 24):
        c.rect(nx0, 21, nx0 + 4, 26, cr[5])
        c.hline(nx0, nx0 + 4, 21, cr[6])
        c.hline(nx0 + 1, nx0 + 3, 23, dw[3])  # headline print lines
        c.hline(nx0 + 1, nx0 + 3, 25, wd[3])
    # Hanging brass pocket watches on right display rack (x=30..35, y=21..27)
    for wx, wy in ((31, 23), (34, 24), (32, 26)):
        c.px(wx, wy - 1, br[3])
        c.rect(wx, wy, wx + 1, wy + 1, br[5])

    # Hanging brass street lantern suspended from left eave (x=4..7, y=19..24)
    c.vline(6, 19, 20, br[4])
    c.rect(5, 21, 7, 24, cp[4])

    # Projecting 3/4 mahogany sales counter stacked with folded gazettes (x=7..40, y=29..32)
    c.rect(7, 29, 40, 31, wd[4])
    c.hline(7, 40, 29, cd[5])
    c.hline(7, 40, 32, dw[2])
    # Stacked white/cream newspaper bundles on counter
    c.rect(12, 27, 18, 29, cr[6])
    c.hline(12, 18, 28, tl[2])  # twine tie
    c.rect(22, 28, 27, 29, cr[5])

    # Paneled burgundy-and-mahogany lower kiosk skirt + framed headline poster (x=8..39, y=33..44)
    c.rect(8, 33, 39, 43, dw[2])
    c.rect(10, 34, 16, 41, mp[3])
    c.rect(31, 34, 37, 41, mp[2])
    # Central framed Gazette broadsheet placard ("EXTRA!")
    c.rect(18, 34, 29, 42, br[3])
    c.rect(19, 35, 28, 41, cr[5])
    c.hline(20, 27, 36, rd[4])  # bold red masthead
    c.hline(20, 26, 38, dw[2])
    c.hline(20, 27, 40, dw[2])
    c.hline(7, 40, 43, R["stone"][3])

    c.shadow_under(8, 41, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Warm brass eave lamp!
    c.px(6, 22, br[5])
    c.px(6, 23, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sp-w01-cty-vnd (2x3 = 32x48, formClass B)
# Ornate mahogany-and-brass clockwork coin-op street coffee brewer venting pale steam puffs.
# ---------------------------------------------------------------------------
def make_cty_vnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]

    # Domed copper-and-brass steam espresso boiler atop 3/4 cabinet crown (x=8..23, y=4..12)
    c.ellipse(15.5, 9.0, 6.5, 4.0, cp[3])
    c.ellipse(15.0, 8.2, 5.2, 3.0, cp[5])
    c.rect(14, 3, 17, 5, br[4])  # top steam whistle valve
    c.px(15, 3, br[5])
    # Pressure dial centered on copper dome
    c.ellipse(15.5, 8.5, 2.2, 2.2, br[4])
    c.px(15, 8, wh[6])
    c.px(16, 8, rd[4])

    # External copper steam pipe looping down left side of machine (x=4..7, y=9..27)
    c.hline(5, 9, 9, cp[4])
    c.vline(5, 9, 26, cp[5])
    c.vline(6, 9, 26, cp[3])
    c.hline(5, 8, 26, br[4])

    # 3/4 Mahogany & brass clockwork brewer cabinet (x=7..25, y=11..44)
    c.rect(7, 11, 25, 14, wd[4])  # 3/4 top cornice slab
    c.hline(8, 24, 11, cd[5])
    c.rect(7, 15, 25, 43, dw[2])
    c.frame(8, 15, 24, 42, br[3])
    c.vline(8, 15, 42, br[4])

    # Upper glass clockwork brewing chamber (x=9..23, y=16..23)
    c.rect(9, 16, 23, 23, gl[1])
    # Visible brass cogs & glowing amber glass coffee siphon globe inside
    c.ellipse(12.5, 19.5, 2.4, 2.4, br[4])
    c.px(12, 19, br[5])
    c.ellipse(19.0, 20.0, 2.6, 2.6, cp[4])
    c.px(18, 19, br[5])
    c.line(10, 18, 12, 16, gl[5])

    # Lower-mid dispensing alcove with brass spigot & white porcelain espresso cup (x=9..18, y=25..33)
    c.rect(9, 25, 18, 33, kr[0])
    c.hline(9, 18, 32, br[3])     # perforated brass drip tray
    c.rect(13, 25, 14, 27, br[5])  # brass espresso spout
    # Tiny white porcelain cup sitting under spout
    c.rect(12, 29, 15, 31, wh[5])
    c.px(12, 29, wh[6])
    c.px(16, 30, wh[4])           # cup handle

    # Coin slot & crimson-knobbed brass pull lever on right control panel (x=19..23, y=25..33)
    c.rect(20, 25, 22, 27, br[4])
    c.px(21, 26, kr[0])           # vertical coin slot
    c.line(21, 32, 24, 28, br[5])
    c.px(24, 27, rd[4])           # crimson pull ball

    # Lower mahogany kick panel with embossed brass gear emblem & claw feet (y=34..45)
    c.rect(9, 35, 23, 41, wd[3])
    c.ellipse(16.0, 38.0, 2.4, 2.4, br[4])
    c.px(16, 38, dw[2])
    c.rect(7, 43, 10, 44, br[4])
    c.rect(22, 43, 25, 44, br[3])

    c.shadow_under(7, 26, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE pale fragrant steam puffs from top whistle & hot espresso cup!
    for sx, sy, scol in (
        (16, 2, cw[4]), (17, 1, wh[6]), (15, 1, wh[5]),
        (13, 28, wh[5]), (14, 27, cw[4]),
    ):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 6. sp-w01-cty-tel (2x3 = 32x48, formClass B)
# Classic crimson-and-brass pneumatic telegraph and voice-tube street booth with glowing top lantern.
# ---------------------------------------------------------------------------
def make_cty_tel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    rd = R["red"]
    mp = R["maple"]
    br = R["yellow"]
    cp = R["orange"]
    gl = R["glass"]
    sn = R["stone"]
    wh = R["white"]
    kr = R["kuro"]

    # Granite sidewalk threshold plinth (x=5..26, y=42..45)
    c.rect(5, 42, 26, 44, sn[4])
    c.hline(6, 25, 42, sn[5])

    # Domed crimson-and-copper Victorian kiosk roof + brass TELEGRAPH frieze (x=6..24, y=7..15)
    c.ellipse(15.0, 11.0, 9.2, 4.2, rd[3])
    c.ellipse(14.5, 10.3, 7.8, 3.2, rd[4])
    c.hline(10, 18, 8, rd[5])
    # Top brass beacon lantern turret (x=13..17, y=3..7)
    c.rect(13, 4, 17, 7, br[4])
    c.hline(13, 17, 3, cp[4])
    # Brass frieze band across eave (y=12..14)
    c.rect(6, 12, 24, 14, br[3])
    c.hline(7, 23, 12, br[5])
    for tx in range(8, 23, 2):
        c.px(tx, 13, mp[1])  # embossed lettering ticks

    # External copper pneumatic dispatch tube clamped along right exterior wall (x=24..26, y=13..42)
    c.rect(24, 14, 26, 42, cp[3])
    c.vline(24, 14, 41, cp[5])
    c.hline(23, 26, 22, br[4])
    c.hline(23, 26, 33, br[4])

    # Crimson cast-iron booth body & multi-pane glass door (x=6..24, y=15..42)
    c.rect(6, 15, 24, 41, rd[3])
    c.vline(6, 15, 41, rd[4])
    c.vline(7, 15, 41, rd[5])
    c.vline(23, 15, 41, mp[2])

    # Recessed multi-pane cyan glass window grid (x=9..21, y=17..34)
    c.rect(9, 17, 21, 34, gl[2])
    # Interior brass acoustic speaking-horn & pneumatic canister terminal visible through glass!
    c.rect(14, 20, 18, 28, cp[3])
    c.ellipse(13.0, 22.0, 2.0, 2.0, br[5])  # brass speaking trumpet cone
    c.px(13, 22, kr[1])
    c.line(10, 20, 13, 17, gl[5])           # glass reflection streak
    c.line(17, 32, 20, 29, gl[5])

    # Crisp crimson window mullions (3x4 grid) & brass door pull handle
    for vx in (13, 17):
        c.vline(vx, 17, 34, rd[3])
    for hy in (21, 25, 30):
        c.hline(9, 21, hy, rd[3])
    c.vline(21, 25, 28, br[5])  # brass door handle

    # Solid crimson cast-iron kick-plate with embossed brass royal gear emblem (y=35..41)
    c.rect(8, 36, 22, 40, mp[2])
    c.frame(8, 36, 22, 40, rd[4])
    c.rect(14, 37, 16, 39, br[4])

    c.shadow_under(6, 27, 45, 46, sn[1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Warm illuminated top roof beacon & interior booth lamp glow!
    c.rect(14, 4, 16, 6, br[5])
    c.px(15, 5, wh[6])
    c.hline(10, 20, 17, br[5])
    return c


# ---------------------------------------------------------------------------
# 7. sp-w01-cty-bnc (3x2 = 48x32, formClass B)
# Curved wrought-iron and varnished oak steampunk boulevard bench accented with brass gear scrolls.
# ---------------------------------------------------------------------------
def make_cty_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    cp = R["orange"]

    # Rear wrought-iron leg tips peeking behind seat (3/4 depth)
    for rlx in (9, 24, 39):
        c.rect(rlx, 22, rlx + 1, 26, kr[1])

    # Ornate wrought-iron & brass top crest rail featuring central brass gear medallion (x=6..41, y=5..10)
    c.hline(7, 40, 8, kr[2])
    c.hline(9, 38, 7, st[4])
    # Central interlocking brass gear crest (cx=23.5, cy=7.5)
    c.ellipse(23.5, 7.5, 3.5, 3.0, br[4])
    c.px(23, 6, br[5])
    c.px(23, 7, cp[3])
    c.px(18, 7, br[4])
    c.px(29, 7, br[4])

    # Three curved varnished-oak backrest slats (x=6..41, y=9..16)
    for sy in (9, 12, 15):
        c.hline(6, 41, sy, cd[5] if sy == 9 else cd[4])
        c.hline(6, 41, sy + 1, wd[4])
    # Vertical dark-iron spine straps clamping the slats
    for vx in (8, 23, 39):
        c.vline(vx, 8, 17, kr[2])
        c.px(vx, 10, br[4])
        c.px(vx, 13, br[4])

    # Distinct 3/4 horizontal slatted oak seat deck (x=5..42, y=17..22)
    c.rect(5, 17, 42, 21, fw[3])
    c.hline(6, 41, 17, cd[4])
    c.hline(6, 41, 19, wd[3])   # seat plank seam
    c.hline(6, 41, 20, cd[5])   # front bullnose plank highlight
    c.hline(5, 42, 21, wd[4])
    c.hline(5, 42, 22, dw[2])

    # Three front cast-iron S-scroll bench legs (x=7, x=23, x=39, y=22..28)
    for lx in (7, 23, 39):
        c.rect(lx, 22, lx + 2, 28, kr[2])
        c.vline(lx, 22, 27, st[4])
        c.px(lx - 1, 28, ib[5])  # flared lion-paw foot

    # Left & right spoked brass gearwheel armrests! (left cx=6.5, right cx=40.5, cy=17.5)
    for acx in (6.5, 40.5):
        c.ellipse(acx, 18.0, 3.2, 3.5, br[3])
        c.ellipse_ring(acx, 18.0, 2.8, 3.0, br[5], steps=20)
        c.px(int(acx), 18, kr[1])
        c.hline(int(acx - 2), int(acx + 2), 14, wd[4])  # curved oak armrest cap
        c.hline(int(acx - 2), int(acx + 1), 13, cd[5])

    c.shadow_under(6, 42, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. sp-w01-cty-box (1x2 = 16x32, formClass A)
# Tall crimson cast-iron Victorian pillar postbox fitted with gleaming brass pneumatic mail chute.
# ---------------------------------------------------------------------------
def make_cty_box() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"][0]
    rd = R["red"]
    mp = R["maple"]
    br = R["yellow"]
    cp = R["orange"]
    cr = R["cream"]
    kr = R["kuro"]
    st = R["steel"]

    # Octagonal dark cast-iron sidewalk base (x=3..12, y=25..29)
    c.rect(3, 25, 12, 29, kr[2])
    c.hline(3, 12, 25, st[4])
    c.vline(4, 26, 28, st[3])

    # Side vertical copper pneumatic pressure pipe on right (x=12..13, y=11..25)
    c.vline(12, 11, 25, cp[4])
    c.vline(13, 12, 25, cp[2])

    # Cylindrical crimson cast-iron pillar body (x=4..11, y=9..25)
    for y in range(9, 25):
        c.px(4, y, rd[3])
        c.px(5, y, rd[5])
        c.px(6, y, rd[4])
        c.px(7, y, rd[3])
        c.px(8, y, rd[3])
        c.px(9, y, rd[2])
        c.px(10, y, mp[2])
        c.px(11, y, mp[1])

    # 3/4 Domed crimson cap with brass collar & top brass acorn finial (x=3..12, y=3..9)
    c.hline(3, 12, 9, br[4])
    c.px(4, 9, br[5])
    c.ellipse(7.5, 7.5, 4.6, 2.4, rd[3])
    c.ellipse(7.0, 7.0, 3.4, 1.7, rd[5])
    c.rect(7, 3, 8, 5, br[5])

    # Brass-hooded pneumatic letter chute mouth (x=5..10, y=11..13)
    c.rect(5, 11, 10, 13, br[4])
    c.hline(5, 10, 11, br[5])
    c.hline(6, 9, 12, kr[0])  # dark mail slot opening

    # Cream collection-times plaque & embossed brass royal gear cipher (y=15..22)
    c.rect(6, 15, 9, 17, cr[5])
    c.px(6, 15, cr[6])
    c.rect(6, 19, 9, 22, br[3])
    c.px(7, 20, br[5])
    c.px(8, 21, cp[3])

    c.shadow_under(3, 13, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. sp-w01-cty-caf (3x3 = 48x48, formClass B)
# Wrought-iron Victorian bistro table shaded by a striped burgundy parasol with brass samovar tea set.
# ---------------------------------------------------------------------------
def make_cty_caf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]
    br = R["yellow"]
    cp = R["orange"]
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]

    # Two curved wrought-iron Victorian bistro chairs flanking left (x=5..13) & right (x=34..42)
    for is_left, cx0 in ((True, 5), (False, 34)):
        back_x = cx0 if is_left else cx0 + 7
        # Scrolled wrought-iron chair back loop (y=24..34)
        c.vline(back_x, 24, 42, st[4] if is_left else kr[2])
        c.vline(back_x + (1 if is_left else -1), 24, 33, kr[2])
        c.px(back_x + (1 if is_left else -1), 24, br[4])  # brass finial
        # Burgundy velvet seat cushion (y=34..36)
        c.rect(cx0 + 1, 34, cx0 + 7, 35, mp[4] if is_left else mp[3])
        c.hline(cx0 + 1, cx0 + 7, 36, kr[2])
        # Slender curved wrought-iron legs (y=36..42)
        c.vline(cx0 + 2, 36, 42, kr[2])
        c.vline(cx0 + 6, 36, 42, st[3])

    # Central wrought-iron bistro table tripod pedestal & legs (x=18..29, y=34..44)
    c.rect(22, 34, 25, 41, kr[2])
    c.vline(23, 34, 41, st[4])
    c.line(22, 39, 17, 43, st[3])
    c.line(25, 39, 30, 43, kr[2])
    c.vline(23, 41, 44, st[4])
    c.px(17, 43, br[4])
    c.px(30, 43, br[3])

    # 3/4 Circular cream-marble tabletop rimmed in gleaming brass (cx=23.5, cy=31.0, rx=11.0, ry=4.2)
    c.ellipse(23.5, 31.8, 11.2, 4.2, br[3])
    c.ellipse(23.5, 30.8, 10.6, 3.8, cr[5])
    c.ellipse(22.5, 30.2, 7.5, 2.5, cr[6])

    # Brass-and-copper steampunk samovar tea urn + 2 white porcelain teacups on tabletop!
    c.rect(26, 25, 29, 30, cp[4])
    c.vline(26, 25, 30, br[5])
    c.hline(26, 29, 24, br[4])
    c.rect(17, 29, 18, 30, wh[6])  # left teacup
    c.rect(20, 31, 21, 32, wh[6])  # front teacup

    # Central brass parasol pole rising from tabletop into canopy (x=23..24, y=18..31)
    c.vline(23, 18, 31, br[5])
    c.vline(24, 18, 31, cp[3])

    # Grand 8-panel 3/4 striped burgundy-and-cream Victorian parasol canopy (cx=23.5, cy=12.5, rx=18.5, ry=7.8)
    cx, cy = 23.5, 13.5
    for y in range(4, 20):
        for x in range(5, 43):
            # Dome curvature transform
            dx = (x - cx) / 18.5
            dy = (y - cy) / 7.8
            if dx * dx + dy * dy <= 1.0 and y <= 18:
                ang = math.atan2(y - 9.5, x - cx)
                sector = int((ang + math.pi) / (math.pi / 5.0)) % 2
                lit = (x - cx) * 0.6 + (y - 9.5)
                if sector == 0:
                    col = rd[4] if lit < -4 else (mp[4] if lit < 4 else mp[2])
                else:
                    col = cr[6] if lit < -4 else (cr[5] if lit < 4 else cr[3])
                c.px(x, y, col)

    # Scalloped parasol valance fringe & tiny brass gear tassels along front rim (y=16..20, x=6..41)
    for x in range(6, 42):
        dist_x = abs(x - 23.5) / 18.5
        if dist_x <= 0.96:
            vy = int(round(16.0 + 2.8 * math.sqrt(max(0.0, 1.0 - dist_x * dist_x))))
            is_burg = ((x - 6) // 4) % 2 == 0
            c.vline(x, vy - 1, vy + 1, mp[3] if is_burg else cr[4])
            if (x - 6) % 4 == 2:
                c.px(x, vy + 2, br[4])  # hanging brass tassel

    # Top brass parasol crown finial (x=22..25, y=2..6)
    c.rect(22, 5, 25, 6, br[4])
    c.vline(23, 2, 5, br[5])
    c.px(24, 3, cp[4])

    c.shadow_under(6, 42, 43, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. sp-w01-cty-mnh (2x2 = 32x32, formClass B, decal=True)
# Flat round embossed brass-and-iron steampunk street manhole cover venting faint pale steam.
# ---------------------------------------------------------------------------
def make_cty_mnh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    pv = R["pavement"]
    tm = R["tarmac"]
    sw = R["straw"]
    br = R["yellow"]
    cp = R["orange"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Flush round street manhole cover (decal=True -> NO drop shadow! Floor-friendly low-contrast tones)
    cx, cy = 15.5, 15.5
    for y in range(2, 30):
        for x in range(2, 30):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 13.4:
                lit = (x - cx) + (y - cy)
                if dist >= 11.4:
                    # Flush cast-iron curb ring embedded in cobbles/asphalt
                    col = pv[3] if lit < -3 else (tm[3] if lit < 6 else tm[1])
                elif dist >= 10.2:
                    col = kr[1]  # circular seating seam
                else:
                    # Dark recessed iron manhole disc with waffle tread
                    col = tm[2] if ((x + y) % 2 == 0) else tm[1]
                c.px(x, y, col)

    # Embossed 8-tooth steampunk brass gearwheel relief in center of manhole (r=4.5..9.2)
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        tx = int(round(cx + 8.3 * math.cos(ang)))
        ty = int(round(cy + 8.3 * math.sin(ang)))
        c.rect(tx - 1, ty - 1, tx, ty, sw[3] if ty <= cy else sw[2])
        # Dark steam-vent slot between gear teeth
        vang = ang + math.pi / 8.0
        vx = int(round(cx + 8.6 * math.cos(vang)))
        vy = int(round(cy + 8.6 * math.sin(vang)))
        c.px(vx, vy, kr[0])

    # Inner embossed brass gear ring & copper Municipal Steamworks seal
    for y in range(8, 24):
        for x in range(8, 24):
            d = math.hypot(x - cx, y - cy)
            if 4.2 <= d <= 7.2:
                c.px(x, y, sw[4] if (x + y) < 30 else sw[2])
            elif d <= 2.8:
                c.px(x, y, cp[3] if (x + y) < 31 else cp[2])
    c.hline(14, 17, 15, br[3])  # central pry-bar slot bevel

    # Faint wisps of pale street steam drifting gently from two vent holes
    for sx, sy, scol in (
        (10, 9, cw[2]), (9, 8, cw[4]), (10, 7, wh[5]),
        (21, 12, cw[2]), (22, 11, cw[4]),
    ):
        c.px(sx, sy, scol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sp-w01-cty-car", 4, 2, "Class B", make_cty_car),
    ("sp-w01-cty-lmp", 2, 4, "Class C", make_cty_lmp),
    ("sp-w01-cty-fnt", 3, 3, "Class B", make_cty_fnt),
    ("sp-w01-cty-ksk", 3, 3, "Class B", make_cty_ksk),
    ("sp-w01-cty-vnd", 2, 3, "Class B", make_cty_vnd),
    ("sp-w01-cty-tel", 2, 3, "Class B", make_cty_tel),
    ("sp-w01-cty-bnc", 3, 2, "Class B", make_cty_bnc),
    ("sp-w01-cty-box", 1, 2, "Class A", make_cty_box),
    ("sp-w01-cty-caf", 3, 3, "Class B", make_cty_caf),
    ("sp-w01-cty-mnh", 2, 2, "Class B (decal)", make_cty_mnh),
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
    cell_w, cell_h = 340, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SP01 Victorian Steampunk Square - Batch sp01_b03 Steam Car, Gaslamp, Fountain & Cafe (4x QA | fable-city.json)",
        fill=(246, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 30, 48, 255),
            outline=(75, 72, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 280
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 44, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 56, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 82, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 82, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 116, 148, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 40, 62, 255), outline=(120, 116, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sp-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 234, 216, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(172, 168, 192, 255))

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

    verify_against_catalog("sp01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
