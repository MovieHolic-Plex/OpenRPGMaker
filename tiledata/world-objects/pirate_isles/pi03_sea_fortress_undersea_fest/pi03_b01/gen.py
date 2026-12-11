#!/usr/bin/env python3
"""1-Pass pixel-art generator for Pirate Isles PI03 batch pi03_b01.

Slug: pi03_sea_fortress_undersea_fest / Batch: pi03_b01
Title: 해상 요새 포대·탄약고·신호대·성벽 방어물 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left lighting)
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


# ---------------------------------------------------------------------------
# 1. pi-w03-frt-bat (4x3 = 64x48, formClass C)
# Massive bronze coastal fortress swivel cannon mounted on curved iron traverse rail atop stone parapet.
# ---------------------------------------------------------------------------
def make_frt_bat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    st = R["stone"]
    fg = R["flagstone"]
    cr = R["cream"]
    stl = R["steel"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    sw = R["straw"]

    # Semi-circular 3/4 coral-limestone gun platform & low front parapet (x=4..59, y=18..43)
    c.ellipse(32, 30, 27, 11, fg[3])
    c.ellipse(32, 29, 26, 10, cr[3])
    c.ellipse(31, 28, 23, 8.5, cr[4])
    # Stone ashlar front elevation skirt (y=31..43)
    for x in range(6, 58):
        dx = (x - 32) / 26.0
        y_rim = int(round(30 + 10.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        y_bot = min(44, y_rim + 6)
        shade = st[3] if x < 26 else (st[2] if x < 42 else st[1])
        c.vline(x, y_rim, y_bot, shade)
        c.px(x, y_rim, cr[5] if x < 34 else cr[3])
        if x % 8 == 0:
            c.vline(x, y_rim + 1, y_bot - 1, fg[1])
        if y_rim + 3 < y_bot:
            c.px(x, y_rim + 3, fg[1])

    # Radial flagstone joint lines on gun deck
    c.hline(9, 55, 28, fg[3])
    c.line(18, 22, 13, 35, fg[3])
    c.line(45, 22, 50, 35, fg[3])
    c.vline(32, 20, 38, fg[3])

    # Curved wrought-iron traverse rail bolted to stone deck + central pivot pintle
    for i in range(44):
        ang = math.pi * (0.12 + 0.76 * i / 43.0)
        rx = int(round(33 + 20 * math.cos(ang)))
        ry = int(round(27 + 8 * math.sin(ang)))
        c.px(rx, ry, stl[3])
        c.px(rx, ry + 1, stl[1])
        if i % 7 == 0:
            c.px(rx, ry, stl[5])
    # Front-left low stone parapet merlon lip (embrasure framing the muzzle)
    c.poly([(5, 23), (15, 19), (17, 23), (7, 27)], cr[5])
    c.poly([(5, 24), (7, 27), (7, 34), (5, 31)], st[3])
    c.poly([(7, 27), (17, 23), (17, 29), (7, 34)], st[2])

    # Swivel oak traverse chassis & stepped garrison gun carriage (x=18..48, y=14..33)
    # Lower traverse slide beams sitting on iron rollers
    c.poly([(17, 27), (47, 31), (49, 28), (19, 24)], dw[3])
    c.hline(19, 46, 28, wd[4])
    for wx, wy in ((21, 30), (31, 31), (44, 33)):
        c.rect(wx - 1, wy - 1, wx + 1, wy + 1, stl[2])
        c.px(wx, wy - 1, stl[5])

    # Stepped wooden carriage cheeks (3/4 view pointing west-northwest)
    c.poly([(20, 16), (34, 17), (34, 21), (39, 21), (39, 24), (44, 24), (44, 29), (20, 27)], wd[3])
    c.hline(20, 34, 16, cd[5])
    c.hline(34, 39, 20, cd[4])
    c.hline(39, 44, 23, cd[4])
    # Iron cheek bolts & brackets
    for bx, by in ((23, 20), (23, 25), (31, 21), (31, 26), (37, 25), (42, 26)):
        c.px(bx, by, stl[4])
        c.px(bx, by + 1, stl[1])
    # Coiled hemp breeching rope lashed to rear ringbolt
    c.line(42, 26, 49, 30, sw[3])
    c.ellipse(50, 31, 3, 1.6, sw[4])
    c.px(50, 31, sw[2])

    # Massive Cast-Bronze Coastal Cannon Barrel (angled slightly up-left: muzzle at x=7,y=11 -> cascabel at x=47,y=19)
    for t in range(41):
        bx = 7 + t
        yc = 11.5 + t * 0.18
        # Tapered barrel radius: flared muzzle (t=0..3), chase (t=4..17), first/second reinforce (t=18..36), breech/cascabel (t=37..40)
        if t <= 2:
            rad = 4.2 - t * 0.3
        elif t <= 16:
            rad = 2.8 + (t - 3) * 0.05
        elif t <= 28:
            rad = 3.7 + (t - 17) * 0.04
        elif t <= 36:
            rad = 4.3
        elif t <= 38:
            rad = 3.0
        else:
            rad = 1.8
        y0 = int(round(yc - rad))
        y1 = int(round(yc + rad))
        span = max(1, y1 - y0)
        is_ring = t in (2, 16, 17, 28, 29, 36)
        for y in range(y0, y1 + 1):
            rel = (y - y0) / span
            if is_ring:
                col = yl[5] if rel < 0.3 else (yl[3] if rel < 0.7 else ch[3])
            else:
                if rel < 0.22:
                    col = ch[6]
                elif rel < 0.45:
                    col = yl[4]
                elif rel < 0.72:
                    col = ch[5]
                elif rel < 0.9:
                    col = ch[3]
                else:
                    col = ch[2]
            c.px(bx, y, col)

    # Dark cannon bore mouth on flared left muzzle face (x=6..8, y=10..13)
    c.ellipse(7, 11.5, 1.5, 3.2, ch[4])
    c.rect(6, 10, 7, 13, ink)
    c.px(8, 9, yl[5])

    # Ornate bronze dolphin lifting handles & trunnion cap on barrel top/side
    c.hline(25, 29, 11, yl[4])
    c.px(25, 12, yl[3])
    c.px(29, 12, yl[3])
    c.rect(26, 16, 29, 18, stl[3])
    c.hline(26, 29, 16, stl[5])

    # Iron shot garland rack with 4 stacked cannonballs on front-right deck (x=47..56, y=22..29)
    c.rect(47, 26, 56, 29, wd[2])
    for sx, sy in ((49, 25), (53, 25), (51, 22)):
        c.ellipse(sx, sy, 2.1, 2.1, stl[2])
        c.px(sx - 1, sy - 1, stl[5])
        c.px(sx, sy - 1, stl[4])

    c.shadow_under(6, 57, 44, 45, st[0])
    c.outline_silhouette(ink)

    # Post-outline gleaming bronze barrel & iron rail highlights
    c.hline(12, 24, 11, yl[5])
    c.px_if_opaque(8, 9, R["white"][6])
    c.px_if_opaque(17, 11, R["white"][6])
    c.px_if_opaque(28, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w03-frt-tow (2x4 = 32x64, formClass C)
# Timber coastal semaphore signal mast hoisting colorful red-and-gold nautical signal flags.
# ---------------------------------------------------------------------------
def make_frt_tow() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    st = R["stone"]
    cr = R["cream"]
    stl = R["steel"]
    sw = R["straw"]
    rd = R["red"]
    yl = R["yellow"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]

    # Stone foundation blocks at 4 corners (y=55..59)
    for fx in (5, 22):
        c.rect(fx, 55, fx + 4, 59, st[3])
        c.hline(fx, fx + 4, 55, cr[4])
        c.hline(fx, fx + 4, 59, st[1])

    # Cross-braced timber tower base legs (y=41..55)
    c.rect(6, 41, 8, 55, wd[4])
    c.vline(6, 41, 55, cd[5])
    c.rect(23, 41, 25, 55, wd[3])
    c.vline(23, 41, 55, cd[4])
    # Timber X-braces between tower legs
    c.line(8, 43, 23, 54, wd[3])
    c.line(8, 44, 23, 55, dw[2])
    c.line(23, 43, 8, 54, cd[4])
    c.line(23, 44, 8, 55, wd[2])
    # Wooden access ladder rungs on left side
    for ly in range(44, 55, 3):
        c.hline(9, 13, ly, cd[4])
    c.vline(13, 42, 55, wd[3])

    # 3/4 Elevated wooden lookout platform & guardrail (x=4..27, y=34..42)
    c.poly([(6, 37), (25, 37), (27, 41), (4, 41)], cd[4])
    c.hline(6, 25, 37, cd[5])
    c.rect(4, 41, 27, 43, wd[3])
    c.hline(4, 27, 41, cd[5])
    # Guardrail posts & top rail
    for px0 in (5, 11, 20, 26):
        c.vline(px0, 33, 40, wd[4])
    c.hline(5, 26, 33, cd[5])
    c.hline(5, 26, 34, wd[2])

    # Mounted Brass Naval Spyglass Telescope on right side of lookout deck (x=19..27, y=28..37)
    c.line(22, 32, 20, 37, wd[3])
    c.line(22, 32, 24, 37, wd[2])
    c.line(19, 33, 27, 29, yl[4])
    c.line(19, 34, 27, 30, yl[2])
    c.px(27, 29, gl[6])

    # Tall tapered teak signal mast & iron collars (x=14..16, y=3..40)
    c.rect(14, 14, 16, 40, wd[4])
    c.vline(14, 14, 40, cd[5])
    c.vline(16, 14, 40, wd[2])
    c.rect(14, 4, 15, 14, wd[4])
    c.vline(14, 4, 14, cd[5])
    c.px(14, 2, yl[4])
    c.px(15, 2, yl[3])
    c.hline(14, 15, 3, yl[4])
    for my in (12, 22, 31, 38):
        c.hline(14, 16, my, stl[3])

    # Crosstree signal yardarm (y=11..12, x=4..27) & angled gaff boom (x=16..26, y=22..17)
    c.hline(4, 27, 11, cd[5])
    c.hline(4, 27, 12, wd[3])
    c.px(4, 11, stl[4])
    c.px(27, 11, stl[4])
    c.line(16, 23, 26, 18, cd[4])

    # Taut rope halyards & stays (drawn BEFORE flags so flags layer cleanly over ropes)
    c.line(14, 5, 6, 33, sw[3])
    c.line(6, 12, 6, 33, sw[4])
    c.line(25, 12, 25, 29, sw[3])

    # Signal Flag 1 (Top masthead, y=4..9, x=16..27): Crimson & Gold swallowtail royal command pennant
    c.poly([(16, 4), (27, 5), (24, 7), (27, 9), (16, 9)], rd[3])
    c.hline(16, 25, 4, yl[4])
    c.hline(16, 23, 6, yl[4])
    c.hline(16, 23, 7, yl[3])
    c.px(18, 5, rd[4])

    # Signal Flag 2 (Left halyard upper, x=6..12, y=14..19): Navy & White quartered nautical signal flag
    c.rect(7, 14, 12, 19, nv[3])
    c.rect(7, 14, 9, 16, cr[6])
    c.rect(10, 17, 12, 19, cr[5])

    # Signal Flag 3 (Left halyard lower, x=6..12, y=21..26): Gold & Red diagonal semaphore flag
    c.poly([(7, 21), (12, 22), (12, 26), (7, 25)], yl[4])
    c.poly([(7, 25), (12, 22), (12, 26)], rd[3])
    c.px(8, 22, yl[5])

    # Signal Flag 4 (Right yardarm halyard, x=19..27, y=13..17): Teal & Gold triangular sea-wind pennant
    c.poly([(19, 13), (27, 15), (19, 17)], tl[3])
    c.hline(19, 23, 14, tl[4])
    c.vline(19, 13, 17, yl[4])

    # Signal Flag 5 (Gaff spar lower-right, x=18..25, y=21..26): Red-bordered White cross signal flag
    c.rect(18, 22, 24, 26, cr[5])
    c.hline(18, 24, 24, rd[3])
    c.vline(21, 22, 26, rd[3])

    c.shadow_under(5, 26, 60, 61, st[0])
    c.outline_silhouette(ink)

    # Post-outline brass spyglass & finial glints
    c.px_if_opaque(14, 2, R["white"][6])
    c.px_if_opaque(27, 29, gl[6])
    c.px_if_opaque(23, 31, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w03-frt-bar (3x2 = 48x32, formClass B)
# Fortified stacked burlap sandbags braced behind sharpened timber cheval-de-frise defense spikes.
# ---------------------------------------------------------------------------
def make_frt_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    sw = R["straw"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    stl = R["steel"]
    st = R["stone"]

    def draw_sandbag(cx: int, cy: int, rx: int, ry: int, tied_left: bool = False) -> None:
        c.ellipse(cx, cy + 1, rx, ry, sw[1])
        c.ellipse(cx, cy, rx, ry, sw[3])
        c.ellipse(cx, cy - 1, rx - 1, max(1.2, ry - 0.8), cr[3])
        c.hline(cx - rx + 2, cx + rx - 2, cy - int(ry) + 1, cr[4])
        # Burlap seam stitch line
        c.hline(cx - rx + 2, cx + rx - 2, cy + 1, sw[2])
        if tied_left:
            c.px(cx - rx, cy, sw[2])
            c.px(cx - rx - 1, cy - 1, cr[3])
            c.px(cx - rx - 1, cy + 1, sw[2])

    # Rear stacked sandbag wall (3 staggered courses, x=4..43, y=5..21)
    # Bottom rear course
    for bx in (10, 20, 30, 39):
        draw_sandbag(bx, 18, 6, 3)
    # Middle staggered course
    for bx in (8, 17, 26, 35, 41):
        draw_sandbag(bx, 14, 5, 2.8, tied_left=(bx == 8))
    # Top parapet sandbag course (with 3/4 sunlit top pillows)
    for bx in (11, 20, 29, 38):
        draw_sandbag(bx, 10, 5, 2.8, tied_left=(bx == 11))

    # Front Cheval-de-Frise Spiked Timber Defense Beam (x=4..43, y=14..28)
    # Rear bracing stakes angling back into ground (drawn before beam)
    for sx in (9, 17, 25, 33, 40):
        c.line(sx, 21, sx + 2, 27, dw[3])
        c.line(sx + 1, 21, sx + 3, 27, wd[2])

    # Central horizontal hewn-oak spine beam (y=19..23, x=5..42)
    c.rect(5, 19, 42, 23, wd[3])
    c.hline(5, 42, 19, cd[4])
    c.hline(5, 42, 20, wd[4])
    c.hline(5, 42, 23, dw[1])
    # Iron binding straps & rivets clamping the beam
    for ix in (8, 16, 24, 32, 39):
        c.rect(ix, 19, ix + 1, 23, stl[2])
        c.px(ix, 19, stl[5])
        c.px(ix, 21, stl[4])

    # Sharpened forward-jutting defense stakes (cheval-de-frise X-spikes, y=11..28)
    spike_xs = [7, 13, 19, 25, 31, 37, 41]
    for idx, sx in enumerate(spike_xs):
        dx_tip = -3 if idx % 2 == 0 else -2
        # Upper-forward menacing stake jutting toward attacker (front-left)
        tx, ty = sx + dx_tip, 11 + (idx % 2)
        bx, by = sx + 2, 27
        c.line(bx, by, tx, ty, dw[2])
        c.line(bx - 1, by, tx - 1, ty + 1, wd[4])
        c.line(bx - 1, by - 1, tx, ty + 1, cd[4])
        # Freshly-whittled pale sharp timber tip
        c.px(tx, ty, cr[5])
        c.px(tx, ty + 1, cd[5])
        c.px(tx - 1, ty + 1, cr[4])
        # Lower forward toe spike near ground
        c.px(bx, by, cd[5])
        c.px(bx + 1, by + 1, cr[4])

    # Hemp rope lashings crisscrossing each stake joint on the spine beam
    for sx in spike_xs:
        c.px(sx, 20, sw[4])
        c.px(sx + 1, 21, sw[3])
        c.px(sx - 1, 21, sw[4])

    c.shadow_under(5, 43, 28, 29, st[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. pi-w03-frt-bcn (2x4 = 32x64, formClass C)
# Tall stone-base coastal lighthouse fire-basket iron beacon blazing fierce golden-orange flames.
# ---------------------------------------------------------------------------
def make_frt_bcn() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    st = R["stone"]
    fg = R["flagstone"]
    cr = R["cream"]
    stl = R["steel"]
    kr = R["kuro"]
    ms = R["moss"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]
    wh = R["white"]

    # Wide stepped cliffside masonry plinth base (x=5..26, y=52..59)
    c.poly([(7, 51), (24, 51), (26, 54), (5, 54)], cr[4])
    c.hline(7, 24, 51, cr[5])
    c.rect(5, 54, 26, 59, st[3])
    c.rect(17, 54, 26, 59, st[2])
    c.hline(5, 26, 54, cr[4])
    c.hline(5, 26, 59, st[1])
    c.vline(12, 55, 58, fg[1])
    c.vline(20, 55, 58, fg[1])
    # Sea-spray moss touches at base corners
    c.px(6, 58, ms[2])
    c.px(7, 58, ms[3])
    c.px(24, 58, ms[1])

    # Tapered battered ashlar limestone beacon tower shaft (y=32..51, x=7..24 -> x=9..22)
    for y in range(32, 52):
        t = (y - 32) / 19.0
        xl = int(round(9 - 2 * t))
        xr = int(round(22 + 2 * t))
        xm = (xl + xr) // 2 + 1
        c.hline(xl, xm, y, cr[3] if (y // 4) % 2 == 0 else cr[4])
        c.hline(xm + 1, xr, y, st[3] if (y // 4) % 2 == 0 else fg[3])
        c.px(xl, y, cr[5])
        c.px(xr, y, st[2])
        if (y - 32) % 4 == 0:
            c.hline(xl + 1, xr - 1, y, fg[2])
    # Vertical ashlar mortar joints & iron tie-plate
    for jy, jx in ((34, 14), (38, 17), (42, 13), (46, 18), (50, 15)):
        c.vline(jx, jy, min(51, jy + 3), fg[2])
    c.rect(14, 41, 17, 43, stl[2])
    c.px(15, 42, stl[4])

    # 3/4 Molded stone cap table (x=7..24, y=28..32)
    c.poly([(8, 28), (23, 28), (25, 31), (6, 31)], cr[5])
    c.rect(6, 31, 25, 32, st[3])
    c.hline(6, 25, 31, cr[4])

    # Heavy wrought-iron cresset stem & scroll brackets (y=22..29)
    c.rect(14, 22, 17, 29, kr[2])
    c.vline(14, 22, 29, stl[4])
    c.line(10, 23, 14, 28, kr[3])
    c.line(21, 23, 17, 28, kr[1])
    c.px(10, 24, stl[4])

    # Flared wrought-iron fire-basket cage + glowing pitch/coal bed inside (x=5..26, y=13..23)
    # Back iron rim
    c.ellipse(15.5, 14, 9.5, 2.5, kr[2])
    # Blazing pitch logs & ember bed inside cage (y=14..22)
    c.poly([(7, 15), (24, 15), (21, 22), (10, 22)], rd[2])
    c.poly([(8, 15), (23, 15), (20, 21), (11, 21)], og[3])
    c.ellipse(15.5, 16, 6.5, 2.5, og[4])

    # Fierce multi-tongued beacon flames leaping above iron basket (y=3..16)
    # Outer crimson/deep-orange flame silhouette
    c.poly([(7, 15), (9, 9), (12, 11), (15, 3), (18, 9), (21, 6), (24, 15)], og[2])
    c.poly([(8, 15), (10, 10), (15, 4), (18, 10), (20, 7), (23, 15)], og[3])
    c.poly([(10, 15), (12, 10), (15, 6), (17, 11), (20, 9), (21, 15)], og[4])
    c.poly([(12, 15), (15, 8), (18, 15)], yl[4])
    # Flickering detached flame sparks (connected or crisp 2px tongues)
    c.rect(10, 6, 11, 7, og[3])
    c.rect(22, 9, 23, 10, og[3])

    # Foreground wrought-iron cage vertical ribs & lower iron hoop (drawn OVER coals so cage reads unmistakably!)
    c.hline(10, 21, 22, kr[1])
    c.hline(10, 21, 21, stl[3])
    for rx_top, rx_bot in ((6, 10), (10, 12), (14, 14), (17, 17), (21, 19), (25, 21)):
        c.line(rx_top, 15, rx_bot, 22, kr[1])
        if rx_top <= 14:
            c.px(rx_top, 15, stl[4])
            c.px((rx_top + rx_bot) // 2, 18, stl[3])
    # Front iron top ring lip
    c.hline(7, 24, 16, kr[2])
    c.hline(8, 16, 16, stl[4])

    c.shadow_under(5, 26, 60, 61, st[0])
    c.outline_silhouette(ink)

    # Post-outline fierce glowing fire highlights & red-hot ember glints (STRICT RULE 3)
    c.vline(15, 6, 14, yl[5])
    c.vline(14, 9, 15, og[5])
    c.vline(16, 10, 15, og[5])
    c.px(15, 11, wh[6])
    c.px(15, 12, wh[6])
    c.px(14, 12, rt[6])
    c.px(16, 13, rt[6])
    c.px(19, 10, yl[5])
    c.px(11, 12, og[5])
    # Glowing coals peeking between front iron bars
    for gx, gy in ((12, 18), (15, 19), (16, 18), (19, 18), (13, 20), (18, 20)):
        c.px(gx, gy, og[5] if (gx + gy) % 2 == 0 else yl[5])
    c.px_if_opaque(10, 6, og[5])
    c.px_if_opaque(22, 9, og[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w03-frt-amm (3x2 = 48x32, formClass B)
# Timber fortress artillery ammo station stacked with iron shot, red powder barrels, and sponge rammer.
# ---------------------------------------------------------------------------
def make_frt_amm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    stl = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    bk = R["brick"]
    yl = R["yellow"]
    st = R["stone"]

    # 3/4 Slatted heavy timber artillery skid platform keeping powder off damp stone (x=3..44, y=20..28)
    c.poly([(6, 20), (42, 20), (44, 25), (3, 25)], cd[4])
    c.hline(6, 42, 20, cd[5])
    for sx in range(8, 42, 6):
        c.line(sx, 20, sx - 1, 25, wd[3])
    c.rect(3, 25, 44, 27, wd[3])
    c.hline(3, 44, 25, cd[5])
    c.rect(5, 27, 9, 28, dw[2])
    c.rect(22, 27, 26, 28, dw[2])
    c.rect(39, 27, 43, 28, dw[2])

    # LEFT: Iron-bound Shot Garland Box + Pyramid of Cast-Iron Cannonballs (x=5..22, y=10..24)
    c.poly([(6, 19), (20, 19), (21, 22), (5, 22)], wd[4])
    c.rect(5, 22, 21, 24, wd[2])
    c.frame(5, 22, 21, 24, stl[2])

    def draw_ball(cx: int, cy: int) -> None:
        c.ellipse(cx, cy, 2.3, 2.3, kr[1])
        c.ellipse(cx - 0.4, cy - 0.4, 1.7, 1.7, stl[2])
        c.px(cx - 1, cy - 1, stl[5])
        c.px(cx, cy - 1, stl[4])

    # Back/base row of cannonballs
    for bx in (8, 12, 16, 19):
        draw_ball(bx, 19)
    # Middle tier
    for bx in (10, 14, 18):
        draw_ball(bx, 16)
    # Top tier
    for bx in (12, 16):
        draw_ball(bx, 13)
    draw_ball(14, 10)

    # RIGHT: Trio of Red-Painted Naval Gunpowder Kegs with Brass/Copper Non-Sparking Hoops (x=23..42, y=6..24)
    def draw_powder_keg(cx: int, y_top: int, y_bot: int, rx: int) -> None:
        cy = (y_top + y_bot) // 2
        ry = (y_bot - y_top) * 0.48
        c.ellipse(cx, cy + 1, rx, ry, rd[1])
        c.ellipse(cx, cy, rx, ry, bk[3])
        c.ellipse(cx - 1, cy, max(1.5, rx - 1.5), max(2.0, ry - 0.5), rd[3])
        # Stave lines
        for vx in range(cx - rx + 2, cx + rx - 1, 2):
            c.vline(vx, y_top + 3, y_bot - 2, rd[1] if vx > cx else bk[2])
        # Non-sparking brass/copper hoops
        c.hline(cx - rx + 1, cx + rx - 1, y_top + 4, yl[4])
        c.hline(cx - rx + 1, cx + rx - 1, y_bot - 3, yl[3])
        # 3/4 Barrel top head (pale oak lid + cork bung)
        c.ellipse(cx, y_top + 2, rx - 1, 2.2, cd[4])
        c.ellipse(cx, y_top + 2, rx - 2, 1.4, cr[3])
        c.px(cx + 1, y_top + 2, dw[2])

    # Rear-left & rear-right powder kegs + front center danger-marked keg
    draw_powder_keg(28, 6, 19, 5)
    draw_powder_keg(38, 7, 20, 5)
    draw_powder_keg(33, 10, 24, 5)
    # White danger skull/cross stencil on front powder keg belly
    c.rect(32, 16, 34, 18, cr[5])
    c.px(32, 18, rd[1])
    c.px(34, 18, rd[1])

    # FOREGROUND: Long Artillery Sponge-Rammer & Worm Staff resting diagonally across rack (x=5..42, y=21..26)
    c.line(8, 25, 39, 21, cd[5])
    c.line(8, 26, 39, 22, wd[3])
    # Fuzzy white sheepskin sponge head on left end (x=4..9, y=23..27)
    c.ellipse(6.5, 25, 2.8, 2.0, cr[4])
    c.ellipse(6.0, 24.5, 2.0, 1.3, cr[6])
    # Iron powder-soot rammer head on right end (x=39..42, y=20..23)
    c.rect(39, 20, 42, 23, kr[2])
    c.hline(39, 42, 20, stl[4])

    c.shadow_under(3, 44, 28, 29, st[0])
    c.outline_silhouette(ink)

    # Post-outline cannonball & brass hoop specular glints
    c.px_if_opaque(13, 9, R["white"][6])
    c.px_if_opaque(30, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w03-frt-gat (4x4 = 64x64, formClass C)
# Weathered limestone sea-fortress archway fitted with raised riveted iron portcullis grate.
# ---------------------------------------------------------------------------
def make_frt_gat() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"][0]
    st = R["stone"]
    fg = R["flagstone"]
    cr = R["cream"]
    stl = R["steel"]
    kr = R["kuro"]
    ms = R["moss"]
    yl = R["yellow"]

    # 3/4 Battlement rooftop walkway slab (x=5..58, y=5..12)
    c.rect(6, 7, 57, 13, fg[3])
    c.hline(6, 57, 7, cr[4])

    # Four crenellated stone merlons along front parapet (each with 3px sunlit 3/4 top plane!)
    merlons = [(4, 15), (19, 29), (34, 44), (48, 59)]
    for mx0, mx1 in merlons:
        c.rect(mx0, 3, mx1, 6, cr[5])
        c.hline(mx0, mx1, 6, cr[3])
        c.rect(mx0, 7, mx1, 13, cr[3] if mx0 < 34 else st[4])
        c.vline(mx0, 3, 13, cr[5])
        c.vline(mx1, 4, 13, st[2])
    # Embrasure sills between merlons
    for ex0, ex1 in ((16, 18), (30, 33), (45, 47)):
        c.rect(ex0, 9, ex1, 11, cr[4])
        c.rect(ex0, 12, ex1, 13, st[3])

    # Projecting corbelled stone cornice & machicolation band (x=3..60, y=14..18)
    c.rect(3, 14, 60, 15, cr[5])
    c.rect(3, 16, 60, 17, st[3])
    for cx0 in range(6, 59, 6):
        c.rect(cx0, 17, cx0 + 2, 18, st[2])
    c.hline(4, 59, 19, fg[1])

    # Main Sea-Fortress Gateway Wall & Flanking Bastion Piers (x=4..59, y=19..59)
    c.rect(4, 19, 59, 59, cr[3])
    # Right side softer shade for 3/4 top-left sun
    c.rect(44, 19, 59, 59, cr[2])
    # Left & right rusticated corner quoins
    for y in range(20, 58, 6):
        w_q = 5 if (y // 6) % 2 == 0 else 3
        c.rect(4, y, 4 + w_q, y + 4, cr[4])
        c.hline(4, 4 + w_q, y, cr[5])
        c.rect(59 - w_q, y, 59, y + 4, st[3])
        c.hline(59 - w_q, 59, y + 4, fg[1])

    # Ashlar horizontal stone courses & staggered vertical joints across facade
    for y in range(23, 58, 5):
        c.hline(4, 59, y, fg[2])
        offset = 3 if (y // 5) % 2 == 0 else 0
        for jx in range(8 + offset, 57, 7):
            c.vline(jx, y - 4, y - 1, fg[3])

    # Stepped battered plinths at base of left & right piers (y=53..60)
    for px0, px1 in ((3, 20), (43, 60)):
        c.rect(px0, 53, px1, 54, cr[4])
        c.rect(px0, 55, px1, 60, st[3] if px0 < 30 else st[2])
        c.hline(px0, px1, 60, st[1])
    # Sea-spray moss patches clinging to lower limestone blocks
    for mx, my in ((5, 58), (6, 57), (7, 59), (17, 59), (45, 58), (46, 59), (56, 58), (57, 57)):
        c.px(mx, my, ms[3] if mx < 30 else ms[2])

    # Carve out central arched gateway passage (center cx=31.5, arch spring y=33, radius rx=12, ry=11, down to y=60)
    cx_arch = 31.5
    for y in range(22, 61):
        for x in range(20, 44):
            inside = False
            if y >= 33:
                inside = True
            else:
                dx = (x - cx_arch) / 12.0
                dy = (y - 33.0) / 11.0
                if dx * dx + dy * dy <= 1.0:
                    inside = True
            if inside:
                # Clear to transparent open passageway!
                c.px(x, y, None)

    # 3/4 Inner left jamb thickness wall (x=20..23, y=28..59) showing stone depth inside arch!
    for y in range(27, 60):
        for x in range(20, 24):
            if c.get_alpha(x, y) == 0:
                # Check within inner offset arch
                dx = (x - (cx_arch + 3.0)) / 12.0
                dy = (y - 34.5) / 11.0
                if y < 35 and dx * dx + dy * dy <= 1.0:
                    continue
                c.px(x, y, st[2] if (y // 5) % 2 == 0 else fg[2])
    c.vline(23, 33, 59, st[1])

    # Carved Stone Voussoir Arch Ring & Keystone around opening (r_in=12, r_out=15)
    for i in range(65):
        ang = math.pi * i / 64.0
        for r_off in (12.3, 13.3, 14.3):
            vx = int(round(cx_arch - r_off * math.cos(ang)))
            vy = int(round(33.0 - (r_off * 0.92) * math.sin(ang)))
            col = cr[4] if vx < 32 else cr[3]
            if i % 8 == 0:
                col = fg[2]
            c.px(vx, vy, col)
    # Prominent carved trapezoidal keystone at crown of arch (x=29..34, y=18..22)
    c.poly([(29, 18), (34, 18), (33, 22), (30, 22)], cr[5])
    c.px(31, 20, yl[4])
    c.px(32, 20, yl[3])

    # Bronze naval anchor medallions mounted on flanking stone piers (x=11, y=32 and x=52, y=32)
    for ax in (11, 51):
        c.rect(ax - 2, 29, ax + 2, 35, st[1])
        c.vline(ax, 30, 34, yl[4])
        c.hline(ax - 1, ax + 1, 31, yl[4])
        c.hline(ax - 2, ax + 2, 34, yl[3])

    # Raised Riveted Wrought-Iron Portcullis Grate suspended in upper archway (x=21..43, y=23..45)
    # Horizontal iron crossbars with bright rivets
    for hy in (27, 33, 39):
        for x in range(21, 44):
            # Only draw inside arch opening
            if y := hy:
                dx = (x - cx_arch) / 12.2
                dy = (y - 33.0) / 11.2
                if y >= 33 or dx * dx + dy * dy <= 1.0:
                    c.px(x, hy, stl[3])
                    c.px(x, hy + 1, kr[1])
    # Vertical iron bars + menacing downward iron spikes at y=42..45
    for vx in (23, 27, 31, 35, 39, 42):
        for y in range(23, 43):
            dx = (vx - cx_arch) / 12.2
            dy = (y - 33.0) / 11.2
            if y >= 33 or dx * dx + dy * dy <= 1.0:
                c.px(vx, y, stl[4] if vx < 34 else stl[3])
                if vx + 1 <= 43:
                    c.px(vx + 1, y, kr[1])
        # Sharp iron portcullis spike tip hanging in open doorway!
        c.px(vx, 43, stl[4])
        c.px(vx + 1, 43, stl[2])
        c.px(vx, 44, stl[5])
        # Bright iron rivets at crossbar intersections
        for hy in (27, 33, 39):
            if c.get_alpha(vx, hy) == 255:
                c.px(vx, hy, stl[6])

    # Winch chains disappearing up into arch soffit (x=25, x=38)
    c.vline(25, 24, 27, stl[5])
    c.vline(37, 24, 27, stl[4])

    c.shadow_under(3, 21, 61, 62, st[0])
    c.shadow_under(42, 60, 61, 62, st[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. pi-w03-frt-bth (2x3 = 32x48, formClass B)
# Tall hexagonal colonial stone sentry guard box topped with terracotta turret roof and lantern.
# ---------------------------------------------------------------------------
def make_frt_bth() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    st = R["stone"]
    fg = R["flagstone"]
    cr = R["cream"]
    rt = R["rooftile"]
    bk = R["brick"]
    stl = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    ms = R["moss"]

    # Stepped hexagonal stone garita plinth base (x=5..24, y=38..44)
    c.poly([(7, 38), (22, 38), (24, 40), (5, 40)], cr[5])
    c.rect(5, 40, 10, 44, cr[3])
    c.rect(11, 40, 18, 44, st[4])
    c.rect(19, 40, 24, 44, st[2])
    c.hline(5, 24, 44, st[1])
    c.px(6, 43, ms[3])
    c.px(22, 43, ms[2])

    # Three visible vertical facets of hexagonal limestone sentry turret (y=16..38)
    # Left sunlit facet (x=6..10)
    c.rect(6, 16, 10, 38, cr[4])
    c.vline(6, 16, 38, cr[5])
    # Center front facet (x=11..18)
    c.rect(11, 16, 18, 38, cr[3])
    # Right shaded facet (x=19..23)
    c.rect(19, 16, 23, 38, st[3])
    c.vline(23, 16, 38, st[2])

    # Vertical facet corner seams & ashlar block courses
    c.vline(10, 16, 38, cr[5])
    c.vline(19, 16, 38, fg[2])
    for cy_line in (20, 25, 30, 35):
        c.hline(6, 10, cy_line, cr[2])
        c.hline(11, 18, cy_line, fg[3])
        c.hline(19, 23, cy_line, fg[1])

    # Colonial keyhole / arched sentry lookout window on center facet (x=13..16, y=21..29)
    c.rect(13, 22, 16, 28, ink)
    c.hline(14, 15, 21, ink)
    # Inner right stone reveal & projecting sunlit window sill
    c.vline(16, 22, 28, st[1])
    c.hline(12, 17, 29, cr[5])
    c.hline(12, 17, 30, st[2])
    # Narrow side musket loophole on left facet
    c.vline(8, 23, 26, st[1])

    # Molded colonial limestone cornice collar (x=5..24, y=13..16)
    c.rect(5, 14, 24, 15, cr[5])
    c.rect(18, 14, 24, 15, cr[3])
    c.hline(6, 23, 16, st[2])

    # Faceted Terracotta Dome / Turret Cupola Roof (x=5..24, y=5..13)
    for dy in range(9):
        y = 13 - dy
        half = int(round(9.5 * math.cos((dy / 9.5) * (math.pi * 0.46))))
        xl = max(5, 15 - half)
        xr = min(24, 14 + half)
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            rel = (x - xl) / span
            if rel < 0.28:
                col = rt[5] if dy % 2 == 0 else bk[5]
            elif rel < 0.62:
                col = rt[3] if dy % 2 == 0 else bk[4]
            else:
                col = bk[2] if dy % 2 == 0 else rt[1]
            c.px(x, y, col)
    # Eave tile scallops along y=13
    for x in range(5, 25, 2):
        c.px(x, 13, rt[4] if x < 16 else bk[2])
    # Brass ball-and-spike finial atop cupola (x=14..15, y=2..4)
    c.rect(14, 3, 15, 4, yl[4])
    c.px(14, 2, yl[5])

    # Wrought-iron bracket & warm glowing sentry lantern on right side (x=24..28, y=17..24)
    c.hline(24, 27, 18, kr[2])
    c.line(24, 20, 26, 18, kr[2])
    c.px(27, 19, stl[3])
    c.rect(26, 20, 28, 23, yl[3])
    c.hline(26, 28, 20, kr[2])
    c.hline(26, 28, 24, kr[2])

    c.shadow_under(5, 25, 45, 46, st[0])
    c.outline_silhouette(ink)

    # Post-outline glowing sentry lantern glass & brass finial glint
    c.px(27, 21, R["white"][6])
    c.px(27, 22, og[5])
    c.px(26, 21, yl[5])
    c.px_if_opaque(14, 3, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w03-frt-chn (3x2 = 48x32, formClass B)
# Heavy geared iron harbor-boom chain winch mechanism anchoring massive black iron links.
# ---------------------------------------------------------------------------
def make_frt_chn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    st = R["stone"]
    fg = R["flagstone"]
    cr = R["cream"]
    stl = R["steel"]
    kr = R["kuro"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]

    # Heavy bolted stone harbor pier foundation block (x=4..43, y=20..28)
    c.poly([(7, 20), (41, 20), (43, 24), (4, 24)], fg[4])
    c.hline(7, 41, 20, cr[4])
    c.rect(4, 24, 43, 28, st[2])
    c.hline(4, 43, 24, fg[5])
    c.hline(4, 43, 28, st[1])
    for jx in (14, 24, 34):
        c.vline(jx, 25, 27, fg[1])
    # Iron anchor bolts set in stone corners
    for bx, by in ((7, 22), (40, 22)):
        c.rect(bx, by, bx + 1, by + 1, stl[4])

    # Left A-frame cast-iron winch housing cheek (x=9..13, y=8..23)
    c.poly([(11, 8), (13, 8), (14, 23), (8, 23)], kr[2])
    c.line(11, 8, 8, 23, stl[4])
    c.rect(10, 18, 12, 21, fg[3])  # cut-out truss hole

    # Central horizontal drum barrel wrapped in heavy iron boom chain coils (x=14..32, y=10..19)
    c.rect(14, 10, 32, 19, wd[2])
    c.hline(14, 32, 10, cd[4])
    # Coiled vertical chain wraps around the drum (6 thick iron link wraps)
    for cx0 in range(15, 32, 3):
        c.rect(cx0, 9, cx0 + 1, 20, kr[2])
        c.vline(cx0, 10, 14, stl[4])
        c.px(cx0, 11, stl[5])
        c.px(cx0 + 1, 16, kr[0])
        c.px(cx0, 19, kr[1])

    # Right A-frame cast-iron cheek + Oversized Toothed Spur Gear & Ratchet Pawl (x=32..42, y=6..23)
    c.poly([(33, 8), (35, 8), (36, 23), (31, 23)], kr[2])
    # Large toothed spur gear wheel (cx=37, cy=14, r=6.5)
    c.ellipse(37, 14, 6.2, 6.2, kr[2])
    c.ellipse(37, 14, 4.8, 4.8, stl[3])
    c.ellipse(37, 14, 3.2, 3.2, kr[1])
    # Gear teeth projecting around rim
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        tx = int(round(37 + 6.8 * math.cos(ang)))
        ty = int(round(14 + 6.8 * math.sin(ang)))
        c.px(tx, ty, stl[4] if ty < 14 else kr[2])
    # Gear spokes, brass axle bushing, and heavy oak hand-crank extending forward-right
    c.hline(33, 41, 14, stl[4])
    c.vline(37, 10, 18, stl[4])
    c.rect(36, 13, 38, 15, yl[4])
    # Crank arm + wooden grip handle (x=38..44, y=14..19)
    c.line(37, 14, 41, 18, stl[5])
    c.rect(41, 17, 44, 19, cd[4])
    c.hline(41, 44, 17, cd[5])

    # Massive interlocked black-iron harbor boom chain links paying out forward-left over stone lip!
    chain_pts = [(22, 18), (19, 20), (16, 22), (13, 24), (9, 25), (5, 26)]
    for idx, (lx, ly) in enumerate(chain_pts):
        if idx % 2 == 0:
            # Open oval link seen flat in 3/4
            c.ellipse(lx, ly, 2.8, 1.8, kr[1])
            c.ellipse(lx, ly - 0.3, 2.4, 1.4, stl[3])
            c.px(lx, ly, fg[2])
            c.px(lx - 1, ly - 1, stl[5])
        else:
            # Edge-on link interlocking the flat ovals
            c.rect(lx - 1, ly - 1, lx + 1, ly + 1, kr[2])
            c.hline(lx - 1, lx + 1, ly - 1, stl[5])

    c.shadow_under(4, 43, 29, 29, st[0])
    c.outline_silhouette(ink)
    c.px_if_opaque(37, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w03-frt-drg (3x2 = 48x32, formClass B)
# Spiked iron-banded floating timber harbor defense boom log chained with metal rings.
# ---------------------------------------------------------------------------
def make_frt_drg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    stl = R["steel"]
    kr = R["kuro"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]

    # Subtle turquoise water-line foam & wet reflection cushion beneath floating boom (x=5..42, y=22..27)
    c.ellipse(23.5, 24, 19, 3.2, tl[1])
    for wx in (8, 13, 19, 26, 33, 38):
        c.hline(wx, wx + 2, 25, gl[5])
        c.px(wx + 1, 26, tl[3])

    # End mooring swivel rings & heavy iron boom chains linking left & right (x=2..8, x=39..45)
    for ex, dir_s in ((6, -1), (41, 1)):
        c.ellipse_ring(ex + dir_s * 2, 18, 2, 2, stl[3], 24)
        c.rect(ex + dir_s * 4 - 1, 18, ex + dir_s * 4 + 1, 20, kr[2])
        c.px(ex + dir_s * 4, 18, stl[5])

    # Rear/upper iron anti-ship spikes (drawn BEFORE log cylinder so spikes emerge cleanly behind)
    collar_xs = [11, 19, 28, 36]
    for cx0 in collar_xs:
        # Rear-angled upper spike
        c.line(cx0, 12, cx0 + 2, 6, kr[2])
        c.line(cx0 + 1, 12, cx0 + 2, 7, stl[4])
        c.px(cx0 + 2, 6, stl[6])

    # Massive 3/4 Cylindrical Tarred-Oak Floating Boom Log (x=6..41, y=11..23)
    for y in range(11, 24):
        rel = (y - 11) / 12.0
        if rel < 0.2:
            col = cd[4]
        elif rel < 0.45:
            col = wd[4]
        elif rel < 0.72:
            col = wd[3]
        elif rel < 0.88:
            col = dw[2]
        else:
            col = ms[2]  # Wet sea-algae waterline underside!
        c.hline(7, 40, y, col)
    # Wood bark grain & mossy barnacle flecks
    for gx, gy in ((9, 13), (15, 15), (23, 13), (31, 16), (38, 14)):
        c.hline(gx, gx + 3, gy, cd[5] if gy <= 14 else dw[3])
    for mx in (10, 16, 23, 25, 32, 38):
        c.px(mx, 22, ms[3])
        if mx % 2 == 0:
            c.px(mx + 1, 21, ms[2])

    # Left 3/4 circular sawn timber end-cap with iron end-cap hub (cx=7, cy=17, rx=2.5, ry=6)
    c.ellipse(7, 17, 2.5, 6.0, cd[3])
    c.ellipse(7, 17, 1.5, 4.0, cd[4])
    c.rect(6, 16, 8, 18, stl[3])
    # Right rounded log end-cap
    c.ellipse(40, 17, 2.2, 5.8, dw[2])
    c.rect(40, 16, 41, 18, kr[2])

    # Four Heavy Riveted Iron Collars + Menacing Forward & Upward Iron Spikes!
    for cx0 in collar_xs:
        # 2px wide curved iron band wrapping the log
        c.rect(cx0, 11, cx0 + 2, 23, kr[2])
        c.rect(cx0, 12, cx0 + 1, 17, stl[3])
        c.px(cx0, 12, stl[5])
        c.px(cx0 + 1, 15, stl[5])
        c.px(cx0 + 1, 20, stl[4])
        # Upward-left spike
        c.line(cx0, 11, cx0 - 2, 5, stl[4])
        c.line(cx0 + 1, 11, cx0 - 1, 6, kr[2])
        c.px(cx0 - 2, 5, stl[6])
        # Forward-jutting anti-hull spike (pointing front-left)
        c.line(cx0, 17, cx0 - 3, 20, stl[4])
        c.line(cx0 + 1, 18, cx0 - 2, 20, kr[1])
        c.px(cx0 - 3, 20, stl[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. pi-w03-frt-crst (2x2 = 32x32, formClass B, hang=True)
# Wall-mounted gilded bronze colonial navy coat-of-arms crest with crossed anchors and crown.
# ---------------------------------------------------------------------------
def make_frt_crst() -> Canvas:
    c = Canvas(2, 2)  # 32x32, wall-mounted (hang=True -> NO ground puddle shadow!)
    ink = R["ink"][0]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    cr = R["cream"]

    # TWIN CROSSED BRONZE NAVAL ANCHORS protruding behind the shield (x=3..28, y=5..28)
    # Anchor shafts crossing diagonally
    c.line(6, 7, 25, 26, ch[4])
    c.line(7, 7, 25, 25, yl[4])
    c.line(25, 7, 6, 26, ch[4])
    c.line(24, 7, 6, 25, yl[4])
    # Top-left & top-right anchor rings + wooden anchor stocks
    c.ellipse_ring(6, 7, 2, 2, yl[4], 16)
    c.line(4, 10, 9, 6, ch[5])
    c.ellipse_ring(25, 7, 2, 2, yl[3], 16)
    c.line(22, 6, 27, 10, ch[5])
    # Bottom-left curved anchor fluke arms (x=3..10, y=21..27)
    c.line(4, 22, 6, 26, yl[4])
    c.line(6, 26, 10, 27, yl[3])
    c.px(4, 21, yl[5])
    c.px(10, 27, ch[5])
    # Bottom-right curved anchor fluke arms (x=21..28, y=21..27)
    c.line(27, 22, 25, 26, yl[3])
    c.line(25, 26, 21, 27, ch[4])
    c.px(27, 21, yl[4])
    c.px(21, 27, ch[4])

    # ROYAL NAVY HEATER SHIELD PLAQUE (x=8..23, y=8..27) with 3/4 top rim thickness
    # Outer gilded bronze shield molding
    shield_outer = [(9, 8), (22, 8), (23, 10), (23, 18), (20, 23), (15.5, 27), (11, 23), (8, 18), (8, 10)]
    c.poly(shield_outer, ch[4])
    # Sunlit top-left bronze bevel
    c.hline(9, 22, 8, yl[5])
    c.hline(9, 22, 9, yl[4])
    c.vline(8, 10, 18, yl[4])
    c.line(8, 18, 15, 26, yl[3])
    c.vline(23, 10, 18, ch[3])

    # Inner deep royal-navy enamel field
    shield_inner = [(10, 10), (21, 10), (21, 17), (19, 21), (15.5, 25), (12, 21), (10, 17)]
    c.poly(shield_inner, nv[2])
    # Diagonal top-left navy sheen
    c.poly([(10, 10), (17, 10), (10, 17)], nv[3])
    c.hline(10, 21, 10, nv[1])

    # Embossed Golden Naval Compass Rose / Fouled Anchor Emblem inside shield center (cx=15.5, cy=16.5)
    c.vline(15, 12, 21, yl[4])
    c.vline(16, 12, 21, ch[5])
    c.hline(12, 19, 16, yl[4])
    c.px(13, 14, bl[4])
    c.px(18, 14, bl[4])
    c.px(13, 19, yl[3])
    c.px(18, 19, yl[3])
    c.rect(15, 15, 16, 17, yl[5])

    # GILDED ROYAL CROWN crowning top of shield (x=10..21, y=2..8)
    # Crimson velvet crown cushions peeking inside gold arches
    c.ellipse(13.5, 5.5, 2.2, 1.8, rd[3])
    c.ellipse(17.5, 5.5, 2.2, 1.8, rd[2])
    # Gold circlet band & 3 fleur-de-lis crown points
    c.rect(11, 6, 20, 8, yl[4])
    c.hline(11, 20, 8, ch[3])
    # Crown jewel points & central cross orb
    c.vline(11, 4, 6, yl[4])
    c.vline(15, 2, 6, yl[5])
    c.vline(16, 3, 6, yl[4])
    c.vline(20, 4, 6, yl[3])
    c.hline(14, 17, 3, yl[5])
    # Ruby & pearl jewels set along crown band
    c.px(12, 7, rd[4])
    c.px(15, 7, cr[6])
    c.px(16, 7, cr[5])
    c.px(19, 7, rd[3])

    c.outline_silhouette(ink)

    # Post-outline gilded bronze & crown jewel sparkles
    c.px_if_opaque(15, 2, R["white"][6])
    c.px_if_opaque(15, 16, R["white"][6])
    c.px_if_opaque(10, 8, R["white"][6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w03-frt-bat", 4, 3, "Class C", make_frt_bat),
    ("pi-w03-frt-tow", 2, 4, "Class C", make_frt_tow),
    ("pi-w03-frt-bar", 3, 2, "Class B", make_frt_bar),
    ("pi-w03-frt-bcn", 2, 4, "Class C", make_frt_bcn),
    ("pi-w03-frt-amm", 3, 2, "Class B", make_frt_amm),
    ("pi-w03-frt-gat", 4, 4, "Class C", make_frt_gat),
    ("pi-w03-frt-bth", 2, 3, "Class B", make_frt_bth),
    ("pi-w03-frt-chn", 3, 2, "Class B", make_frt_chn),
    ("pi-w03-frt-drg", 3, 2, "Class B", make_frt_drg),
    ("pi-w03-frt-crst", 2, 2, "Class B (hang)", make_frt_crst),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI03 Sea Fortress, Undersea & Fest - Batch pi03_b01 Sea Fortress Artillery & Defenses (4x QA | pirate-isles.json)",
        fill=(235, 242, 249, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 35, 48, 255),
            outline=(68, 82, 99, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (39, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 62, 77, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 86, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 86, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 120, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 47, 61, 255), outline=(108, 125, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 182, 198, 255))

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

    verify_against_catalog("pi03_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
