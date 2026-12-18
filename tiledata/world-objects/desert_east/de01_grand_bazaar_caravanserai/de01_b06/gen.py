#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b06.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b06
Title: 사막 제빵·탄두르 화덕·구이 노점·대추야자 시럽 항아리 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "de01_b06"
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
# 1. de-w01-fod-tnd (3x3 = 48x48, Class A)
# Traditional domed clay tandoor oven glowing orange inside with golden flatbreads stacked beside it.
# ---------------------------------------------------------------------------
def make_fod_tnd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    br = R["brick"]
    rt = R["rooftile"]
    orng = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    cd = R["cedar"]
    sw = R["straw"]
    ku = R["kuro"]

    # Ground contact shadow
    c.shadow_ellipse(24, 43, 20, 3.5, st[0])

    # Sandstone & adobe hearth plinth: top plane (y=25..35) + front elevation (y=36..43)
    c.chamfer_rect(4, 26, 43, 43, 3, st[2])
    c.chamfer_rect(4, 25, 43, 35, 3, cr[3])
    c.chamfer_rect(5, 26, 42, 34, 2, cr[4])
    c.hline(6, 41, 25, cr[5])
    c.hline(6, 41, 35, cr[2])
    # Front stone block masonry (y=36..42)
    c.rect(5, 36, 42, 42, st[3])
    c.hline(5, 42, 36, cr[2])
    c.hline(5, 42, 39, st[1])
    c.hline(5, 42, 42, st[1])
    for gx in (13, 23, 33):
        c.vline(gx, 36, 39, st[1])
        c.px(gx + 1, 37, cr[4])
    for gx in (9, 18, 28, 37):
        c.vline(gx, 39, 42, st[1])

    # Domed clay tandoor body (cx=18, cy=22)
    c.ellipse(18, 25, 13.5, 10.5, br[2])
    c.ellipse(18, 21, 13.0, 12.5, br[3])
    c.ellipse(16.5, 18.5, 10.5, 10.0, br[4])
    c.ellipse(14.5, 15.5, 7.0, 6.5, br[5])
    c.ellipse(13.0, 13.5, 3.5, 3.0, br[6])
    # Adobe plaster crack & warm clay bands
    c.ellipse_ring(18, 22, 12.5, 8.0, br[2])
    c.px(11, 22, cr[3])
    c.px(12, 23, cr[3])
    c.px(25, 21, br[1])
    c.px(26, 22, br[1])

    # Top circular tandoor mouth (cx=18, cy=11, rx=7.5, ry=4.0)
    c.ellipse(18, 11, 8.2, 4.4, cr[2])
    c.ellipse(18, 10.6, 7.6, 3.9, cr[4])
    c.hline(12, 24, 7, cr[5])
    c.ellipse(18, 11.2, 6.2, 2.9, rd[1])
    c.ellipse(18, 11.8, 5.2, 2.2, rd[3])
    # Slap-baked naan bread clinging inside inner clay wall
    c.ellipse(14, 10.5, 2.2, 1.2, cr[5])
    c.px(14, 10, orng[3])
    c.ellipse(22, 10.8, 2.0, 1.1, cr[4])
    c.px(22, 11, orng[3])

    # Lower arched firebox mouth at front (cx=18, y=27..35)
    c.rect(13, 28, 23, 35, st[1])
    c.ellipse(18, 28, 5.0, 3.5, st[1])
    c.hline(14, 22, 25, cr[4])
    c.rect(14, 29, 22, 34, rd[1])
    c.ellipse(18, 29, 4.0, 2.6, rd[2])
    c.rect(15, 31, 21, 34, orng[2])

    # Right side: woven palm tray & tall stack of golden blistered flatbreads (x=31..42, y=16..33)
    c.ellipse(36.5, 31.5, 6.2, 3.4, sw[1])
    c.ellipse(36.5, 30.8, 5.8, 3.0, sw[3])
    for stack_i, sy in enumerate((29, 27, 25, 23, 21, 19)):
        ox = (stack_i % 2) * 0.6 - 0.3
        c.ellipse(36.5 + ox, sy, 5.0, 2.3, orng[2])
        c.ellipse(36.5 + ox, sy - 0.5, 4.6, 1.9, cr[5] if stack_i % 2 == 0 else yl[4])
        c.px(int(35 + ox), sy - 1, orng[3])
        c.px(int(38 + ox), sy, br[3])
        c.px(int(36 + ox), sy - 1, cr[6])

    # Long iron tandoor bread rod/paddle leaning on right side of dome
    c.line(29, 8, 32, 28, ku[2])
    c.line(28, 8, 31, 28, ku[5])
    c.rect(27, 6, 30, 9, cd[3])
    c.px(28, 7, cd[5])

    c.outline_silhouette(ink)

    # Post-outline glowing fire & rising sparks inside tandoor top mouth & firebox
    c.ellipse(18, 12.0, 4.0, 1.5, orng[3])
    c.ellipse(18, 12.2, 2.5, 1.0, yl[4])
    c.px(17, 11, yl[5])
    c.px(19, 10, orng[4])
    c.px(16, 8, orng[4])
    c.px(20, 6, yl[4])
    # Lower firebox flame glow
    c.ellipse(18, 32.5, 3.0, 1.6, orng[3])
    c.hline(16, 20, 33, yl[4])
    c.px(18, 31, yl[5])
    c.px(17, 32, yl[5])
    c.px(19, 30, orng[4])
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-fod-keb (3x2 = 48x32, Class B)
# Long copper-rimmed charcoal grill roasting skewered spiced kebabs with warm rising embers.
# ---------------------------------------------------------------------------
def make_fod_keb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    ak = R["aka"]
    orng = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    fl = R["foliage"]
    cr = R["cream"]
    ch = R["cha"]
    ku = R["kuro"]
    cd = R["cedar"]
    st = R["steel"]

    c.shadow_under(6, 42, 28, 29, ku[1])

    # Wrought-iron & timber grill stand legs (y=19..28) + lower shelf
    c.rect(8, 24, 39, 26, cd[2])
    c.hline(8, 39, 24, cd[4])
    for lx in (7, 23, 38):
        c.rect(lx, 19, lx + 2, 28, ku[1])
        c.vline(lx, 19, 28, ku[4])
    # Glowing spare charcoal pile on lower shelf
    c.ellipse(16, 24, 4.0, 1.5, ku[2])
    c.px(15, 24, rd[3])
    # Small spice tin on lower shelf right
    c.rect(30, 21, 34, 24, yl[3])
    c.hline(30, 34, 21, yl[5])

    # Copper-rimmed grill trough: top coal plane (y=7..15) + front copper elevation (y=16..21)
    # Brass/iron end handles
    c.rect(3, 12, 5, 16, ku[3])
    c.rect(42, 12, 44, 16, ku[3])
    c.px(3, 12, yl[4])
    c.px(44, 12, yl[4])

    # Main copper box
    c.chamfer_rect(5, 7, 42, 21, 1, ak[2])
    # Top rim frame
    c.rect(5, 7, 42, 15, ak[4])
    c.hline(6, 41, 7, orng[5])
    c.vline(5, 8, 15, orng[4])
    # Recessed dark charcoal & glowing coal bed (x=7..40, y=9..14)
    c.rect(7, 9, 40, 14, ku[1])
    for gx in range(8, 40, 3):
        c.px(gx, 10 + (gx % 3), ku[2])
        c.px(gx + 1, 12 - (gx % 2), rd[2])
        c.px(gx, 13, orng[2])

    # Front hammered copper elevation (y=16..21)
    c.rect(6, 16, 41, 20, ak[3])
    c.hline(6, 41, 16, orng[4])
    c.hline(6, 41, 20, ak[1])
    for rx in range(9, 40, 5):
        c.px(rx, 18, yl[4])
        c.px(rx + 1, 18, ak[1])
        c.px(rx + 2, 17, orng[4])

    # 6 steel kebab skewers spanning front-to-back across the coal bed
    skewer_xs = (10, 15, 20, 25, 30, 35)
    for idx, sx in enumerate(skewer_xs):
        # Steel skewer tip at back & looped handle overhanging front
        c.vline(sx, 5, 18, st[4])
        c.px(sx, 5, st[6])
        c.rect(sx - 1, 17, sx + 1, 19, cd[3])
        c.px(sx, 17, cd[5])
        # Roasted meat & veggie chunks along y=8..14
        for cy_off, kind in ((8, "meat"), (10, "veg"), (12, "meat"), (14, "meat2")):
            if kind == "meat":
                c.rect(sx - 1, cy_off, sx + 1, cy_off + 1, ch[3])
                c.px(sx - 1, cy_off, ch[5])
                c.px(sx + 1, cy_off + 1, ch[1])
            elif kind == "meat2":
                c.rect(sx - 1, cy_off, sx + 1, cy_off + 1, ak[3])
                c.px(sx - 1, cy_off, orng[4])
            else:
                vcol = rd[4] if idx % 2 == 0 else fl[4]
                vhi = rd[5] if idx % 2 == 0 else fl[6]
                c.rect(sx - 1, cy_off, sx + 1, cy_off + 1, vcol)
                c.px(sx - 1, cy_off, vhi)
                if idx % 3 == 1:
                    c.px(sx, cy_off, cr[5])

    # Right rim rest: tiny basting brush / brass shaker
    c.rect(38, 8, 40, 12, yl[3])
    c.px(38, 8, yl[5])

    c.outline_silhouette(ink)

    # Post-outline glowing coals & warm rising embers
    for ex, ey in ((12, 11), (18, 13), (23, 10), (28, 13), (33, 11)):
        c.px(ex, ey, orng[4])
        c.px(ex + 1, ey, yl[4])
    for sx, sy in ((13, 4), (22, 3), (27, 4), (34, 3)):
        c.px(sx, sy, orng[4] if sx % 2 == 0 else yl[4])
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-fod-bak (3x2 = 48x32, Class B)
# Festive bakery stand displaying diamond-cut golden honey pastries dusted with green pistachio.
# ---------------------------------------------------------------------------
def make_fod_bak() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    orng = R["orange"]
    fl = R["foliage"]
    tl = R["teal"]

    c.shadow_under(5, 43, 28, 29, wd[0])

    # Cedar legs at corners
    for lx in (5, 40):
        c.rect(lx, 18, lx + 2, 28, wd[2])
        c.vline(lx, 18, 28, cd[4])

    # Counter top plane (x=4..43, y=7..17) + festive draped front elevation (y=18..27)
    c.chamfer_rect(4, 7, 43, 18, 1, cd[3])
    c.rect(5, 8, 42, 16, cr[5])
    c.hline(5, 42, 7, cd[5])
    c.hline(5, 42, 17, cd[2])
    # Teal embroidered border on cream runner
    c.hline(6, 41, 9, tl[3])
    c.hline(6, 41, 15, tl[3])

    # Crimson & gold scalloped front drape (y=18..26)
    c.rect(6, 18, 41, 25, rd[2])
    c.rect(7, 18, 40, 23, rd[3])
    c.hline(6, 41, 18, rd[4])
    for sx in range(7, 40, 4):
        c.px(sx + 1, 21, yl[4])
        c.px(sx + 2, 21, yl[3])
        c.hline(sx, sx + 2, 25, yl[4])
        c.px(sx + 1, 26, yl[3])

    # Left large round hammered brass baklava tray (cx=15, cy=12, rx=8, ry=4.5)
    c.ellipse(15, 12.5, 8.2, 4.6, yl[2])
    c.ellipse(15, 12.0, 7.6, 4.1, yl[4])
    c.ellipse(15, 12.2, 6.6, 3.3, orng[2])
    # Diamond-cut golden honey baklava pieces with green pistachio dust
    for bx in range(10, 21, 3):
        for by in (10, 12, 14):
            if ((bx - 15) / 6.2) ** 2 + ((by - 12) / 3.0) ** 2 <= 1.0:
                c.rect(bx, by, bx + 1, by + 1, orng[4])
                c.px(bx, by, yl[5])
                c.px(bx + 1, by, fl[5])

    # Right rectangular/oval brass pastry tray with rolled honey fingers & pistachio (x=25..37, y=8..16)
    c.chamfer_rect(25, 8, 37, 16, 2, yl[2])
    c.chamfer_rect(26, 9, 36, 15, 1, yl[4])
    for py in (10, 12, 14):
        c.hline(27, 35, py, orng[4])
        for px_i in (28, 31, 34):
            c.px(px_i, py, yl[5])
            c.px(px_i + 1, py, fl[5])
        if py < 14:
            c.hline(27, 35, py + 1, orng[2])

    # Far right small glazed honey pot with golden honey dipper (x=39..42, y=9..15)
    c.ellipse(40.5, 13, 2.2, 2.2, tl[3])
    c.ellipse(40.5, 12, 1.8, 1.5, tl[4])
    c.px(40, 11, yl[4])
    c.line(40, 11, 42, 7, cd[4])
    c.px(40, 10, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-fod-pot (3x2 = 48x32, Class B)
# Low clay hearth lined with conical terracotta tagine cooking pots steaming gently.
# ---------------------------------------------------------------------------
def make_fod_pot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    so = R["soil"]
    br = R["brick"]
    rt = R["rooftile"]
    orng = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    wh = R["white"]
    ku = R["kuro"]

    c.shadow_under(5, 43, 28, 29, so[0])

    # Adobe mud-brick hearth bench: top plane (y=14..20) + front elevation (y=21..28)
    c.chamfer_rect(4, 14, 43, 28, 2, so[2])
    c.chamfer_rect(4, 14, 43, 20, 2, cr[3])
    c.chamfer_rect(5, 15, 42, 19, 1, cr[4])
    c.hline(6, 41, 14, cr[5])
    # Front adobe wall with 3 arched fire-vents
    c.rect(5, 21, 42, 27, so[3])
    c.hline(5, 42, 20, cr[2])
    c.hline(5, 42, 27, so[1])

    centers = (12, 24, 36)
    for cx in centers:
        # Lower arched firebox vent (y=22..27)
        c.rect(cx - 3, 23, cx + 3, 27, ku[1])
        c.hline(cx - 2, cx + 2, 22, ku[1])
        c.hline(cx - 2, cx + 2, 21, cr[4])
        c.rect(cx - 2, 25, cx + 2, 27, rd[2])
        # Top burner ring
        c.ellipse(cx, 17.5, 5.4, 2.5, ku[1])

    # Three conical Moroccan terracotta tagine pots sitting on the burners
    for idx, cx in enumerate(centers):
        # Wide shallow glazed tagine base dish
        c.ellipse(cx, 17.0, 5.2, 2.3, br[2])
        c.ellipse(cx, 16.3, 4.9, 2.0, br[4])
        # Conical chimney lid (poly triangle + rounded rim + top knob)
        top_y = 6 if idx == 1 else 7
        c.poly([(cx - 4.6, 16.0), (cx + 4.6, 16.0), (cx + 1.1, top_y), (cx - 1.1, top_y)], br[3])
        # Left sunlit highlight slope, right shaded slope
        c.poly([(cx - 4.4, 15.8), (cx - 0.2, 15.8), (cx - 0.2, top_y), (cx - 1.1, top_y)], br[5])
        c.line(cx + 1, top_y + 1, cx + 4, 15, br[2])
        # Decorative painted teal & gold ring band around cone
        band_col = tl[3] if idx != 1 else yl[4]
        band_hi = tl[5] if idx != 1 else yl[5]
        c.hline(cx - 3, cx + 3, 13, band_col)
        c.px(cx - 2, 13, band_hi)
        c.hline(cx - 2, cx + 2, 10, yl[4] if idx != 1 else tl[4])
        # Top pinch knob with steam depression
        c.ellipse(cx, top_y, 1.6, 1.1, br[4])
        c.px(cx - 1, top_y, rt[5])

    c.outline_silhouette(ink)

    # Post-outline glowing firebox embers & gentle rising steam wisps
    for idx, cx in enumerate(centers):
        c.hline(cx - 1, cx + 1, 26, orng[4])
        c.px(cx, 25, yl[4])
        # Gentle pale steam pixels above chimney knob
        top_y = 6 if idx == 1 else 7
        c.px(cx, top_y - 2, wh[5])
        c.px(cx - 1 + (idx % 2), top_y - 4, wh[6])
        if idx == 1:
            c.px(cx + 1, top_y - 5, cr[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-fod-brd (2x2 = 32x32, Class B)
# Woven palm-leaf bakery baskets heaped with warm blistered desert flatbreads.
# ---------------------------------------------------------------------------
def make_fod_brd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    sw = R["straw"]
    cd = R["cedar"]
    cr = R["cream"]
    yl = R["yellow"]
    orng = R["orange"]
    rd = R["red"]
    br = R["brick"]

    c.shadow_ellipse(16, 28, 12, 2.5, cd[0])

    # Rear-right taller palm basket (cx=21, y=7..23)
    c.ellipse(21, 21.5, 6.2, 3.2, sw[1])
    c.rect(15, 14, 27, 21, sw[2])
    c.ellipse(21, 14, 6.2, 3.0, sw[3])
    # Herringbone weave texture
    for wy in range(15, 22, 2):
        for wx in range(16, 27, 2):
            c.px(wx, wy, sw[4] if (wx + wy) % 4 == 0 else cd[3])
    # Upright rolled flatbreads in rear basket (y=6..14)
    for bx, by in ((18, 9), (21, 8), (24, 10)):
        c.ellipse(bx, by + 2, 2.2, 4.0, orng[3])
        c.ellipse(bx, by + 1.5, 1.8, 3.5, cr[5])
        c.px(bx, by, cr[6])
        c.px(bx, by + 2, orng[4])

    # Front-left wide round woven palm basket (cx=12, y=14..27)
    c.ellipse(12, 25, 8.5, 3.8, sw[1])
    c.rect(4, 19, 20, 25, sw[2])
    c.ellipse(12, 19, 8.8, 4.0, sw[4])
    # Woven palm wall texture
    for wy in range(20, 26):
        for wx in range(5, 20):
            if (wx - 12) ** 2 / 72.0 + (wy - 22) ** 2 / 25.0 <= 1.0:
                if (wx + wy) % 2 == 0:
                    c.px(wx, wy, sw[3] if wx < 14 else sw[1])
                elif wx < 11:
                    c.px(wx, wy, sw[4])
    # Red bakery cloth lining peeking over basket rim
    c.poly([(4, 19), (8, 18), (9, 22), (5, 23)], rd[3])
    c.px(6, 20, rd[5])
    c.px(7, 21, cr[5])

    # Heaped warm blistered pita/naan flatbreads in front basket (y=11..19)
    discs = ((10, 17.5, 5.2, 2.3), (14, 17.0, 5.0, 2.2), (11.5, 15.0, 5.0, 2.2), (13, 13.0, 4.4, 2.0))
    for idx, (dx, dy, rx, ry) in enumerate(discs):
        c.ellipse(dx, dy + 0.5, rx, ry, orng[3])
        c.ellipse(dx, dy, rx - 0.4, ry - 0.3, cr[5] if idx % 2 == 0 else yl[4])
        c.px(int(dx - 2), int(dy), cr[6])
        c.px(int(dx + 1), int(dy), br[3])
        c.px(int(dx), int(dy - 1), orng[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-fod-jce (3x2 = 48x32, Class B)
# Brass lever fruit press counter surrounded by ruby pomegranates and chilled clay pitchers.
# ---------------------------------------------------------------------------
def make_fod_jce() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    orng = R["orange"]
    rd = R["red"]
    pk = R["pink"]
    br = R["brick"]

    c.shadow_under(5, 43, 28, 29, wd[0])

    # Counter structure: top plane (x=4..43, y=11..18) + tiled front elevation (y=19..28)
    c.chamfer_rect(4, 11, 43, 28, 1, cd[2])
    c.rect(5, 11, 42, 18, cd[4])
    c.rect(6, 12, 41, 17, cr[4])
    c.hline(5, 42, 11, cd[6])
    c.hline(5, 42, 18, cd[2])

    # Front mosaic tile frieze between cedar legs (y=19..27)
    c.rect(7, 20, 40, 26, cr[5])
    for tx in range(8, 39, 4):
        c.rect(tx, 21, tx + 2, 25, tl[3])
        c.px(tx, 21, tl[5])
        c.px(tx + 1, 23, yl[4])
    for lx in (4, 23, 41):
        c.rect(lx, 19, lx + 2, 28, cd[2])
        c.vline(lx, 19, 28, cd[4])

    # Left: Wooden bowl & pile of ruby pomegranates (x=7..18, y=9..16)
    c.ellipse(12, 15, 5.2, 2.2, wd[2])
    for px_c, py_c in ((9, 13), (13, 12), (16, 14), (11, 14)):
        c.ellipse(px_c, py_c, 2.1, 2.0, rd[2])
        c.ellipse(px_c - 0.4, py_c - 0.4, 1.5, 1.4, rd[4])
        c.px(px_c - 1, py_c - 1, rd[5])
    # Sliced half-pomegranate showing jewel seeds
    c.ellipse(16.5, 15.2, 2.2, 1.6, cr[5])
    c.ellipse(16.5, 15.2, 1.5, 1.0, rd[3])
    c.px(16, 15, pk[4])

    # Center: Gleaming polished brass lever fruit press (x=20..29, y=2..17)
    c.ellipse(24, 16, 3.6, 1.6, yl[2])
    c.ellipse(24, 15.5, 3.2, 1.3, yl[4])
    # Twin brass arch pillars
    c.vline(21, 7, 15, yl[3])
    c.vline(22, 6, 15, yl[5])
    c.vline(26, 6, 15, yl[2])
    c.vline(27, 7, 15, yl[3])
    c.hline(22, 26, 6, yl[4])
    # Press cup & ruby juice drip
    c.rect(22, 11, 26, 14, yl[3])
    c.hline(22, 26, 11, yl[5])
    c.px(24, 14, rd[3])
    c.px(24, 15, rd[4])
    # Central screw & diagonal brass lever handle rising up-right
    c.vline(24, 4, 11, orng[3])
    c.line(23, 5, 31, 2, yl[4])
    c.line(23, 6, 31, 3, orng[3])
    c.rect(30, 2, 32, 3, rd[3])

    # Right: Chilled clay & turquoise-glazed juice pitchers + ruby cups (x=31..41, y=7..16)
    # Tall turquoise & terracotta pitcher
    c.ellipse(35, 13.5, 3.0, 3.2, br[3])
    c.ellipse(34.5, 13.0, 2.2, 2.5, br[5])
    c.rect(34, 8, 36, 11, tl[3])
    c.vline(34, 8, 10, tl[5])
    c.hline(33, 37, 8, tl[4])
    # Handle
    c.vline(38, 9, 13, br[3])
    c.px(37, 9, br[4])
    c.px(37, 13, br[2])
    # Two small juice tumblers
    for cx_g in (31, 40):
        c.rect(cx_g, 13, cx_g + 1, 16, cr[5])
        c.px(cx_g, 14, rd[3])
        c.px(cx_g + 1, 14, rd[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-fod-tbl (3x2 = 48x32, Class B)
# Heavy wooden prep bench piled with fresh mint, lemons, brass mortar, and copper bowls.
# ---------------------------------------------------------------------------
def make_fod_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    fl = R["foliage"]
    yl = R["yellow"]
    orng = R["orange"]
    ak = R["aka"]
    rd = R["red"]
    st = R["steel"]

    c.shadow_under(5, 43, 28, 29, wd[0])

    # Stout pegged legs & lower stretcher shelf (y=19..28)
    c.rect(8, 24, 39, 26, wd[2])
    c.hline(8, 39, 24, cd[3])
    # Small clay pot & sack under bench
    c.ellipse(15, 23.5, 3.0, 2.0, ak[3])
    c.px(14, 22, ak[5])
    c.ellipse(31, 23.5, 4.0, 1.8, cr[2])
    c.px(30, 22, cr[4])

    for lx in (5, 40):
        c.rect(lx, 18, lx + 3, 28, wd[2])
        c.vline(lx, 18, 28, cd[4])
        c.px(lx + 1, 20, cr[4])

    # Thick butcher-block planked tabletop (x=3..44, y=8..18) + front end-grain apron (y=18..20)
    c.chamfer_rect(3, 8, 44, 20, 1, wd[2])
    c.rect(4, 8, 43, 17, cd[4])
    c.hline(4, 43, 8, cd[6])
    # Plank seams
    for py in (11, 14):
        c.hline(4, 43, py, cd[3])
    # Front end-grain blocks
    c.rect(4, 18, 43, 20, cd[2])
    for bx in range(8, 42, 6):
        c.vline(bx, 18, 20, wd[1])
        c.px(bx + 2, 19, cd[4])

    # Left: Light wood cutting board with lush fresh mint bunch & steel herb knife (x=6..17, y=9..16)
    c.rect(6, 10, 16, 16, cr[3])
    c.rect(6, 10, 15, 15, cr[5])
    # Fresh green mint cluster
    for mx, my, mcol in ((8, 11, fl[3]), (10, 10, fl[4]), (9, 12, fl[5]), (11, 12, fl[3]), (7, 12, fl[4]), (10, 13, fl[6])):
        c.ellipse(mx, my, 1.6, 1.2, mcol)
    # Steel knife beside mint
    c.line(13, 11, 15, 14, st[5])
    c.line(12, 11, 14, 14, st[3])
    c.px(12, 10, wd[2])

    # Center: Brass mortar & pestle + bright yellow lemons (x=19..29, y=6..16)
    # Brass mortar
    c.poly([(22, 10), (27, 10), (26, 15), (23, 15)], yl[3])
    c.hline(22, 27, 10, yl[5])
    c.vline(23, 11, 14, yl[4])
    c.hline(22, 27, 15, orng[3])
    # Angled brass pestle sticking out
    c.line(25, 10, 28, 6, yl[5])
    c.px(28, 6, yl[4])
    # Pile of bright lemons
    for lx_c, ly_c in ((19, 14), (21, 15), (20, 12)):
        c.ellipse(lx_c, ly_c, 1.8, 1.3, yl[3])
        c.px(lx_c - 1, ly_c, yl[5])

    # Right: Two hammered copper bowls (x=31..41, y=9..16)
    # Large copper bowl filled with crimson spice paste
    c.ellipse(35, 13.5, 4.2, 2.5, ak[2])
    c.ellipse(35, 12.5, 4.0, 2.2, orng[4])
    c.ellipse(35, 12.5, 3.0, 1.5, rd[3])
    c.px(34, 12, rd[4])
    # Smaller nested/side copper bowl
    c.ellipse(40, 15, 2.5, 1.6, fw[3])
    c.ellipse(40, 14.4, 2.1, 1.2, orng[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-fod-jar (2x2 = 32x32, Class B)
# Row of vibrant glazed market jars preserving green olives, bright lemons, and date syrup.
# ---------------------------------------------------------------------------
def make_fod_jar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    gl = R["glass"]
    ms = R["moss"]
    fl = R["foliage"]
    yl = R["yellow"]
    orng = R["orange"]
    mp = R["maple"]
    tl = R["teal"]
    rd = R["red"]
    cr = R["cream"]

    c.shadow_under(3, 28, 28, 29, wd[0])

    # Low wooden market display plinth (x=2..29, y=21..28)
    c.chamfer_rect(2, 21, 29, 28, 1, wd[2])
    c.rect(3, 21, 28, 24, cd[4])
    c.hline(3, 28, 21, cd[5])
    c.rect(3, 25, 28, 27, cd[2])
    c.hline(3, 28, 25, wd[3])

    # Center-back tall glazed amphora of dark date syrup (cx=16, y=4..22)
    c.ellipse(16, 16, 4.8, 6.2, mp[1])
    c.ellipse(15.5, 15.5, 3.8, 5.2, mp[2])
    c.ellipse(14.5, 14.0, 2.0, 3.2, mp[4])
    # Turquoise glazed shoulder & neck band
    c.ellipse(16, 11, 4.2, 2.0, tl[2])
    c.ellipse(15.5, 10.6, 3.5, 1.5, tl[4])
    c.rect(14, 7, 18, 10, tl[3])
    c.vline(14, 7, 10, tl[5])
    # Tied crimson cloth cover & cord
    c.ellipse(16, 6, 3.2, 1.8, rd[3])
    c.hline(14, 18, 5, rd[4])
    c.hline(14, 18, 7, yl[4])
    # Cream label tag on belly
    c.rect(14, 15, 18, 18, cr[4])
    c.hline(15, 17, 16, mp[2])

    # Left: Glass jar packed with green olives (cx=8, y=10..23)
    c.chamfer_rect(4, 12, 12, 23, 2, gl[3])
    c.rect(5, 13, 11, 22, ms[2])
    # Individual plump green olives + pimento speck + glass specular highlight
    for ox, oy in ((6, 15), (9, 14), (7, 18), (10, 17), (6, 20), (9, 20)):
        c.ellipse(ox, oy, 1.5, 1.3, ms[4])
        c.px(ox - 1, oy, fl[5])
    c.px(8, 17, rd[4])
    c.vline(5, 13, 21, gl[6])
    # Cork & brass rim
    c.rect(5, 10, 11, 12, cd[4])
    c.hline(5, 11, 10, cd[6])
    c.hline(4, 12, 12, yl[4])

    # Right: Glass jar packed with bright preserved lemons (cx=24, y=10..23)
    c.chamfer_rect(20, 12, 28, 23, 2, gl[3])
    c.rect(21, 13, 27, 22, orng[3])
    for lx_c, ly_c in ((22, 15), (25, 14), (23, 18), (26, 18), (22, 21), (25, 21)):
        c.ellipse(lx_c, ly_c, 1.6, 1.4, yl[4])
        c.px(lx_c, ly_c - 1, yl[5])
    c.vline(21, 13, 21, gl[6])
    # Brass clamp lid
    c.rect(21, 10, 27, 12, yl[3])
    c.hline(21, 27, 10, yl[5])
    c.px(24, 13, yl[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-fod-wat (3x2 = 48x32, Class B)
# Ornate brass-domed street sherbet vendor cart hung with gleaming drinking cups.
# ---------------------------------------------------------------------------
def make_fod_wat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    orng = R["orange"]
    gl = R["glass"]
    cr = R["cream"]

    c.shadow_under(6, 40, 28, 29, wd[0])

    # Rear support leg & push handles on right (x=34..44)
    c.rect(34, 21, 36, 28, wd[2])
    c.vline(34, 21, 28, cd[4])
    c.line(36, 14, 44, 12, cd[4])
    c.line(36, 15, 44, 13, wd[2])
    c.line(36, 17, 43, 16, cd[3])

    # Painted cart box: top deck (x=7..37, y=12..16) + ornate side panel (y=17..23)
    c.chamfer_rect(7, 12, 37, 23, 1, wd[2])
    c.rect(8, 12, 36, 16, cr[4])
    c.hline(8, 36, 12, yl[4])
    # Teal & crimson painted side panels framed in gold
    c.rect(8, 17, 36, 22, tl[2])
    c.frame(8, 17, 36, 22, yl[3])
    c.rect(11, 18, 17, 21, rd[3])
    c.rect(27, 18, 33, 21, rd[3])
    c.px(14, 19, yl[5])
    c.px(30, 19, yl[5])

    # Brass cup-rail posts & hanging gleaming drinking cups around deck
    for px_p in (9, 35):
        c.vline(px_p, 7, 13, yl[4])
    c.hline(9, 35, 7, yl[4])
    for cup_x in (11, 15, 29, 33):
        c.rect(cup_x, 9, cup_x + 1, 11, orng[3])
        c.px(cup_x, 9, yl[5])

    # Centerpiece: Tall onion-domed hammered brass sherbet urn (cx=22, y=2..16)
    # Ice collar around base
    c.ellipse(22, 14.5, 5.5, 2.2, gl[4])
    c.ellipse(22, 14.0, 4.8, 1.8, gl[6])
    # Brass urn belly & onion dome
    c.ellipse(22, 10.5, 4.4, 4.5, orng[3])
    c.ellipse(21.2, 10.0, 3.2, 3.6, yl[4])
    c.ellipse(22, 6.0, 3.0, 2.5, yl[3])
    c.ellipse(21.4, 5.6, 2.0, 1.8, yl[5])
    # Finial spire
    c.vline(22, 2, 4, yl[4])
    c.px(22, 2, yl[5])
    # Front brass spigot
    c.rect(21, 12, 23, 14, yl[2])
    c.px(22, 13, yl[5])

    # Front spoked wooden wheel (cx=19, cy=24, r=5)
    c.ellipse(19, 24, 5.2, 5.2, wd[1])
    c.ellipse(19, 24, 4.2, 4.2, cd[4])
    c.ellipse(19, 24, 3.0, 3.0, tl[1])
    c.hline(15, 23, 24, cd[4])
    c.vline(19, 20, 28, cd[4])
    c.line(16, 21, 22, 27, cd[3])
    c.line(16, 27, 22, 21, cd[3])
    c.ellipse(19, 24, 1.5, 1.5, yl[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-fod-ash (2x2 = 32x32, Class B)
# Woven basket and stack of dry desert firewood billets beside charcoal sack.
# ---------------------------------------------------------------------------
def make_fod_ash() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    so = R["soil"]
    sw = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    ku = R["kuro"]
    rd = R["red"]

    c.shadow_ellipse(16, 28, 13, 2.5, wd[0])

    # Back-left plump burlap charcoal sack (x=4..16, y=6..24)
    c.ellipse(10, 18, 6.2, 6.5, so[2])
    c.ellipse(9.2, 17.5, 4.8, 5.2, so[3])
    c.ellipse(8.2, 16.5, 2.8, 3.5, so[4])
    # Rolled burlap collar & dark charcoal lumps inside mouth (y=6..12)
    c.ellipse(10, 10, 5.4, 2.8, sw[3])
    c.ellipse(10, 9.5, 4.4, 2.0, ku[1])
    for cx_l, cy_l in ((8, 9), (10, 8), (12, 9), (9, 10), (11, 10)):
        c.rect(cx_l, cy_l, cx_l + 1, cy_l + 1, ku[2])
        c.px(cx_l, cy_l, ku[4])
    # Red hemp tie cord around sack neck
    c.hline(6, 14, 12, rd[3])
    c.px(8, 12, rd[4])

    # Front-right stacked dry desert firewood billets (x=14..28, y=14..27)
    log_coords = (
        (16, 25), (20, 25), (24, 25),
        (18, 22), (22, 22), (25, 22),
        (19, 19), (23, 19),
    )
    for lx_c, ly_c in log_coords:
        # Log cylinder going up-right
        c.poly([(lx_c, ly_c - 2), (lx_c + 4, ly_c - 4), (lx_c + 4, ly_c), (lx_c, ly_c + 2)], wd[3])
        c.line(lx_c, ly_c - 2, lx_c + 4, ly_c - 4, cd[4])
        # Cut end-grain circle facing front-left
        c.ellipse(lx_c, ly_c, 1.9, 1.9, cr[4])
        c.px(lx_c, ly_c, cd[3])
        c.px(lx_c - 1, ly_c - 1, cr[5])
    # Hemp binding rope over stack
    c.line(20, 17, 23, 25, sw[4])

    # Front-left woven palm basket overflowing with palm-husk kindling (cx=9, y=17..27)
    c.ellipse(9, 25.5, 5.5, 2.5, sw[1])
    c.rect(4, 20, 14, 25, sw[2])
    c.ellipse(9, 20, 5.8, 2.5, sw[4])
    for wx in range(5, 14, 2):
        c.px(wx, 22, sw[4])
        c.px(wx + 1, 24, sw[3])
    # Crisp palm-bark & dry husk kindling sticks jutting out
    for kx0, ky0, kx1, ky1, kcol in (
        (6, 20, 5, 16, fw[4]),
        (8, 20, 8, 15, sw[5]),
        (10, 20, 12, 15, fw[3]),
        (11, 20, 13, 17, cd[5]),
        (7, 19, 10, 16, fw[5]),
    ):
        c.line(kx0, ky0, kx1, ky1, kcol)

    c.outline_silhouette(ink)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-fod-tnd", 3, 3, "Class A", make_fod_tnd),
    ("de-w01-fod-keb", 3, 2, "Class B", make_fod_keb),
    ("de-w01-fod-bak", 3, 2, "Class B", make_fod_bak),
    ("de-w01-fod-pot", 3, 2, "Class B", make_fod_pot),
    ("de-w01-fod-brd", 2, 2, "Class B", make_fod_brd),
    ("de-w01-fod-jce", 3, 2, "Class B", make_fod_jce),
    ("de-w01-fod-tbl", 3, 2, "Class B", make_fod_tbl),
    ("de-w01-fod-jar", 2, 2, "Class B", make_fod_jar),
    ("de-w01-fod-wat", 3, 2, "Class B", make_fod_wat),
    ("de-w01-fod-ash", 2, 2, "Class B", make_fod_ash),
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
    cell_w, cell_h = 336, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"DE01 Grand Bazaar & Caravanserai - Batch {BATCH_NAME} Tandoor & Bakery Stalls (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 30, 40, 255),
            outline=(84, 72, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 88, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 88, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 112, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 52, 255), outline=(122, 106, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 170, 166, 255))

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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
