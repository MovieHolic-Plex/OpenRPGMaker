#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b07.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b07
Title: 풍화된 고대 하늘 유적·무너진 기둥·이끼 비문·폐허 아치 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left sunlit)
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


def draw_moss_cluster(c: Canvas, cx: int, cy: int, rx: int, ry: int, flower_col: RGBA | None = None) -> None:
    gn = R["green"]
    fl = R["foliage"]
    c.ellipse(cx, cy + 0.5, rx, ry, fl[2])
    c.ellipse(cx - 0.4, cy, max(1.0, rx - 0.7), max(1.0, ry - 0.5), gn[3])
    c.ellipse(cx - 0.8, cy - 0.4, max(0.8, rx * 0.55), max(0.8, ry * 0.55), gn[4])
    c.px(cx - max(0, rx // 2), cy - max(0, ry // 2), gn[5])
    if flower_col is not None:
        c.px(cx + max(0, rx // 3), cy, flower_col)


# ---------------------------------------------------------------------------
# 1. si-w02-rui-col (2x3 = 32x48, Class A)
# Fractured fluted white-marble ruin column draped with emerald moss and trailing ivy.
# ---------------------------------------------------------------------------
def make_rui_col() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    fl = R["foliage"]
    pk = R["pink"]
    ink = R["ink"]

    # Stepped cracked white-marble plinth base (x=5..26, y=34..43)
    c.chamfer_rect(5, 36, 26, 43, 2, cw[1])
    c.chamfer_rect(6, 35, 25, 41, 2, wh[4])
    c.hline(7, 22, 35, wh[5])
    c.hline(6, 20, 39, og[3])  # weathered gold inlay strip (broken on right)
    # Torus column base molding
    c.ellipse(15.5, 34.5, 8.2, 2.8, cw[2])
    c.ellipse(15.5, 33.8, 7.6, 2.4, wh[5])

    # Fluted column shaft (x=9..22, y=11..34) with diagonal jagged fracture top!
    top_profile = [14, 12, 11, 10, 10, 11, 13, 14, 16, 15, 17, 18, 17, 19]
    for idx, x in enumerate(range(9, 23)):
        yt = top_profile[idx]
        if idx < 3:
            col = wh[5]
        elif idx < 7:
            col = wh[6] if idx % 2 == 0 else wh[4]
        elif idx < 11:
            col = wh[4] if idx % 2 == 0 else cw[2]
        else:
            col = cw[1]
        c.vline(x, yt + 3, 33, col)

    # Exposed jagged 3/4 oblique fracture top surface (tilted down-right)
    c.poly([(9, 14), (14, 9), (20, 12), (22, 17), (17, 19), (11, 17)], wh[5])
    c.poly([(11, 14), (15, 11), (19, 13), (21, 16), (17, 18)], cw[3])
    # Ancient bronze/stone dowel socket hole in center of broken drum
    c.rect(15, 13, 16, 14, st[1])
    c.px(14, 13, wh[6])

    # Weathered diagonal crack on shaft
    c.line(12, 24, 16, 28, cw[0])
    c.line(16, 28, 19, 31, st[2])

    # Emerald moss pads blanketing top-left break, plinth corner, and trailing ivy vine
    draw_moss_cluster(c, 12, 14, 3, 2, pk[5])
    draw_moss_cluster(c, 19, 18, 2, 2, yl[5])
    # Trailing ivy vine cascading down front flutes
    vine_pts = [(13, 16), (14, 18), (14, 20), (15, 22), (16, 24), (15, 26), (15, 28), (14, 30)]
    for vx, vy in vine_pts:
        c.px(vx, vy, fl[3])
        if vy % 4 == 0:
            c.px(vx - 1, vy, gn[4])
            c.px(vx + 1, vy + 1, gn[3])
    c.px(14, 21, pk[5])

    # Base moss & fallen marble chip
    draw_moss_cluster(c, 8, 41, 3, 2, yl[5])
    draw_moss_cluster(c, 23, 42, 3, 2, None)
    c.rect(24, 41, 26, 43, wh[4])
    c.px(24, 41, wh[6])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 2. si-w02-rui-fln (4x2 = 64x32, Class B)
# Toppled segmented white-marble pillar drums half-blanketed in clover and moss.
# ---------------------------------------------------------------------------
def make_rui_fln() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    pk = R["pink"]
    ink = R["ink"]

    # Moss & clover ground bed tying the three fallen column drums together
    c.ellipse(31.0, 22.0, 25.0, 5.5, R["foliage"][2])
    c.ellipse(22.0, 22.0, 14.0, 4.5, gn[2])
    c.ellipse(42.0, 21.5, 13.0, 4.5, gn[2])

    def draw_fallen_drum(x0: int, x1: int, yc: int, ry: int, gold_band: bool = False) -> None:
        # Horizontal barrel body
        for dy in range(-ry, ry + 1):
            y = yc + dy
            if dy < -ry // 2:
                col = wh[6]
            elif dy <= 0:
                col = wh[5]
            elif dy <= ry // 2:
                col = wh[3]
            else:
                col = cw[1]
            c.hline(x0, x1, y, col)
            # Horizontal flute groove every 2px
            if dy in (-ry + 2, 0, ry - 2):
                c.hline(x0 + 1, x1 - 1, y, cw[2] if dy <= 0 else cw[0])
        if gold_band:
            c.vline(x1 - 2, yc - ry + 1, yc + ry - 1, og[4])
            c.px(x1 - 2, yc - ry + 2, yl[5])
        # Visible 3/4 elliptical cross-section end face on the left (x=x0)
        c.ellipse(x0, yc, 3.2, ry, cw[2])
        c.ellipse(x0, yc, 2.5, max(1.0, ry - 0.8), wh[4])
        # Square dowel mortise socket in center of drum face
        c.rect(x0 - 1, yc - 1, x0, yc, st[1])
        # Rounded right drum end cap
        c.ellipse(x1, yc, 2.4, ry, cw[2])
        c.ellipse(x1 - 0.5, yc - 0.5, 1.8, max(1.0, ry - 1.0), wh[4])

    # Drum 1 (left, slightly further back: x=8..22, yc=15, ry=6)
    draw_fallen_drum(8, 22, 15, 6, gold_band=False)
    # Drum 2 (center-front, shifted down-right: x=24..40, yc=18, ry=6)
    draw_fallen_drum(24, 40, 18, 6, gold_band=True)
    # Drum 3 (broken gilded Corinthian capital drum on right: x=44..55, yc=15, ry=7)
    draw_fallen_drum(44, 55, 15, 6, gold_band=True)
    # Carved gold acanthus volutes on fallen capital
    c.rect(52, 9, 56, 21, og[3])
    c.rect(53, 10, 55, 19, og[4])
    c.px(53, 10, yl[5])
    c.px(54, 14, yl[5])

    # Lush moss & clover blankets creeping over and between the drums
    draw_moss_cluster(c, 15, 10, 4, 2, pk[5])
    draw_moss_cluster(c, 22, 22, 4, 2, yl[5])
    draw_moss_cluster(c, 33, 13, 5, 2, None)
    draw_moss_cluster(c, 39, 23, 5, 2, pk[5])
    draw_moss_cluster(c, 49, 21, 4, 2, yl[5])
    draw_moss_cluster(c, 10, 21, 3, 2, None)

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 3. si-w02-rui-arc (4x4 = 64x64, Class A)
# Weathered asymmetrical ruined white-marble arch overgrown with flowering vines.
# ---------------------------------------------------------------------------
def make_rui_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    fl = R["foliage"]
    pk = R["pink"]
    ink = R["ink"]

    # Left intact pier plinth & tall fluted marble pillar (x=7..19, y=22..57)
    c.rect(5, 52, 21, 58, cw[1])
    c.rect(6, 51, 20, 56, wh[4])
    c.hline(6, 20, 51, wh[6])
    c.hline(6, 20, 54, og[4])
    # Left shaft with 3/4 left depth face (x=7..9 sunlit, x=10..18 front fluted)
    c.rect(7, 22, 18, 51, wh[4])
    c.rect(7, 22, 9, 51, wh[6])
    for fx in (11, 14, 17):
        c.vline(fx, 24, 50, cw[2])
    # Gilded impost capital at y=20..23
    c.rect(6, 20, 19, 23, og[3])
    c.hline(6, 18, 20, yl[5])
    c.hline(7, 18, 21, og[4])

    # Partial broken arch vault springing from left pier past the keystone (x=8..41, y=6..23)
    # Outer arch radius ~23, inner radius ~13 around center (31, 27)
    acx, acy = 31.0, 27.0
    for y in range(5, 24):
        for x in range(7, 43):
            # Jagged diagonal break on right side of arch around x = 36 + (23 - y)*0.3
            break_x = 37 + ((y * 7) % 4) - (23 - y) // 4
            if x > break_x:
                continue
            r = math.hypot((x - acx), (y - acy) * 1.15)
            if 13.0 <= r <= 21.5:
                if r >= 19.5:
                    col = wh[6] if x < 31 else wh[5]
                elif r <= 14.8:
                    col = st[2]  # 3/4 inner vault intrados depth!
                else:
                    col = wh[4] if x < 33 else cw[2]
                c.px(x, y, col)

    # Golden sunburst keystone still clinging near apex (x=29..33, y=6..12)
    c.rect(29, 6, 33, 12, og[4])
    c.rect(30, 7, 32, 11, yl[4])
    c.px(30, 7, yl[5])

    # Right collapsed half-pier (x=44..56, y=36..58) with jagged 3/4 fractured top!
    c.rect(43, 52, 58, 58, cw[1])
    c.rect(44, 51, 57, 56, wh[4])
    c.hline(44, 57, 54, og[3])
    c.rect(45, 37, 56, 51, wh[4])
    c.rect(45, 37, 47, 51, wh[5])
    for fx in (49, 52, 55):
        c.vline(fx, 39, 50, cw[2])
    # Jagged 3/4 broken top plane on right stump
    c.poly([(45, 37), (49, 34), (54, 35), (56, 38), (51, 39)], wh[5])
    c.poly([(47, 37), (50, 35), (54, 36), (52, 38)], cw[3])

    # Fallen carved voussoir wedge blocks between piers (x=29..42, y=50..58)
    c.poly([(30, 53), (36, 50), (40, 53), (38, 57), (31, 57)], wh[4])
    c.line(30, 53, 36, 50, wh[6])
    c.hline(33, 37, 54, og[4])

    # Flowering vines climbing left pier, draping from broken arch tip, & covering rubble
    draw_moss_cluster(c, 13, 19, 4, 2, pk[5])
    draw_moss_cluster(c, 23, 9, 4, 2, yl[5])
    draw_moss_cluster(c, 37, 13, 3, 2, pk[5])
    # Hanging vine tendrils from broken arch
    for vx, vy_end in ((25, 21), (36, 25), (38, 22)):
        for vy in range(14, vy_end + 1):
            c.px(vx + (vy % 2), vy, fl[3] if vy % 3 else gn[4])
        c.px(vx, vy_end - 2, pk[5])

    # Climbing vine up left pillar
    for vy in range(24, 52, 2):
        vx = 12 + int(round(2.5 * math.sin(vy * 0.35)))
        c.px(vx, vy, fl[3])
        c.px(vx + 1, vy + 1, gn[4])
        if vy in (28, 36, 44):
            c.px(vx - 1, vy, pk[5] if vy != 36 else yl[5])

    draw_moss_cluster(c, 9, 56, 4, 2, pk[5])
    draw_moss_cluster(c, 35, 56, 4, 2, yl[5])
    draw_moss_cluster(c, 50, 36, 3, 2, None)
    draw_moss_cluster(c, 53, 56, 4, 2, pk[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 4. si-w02-rui-stl (2x3 = 32x48, Class A)
# Cracked weathered limestone stele faintly glowing with cyan sky-runes through moss.
# ---------------------------------------------------------------------------
def make_rui_stl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    pk = R["pink"]
    yl = R["yellow"]
    ink = R["ink"]

    # Weathered stepped limestone base (x=4..27, y=36..44)
    c.chamfer_rect(4, 38, 27, 44, 2, st[2])
    c.chamfer_rect(5, 37, 26, 42, 2, cr[3])
    c.hline(6, 24, 37, cr[5])

    # Upright round-topped stele monolith (x=7..24, y=6..38) with 3/4 left thickness (x=7..9)
    c.rect(7, 13, 24, 38, cr[3])
    c.ellipse(15.5, 13.0, 8.5, 7.0, cr[3])
    # Sunlit 3/4 left thickness bevel
    c.rect(7, 13, 9, 37, wh[5])
    c.line(8, 9, 13, 6, wh[6])
    # Front recessed inscription panel (x=11..22, y=12..35)
    c.rect(11, 13, 22, 35, st[4])
    c.ellipse(16.5, 13.0, 5.5, 4.5, st[4])
    c.vline(23, 13, 37, st[2])

    # Chipped upper-right notch & deep diagonal fracture line
    c.rect(22, 8, 25, 12, None)
    c.px(21, 10, cr[5])
    c.line(10, 23, 17, 25, st[1])
    c.line(17, 25, 23, 28, st[1])
    c.line(11, 24, 17, 26, cr[5])

    # Emerald moss draping upper-left crown and bottom base BEFORE rune glow highlights
    draw_moss_cluster(c, 11, 9, 4, 2, pk[5])
    draw_moss_cluster(c, 9, 13, 2, 3, None)
    draw_moss_cluster(c, 22, 37, 4, 2, yl[5])
    draw_moss_cluster(c, 8, 41, 4, 2, None)

    # Faintly glowing cyan sky-runes etched down the stele panel
    # Top winged sun glyph
    c.ellipse(16.5, 13.5, 2.0, 2.0, tl[3])
    c.px(16, 13, tl[5])
    c.hline(13, 14, 13, tl[4])
    c.hline(19, 20, 13, tl[4])
    # Rows of ancient celestial rune characters
    rune_rows = [
        (17, [(13, 15), (17, 18), (20, 21)]),
        (20, [(12, 14), (16, 19), (21, 21)]),
        (28, [(13, 14), (16, 17), (19, 21)]),
        (31, [(12, 15), (18, 20)]),
        (34, [(14, 16), (18, 19)]),
    ]
    for ry, segs in rune_rows:
        for rx0, rx1 in segs:
            c.hline(rx0, rx1, ry, tl[4])
            c.px(rx0, ry + 1, tl[3])
            c.px((rx0 + rx1) // 2, ry, tl[5])

    c.outline_silhouette(ink[1])

    # Subtle floating rune motes AFTER outlining
    c.px(16, 13, wh[6])
    c.px(14, 20, wh[6])
    c.px(19, 28, tl[5])
    return c


# ---------------------------------------------------------------------------
# 5. si-w02-rui-hd1 (2x2 = 32x32, Class B)
# Serene fallen white-marble angel statue head resting peacefully amid flowers.
# ---------------------------------------------------------------------------
def make_rui_hd1() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    fl = R["foliage"]
    pk = R["pink"]
    ink = R["ink"]

    # Lush emerald clover & flower cushion underneath (x=4..28, y=19..28)
    c.ellipse(16.0, 23.5, 12.2, 4.5, fl[2])
    c.ellipse(15.5, 23.0, 10.8, 3.8, gn[3])

    # Fractured marble neck stump resting on right (x=19..26, y=17..23)
    c.poly([(19, 17), (25, 18), (26, 22), (19, 23)], cw[1])
    c.ellipse(25.0, 20.3, 1.6, 2.3, st[3])  # rough stone fracture plane

    # Sculpted marble face resting tilted on left ear/hair (facing 3/4 up-right)
    # Cranium & face contour (x=9..23, y=8..22)
    c.ellipse(16.2, 15.2, 6.8, 6.2, cw[2])
    c.ellipse(16.5, 15.0, 6.0, 5.5, wh[5])
    # Sunlit forehead, cheek & nose bridge highlight
    c.ellipse(16.5, 13.5, 4.2, 3.5, wh[6])
    # Jawline shadow separating chin from broken neck
    c.line(16, 21, 21, 19, cw[0])
    c.line(21, 19, 22, 16, cw[1])

    # Flowing carved marble hair locks cascading over top-left & left side (x=6..16, y=7..22)
    hair_curls = [
        (13, 8, 3.5, 2.2), (10, 10, 3.2, 2.5), (8, 13, 2.8, 2.8),
        (8, 17, 3.0, 2.6), (11, 20, 3.2, 2.2), (16, 8, 2.8, 1.8),
    ]
    for hx, hy, hrx, hry in hair_curls:
        c.ellipse(hx, hy, hrx, hry, cw[2])
        c.ellipse(hx - 0.3, hy - 0.4, max(1.0, hrx - 0.8), max(1.0, hry - 0.6), wh[4])
        c.px(int(hx - 1), int(hy - 1), wh[6])
    # Wave grooves between sculpted hair locks
    c.line(9, 11, 13, 12, cw[1])
    c.line(7, 15, 12, 16, cw[1])
    c.line(9, 19, 13, 19, cw[1])

    # Gilded winged laurel diadem separating hair from brow
    c.line(12, 19, 13, 14, og[4])
    c.line(13, 14, 17, 9, og[4])
    c.line(14, 14, 18, 9, yl[5])
    # Small golden wing finial on temple
    c.hline(10, 13, 13, yl[5])
    c.hline(11, 13, 14, og[4])

    # Distinct serene classical facial features (3/4 tilted head)
    # Left & right closed eyes with dark stone eyelash crease
    c.hline(15, 17, 13, st[2])
    c.px(16, 12, cw[3])  # brow ridge
    c.hline(18, 20, 15, st[2])
    # Classical sculpted nose bridge & nostril shadow
    c.line(18, 13, 18, 16, wh[6])
    c.px(17, 16, wh[6])
    c.px(18, 17, st[3])
    # Serene carved lips & chin highlight
    c.hline(17, 19, 18, cw[1])
    c.px(18, 19, wh[5])
    c.px(19, 19, wh[6])

    # Wildflowers & moss cradling the fallen head
    draw_moss_cluster(c, 8, 23, 3, 2, pk[5])
    draw_moss_cluster(c, 16, 25, 4, 2, yl[5])
    draw_moss_cluster(c, 24, 24, 3, 2, pk[5])
    c.px(6, 21, wh[6])
    c.px(21, 25, pk[4])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 6. si-w02-rui-wal (4x2 = 64x32, Class B)
# Crumbling section of white-marble ruin wall threaded with creeping green vines.
# ---------------------------------------------------------------------------
def make_rui_wal() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    fl = R["foliage"]
    pk = R["pink"]
    ink = R["ink"]

    # Crumbling skyline profile across x=4..59 (breach around x=30..43)
    def wall_top(x: int) -> int:
        if x < 24:
            return 7
        if x < 29:
            return 9 + (x - 24)
        if x < 38:
            return 17 + ((x * 3) % 2)
        if x < 44:
            return 15 - (x - 38)
        return 8

    # Build 3/4 top wall thickness (4px deep: yt .. yt+3) + front ashlar face (yt+4 .. 26)
    for x in range(4, 60):
        yt = wall_top(x)
        # Top thickness plane
        c.vline(x, yt, yt + 3, wh[5] if x < 29 or x >= 44 else cw[3])
        c.px(x, yt, wh[6])
        # Front ashlar marble face
        c.vline(x, yt + 4, 26, wh[4] if (x // 10) % 2 == 0 else cr_col(x, wh, cw))
        c.px(x, 26, cw[1])
        # Intact gold frieze strip along unbroken upper sections
        if yt <= 8:
            c.px(x, yt + 5, og[4])
            if x % 4 == 0:
                c.px(x, yt + 5, yl[5])

    # Horizontal & vertical ashlar masonry mortar lines
    for hy in (16, 21):
        for x in range(4, 60):
            if hy > wall_top(x) + 4:
                c.px(x, hy, cw[2])
    for jx in (14, 24, 34, 46, 54):
        yt = wall_top(jx)
        if yt + 5 < 25:
            c.vline(jx, yt + 5, 20, cw[2])
        if jx + 5 < 59:
            c.vline(jx + 5, 21, 25, cw[2])

    # Left end 3/4 sunlit thickness face (x=4..6)
    c.rect(4, 7, 6, 25, wh[6])
    c.vline(6, 11, 25, cw[2])

    # Tumbled fallen marble blocks in front of the breach (x=29..43, y=23..28)
    c.rect(28, 24, 34, 28, wh[4])
    c.hline(28, 34, 24, wh[6])
    c.rect(36, 25, 42, 28, cw[3])
    c.hline(36, 41, 25, wh[5])

    # Creeping green vines threading over wall top, through the breach, and along base
    draw_moss_cluster(c, 17, 9, 4, 2, pk[5])
    draw_moss_cluster(c, 28, 16, 4, 2, yl[5])
    draw_moss_cluster(c, 41, 16, 3, 2, None)
    draw_moss_cluster(c, 51, 9, 4, 2, pk[5])
    # Hanging vine strands
    for vx, vy0, vy1 in ((16, 10, 22), (19, 11, 19), (29, 17, 25), (50, 10, 23), (53, 10, 18)):
        for vy in range(vy0, vy1 + 1):
            c.px(vx + (vy % 2), vy, fl[3] if vy % 2 == 0 else gn[4])
    draw_moss_cluster(c, 10, 26, 4, 2, None)
    draw_moss_cluster(c, 46, 26, 4, 2, yl[5])

    c.outline_silhouette(ink[1])
    return c


def cr_col(x: int, wh: list[RGBA], cw: list[RGBA]) -> RGBA:
    return wh[3] if x < 45 else cw[2]


# ---------------------------------------------------------------------------
# 7. si-w02-rui-alt (3x2 = 48x32, Class B)
# Cracked mossy temple altar with a dim fractured cyan crystal resting in its bowl.
# ---------------------------------------------------------------------------
def make_rui_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    pk = R["pink"]
    ink = R["ink"]

    # Stepped sanctuary plinth base (x=5..42, y=21..27)
    c.chamfer_rect(5, 22, 42, 27, 2, cw[1])
    c.chamfer_rect(6, 21, 41, 26, 2, wh[4])

    # Altar stone block body (x=8..39, y=10..24) with chipped right corner
    c.rect(8, 13, 39, 24, wh[4])
    c.rect(8, 13, 11, 24, wh[5])
    c.rect(35, 13, 39, 24, cw[2])
    # Top 3/4 altar mensa slab (x=7..38, y=9..14, right corner broken off!)
    c.poly([(7, 14), (10, 9), (35, 9), (39, 12), (37, 14)], wh[5])
    c.hline(10, 34, 9, wh[6])
    # Gilded sunburst relief panel on front face (split by deep crack!)
    c.rect(14, 16, 33, 22, cw[2])
    c.rect(15, 17, 32, 21, wh[3])
    c.hline(15, 22, 19, og[4])
    c.hline(26, 32, 19, og[3])
    c.ellipse(23.5, 19.0, 2.5, 2.0, og[4])

    # Deep zig-zag fracture splitting altar top and front face at x=23..25
    crack_pts = [(23, 9), (24, 11), (24, 13), (25, 15), (24, 17), (25, 19), (24, 21), (25, 24), (25, 26)]
    for cx_p, cy_p in crack_pts:
        c.px(cx_p, cy_p, st[1])
        c.px(cx_p + 1, cy_p, cw[0])

    # Sunken offering basin on top slab cradling a dim fractured cyan crystal
    c.ellipse(20.5, 11.8, 7.5, 2.2, cw[2])
    c.ellipse(20.5, 12.0, 6.2, 1.6, st[2])
    # Tilted fractured cyan crystal shard resting in bowl (x=17..24, y=6..12)
    c.poly([(17, 11), (20, 6), (23, 8), (22, 12)], gl[4])
    c.poly([(18, 11), (20, 6), (21, 11)], tl[4])
    c.line(19, 10, 20, 6, tl[5])
    c.px(20, 6, wh[6])
    # Smaller broken crystal fragment beside it
    c.poly([(24, 12), (26, 9), (27, 12)], tl[3])
    c.px(26, 10, tl[5])

    # Emerald moss draping cracked altar corners
    draw_moss_cluster(c, 11, 13, 3, 2, pk[5])
    draw_moss_cluster(c, 35, 13, 3, 2, None)
    draw_moss_cluster(c, 9, 25, 4, 2, yl[5])
    draw_moss_cluster(c, 38, 25, 4, 2, None)

    c.outline_silhouette(ink[1])
    c.px(20, 5, tl[5])
    return c


# ---------------------------------------------------------------------------
# 8. si-w02-rui-wng (3x2 = 48x32, Class B)
# Shattered sculpted white-marble feathered wing lying dramatically on grass.
# ---------------------------------------------------------------------------
def make_rui_wng() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    fl = R["foliage"]
    pk = R["pink"]
    ink = R["ink"]

    # Emerald grass & moss cushion on the ground (x=5..43, y=15..27)
    c.ellipse(24.0, 21.0, 18.5, 5.8, fl[2])
    c.ellipse(22.5, 20.5, 16.0, 4.6, gn[3])

    # Fractured marble wing shoulder joint on left (x=6..15, y=11..22)
    c.poly([(6, 16), (9, 11), (16, 9), (16, 18), (11, 22)], wh[4])
    c.poly([(6, 16), (9, 12), (11, 16), (9, 20)], st[3])  # rough stone break face
    # Gilded shoulder filigree band along wing arch
    c.line(11, 12, 24, 8, og[4])
    c.line(12, 13, 24, 9, yl[5])

    # Sweeping upper wing ridge (x=12..38, y=7..13)
    c.poly([(11, 11), (23, 7), (35, 8), (38, 11), (24, 12), (13, 14)], wh[6])

    # Layered sculpted marble primary & secondary feathers fanning out to right/bottom-right!
    feathers = [
        [(18, 10), (39, 9), (41, 11), (20, 13)],
        [(16, 12), (37, 12), (39, 14), (18, 15)],
        [(15, 14), (34, 15), (36, 17), (16, 17)],
        [(13, 16), (30, 18), (31, 20), (14, 19)],
        [(12, 18), (25, 21), (26, 23), (12, 21)],
    ]
    for idx, fpts in enumerate(feathers):
        c.poly(fpts, wh[5] if idx % 2 == 0 else wh[4])
        # Sunlit top edge & cool marble shadow groove between plumes
        c.line(int(fpts[0][0]), int(fpts[0][1]), int(fpts[1][0]), int(fpts[1][1]), wh[6])
        c.line(int(fpts[3][0]), int(fpts[3][1]), int(fpts[2][0]), int(fpts[2][1]), cw[2])

    # Detached shattered marble feather tip lying nearby at bottom-right (x=34..42, y=21..25)
    c.poly([(34, 22), (41, 21), (42, 23), (35, 24)], wh[5])
    c.hline(35, 40, 21, wh[6])

    # Moss tufts & wildflowers nestling around the fallen wing
    draw_moss_cluster(c, 8, 22, 3, 2, pk[5])
    draw_moss_cluster(c, 20, 24, 4, 2, yl[5])
    draw_moss_cluster(c, 31, 23, 3, 2, pk[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 9. si-w02-rui-rub (3x2 = 48x32, Class B)
# Picturesque heap of tumbled carved white-marble blocks, gold shards, and moss.
# ---------------------------------------------------------------------------
def make_rui_rub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    pk = R["pink"]
    ink = R["ink"]

    # Ground moss & stone scatter base
    c.ellipse(24.0, 22.0, 18.0, 5.2, R["foliage"][2])

    # Piece 1 (back-left): tilted carved white-marble cornice block with dentils (x=7..22, y=9..21)
    c.poly([(7, 13), (16, 8), (23, 11), (15, 16)], wh[6])
    c.poly([(7, 13), (15, 16), (15, 22), (7, 19)], wh[4])
    c.poly([(15, 16), (23, 11), (23, 18), (15, 22)], cw[2])
    for dx in (9, 12, 17, 20):
        c.px(dx, 16, cw[1])
    c.line(8, 15, 14, 17, og[4])

    # Piece 2 (back-right): half-buried fluted column drum wedge (x=25..39, y=10..21)
    c.ellipse(32.0, 15.0, 6.5, 4.8, cw[2])
    c.ellipse(31.5, 14.2, 5.8, 4.0, wh[5])
    c.hline(28, 36, 12, wh[6])
    c.hline(28, 36, 15, cw[2])
    c.rect(31, 13, 32, 14, st[1])

    # Piece 3 (center-front): broken bas-relief tablet with golden sunburst fragment (x=15..31, y=15..26)
    c.poly([(15, 18), (27, 15), (31, 18), (19, 21)], wh[5])
    c.poly([(15, 18), (19, 21), (19, 26), (15, 23)], wh[4])
    c.poly([(19, 21), (31, 18), (31, 24), (19, 26)], cw[3])
    # Golden half-sunburst relief on front tablet face
    c.ellipse(25.0, 21.5, 2.5, 2.0, og[4])
    c.px(25, 21, yl[5])
    c.px(22, 21, og[4])
    c.px(28, 20, og[4])

    # Smaller marble chunks & gleaming gold leaf shards scattered in foreground
    c.rect(9, 21, 13, 24, wh[5])
    c.px(9, 21, wh[6])
    c.rect(34, 21, 39, 25, wh[4])
    c.hline(34, 38, 21, wh[6])
    # Gold shards
    for gx, gy in ((14, 25), (32, 25), (40, 23)):
        c.px(gx, gy, og[4])
        c.px(gx + 1, gy, yl[5])

    # Picturesque moss clusters & tiny blossoms
    draw_moss_cluster(c, 22, 14, 3, 2, pk[5])
    draw_moss_cluster(c, 12, 25, 3, 2, None)
    draw_moss_cluster(c, 29, 26, 3, 2, yl[5])
    draw_moss_cluster(c, 38, 19, 3, 2, None)

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 10. si-w02-rui-gtw (4x4 = 64x64, Class A)
# Broken ancient portal arch with detached white stone blocks hovering gently mid-air.
# ---------------------------------------------------------------------------
def make_rui_gtw() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    ink = R["ink"]

    cx = 31.5
    # Circular stepped white-marble portal dais (cy=51, rx=25, ry=7.8)
    c.ellipse(cx, 53.0, 25.5, 7.5, cw[1])
    c.ellipse(cx, 51.5, 24.5, 7.0, wh[4])
    c.ellipse_ring(cx, 51.5, 24.2, 6.8, wh[6], 96)
    c.ellipse(cx, 51.5, 19.0, 5.2, st[3])
    # Glowing cyan rune ring etched into portal floor
    c.ellipse_ring(cx, 51.5, 15.5, 4.2, tl[4], 72)
    c.ellipse(cx, 51.5, 9.0, 2.4, tl[2])

    # Lower broken left & right curved portal ring pillars (center=(31.5, 30), r_in=15, r_out=22)
    acx, acy = 31.5, 30.0
    for y in range(25, 51):
        for x in range(7, 56):
            # Left pillar stops at y=25, right pillar broken lower at y=29
            if x > 31 and y < 29:
                continue
            r = math.hypot(x - acx, (y - acy) * 1.05)
            if 15.0 <= r <= 22.0:
                if r >= 20.0:
                    col = wh[6] if x < 31 else cw[2]
                elif r <= 16.5:
                    col = st[2]
                else:
                    col = wh[4] if x < 31 else wh[3]
                c.px(x, y, col)
                # Glowing cyan levitation vein running inside ring center
                if 18.0 <= r <= 18.9 and (y % 3 != 0):
                    c.px(x, y, tl[4] if x > 31 else tl[5])

    # Jagged 3/4 fractured top caps on both broken portal arms
    c.poly([(9, 26), (13, 24), (17, 26), (15, 28)], wh[5])
    c.px(13, 25, tl[5])
    c.poly([(46, 30), (50, 28), (54, 30), (51, 32)], wh[5])
    c.px(50, 29, tl[5])

    # Moss on lower portal dais & right broken arm
    draw_moss_cluster(c, 12, 51, 4, 2, pk[5])
    draw_moss_cluster(c, 49, 52, 5, 2, yl[5])
    draw_moss_cluster(c, 50, 32, 3, 2, None)

    # THREE detached carved white-marble & gold arch blocks HOVERING mid-air above the gap!
    # Hover Block 1 (upper-left voussoir, x=15..23, y=12..20)
    c.poly([(15, 15), (20, 11), (24, 14), (20, 18)], wh[6])
    c.poly([(15, 15), (20, 18), (19, 21), (15, 18)], wh[4])
    c.poly([(20, 18), (24, 14), (23, 18), (19, 21)], cw[2])
    c.line(17, 16, 21, 14, tl[5])

    # Hover Block 2 (apex golden sunburst keystone levitating highest! x=27..36, y=5..15)
    c.poly([(27, 8), (32, 5), (36, 8), (32, 11)], wh[6])
    c.poly([(27, 8), (32, 11), (31, 16), (28, 13)], wh[4])
    c.poly([(32, 11), (36, 8), (35, 13), (31, 16)], cw[2])
    c.rect(30, 9, 33, 13, og[4])
    c.px(31, 10, yl[5])
    c.px(31, 14, tl[5])

    # Hover Block 3 (upper-right voussoir, x=40..48, y=15..24)
    c.poly([(40, 18), (44, 15), (49, 18), (45, 21)], wh[6])
    c.poly([(40, 18), (45, 21), (44, 24), (40, 21)], wh[4])
    c.poly([(45, 21), (49, 18), (48, 22), (44, 24)], cw[2])
    c.line(42, 19, 46, 18, tl[4])

    c.outline_silhouette(ink[1])

    # Glowing cyan aether levitation tether motes & sparkles AFTER outlining!
    motes = [
        (14, 22, tl[5]), (16, 21, wh[6]), (25, 12, tl[5]), (26, 11, wh[6]),
        (38, 12, tl[5]), (39, 14, wh[6]), (47, 26, tl[5]), (48, 25, wh[6]),
        (31, 18, tl[4]), (32, 22, tl[5]), (23, 25, tl[4]), (39, 25, tl[4]),
        (31, 51, wh[6]), (22, 50, tl[5]), (41, 50, tl[5]),
    ]
    for mx, my, mcol in motes:
        c.px(mx, my, mcol)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-rui-col", 2, 3, "Class A", make_rui_col),
    ("si-w02-rui-fln", 4, 2, "Class B", make_rui_fln),
    ("si-w02-rui-arc", 4, 4, "Class A", make_rui_arc),
    ("si-w02-rui-stl", 2, 3, "Class A", make_rui_stl),
    ("si-w02-rui-hd1", 2, 2, "Class B", make_rui_hd1),
    ("si-w02-rui-wal", 4, 2, "Class B", make_rui_wal),
    ("si-w02-rui-alt", 3, 2, "Class B", make_rui_alt),
    ("si-w02-rui-wng", 3, 2, "Class B", make_rui_wng),
    ("si-w02-rui-rub", 3, 2, "Class B", make_rui_rub),
    ("si-w02-rui-gtw", 4, 4, "Class A", make_rui_gtw),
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
    cell_w, cell_h = 340, 396
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI02 Celeste Sanctuary & Ruins - Batch si02_b07 Weathered Mossy Ruins & Hovering Stones (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 52, 255),
            outline=(64, 86, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 284
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 86, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 88, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 88, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 64, 255), outline=(102, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 214, 255))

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

    verify_against_catalog("si02_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
