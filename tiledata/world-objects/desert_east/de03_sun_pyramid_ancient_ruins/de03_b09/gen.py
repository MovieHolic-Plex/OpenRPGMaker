#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b09.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b09
Title: 거대 모래벌레·용골 사막 백골 화석·풍화 기암·아치바위 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm sunlit top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
# 1. de-w03-bon-rib (5x3 = 80x48, Class A)
# Enormous sun-bleached colossal desert beast ribcage arching dramatically above dunes.
# ---------------------------------------------------------------------------
def make_bon_rib() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"][0]
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    ch = R["cha"]
    so = R["soil"]

    # Ground rib-shadow ribs & sand dune drifts along left/right bases (y=34..44)
    c.ellipse(40, 39, 34, 5, so[2])
    c.ellipse(22, 41, 16, 3.5, ch[5])
    c.ellipse(58, 41, 16, 3.5, ch[5])

    # Far-side (rear) shaded ribs curving into background sand (5 ribs)
    rib_specs = [
        (16, 12, 8, 35, 19, 39),
        (28, 10, 19, 36, 31, 41),
        (40, 9, 32, 36, 44, 42),
        (52, 10, 46, 36, 57, 41),
        (64, 13, 60, 35, 69, 39),
    ]
    for sx, sy, bx_rear, by_rear, _bx_front, _by_front in rib_specs:
        # Rear rib curving back-left/up
        mx = (sx + bx_rear) // 2 - 3
        my = (sy + by_rear) // 2 - 4
        c.thick_line(sx, sy, mx, my, 1, st[3])
        c.thick_line(mx, my, bx_rear, by_rear, 1, st[2])

    # Heavy segmented dorsal vertebral spine ridge running across top (x=12..68, y=8..15)
    for vx in range(13, 67, 6):
        vy = 9 + int(abs(vx - 40) * 0.12)
        c.chamfer_rect(vx, vy, vx + 5, vy + 5, 1, cr[4])
        c.hline(vx + 1, vx + 4, vy, cr[6])
        c.vline(vx + 5, vy + 1, vy + 4, st[3])
        # Dorsal neural spine fin jutting up
        c.poly([(vx + 2, vy), (vx + 3, vy - 4), (vx + 5, vy)], cr[5])

    # Near-side (front) monumental sun-bleached ribs arching boldly outward & down into front dunes!
    for sx, sy, _bx_rear, _by_rear, fx, fy in rib_specs:
        mx = fx + 3
        my = (sy + fy) // 2 - 3
        c.thick_line(sx + 1, sy + 2, mx, my, 2, cr[3])
        c.thick_line(mx, my, fx, fy, 2, cr[3])
        # Sunlit top-outer bone ridge highlight
        c.thick_line(sx + 1, sy + 1, mx, my - 1, 1, cr[5])
        c.line(sx + 1, sy + 1, mx, my - 1, cr[6])
        c.line(mx, my - 1, fx, fy - 1, cr[5])

    # Golden sand drifts banking over the buried rib tips at bottom (y=38..43)
    for dx in (9, 20, 32, 44, 57, 69):
        c.ellipse(dx, 40, 4.5, 2.0, ch[6])
        c.hline(dx - 2, dx + 2, 39, cr[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-bon-skl (4x3 = 64x48, Class A)
# Massive weathered horned desert dragon skull resting half-buried in golden sand.
# ---------------------------------------------------------------------------
def make_bon_skl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    ch = R["cha"]
    so = R["soil"]

    # Drifting golden sand mound swallowing lower jaw of colossal skull (y=31..43)
    c.ellipse(32, 38, 27, 6, ch[4])
    c.ellipse(31, 39, 24, 5, ch[5])
    c.ellipse(25, 40, 15, 3, cr[4])

    # Rear-left sweeping dragon horn (behind cranium, x=35..57, y=5..15)
    c.poly([(36, 12), (47, 6), (57, 5), (53, 10), (42, 15)], st[4])
    c.line(38, 10, 55, 6, cr[5])

    # Colossal sun-bleached 3/4 dragon cranium & elongated snout facing front-left (x=7..48, y=10..38)
    # Broad flat sunlit 3/4 skull roof plate (y=11..21, x=22..44)
    c.poly([(22, 16), (31, 10), (44, 12), (46, 20), (35, 23), (20, 22)], cr[5])
    c.hline(29, 41, 11, cr[6])
    # Snout bridge tapering forward-left (x=8..26, y=18..34)
    c.poly([(8, 29), (14, 22), (24, 16), (29, 24), (19, 34), (9, 34)], cr[4])
    c.poly([(10, 27), (16, 21), (24, 16), (25, 20), (14, 28)], cr[6])
    # Cheekbone & temporal arch on right (x=27..46, y=20..36)
    c.poly([(26, 23), (46, 20), (47, 32), (35, 37), (24, 34)], cr[3])
    c.poly([(37, 22), (46, 20), (47, 31), (39, 34)], st[4])

    # Cavernous dark eye orbit & nostril aperture
    c.poly([(25, 22), (33, 21), (34, 28), (27, 29)], R["kuro"][0])
    c.hline(26, 33, 29, cr[5])  # sunlit lower orbital rim!
    c.poly([(12, 28), (15, 26), (16, 29), (13, 30)], R["kuro"][0])

    # Massive Foreground curved dragon horn sweeping back-right (x=38..59, y=11..25)
    c.poly([(38, 16), (49, 13), (59, 15), (56, 20), (47, 21), (38, 22)], cr[4])
    c.line(39, 15, 57, 15, cr[6])
    # Horn growth ridges
    for hx in (42, 46, 50, 54):
        c.vline(hx, 15, 20, st[3])

    # Jagged upper dragon fangs protruding into the sand drift (x=10..28, y=32..39)
    for fx, fy in ((11, 34), (15, 35), (19, 35), (24, 35)):
        c.poly([(fx, fy), (fx + 2, fy), (fx + 1, fy + 4)], kn[5])

    # Skull suture cracks
    c.line(29, 12, 26, 18, st[3])
    c.line(35, 14, 38, 20, st[3])

    # Forefront sand drift overlapping snout base
    c.ellipse(19, 39, 10, 2.2, ch[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-bon-cml (3x2 = 48x32, Class B)
# Sun-bleached caravan beast skull and scattered ribs resting beside dry desert scrub.
# ---------------------------------------------------------------------------
def make_bon_cml() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    ch = R["cha"]
    ms = R["moss"]
    sw = R["straw"]

    # Soft ochre sand drift pad
    c.ellipse(23, 24, 19, 4, ch[4])
    c.ellipse(20, 24, 14, 3, ch[5])

    # Bleached camel skull on left (x=6..19, y=12..24)
    c.poly([(6, 21), (10, 15), (16, 13), (19, 17), (17, 22), (8, 23)], cr[5])
    c.hline(11, 16, 13, cr[6])
    c.rect(13, 16, 15, 18, R["kuro"][1])  # eye socket
    c.px(8, 20, R["kuro"][1])             # nasal opening
    c.hline(8, 13, 22, st[4])             # jaw teeth row

    # Scattered bleached caravan beast ribs & spine segments in center (x=20..33, y=13..25)
    c.hline(19, 31, 19, st[4])  # spine bar
    for rx in (21, 24, 27, 30):
        c.line(rx, 15, rx - 1, 23, cr[5])
        c.px(rx, 14, cr[6])
        c.px(rx + 1, 22, st[3])

    # Dry thorny desert scrub bush on right (x=33..43, y=10..24)
    c.line(37, 23, 35, 13, sw[2])
    c.line(37, 23, 38, 11, sw[3])
    c.line(37, 23, 42, 15, sw[2])
    c.line(36, 18, 33, 15, sw[3])
    for bx, by in ((35, 12), (38, 11), (41, 14), (34, 15), (40, 17), (37, 15)):
        c.rect(bx, by, bx + 1, by + 1, ms[3])
        c.px(bx, by, ms[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-bon-hod (3x4 = 48x64, Class A)
# Dramatic wind-eroded ochre sandstone desert hoodoo rock balancing broad flat cap.
# ---------------------------------------------------------------------------
def make_bon_hod() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    bk = R["brick"]
    ak = R["aka"]
    rt = R["rooftile"]
    ch = R["cha"]
    so = R["soil"]

    # Eroded red-ochre talus cone base (x=8..39, y=45..59)
    c.ellipse(24, 57, 17, 4, so[1])
    c.poly([(9, 57), (16, 45), (31, 45), (38, 57), (31, 59), (15, 59)], bk[3])
    c.poly([(11, 56), (17, 45), (24, 45), (22, 58)], ak[5])
    c.hline(14, 33, 51, bk[2])
    c.hline(12, 35, 55, ak[4])

    # Narrow wind-sculpted striated column neck (x=16..31, y=22..46)
    c.poly([(18, 46), (16, 35), (19, 27), (17, 22), (30, 22), (28, 28), (31, 36), (29, 46)], bk[3])
    # Sunlit left side of hoodoo neck
    c.poly([(18, 46), (16, 35), (19, 27), (18, 23), (23, 23), (23, 46)], ak[5])
    # Deep horizontal wind-eroded strata grooves across neck
    for sy, col in ((26, bk[1]), (30, rt[5]), (34, bk[2]), (38, ak[6]), (42, bk[2])):
        c.hline(17, 29, sy, col)
    # Deep cast shadow directly under overhanging caprock (y=22..25)
    c.rect(17, 22, 30, 25, bk[0])

    # Massive balancing flat-topped sandstone caprock (x=6..41, y=6..23)
    # 3/4 Sunlit flat plateau top surface (y=6..13)!
    c.poly([(11, 6), (36, 6), (41, 12), (34, 14), (12, 14), (6, 11)], ak[6])
    c.poly([(12, 7), (34, 7), (37, 11), (13, 12)], ak[7])
    # Thick layered cliff rim of caprock (y=13..22)
    c.poly([(6, 11), (12, 14), (34, 14), (41, 12), (39, 20), (32, 22), (14, 22), (8, 19)], bk[4])
    c.poly([(32, 14), (41, 12), (39, 20), (31, 22)], bk[2])  # shaded right overhang face
    c.hline(8, 38, 16, rt[5])
    c.hline(9, 37, 19, bk[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-bon-arc (4x3 = 64x48, Class A)
# Striated warm terracotta natural desert stone bridge arching over ochre gravel.
# ---------------------------------------------------------------------------
def make_bon_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    bk = R["brick"]
    ak = R["aka"]
    rt = R["rooftile"]
    ch = R["cha"]
    so = R["soil"]

    # Separate left & right gravel foot pads + soft cast bridge shadow in center
    c.ellipse(13, 42, 10, 3.5, so[2])
    c.ellipse(50, 42, 10, 3.5, so[2])
    c.ellipse(31, 42, 11, 2.2, ch[4])  # subtle dry gravel patch under arch

    # Left rock buttress pier (x=4..21, y=14..43)
    c.poly([(4, 41), (6, 23), (11, 12), (22, 14), (20, 27), (19, 42), (9, 43)], bk[3])
    c.poly([(5, 40), (7, 23), (11, 12), (16, 15), (14, 41)], ak[5])

    # Right rock buttress pier (x=42..59, y=14..43)
    c.poly([(44, 42), (43, 27), (41, 14), (52, 12), (57, 24), (59, 41), (52, 43)], bk[2])
    c.poly([(43, 27), (42, 15), (49, 13), (51, 41), (45, 41)], bk[4])

    # Arching natural stone bridge span across top (x=9..54, y=6..23)
    # 3/4 Sunlit flat-terraced top walkway plane (y=6..12)
    c.poly([(14, 7), (49, 7), (53, 12), (45, 13), (18, 13), (10, 12)], ak[6])
    c.hline(16, 47, 7, ak[7])
    # Front elevation of arch span & shaded underside vault (y=12..24)
    c.poly([(10, 12), (53, 12), (51, 21), (43, 25), (36, 19), (27, 19), (20, 25), (12, 21)], bk[4])
    # Shaded arch soffit (underside ceiling of stone bridge!)
    c.poly([(19, 25), (26, 18), (37, 18), (44, 25), (43, 22), (37, 17), (26, 17), (20, 22)], bk[1])

    # Striated horizontal terracotta/ochre sedimentary bands across whole formation
    for sy, col in ((15, rt[5]), (19, bk[2]), (26, ak[6]), (31, bk[2]), (36, rt[4])):
        for sx in range(5, 59):
            if c.buf[sy, sx, 3] == 255 and tuple(c.buf[sy, sx]) != bk[1]:
                c.px(sx, sy, col if sx < 48 else bk[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-bon-spi (3x4 = 48x64, Class A)
# Jagged layered red-and-ochre desert sandstone rock spires casting crisp shadows.
# ---------------------------------------------------------------------------
def make_bon_spi() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    bk = R["brick"]
    ak = R["aka"]
    rt = R["rooftile"]
    ch = R["cha"]
    so = R["soil"]

    c.ellipse(24, 57, 19, 4, so[2])
    c.ellipse(23, 58, 15, 2.5, ch[5])

    # Left secondary spire (x=5..19, y=19..57)
    c.poly([(5, 56), (7, 34), (12, 19), (16, 21), (19, 36), (18, 57)], bk[3])
    c.poly([(6, 56), (8, 34), (12, 19), (13, 56)], ak[5])
    c.poly([(10, 20), (15, 20), (14, 23), (9, 23)], ak[7])  # stepped ledge top

    # Right secondary spire (x=29..43, y=23..57)
    c.poly([(29, 57), (31, 35), (36, 23), (39, 25), (42, 40), (43, 56)], bk[2])
    c.poly([(30, 56), (32, 35), (36, 23), (36, 56)], bk[4])

    # Central towering layered desert pinnacle (x=14..33, y=5..58)
    c.poly([(14, 58), (16, 32), (19, 15), (23, 5), (27, 8), (30, 22), (33, 42), (32, 58)], bk[3])
    # Sunlit left-front facet of central spire
    c.poly([(15, 58), (17, 32), (19, 15), (23, 5), (24, 58)], ak[5])
    # 3/4 Stepped horizontal plateau shoulders along central spire
    for sy, x0, x1 in ((15, 19, 27), (27, 17, 30), (40, 15, 32)):
        c.hline(x0, (x0 + x1) // 2, sy, ak[7])
        c.hline((x0 + x1) // 2 + 1, x1, sy, rt[5])
        c.hline(x0, x1, sy + 1, bk[2])

    # Sedimentary strata stripes across all 3 spires
    for sy in (23, 33, 45, 52):
        for sx in range(5, 43):
            if c.buf[sy, sx, 3] == 255:
                c.px(sx, sy, rt[5] if sx < 25 else bk[1])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-bon-bld (3x2 = 48x32, Class B)
# Cluster of sun-warmed layered desert boulders partly drifted over by golden sand.
# ---------------------------------------------------------------------------
def make_bon_bld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    ch = R["cha"]
    ak = R["aka"]
    cr = R["cream"]
    so = R["soil"]

    c.ellipse(24, 25, 20, 4, so[2])

    # Main back-left rounded layered sandstone boulder (x=6..28, y=6..25)
    c.ellipse(17, 16, 11, 9, ch[3])
    c.ellipse(16, 14, 9, 7, ch[5])
    c.ellipse(14, 11, 6, 4, ak[6])
    c.hline(11, 20, 9, cr[5])
    c.hline(7, 26, 16, ch[2])  # horizontal stratum seam

    # Right medium desert boulder (x=25..42, y=10..25)
    c.ellipse(33, 18, 8.5, 7, ch[2])
    c.ellipse(32, 16, 6.5, 5, ch[5])
    c.ellipse(31, 14, 4, 2.5, ak[6])
    c.hline(26, 40, 19, ch[1])

    # Small front cobble & sweeping golden sand drift banking up over bases (y=19..27)
    c.ellipse(22, 22, 5, 3.5, ch[4])
    c.ellipse(21, 21, 3, 2, ch[6])
    # Windblown golden sand drift
    c.poly([(8, 25), (16, 21), (28, 23), (40, 22), (42, 26), (10, 27)], ch[6])
    c.hline(14, 25, 23, cr[4])
    c.hline(31, 39, 23, cr[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-bon-shp (5x3 = 80x48, Class A)
# Sun-bleached splintered ribs and tilted prow of an ancient sand-buried desert vessel.
# ---------------------------------------------------------------------------
def make_bon_shp() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    ch = R["cha"]
    tl = R["teal"]
    rd = R["red"]
    so = R["soil"]

    # Sweeping golden desert sand dunes swallowing the lower hull (y=32..44)
    c.ellipse(41, 38, 35, 6, so[2])
    c.ellipse(38, 39, 33, 5, ch[5])
    c.ellipse(26, 41, 18, 3.5, ch[6])
    c.ellipse(56, 40, 17, 3.5, ch[6])

    # Dark interior bilge shadow inside shattered hull cavity (x=18..64, y=24..37)
    c.poly([(16, 24), (44, 25), (65, 30), (62, 37), (20, 37)], wd[0])

    # Far-side (north) splintered hull ribs rising above back gunwale (x=24..64, y=17..28)
    for rx in range(25, 65, 6):
        ry_top = 18 + (rx - 25) // 8
        c.thick_line(rx, ry_top, rx + 2, 29, 1, wd[3])
        c.px(rx, ry_top, cd[5])

    # Snapped wooden mast tilted mid-ship with tattered sun-bleached canvas sail rag (x=37..51, y=7..33)
    c.thick_line(39, 8, 37, 34, 1, cd[4])
    c.line(38, 8, 36, 34, cr[4])
    # Splintered cross-yard & torn khaki canvas shred
    c.thick_line(31, 14, 49, 17, 1, wd[4])
    c.poly([(33, 15), (47, 17), (45, 24), (41, 21), (36, 25), (34, 19)], cr[4])
    c.hline(34, 46, 16, cr[5])

    # High tilted ancient Egyptian-style curved prow jutting skyward on LEFT (x=6..26, y=7..37)
    c.poly([(18, 37), (12, 24), (7, 11), (10, 7), (14, 11), (20, 23), (27, 36)], cd[4])
    c.line(10, 7, 7, 11, cr[5])
    c.line(8, 11, 14, 24, cd[6])
    # Faded painted turquoise & crimson solar eye motif on weathered prow!
    c.hline(13, 18, 22, tl[3])
    c.hline(14, 19, 24, rd[3])
    c.px(15, 21, cr[6])

    # Near-side (south) weathered strake planks & protruding broken hull ribs (x=18..70, y=24..39)
    c.poly([(17, 25), (45, 28), (70, 32), (66, 39), (20, 39)], fw[3])
    # Horizontal hull planking seams & sun-bleached wood grain
    c.line(18, 26, 69, 32, cd[5])
    c.line(19, 30, 67, 35, wd[2])
    c.line(20, 33, 65, 37, cd[4])
    # Gaping hull breach in middle revealing curved front ribs
    c.rect(41, 28, 52, 35, wd[1])
    for frx in (32, 38, 44, 50, 56, 62):
        c.vline(frx, 26, 37, cr[4])
        c.vline(frx + 1, 27, 37, wd[3])

    # Forefront windblown sand tongues lapping up over hull planks
    c.ellipse(31, 39, 9, 2.2, cr[4])
    c.ellipse(54, 39, 10, 2.2, ch[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. de-w03-bon-crn (2x3 = 32x48, Class A)
# Stacked flat desert sandstone trail cairn tied with a faded crimson cloth streamer.
# ---------------------------------------------------------------------------
def make_bon_crn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    ch = R["cha"]
    ak = R["aka"]
    cr = R["cream"]
    rd = R["red"]
    wd = R["wood"]
    so = R["soil"]

    c.ellipse(15, 43, 10, 3, so[2])
    c.ellipse(14, 43, 8, 2, ch[5])

    # 6 Balanced flat desert sandstone slabs tapering upward (y=15..42)
    slabs = [
        (15, 40, 9.0, 3.0, ch[4], ch[6]),
        (15, 35, 7.5, 2.8, ak[4], ak[6]),
        (14.5, 30, 6.2, 2.5, ch[4], cr[4]),
        (15, 25, 5.0, 2.2, ak[5], ak[7]),
        (14.5, 21, 3.8, 1.8, ch[5], cr[5]),
        (15, 17, 2.6, 1.5, ch[4], cr[5]),
    ]
    for cx, cy, rx, ry, body_col, top_col in slabs:
        c.ellipse(cx, cy + 1, rx, ry, ch[2])     # bottom rim shadow
        c.ellipse(cx, cy, rx, ry, body_col)       # front stone thickness
        c.ellipse(cx - 0.5, cy - 0.8, rx - 0.8, max(1.0, ry - 0.7), top_col)  # sunlit 3/4 top face!

    # Weathered stick wedged at top of cairn flying a faded crimson wayfinder cloth streamer!
    c.vline(15, 7, 16, wd[4])
    c.px(15, 6, cr[5])
    # Fluttering crimson cloth streamer blowing right (x=15..27, y=8..14)
    c.poly([(15, 8), (22, 9), (27, 12), (23, 14), (19, 12), (15, 12)], rd[3])
    c.hline(16, 21, 9, rd[4])
    c.px(26, 12, rd[2])
    c.px(25, 10, rd[4])  # tattered ribbon tail 2

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-bon-den (4x3 = 64x48, Class A)
# Shadowed ochre sandstone rock overhang cave littered with scattered small bones.
# ---------------------------------------------------------------------------
def make_bon_den() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    ch = R["cha"]
    ak = R["aka"]
    bk = R["brick"]
    cr = R["cream"]
    kr = R["kuro"]
    so = R["soil"]

    # Sandy threshold apron in front of den mouth (y=36..44)
    c.ellipse(32, 40, 27, 5, so[2])
    c.ellipse(32, 41, 22, 4, ch[5])

    # Massive terraced 3/4 sandstone rock outcrop (x=4..59, y=6..41)
    c.poly([(4, 38), (7, 20), (15, 9), (32, 6), (48, 9), (57, 20), (59, 38), (51, 41), (11, 41)], ch[3])
    # Broad sunlit 3/4 upper rock shelf terraces (y=6..21)
    c.poly([(15, 9), (32, 6), (47, 9), (44, 16), (17, 16)], ch[6])
    c.poly([(18, 9), (32, 7), (42, 9), (39, 13), (20, 13)], cr[4])
    # Left & right rock shoulders flanking cave overhang
    c.poly([(7, 20), (17, 16), (20, 24), (15, 39), (6, 38)], ak[5])
    c.poly([(44, 16), (57, 20), (58, 38), (48, 39), (43, 24)], bk[3])
    # Stepped rock overhang brow ledge above cave mouth (y=17..23)
    c.poly([(16, 18), (47, 18), (49, 23), (14, 23)], ch[4])
    c.hline(17, 46, 18, ak[6])

    # Deep pitch-dark shadowed beast/scorpion cave mouth under overhang (x=16..47, y=23..40)
    c.poly([(16, 39), (18, 26), (26, 22), (38, 22), (45, 26), (47, 39)], kr[0])
    c.poly([(18, 26), (26, 22), (38, 22), (45, 26), (43, 28), (20, 28)], bk[0])  # upper throat shadow

    # Scattered sun-bleached prey bones & tiny skull littering cave threshold (y=37..43)
    # Small horned desert prey skull at left of mouth
    c.rect(19, 38, 22, 40, cr[5])
    c.px(19, 38, cr[6])
    c.px(21, 39, kr[1])
    # Rib & femur bones scattered across sandy mouth
    c.line(27, 39, 31, 41, cr[5])
    c.px(27, 39, cr[6])
    c.line(35, 41, 39, 39, cr[4])
    c.px(39, 39, cr[6])
    c.hline(42, 45, 41, cr[5])

    c.outline_silhouette(ink)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-bon-rib", 5, 3, "Class A", make_bon_rib),
    ("de-w03-bon-skl", 4, 3, "Class A", make_bon_skl),
    ("de-w03-bon-cml", 3, 2, "Class B", make_bon_cml),
    ("de-w03-bon-hod", 3, 4, "Class A", make_bon_hod),
    ("de-w03-bon-arc", 4, 3, "Class A", make_bon_arc),
    ("de-w03-bon-spi", 3, 4, "Class A", make_bon_spi),
    ("de-w03-bon-bld", 3, 2, "Class B", make_bon_bld),
    ("de-w03-bon-shp", 5, 3, "Class A", make_bon_shp),
    ("de-w03-bon-crn", 2, 3, "Class A", make_bon_crn),
    ("de-w03-bon-den", 4, 3, "Class A", make_bon_den),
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
    cell_w, cell_h = 360, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b09 Wyrm Fossils, Hoodoos & Canyon Rocks (4x QA | fable-city.json)",
        fill=(244, 234, 214, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(38, 31, 38, 255),
            outline=(86, 72, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(66, 56, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 48, 255), outline=(124, 108, 112, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 170, 162, 255))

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

    verify_against_catalog("de03_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
