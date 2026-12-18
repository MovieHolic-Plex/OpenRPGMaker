#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b06.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b06
Title: 그리핀·하피·천공새 거대 둥지·깃털 토템·알 보금자리 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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


def draw_egg(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    base: list[RGBA],
    spot_col: RGBA,
    spot_hi: RGBA,
) -> None:
    """Draw a sculpted 3/4 ovoid egg with top-left light and speckles."""
    for dy in range(-ry, ry + 1):
        # Taper top slightly more than bottom for authentic egg profile
        width_scale = 0.82 if dy < 0 else 1.0
        half_w = int(round(rx * width_scale * math.sqrt(max(0.0, 1.0 - (dy / max(ry, 1)) ** 2))))
        for dx in range(-half_w, half_w + 1):
            nx = dx / max(rx, 1)
            ny = dy / max(ry, 1)
            lum = -0.55 * nx - 0.65 * ny
            if lum > 0.35:
                col = base[-1]
            elif lum > 0.05:
                col = base[-2]
            elif lum > -0.25:
                col = base[-3]
            else:
                col = base[-4]
            c.px(cx + dx, cy + dy, col)
    # Speckles
    for sx, sy, sc in (
        (-rx // 2, 0, spot_hi),
        (rx // 3, -ry // 3, spot_col),
        (0, ry // 3, spot_col),
        (rx // 2, ry // 4, spot_col),
        (-rx // 3, -ry // 2, spot_hi),
    ):
        if c.get_alpha(cx + sx, cy + sy) == 255:
            c.px(cx + sx, cy + sy, sc)


# ---------------------------------------------------------------------------
# 1. si-w03-nst-grf (4x3 = 64x48, Class B)
# Massive woven branch-and-feather griffin aerie cradling three cream-and-gold speckled eggs.
# ---------------------------------------------------------------------------
def make_nst_grf() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wd = R["wood"]
    cd = R["cedar"]
    st = R["straw"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    ms = R["moss"]
    sn = R["stone"]

    # Protruding anchor branches around aerie perimeter (drawn before main bowl)
    branch_rays = [
        (3, 28, 16, 26, cd[3], wd[2]),
        (2, 34, 18, 32, wd[3], wd[1]),
        (7, 17, 18, 21, cd[4], cd[2]),
        (48, 19, 60, 16, cd[4], wd[2]),
        (46, 28, 61, 30, wd[3], wd[1]),
        (45, 36, 59, 39, cd[3], wd[2]),
        (10, 41, 22, 38, wd[3], wd[1]),
        (41, 40, 53, 43, wd[2], wd[1]),
        (18, 10, 24, 15, cd[4], cd[2]),
        (41, 9, 37, 15, cd[4], cd[2]),
    ]
    for x0, y0, x1, y1, hi, lo in branch_rays:
        c.line(x0, y0, x1, y1, hi)
        c.line(x0, y0 + 1, x1, y1 + 1, lo)

    # Thick 3/4 front elevation wall of woven branches (y=22..42)
    c.ellipse(32, 29, 26, 13, wd[1])
    c.ellipse(32, 27, 26, 12, wd[2])
    c.ellipse(32, 24, 25, 11, cd[2])
    # Top rim torus of woven sticks (y=11..33)
    c.ellipse(32, 22, 25, 11, cd[3])
    c.ellipse(32, 21, 23, 9, st[3])

    # Criss-cross woven twig strands across front elevation & rim
    for i in range(-22, 23, 4):
        bx = 32 + i
        ry_bot = int(29 + 11 * math.sqrt(max(0.0, 1.0 - (i / 25.0) ** 2)))
        c.line(bx - 3, ry_bot - 6, bx + 3, ry_bot - 2, cd[4] if i < 6 else wd[3])
        c.line(bx - 2, ry_bot - 3, bx + 4, ry_bot - 7, st[4] if i < 0 else ch[4])
        c.hline(bx - 2, bx + 1, ry_bot - 9, cd[5] if i < 4 else cd[3])

    # Sunlit top-left outer rim highlights
    for ang_deg in range(155, 295, 8):
        rad = math.radians(ang_deg)
        rx_p = int(round(32 + 23 * math.cos(rad)))
        ry_p = int(round(22 + 10 * math.sin(rad)))
        c.px(rx_p, ry_p, st[4])
        c.px(rx_p + 1, ry_p, cd[5])

    # Deep downy & mossy interior nest bowl (3/4 recessed top plane)
    c.ellipse(32, 21, 18, 7, wd[1])
    c.ellipse(32, 22, 17, 6, ms[2])
    c.ellipse(32, 22, 15, 5, cw[3])
    # Soft white/gold feather down lining clumps inside bowl
    for fx, fy, fc in (
        (19, 21, wh[5]),
        (22, 18, wh[6]),
        (27, 17, yl[4]),
        (36, 18, wh[5]),
        (43, 21, cw[4]),
        (21, 24, yl[5]),
        (41, 24, wh[5]),
        (31, 25, wh[6]),
    ):
        c.ellipse(fx, fy, 2, 1, fc)

    # Tucked golden & pure-white griffin feathers poking from the woven twigs
    plumes = [
        (11, 24, 6, 20, wh[6], og[4]),
        (15, 33, 9, 36, yl[5], og[4]),
        (51, 25, 57, 21, wh[6], og[5]),
        (48, 34, 54, 37, wh[5], og[4]),
        (26, 37, 23, 41, yl[5], og[3]),
        (38, 37, 42, 41, wh[5], yl[4]),
    ]
    for x0, y0, x1, y1, tip_c, base_c in plumes:
        c.line(x0, y0, x1, y1, base_c)
        c.line(x0, y0 - 1, x1, y1 - 1, tip_c)
        c.px(x1, y1 - 1, wh[6])

    # Three massive cream-and-gold speckled griffin eggs nestled in 3/4 overlap
    egg_ramp = [cw[1], cw[3], wh[5], wh[6]]
    draw_egg(c, 25, 19, 4, 5, egg_ramp, og[3], og[5])
    draw_egg(c, 39, 19, 4, 5, egg_ramp, og[3], og[5])
    # Subtle 1px separation shadow halo before drawing foreground center egg
    c.ellipse(32, 21, 5.6, 6.4, cw[1])
    draw_egg(c, 32, 21, 5, 6, egg_ramp, og[4], yl[5])
    # Nest twig & down overlap in front of lower egg base so eggs sit INSIDE bowl
    c.hline(25, 39, 27, st[3])
    c.hline(27, 37, 28, cd[4])
    c.hline(29, 35, 26, wh[5])

    c.outline_silhouette(wd[0])
    # Ground cast shadow at bottom-right
    c.shadow_ellipse(34, 38, 26, 7, sn[1])
    # Bright sunlit gleams on eggs & golden plumes after outline
    c.px(25, 16, wh[6])
    c.px(35, 16, wh[6])
    c.px(30, 18, wh[6])
    c.px(31, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. si-w03-nst-egg (3x2 = 48x32, Class B)
# Soft mossy twig nest holding four luminous sky-blue spotted bird eggs.
# ---------------------------------------------------------------------------
def make_nst_egg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    fl = R["foliage"]
    gn = R["green"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    sn = R["stone"]

    # Stray outer twigs
    for x0, y0, x1, y1 in ((4, 19, 12, 18), (36, 17, 43, 19), (7, 24, 14, 22), (34, 23, 41, 26)):
        c.line(x0, y0, x1, y1, cd[3])

    # 3/4 woven twig & emerald moss nest body (y=8..27)
    c.ellipse(24, 19, 17, 8, wd[2])
    c.ellipse(24, 17, 17, 7, ms[1])
    c.ellipse(24, 15, 16, 7, ms[3])
    # Multi-lobed lush moss cushions around rim
    moss_tufts = [
        (10, 15, 3, 2, ms[4]),
        (14, 11, 4, 2, fl[4]),
        (22, 10, 4, 2, gn[4]),
        (31, 11, 4, 2, ms[4]),
        (37, 15, 3, 2, fl[3]),
        (13, 21, 4, 2, gn[3]),
        (24, 23, 5, 2, ms[4]),
        (34, 21, 4, 2, ms[3]),
    ]
    for mx, my, rx, ry, mc in moss_tufts:
        c.ellipse(mx, my, rx, ry, mc)
        c.px(mx - 1, my - 1, gn[5])

    # Woven front twig strands across front elevation (y=20..26)
    for tx in range(11, 36, 4):
        c.line(tx, 23, tx + 3, 25, cd[4] if tx < 24 else wd[3])
        c.line(tx + 1, 25, tx + 4, 22, cd[2])

    # Shaded inner nest hollow
    c.ellipse(24, 15, 12, 5, fl[1])
    c.ellipse(24, 16, 10, 4, ms[2])

    # Four luminous sky-blue spotted bird eggs
    egg_ramp = [gl[3], tl[3], gl[5], gl[6]]
    draw_egg(c, 19, 13, 3, 4, egg_ramp, bl[3], wh[6])
    draw_egg(c, 28, 13, 3, 4, egg_ramp, bl[3], wh[6])
    draw_egg(c, 16, 16, 3, 4, egg_ramp, tl[4], wh[6])
    draw_egg(c, 24, 16, 3, 4, egg_ramp, bl[4], wh[6])
    # Front moss lip overlapping lower egg bases
    c.hline(15, 32, 19, ms[3])
    c.hline(18, 29, 20, gn[4])

    c.outline_silhouette(fl[0])
    c.shadow_ellipse(25, 24, 18, 5, sn[1])
    # Luminous cyan & white gleams after outline
    for gx, gy in ((18, 11), (27, 11), (15, 14), (23, 14), (24, 15)):
        c.px(gx, gy, wh[6])
        c.px(gx + 1, gy + 1, tl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w03-nst-prc (3x3 = 48x48, Class A)
# Stout leather-wrapped cedar perch stand fitted with brass feed dish and tether ring.
# ---------------------------------------------------------------------------
def make_nst_prc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    sn = R["stone"]

    # 3/4 stepped pale-limestone & timber base plinth (x=10..37, y=35..44)
    c.chamfer_rect(10, 35, 37, 43, 2, sn[2])
    c.chamfer_rect(11, 35, 36, 40, 2, cr[4])  # 6px visible top plane
    c.hline(12, 35, 35, cr[6])  # top-left sunlit bevel
    c.hline(12, 35, 40, sn[4])  # 1px front lip
    c.hline(11, 36, 41, sn[2])  # front elevation face
    c.hline(11, 36, 42, sn[1])
    # Timber collar socket on top plane
    c.chamfer_rect(17, 33, 30, 38, 1, wd[2])
    c.chamfer_rect(18, 33, 29, 36, 1, cd[4])
    c.hline(19, 28, 33, cd[5])

    #Diagonal timber braces supporting post
    c.thick_line(15, 35, 20, 26, 1, wd[3])
    c.line(15, 34, 20, 25, cd[4])
    c.thick_line(32, 35, 27, 26, 1, wd[2])
    c.line(31, 34, 27, 25, cd[3])

    # Stout vertical cedar post (x=20..27, y=14..35)
    c.rect(20, 14, 27, 35, wd[2])
    c.rect(21, 14, 25, 35, cd[3])
    c.vline(21, 14, 34, cd[5])
    c.vline(22, 14, 34, cd[4])
    c.vline(26, 14, 34, wd[1])

    # Projecting brass feed dish arm on right side (x=27..41, y=20..28)
    c.rect(27, 24, 33, 26, og[2])
    c.hline(27, 33, 24, og[4])
    # Brass bowl (3/4 ellipse cup)
    c.ellipse(36, 24, 5, 3, og[2])
    c.ellipse(36, 23, 5, 3, og[4])
    c.ellipse(36, 22, 4, 2, og[3])
    # Golden birdseed & sky-grain heaped inside bowl
    c.ellipse(36, 22, 3, 1, yl[4])
    c.px(35, 21, yl[5])
    c.px(37, 22, og[5])

    # Wide horizontal cedar T-perch bar (x=5..42, y=8..15) with 3/4 cylindrical top + front
    c.chamfer_rect(5, 8, 42, 15, 2, wd[2])
    c.hline(7, 40, 8, cd[5])
    c.hline(6, 41, 9, cd[5])
    c.hline(6, 41, 10, cd[4])
    c.hline(6, 41, 11, cd[3])
    c.hline(6, 41, 12, cd[2])
    c.hline(6, 41, 13, wd[2])

    # Ornate brass end-caps on perch ends (x=5..8 and x=39..42)
    for ex in (5, 39):
        c.rect(ex, 8, ex + 3, 15, og[2])
        c.rect(ex + 1, 9, ex + 2, 13, og[4])
        c.px(ex + 1, 8, yl[5])
        c.px(ex + 1, 9, og[5])

    # Thick stitched leather talon-grip wrap across center of perch (x=13..34, y=8..15)
    c.rect(13, 8, 34, 15, ch[2])
    c.rect(13, 8, 34, 13, ch[4])
    c.hline(13, 34, 8, ch[6])
    c.hline(13, 34, 9, ch[5])
    for sx in range(15, 34, 3):
        c.vline(sx, 8, 14, ch[3])
        c.px(sx + 1, 10, ch[7])
        c.px(sx, 14, ch[1])

    # Brass collar & heavy tether ring on front of post (y=21..32)
    c.rect(20, 20, 27, 22, og[3])
    c.hline(21, 26, 20, og[5])
    c.ellipse_ring(24, 26, 3, 3, og[4], steps=24)
    c.px(23, 24, yl[5])
    # Hanging leather tether strap
    c.vline(23, 29, 34, ch[3])
    c.vline(24, 29, 35, ch[5])

    # White down feather resting on stone plinth
    c.line(13, 38, 16, 37, R["white"][6])
    c.px(14, 38, yl[5])

    c.outline_silhouette(wd[0])
    c.shadow_ellipse(25, 42, 16, 4, sn[1])
    return c


# ---------------------------------------------------------------------------
# 4. si-w03-nst-tot (2x4 = 32x64, Class A)
# Carved pale-wood tribal sky-totem adorned with sweeping azure and gold feathers.
# ---------------------------------------------------------------------------
def make_nst_tot() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kn = R["kinari"]
    cd = R["cedar"]
    wd = R["wood"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]
    sn = R["stone"]

    # 3/4 stepped limestone plinth base (x=6..25, y=49..60)
    c.chamfer_rect(6, 49, 25, 59, 2, sn[2])
    c.chamfer_rect(7, 49, 24, 54, 2, sn[5])  # 6px visible 3/4 top face
    c.hline(8, 23, 49, sn[6])
    c.hline(8, 23, 54, sn[3])
    c.rect(7, 55, 24, 58, sn[2])
    c.hline(8, 23, 58, sn[1])

    # Sweeping azure & golden wing-feather fans flanking the totem pole (behind & side of shaft)
    # Upper large wing fan (y=14..30)
    for tier, (dy, length, col_main, col_hi, col_tip) in enumerate(
        [
            (0, 10, bl[4], bl[5], og[5]),
            (3, 9, bl[3], bl[4], yl[5]),
            (6, 8, og[4], yl[5], wh[6]),
            (9, 6, bl[2], bl[4], og[4]),
        ]
    ):
        # Left sweeping plume
        lx0, ly0 = 11, 19 + dy
        lx1, ly1 = 11 - length, 14 + dy
        c.line(lx0, ly0, lx1, ly1, col_main)
        c.line(lx0, ly0 - 1, lx1 + 1, ly1 - 1, col_hi)
        c.px(lx1, ly1, col_tip)
        # Right sweeping plume
        rx0, ry0 = 20, 19 + dy
        rx1, ry1 = 20 + length, 14 + dy
        c.line(rx0, ry0, rx1, ry1, col_main)
        c.line(rx0, ry0 - 1, rx1 - 1, ry1 - 1, col_hi)
        c.px(rx1, ry1, col_tip)

    # Lower smaller feather tufts (y=35..43)
    for dy, length, col_m in ((0, 5, og[4]), (3, 4, bl[4])):
        c.line(11, 37 + dy, 11 - length, 35 + dy, col_m)
        c.px(11 - length, 35 + dy, yl[5])
        c.line(20, 37 + dy, 20 + length, 35 + dy, col_m)
        c.px(20 + length, 35 + dy, yl[5])

    # Carved pale-wood sky-totem pillar shaft (x=11..20, y=9..52)
    c.rect(11, 10, 20, 52, cd[2])
    c.rect(12, 10, 19, 51, kn[4])
    c.vline(12, 11, 50, kn[5])  # sunlit left edge
    c.vline(13, 11, 50, kn[5])
    c.vline(19, 11, 50, kn[2])  # shaded right edge
    # Top 3/4 oval cap of totem pole (y=7..12)
    c.ellipse(15.5, 9.5, 5, 2.5, kn[5])
    c.hline(12, 19, 11, kn[3])

    # Crown crest feathers rising from top cap (y=2..8)
    c.line(15, 8, 14, 2, og[5])
    c.line(16, 8, 16, 2, yl[5])
    c.line(13, 8, 11, 4, bl[5])
    c.line(18, 8, 20, 4, bl[4])
    c.px(15, 2, wh[6])

    # Carved Brass & Azure Ribbon collars at y=16, y=31, y=45
    for cy in (16, 31, 45):
        c.hline(11, 20, cy, og[4])
        c.hline(11, 20, cy + 1, og[2])
        c.px(12, cy, yl[5])

    # Upper Totem Face: Celestial Griffin/Hawk visage (y=18..29)
    c.hline(12, 19, 19, kn[2])  # brow ridge shadow
    # Protruding curved golden beak (x=14..17, y=22..26)
    c.poly([(14, 22), (17, 22), (16, 27), (15, 27)], og[4])
    c.vline(15, 22, 26, yl[5])
    c.px(16, 26, og[2])

    # Lower Totem Motif: Carved wind-spiral & turquoise inlay (y=34..43)
    c.frame(13, 35, 18, 42, cd[3])
    c.rect(14, 36, 17, 41, bl[3])
    c.rect(15, 37, 16, 40, gl[5])

    c.outline_silhouette(wd[0])
    c.shadow_ellipse(17, 58, 11, 4, sn[1])
    # Glowing cyan totem eyes & gem sparkles AFTER outline
    c.px(13, 20, gl[6])
    c.px(18, 20, gl[6])
    c.px(15, 38, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. si-w03-nst-fdr (2x3 = 32x48, Class A)
# Ornate miniature marble dovecote feeder stocked with golden grain and tiny perches.
# ---------------------------------------------------------------------------
def make_nst_fdr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cr = R["cream"]
    sn = R["stone"]
    bl = R["blue"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    cd = R["cedar"]
    dw = R["darkwood"]

    # 3/4 square white-marble plinth base (x=7..24, y=38..45)
    c.chamfer_rect(7, 38, 24, 44, 1, sn[3])
    c.chamfer_rect(8, 38, 23, 41, 1, wh[5])  # 4px top face
    c.hline(9, 22, 38, wh[6])
    c.hline(8, 23, 42, cr[3])
    c.hline(8, 23, 43, sn[3])

    # Fluted marble column shaft (x=12..19, y=26..39)
    c.rect(12, 26, 19, 39, cr[3])
    c.rect(13, 26, 17, 39, wh[5])
    c.vline(13, 26, 38, wh[6])
    c.vline(15, 27, 38, cr[4])
    c.vline(17, 27, 38, cr[3])
    c.vline(19, 26, 38, sn[3])
    # Brass ring collar
    c.hline(11, 20, 27, og[4])
    c.hline(12, 19, 28, og[2])

    # 3/4 wide marble feed tray ledge (x=4..27, y=22..26)
    c.chamfer_rect(4, 22, 27, 26, 1, sn[3])
    c.chamfer_rect(5, 22, 26, 24, 1, wh[5])
    c.hline(6, 25, 22, wh[6])
    c.hline(5, 26, 25, cr[3])

    # Dovecote marble pavilion walls (x=6..25, y=13..23)
    c.rect(6, 13, 25, 23, cr[4])
    c.rect(7, 13, 22, 22, wh[5])
    c.vline(7, 14, 22, wh[6])
    c.vline(24, 14, 22, cr[2])
    # Eave shadow under roof
    c.hline(6, 25, 14, sn[3])

    # Twin arched feeder alcoves (x=9..13 and x=18..22, y=16..22)
    for ax in (9, 18):
        c.rect(ax, 17, ax + 4, 22, dw[1])
        c.hline(ax + 1, ax + 3, 16, dw[1])
        # Golden grain spilling onto marble tray
        c.rect(ax, 20, ax + 4, 22, og[4])
        c.hline(ax + 1, ax + 3, 20, yl[5])
        c.px(ax + 2, 23, og[5])
        c.px(ax + 1, 23, yl[5])

    # Tiny cedar perch pegs sticking out front & sides
    c.rect(2, 23, 5, 24, cd[4])
    c.rect(26, 23, 29, 24, cd[3])
    c.vline(11, 23, 26, cd[4])
    c.vline(20, 23, 26, cd[4])

    # Ornate 3/4 pitched sky-blue tiled hipped roof (x=4..27, y=5..14)
    for ry in range(6, 14):
        spread = 5 + (ry - 6)
        x0 = max(4, 15 - spread)
        x1 = min(27, 16 + spread)
        c.hline(x0, x1, ry, bl[4] if ry < 11 else bl[3])
        # Sunlit left roof slope
        c.hline(x0, 15, ry, bl[5] if ry < 10 else bl[4])
        if ry % 2 == 1:
            c.hline(x0 + 1, x1 - 1, ry, rt[5] if ry < 9 else bl[2])
    c.hline(4, 27, 13, rt[6])  # crisp roof eave lip
    # Golden brass spire finial at peak (x=15..16, y=2..6)
    c.vline(15, 3, 6, og[5])
    c.vline(16, 4, 6, og[3])
    c.px(15, 2, yl[5])

    c.outline_silhouette(sn[0])
    c.shadow_ellipse(17, 43, 10, 3, sn[1])
    return c


# ---------------------------------------------------------------------------
# 6. si-w03-nst-hs1 (2x3 = 32x48, Class A)
# Charming stacked pastel-blue-roofed wooden sky-birdhouses mounted on a cedar post.
# ---------------------------------------------------------------------------
def make_nst_hs1() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ms = R["moss"]
    fl = R["foliage"]
    sn = R["stone"]

    # Mossy stone & turf anchor base (x=8..23, y=39..45)
    c.chamfer_rect(9, 40, 22, 44, 2, sn[3])
    c.chamfer_rect(10, 39, 21, 42, 2, sn[5])
    c.ellipse(11, 42, 3, 2, ms[3])
    c.ellipse(20, 42, 3, 2, fl[4])

    # Central cedar mounting post (x=14..17, y=24..42)
    c.rect(14, 24, 17, 42, wd[2])
    c.vline(14, 24, 41, cd[5])
    c.vline(15, 24, 41, cd[4])
    c.vline(17, 24, 41, wd[1])
    # Cross support arm for lower left & right houses (x=7..24, y=31..33)
    c.rect(7, 31, 24, 33, wd[3])
    c.hline(7, 24, 31, cd[4])

    def draw_birdhouse(bx: int, by: int, hw: int, hh: int, roof_hi: RGBA, roof_mid: RGBA, roof_lo: RGBA) -> None:
        # Cabin box (bx..bx+hw, by+5..by+5+hh)
        wx0, wx1 = bx + 1, bx + hw - 1
        wy0, wy1 = by + 5, by + 5 + hh
        c.rect(wx0, wy0, wx1, wy1, cd[3])
        c.rect(wx0, wy0, (wx0 + wx1) // 2, wy1, cd[5])
        c.vline(wx0, wy0, wy1, wh[5])
        c.hline(wx0, wx1, wy1, wd[2])
        c.hline(wx0, wx1, wy0, wd[2])  # eave shadow
        # Pitched 3/4 pastel-blue roof with visible slope depth
        mid_x = (bx + bx + hw) // 2
        for ry in range(by, by + 6):
            t = ry - by
            rx0 = max(bx - 1, mid_x - 2 - t)
            rx1 = min(bx + hw + 1, mid_x + 2 + t)
            c.hline(rx0, mid_x, ry, roof_hi)
            c.hline(mid_x + 1, rx1, ry, roof_mid)
        c.hline(bx - 1, bx + hw + 1, by + 5, roof_lo)
        c.hline(bx - 1, mid_x, by + 4, cw[5])
        # Round entry hole + tiny brass perch
        hx = mid_x
        hy = wy0 + 3
        c.rect(hx - 1, hy, hx + 1, hy + 2, dw[0])
        c.px(hx, hy + 4, og[5])
        c.px(hx, hy + 5, cd[5])

    # Three stacked charming birdhouses: lower-left, lower-right, top-center
    draw_birdhouse(3, 19, 12, 8, bl[5], bl[4], bl[2])
    draw_birdhouse(17, 20, 12, 8, cw[5], bl[4], bl[3])
    draw_birdhouse(9, 5, 13, 9, bl[5], bl[3], bl[2])

    # Brass weathervane / finial on top birdhouse & tiny white feather sticking out
    c.vline(15, 2, 4, og[5])
    c.px(15, 2, yl[5])
    c.px(8, 28, wh[6])
    c.px(7, 28, yl[5])

    c.outline_silhouette(wd[0])
    c.shadow_ellipse(17, 44, 10, 3, sn[1])
    return c


# ---------------------------------------------------------------------------
# 7. si-w03-nst-fth (2x2 = 32x32, Class B)
# Cluster of oversized glistening white-and-gold griffin plumes resting on grass.
# ---------------------------------------------------------------------------
def make_nst_fth() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fl = R["foliage"]
    gn = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    sn = R["stone"]

    # Small emerald meadow grass tufts beneath plumes
    for gx, gy, rx, ry, gc in (
        (10, 23, 5, 3, fl[3]),
        (17, 24, 6, 3, gn[3]),
        (22, 20, 4, 2, fl[4]),
        (12, 18, 4, 2, gn[4]),
    ):
        c.ellipse(gx, gy, rx, ry, gc)
    for bx, by in ((7, 21), (14, 25), (21, 25), (25, 19)):
        c.px(bx, by, gn[5])

    def draw_plume(x0: int, y0: int, x1: int, y1: int, width: float, gold_tip: bool) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        dx = (x1 - x0) / steps
        dy = (y1 - y0) / steps
        nx, ny = -dy, dx
        for i in range(steps + 1):
            t = i / steps
            px_f = x0 + (x1 - x0) * t
            py_f = y0 + (y1 - y0) * t
            if t < 0.18:
                # Bare golden quill calamus
                c.px(int(round(px_f)), int(round(py_f)), og[4])
                continue
            # Plume vane envelope with crisp barb notch at t ~ 0.62
            env = math.sin(math.pi * ((t - 0.15) / 0.85))
            if abs(t - 0.62) < 0.04:
                env *= 0.65
            hw = max(1, int(round(width * env)))
            for w_off in range(-hw, hw + 1):
                bx = int(round(px_f + nx * w_off))
                by = int(round(py_f + ny * w_off))
                if gold_tip and t > 0.78:
                    col = yl[5] if w_off <= 0 else og[4]
                else:
                    if w_off < 0:
                        col = wh[6]
                    elif w_off == 0:
                        col = yl[5]
                    elif w_off == 1:
                        col = wh[5]
                    else:
                        col = cw[3]
                c.px(bx, by, col)
            # Crisp central golden rachis spine
            c.px(int(round(px_f)), int(round(py_f)), og[5] if t < 0.7 else yl[5])

    # Three oversized overlapping griffin plumes at distinct sweeping angles
    draw_plume(5, 24, 24, 6, 3.2, True)
    draw_plume(4, 17, 26, 13, 2.8, True)
    draw_plume(9, 27, 27, 19, 2.6, False)

    c.outline_silhouette(sn[1])
    c.shadow_ellipse(17, 26, 11, 3, fl[1])
    # Glistening white & gold barb highlights after outline
    for sx, sy in ((18, 10), (22, 8), (21, 13), (19, 21)):
        c.px(sx, sy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. si-w03-nst-cag (2x3 = 32x48, Class A)
# Tall ornate brass dome aviary cage on marble stand with open perch door.
# ---------------------------------------------------------------------------
def make_nst_cag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cr = R["cream"]
    sn = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    cd = R["cedar"]
    gl = R["glass"]

    # 3/4 white-marble pedestal stand (x=7..24, y=31..45)
    # Bottom marble plinth (y=40..45)
    c.chamfer_rect(7, 40, 24, 44, 1, sn[3])
    c.chamfer_rect(8, 40, 23, 42, 1, wh[5])
    c.hline(9, 22, 40, wh[6])
    c.hline(8, 23, 43, cr[3])
    # Marble column (x=12..19, y=33..41)
    c.rect(12, 33, 19, 41, cr[3])
    c.rect(13, 33, 17, 41, wh[5])
    c.vline(13, 33, 40, wh[6])

    # Ornate golden-brass cage tray base (3/4 cylinder x=5..26, y=28..33)
    c.chamfer_rect(5, 28, 26, 33, 2, og[2])
    c.chamfer_rect(6, 28, 25, 31, 2, og[4])
    c.hline(8, 23, 28, yl[4])
    c.hline(6, 25, 32, ch[4])

    # Interior dark-airy backdrop & wooden swing perch inside dome (drawn before front bars)
    c.rect(7, 14, 24, 28, gl[1])
    c.ellipse(15.5, 14, 8.5, 6.5, gl[1])
    # Hanging swing ring & cedar perch bar inside cage
    c.vline(15, 9, 13, og[3])
    c.hline(11, 20, 17, cd[5])
    c.hline(11, 20, 18, cd[3])
    # Tiny turquoise water cup inside
    c.rect(8, 25, 10, 27, gl[5])

    # Brass dome arch silhouette & horizontal rings
    c.ellipse_ring(15.5, 14, 9.5, 7.5, og[4], steps=64)
    c.rect(6, 14, 25, 15, og[4])
    c.hline(7, 24, 14, yl[5])
    c.hline(6, 25, 21, og[3])
    # Vertical brass cage bars
    for bx in (6, 9, 12, 19, 22, 25):
        top_y = 14 - int(round(7.0 * math.sqrt(max(0.0, 1.0 - ((bx - 15.5) / 9.5) ** 2))))
        col_b = yl[5] if bx <= 12 else (og[4] if bx <= 19 else og[3])
        c.vline(bx, top_y, 28, col_b)

    # Open arched front doorway (x=13..18, y=19..28) with outward jutting landing perch!
    c.rect(13, 20, 18, 28, sn[0])
    c.hline(14, 17, 19, sn[0])
    c.frame(12, 19, 19, 28, og[5])
    # Swung-open brass lattice door leaf to the right (x=19..22, y=20..27)
    c.frame(19, 20, 22, 27, yl[4])
    # Outward cedar landing perch stick projecting toward viewer-left (x=10..16, y=27..29)
    c.hline(10, 16, 27, cd[5])
    c.hline(10, 16, 28, cd[3])

    # Top brass ring finial (x=14..17, y=3..7)
    c.ellipse_ring(15.5, 5, 2, 2, yl[5], steps=16)
    c.hline(14, 17, 7, og[5])

    c.outline_silhouette(sn[0])
    c.shadow_ellipse(17, 44, 10, 3, sn[1])
    c.px(11, 9, wh[6])
    c.px(14, 4, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. si-w03-nst-shl (2x2 = 32x32, Class B)
# Hatched sky-blue-and-cream speckled giant eggshell halves amid soft moss.
# ---------------------------------------------------------------------------
def make_nst_shl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ms = R["moss"]
    fl = R["foliage"]
    gn = R["green"]
    st = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    sn = R["stone"]

    # Soft mossy twig nest cushion base (y=15..28)
    c.ellipse(16, 22, 13, 6, ms[2])
    c.ellipse(11, 21, 7, 4, fl[3])
    c.ellipse(21, 22, 7, 4, ms[3])
    for tx0, ty0, tx1, ty1 in ((4, 24, 11, 26), (20, 26, 28, 24), (12, 26, 19, 27)):
        c.line(tx0, ty0, tx1, ty1, st[3])

    # Left upright hatched giant eggshell bottom-cup half (x=4..16, y=10..24)
    c.ellipse(10, 18, 6, 6, cw[3])
    c.ellipse(9, 18, 5, 5, wh[5])
    c.ellipse(8, 17, 3, 4, wh[6])
    # Hollow shaded cup interior at top with zig-zag cracked rim
    c.ellipse(10, 13, 5, 3, sn[2])
    c.ellipse(10, 14, 4, 2, cw[1])
    for zx, zy in ((5, 13), (7, 11), (9, 14), (11, 11), (13, 14), (15, 12)):
        c.px(zx, zy, wh[6])
        c.px(zx, zy + 1, wh[5])
    # Sky-blue & turquoise speckles on left shell
    for sx, sy, sc in ((7, 18, gl[5]), (8, 19, bl[4]), (11, 20, tl[4]), (13, 17, bl[4]), (9, 22, gl[4])):
        c.px(sx, sy, sc)

    # Right tilted giant eggshell cap half lying open (x=15..28, y=12..25)
    c.ellipse(21, 19, 6, 5, cw[3])
    c.ellipse(22, 18, 5, 4, wh[5])
    # Shaded hollow facing front-left
    c.ellipse(19, 19, 4, 3, sn[2])
    c.ellipse(19, 19, 3, 2, cw[2])
    # Zig-zag fracture rim along left side of right shell
    for zy, zx in ((15, 19), (16, 17), (17, 20), (18, 17), (19, 21), (20, 18), (21, 21), (22, 19)):
        c.px(zx, zy, wh[6])
    # Sky-blue spots on outer right dome
    for sx, sy, sc in ((23, 16, bl[4]), (24, 17, gl[5]), (25, 20, tl[4]), (22, 21, bl[3])):
        c.px(sx, sy, sc)

    # Tiny broken shell fragments scattered on moss
    c.rect(14, 24, 16, 25, wh[6])
    c.px(15, 24, gl[5])
    c.rect(6, 25, 7, 26, wh[5])

    c.outline_silhouette(fl[0])
    c.shadow_ellipse(17, 26, 12, 3, sn[1])
    return c


# ---------------------------------------------------------------------------
# 10. si-w03-nst-arc (3x3 = 48x48, Class A)
# Twisted sun-bleached branch archway decorated with hanging feathers and shiny shells.
# ---------------------------------------------------------------------------
def make_nst_arc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kn = R["kinari"]
    cd = R["cedar"]
    wd = R["wood"]
    bl = R["blue"]
    pk = R["pink"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    gl = R["glass"]
    ms = R["moss"]
    fl = R["foliage"]
    sn = R["stone"]

    # Twin mossy limestone & woven-twig base mounds (left x=4..15, right x=32..43, y=35..44)
    # Keep center passage x=16..31 completely open for walking under!
    for bx in (9, 38):
        c.ellipse(bx, 40, 6, 4, sn[3])
        c.ellipse(bx, 39, 5, 3, sn[5])
        c.ellipse(bx - 1, 41, 4, 2, ms[3])
        c.ellipse(bx + 2, 41, 3, 2, fl[4])

    # Twisted sun-bleached branch arch (two intertwined main boughs forming full arch)
    steps = 48
    for i in range(steps + 1):
        ang = math.pi * (1.0 - i / steps)  # pi (left) -> 0 (right)
        cx = 23.5 + 15.5 * math.cos(ang)
        # Tall arch rising from y=38 at bases up to y=7 at crown
        cy = 38.0 - 30.0 * math.sin(ang)
        twist = 1.6 * math.sin(i * 0.55)
        # Primary sun-bleached bough
        x_a = int(round(cx + twist * 0.5))
        y_a = int(round(cy + twist * 0.4))
        c.ellipse(x_a, y_a, 2, 2, kn[3])
        c.px(x_a - 1, y_a - 1, kn[5])
        c.px(x_a, y_a - 1, wh[5])
        # Secondary intertwined cedar bough
        x_b = int(round(cx - twist * 0.7))
        y_b = int(round(cy - twist * 0.5 + 1.2))
        c.ellipse(x_b, y_b, 1.5, 1.5, cd[3])
        c.px(x_b, y_b - 1, cd[5])

    # Gnarled branch spurs jutting outward from arch shoulders
    spurs = [
        (9, 25, 3, 21),
        (12, 16, 6, 11),
        (20, 8, 17, 3),
        (28, 8, 31, 3),
        (36, 16, 42, 11),
        (39, 25, 44, 21),
    ]
    for x0, y0, x1, y1 in spurs:
        c.line(x0, y0, x1, y1, kn[4])
        c.line(x0, y0 + 1, x1, y1 + 1, cd[3])

    # Wrapped sky-blue & pastel-pink ribbons along the upper arch
    for rx, ry, rcol, rhi in (
        (14, 14, pk[3], pk[5]),
        (23, 8, bl[4], bl[5]),
        (33, 14, pk[3], pk[5]),
    ):
        c.rect(rx - 1, ry - 1, rx + 1, ry + 1, rcol)
        c.px(rx - 1, ry - 1, rhi)
        # Trailing ribbon tails
        c.vline(rx - 1, ry + 2, ry + 6, rhi)
        c.vline(rx + 1, ry + 2, ry + 5, rcol)

    # Hanging feathers & iridescent cyan shells suspended inside upper arch (leaving lower doorway clear)
    # Left hanging plume + shell (x=17, y=11..19)
    c.vline(17, 11, 14, cd[4])
    c.vline(17, 15, 19, wh[6])
    c.vline(18, 15, 18, og[4])
    c.px(17, 19, yl[5])
    # Center iridescent cyan shell charm (x=24, y=10..16)
    c.vline(24, 10, 13, og[4])
    c.ellipse(24, 15, 2, 2, gl[4])
    c.px(23, 14, gl[6])
    # Right hanging plume (x=30, y=11..19)
    c.vline(30, 11, 14, cd[4])
    c.vline(30, 15, 19, bl[5])
    c.vline(29, 15, 18, wh[6])
    c.px(30, 19, og[5])

    c.outline_silhouette(wd[0])
    # Separate cast shadows under left and right bases
    c.shadow_ellipse(10, 43, 6, 2, sn[1])
    c.shadow_ellipse(39, 43, 6, 2, sn[1])
    # Shiny shell & feather gleams after outline
    c.px(24, 14, wh[6])
    c.px(17, 16, wh[6])
    c.px(29, 16, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-nst-grf", 4, 3, "B", make_nst_grf),
    ("si-w03-nst-egg", 3, 2, "B", make_nst_egg),
    ("si-w03-nst-prc", 3, 3, "A", make_nst_prc),
    ("si-w03-nst-tot", 2, 4, "A", make_nst_tot),
    ("si-w03-nst-fdr", 2, 3, "A", make_nst_fdr),
    ("si-w03-nst-hs1", 2, 3, "A", make_nst_hs1),
    ("si-w03-nst-fth", 2, 2, "B", make_nst_fth),
    ("si-w03-nst-cag", 2, 3, "A", make_nst_cag),
    ("si-w03-nst-shl", 2, 2, "B", make_nst_shl),
    ("si-w03-nst-arc", 3, 3, "A", make_nst_arc),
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
    cell_w, cell_h = 360, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Sky Island Aether Flora & Wild - Batch si03_b06 Griffin Nests & Totems (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 35, 48, 255),
            outline=(64, 82, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 90, 112, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 90, 112, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 128, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 62, 255), outline=(110, 136, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 206, 255))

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

    verify_against_catalog("si03_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
