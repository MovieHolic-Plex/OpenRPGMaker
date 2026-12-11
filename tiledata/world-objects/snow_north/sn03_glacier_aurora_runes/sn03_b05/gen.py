#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b05.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b05
Title: 빙하 동굴 종유빙·석순·얼어붙은 폭포 벽·얼음 난간 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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


def draw_stalagmite_cone(c: Canvas, cx: int, y_tip: int, y_base: int, base_hw: float) -> None:
    """Draw a ribbed translucent drip-ice stalagmite cone with top-left lighting."""
    gl = R["glass"]
    bl = R["blue"]
    cw = R["coolwhite"]
    h = max(1, y_base - y_tip)
    for y in range(y_tip, y_base + 1):
        t = (y - y_tip) / h
        # Slight drip-ring undulation
        rib = 0.45 * math.sin(t * math.pi * 6.0) * t
        hw = max(0.5, base_hw * (t ** 0.78) + rib)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel < 0.34:
                col = cw[5] if (y - y_tip) % 5 == 0 else gl[6]
            elif rel < 0.68:
                col = gl[4] if (y - y_tip) % 4 != 0 else gl[5]
            else:
                col = bl[3] if rel < 0.88 else bl[2]
            c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. sn-w03-cav-stm (2x3 = 32x48, Class A)
