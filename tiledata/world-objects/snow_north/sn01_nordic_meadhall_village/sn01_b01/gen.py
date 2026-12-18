#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b01.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b01
Title: 족장 롱하우스 옥좌·연회 장탁·용머리 조각 의자 (10)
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


# ---------------------------------------------------------------------------
# 1. sn-w01-hll-thr (3x3 = 48x48, Class A)
# High-backed dark cedar jarl throne with carved Nordic dragon-head finials and thick wolf-fur drape.
# ---------------------------------------------------------------------------
def make_hll_thr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    st = R["stone"]
    sl = R["steel"]
    ib = R["ibushi"]
    wh = R["white"]

    # Stepped Nordic granite & iron-strapped dais (y=36..44)
    c.chamfer_rect(5, 36, 42, 44, 2, st[1])
    c.chamfer_rect(6, 36, 41, 41, 2, st[3])
    c.hline(8, 39, 36, st[5])
    c.hline(7, 40, 37, st[4])
    c.hline(6, 41, 42, st[2])
    c.hline(6, 41, 43, st[0])
    for gx in (13, 24, 34):
        c.vline(gx, 37, 43, st[0])
        c.px(gx + 1, 38, st[5])

    # Heavy dark-cedar throne box base & carved front apron (y=26..40)
    c.rect(11, 26, 36, 39, dw[1])
    c.rect(12, 27, 35, 37, dw[3])
    c.rect(14, 31, 33, 36, dw[2])
    # Golden knotwork inlay along lower throne apron
    for kx in range(15, 33, 3):
        c.px(kx, 33, ch[5])
        c.px(kx + 1, 34, ch[6])
        c.px(kx + 2, 33, ch[4])

    # Tall backrest slab & carved knotwork frame (y=5..27)
    c.rect(12, 6, 35, 27, dw[1])
    c.rect(13, 7, 34, 26, wd[2])
    c.hline(14, 33, 6, cd[4])  # top-left lit crest rail
    # Crimson wool padded back panel
    c.rect(16, 10, 31, 23, mp[2])
    c.rect(17, 11, 30, 22, rd[2])
    c.hline(17, 29, 11, rd[4])
    # Golden rune & diamond weave on crimson backrest
    for ry in (13, 17):
        c.px(23, ry, ch[6])
        c.px(24, ry, og[4])
        c.px(22, ry + 1, ch[5])
        c.px(25, ry + 1, ch[5])
        c.px(23, ry + 2, ch[4])
        c.px(24, ry + 2, ch[4])
    # Side vertical posts with Urnes knotwork carving
    for px0, lit in ((12, True), (33, False)):
        c.rect(px0, 5, px0 + 2, 27, dw[2] if not lit else wd[3])
        c.vline(px0, 5, 26, cd[3] if lit else dw[3])
        for ky in range(8, 24, 3):
            c.px(px0 + 1, ky, ch[6] if lit else ch[5])
            c.px(px0 + 1, ky + 1, ch[4])

    # Twin carved Nordic dragon-head finials curving outward at top corners!
    # Left dragon head (x=5..13, y=2..11)
    c.poly([(13, 8), (9, 4), (5, 5), (5, 8), (9, 10), (13, 11)], wd[3])
    c.hline(6, 10, 4, cd[4])  # lit snout ridge
    c.line(10, 4, 12, 2, ch[6])  # swept horn
    c.px(5, 7, dw[0])  # open jaw cleft
    c.px(6, 8, wh[5])  # fang
    c.px(8, 6, og[5])  # glowing amber eye
    c.px(10, 7, ch[5])  # cheek spiral

    # Right dragon head (x=34..42, y=2..11)
    c.poly([(34, 8), (38, 4), (42, 5), (42, 8), (38, 10), (34, 11)], wd[2])
    c.hline(37, 41, 4, cd[3])
    c.line(37, 4, 35, 2, ch[5])  # swept horn
    c.px(42, 7, dw[0])
    c.px(41, 8, wh[5])
    c.px(39, 6, og[5])  # glowing amber eye
    c.px(37, 7, ch[4])

    # Visible 3/4 horizontal seat plane (y=23..29) + thick silver-grey wolf-fur pelt drape
    c.rect(12, 23, 35, 29, wd[3])
    # Shaggy wolf-fur pelt cascading from lower back over seat and front apron (y=18..34)
    c.chamfer_rect(14, 19, 33, 31, 2, ib[3])
    c.chamfer_rect(15, 20, 32, 29, 2, ib[5])
    c.chamfer_rect(17, 22, 30, 27, 1, ib[6])
    c.hline(17, 28, 22, wh[5])  # frosty silver fur sheen
    # Shaggy hanging wolf-fur tail & paws/tufts over front edge
    for fx, fy in ((15, 31), (18, 32), (21, 33), (24, 34), (27, 32), (30, 31)):
        c.vline(fx, 29, fy, ib[4])
        c.px(fx + 1, fy - 1, ib[6])
        c.px(fx, fy + 1, ib[2])
    # Fur texture flecks
    for fx, fy in ((18, 24), (22, 23), (26, 25), (29, 24), (20, 27), (25, 27)):
        c.px(fx, fy, ib[2])
        c.px(fx + 1, fy, wh[6])

    # Chunky carved cedar armrests & front pillar legs (left x=8..13, right x=34..39)
    for lx, lit in ((8, True), (34, False)):
        # Top plane of armrest (y=20..24)
        c.rect(lx, 20, lx + 5, 24, cd[4] if lit else cd[2])
        c.hline(lx, lx + 5, 20, cd[5] if lit else cd[3])
        c.hline(lx, lx + 5, 24, wd[2])
        # Front pillar leg (y=25..40)
        c.rect(lx + 1, 25, lx + 4, 40, wd[3] if lit else wd[1])
        c.vline(lx + 1, 25, 39, cd[3] if lit else wd[2])
        # Forged steel strap & golden boss on armrest front
        c.hline(lx + 1, lx + 4, 26, sl[3])
        c.hline(lx + 1, lx + 4, 37, sl[2])
        c.px(lx + 2, 22, og[4])
        c.px(lx + 2, 31, ch[6])
        c.px(lx + 3, 32, ch[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 40, 45, 45, ink[1])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-hll-tbl (5x2 = 80x32, Class B)
# Long heavy spruce banquet table laid with pewter platters, roast meats, and carved drinking horns.
# ---------------------------------------------------------------------------
def make_hll_tbl() -> Canvas:
    c = Canvas(5, 2)  # 80x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    ak = R["aka"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    sl = R["steel"]
    ib = R["ibushi"]
    cr = R["cream"]
    wh = R["white"]
    md = R["midori"]

    # Sturdy trestle legs & lower stretcher beam (y=18..29)
    c.rect(10, 24, 69, 26, dw[2])
    c.hline(10, 69, 24, wd[3])
    for lx in (8, 37, 66):
        c.rect(lx, 18, lx + 5, 29, dw[1])
        c.rect(lx + 1, 19, lx + 4, 28, wd[2])
        c.vline(lx + 1, 19, 28, fw[3])
        # Iron reinforcement bracket & bolt
        c.hline(lx, lx + 5, 21, sl[2])
        c.px(lx + 2, 21, sl[5])
        c.hline(lx, lx + 5, 28, dw[0])

    # Thick 3/4 horizontal tabletop plane (x=3..76, y=5..17)
    c.chamfer_rect(3, 5, 76, 17, 1, fw[3])
    c.hline(4, 75, 5, fw[5])  # top-left bright bevel
    c.vline(3, 6, 16, fw[4])
    # Horizontal spruce plank seams & woodgrain
    for py in (9, 13):
        c.hline(4, 75, py, fw[1])
        c.hline(4, 74, py + 1, fw[4])
    for px_peg in (6, 73):
        for py_peg in (7, 11, 15):
            c.px(px_peg, py_peg, dw[2])
    # Subtle woodgrain streaks
    for gx, gy in ((16, 7), (28, 11), (50, 7), (62, 15), (22, 15)):
        c.hline(gx, gx + 4, gy, fw[2])

    # Front carved table apron / fascia (x=3..76, y=17..20)
    c.rect(3, 17, 76, 20, dw[2])
    c.hline(4, 75, 17, fw[2])
    c.hline(3, 76, 20, dw[0])
    # Iron corner straps
    for cx0 in (4, 72):
        c.rect(cx0, 16, cx0 + 3, 20, sl[2])
        c.px(cx0 + 1, 18, sl[5])
    # Carved golden Norse knotwork band along apron
    for kx in range(10, 70, 4):
        c.px(kx, 18, ch[5])
        c.px(kx + 1, 19, ch[6])
        c.px(kx + 2, 18, ch[4])

    # --- Banquet Feast Spread on Tabletop ---
    # 1) Center large pewter platter with roast boar haunch (x=31..48, y=6..15)
    c.ellipse(39.5, 11.5, 8.5, 4.0, ib[2])
    c.ellipse(39.5, 11.0, 7.5, 3.2, ib[5])
    c.hline(34, 45, 9, ib[7])
    # Glazed roast meat haunch + white bone ends + herb sprig
    c.ellipse(39.5, 10.2, 5.5, 2.6, ak[3])
    c.ellipse(39.0, 9.6, 4.2, 1.8, ak[5])
    c.hline(37, 41, 9, ch[6])
    c.hline(32, 34, 10, cr[6])  # left bone
    c.px(32, 9, cr[5])
    c.hline(45, 46, 10, cr[6])  # right bone
    c.px(36, 12, md[5])
    c.px(42, 12, md[4])

    # 2) Left pewter tray with golden loaves & butter crock (x=10..21, y=7..14)
    c.ellipse(15.5, 11.0, 5.0, 2.8, ib[3])
    c.ellipse(15.5, 10.7, 4.0, 2.1, ib[5])
    # Two crusty golden bread loaves
    c.ellipse(14.0, 10.0, 2.2, 1.5, ch[5])
    c.px(14, 9, ch[7])
    c.ellipse(17.5, 10.8, 2.0, 1.4, ch[4])
    c.px(17, 10, ch[6])

    # 3) Foaming pewter mead tankards (x=23..27, y=6..13 and x=51..55, y=8..15)
    for tx, ty in ((24, 7), (52, 8)):
        c.rect(tx, ty + 1, tx + 3, ty + 5, ib[3])
        c.vline(tx + 1, ty + 1, ty + 5, ib[6])
        c.vline(tx + 4, ty + 2, ty + 4, ib[2])  # mug handle
        c.hline(tx, tx + 3, ty, wh[6])  # foaming mead head
        c.px(tx + 1, ty + 1, cr[5])

    # 4) Right pewter dish with smoked salmon / berry sauce (x=58..67, y=9..15)
    c.ellipse(62.5, 12.0, 4.5, 2.4, ib[3])
    c.ellipse(62.5, 11.7, 3.5, 1.7, ib[5])
    c.hline(60, 64, 11, rd[4])
    c.hline(61, 65, 12, og[4])
    c.px(62, 11, cr[6])

    # 5) Carved brass-rimmed drinking horn on tabletop (x=66..73, y=5..10)
    c.poly([(66, 7), (70, 6), (73, 8), (72, 10), (69, 9), (66, 8)], yl[4])
    c.vline(66, 6, 8, og[4])  # brass mouth rim
    c.px(67, 7, og[5])
    c.px(73, 9, dw[1])  # dark horn tip

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 72, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-hll-bnc (3x1 = 48x16, Class B)
# Sturdy hewn-timber feast bench lined with folded silver-grey sheepskin pelts.
# ---------------------------------------------------------------------------
def make_hll_bnc() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    sl = R["steel"]
    ib = R["ibushi"]
    cr = R["cream"]
    wh = R["white"]

    # Bench trestle legs & lower stretcher (y=9..14)
    c.hline(8, 39, 12, dw[2])
    for lx in (6, 22, 38):
        c.rect(lx, 9, lx + 3, 14, dw[1])
        c.vline(lx + 1, 9, 13, wd[3])
        c.px(lx + 1, 11, sl[4])

    # Hewn spruce bench seat top plane (x=3..44, y=2..8) + front edge (y=8..10)
    c.chamfer_rect(3, 2, 44, 8, 1, fw[3])
    c.hline(4, 43, 2, fw[5])
    c.hline(4, 43, 5, fw[2])  # plank seam
    c.rect(3, 8, 44, 9, dw[2])
    # Iron corner bands
    for bx in (4, 42):
        c.vline(bx, 2, 9, sl[3])
        c.px(bx, 4, sl[5])

    # Two thick folded silver-grey & cream sheepskin pelts draped across bench
    # Left silver-grey pelt (x=8..22, y=2..10)
    c.chamfer_rect(8, 2, 22, 9, 1, ib[4])
    c.chamfer_rect(9, 2, 21, 7, 1, ib[6])
    c.hline(10, 19, 3, wh[5])
    for fx in (9, 12, 15, 18, 21):
        c.px(fx, 10, ib[3])
        c.px(fx + 1, 5, ib[3])

    # Right cream fleece pelt (x=25..39, y=2..10)
    c.chamfer_rect(25, 2, 39, 9, 1, cr[3])
    c.chamfer_rect(26, 2, 38, 7, 1, cr[5])
    c.hline(27, 36, 3, wh[6])
    for fx in (26, 29, 32, 35, 38):
        c.px(fx, 10, cr[2])
        c.px(fx + 1, 5, cr[2])

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-hll-chr (2x2 = 32x32, Class B)
# Heavy knotwork-carved wooden armchair padded with red wool and pale fur.
# ---------------------------------------------------------------------------
def make_hll_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    wh = R["white"]
    sl = R["steel"]

    # Rear & front legs + side stretchers (y=19..29)
    c.hline(8, 23, 25, dw[2])
    for lx, lit in ((6, True), (22, False)):
        c.rect(lx, 18, lx + 3, 29, dw[1])
        c.vline(lx + 1, 18, 28, wd[3] if lit else wd[2])
        c.hline(lx, lx + 3, 27, sl[2])

    # Carved backrest frame & red wool panel (x=7..24, y=3..17)
    c.rect(7, 4, 24, 17, dw[1])
    c.rect(8, 5, 23, 16, wd[3])
    c.hline(8, 23, 4, cd[4])
    # Turned dragon-knob post finials
    for fx in (7, 23):
        c.rect(fx, 2, fx + 1, 4, ch[5])
        c.px(fx, 2, ch[7])
    # Red wool back cushion with golden rune stitch
    c.rect(10, 7, 21, 14, mp[2])
    c.rect(11, 8, 20, 13, rd[3])
    c.hline(11, 19, 8, rd[4])
    c.px(15, 10, ch[6])
    c.px(16, 10, ch[6])
    c.px(14, 11, ch[5])
    c.px(17, 11, ch[5])

    # 3/4 Seat plane padded with crimson wool + pale fur trim (y=15..22)
    c.rect(8, 15, 23, 21, wd[2])
    c.rect(9, 15, 22, 19, rd[2])
    c.hline(10, 21, 16, rd[4])
    # Fluffy pale fur trim along front cushion edge
    c.hline(9, 22, 19, cr[5])
    c.hline(10, 21, 20, wh[5])
    for fx in (10, 13, 16, 19, 21):
        c.px(fx, 21, cr[3])
    # Carved knotwork front seat rail
    c.hline(9, 22, 22, dw[2])
    for kx in range(10, 22, 3):
        c.px(kx, 22, ch[5])

    # Heavy sculpted armrests (x=5..9 and x=22..26, y=13..20)
    for ax, lit in ((5, True), (22, False)):
        c.rect(ax, 13, ax + 4, 16, cd[4] if lit else cd[2])
        c.hline(ax, ax + 4, 13, cd[5] if lit else cd[3])
        c.rect(ax + 1, 16, ax + 3, 20, wd[2])
        c.px(ax + 2, 15, ch[6])  # brass scroll stud

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 24, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-hll-tap (3x3 = 48x48, Class A, hang=True)
# Woven crimson-and-gold Nordic wall tapestry depicting a sea serpent and rune border.
# ---------------------------------------------------------------------------
def make_hll_tap() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    sl = R["steel"]
    kr = R["kuro"]
    mp = R["maple"]
    rd = R["red"]
    nv = R["navy"]
    bl = R["blue"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]

    # Forged iron wall hanging bar & spear finials (y=3..6, no floor shadow for hang=True)
    c.rect(4, 4, 43, 5, kr[2])
    c.hline(5, 42, 4, sl[5])
    # Left & right wrought-iron finials & wall brackets
    for bx in (3, 42):
        c.rect(bx, 3, bx + 2, 6, sl[3])
        c.px(bx + 1, 3, sl[6])
    for lx in range(9, 40, 6):
        c.vline(lx, 4, 7, ch[5])  # golden hanging loops

    # Main woven tapestry cloth body (x=7..40, y=7..41)
    c.rect(7, 7, 40, 40, nv[1])
    # Left shading vs right deeper fold
    c.rect(8, 8, 39, 39, ch[5])  # outer golden border line
    c.rect(9, 9, 38, 38, nv[1])  # dark navy rune border track

    # Woven golden runes along top, bottom, left, right border tracks
    for rx in range(11, 37, 3):
        c.px(rx, 10, ch[7])
        c.px(rx + 1, 10, og[4])
        c.px(rx, 37, ch[6])
        c.px(rx + 1, 37, og[4])
    for ry in range(12, 36, 3):
        c.px(10, ry, ch[7])
        c.px(10, ry + 1, og[4])
        c.px(37, ry, ch[5])
        c.px(37, ry + 1, og[3])

    # Inner crimson wool field (x=12..35, y=12..35) with subtle vertical weave folds
    c.rect(12, 12, 35, 35, mp[2])
    c.rect(13, 13, 34, 34, rd[2])
    for vx in (15, 22, 29):
        c.vline(vx, 13, 34, rd[3])
    for vx in (18, 26, 33):
        c.vline(vx, 13, 34, mp[1])
    c.frame(12, 12, 35, 35, ch[5])

    # Stylized Nordic fjord waves at lower field (y=29..34)
    for wx in range(13, 34, 5):
        c.hline(wx, min(34, wx + 3), 32, bl[3])
        c.hline(wx + 1, min(34, wx + 3), 31, bl[5])
        c.px(wx + 2, 30, cr[5])
    c.hline(13, 34, 33, bl[2])
    c.hline(13, 34, 34, nv[2])

    # Woven Jormungandr golden sea-serpent coiled in S-curve across crimson field!
    serpent_pts = [
        (16, 29), (15, 25), (17, 21), (21, 20), (25, 23),
        (29, 25), (32, 22), (31, 17), (27, 15), (22, 16),
    ]
    for i in range(len(serpent_pts) - 1):
        x0, y0 = serpent_pts[i]
        x1, y1 = serpent_pts[i + 1]
        c.thick_line(x0, y0, x1, y1, 1, ch[4])
        c.line(x0, y0, x1, y1, ch[7])
    # Serpent head & open jaws facing left at (18..23, 14..18)
    c.rect(18, 15, 22, 17, ch[6])
    c.hline(16, 19, 15, ch[7])  # upper jaw
    c.hline(17, 19, 18, ch[5])  # lower jaw
    c.px(20, 14, og[5])  # head crest
    c.px(21, 14, og[4])
    c.px(19, 16, rd[5])  # fiery eye
    c.px(16, 16, cr[6])  # fang
    # Dorsal fin spines along serpent coil
    for sx, sy in ((15, 23), (19, 19), (26, 21), (32, 19), (29, 14)):
        c.px(sx, sy, og[5])

    # Bottom decorative scalloped hem & hanging golden-crimson tassels (y=40..45)
    for tx in range(8, 40, 3):
        c.vline(tx, 40, 44, ch[6])
        c.vline(tx + 1, 40, 43, rd[3])
        c.px(tx, 45, og[4])

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-hll-shd (3x2 = 48x32, Class B, hang=True)
# Pair of painted red-and-blue wooden round shields crossed behind iron axes on wall.
# ---------------------------------------------------------------------------
def make_hll_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    sl = R["steel"]
    rd = R["red"]
    bl = R["blue"]
    cr = R["cream"]
    og = R["orange"]

    # Dark cedar wall mounting cleat (x=8..39, y=13..18)
    c.chamfer_rect(8, 13, 39, 18, 1, dw[2])
    c.hline(9, 38, 13, wd[4])
    c.px(10, 15, sl[5])
    c.px(37, 15, sl[5])

    # Two crossed long-hafted Viking bearded axes behind the shields!
    # Axe 1: bottom-left (7,27) -> top-right (40,4)
    c.thick_line(8, 27, 39, 5, 1, wd[3])
    c.line(8, 26, 39, 4, ch[5])
    # Top-right bearded steel axe blade (x=36..43, y=3..11)
    c.poly([(37, 5), (41, 3), (43, 6), (42, 11), (39, 9), (38, 7)], sl[4])
    c.line(41, 3, 43, 6, sl[6])
    c.line(43, 6, 42, 11, sl[6])

    # Axe 2: bottom-right (39,27) -> top-left (8,4)
    c.thick_line(39, 27, 8, 5, 1, wd[3])
    c.line(39, 26, 8, 4, ch[5])
    # Top-left bearded steel axe blade (x=4..11, y=3..11)
    c.poly([(10, 5), (6, 3), (4, 6), (5, 11), (8, 9), (9, 7)], sl[4])
    c.line(6, 3, 4, 6, sl[6])
    c.line(4, 6, 5, 11, sl[6])

    # Helper to draw a painted Viking round shield with plank grain, iron rim & central steel boss
    def draw_shield(cx: int, cy: int, r: int, mode: str) -> None:
        c.ellipse(cx, cy, r, r, sl[2])  # iron outer rim
        c.ellipse(cx, cy, r - 1, r - 1, sl[4])
        for y in range(cy - r + 2, cy + r - 1):
            for x in range(cx - r + 2, cx + r - 1):
                dx = x - cx
                dy = y - cy
                if dx * dx + dy * dy <= (r - 1.6) ** 2:
                    lit = 1 if (dx + dy) < -2 else (0 if (dx + dy) < 4 else -1)
                    if mode == "red_cream":
                        quad = (dx >= 0) ^ (dy >= 0)
                        col = rd[3 + lit] if not quad else cr[4 + lit]
                    else:
                        quad = (dx >= 0) ^ (dy >= 0)
                        col = bl[3 + lit] if not quad else ch[5 + lit]
                    # Vertical plank seam every 3px
                    if (x - cx) in (-4, 0, 4):
                        col = dw[2]
                    c.px(x, y, col)
        # Rivets around iron rim
        for ang_i in range(8):
            ang = 2.0 * math.pi * ang_i / 8.0
            rx = int(round(cx + (r - 1) * math.cos(ang)))
            ry = int(round(cy + (r - 1) * math.sin(ang)))
            c.px(rx, ry, sl[6])
        # Central forged steel umbo (shield boss)
        c.ellipse(cx, cy, 3.0, 3.0, sl[2])
        c.ellipse(cx, cy, 2.1, 2.1, sl[4])
        c.px(cx - 1, cy - 1, sl[6])
        c.px(cx, cy - 1, sl[5])
        c.px(cx, cy, og[4])  # brass center rivet

    # Left red-and-cream shield (cx=17, cy=17) & right overlapping blue-and-gold shield (cx=31, cy=17)
    draw_shield(17, 17, 10, "red_cream")
    draw_shield(31, 17, 10, "blue_gold")

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-hll-hrn (2x2 = 32x32, Class B)
# Carved wooden stand displaying ornate brass-rimmed curved mead drinking horns.
# ---------------------------------------------------------------------------
def make_hll_hrn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    sw = R["straw"]
    cr = R["cream"]

    # Stepped carved darkwood display plinth (x=4..27, y=22..28)
    c.chamfer_rect(4, 22, 27, 28, 1, dw[1])
    c.chamfer_rect(5, 22, 26, 25, 1, wd[3])  # visible 3/4 top surface
    c.hline(6, 25, 22, cd[4])
    c.hline(5, 26, 26, dw[2])
    for kx in range(8, 25, 4):
        c.px(kx, 27, ch[5])

    # Twin notched upright cedar cradles (x=8..11 and x=20..23, y=10..24)
    for ux, lit in ((8, True), (20, False)):
        c.rect(ux, 10, ux + 2, 24, wd[2] if not lit else wd[3])
        c.vline(ux, 10, 23, cd[4] if lit else wd[3])
        c.px(ux + 1, 18, ch[5])

    # Helper to draw curved aurochs drinking horn with brass mouth collar & tip mount
    def draw_horn(y_off: int, x_shift: int) -> None:
        pts = [
            (5 + x_shift, 7 + y_off),
            (9 + x_shift, 10 + y_off),
            (15 + x_shift, 12 + y_off),
            (21 + x_shift, 11 + y_off),
            (25 + x_shift, 8 + y_off),
        ]
        radii = [3, 2, 2, 1, 1]
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            r = radii[i]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                col = cr[4] if i < 2 else (sw[3] if i < 3 else dw[2])
                c.ellipse(cx, cy, r, r * 0.85, col)
                if r >= 2:
                    c.px(int(round(cx)), int(round(cy - r * 0.5)), cr[6])
        # Ornate engraved brass/gold mouth rim at left wide end
        mx, my = pts[0]
        c.ellipse(mx, my, 2.2, 3.2, og[3])
        c.ellipse(mx - 0.5, my, 1.4, 2.3, dw[0])  # dark hollow horn interior
        c.vline(mx + 2, my - 2, my + 2, og[5])
        c.px(mx + 1, my - 3, ch[7])
        # Mid-body brass strap band
        bx, by = pts[2]
        c.vline(bx, by - 2, by + 2, og[4])
        c.px(bx, by - 1, ch[7])
        # Golden ball tip finial at right narrow end
        tx, ty = pts[-1]
        c.px(tx + 1, ty - 1, og[5])
        c.px(tx, ty, og[4])

    # Upper grand horn & lower secondary horn in 3/4 staggered depth
    draw_horn(y_off=0, x_shift=0)
    draw_horn(y_off=8, x_shift=1)

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 26, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-hll-brz (3x2 = 48x32, Class B)
# Low wrought-iron hall fire trough glowing with warm birch embers and golden flame.
# ---------------------------------------------------------------------------
def make_hll_brz() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    st = R["stone"]
    sl = R["steel"]
    kr = R["kuro"]
    dw = R["darkwood"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    # Low stone hearth curb & wrought-iron skid feet (y=23..29)
    c.chamfer_rect(5, 23, 42, 28, 2, st[1])
    c.hline(7, 40, 23, st[4])
    for fx in (8, 22, 36):
        c.rect(fx, 24, fx + 3, 29, kr[1])
        c.px(fx + 1, 25, sl[4])

    # Heavy riveted wrought-iron fire trough (x=6..41, y=12..25)
    c.rect(6, 13, 41, 25, kr[1])
    c.rect(7, 13, 40, 20, kr[0])  # visible 3/4 inner coal basin
    # Lit top iron rim bevel
    c.hline(6, 41, 12, sl[4])
    c.hline(7, 40, 20, sl[5])
    # Front iron wall with vertical straps & bright rivets
    c.rect(7, 21, 40, 24, kr[2])
    for rx in range(10, 39, 5):
        c.vline(rx, 21, 24, sl[3])
        c.px(rx, 22, sl[6])
    # Forged corner posts & hanging chain rings
    for cx0 in (5, 40):
        c.rect(cx0, 10, cx0 + 2, 25, kr[2])
        c.vline(cx0, 10, 23, sl[4])
        c.px(cx0 + 1, 10, sl[6])
        # Iron ring loop on side
        c.frame(cx0 - 1 if cx0 == 5 else cx0 + 1, 17, cx0 + 1 if cx0 == 5 else cx0 + 3, 20, sl[4])

    # Glowing crimson-orange ember bed & split birch logs inside trough (x=9..38, y=13..19)
    c.rect(9, 14, 38, 19, rd[2])
    c.rect(11, 15, 36, 18, rd[4])
    c.hline(13, 34, 16, og[4])
    # Crossed split birch logs with pale bark & glowing cracks
    c.line(11, 18, 23, 14, dw[1])
    c.line(11, 17, 23, 13, cr[4])  # birch bark highlight
    c.line(25, 14, 37, 18, dw[1])
    c.line(25, 13, 37, 17, cr[3])
    c.line(18, 18, 30, 14, dw[2])

    # Licking golden-amber flames rising from center of fire trough (y=4..16)
    flame_tongues = [
        (14, 15, 2, 5),
        (19, 14, 3, 7),
        (24, 14, 4, 9),
        (29, 14, 3, 7),
        (34, 15, 2, 5),
    ]
    for fx, fy, fw_r, fh in flame_tongues:
        c.poly([(fx - fw_r, fy), (fx, fy - fh), (fx + fw_r, fy)], rd[4])
        c.poly([(fx - max(1, fw_r - 1), fy), (fx, fy - fh + 2), (fx + max(1, fw_r - 1), fy)], og[4])
        c.vline(fx, fy - fh + 3, fy, og[5])
        c.px(fx, fy - 1, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 41, 30, 30, ink[1])

    # Bright glowing sparks & hot flame tips drawn AFTER outlining!
    for sx, sy, col in (
        (24, 5, yl[5]),
        (19, 7, og[5]),
        (29, 7, og[5]),
        (16, 6, og[4]),
        (22, 3, og[5]),
        (27, 4, yl[5]),
        (32, 6, rd[5]),
        (24, 15, wh[6]),
    ):
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-hll-pil (2x4 = 32x64, Class A)
# Thick structural spruce hall pillar carved with intertwined Norse knotwork and iron bands.
# ---------------------------------------------------------------------------
def make_hll_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    st = R["stone"]
    sl = R["steel"]
    kr = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]

    # Stepped granite plinth base (x=5..26, y=51..61)
    c.chamfer_rect(5, 52, 26, 61, 2, st[1])
    c.chamfer_rect(6, 51, 25, 55, 2, st[4])  # 3/4 top bevel of plinth
    c.hline(8, 23, 51, st[5])
    c.rect(7, 56, 24, 60, st[2])
    c.vline(15, 56, 60, st[0])
    c.px(16, 57, st[4])

    # Thick cylindrical/octagonal carved spruce shaft (x=8..23, y=12..52)
    for x in range(8, 24):
        if x <= 10:
            col = cd[3]
        elif x <= 14:
            col = fw[4]  # top-left lit wood face
        elif x <= 18:
            col = fw[2]
        elif x <= 21:
            col = wd[2]
        else:
            col = dw[1]  # right shadow edge
        c.vline(x, 12, 52, col)

    # Carved dragon-scale & intertwined Norse knotwork relief in two tall zones
    for y0, y1 in ((18, 31), (35, 47)):
        c.frame(10, y0, 21, y1, dw[2])
        for ky in range(y0 + 1, y1, 3):
            offset = 0 if ((ky - y0) // 3) % 2 == 0 else 2
            for kx in range(11 + offset, 20, 4):
                c.px(kx, ky, ch[6])
                c.px(kx + 1, ky + 1, ch[5])
                c.px(kx, ky + 2, dw[1])
                c.px(kx + 2, ky, dw[1])

    # Three heavy riveted forged-iron collars + wrought torch/shield ring
    for by in (15, 32, 48):
        c.rect(7, by, 24, by + 2, kr[2])
        c.hline(8, 23, by, sl[4])
        c.hline(9, 15, by, sl[5])
        for rx in (9, 13, 18, 22):
            c.px(rx, by + 1, sl[6])
    # Hanging forged iron ring on middle band
    c.frame(14, 34, 17, 37, sl[5])
    c.px(15, 33, og[4])

    # Flared carved corbel capital & 3/4 top beam seat (x=4..27, y=2..14)
    c.chamfer_rect(4, 2, 27, 7, 1, fw[4])  # visible 3/4 top abacus plate
    c.hline(5, 26, 2, cd[5])
    c.rect(4, 7, 27, 9, dw[2])
    c.hline(5, 26, 7, fw[3])
    # Twin dragon-scroll corbel brackets under top plate (y=9..14)
    c.poly([(5, 9), (9, 9), (9, 14), (7, 12)], wd[3])
    c.poly([(22, 9), (26, 9), (24, 12), (22, 14)], dw[2])
    c.px(6, 10, ch[6])
    c.px(25, 10, ch[4])
    # Golden rune medallion on capital front
    c.rect(13, 7, 18, 11, dw[1])
    c.frame(13, 7, 18, 11, ch[5])
    c.px(15, 9, og[5])
    c.px(16, 9, ch[7])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 25, 62, 62, ink[1])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-hll-rug (4x3 = 64x48, Class B, decal=True)
# Sprawling shaggy dark-brown bear pelt laid flat before the hearth.
# ---------------------------------------------------------------------------
def make_hll_rug() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    dw = R["darkwood"]
    sl_soil = R["soil"]
    ch = R["cha"]
    kr = R["kuro"]
    cr = R["cream"]
    rd = R["red"]

    # Outstretched four limbs + torso silhouette of flat grizzly bear pelt
    # Torso & broad shoulders
    c.ellipse(27, 24, 17, 12, sl_soil[1])
    c.ellipse(36, 24, 12, 10, sl_soil[1])
    # Four splayed legs (NW, SW, NE, SE)
    limbs = [
        [(18, 16), (9, 7), (6, 9), (13, 19)],    # NW hind leg
        [(18, 32), (9, 40), (6, 38), (13, 29)],  # SW hind leg
        [(37, 16), (45, 7), (49, 9), (42, 19)],  # NE foreleg
        [(37, 32), (45, 40), (49, 38), (42, 29)],  # SE foreleg
    ]
    for pts in limbs:
        c.poly(pts, sl_soil[1])
    # Stub tail at west end (x=5..9, y=22..26)
    c.ellipse(8, 24, 3.0, 2.2, sl_soil[1])

    # Inner layered fur shading (warm dark-brown spine + golden-brown shoulder sheen)
    c.ellipse(27, 24, 14, 9.5, sl_soil[2])
    c.ellipse(36, 24, 10, 8.0, sl_soil[2])
    c.ellipse(29, 23, 11, 6.5, sl_soil[3])
    c.ellipse(35, 22, 7.5, 5.0, ch[4])
    # Darker dorsal spine stripe along center
    c.ellipse(28, 24, 12, 2.2, dw[1])

    # Shaggy jagged fur tufts around perimeter & directional coat texture
    for tx in range(14, 44, 3):
        c.px(tx, 12 + (tx % 2), sl_soil[2])
        c.px(tx, 35 - (tx % 2), sl_soil[0])
    for fy in range(17, 32, 3):
        for fx in range(15, 43, 4):
            shift = (fy // 3) % 2
            c.hline(fx + shift, fx + shift + 1, fy, sl_soil[4] if fy < 24 else sl_soil[2])
            c.px(fx + shift + 2, fy + 1, dw[2])

    # Ivory bear claws at all four paw tips!
    paw_claws = [
        (6, 7, -1, -1), (8, 6, 0, -1), (5, 9, -1, 0),       # NW claws
        (6, 40, -1, 1), (8, 41, 0, 1), (5, 38, -1, 0),      # SW claws
        (47, 6, 1, -1), (49, 7, 1, -1), (50, 9, 1, 0),      # NE claws
        (47, 41, 1, 1), (49, 40, 1, 1), (50, 38, 1, 0),     # SE claws
    ]
    for px0, py0, dx, dy in paw_claws:
        c.px(px0, py0, cr[4])
        c.px(px0 + dx, py0 + dy, cr[6])

    # Sculpted bear head resting flat on east end (x=45..59, y=17..31)
    # Rounded ears
    c.ellipse(47, 17, 2.5, 2.2, sl_soil[1])
    c.px(47, 17, sl_soil[3])
    c.ellipse(47, 31, 2.5, 2.2, sl_soil[0])
    c.px(47, 31, sl_soil[2])
    # Skull & broad muzzle
    c.ellipse(50, 24, 5.5, 5.2, sl_soil[2])
    c.ellipse(50, 23, 4.2, 3.8, sl_soil[3])
    c.ellipse(55, 24, 4.0, 2.8, sl_soil[3])
    c.hline(52, 56, 23, sl_soil[4])
    # Blackened wet nose tip, fierce brow, eyes & subtle ivory fangs
    c.rect(57, 23, 59, 25, kr[1])
    c.px(58, 23, kr[4])
    c.px(52, 21, kr[0])  # upper eye
    c.px(51, 20, sl_soil[4])
    c.px(52, 27, kr[0])  # lower eye
    c.px(55, 21, cr[6])  # upper canine tooth peeking out
    c.px(55, 27, cr[5])  # lower canine tooth
    c.px(56, 24, rd[2])

    c.outline_silhouette(ink[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-hll-thr", 3, 3, "Class A", make_hll_thr),
    ("sn-w01-hll-tbl", 5, 2, "Class B", make_hll_tbl),
    ("sn-w01-hll-bnc", 3, 1, "Class B", make_hll_bnc),
    ("sn-w01-hll-chr", 2, 2, "Class B", make_hll_chr),
    ("sn-w01-hll-tap", 3, 3, "Class A (hang)", make_hll_tap),
    ("sn-w01-hll-shd", 3, 2, "Class B (hang)", make_hll_shd),
    ("sn-w01-hll-hrn", 2, 2, "Class B", make_hll_hrn),
    ("sn-w01-hll-brz", 3, 2, "Class B", make_hll_brz),
    ("sn-w01-hll-pil", 2, 4, "Class A", make_hll_pil),
    ("sn-w01-hll-rug", 4, 3, "Class B (decal)", make_hll_rug),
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
    cell_w, cell_h = 356, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN01 Nordic Meadhall Village - Batch sn01_b01 Jarl Longhouse Hall & Feast (4x QA | snow-north.json)",
        fill=(230, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(25, 34, 48, 255),
            outline=(68, 86, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 86, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 86, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(98, 118, 144, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 42, 58, 255), outline=(106, 126, 152, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(232, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 180, 202, 255))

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

    verify_against_catalog("sn01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
