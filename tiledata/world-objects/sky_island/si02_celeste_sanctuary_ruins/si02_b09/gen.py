#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b09.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b09
Title: 바람 종탑·하프 석비·에테르 오르간·공명 크리스탈 (10)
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
# 1. si-w02-mus-bel (3x5 = 48x80, Class A)
# Slender arched white-marble belfry suspending a gleaming golden celestial bell.
# ---------------------------------------------------------------------------
def make_mus_bel() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    # Two-tier white-marble sanctuary belfry base (x=5..42, y=63..76)
    c.chamfer_rect(4, 69, 43, 76, 3, cw[1])
    c.chamfer_rect(5, 68, 42, 74, 3, wh[5])
    c.hline(8, 39, 68, wh[6])
    c.hline(7, 40, 74, og[4])

    c.chamfer_rect(7, 62, 40, 69, 2, cw[2])
    c.chamfer_rect(8, 61, 39, 67, 2, wh[4])
    c.hline(10, 37, 61, wh[6])
    # Central azure & gold acoustic medallion in base plinth
    c.rect(19, 64, 28, 68, bl[2])
    c.rect(20, 65, 27, 67, bl[3])
    c.hline(21, 26, 66, yl[5])

    # Pair of tall slender fluted white-marble piers (left x=8..14, right x=33..39, y=25..62)
    for px0, is_left in ((8, True), (33, False)):
        c.rect(px0, 25, px0 + 6, 62, wh[4] if is_left else cw[3])
        c.rect(px0, 25, px0 + 1, 62, wh[6] if is_left else wh[5])
        c.vline(px0 + 3, 27, 60, cw[2])
        c.vline(px0 + 5, 27, 60, cw[1])
        # Mid-shaft gilded ring band & Corinthian capital
        c.hline(px0 - 1, px0 + 7, 44, og[4])
        c.px(px0, 44, yl[5])
        c.rect(px0 - 1, 59, px0 + 7, 61, og[4])
        c.hline(px0, px0 + 6, 59, yl[5])
        c.rect(px0 - 1, 23, px0 + 7, 26, og[4])
        c.hline(px0, px0 + 6, 23, yl[5])

    # Soaring arched white-marble & royal-azure belfry gable dome (y=7..24)
    # Azure domed roof behind marble arch cornice
    c.ellipse(23.5, 19.0, 15.5, 11.5, bl[2])
    c.ellipse(23.0, 18.5, 13.5, 9.8, bl[3])
    c.ellipse(21.5, 16.5, 9.0, 6.5, bl[4])
    # Sculpted marble arch ring & 3/4 inner vault depth
    acx, acy = 23.5, 25.0
    for y in range(10, 26):
        for x in range(7, 41):
            dx = (x - acx) / 16.5
            dy = (y - acy) / 13.5
            r = math.hypot(dx, dy)
            if 0.60 <= r <= 0.96:
                if r >= 0.85:
                    col = wh[6] if x < 24 else wh[4]
                elif r <= 0.70:
                    col = st[2]
                else:
                    col = wh[5] if x < 26 else cw[2]
                c.px(x, y, col)
            elif r < 0.60 and y >= 15:
                c.px(x, y, None)  # open sky archway for the hanging bell!

    # Gilded keystone & spire finial at apex (cx=23.5, y=2..12)
    c.rect(22, 9, 25, 14, og[4])
    c.px(23, 10, yl[5])
    c.vline(23, 3, 8, yl[5])
    c.vline(24, 4, 8, og[4])
    c.hline(21, 26, 6, yl[4])
    c.px(23, 2, tl[5])

    # Gleaming golden celestial bell suspended inside open belfry (x=16..31, y=21..43)
    # Yoke & mounting beam
    c.hline(15, 32, 22, og[3])
    c.rect(21, 20, 26, 24, og[4])
    c.hline(22, 25, 21, yl[5])
    # Upper bell shoulder & body flaring out toward lip at y=39..41
    for y in range(25, 41):
        t = (y - 25) / 15.0
        half_w = int(round(3.5 + 3.0 * t + (2.2 if t > 0.78 else 0.0)))
        x0 = int(round(23.5 - half_w))
        x1 = int(round(23.5 + half_w))
        for x in range(x0, x1 + 1):
            nx = (x - 23.5) / max(half_w, 1)
            if nx < -0.45:
                col = og[4]
            elif nx < 0.0:
                col = yl[5]
            elif nx < 0.45:
                col = og[4]
            else:
                col = og[2]
            c.px(x, y, col)
    # Luminous cyan rune band & golden lip trim around bell skirt
    c.hline(17, 30, 35, tl[4])
    c.hline(19, 25, 35, tl[5])
    c.hline(15, 32, 40, yl[5])
    c.hline(16, 31, 41, og[2])
    # Golden clapper sphere hanging beneath bell mouth
    c.rect(22, 42, 25, 44, og[4])
    c.rect(23, 42, 24, 43, yl[5])

    c.outline_silhouette(ink[1])

    # Ethereal cyan wind-chime resonance arcs flanking bell AFTER outlining!
    for dy, dx in ((-2, 10), (0, 11), (2, 10)):
        c.px(23 - dx, 36 + dy, tl[5])
        c.px(24 + dx, 36 + dy, tl[5])
    c.px(23, 1, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. si-w02-mus-hrp (3x4 = 48x64, Class A)
# Tall curving golden-and-marble wind harp strung with shimmering luminous cyan strings.
# ---------------------------------------------------------------------------
def make_mus_hrp() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Sculpted octagonal white-marble soundbox pedestal (x=7..40, y=46..59)
    c.chamfer_rect(6, 53, 41, 59, 3, cw[1])
    c.chamfer_rect(7, 52, 40, 57, 3, wh[5])
    c.hline(10, 37, 52, wh[6])
    c.rect(9, 46, 38, 53, wh[4])
    c.hline(9, 38, 46, wh[6])
    c.hline(9, 38, 52, og[4])
    # Two golden acoustic rosette ports on pedestal front
    for rx_p in (16, 31):
        c.ellipse(rx_p, 49.5, 2.2, 2.0, bl[2])
        c.ellipse_ring(rx_p, 49.5, 2.2, 2.0, og[4], 24)
        c.px(rx_p, 49, tl[5])

    # Tall fluted marble-and-gold forepillar on left (x=9..14, y=10..46)
    c.rect(9, 10, 14, 46, wh[4])
    c.vline(9, 10, 46, wh[6])
    c.vline(10, 10, 46, wh[5])
    c.vline(12, 12, 45, og[4])
    c.vline(14, 12, 45, cw[2])
    # Sculpted golden seraph wing crest crowning forepillar (x=6..17, y=4..12)
    c.poly([(7, 9), (10, 4), (16, 6), (14, 12), (9, 12)], og[4])
    c.line(8, 8, 11, 4, yl[5])
    c.line(10, 9, 15, 6, yl[5])
    c.px(11, 7, tl[5])

    # Sweeping S-curved gilded harmonic neck across top (x=14..38, y=7..19)
    neck_ys: dict[int, int] = {}
    for x in range(14, 39):
        t = (x - 14) / 24.0
        ny = int(round(9.0 + 4.5 * math.sin(t * math.pi * 1.15) + 4.5 * t))
        neck_ys[x] = ny
        c.vline(x, ny, ny + 3, og[4])
        c.px(x, ny, yl[5])
        c.px(x, ny + 3, og[2])

    # Inclined white-marble & gold soundboard sweeping down right side (x=28..39, y=17..46)
    board_xs: dict[int, int] = {}
    for y in range(17, 47):
        t = (y - 17) / 29.0
        bx = int(round(37.0 - 9.0 * t))
        board_xs[y] = bx
        c.hline(bx, bx + 4, y, wh[5] if t < 0.6 else wh[4])
        c.px(bx, y, og[4])
        c.px(bx + 1, y, yl[5])
        c.px(bx + 4, y, cw[2])

    # Outline solid marble-and-gold harp frame FIRST so interior remains airy!
    c.outline_silhouette(ink[1])

    # Now string 7 shimmering luminous cyan aether strings cleanly across the open harp interior!
    for sx in range(16, 33, 3):
        y_top = neck_ys.get(sx, 12) + 4
        # Find where vertical string meets sloped soundboard or bottom deck (y=45)
        y_bot = 45
        for ty in range(y_top, 46):
            if ty in board_xs and sx >= board_xs[ty] - 1:
                y_bot = ty - 1
                break
        if y_bot > y_top + 1:
            for y in range(y_top, y_bot + 1):
                col = tl[5] if (y + sx) % 3 == 0 else (gl[6] if (y + sx) % 5 == 0 else tl[4])
                c.px(sx, y, col)
            # Tuning pin glint at top & bridge glint at bottom
            c.px(sx, y_top - 1, yl[5])
            c.px(sx, (y_top + y_bot) // 2, wh[6])

    # Floating wind-note sparkles around strings
    c.px(21, 26, wh[6])
    c.px(26, 22, tl[5])
    c.px(19, 34, tl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w02-mus-org (4x4 = 64x64, Class A)
# Grand sanctuary pipe organ with gleaming brass and translucent cyan crystal pipes.
# ---------------------------------------------------------------------------
def make_mus_org() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Grand white-marble & cedar sanctuary organ case (x=5..58, y=34..58)
    c.chamfer_rect(4, 53, 59, 59, 2, cw[1])
    c.rect(5, 34, 58, 57, wh[4])
    c.rect(5, 34, 8, 57, wh[6])
    c.rect(55, 34, 58, 57, cw[2])
    # Gilded cornice belt separating lower console case from upper pipe facade (y=33..35)
    c.hline(4, 59, 33, wh[6])
    c.hline(4, 59, 34, og[4])
    c.hline(4, 59, 35, og[3])

    # Side recessed royal-azure & cedar acoustic panels (left x=8..17, right x=46..55)
    for px0 in (8, 46):
        c.rect(px0, 38, px0 + 8, 53, cd[2])
        c.rect(px0 + 1, 39, px0 + 7, 52, bl[2])
        c.frame(px0 + 1, 39, px0 + 7, 52, og[4])
        c.vline(px0 + 4, 41, 50, yl[4])

    # Projecting 3/4 dual-manual organ keyboard console in center (x=18..45, y=38..58)
    c.rect(18, 38, 45, 57, cd[1])
    c.rect(19, 38, 44, 42, cd[3])  # music rack & stop jambs
    # Glowing cyan illuminated sheet music on organ music desk (x=27..36, y=37..41)
    c.rect(27, 37, 36, 41, wh[6])
    c.hline(28, 35, 38, tl[4])
    c.hline(28, 34, 40, og[4])
    # Golden draw-stops flanking music desk
    for sx in (21, 24, 39, 42):
        c.px(sx, 39, yl[5])
        c.px(sx, 41, tl[5])

    # Two 3/4 ivory & dark-key manuals (y=43..47)
    for ky in (43, 46):
        c.hline(21, 42, ky, wh[6])
        c.hline(21, 42, ky + 1, wh[5])
        for bx in range(22, 42, 2):
            if bx % 6 != 0:
                c.px(bx, ky, ink[1])

    # Brass pedalboard underneath console (x=22..41, y=53..57)
    c.rect(21, 49, 42, 56, cd[0])
    for px_p in range(23, 41, 2):
        c.vline(px_p, 52, 56, og[4] if (px_p // 2) % 2 == 0 else yl[4])

    # Upper pipe facade!
    # Backing marble-and-gold arch frame behind pipes (x=7..56, y=16..33)
    c.rect(7, 18, 56, 33, bl[1])
    c.hline(6, 57, 18, og[4])

    # Outer left & right towers of gleaming golden-brass bass pipes (x=7..18 and x=45..56)
    brass_pipes_left = [(7, 12, 3), (11, 9, 3), (15, 13, 3)]
    brass_pipes_right = [(46, 13, 3), (50, 9, 3), (54, 12, 3)]
    for px0, py_top, pw in brass_pipes_left + brass_pipes_right:
        c.rect(px0, py_top, px0 + pw - 1, 32, og[3])
        c.vline(px0, py_top, 32, yl[5])
        c.vline(px0 + 1, py_top, 32, og[4])
        # Conical pipe mouth near bottom (y=28..30)
        c.hline(px0, px0 + pw - 1, 29, ink[1])
        c.hline(px0, px0 + pw - 1, 28, yl[5])
        # Pointed pipe cap
        c.px(px0 + 1, py_top - 1, yl[5])

    # Soaring central cathedral peak of translucent CYAN CRYSTAL pipes (x=19..44, y=4..32)!
    crystal_pipes = [
        (19, 16, 3),
        (23, 12, 3),
        (27, 8, 3),
        (31, 4, 3),   # tallest central crystal principal pipe!
        (35, 8, 3),
        (39, 12, 3),
        (42, 16, 3),
    ]
    for px0, py_top, pw in crystal_pipes:
        c.rect(px0, py_top, px0 + pw - 1, 32, gl[4])
        c.vline(px0, py_top, 32, wh[6])
        c.vline(px0 + 1, py_top, 32, tl[5])
        c.vline(px0 + pw - 1, py_top, 32, tl[3])
        # Crystal pipe lip & golden collar
        c.hline(px0, px0 + pw - 1, 29, gl[2])
        c.hline(px0, px0 + pw - 1, 28, yl[5])
        c.px(px0 + 1, py_top - 1, wh[6])
        c.px(px0 + 1, py_top - 2, tl[5])

    # Ornate gilded winged pipe-band across entire facade at y=22..23
    c.hline(6, 57, 22, yl[5])
    c.hline(6, 57, 23, og[4])
    c.rect(30, 21, 34, 24, og[4])
    c.px(32, 22, tl[5])

    c.outline_silhouette(ink[1])

    # Luminous harmonic crystal sparkles above central pipes AFTER outlining
    for sx, sy, col in ((28, 4, tl[5]), (36, 4, tl[5]), (32, 1, wh[6]), (23, 8, wh[6]), (40, 8, tl[5])):
        c.px(sx, sy, col)
    return c


# ---------------------------------------------------------------------------
# 4. si-w02-mus-chm (3x3 = 48x48, Class A)
# Graceful gilded arch hanging graduated crystal tubes that chime in cloud breezes.
# ---------------------------------------------------------------------------
def make_mus_chm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Twin carved white-marble & gold garden pedestals (left x=5..13, right x=34..42, y=36..44)
    for px0 in (5, 34):
        c.chamfer_rect(px0, 38, px0 + 8, 44, 1, cw[1])
        c.chamfer_rect(px0 + 1, 37, px0 + 7, 42, 1, wh[5])
        c.hline(px0 + 1, px0 + 7, 37, wh[6])
        c.hline(px0 + 1, px0 + 7, 40, og[4])

    # Slender gilded arch columns (x=8..10 and x=37..39, y=16..37)
    for cx0, is_left in ((8, True), (37, False)):
        c.rect(cx0, 16, cx0 + 2, 37, og[3])
        c.vline(cx0, 16, 37, yl[5] if is_left else og[4])
        c.vline(cx0 + 1, 16, 37, og[4])
        c.hline(cx0 - 1, cx0 + 3, 26, wh[5])
        c.hline(cx0 - 1, cx0 + 3, 16, yl[5])

    # Sweeping gilded filigree arch spanning x=8..39, y=5..17
    acx, acy = 23.5, 17.0
    for i in range(90):
        ang = math.pi * i / 89.0
        for dr, col in ((0.0, og[3]), (1.0, og[4]), (2.0, yl[5])):
            rx_a = 14.5 + dr * 0.6
            ry_a = 10.0 + dr * 0.6
            ax = int(round(acx - rx_a * math.cos(ang)))
            ay = int(round(acy - ry_a * math.sin(ang)))
            c.px(ax, ay, col)

    # Golden winged star finial at arch crown (cx=23.5, y=3..7)
    c.hline(19, 28, 5, yl[5])
    c.rect(22, 4, 25, 7, og[4])
    c.px(23, 3, wh[6])
    c.px(23, 5, tl[5])

    # Five graduated faceted cyan crystal chime tubes inside arch
    chimes = [
        (14, 14, 27),
        (18, 11, 31),
        (23, 10, 35),
        (28, 11, 31),
        (32, 14, 27),
    ]
    for tx, y_hang, y_bot in chimes:
        # Crystal chime tube (2px wide)
        c.vline(tx, y_hang + 3, y_bot, wh[6])
        c.vline(tx + 1, y_hang + 3, y_bot, tl[4])
        c.px(tx + 1, (y_hang + y_bot) // 2, tl[5])
        c.hline(tx, tx + 1, y_hang + 3, og[4])

    c.outline_silhouette(ink[1])

    # Delicate golden suspension threads & wind-catcher teardrops AFTER outlining so arch stays airy!
    for tx, y_hang, y_bot in chimes:
        c.vline(tx, y_hang, y_hang + 2, yl[4])
        c.vline(tx, y_bot + 2, y_bot + 3, yl[5])
        c.px(tx + 1, y_bot + 3, tl[5])

    # Breeze chime sparkles
    c.px(16, 22, tl[5])
    c.px(31, 20, wh[6])
    c.px(21, 37, tl[5])
    return c


# ---------------------------------------------------------------------------
# 5. si-w02-mus-gng (3x3 = 48x48, Class A)
# Carved marble frame suspending a broad radiant golden ceremonial sky-gong.
# ---------------------------------------------------------------------------
def make_mus_gng() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    # Stepped marble stand feet & low connecting threshold bar (y=38..44)
    c.rect(10, 40, 37, 43, cw[2])
    c.hline(10, 37, 40, wh[5])
    for fx0 in (5, 33):
        c.chamfer_rect(fx0, 39, fx0 + 9, 44, 1, cw[1])
        c.chamfer_rect(fx0 + 1, 38, fx0 + 8, 43, 1, wh[5])
        c.hline(fx0 + 1, fx0 + 8, 38, wh[6])
        c.hline(fx0 + 1, fx0 + 8, 41, og[4])

    # Two carved white-marble & gold frame uprights (x=8..12, x=35..39, y=10..39)
    for ux, is_left in ((8, True), (35, False)):
        c.rect(ux, 10, ux + 4, 39, wh[4] if is_left else cw[3])
        c.vline(ux, 10, 39, wh[6] if is_left else wh[5])
        c.vline(ux + 2, 12, 37, cw[2])
        c.hline(ux, ux + 4, 24, og[4])

    # Ornate classical winged white-marble & gold lintel beam (x=3..44, y=5..12)
    c.rect(5, 8, 42, 12, wh[5])
    c.hline(5, 42, 8, wh[6])
    c.hline(5, 42, 10, og[4])
    c.hline(5, 42, 12, cw[2])
    # Upturned winged cornice tips & central golden crest
    c.poly([(3, 6), (8, 8), (6, 11)], yl[5])
    c.poly([(44, 6), (39, 8), (41, 11)], og[4])
    c.rect(20, 5, 27, 9, og[4])
    c.rect(21, 6, 26, 8, yl[5])
    c.px(23, 6, tl[5])
    c.px(24, 6, wh[6])

    # Broad radiant golden ceremonial sky-gong suspended in center (cx=23.5, cy=25.5, r=10.2)
    # Two diagonal golden suspension cords from lintel
    c.line(16, 12, 18, 17, yl[5])
    c.line(31, 12, 29, 17, og[4])

    cx, cy = 23.5, 25.5
    c.ellipse(cx, cy, 10.2, 10.2, og[2])
    c.ellipse(cx, cy, 9.4, 9.4, og[4])
    c.ellipse(cx - 0.8, cy - 0.8, 7.6, 7.6, yl[4])
    c.ellipse_ring(cx, cy, 7.8, 7.8, og[3], 64)
    #Sunlit specular diagonal sheen across upper-left of gong
    c.line(17, 21, 22, 17, yl[5])
    c.line(18, 23, 24, 18, yl[5])
    # Raised central golden sun-boss & sunburst rays
    c.ellipse(cx, cy, 3.6, 3.6, og[3])
    c.ellipse(cx, cy, 2.5, 2.5, yl[5])
    c.px(23, 25, wh[6])
    for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (-4, 4), (4, 4)):
        c.px(int(cx + dx), int(cy + dy), yl[5])

    # Ceremonial azure-headed gong mallet hanging on right pillar hook (x=39..41, y=20..30)
    c.vline(40, 21, 28, og[4])
    c.rect(39, 28, 41, 30, bl[4])
    c.px(39, 28, bl[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 6. si-w02-mus-tun (2x3 = 32x48, Class A)
# Forked gilded-brass giant tuning monument humming with pale-cyan aura ripples.
# ---------------------------------------------------------------------------
def make_mus_tun() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Octagonal carved white-marble resonance plinth (x=5..26, y=34..44)
    c.chamfer_rect(5, 37, 26, 44, 3, cw[1])
    c.chamfer_rect(6, 35, 25, 42, 3, wh[5])
    c.hline(9, 22, 35, wh[6])
    c.hline(8, 23, 41, og[4])
    # Glowing cyan acoustic ring on top of marble pedestal
    c.ellipse(15.5, 36.8, 6.8, 2.2, tl[4])
    c.ellipse(15.5, 36.8, 4.8, 1.5, wh[5])

    # Heavy gilded stem rising from plinth (x=13..18, y=28..36)
    c.rect(13, 28, 18, 36, og[3])
    c.rect(14, 28, 16, 36, yl[5])
    c.vline(17, 28, 36, og[4])

    # U-curved tuning fork shoulder (x=8..23, y=23..29)
    c.chamfer_rect(8, 24, 23, 29, 3, og[3])
    c.chamfer_rect(9, 24, 22, 28, 2, og[4])
    c.hline(10, 20, 24, yl[5])
    c.rect(12, 22, 19, 25, None)  # open U-valley

    # Twin tall bevelled gilded-brass tuning tines (left x=8..11, right x=20..23, y=6..25)
    for tx, is_left in ((8, True), (20, False)):
        c.rect(tx, 6, tx + 3, 25, og[3])
        c.vline(tx, 6, 25, yl[5] if is_left else og[4])
        c.vline(tx + 1, 6, 25, yl[4] if is_left else yl[5])
        c.vline(tx + 2, 6, 25, og[4])
        c.hline(tx, tx + 3, 6, yl[5])
        # Luminous cyan crystal resonator band near top of each tine
        c.rect(tx, 10, tx + 3, 11, tl[4])
        c.px(tx + 1, 10, tl[5])
        c.px(tx, 10, wh[6])

    c.outline_silhouette(ink[1])

    # Humming pale-cyan standing-wave ripples between & outside tines AFTER outlining!
    for ry in (9, 13, 17, 21):
        c.hline(14, 17, ry, tl[5] if ry % 2 == 1 else gl[6])
        c.px(15, ry, wh[6])
    # Outer concentric resonance arcs
    for ay in range(10, 21, 2):
        dx = 1 if 12 <= ay <= 18 else 0
        c.px(5 - dx, ay, tl[5])
        c.px(26 + dx, ay, tl[5])
    for ay in range(12, 19, 3):
        c.px(2, ay, tl[4])
        c.px(29, ay, tl[4])
    return c


# ---------------------------------------------------------------------------
# 7. si-w02-mus-pds (2x2 = 32x32, Class B)
# Ornate brass music stand holding an open celestial choir parchment.
# ---------------------------------------------------------------------------
def make_mus_pds() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Small white-marble stability disc & gilded brass tripod feet (y=24..28)
    c.ellipse(15.5, 27.0, 6.5, 2.2, wh[5])
    c.line(15, 23, 10, 27, yl[5])
    c.line(16, 23, 21, 27, og[4])
    c.vline(15, 16, 27, yl[5])
    c.vline(16, 16, 27, og[4])
    c.hline(14, 17, 21, og[4])

    # Tilted 3/4 ornate gilded lyre-backed music desk (x=6..25, y=5..17)
    c.poly([(7, 6), (24, 6), (26, 16), (5, 16)], og[4])
    c.hline(7, 24, 6, yl[5])
    c.hline(5, 26, 16, yl[5])
    c.hline(5, 26, 17, og[2])  # lower page lip ledge
    # Golden winged crest rising above music desk top
    c.hline(13, 18, 4, yl[5])
    c.px(15, 3, wh[6])
    c.px(16, 4, tl[5])

    # Open two-page illuminated celestial choir parchment (x=8..23, y=7..15)
    c.poly([(8, 7), (15, 7), (15, 15), (7, 15)], cr[6])
    c.poly([(16, 7), (23, 7), (24, 15), (16, 15)], cr[5])
    c.vline(15, 7, 15, cw[2])  # book spine crease

    # Musical staves, golden illuminated initial, & glowing cyan choir notes
    for py in (9, 11, 13):
        c.hline(9, 14, py, cw[2])
        c.hline(17, 22, py, cw[2])
    c.rect(9, 8, 10, 9, og[4])  # illuminated initial
    c.px(12, 9, tl[4])
    c.px(19, 11, tl[4])
    c.px(21, 9, og[4])

    # Slender golden conductor's baton resting on lower ledge
    c.hline(17, 24, 16, wh[6])
    c.px(17, 16, yl[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 8. si-w02-mus-fl1 (2x3 = 32x48, Class A)
# Fluted acoustic marble pillar pierced with musical wind-ports that whistle softly.
# ---------------------------------------------------------------------------
def make_mus_fl1() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Stepped octagonal white-marble acoustic plinth (x=5..26, y=36..44)
    c.chamfer_rect(5, 38, 26, 44, 2, cw[1])
    c.chamfer_rect(6, 37, 25, 42, 2, wh[5])
    c.hline(8, 23, 37, wh[6])
    c.hline(7, 24, 41, og[4])

    # Fluted cylindrical white-marble acoustic column (x=9..22, y=11..37)
    for x in range(9, 23):
        nx = (x - 15.5) / 7.0
        if nx < -0.5:
            col = wh[5]
        elif nx < 0.0:
            col = wh[6] if x % 2 == 0 else wh[4]
        elif nx < 0.55:
            col = wh[4] if x % 2 == 0 else cw[2]
        else:
            col = cw[1]
        c.vline(x, 11, 37, col)

    # Golden harmonic rings dividing column into musical chambers
    for gy in (13, 24, 35):
        c.hline(9, 22, gy, og[4])
        c.hline(10, 17, gy, yl[5])

    # Pierced musical wind-ports at staggered harmonic heights!
    ports = [(12, 16), (17, 19), (13, 27), (18, 30)]
    for px_p, py_p in ports:
        c.rect(px_p - 1, py_p - 1, px_p + 2, py_p + 3, og[4])
        c.rect(px_p, py_p, px_p + 1, py_p + 2, ink[0])
        c.px(px_p, py_p + 1, tl[4])  # inner cyan acoustic chamber glow

    # Sculpted golden wind-scoop crown finial at top (x=8..23, y=4..11)
    c.ellipse(15.5, 10.5, 7.5, 2.4, wh[6])
    c.ellipse(15.5, 8.5, 5.2, 3.0, og[4])
    c.ellipse(15.0, 8.0, 3.8, 2.2, yl[5])
    c.rect(14, 4, 17, 6, yl[5])
    c.px(15, 3, tl[5])

    c.outline_silhouette(ink[1])

    # Softly whistling pale-cyan wind ribbons curling out of the ports AFTER outlining!
    for wx, wy, wcol in (
        (7, 16, tl[5]), (6, 15, gl[6]), (5, 15, tl[4]),
        (24, 19, tl[5]), (25, 18, gl[6]), (26, 17, tl[4]),
        (7, 27, tl[5]), (6, 26, wh[6]),
        (24, 30, tl[5]), (25, 29, gl[6]),
    ):
        c.px(wx, wy, wcol)
    return c


# ---------------------------------------------------------------------------
# 9. si-w02-mus-cry (3x2 = 48x32, Class B)
# Low marble stand holding five graduated luminous cyan resonance crystals.
# ---------------------------------------------------------------------------
def make_mus_cry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Low sculpted white-marble acoustic resonator trough & end piers (x=5..42, y=16..28)
    c.chamfer_rect(6, 22, 41, 28, 2, cw[1])
    c.chamfer_rect(7, 21, 40, 26, 2, wh[4])
    c.rect(10, 20, 37, 24, cw[2])  # hollow sound trough under crystal bars
    # Left & right marble cheek supports
    for sx in (5, 38):
        c.rect(sx, 15, sx + 4, 27, wh[5])
        c.vline(sx, 15, 26, wh[6])
        c.hline(sx, sx + 4, 15, og[4])
        c.px(sx + 1, 14, yl[5])

    # Twin gilded suspension rails spanning x=9..38
    c.hline(9, 38, 16, yl[5])
    c.hline(9, 38, 20, og[4])

    # Five graduated faceted luminous cyan resonance crystal bars (bass left -> treble right)
    bars = [
        (11, 8, 23),   # Bar 1 (longest bass crystal)
        (17, 9, 22),   # Bar 2
        (23, 10, 21),  # Bar 3
        (29, 11, 21),  # Bar 4
        (34, 12, 20),  # Bar 5 (shortest treble crystal)
    ]
    for bx, yt, yb in bars:
        # 4px wide hexagonal crystal bar tilted in 3/4 view
        c.rect(bx, yt + 1, bx + 3, yb - 1, tl[4])
        c.vline(bx, yt + 1, yb - 1, wh[6])
        c.vline(bx + 1, yt, yb, tl[5])
        c.vline(bx + 2, yt, yb, gl[5])
        c.vline(bx + 3, yt + 1, yb - 1, tl[3])
        # Pointed crystal tips top & bottom
        c.hline(bx + 1, bx + 2, yt - 1, wh[6])
        c.hline(bx + 1, bx + 2, yb + 1, tl[3])
        # Golden nodal mounting pins
        c.px(bx + 1, 16, yl[5])
        c.px(bx + 1, 20, yl[5])

    # Pair of golden crystal-headed mallets resting in front-right (x=28..39, y=25..28)
    c.line(29, 27, 36, 25, yl[5])
    c.px(37, 25, tl[5])
    c.line(31, 28, 38, 26, og[4])
    c.px(39, 26, wh[6])

    c.outline_silhouette(ink[1])

    # Sparkles above vibrating crystals AFTER outlining
    c.px(12, 5, tl[5])
    c.px(24, 7, wh[6])
    c.px(35, 9, tl[5])
    return c


# ---------------------------------------------------------------------------
# 10. si-w02-mus-bnc (4x2 = 64x32, Class B)
# Two-tier curved white-marble choir riser bench trimmed with azure cloth.
# ---------------------------------------------------------------------------
def make_mus_bnc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    ink = R["ink"]

    def riser_sag(x: int) -> int:
        nx = (x - 31.5) / 28.0
        return int(round((1.0 - min(1.0, nx * nx)) * 3.0))

    # Upper Tier 2 (back choir riser step: x=5..58, y=5..16 + sag)
    for x in range(5, 59):
        sy = riser_sag(x)
        yt = 5 + sy
        # Marble top tread (4px deep)
        c.vline(x, yt, yt + 3, wh[5])
        c.px(x, yt, wh[6])
        # Draped royal-azure cloth & golden fringe trim over upper riser edge (yt+4 .. yt+6)
        c.px(x, yt + 4, bl[4])
        c.px(x, yt + 5, bl[3] if (x // 4) % 2 == 0 else bl[2])
        c.px(x, yt + 6, og[4] if x % 2 == 0 else yl[5])
        # Marble riser front wall below drape (yt+7 .. yt+9)
        c.vline(x, yt + 7, yt + 9, wh[4] if x < 36 else cw[2])

    # Lower Tier 1 (wider projecting front choir riser step: x=4..59, y=14..26 + sag)
    for x in range(4, 60):
        sy = riser_sag(x)
        yt = 14 + sy
        # Lower marble tread (4px deep)
        c.vline(x, yt, yt + 3, wh[5])
        c.px(x, yt, wh[6])
        if x % 12 == 0:
            c.vline(x, yt + 1, yt + 3, cw[3])  # stone block seam
        # Draped royal-azure cloth & golden trim along front step edge (yt+4 .. yt+6)
        c.px(x, yt + 4, bl[4])
        c.px(x, yt + 5, bl[3] if (x // 4) % 2 == 1 else nv[2])
        c.px(x, yt + 6, og[4] if x % 2 == 1 else yl[5])
        # Lower marble plinth wall (yt+7 .. yt+9)
        c.vline(x, yt + 7, yt + 9, wh[4] if x < 36 else cw[2])
        c.px(x, yt + 9, cw[1])

    # Carved white-marble & gilded winged cheek end-blocks on left & right (x=3..6, x=57..60)
    for ex, is_left in ((3, True), (57, False)):
        c.rect(ex, 6, ex + 3, 24, wh[5] if is_left else wh[4])
        c.vline(ex, 6, 24, wh[6])
        c.vline(ex + 3, 6, 24, cw[2])
        c.hline(ex, ex + 3, 6, og[4])
        c.hline(ex, ex + 3, 14, og[4])
        c.px(ex + 1, 5, yl[5])
        c.px(ex + 1, 13, yl[5])

    c.outline_silhouette(ink[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-mus-bel", 3, 5, "Class A", make_mus_bel),
    ("si-w02-mus-hrp", 3, 4, "Class A", make_mus_hrp),
    ("si-w02-mus-org", 4, 4, "Class A", make_mus_org),
    ("si-w02-mus-chm", 3, 3, "Class A", make_mus_chm),
    ("si-w02-mus-gng", 3, 3, "Class A", make_mus_gng),
    ("si-w02-mus-tun", 2, 3, "Class A", make_mus_tun),
    ("si-w02-mus-pds", 2, 2, "Class B", make_mus_pds),
    ("si-w02-mus-fl1", 2, 3, "Class A", make_mus_fl1),
    ("si-w02-mus-cry", 3, 2, "Class B", make_mus_cry),
    ("si-w02-mus-bnc", 4, 2, "Class B", make_mus_bnc),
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
    cell_w, cell_h = 340, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI02 Celeste Sanctuary & Ruins - Batch si02_b09 Wind Belfry, Crystal Pipe Organ & Harps (4x QA | sky-island.json)",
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
        stage_zone_h = 332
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

    verify_against_catalog("si02_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