# Cluster of shimmering upward-pointing pale-cyan ice stalagmites on cavern rock.
# ---------------------------------------------------------------------------
def make_cav_stm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["stone"]
    wh = R["white"]
    gl = R["glass"]

    # Dark cavern rock & glazed melt-ice apron base (x=3..28, y=35..45)
    c.ellipse(15.5, 40.5, 12.5, 4.5, kr[1])
    c.ellipse(15.5, 39.5, 11.2, 3.8, st[2])
    c.ellipse(15.5, 39.0, 9.5, 2.8, gl[3])

    # Staggered cluster of 4 upward-pointing pale-cyan ice stalagmites
    draw_stalagmite_cone(c, 9, 14, 39, 3.8)
    draw_stalagmite_cone(c, 22, 17, 40, 3.6)
    draw_stalagmite_cone(c, 15, 4, 41, 4.8)
    draw_stalagmite_cone(c, 19, 25, 42, 2.8)

    # Frosted meltwater rings & snow pockets at base
    c.ellipse(10, 42, 5, 1.6, wh[5])
    c.ellipse(21, 42.5, 4.5, 1.5, gl[5])

    c.outline_silhouette(R["ink"][0])

    # Crisp wet-ice specular drip lines AFTER outlining
    c.vline(14, 7, 37, wh[6])
    c.vline(8, 17, 36, wh[6])
    c.vline(21, 20, 36, gl[6])
    c.px(15, 5, wh[6])
    c.px(9, 15, wh[6])
    c.px(18, 27, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-cav-pil (2x4 = 32x64, Class A)
# Massive hourglass-shaped fused translucent glacial ice column gleaming with light.
# ---------------------------------------------------------------------------
def make_cav_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Cavern floor rock & flared frozen base apron (x=3..28, y=50..60)
    c.ellipse(15.5, 56, 12.5, 4.2, kr[2])
    c.ellipse(15.5, 54.5, 11.5, 3.6, gl[4])

    # Cavern ceiling stone collar at top (x=3..28, y=3..9)
    c.ellipse(15.5, 6.5, 12.0, 3.5, kr[2])
    c.ellipse(15.5, 5.5, 10.5, 2.5, st[3])

    # Massive hourglass-shaped fused translucent glacial ice column (y=7..55)
    for y in range(7, 56):
        t = (y - 31.0) / 24.0  # -1 at top, 0 at waist (y=31), +1 at bottom
        hw = 5.2 + 5.6 * (t * t) + 0.35 * math.sin(y * 0.8)
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            # Fluted vertical melt ribs
            flute = int(rel * 5)
            if rel < 0.25:
                col = cw[5] if flute == 0 else gl[6]
            elif rel < 0.55:
                col = gl[5] if flute % 2 == 0 else gl[4]
            elif rel < 0.80:
                col = gl[3] if flute % 2 == 0 else bl[3]
            else:
                col = bl[2]
            c.px(x, y, col)

    # Secondary hanging icicle spurs flaring off upper ceiling root
    for ix, ilen in ((6, 11), (9, 14), (22, 13), (25, 10)):
        c.vline(ix, 8, 8 + ilen, gl[5] if ix < 15 else bl[3])
        c.vline(ix + (1 if ix < 15 else -1), 8, 8 + ilen - 3, gl[4])

    # Pooled frost rings at column foot
    c.ellipse(11, 57.5, 5.5, 1.8, wh[5])
    c.ellipse(20, 57.5, 5.5, 1.8, cw[4])
    c.hline(7, 15, 57, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Gleaming vertical light refractions & aurora core AFTER outlining
    c.vline(11, 10, 22, wh[6])
    c.vline(12, 21, 41, wh[6])
    c.vline(11, 40, 53, wh[6])
    c.vline(15, 14, 48, gl[6])
    for ay in (24, 30, 36):
        c.px(16, ay, fl[6])
        c.px(15, ay + 1, fl[5])
    c.px(6, 9, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-cav-rln (4x2 = 64x32, Class B)
# Ornate balustrade of carved snow-granite and crystalline blue ice balusters.
# ---------------------------------------------------------------------------
def make_cav_rln() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Bottom carved stone curb rail spanning balustrade (x=11..52, y=22..28)
    c.rect(11, 22, 52, 28, st[2])
    c.hline(11, 52, 22, cn[4])
    c.hline(11, 52, 23, cn[3])
    c.hline(11, 52, 27, st[1])

    # 6 sculpted hourglass crystalline blue-cyan ice balusters (y=12..22)
    for bx in (15, 22, 29, 35, 42, 49):
        # Hourglass crystal profile: wide top/bottom collars, narrow waist at y=17, wide belly at y=19
        for y, hw in ((12, 2), (13, 1), (14, 1), (15, 2), (16, 2), (17, 1), (18, 2), (19, 2), (20, 1), (21, 2)):
            c.hline(bx - hw, bx + hw, y, gl[4])
            c.px(bx - hw, y, gl[6])
            c.px(bx + hw, y, bl[3])

    # Top carved snow-granite handrail with 3/4 top plane (x=11..52, y=7..12)
    c.rect(11, 7, 52, 12, cn[3])
    c.rect(11, 7, 52, 9, cn[5])
    c.hline(11, 52, 12, st[1])
    # Snowdrifts & tiny hanging icicles along handrail
    c.hline(13, 30, 7, wh[6])
    c.hline(15, 27, 8, wh[5])
    c.hline(38, 49, 7, wh[6])
    for ix, ilen in ((19, 3), (26, 2), (40, 3), (46, 2)):
        c.vline(ix, 12, 12 + ilen, gl[5])

    # Left & Right heavy carved granite newel posts (x=3..12 and x=51..60, y=5..28)
    for nx in (3, 51):
        c.chamfer_rect(nx, 24, nx + 9, 29, 1, st[1])
        c.rect(nx + 1, 10, nx + 8, 27, cn[3])
        c.rect(nx + 1, 10, nx + 3, 27, cn[4])
        c.rect(nx + 7, 10, nx + 8, 27, st[2])
        # Recessed post panel
        c.rect(nx + 3, 14, nx + 6, 23, st[1])
        # 3/4 Square newel cap plane (y=5..10) dusted with snow
        c.chamfer_rect(nx, 5, nx + 9, 10, 1, cn[5])
        c.hline(nx + 1, nx + 7, 5, wh[6])
        c.hline(nx + 1, nx + 6, 6, wh[5])

    c.outline_silhouette(R["ink"][0])

    # Crystal baluster speculars & newel post cyan rune gems AFTER outlining
    for bx in (15, 22, 29, 35, 42, 49):
        c.vline(bx - 1, 14, 19, wh[6])
        c.px(bx, 16, cw[5])
    for nx in (3, 51):
        c.vline(nx + 4, 16, 20, fl[6])
        c.px(nx + 5, 18, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-cav-str (4x2 = 64x32, Class B, decal=True)
# Wide frosted granite temple stair treads edged with sparkling icicles.
# ---------------------------------------------------------------------------
def make_cav_str() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    fl = R["foliage"]

    # Ground-integrated 3-step frosted granite temple stairs (decal=True, x=2..61, y=2..29)
    steps = [
        (2, 7, 8, 10),    # Step 1 (top): tread y=2..7, riser y=8..10
        (11, 16, 17, 19), # Step 2 (mid): tread y=11..16, riser y=17..19
        (20, 25, 26, 29), # Step 3 (bot): tread y=20..25, riser y=26..29
    ]
    for idx, (ty0, ty1, ry0, ry1) in enumerate(steps):
        # Wide horizontal 3/4 stone tread plane
        c.rect(8, ty0, 55, ty1, cn[4])
        c.hline(8, 55, ty0, cn[5])
        c.hline(8, 55, ty1, cn[6])
        # Stone slab vertical joints across tread
        for jx in (19 + idx * 3, 32 - idx * 2, 44 + idx * 2):
            c.vline(jx, ty0, ty1, st[3])
        # Vertical stone riser shaded underneath nosing
        c.rect(8, ry0, 55, ry1, st[2])
        c.hline(8, 55, ry0, kr[2])

    # Flanking low carved stone cheek stringers on left (x=2..8) & right (x=55..61)
    for sx0 in (2, 55):
        c.rect(sx0, 2, sx0 + 6, 29, st[3])
        c.rect(sx0, 2, sx0 + 2, 29, cn[5])
        c.rect(sx0 + 5, 2, sx0 + 6, 29, st[1])
        c.hline(sx0 + 1, sx0 + 5, 11, st[2])
        c.hline(sx0 + 1, sx0 + 5, 20, st[2])
        # Snow patches on stringer steps
        c.hline(sx0 + 1, sx0 + 4, 2, wh[6])
        c.hline(sx0 + 1, sx0 + 4, 12, wh[5])

    # Soft snowdrifts banked in step corners
    c.ellipse(13, 6.5, 5, 1.5, wh[6])
    c.ellipse(49, 15.5, 5.5, 1.5, wh[5])
    c.ellipse(14, 24.5, 6, 1.5, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Sparkling translucent icicle teeth edging step nosings & stringer runes AFTER outlining
    icicle_specs = [
        (16, 8, 2), (18, 8, 1), (36, 8, 2), (39, 8, 3),
        (22, 17, 3), (25, 17, 2), (45, 17, 2),
        (19, 26, 2), (31, 26, 3), (34, 26, 2), (48, 26, 2),
    ]
    for ix, iy, ilen in icicle_specs:
        c.vline(ix, iy, min(29, iy + ilen - 1), gl[6])
        c.px(ix, iy, wh[6])
    # Tiny glowing temple step runes on stringer fronts
    c.px(5, 25, fl[6])
    c.px(58, 25, fl[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-cav-dor (4x4 = 64x64, Class A)
# Monumental frost-sealed Nordic double stone doors embossed with glowing rune circles.
# ---------------------------------------------------------------------------
def make_cav_dor() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Frosted temple threshold step at base (x=4..59, y=54..60)
    c.chamfer_rect(4, 54, 59, 60, 2, st[1])
    c.chamfer_rect(5, 53, 58, 58, 2, st[3])
    c.hline(7, 56, 53, cn[5])

    # Heavy Nordic stone door frame, side pilasters & 3/4 lintel cornice (x=5..58, y=4..56)
    # 3/4 Top lintel roof slab (y=4..10)
    c.chamfer_rect(4, 4, 59, 11, 2, cn[5])
    c.chamfer_rect(6, 4, 56, 8, 2, wh[5])
    c.hline(8, 54, 5, wh[6])
    # Carved lintel frieze (y=10..18)
    c.rect(5, 10, 58, 18, st[3])
    c.rect(10, 12, 53, 16, kr[2])
    # Left & Right heavy jamb pilasters (x=6..15 and x=48..57, y=18..55)
    for px0 in (6, 48):
        c.rect(px0, 18, px0 + 9, 55, st[3])
        c.rect(px0, 18, px0 + 2, 55, cn[4])
        c.rect(px0 + 7, 18, px0 + 9, 55, st[1])
        c.rect(px0 + 3, 22, px0 + 6, 51, kr[2])

    # Recessed monumental double stone door leaves (x=16..47, y=18..54)
    c.frame(15, 18, 48, 54, kr[1])
    # Left door leaf (x=16..31) & Right door leaf (x=32..47)
    c.rect(16, 19, 31, 53, st[2])
    c.rect(17, 20, 29, 52, st[3])
    c.rect(32, 19, 47, 53, st[2])
    c.rect(34, 20, 46, 52, st[3])
    # Central sealed door seam (x=31..32)
    c.vline(31, 19, 53, kr[0])
    c.vline(32, 19, 53, st[4])

    # Heavy wrought-iron hinge straps top & bottom on both leaves
    for hy in (23, 47):
        c.rect(16, hy, 25, hy + 2, sl[2])
        c.hline(16, 24, hy, sl[4])
        c.rect(38, hy, 47, hy + 2, sl[2])
        c.hline(39, 47, hy, sl[4])

    # Embossed stone seal wheel spanning central seam (cx=31.5, cy=35, r=9.5)
    c.ellipse(31.5, 35, 9.5, 9.5, cn[3])
    c.ellipse(31.5, 35, 7.5, 7.5, kr[1])
    c.vline(31, 25, 45, kr[1])

    # Diagonal translucent glacier-ice crust & icicles sealing the doors shut!
    c.poly([(16, 53), (27, 46), (37, 49), (47, 43), (47, 53)], gl[4])
    c.poly([(16, 53), (25, 48), (33, 51), (33, 53)], gl[6])
    for ix, ilen in ((18, 5), (22, 4), (31, 6), (41, 4), (45, 5)):
        c.vline(ix, 19, 19 + ilen, gl[5])
        c.px(ix, 19, wh[6])
    c.ellipse(12, 58, 6, 1.8, wh[5])
    c.ellipse(51, 58, 6, 1.8, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing rune circle on double-door seal, pilaster runes & frieze glyphs AFTER outlining
    c.ellipse_ring(31.5, 35, 6.2, 6.2, fl[5], steps=36)
    c.ellipse_ring(31.5, 35, 3.2, 3.2, tl[5], steps=20)
    c.px(31, 35, wh[6])
    c.px(32, 35, fl[6])
    for rx in (25, 38):
        c.px(rx, 35, wh[6])
    for py in (26, 35, 44):
        c.vline(10, py, py + 3, fl[5])
        c.vline(52, py, py + 3, fl[5])
        c.px(10, py + 1, wh[6])
        c.px(52, py + 1, wh[6])
    for fx in range(15, 50, 6):
        c.hline(fx, fx + 2, 14, tl[5])
        c.px(fx + 1, 14, fl[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-cav-brz (1x2 = 16x32, Class A, hang=True)
# Wrought-iron cavern sconce burning with a crisp icy-cyan witchlight flame.
# ---------------------------------------------------------------------------
def make_cav_brz() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    sl = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Wall-mounted wrought-iron backplate & bracket (hang=True, no floor base, x=4..11, y=13..27)
    c.chamfer_rect(5, 14, 10, 26, 1, sl[1])
    c.vline(6, 15, 25, sl[3])
    c.px(7, 23, sl[5])
    # Angled iron support strut & flared spiked sconce basket (x=3..12, y=14..21)
    c.line(7, 22, 10, 18, sl[3])
    c.poly([(3, 15), (12, 15), (10, 19), (5, 19)], sl[2])
    c.hline(3, 12, 15, sl[4])
    c.px(3, 14, sl[5])
    c.px(7, 14, sl[5])
    c.px(12, 14, sl[3])

    # Small hanging icicle dripping from bottom of iron wall plate (y=26..29)
    c.vline(8, 26, 29, gl[5])

    # Crisp icy-cyan witchlight flame burning in sconce basket (x=4..11, y=3..15)
    c.poly([(5, 14), (4, 10), (7, 6), (8, 3), (11, 8), (11, 12), (10, 14)], bl[3])
    c.poly([(6, 14), (5, 10), (8, 5), (10, 10), (9, 14)], gl[5])

    c.outline_silhouette(R["ink"][0])

    # Luminous aurora-cyan & white-hot witchlight flame core AFTER outlining
    c.poly([(6, 14), (7, 9), (8, 7), (9, 11), (9, 14)], fl[6])
    c.vline(7, 10, 14, wh[6])
    c.vline(8, 11, 14, wh[6])
    c.px(8, 5, gl[6])
    c.px(8, 27, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-cav-fnt (3x3 = 48x48, Class A)
# Tiered translucent blue icicle drapery frozen solidly down dark cavern rock.
# ---------------------------------------------------------------------------
def make_cav_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]

    # Dark jagged cavern rock cliff mass (x=4..43, y=4..44)
    c.poly([(8, 5), (38, 4), (43, 14), (42, 41), (34, 44), (10, 44), (4, 38), (5, 13)], kr[2])
    # 3/4 Upper cavern shelf lip & exposed dark rock flanks
    c.poly([(8, 5), (38, 4), (41, 10), (7, 11)], st[3])
    c.poly([(36, 10), (43, 14), (42, 41), (35, 42)], kr[1])
    # Glazed ice & snow cap along upper cliff rim (x=9..37, y=4..10)
    c.chamfer_rect(10, 5, 37, 9, 2, gl[5])
    c.hline(12, 34, 5, wh[6])

    # Three overlapping tiered curtains of frozen blue icicle drapery cascading down cliff
    tiers = [
        # (y_top, x_start, x_end, lengths)
        (8, 10, 37, [13, 16, 11, 18, 15, 19, 13, 17, 12]),
        (19, 9, 38, [14, 17, 12, 18, 15, 19, 14, 16, 13, 11]),
        (30, 11, 36, [12, 14, 11, 14, 13, 14, 12, 13]),
    ]
    for y_top, xs, xe, lens in tiers:
        n = len(lens)
        step = (xe - xs) / max(1, n - 1)
        for i, ilen in enumerate(lens):
            cx = int(round(xs + i * step))
            for dy in range(ilen):
                hw = 1 if dy < ilen - 3 else 0
                col_l = cw[5] if i < n // 2 else gl[5]
                col_r = gl[4] if i < n // 2 else bl[3]
                c.px(cx - hw, y_top + dy, col_l)
                c.px(cx, y_top + dy, col_r if hw > 0 else gl[5])
                if hw > 0:
                    c.px(cx + 1, y_top + dy, bl[2])

    # Frozen splash apron & snowdrifts at base of frozen cascade (y=40..45)
    c.ellipse(23.5, 42.5, 15.0, 2.5, gl[4])
    c.ellipse(14, 43, 6, 1.8, wh[5])
    c.ellipse(33, 43.5, 5.5, 1.6, cw[4])

    c.outline_silhouette(R["ink"][0])

    # Gleaming white vertical icicle highlights AFTER outlining
    for hx, hy0, hy1 in ((13, 9, 21), (19, 9, 24), (25, 9, 25), (15, 21, 34), (22, 21, 36), (29, 22, 34), (18, 32, 42), (25, 32, 42)):
        c.vline(hx, hy0, hy1, wh[6])
    c.hline(16, 30, 42, gl[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-cav-pol (3x2 = 48x32, Class B)
# Luminous shallow teal subterranean cavern pool ringed with sparkling frost crystals.
# ---------------------------------------------------------------------------
def make_cav_pol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["stone"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Irregular dark cavern rock basin rim in 3/4 view (x=3..44, y=6..28)
    c.ellipse(23.5, 18.5, 20.0, 9.5, kr[2])
    c.ellipse(23.5, 17.5, 19.0, 8.8, st[2])
    c.ellipse(22.0, 16.0, 17.5, 7.8, st[3])

    # Recessed 3/4 inner rock shelf wall along north/back rim + luminous teal water pool
    c.ellipse(23.5, 18.0, 15.5, 6.8, kr[1])
    c.ellipse(23.5, 19.2, 15.0, 5.8, tl[2])
    c.ellipse(23.5, 19.5, 12.2, 4.5, tl[4])
    c.ellipse(23.5, 19.8, 8.2, 2.8, fl[5])

    # Small sparkling frost-crystal clusters jutting from rocky rim
    crystals = [
        (7, 15, 5, 9, 9, 15),
        (9, 16, 9, 11, 11, 16),
        (38, 14, 41, 9, 41, 15),
        (36, 15, 37, 11, 39, 15),
        (15, 9, 14, 5, 17, 9),
    ]
    for x1, y1, tx, ty, x2, y2 in crystals:
        c.poly([(x1, y1), (tx, ty), (x2, y2)], gl[5] if tx < 25 else bl[3])
        c.line(x1, y1, tx, ty, wh[6])

    # Snow touches along front rock rim
    c.ellipse(12, 26, 5, 1.4, wh[5])
    c.ellipse(34, 26, 5, 1.4, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Radiant subterranean teal-emerald water shimmer & crystal glints AFTER outlining
    c.hline(19, 28, 19, fl[6])
    c.hline(21, 26, 20, wh[6])
    c.hline(13, 16, 20, tl[5])
    c.hline(31, 34, 19, fl[5])
    c.px(6, 11, wh[6])
    c.px(15, 7, wh[6])
    c.px(40, 11, gl[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-cav-msh (2x2 = 32x32, Class B)
# Cluster of glowing pale-cyan translucent winter cavern mushrooms on dark stone.
# ---------------------------------------------------------------------------
def make_cav_msh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["stone"]
    ms = R["moss"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Dark mossy/frosted cavern stone base (x=4..27, y=20..28)
    c.ellipse(15.5, 24.5, 11.5, 4.0, kr[2])
    c.ellipse(15.5, 23.5, 10.2, 3.2, ms[1])
    c.ellipse(11, 25.5, 4.5, 1.3, wh[4])

    # Helper for one translucent winter cavern mushroom (stem + gill underside + dome cap)
    mushrooms = [
        # (stem_x0, stem_y0, cap_cx, cap_cy, rx, ry)
        (12, 23, 12.0, 10.5, 6.5, 4.2),  # Tall hero mushroom left-center
        (20, 23, 21.5, 14.5, 5.2, 3.4),  # Medium mushroom right
        (8, 24, 7.5, 19.0, 3.8, 2.5),    # Small mushroom front-left
        (16, 25, 16.5, 20.5, 3.0, 2.0),  # Tiny foreground sprout center
    ]
    for sx, sy, cx, cy, rx, ry in mushrooms:
        # Curved pale-frost stem
        c.line(sx, sy, int(cx), int(cy + 1), cw[4])
        c.line(sx + 1, sy, int(cx) + 1, int(cy + 1), gl[4])
        # Glowing gill underside rim
        c.ellipse(cx, cy + 1.2, rx * 0.88, ry * 0.55, tl[3])
        # Translucent cyan-blue dome cap
        c.ellipse(cx, cy, rx, ry, bl[3])
        c.ellipse(cx - 0.5, cy - 0.4, rx * 0.85, ry * 0.82, gl[4])
        c.ellipse(cx - 1.2, cy - 0.8, rx * 0.55, ry * 0.55, gl[5])

    c.outline_silhouette(R["ink"][0])

    # Bioluminescent pale-cyan & emerald cap spots + gill glow AFTER outlining
    spots = [
        (10, 9, wh[6]), (13, 8, fl[6]), (15, 10, gl[6]), (9, 11, fl[5]),
        (20, 13, wh[6]), (23, 14, fl[6]), (19, 15, gl[6]),
        (7, 18, wh[6]), (9, 19, fl[6]),
        (16, 20, wh[6]),
    ]
    for px_x, px_y, col in spots:
        c.px(px_x, px_y, col)
    c.hline(10, 14, 13, fl[5])
    c.hline(20, 23, 17, fl[5])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-cav-chn (2x2 = 32x32, Class B)
# Heavy frost-rimed iron anchor ring and thick chain disappearing into solid ice.
# ---------------------------------------------------------------------------
def make_cav_chn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sl = R["steel"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]

    # Solid glacier ice & snow shelf base (x=3..28, y=14..28)
    c.poly([(5, 17), (18, 14), (28, 17), (28, 25), (20, 28), (6, 27), (3, 22)], gl[4])
    c.poly([(5, 17), (18, 14), (27, 17), (19, 21), (6, 21)], gl[5])
    c.poly([(19, 21), (28, 17), (28, 25), (20, 28)], bl[3])
    c.ellipse(9, 25.5, 5.5, 1.8, wh[5])

    # Heavy octagonal forged-iron anchor bollard stake driven into ice (x=7..15, y=5..20)
    c.rect(8, 7, 14, 20, sl[2])
    c.rect(8, 7, 10, 20, sl[4])
    c.rect(13, 7, 14, 20, sl[1])
    # 3/4 Forged cap head dusted with snow
    c.chamfer_rect(7, 5, 15, 8, 1, sl[4])
    c.hline(8, 13, 5, wh[6])

    # Heavy forged-iron anchor ring bolted to bollard front (cx=12, cy=13, r=4)
    c.ellipse_ring(12, 13, 4.0, 4.0, sl[2], steps=32)
    c.ellipse_ring(11.5, 12.5, 3.8, 3.8, sl[4], steps=32)

    # Thick interlocking iron chain links trailing down-right & submerging into solid ice
    links = [(15, 15), (18, 17), (21, 19), (24, 21)]
    for idx, (lx, ly) in enumerate(links):
        col_hi = sl[4] if idx < 3 else gl[3]  # Last link partially submerged beneath translucent ice!
        col_lo = sl[1] if idx < 3 else bl[3]
        c.frame(lx - 2, ly - 1, lx + 2, ly + 2, col_lo)
        c.hline(lx - 2, lx + 1, ly - 1, col_hi)
        c.px(lx - 2, ly, col_hi)

    # Translucent ice glaze overlapping the submerged last link (x=21..27, y=19..25)
    c.poly([(22, 19), (27, 18), (27, 24), (21, 25)], gl[4])
    c.line(22, 19, 26, 18, cw[5])

    c.outline_silhouette(R["ink"][0])

    # Frost rime & specular ice cracks around submerged chain AFTER outlining
    c.px(10, 9, wh[6])
    c.px(15, 14, wh[6])
    c.px(18, 16, cw[5])
    c.line(20, 21, 25, 19, wh[6])
    c.line(14, 22, 18, 24, gl[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-cav-stm", 2, 3, "Class A", make_cav_stm),
    ("sn-w03-cav-pil", 2, 4, "Class A", make_cav_pil),
    ("sn-w03-cav-rln", 4, 2, "Class B", make_cav_rln),
    ("sn-w03-cav-str", 4, 2, "Class B (decal)", make_cav_str),
    ("sn-w03-cav-dor", 4, 4, "Class A", make_cav_dor),
    ("sn-w03-cav-brz", 1, 2, "Class A (hang)", make_cav_brz),
    ("sn-w03-cav-fnt", 3, 3, "Class A", make_cav_fnt),
    ("sn-w03-cav-pol", 3, 2, "Class B", make_cav_pol),
    ("sn-w03-cav-msh", 2, 2, "Class B", make_cav_msh),
    ("sn-w03-cav-chn", 2, 2, "Class B", make_cav_chn),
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
    cell_w, cell_h = 336, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN03 Glacier Aurora Runes - Batch sn03_b05 Glacier Cavern Columns, Stairs & Doors (4x QA | snow-north.json)",
        fill=(228, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 32, 48, 255),
            outline=(58, 78, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 312
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (34, 46, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(44, 58, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 84, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 84, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(92, 118, 148, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 42, 60, 255), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 180, 206, 255))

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

    verify_against_catalog("sn03_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
