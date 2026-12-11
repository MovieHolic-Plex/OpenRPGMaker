#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b03.

Slug: si01_airship_dock_skyport / Batch: si01_b03
Title: 하늘항구 화물 크레인·부유 화물선·에테르 통·보급 상자 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left sunlit light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

    def get_alpha(self, x: int, y: int) -> int:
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. si-w01-crg-crn (4x5 = 64x80, Class A)
# Tall braced cedar-and-brass skyport dock crane hoisting a netted cargo crate over the edge.
# ---------------------------------------------------------------------------
def make_crg_crn() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    wh = R["white"]
    st = R["stone"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sw = R["straw"]
    sl = R["steel"]
    bl = R["blue"]
    kr = R["kuro"]

    # Heavy octagonal marble-and-iron swivel foundation on left (x=6..33, y=58..75)
    # 7px 3/4 top turntable deck (y=58..64) + 10px carved front masonry (y=65..74)
    c.chamfer_rect(6, 58, 33, 64, 3, wh[4])
    c.chamfer_rect(8, 59, 31, 63, 2, wh[5])
    c.hline(9, 30, 64, wh[6])
    c.rect(6, 65, 33, 74, st[2])
    c.hline(6, 33, 65, st[1])
    c.rect(8, 66, 19, 73, wh[2])
    c.rect(20, 66, 31, 73, wh[1])
    c.vline(19, 66, 74, st[1])
    # Brass slew-gear ring atop marble base (cx=19.5, cy=60.5)
    c.ellipse(19.5, 60.5, 9.5, 3.2, ch[2])
    c.ellipse(19.5, 59.8, 8.5, 2.6, og[4])

    # Left-rear stone-and-brass counterweight block (x=4..14, y=42..53)
    c.rect(4, 42, 14, 46, st[4])  # 5px 3/4 top cap
    c.hline(5, 13, 42, wh[5])
    c.rect(4, 47, 14, 52, st[2])
    c.hline(4, 14, 49, og[3])  # brass strap around counterweight
    c.thick_line(9, 52, 16, 57, 1, wd[2])  # support strut

    # Central vertical braced cedar kingpost mast (x=15..23, y=13..60)
    c.rect(15, 13, 23, 60, wd[2])
    c.rect(16, 13, 20, 59, cd[4])
    c.vline(16, 13, 59, cd[5])
    # Brass collar bands & geared cable winch drum at y=44..54
    for by in (18, 28, 38, 55):
        c.hline(15, 23, by, og[3])
        c.px(16, by, yl[5])
    c.rect(13, 44, 25, 52, ch[2])
    c.ellipse(14.0, 48.0, 2.4, 3.8, og[4])  # left brass gear wheel
    c.rect(16, 45, 23, 51, sw[4])           # wound cream winch cable
    for wy in (46, 48, 50):
        c.hline(16, 23, wy, sw[2])

    # Long angled cedar-and-brass crane jib boom extending up-right ((19, 32) -> (54, 8))
    c.thick_line(19, 33, 54, 9, 2, wd[2])
    c.thick_line(19, 32, 54, 8, 1, cd[4])
    c.line(19, 31, 53, 7, cd[5])
    # Under-boom diagonal timber strut brace
    c.thick_line(22, 43, 38, 20, 1, fw[3])
    # Steel tension tie-rod from kingpost finial (19, 13) to boom head (52, 8)
    c.line(20, 13, 51, 8, sl[4])
    c.line(20, 14, 40, 11, sl[2])
    # Kingpost brass cap & boom-tip brass pulley sheave (cx=54, cy=9)
    c.ellipse(19.0, 12.5, 4.5, 1.8, og[4])
    c.ellipse(54.0, 9.0, 3.2, 3.2, og[3])
    c.ellipse(54.0, 9.0, 2.0, 2.0, og[4])

    # Taut hoist wire & brass hook pulley dropping from boom tip (x=53..54, y=12..37)
    c.vline(53, 12, 34, sl[4])
    c.vline(54, 12, 34, sl[2])
    # Brass hook block (y=34..37)
    c.rect(52, 34, 55, 36, og[4])
    c.px(53, 37, sl[5])

    # Suspended 3/4 netted wooden sky-freight crate (x=45..59, y=41..57)
    # Rope sling lines from hook (53, 37) to 4 top corners of crate
    c.line(53, 37, 46, 41, sw[4])
    c.line(54, 37, 58, 41, sw[3])
    c.line(53, 37, 47, 45, sw[5])
    c.line(54, 37, 57, 45, sw[4])
    # 5px 3/4 crate top plane (y=41..45) + 11px crate front (y=46..56)
    c.rect(45, 41, 59, 45, cd[5])
    c.hline(46, 58, 45, cd[6])
    c.rect(45, 46, 59, 56, fw[3])
    c.frame(45, 46, 59, 56, wd[2])
    # Sky-blue shipping stripe & crisscrossing cream cargo net over crate
    c.rect(48, 48, 56, 50, bl[4])
    for nx in (48, 52, 56):
        c.vline(nx, 41, 56, sw[4])
    for ny in (43, 49, 53):
        c.hline(45, 59, ny, sw[4])

    c.outline_silhouette(kr[0], 2, 5, 61, 76)
    c.shadow_under(7, 35, 75, 77, R["asphalt"][1])
    # Cast shadow beneath suspended crate over dock edge
    c.shadow_ellipse(52.5, 72.0, 7.5, 2.5, R["asphalt"][1])

    # Post-outline gold glints on sheaves, gears & kingpost cap
    c.px(18, 12, yl[5])
    c.px(53, 8, yl[5])
    c.px(14, 46, yl[5])
    c.px(53, 35, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-crg-brg (4x3 = 64x48, Class B)
# Compact flat-deck hovering sky-barge rimmed with glowing blue lift stones and strapped crates.
# ---------------------------------------------------------------------------
def make_crg_brg() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sw = R["straw"]
    kr = R["kuro"]

    # Broad 11px deep 3/4 flat cedar barge cargo deck (x=5..58, y=16..26)
    deck_pts = [(10, 16), (55, 16), (59, 21), (56, 26), (9, 26), (4, 21)]
    c.poly(deck_pts, fw[3])
    c.poly([(11, 17), (54, 17), (57, 21), (55, 25), (10, 25), (6, 21)], cd[4])
    # Horizontal deck plank seams
    c.hline(9, 55, 19, wd[2])
    c.hline(7, 56, 22, wd[2])
    c.hline(10, 55, 26, cd[6])  # bright front coaming edge

    # Aft brass steering tiller & beacon stanchion on right stern (x=51..56, y=9..19)
    c.rect(52, 11, 54, 19, og[3])
    c.hline(49, 53, 11, fw[4])  # tiller handle
    c.rect(52, 8, 54, 10, tl[4])

    # Strapped cargo on hovering barge deck:
    # 1) Left wooden crate (x=13..26, y=10..22) -> 5px 3/4 top + 7px front
    c.rect(13, 10, 26, 14, cd[5])
    c.hline(13, 26, 14, wh[5])
    c.rect(13, 15, 26, 22, fw[3])
    c.frame(13, 15, 26, 22, wd[2])
    c.vline(19, 10, 22, sw[4])  # cinch strap
    # 2) Middle sky-blue tarped cargo crate (x=28..42, y=11..23)
    c.chamfer_rect(28, 11, 42, 15, 1, bl[4])
    c.hline(29, 41, 11, bl[5])
    c.rect(28, 16, 42, 23, bl[3])
    c.vline(35, 11, 23, sw[4])
    c.hline(28, 42, 19, sw[4])

    # Curved white-and-azure hovering barge hull front elevation (x=5..58, y=27..35)
    hull_pts = [(5, 22), (9, 27), (56, 27), (59, 22), (57, 32), (52, 35), (12, 35), (6, 31)]
    c.poly(hull_pts, wh[4])
    c.hline(10, 55, 27, og[4])  # brass gunwale rub-strake
    c.hline(10, 55, 28, ch[3])
    c.rect(11, 32, 53, 35, nv[2])  # lower navy keel trim

    # Four glowing cyan-blue levitation crystal pods inset along lower hull (x=14, 25, 37, 48)
    for lx in (14, 25, 37, 48):
        c.rect(lx - 2, 30, lx + 2, 34, og[2])
        c.rect(lx - 1, 31, lx + 1, 34, tl[4])

    c.outline_silhouette(kr[0], 2, 6, 61, 37)

    # Detached ground hover-shadow 6px below floating hull to sell true mid-air levitation!
    c.shadow_ellipse(32.0, 43.0, 24.0, 2.8, R["asphalt"][1])

    # Post-outline dazzling cyan lift-stone cores & stern lantern
    for lx in (14, 25, 37, 48):
        c.px(lx, 32, wh[6])
        c.px(lx - 1, 32, gl[6])
        c.px(lx + 1, 33, tl[5])
    c.px(53, 9, wh[6])
    c.px(15, 27, yl[5])
    c.px(45, 27, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-crg-aet (3x2 = 48x32, Class B)
# Trio of brass-bound pressurized blue-glowing aether ore barrels strapped to a skid.
# ---------------------------------------------------------------------------
def make_crg_aet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]

    # Slatted 3/4 cedar shipping skid pallet (x=4..43, y=20..27)
    # 5px 3/4 top deck (y=20..24) + 3px front skid blocks (y=25..27)
    c.chamfer_rect(4, 20, 43, 24, 1, cd[4])
    c.hline(5, 42, 24, cd[6])
    c.rect(4, 25, 43, 27, wd[2])
    c.rect(12, 26, 20, 27, wd[0])  # forklift notch
    c.rect(27, 26, 35, 27, wd[0])

    # Trio of pressurized brass-bound aether ore barrels (cx=12, 24, 36, y=6..23)
    for cx in (12, 24, 36):
        c.ellipse(cx, 22.0, 5.2, 2.0, nv[1])
        c.rect(cx - 5, 8, cx + 5, 22, nv[2])
        c.rect(cx - 4, 8, cx + 2, 22, nv[3])
        # Glowing vertical cyan crystal sight-slit on barrel front
        c.rect(cx - 1, 12, cx + 1, 18, gl[3])
        c.vline(cx, 12, 18, tl[4])
        # Upper & lower riveted brass hoops
        for hy in (11, 19):
            c.hline(cx - 5, cx + 5, hy, ch[3])
            c.hline(cx - 4, cx + 2, hy, og[4])
        # 5px 3/4 elliptical brass-rimmed pressure head (y=6..10)
        c.ellipse(cx, 8.2, 5.2, 2.4, og[3])
        c.ellipse(cx, 8.0, 4.0, 1.7, nv[3])
        # Central glowing cyan pressure valve cap on top lid
        c.rect(cx - 1, 7, cx + 1, 8, tl[4])

    # Horizontal leather-and-brass securing belt strapping all 3 barrels together at y=15
    c.hline(6, 41, 15, ch[4])
    c.rect(23, 14, 25, 16, og[4])  # central brass ratchet buckle

    c.outline_silhouette(kr[0], 2, 4, 45, 28)
    c.shadow_under(5, 44, 28, 29, R["asphalt"][1])

    # Post-outline glowing cyan ore cores & brass hoop highlights
    for cx in (12, 24, 36):
        c.px(cx, 7, wh[6])
        c.px(cx, 13, wh[6])
        c.px(cx, 14, tl[5])
        c.px(cx, 16, tl[5])
        c.px(cx - 3, 11, yl[5])
    c.px(24, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-crg-stk (3x2 = 48x32, Class B)
# Neatly stacked wooden sky-freight crates partly draped in sky-blue waterproof canvas.
# ---------------------------------------------------------------------------
def make_crg_stk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    sw = R["straw"]
    kr = R["kuro"]

    # Crate 1 (lower-left): 3/4 cedar crate (x=5..24, y=13..27)
    c.rect(5, 13, 24, 17, cd[5])  # 5px 3/4 top
    c.hline(5, 24, 17, cd[6])
    c.rect(5, 18, 24, 27, fw[3])
    c.frame(5, 18, 24, 27, wd[2])
    c.line(7, 26, 22, 19, cd[4])  # diagonal crate brace
    c.px(6, 19, og[4])
    c.px(23, 19, og[4])

    # Crate 2 (lower-right): 3/4 crate (x=25..42, y=14..27)
    c.rect(25, 14, 42, 18, cd[4])
    c.rect(25, 19, 42, 27, fw[2])
    c.frame(25, 19, 42, 27, wd[2])
    c.hline(26, 41, 23, wd[2])

    # Crate 3 (upper-center): stacked 3/4 crate (x=14..32, y=5..17)
    c.rect(14, 5, 32, 9, cd[5])  # 5px 3/4 top
    c.hline(14, 21, 9, cd[6])
    c.rect(14, 10, 32, 17, fw[3])
    c.frame(14, 10, 32, 17, wd[2])

    # Sky-blue waterproof canvas tarp draped across right half of upper crate & down over Crate 2
    tarp_pts = [(20, 5), (33, 5), (42, 14), (42, 23), (27, 24), (22, 17), (19, 10)]
    c.poly(tarp_pts, bl[3])
    # Sunlit top folds of canvas tarp
    c.poly([(20, 5), (32, 5), (39, 13), (27, 13), (19, 9)], bl[4])
    c.line(21, 6, 31, 6, bl[5])
    c.line(23, 9, 36, 15, bl[5])
    c.line(28, 15, 38, 21, bl[2])  # fold crease shadow
    # Brass tarp grommets & cream tie-down ropes
    for gx in (28, 34, 40):
        c.px(gx, 22, og[4])
        c.vline(gx, 23, 27, sw[4])
    c.line(20, 5, 22, 17, sw[4])

    c.outline_silhouette(kr[0], 3, 3, 44, 28)
    c.shadow_under(6, 44, 28, 29, R["asphalt"][1])

    # Post-outline highlights on tarp crest & brass corners
    c.hline(22, 29, 5, cw[5])
    c.px(28, 22, yl[5])
    c.px(34, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-crg-scl (3x2 = 48x32, Class B)
# Platform brass-and-oak cargo scale with tall balance beam for airship weight clearance.
# ---------------------------------------------------------------------------
def make_crg_scl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]
    bl = R["blue"]
    sw = R["straw"]
    kr = R["kuro"]

    # Heavy 3/4 oak-and-steel weighing deck platform on left (x=5..33, y=18..27)
    # 6px 3/4 platform top (y=18..23) + 4px iron scale chassis front (y=24..27)
    c.chamfer_rect(5, 18, 33, 23, 1, sl[4])
    c.rect(7, 19, 31, 22, fw[3])  # inlaid oak weigh-board
    c.hline(6, 32, 23, sl[5])
    c.rect(5, 24, 33, 27, sl[2])
    c.hline(5, 33, 24, sl[1])
    for rx in (9, 19, 29):
        c.px(rx, 25, og[4])

    # Sample sky-freight parcel sitting on the weighing deck (x=10..21, y=12..20)
    c.rect(10, 12, 21, 15, cd[5])  # 4px 3/4 parcel top
    c.hline(10, 21, 15, wh[5])
    c.rect(10, 16, 21, 20, ch[5])
    c.vline(15, 12, 20, sw[4])
    c.rect(17, 17, 19, 18, bl[4])  # blue customs clearance sticker

    # Right upright brass scale column & bolted iron base (x=33..42, y=5..27)
    c.rect(33, 22, 41, 27, sl[2])
    c.hline(34, 40, 22, sl[4])
    c.rect(36, 6, 38, 23, og[3])
    c.vline(36, 6, 23, og[4])
    # Round white weight clearance dial mounted mid-column (cx=37, cy=13)
    c.ellipse(37.0, 13.0, 3.0, 2.8, og[3])
    c.ellipse(37.0, 13.0, 2.0, 1.8, wh[5])
    c.px(38, 12, bl[3])

    # Horizontal brass sliding-poise balance beam at top (x=25..43, y=6..7)
    c.hline(25, 43, 6, og[4])
    c.hline(26, 42, 7, ch[3])
    c.rect(29, 5, 31, 7, yl[4])  # sliding brass poise weight
    # Hanging brass counterweight pan at right beam tip (x=41..43, y=7..16)
    c.vline(42, 7, 14, sl[4])
    c.rect(40, 14, 44, 16, og[4])

    c.outline_silhouette(kr[0], 3, 3, 45, 28)
    c.shadow_under(6, 43, 28, 29, R["asphalt"][1])

    # Post-outline gold beam glints
    c.px(30, 5, yl[5])
    c.px(37, 5, yl[5])
    c.px(42, 15, yl[5])
    c.px(37, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-crg-net (2x2 = 32x32, Class B)
# Tightly cinched rope sling bundle of barrels, flour sacks, and mail pouches ready for lift.
# ---------------------------------------------------------------------------
def make_crg_net() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    sw = R["straw"]
    ch = R["cha"]
    br = R["brick"]
    og = R["orange"]
    yl = R["yellow"]
    sl = R["steel"]
    kr = R["kuro"]

    # Item 1 (back-left): Stout wooden supply barrel (cx=11, y=10..25)
    c.rect(6, 12, 16, 24, fw[2])
    c.rect(7, 12, 13, 24, fw[3])
    c.hline(6, 16, 15, sl[3])
    c.hline(6, 16, 21, sl[3])
    c.ellipse(11.0, 12.0, 5.0, 2.2, cd[5])  # 4px 3/4 elliptical lid

    # Item 2 (right): Plump cream canvas flour sack (x=15..26, y=11..26)
    c.ellipse(20.5, 20.0, 5.5, 6.2, cr[4])
    c.ellipse(19.8, 19.2, 4.4, 5.0, cr[5])
    c.ellipse(19.0, 17.5, 3.0, 3.0, wh[5])
    # Tied flour sack cinch neck at top (x=18..22, y=10..13)
    c.rect(19, 10, 22, 12, cr[5])
    c.hline(19, 22, 12, og[3])

    # Item 3 (front-left): Russet leather mail pouch (x=7..17, y=18..27)
    c.chamfer_rect(7, 18, 17, 26, 1, br[4])
    c.chamfer_rect(8, 18, 16, 21, 1, br[5])  # 4px 3/4 pouch top flap
    c.px(12, 22, yl[5])  # brass clasp

    # Crisscrossing diamond-mesh cream rope cargo net cinching everything to top brass lift ring
    net_anchors = [(7, 17), (11, 25), (16, 26), (21, 26), (25, 19)]
    for ax, ay in net_anchors:
        c.line(16, 7, ax, ay, sw[4])
    for ny in (16, 20, 24):
        c.hline(7, 25, ny, sw[3])

    # Top gathered rope knot & forged brass lifting shackle ring (cx=16, y=4..8)
    c.rect(14, 7, 18, 9, sw[4])
    c.ellipse_ring(16.0, 5.2, 2.2, 1.8, og[4], 24)

    c.outline_silhouette(kr[0], 4, 2, 28, 28)
    c.shadow_under(7, 27, 28, 29, R["asphalt"][1])

    # Post-outline highlights
    c.px(15, 4, yl[5])
    c.px(16, 4, yl[5])
    c.px(12, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-crg-mal (2x2 = 32x32, Class B)
# Winged-emblem navy sky-mail postbox beside plump leather airmail courier bags.
# ---------------------------------------------------------------------------
def make_crg_mal() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    nv = R["navy"]
    bl = R["blue"]
    wh = R["white"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    kr = R["kuro"]

    # Left: Upright royal-navy sky-mail pillar postbox (x=5..16, y=5..27)
    # Marble plinth foot (y=24..27)
    c.rect(5, 24, 16, 27, st[3])
    c.hline(5, 16, 24, wh[5])
    # Cylindrical navy postbox body (x=6..15, y=8..24)
    c.rect(6, 8, 15, 24, nv[1])
    c.rect(7, 8, 13, 24, nv[2])
    c.rect(8, 8, 11, 24, nv[3])
    # 5px 3/4 domed navy-and-brass cap (y=5..9)
    c.ellipse(10.5, 8.2, 5.2, 2.2, og[3])
    c.ellipse(10.5, 7.2, 4.5, 2.0, nv[3])
    c.ellipse(10.0, 6.8, 3.0, 1.2, bl[4])
    c.px(10, 5, og[4])  # brass finial knob
    # Brass mail-drop slot hood (y=11..13)
    c.rect(8, 11, 13, 12, og[4])
    c.hline(8, 13, 13, kr[1])
    # Golden winged-letter emblem on front (y=16..19)
    c.hline(7, 14, 17, og[4])
    c.rect(9, 17, 12, 19, yl[4])

    # Right: Pair of plump saddle-leather airmail courier bags (x=16..27, y=14..27)
    # Back taller leather mailbag (x=16..24, y=14..25)
    c.chamfer_rect(16, 14, 24, 25, 1, ch[4])
    c.rect(17, 14, 23, 17, ch[5])  # 4px 3/4 top flap
    # Front plump russet courier satchel (x=18..27, y=18..27)
    c.chamfer_rect(18, 18, 27, 27, 1, ak[4])
    c.chamfer_rect(19, 18, 26, 21, 1, ak[5])  # 4px 3/4 top flap
    c.hline(19, 26, 21, ak[6])
    # Striped blue-and-white airmail parcel tag & brass buckle
    c.vline(22, 18, 26, ch[2])
    c.px(22, 23, yl[5])
    c.rect(24, 15, 26, 17, wh[5])
    c.px(25, 16, bl[4])

    c.outline_silhouette(kr[0], 3, 3, 29, 28)
    c.shadow_under(6, 28, 28, 29, R["asphalt"][1])

    # Post-outline gold postbox crest & finial gleams
    c.px(10, 5, yl[5])
    c.px(10, 17, yl[5])
    c.px(8, 16, yl[5])
    c.px(13, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-crg-dly (2x2 = 32x32, Class B)
# Two-wheeled wooden hand truck carrying a glowing cyan sky-crystal chunk in padded cradle.
# ---------------------------------------------------------------------------
def make_crg_dly() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    cr = R["cream"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    kr = R["kuro"]

    # Back recessed wheel & twin angled cedar hand-truck handles (x=5..18, y=5..25)
    c.ellipse(15.0, 22.5, 2.5, 2.5, kr[2])
    c.px(15, 22, og[3])
    # Twin inclined cedar side rails & cross-slats
    c.thick_line(6, 6, 15, 24, 1, wd[2])
    c.line(6, 6, 15, 24, fw[4])
    c.thick_line(11, 5, 20, 22, 1, wd[3])
    c.line(11, 5, 20, 22, cd[4])
    # Brass grip sleeves at handle tips
    c.rect(5, 5, 7, 7, og[4])
    c.rect(10, 4, 12, 6, og[4])
    # Padded cream canvas cushion lining the cradle
    c.poly([(10, 12), (18, 11), (22, 21), (14, 23)], cr[4])

    # Steel L-toe loading plate at bottom right (x=14..27, y=22..26)
    c.poly([(14, 24), (20, 21), (27, 23), (22, 26)], sl[4])
    c.line(14, 25, 22, 26, sl[2])

    # Large faceted glowing cyan sky-crystal chunk resting in cradle (x=14..26, y=8..23)
    # Main tall hexagonal crystal prism + secondary side crystal shard
    c.poly([(18, 8), (23, 10), (24, 21), (17, 23), (14, 17)], tl[3])
    c.poly([(18, 8), (21, 11), (21, 21), (17, 22), (15, 16)], tl[4])
    c.poly([(22, 12), (26, 13), (25, 22), (21, 22)], gl[4])
    # Leather-and-brass securing strap across crystal waist
    c.line(12, 17, 25, 16, ch[3])
    c.px(19, 17, og[4])

    # Foreground spoked brass-hubbed dolly wheel (cx=11.5, cy=25.0)
    c.ellipse(11.5, 25.0, 3.2, 3.2, kr[2])
    c.ellipse(11.5, 25.0, 1.8, 1.8, og[4])

    c.outline_silhouette(kr[0], 3, 2, 28, 29)
    c.shadow_under(8, 27, 28, 29, R["asphalt"][1])

    # Post-outline dazzling sunlit cyan-white crystal facets & wheel hub gleam
    c.poly([(18, 9), (20, 11), (19, 15), (16, 14)], tl[5])
    c.vline(18, 9, 14, gl[6])
    c.px(18, 9, wh[6])
    c.px(19, 10, wh[6])
    c.px(24, 14, gl[6])
    c.px(11, 25, yl[5])
    c.px(19, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-crg-pdr (3x2 = 48x32, Class B)
# Low slatted cargo pallet loaded with banded silk bales and brass canisters.
# ---------------------------------------------------------------------------
def make_crg_pdr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]

    # Low slatted 3/4 cedar dock pallet (x=4..43, y=19..27)
    # 6px 3/4 slatted top plane (y=19..24) + 3px front runner beam with fork slots (y=25..27)
    c.chamfer_rect(4, 19, 43, 24, 1, cd[4])
    c.hline(5, 42, 21, wd[3])
    c.hline(5, 42, 24, cd[6])
    c.rect(4, 25, 43, 27, wd[2])
    c.rect(10, 26, 20, 27, kr[1])  # left fork pocket
    c.rect(27, 26, 37, 27, kr[1])  # right fork pocket

    # Left cargo: Three stacked rolled sky-silk & cloud-cotton fabric bales (x=6..26, y=8..23)
    def draw_bale(x0: int, x1: int, yc: int, body_cols: list[RGBA], band_col: RGBA) -> None:
        c.rect(x0, yc - 3, x1, yc + 3, body_cols[2])
        c.rect(x0, yc - 3, x1, yc, body_cols[4])
        c.hline(x0 + 1, x1 - 1, yc - 2, body_cols[5])
        # Spiral rolled cloth end-face on right
        c.ellipse(x1, yc, 2.0, 3.0, body_cols[3])
        c.px(x1, yc, body_cols[5])
        # Gold binding ribbons
        for bx in (x0 + 3, x1 - 4):
            c.vline(bx, yc - 3, yc + 3, band_col)

    # Bottom two bales (azure silk & pearl-white cloud-cotton) + top azure bale
    draw_bale(6, 17, 19, bl, og[4])
    draw_bale(16, 26, 20, wh, og[4])
    draw_bale(10, 22, 13, bl, yl[4])

    # Right cargo: Twin upright gleaming brass-and-cyan pressurized canisters (cx=31, 38, y=9..23)
    for cx in (31, 38):
        c.rect(cx - 3, 11, cx + 3, 23, ch[3])
        c.rect(cx - 2, 11, cx + 1, 22, og[3])
        c.vline(cx - 1, 11, 22, og[4])
        # Glowing cyan gauge window on canister front
        c.rect(cx - 1, 15, cx, 19, tl[4])
        # 4px 3/4 domed brass canister cap & valve handle
        c.ellipse(cx, 10.5, 3.0, 1.8, og[4])
        c.hline(cx - 1, cx + 1, 8, og[4])

    c.outline_silhouette(kr[0], 2, 6, 45, 28)
    c.shadow_under(5, 44, 28, 29, R["asphalt"][1])

    # Post-outline highlights on canisters & silk ribbons
    for cx in (31, 38):
        c.px(cx - 1, 9, yl[5])
        c.px(cx - 1, 16, wh[6])
        c.px(cx, 17, tl[5])
    c.px(13, 10, yl[5])
    c.px(18, 10, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-crg-off (2x2 = 32x32, Class B)
# Small dockside customs desk with manifest ledger, inkwell, brass stamp, and oil lamp.
# ---------------------------------------------------------------------------
def make_crg_off() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    br = R["brick"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    bl = R["blue"]
    kr = R["kuro"]

    # Customs podium desk front cabinet & legs (x=5..26, y=15..27)
    c.rect(5, 16, 26, 25, wd[2])
    c.hline(5, 26, 16, wd[1])  # desktop overhang shadow
    # Front drawer & lower paneled customs crest front
    c.rect(7, 17, 24, 19, fw[3])
    c.px(15, 18, og[4])  # brass keyhole pull
    c.rect(7, 21, 24, 24, fw[2])
    c.hline(13, 18, 22, bl[4])  # painted skyport wing mark
    # Four sturdy desk feet (y=25..27)
    for lx in (5, 24):
        c.rect(lx, 25, lx + 2, 27, wd[2])
        c.px(lx + 1, 26, fw[3])

    # 8px deep 3/4 mahogany-and-cedar desktop (x=4..27, y=8..15) + low brass back rail
    c.chamfer_rect(4, 8, 27, 15, 1, br[3])
    c.rect(5, 9, 26, 14, fw[4])
    c.hline(5, 26, 15, cd[6])  # bright front edge highlight
    c.hline(5, 26, 7, og[3])   # brass gallery back lip

    # Desktop props:
    # 1) Open cream manifest ledger on left (x=6..15, y=9..14)
    c.rect(6, 9, 15, 14, wh[5])
    c.vline(10, 9, 14, cd[3])  # center book spine crease
    c.hline(7, 9, 11, wd[3])
    c.hline(12, 14, 11, wd[3])
    c.px(13, 13, rd[4])        # red customs wax seal!

    # 2) Glass inkwell with white feather quill & gleaming brass stamp (x=16..20)
    c.rect(16, 9, 18, 11, bl[2])
    c.line(17, 9, 19, 5, wh[6])  # angled white feather quill!
    c.rect(18, 12, 20, 14, og[4])
    c.px(19, 11, fw[2])          # wooden stamp knob

    # 3) Glowing brass-and-cyan dockside lantern on right corner (x=22..25, y=4..12)
    c.rect(22, 10, 25, 12, og[3])
    c.rect(22, 6, 25, 10, tl[4])
    c.hline(22, 25, 5, og[4])

    c.outline_silhouette(kr[0], 2, 3, 29, 28)
    c.shadow_under(6, 27, 28, 29, R["asphalt"][1])

    # Post-outline lantern glow, quill tip & gold stamp highlight
    c.px(23, 7, wh[6])
    c.px(24, 8, gl[6])
    c.px(23, 5, yl[5])
    c.px(19, 5, wh[6])
    c.px(19, 13, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-crg-crn", 4, 5, "Class A", make_crg_crn),
    ("si-w01-crg-brg", 4, 3, "Class B", make_crg_brg),
    ("si-w01-crg-aet", 3, 2, "Class B", make_crg_aet),
    ("si-w01-crg-stk", 3, 2, "Class B", make_crg_stk),
    ("si-w01-crg-scl", 3, 2, "Class B", make_crg_scl),
    ("si-w01-crg-net", 2, 2, "Class B", make_crg_net),
    ("si-w01-crg-mal", 2, 2, "Class B", make_crg_mal),
    ("si-w01-crg-dly", 2, 2, "Class B", make_crg_dly),
    ("si-w01-crg-pdr", 3, 2, "Class B", make_crg_pdr),
    ("si-w01-crg-off", 2, 2, "Class B", make_crg_off),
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
    cell_w, cell_h = 340, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Sky Island Airship Dock - Batch si01_b03 Cranes, Hover-Barges & Sky Freight (4x QA | sky-island.json)",
        fill=(235, 244, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 36, 54, 255),
            outline=(66, 88, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 74, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 94, 122, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 94, 122, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 68, 255), outline=(112, 140, 176, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(238, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 216, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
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

    verify_against_catalog("si01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
