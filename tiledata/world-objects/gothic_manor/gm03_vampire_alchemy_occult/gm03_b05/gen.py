#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b05.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b05
Title: 빅토리아 기이한 박물관·해부 모형·박제 새·화석·저주 인형 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects hang=true on cur-but & cur-msk)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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

    def cylinder(
        self,
        cx: float,
        y_top: int,
        y_bot: int,
        rx: float,
        ry: float,
        cols_body: list[RGBA],
        col_top: RGBA,
        col_rim: RGBA | None = None,
    ) -> None:
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        width = max(1, x1 - x0)
        n = len(cols_body)
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            idx = n - 1 if 0.15 <= t < 0.45 else (max(0, n - 2) if t < 0.72 else 0)
            self.vline(x, y_top, y_bot, cols_body[idx])
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        for y in range(y_bot, int(y_bot + ry + 2)):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - y_bot) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    t = (x - x0) / width
                    idx = max(0, n - 2) if 0.15 <= t < 0.55 else (max(0, n - 3) if t < 0.78 else 0)
                    self.px(x, y, cols_body[idx])
        if col_rim is not None:
            self.ellipse(cx, y_top, rx, ry, col_rim)
            self.ellipse(cx, y_top, max(1.0, rx - 1.0), max(0.8, ry - 0.8), col_top)
        else:
            self.ellipse(cx, y_top, rx, ry, col_top)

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
        self,
        col: RGBA,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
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
# 1. gm-w03-cur-skl (2x3 = 32x48, Class A)
# Victorian medical articulated ivory skeleton specimen suspended from a brass pole stand.
# ---------------------------------------------------------------------------
def make_cur_skl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    kr = R["kuro"]
    wh = R["white"]

    # Heavy 3/4 mahogany & brass medical stand base (cx=15.5, y=39..44)
    c.cylinder(15.5, 40, 43, 8.8, 2.5, [dw[1], dw[2], wd[2], fw[2]], wd[3], ch[6])
    # Brass caster feet
    for fx in (8, 15, 22):
        c.px(fx, 44, og[4])

    # Rear polished brass vertical support pole & top suspension hook (x=19..20, y=3..40)
    c.vline(19, 4, 40, og[4])
    c.vline(20, 4, 40, ch[4])
    c.hline(14, 19, 3, og[5])
    c.vline(14, 4, 6, ch[6])

    # --- Articulated Ivory Medical Skeleton Specimen (cx=14, y=6..39) ---
    # Cranium & mandible (x=12..16, y=6..12)
    c.ellipse(14.0, 8.5, 2.8, 2.5, cr[5])
    c.rect(13, 10, 15, 12, cr[4])
    c.px(13, 9, kr[0])  # left eye socket
    c.px(15, 9, kr[0])  # right eye socket
    c.px(14, 10, kr[1])

    # Cervical/thoracic spine & clavicles (y=13..24)
    c.vline(14, 13, 24, kn[3])
    c.hline(10, 18, 14, cr[5])  # shoulder clavicles
    # Articulated ribcage over dark thoracic cavity (x=11..17, y=15..20)
    c.rect(12, 15, 16, 20, kr[1])
    for ry in (15, 17, 19):
        c.hline(11, 17, ry, cr[5])
    c.vline(14, 15, 19, cr[6])  # sternum
    c.px(11, 20, cr[4])
    c.px(17, 20, cr[3])

    # Butterfly iliac pelvis (x=11..17, y=23..25)
    c.rect(11, 23, 13, 25, cr[4])
    c.rect(15, 23, 17, 25, cr[3])
    c.px(14, 24, kn[3])

    # Articulated arms (humerus, brass elbow pin, radius/ulna, bony fingers)
    c.vline(10, 15, 20, cr[5])
    c.px(10, 21, og[4])  # brass joint screw
    c.vline(9, 22, 26, cr[4])
    c.px(9, 27, cr[5])

    c.vline(18, 15, 20, cr[3])
    c.px(18, 21, ch[6])
    c.vline(18, 22, 26, kn[3])
    c.px(18, 27, cr[4])

    # Femurs, brass knee pins, tibias & tarsal feet hovering above base (y=26..39)
    for lx, hi in ((12, cr[5]), (16, cr[4])):
        c.vline(lx, 26, 31, hi)
        c.px(lx, 32, og[4])  # knee pin
        c.vline(lx, 33, 38, kn[4])
        c.hline(lx - 1, lx, 39, cr[5])

    c.outline_silhouette(kr[0], 5, 2, 26, 45)
    c.shadow_ellipse(16, 44, 9.8, 2.4, kr[0])

    # Post-outline ivory skull highlight & brass pole glint
    c.px(13, 7, wh[6])
    c.px(19, 8, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-cur-cab (3x4 = 48x64, Class A)
# Dark-wood cabinet of curiosities filled with skulls, shells, crystals, and antique masks.
# ---------------------------------------------------------------------------
def make_cur_cab() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    st = R["stone"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    bl = R["blue"]
    gr = R["green"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    wh = R["white"]

    # Main mahogany cabinet carcass (x=5..42, y=5..59)
    c.rect(5, 5, 42, 59, dw[2])

    # Class A 7px parallel rectangular 3/4 mahogany top plane (y=5..11) + brass finial crest
    c.rect(4, 5, 43, 11, wd[3])
    c.hline(4, 43, 5, wd[4])
    c.vline(4, 5, 11, wd[4])
    c.hline(4, 43, 11, fw[3])
    c.hline(4, 43, 12, dw[1])
    # Victorian brass pediment crest ornament (x=20..27, y=2..5)
    c.rect(20, 4, 27, 5, dw[3])
    c.rect(22, 2, 25, 4, ch[6])
    c.px(23, 2, og[5])

    # Lower double storage drawers & bracket feet (y=48..60)
    c.hline(5, 42, 47, fw[2])
    c.rect(6, 48, 41, 57, dw[2])
    c.rect(8, 49, 22, 55, wd[2])
    c.rect(25, 49, 39, 55, wd[2])
    c.rect(14, 52, 16, 53, og[4])
    c.rect(31, 52, 33, 53, og[4])
    c.rect(4, 57, 43, 59, wd[2])
    c.rect(5, 59, 9, 60, dw[1])
    c.rect(38, 59, 42, 60, dw[1])

    # Three deep burgundy-velvet curiosity shelves inside vitrine (y=13..22, y=25..34, y=37..46)
    for sy0, sy1 in ((13, 22), (25, 34), (37, 46)):
        c.rect(8, sy0, 39, sy1, mp[0])
        c.hline(8, 39, sy0, dw[0])
        if sy1 < 46:
            c.hline(7, 40, sy1 + 1, wd[3])
            c.hline(7, 40, sy1 + 2, dw[1])

    # --- Shelf 1 (y=13..22): Horned skull, glowing blue-cyan quartz cluster, nautilus shell ---
    # Horned ram/gazelle skull (x=10..17)
    c.rect(12, 18, 15, 21, cr[5])
    c.line(12, 18, 9, 15, cr[3])
    c.line(15, 18, 18, 15, cr[3])
    c.px(12, 20, dw[0])
    c.px(15, 20, dw[0])
    # Glowing blue crystal cluster (x=20..26)
    c.vline(21, 17, 22, bl[3])
    c.rect(22, 15, 23, 22, bl[4])
    c.vline(25, 18, 22, gl[5])
    # Golden spiral nautilus shell (x=30..37)
    c.ellipse(33.5, 19, 3.2, 2.8, cr[5])
    c.ellipse(33.0, 19, 1.8, 1.6, ch[6])

    # --- Shelf 2 (y=25..34): Porcelain theatrical mask, ammonite stone fossil, red coral, emerald jar ---
    # Pale porcelain mask on mini stand (x=10..14)
    c.ellipse(12, 29, 2.2, 2.8, wh[5])
    c.px(11, 29, dw[0])
    c.px(13, 29, dw[0])
    c.vline(12, 32, 34, ch[5])
    # Spiral stone ammonite fossil (x=17..22)
    c.ellipse(19.5, 31, 2.8, 2.8, st[3])
    c.px(19, 30, st[5])
    c.px(20, 31, st[1])
    # Branching crimson blood-coral specimen (x=26..31)
    c.vline(28, 28, 33, rd[3])
    c.line(28, 31, 26, 28, rd[4])
    c.line(28, 30, 31, 27, rd[3])
    c.hline(27, 29, 34, kr[3])
    # Glowing emerald curiosity jar (x=34..38)
    c.rect(34, 28, 38, 34, gr[3])
    c.hline(34, 38, 27, ch[6])

    # --- Shelf 3 (y=37..46): Taxidermy raven, brass armillary sphere, bone relic & sealed tome ---
    # Perched black taxidermy raven (x=10..17, y=39..46)
    c.ellipse(13, 42, 2.5, 2.0, kr[3])
    c.ellipse(15, 40, 1.5, 1.5, kr[4])
    c.hline(17, 18, 40, og[4])  # raven beak
    c.line(11, 43, 9, 45, kr[2])  # tail feathers
    c.hline(11, 15, 46, wd[3])
    # Brass armillary globe (x=21..27)
    c.ellipse(25, 41, 2.8, 2.8, ch[6])
    c.px(25, 41, og[5])
    c.hline(23, 27, 45, ch[5])
    # Red-bound occult folio & ivory skull relic (x=31..38)
    c.rect(31, 43, 37, 46, rd[2])
    c.rect(33, 40, 36, 42, cr[5])

    # Central double-door mahogany mullion + brass espagnolette locking bar & glass highlights
    c.rect(5, 12, 7, 47, wd[2])
    c.rect(40, 12, 42, 47, dw[3])
    c.vline(23, 13, 47, wd[2])
    c.vline(24, 13, 47, ch[6])  # brass lock rod
    c.px(24, 29, og[5])

    c.outline_silhouette(dw[0], 3, 1, 44, 61)
    c.shadow_under(5, 44, 61, 62, kr[0])

    # Post-outline glass door reflections & glowing crystal/emerald accents
    c.px(22, 16, gl[6])
    c.px(23, 15, wh[6])
    c.px(35, 30, gr[5])
    c.px(28, 28, rd[5])
    c.line(9, 18, 13, 14, gl[5])
    c.line(27, 42, 31, 38, gl[4])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-cur-dol (2x3 = 32x48, Class A)
# Eerie antique Victorian porcelain doll in burgundy lace dress seated inside glass display case.
# ---------------------------------------------------------------------------
def make_cur_dol() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]

    # Carved dark-walnut 3/4 pedestal base (x=4..27, y=35..44 -> 5px 3/4 top y=35..39)
    c.rect(4, 35, 27, 39, wd[3])
    c.hline(4, 27, 35, wd[4])
    c.rect(6, 36, 25, 38, mp[1])  # velvet vitrine floor
    c.hline(4, 27, 39, fw[3])
    c.rect(4, 40, 27, 43, dw[2])
    c.rect(13, 41, 18, 42, ch[6])  # brass nameplate
    c.rect(5, 43, 8, 45, dw[1])
    c.rect(23, 43, 26, 45, dw[1])

    # Dark-tinted glass display case interior (x=6..25, y=8..37)
    c.rect(6, 8, 25, 37, gl[0])

    # --- Seated Haunted Victorian Porcelain Doll (cx=15.5, y=10..37) ---
    # Tiered burgundy-velvet & white-lace Victorian gown skirt spread on cushion (x=9..22, y=25..36)
    c.poly([(12, 24), (19, 24), (22, 35), (9, 35)], mp[2])
    c.poly([(13, 24), (16, 24), (15, 35), (10, 35)], rd[2])
    c.hline(9, 22, 31, cr[4])   # upper lace tier ruffle
    c.hline(9, 22, 35, wh[5])   # bottom lace petticoat trim
    # Tiny black button boots peeking out at bottom front (y=36..37)
    c.rect(12, 36, 13, 37, kr[2])
    c.rect(17, 36, 18, 37, kr[2])

    # Burgundy puffed-sleeve bodice, white lace bib collar & porcelain hands (y=20..25)
    c.rect(11, 20, 20, 24, mp[2])
    c.rect(14, 20, 17, 23, wh[5])  # white lace jabot
    c.px(15, 21, rd[4])            # ruby cameo brooch at throat!
    c.px(11, 24, wh[5])            # left porcelain hand
    c.px(20, 24, cr[5])            # right porcelain hand

    # Dark curly ringlets & burgundy lace bonnet framing bisque porcelain head (y=10..19)
    c.ellipse(15.5, 14.5, 5.5, 4.5, mp[2])  # burgundy bonnet halo
    c.hline(12, 19, 10, rd[3])
    c.rect(10, 14, 12, 20, dw[1])  # left dark hair ringlets
    c.rect(19, 14, 21, 20, dw[1])  # right dark hair ringlets
    # Pale bisque porcelain face (x=12..19, y=12..18)
    c.ellipse(15.5, 15.5, 3.6, 3.5, wh[5])
    c.hline(13, 18, 13, cr[5])
    # Uncanny oversized dark doll eyes + tiny porcelain crack
    c.rect(13, 15, 14, 16, kr[0])
    c.rect(17, 15, 18, 16, kr[0])
    c.px(15, 18, rd[3])  # tiny rosebud lips
    c.line(17, 13, 16, 14, kn_col := R["kinari"][2])  # subtle hairline porcelain crack

    # Vitrine 5px 3/4 mahogany-and-glass top hood + slim brass corner bars (x=5..26, y=4..38)
    c.rect(5, 4, 26, 8, wd[3])
    c.rect(7, 5, 24, 7, gl[3])
    c.hline(5, 26, 4, wd[4])
    c.hline(5, 26, 8, ch[6])
    c.vline(5, 8, 37, ch[6])
    c.vline(26, 8, 37, ch[4])
    c.hline(5, 26, 38, ch[5])

    c.outline_silhouette(dw[0], 3, 3, 28, 46)
    c.shadow_under(5, 28, 45, 46, kr[0])

    # Post-outline eerie crimson glint in doll's dark eyes & glass case reflection!
    c.px(14, 15, rd[5])
    c.px(18, 15, rd[5])
    c.line(7, 14, 11, 10, gl[5])
    c.px(8, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-cur-owl (2x3 = 32x48, Class A)
# Carved walnut pedestal topped with glass cloche encasing a pale taxidermy owl.
# ---------------------------------------------------------------------------
def make_cur_owl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]

    # Turned Victorian walnut pedestal column & 3/4 elliptical cloche base (cx=15.5, y=28..45)
    c.cylinder(15.5, 41, 44, 9.2, 2.6, [dw[1], dw[2], wd[2], fw[2]], wd[3], dw[3])
    c.cylinder(15.5, 31, 41, 4.0, 1.5, [dw[1], wd[2], wd[3], fw[2]], wd[3])
    c.hline(11, 20, 36, ch[6])  # brass pedestal ring
    # Wide 3/4 elliptical walnut cloche seat platform (cy=29.5, rx=9.8, ry=3.2)
    c.ellipse(15.5, 30.2, 9.8, 3.2, dw[2])
    c.ellipse(15.5, 29.2, 9.8, 3.2, ch[6])
    c.ellipse(15.5, 29.0, 8.8, 2.5, wd[3])

    # Arched blown-glass bell cloche dome backdrop (x=7..24, y=5..29)
    c.rect(7, 13, 24, 28, gl[1])
    c.ellipse(15.5, 13, 8.5, 8.0, gl[1])
    c.ellipse(15.5, 28.8, 8.5, 2.3, gl[2])

    # Gnarled dark-wood taxidermy perch inside cloche (x=10..22, y=22..28)
    c.vline(15, 23, 28, dw[2])
    c.line(10, 24, 21, 22, wd[3])
    c.line(10, 25, 21, 23, dw[2])

    # --- Pale Snowy Taxidermy Owl perched inside glass dome (cx=15.5, y=10..26) ---
    # Snowy owl body & folded speckled wings
    c.ellipse(15.5, 19.0, 4.2, 5.2, wh[5])
    c.ellipse(16.8, 19.5, 2.8, 4.5, cw[3])  # shaded wing on right
    c.rect(14, 23, 17, 26, cw[4])           # tail feathers behind perch
    # Barred dark-slate snowy-owl wing speckles
    for sx, sy in ((13, 18), (16, 17), (18, 19), (15, 20), (17, 21)):
        c.px(sx, sy, kr[3])
    # Rounded snowy head & heart-shaped facial disk (y=10..15)
    c.ellipse(15.0, 13.0, 3.4, 3.0, wh[6])
    c.hline(13, 17, 12, cw[4])
    c.px(15, 14, kr[2])  # dark hooked beak
    # Talons gripping perch
    c.px(14, 23, ch[6])
    c.px(16, 23, ch[6])

    # Glass bell-jar outer rim highlights
    c.vline(7, 13, 28, gl[4])
    c.vline(24, 13, 28, gl[3])
    for i in range(32):
        ang = math.pi * (1.0 + i / 31.0)
        gx = int(round(15.5 + 8.5 * math.cos(ang)))
        gy = int(round(13.0 + 8.0 * math.sin(ang)))
        c.px(gx, gy, gl[4] if gx < 17 else gl[3])

    c.outline_silhouette(dw[0], 4, 3, 27, 46)
    c.shadow_ellipse(16, 44, 10.2, 2.5, kr[0])

    # Post-outline golden-amber glass owl eyes & curved bell-jar specular arc!
    c.px(13, 13, og[5])
    c.px(16, 13, og[5])
    c.vline(9, 14, 25, gl[6])
    c.line(9, 13, 12, 8, wh[6])
    c.px(9, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-cur-but (2x2 = 32x32, Class B, hang=true)
# Mahogany wall shadowbox displaying pinned gothic death's-head moths and blue butterflies.
# ---------------------------------------------------------------------------
def make_cur_but() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    bl = R["blue"]
    gl = R["glass"]
    wh = R["white"]
    kr = R["kuro"]

    # Wall-mounted entomology shadowbox (hang=true: brass wall ring + 3px 3/4 top frame ledge)
    c.rect(15, 2, 16, 3, ch[6])
    # 3px 3/4 top frame thickness (y=4..6)
    c.rect(4, 4, 27, 6, wd[4])
    c.hline(4, 27, 6, fw[3])
    # Deep mahogany shadowbox front frame (x=4..27, y=7..28)
    c.rect(4, 7, 27, 28, dw[2])
    c.frame(5, 8, 26, 27, ch[6])  # inner gilded fillet

    # Aged ivory entomology mounting card inside box (x=6..25, y=9..26)
    c.rect(6, 9, 25, 26, cr[5])
    c.hline(6, 25, 9, kn[2])  # inner shadow from top frame depth!
    c.vline(6, 9, 26, kn[3])

    # --- Specimen 1 (Top Center): Gothic Death's-Head Hawkmoth (x=9..22, y=10..16) ---
    # Upper dark-velvet & russet forewings
    c.poly([(15, 13), (9, 10), (8, 13), (14, 14)], dw[2])
    c.poly([(16, 13), (22, 10), (23, 13), (17, 14)], dw[2])
    c.line(10, 11, 13, 12, ch[5])
    c.line(21, 11, 18, 12, ch[5])
    # Golden-amber lower hindwings
    c.rect(11, 14, 14, 15, og[4])
    c.rect(17, 14, 20, 15, og[4])
    # Moth thorax & striped abdomen + iconic tiny white skull mark on back!
    c.rect(15, 11, 16, 16, dw[1])
    c.px(15, 15, og[4])
    c.hline(12, 19, 17, kn[2])  # Latin taxonomy label strip

    # --- Specimens 2 & 3 (Bottom Left & Right): Iridescent Blue Morpho Butterflies (y=19..24) ---
    for bx in (10, 21):
        # Left & right butterfly wings
        c.rect(bx - 3, 19, bx - 1, 21, bl[4])
        c.rect(bx + 1, 19, bx + 3, 21, bl[4])
        c.rect(bx - 2, 22, bx - 1, 23, bl[3])
        c.rect(bx + 1, 22, bx + 2, 23, bl[3])
        c.px(bx - 2, 20, gl[6])
        c.px(bx + 2, 20, gl[6])
        c.vline(bx, 19, 23, kr[1])
        c.hline(bx - 2, bx + 2, 25, kn[2])  # tiny specimen label

    c.outline_silhouette(dw[0], 3, 1, 28, 29)
    # 1px wall shadow immediately under bottom frame edge
    c.shadow_under(5, 27, 29, 29, kr[0])

    # Post-outline Death's-Head white skull mark, brass pinheads & glass reflection!
    c.px(15, 12, wh[6])
    c.px(16, 12, cr[6])
    c.px(15, 13, og[5])  # brass entomology pin
    c.line(7, 14, 11, 10, gl[6])
    c.px(8, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-cur-mum (2x3 = 32x48, Class A)
# Upright ornate painted antique sarcophagus curiosity standing in collector's gallery.
# ---------------------------------------------------------------------------
def make_cur_mum() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["stone"]
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    tl = R["teal"]
    rd = R["red"]
    kn = R["kinari"]
    wh = R["white"]

    # Stepped dark-stone museum display plinth (x=5..26, y=39..45 -> 4px 3/4 top y=39..42)
    c.rect(5, 39, 26, 42, kr[3])
    c.hline(5, 26, 39, st[3])
    c.rect(4, 43, 27, 45, kr[2])
    c.rect(13, 43, 18, 44, ch[6])  # brass museum plaque

    # --- Upright Painted Antique Sarcophagus (cx=15.5, y=4..40) ---
    # 3/4 rear/top wood-and-stone sarcophagus box depth (shifted 2px up-right/top so it has true 3D thickness!)
    c.ellipse(15.5, 7.5, 6.2, 3.5, ch[4])
    c.poly([(8, 12), (23, 12), (21, 39), (10, 39)], dw[2])

    # Front sculpted anthropoid lid silhouette
    # Broad nemes royal headdress (x=8..23, y=6..16)
    c.ellipse(15.5, 9.5, 6.5, 4.2, nv[2])
    c.rect(8, 10, 23, 16, nv[2])
    # Alternating gold & lapis-navy horizontal nemes stripes on left/right lappets
    for sy in range(7, 17, 2):
        x0 = 9 if sy < 10 else 8
        x1 = 22 if sy < 10 else 23
        c.hline(x0, x1, sy, og[4] if sy < 13 else ch[6])
    # Golden uraeus cobra emblem at brow
    c.rect(15, 6, 16, 8, og[5])

    # Sculpted gilded pharaoh death-mask face (x=12..19, y=9..14)
    c.rect(13, 9, 18, 13, og[4])
    c.vline(14, 9, 13, og[5])
    c.px(13, 10, kr[0])  # kohl eye left
    c.px(17, 10, kr[0])  # kohl eye right
    c.vline(15, 14, 16, ch[6])  # braided royal beard

    # Wide jeweled turquoise, crimson & gold wesekh collar (x=9..22, y=16..19)
    c.hline(9, 22, 16, tl[4])
    c.hline(9, 22, 17, rd[3])
    c.hline(10, 21, 18, og[4])

    # Tapering painted lower mummy case body (y=19..39)
    for y in range(19, 40):
        t = (y - 19) / 20.0
        hw = int(round(6.8 - 1.8 * t))
        c.hline(15 - hw, 16 + hw, y, ch[5])
        c.hline(15 - hw + 1, 15, y, ch[6])
    # Central vertical hieroglyphic gold column & turquoise winged scarab panels
    c.rect(14, 22, 17, 38, og[4])
    for hy in range(23, 38, 3):
        c.hline(15, 16, hy, nv[2])
    c.rect(11, 24, 13, 27, tl[3])
    c.rect(18, 24, 20, 27, tl[2])
    c.rect(11, 30, 13, 33, rd[2])
    c.rect(18, 30, 20, 33, rd[2])

    # Crossed golden crook & flail over chest (y=19..22)
    c.line(12, 22, 18, 19, og[5])
    c.line(19, 22, 13, 19, og[5])

    # Slightly ajar shadow seam along right lid edge revealing ancient linen strip!
    c.vline(21, 18, 34, dw[0])
    c.vline(20, 22, 29, kn[4])

    c.outline_silhouette(dw[0], 3, 3, 28, 46)
    c.shadow_under(5, 28, 45, 46, kr[0])

    # Post-outline golden mask gleam & ruby uraeus jewel
    c.px(14, 9, wh[6])
    c.px(15, 7, rd[5])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-cur-msk (3x2 = 48x32, Class B, hang=true)
# Velvet wall plaque displaying a long-beaked plague doctor mask and silver masquerade masks.
# ---------------------------------------------------------------------------
def make_cur_msk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    gl = R["glass"]
    wh = R["white"]

    # Wall-mounted curiosity mask plaque (hang=true: 3px 3/4 top walnut bevel, NO floor base!)
    c.chamfer_rect(4, 4, 43, 7, 3, wd[4])
    c.chamfer_rect(4, 6, 43, 27, 3, dw[2])
    c.chamfer_rect(6, 8, 41, 25, 2, ch[6])
    c.chamfer_rect(7, 9, 40, 24, 2, mp[1])  # plush dark-burgundy velvet field
    # Brass corner studs on walnut plaque
    for bx, by in ((8, 7), (39, 7), (8, 25), (39, 25)):
        c.px(bx, by, og[4])

    # --- Left Mask (x=9..16, y=11..21): Antique-Silver Phantom Half-Masquerade Mask ---
    c.ellipse(12.5, 15.5, 3.5, 4.2, ib[5])
    c.vline(11, 12, 19, ib[7])
    c.hline(10, 15, 11, og[4])  # gilded filigree crown trim
    c.rect(10, 14, 11, 15, kr[0])
    c.rect(14, 14, 15, 15, kr[0])
    c.rect(13, 17, 15, 19, mp[1])  # cutaway phantom half-jaw!

    # --- Centerpiece (x=19..28, y=9..25): Long-Beaked Victorian Plague Doctor Mask ---
    # Dark stitched-leather brow & cranium hood
    c.ellipse(23.5, 13.5, 4.5, 3.8, kr[3])
    c.hline(21, 26, 10, kr[4])
    # Twin brass-rimmed glass goggle eyepieces
    c.ellipse(21.0, 14.0, 2.0, 2.0, ch[6])
    c.ellipse(26.0, 14.0, 2.0, 2.0, ch[6])
    c.rect(20, 14, 21, 14, rd[3])
    c.rect(26, 14, 26, 14, rd[3])
    # Long curved 3D avian leather beak projecting downward-forward (y=15..25)
    c.poly([(21, 15), (26, 15), (25, 22), (24, 25), (22, 22)], kr[2])
    c.poly([(21, 15), (23.5, 15), (23.5, 25), (22, 22)], kr[4])  # left-lit ridge of 3D beak!
    c.vline(23, 15, 24, ib[5])  # central stitched brass-rivet ridge
    c.px(22, 20, og[4])
    c.px(25, 20, ch[5])

    # --- Right Mask (x=31..38, y=11..21): Gilded Ivory Venetian Jester/Bauta Mask ---
    c.poly([(31, 12), (38, 12), (37, 20), (34.5, 21), (32, 20)], cr[5])
    c.hline(31, 38, 11, og[4])
    c.px(31, 10, og[5])  # horn point left
    c.px(38, 10, ch[6])  # horn point right
    c.rect(32, 14, 33, 15, kr[0])
    c.rect(36, 14, 37, 15, kr[0])
    c.px(33, 17, rd[4])  # crimson tear mark

    c.outline_silhouette(dw[0], 3, 3, 44, 28)
    c.shadow_under(7, 41, 28, 29, kr[0])

    # Post-outline eerie crimson goggle lens glints & silver mask sheen
    c.px(21, 14, rd[5])
    c.px(26, 14, rd[5])
    c.px(20, 13, wh[6])
    c.px(11, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-cur-glv (2x2 = 32x32, Class B)
# Velvet table display protecting an eerie pulsing ruby pendant inside brass glass box.
# ---------------------------------------------------------------------------
def make_cur_glv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    ib = R["ibushi"]
    wh = R["white"]
    kr = R["kuro"]

    # Velvet-draped dark display table base (x=4..27, y=19..29 -> 5px 3/4 velvet top y=19..23)
    c.rect(4, 19, 27, 23, mp[2])
    c.hline(4, 27, 19, rd[2])
    c.hline(4, 27, 23, og[4])  # gold brocade trim along front edge
    c.rect(4, 24, 27, 28, dw[2])
    c.hline(4, 27, 24, dw[1])
    # Gold corner tassels & carved feet
    for tx in (5, 26):
        c.vline(tx, 24, 26, og[4])
    c.rect(4, 28, 7, 29, dw[1])
    c.rect(24, 28, 27, 29, dw[1])

    # Brass-framed glass jewelry casket interior (x=6..25, y=5..21)
    c.rect(7, 9, 24, 21, gl[0])
    # Dark obsidian-velvet jeweler's neck-bust stand inside box (x=11..20, y=11..20)
    c.poly([(13, 11), (18, 11), (20, 20), (11, 20)], kr[1])
    c.line(13, 11, 11, 19, kr[3])

    # Silver chain & cursed pulsing Blood-Ruby Amulet Pendant on bust (cx=15.5, cy=16)
    c.line(13, 12, 15, 15, ib[6])
    c.line(18, 12, 16, 15, ib[5])
    # Gold bezel & crimson aura around ruby
    c.ellipse(15.5, 16.5, 2.8, 3.0, rd[1])
    c.rect(14, 15, 17, 18, og[4])
    c.rect(15, 15, 16, 18, rd[3])

    # Brass & glass 5px 3/4 casket top lid + slim brass mullions (x=6..25, y=5..21)
    c.rect(6, 5, 25, 9, gl[2])
    c.frame(6, 5, 25, 9, ch[6])
    c.hline(7, 24, 5, og[4])
    c.hline(7, 24, 6, gl[4])
    c.vline(6, 9, 21, ch[6])
    c.vline(25, 9, 21, ch[4])
    c.hline(6, 25, 21, ch[6])

    c.outline_silhouette(dw[0], 3, 4, 28, 30)
    c.shadow_under(5, 28, 29, 30, kr[0])

    # Post-outline pulsing crimson pendant core & crisp glass casket reflection
    c.px(15, 16, rd[5])
    c.px(16, 17, rd[4])
    c.px(15, 15, wh[6])
    c.px(13, 17, rd[3])  # subtle red pulse glow
    c.px(18, 17, rd[3])
    c.line(8, 13, 11, 10, gl[5])
    c.px(9, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-cur-hrs (3x2 = 48x32, Class B)
# Dark desk holding skull candle, brass calipers, bottled tentacle, and open sketchbook.
# ---------------------------------------------------------------------------
def make_cur_hrs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    tl = R["teal"]
    pk = R["pink"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    kr = R["kuro"]

    # Rear recessed legs & front carved dark-walnut desk legs
    for lx in (7, 38):
        c.rect(lx, 21, lx + 2, 26, dw[1])
    for lx in (4, 23, 41):
        c.rect(lx, 22, lx + 2, 29, dw[2])
        c.vline(lx, 22, 28, wd[3])

    # Twin desk drawers front apron (x=4..43, y=18..23)
    c.rect(4, 18, 43, 22, dw[2])
    c.hline(4, 43, 18, dw[0])
    for dx0, dx1 in ((8, 21), (27, 40)):
        c.rect(dx0, 19, dx1, 21, wd[2])
        c.px((dx0 + dx1) // 2, 20, ch[6])

    # Parallel rectangular 3/4 dark-walnut desktop (x=3..44, y=9..17 -> 8px top + 1px lip)
    c.rect(3, 9, 44, 16, wd[2])
    c.hline(3, 44, 9, wd[4])
    c.vline(3, 9, 16, wd[3])
    c.hline(4, 43, 12, dw[3])
    c.hline(3, 44, 16, fw[2])
    c.hline(3, 44, 17, dw[1])

    # --- Oddity Study Items on Desktop ---
    # 1) Left (x=6..11, y=5..14): Human Skull topped with dripping crimson ritual candle!
    c.rect(6, 10, 10, 13, cr[5])
    c.hline(7, 9, 9, cr[6])
    c.hline(7, 9, 14, cr[3])
    c.px(7, 12, dw[0])
    c.px(9, 12, dw[0])
    c.rect(7, 6, 9, 9, rd[2])  # red candle melted onto skull crown
    c.vline(7, 6, 10, rd[3])

    # 2) Center-left (x=13..19, y=5..14): Bottled Tentacle Specimen Jar!
    c.cylinder(16.0, 6, 14, 3.0, 1.1, [tl[1], tl[2], tl[3], tl[4]], tl[4], gl[5])
    c.hline(14, 18, 5, ch[6])  # brass jar lid
    # Coiled pink-purple tentacle curving upward inside teal jar
    c.line(15, 13, 17, 10, pk[3])
    c.line(17, 10, 15, 8, pk[4])
    c.px(16, 11, pk[5])

    # 3) Center-right (x=22..33, y=10..15): Open Ivory Anatomical Sketchbook + Quill Inkwell
    c.rect(22, 10, 27, 15, cr[5])  # left page
    c.rect(28, 10, 33, 15, kn[4])  # right page
    c.vline(27, 10, 15, kn[2])     # book gutter
    # Tiny inked occult diagram & red blood-ink annotation on pages
    c.rect(24, 11, 25, 13, dw[2])
    c.hline(29, 31, 12, rd[3])
    c.hline(29, 32, 14, dw[2])
    # Inkwell & white feather quill (x=33..35, y=6..10)
    c.rect(33, 9, 34, 10, kr[3])
    c.line(34, 8, 36, 5, wh[5])

    # 4) Far-right (x=36..41, y=11..15): Gleaming Brass Measuring Calipers
    c.line(38, 11, 36, 14, og[4])
    c.line(38, 11, 41, 14, ch[6])
    c.px(38, 11, og[5])
    c.px(37, 15, og[4])
    c.px(40, 15, ch[6])

    c.outline_silhouette(dw[0], 2, 2, 45, 30)
    c.shadow_under(4, 44, 29, 30, kr[0])

    # Post-outline skull candle flame & specimen jar glass glint
    c.px(8, 5, og[4])
    c.px(8, 4, og[5])
    c.px(8, 5, wh[6])
    c.vline(14, 7, 13, gl[6])
    c.px(14, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-cur-aut (2x3 = 32x48, Class A)
# Victorian glass-and-mahogany clockwork automaton fortune-teller cabinet.
# ---------------------------------------------------------------------------
def make_cur_aut() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]

    # Lower mahogany coin-operated mechanism cabinet (x=5..26, y=30..45)
    c.rect(4, 42, 27, 45, dw[1])
    c.hline(4, 27, 42, wd[3])
    c.rect(5, 31, 26, 42, dw[2])
    c.vline(5, 31, 42, wd[3])
    # 3px 3/4 mahogany mid-counter ledge (y=29..31)
    c.rect(4, 29, 27, 31, fw[2])
    c.hline(4, 27, 29, fw[3])
    c.hline(4, 27, 31, ch[6])
    # Front left: brass coin slot & dispensed white fortune card (x=8..13, y=34..39)
    c.rect(8, 34, 13, 39, ch[5])
    c.vline(10, 35, 36, dw[0])     # coin slot
    c.rect(9, 38, 12, 40, wh[5])   # dispensed paper fortune ticket!
    # Front right: glazed clockwork gear inspection window (x=16..23, y=34..40)
    c.frame(15, 33, 24, 40, ch[6])
    c.rect(16, 34, 23, 39, kr[1])
    c.ellipse(19, 36.5, 2.5, 2.5, og[4])  # visible brass cogwheel
    c.px(19, 36, kr[1])
    c.ellipse(22, 38, 1.5, 1.5, ch[6])

    # Upper glazed mahogany & brass fortune-teller booth (x=5..26, y=4..29)
    # Class A 6px parallel rectangular 3/4 mahogany roof hood (y=4..9) + gilded marquee
    c.rect(4, 4, 27, 9, wd[3])
    c.hline(4, 27, 4, wd[4])
    c.vline(4, 4, 9, wd[4])
    c.hline(4, 27, 9, og[4])
    # Gilded marquee header frieze (y=10..12)
    c.rect(5, 10, 26, 12, mp[2])
    c.hline(7, 24, 11, og[5])

    # Booth interior backdrop & draped crimson stage curtains (x=7..24, y=13..28)
    c.rect(7, 13, 24, 28, nv[0])
    # Left & right velvet stage curtains
    c.poly([(7, 13), (10, 13), (8, 22), (7, 28)], rd[2])
    c.poly([(24, 13), (21, 13), (23, 22), (24, 28)], mp[2])

    # --- Clockwork Mystic Automaton Seer inside Booth (cx=15.5, y=13..28) ---
    # Jeweled crimson & gold turban + porcelain automaton face (y=13..19)
    c.ellipse(15.5, 15.0, 3.2, 2.2, rd[3])
    c.hline(13, 18, 14, og[4])
    c.rect(14, 16, 17, 19, cr[5])
    c.px(14, 17, kr[0])
    c.px(17, 17, kr[0])
    # Golden-brocade robe & exposed brass clockwork chest heart (y=20..26)
    c.poly([(11, 20), (20, 20), (21, 27), (10, 27)], nv[2])
    c.vline(13, 20, 26, og[4])
    c.vline(18, 20, 26, ch[6])
    c.rect(14, 21, 17, 23, ch[6])  # exposed brass chest gearwork!
    c.px(15, 22, og[5])
    # Articulated brass hands hovering over glowing cyan crystal ball on booth table (y=24..28)
    c.px(12, 25, og[4])
    c.px(19, 25, og[4])
    c.ellipse(15.5, 26.0, 2.4, 2.2, gl[4])
    c.hline(13, 18, 28, ch[6])

    # Outer mahogany booth pillars & brass trim
    c.vline(5, 10, 28, wd[3])
    c.vline(6, 13, 28, ch[6])
    c.vline(26, 10, 28, dw[2])
    c.vline(25, 13, 28, ch[4])

    c.outline_silhouette(dw[0], 3, 3, 28, 46)
    c.shadow_under(5, 28, 45, 46, kr[0])

    # Post-outline glowing crystal ball, turban ruby jewel & glass booth reflection!
    c.px(15, 14, rd[5])
    c.px(15, 13, wh[6])
    c.px(15, 26, gl[6])
    c.px(15, 25, wh[6])
    c.line(8, 18, 11, 15, gl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-cur-skl", 2, 3, "Class A", make_cur_skl),
    ("gm-w03-cur-cab", 3, 4, "Class A", make_cur_cab),
    ("gm-w03-cur-dol", 2, 3, "Class A", make_cur_dol),
    ("gm-w03-cur-owl", 2, 3, "Class A", make_cur_owl),
    ("gm-w03-cur-but", 2, 2, "Class B (hang)", make_cur_but),
    ("gm-w03-cur-mum", 2, 3, "Class A", make_cur_mum),
    ("gm-w03-cur-msk", 3, 2, "Class B (hang)", make_cur_msk),
    ("gm-w03-cur-glv", 2, 2, "Class B", make_cur_glv),
    ("gm-w03-cur-hrs", 3, 2, "Class B", make_cur_hrs),
    ("gm-w03-cur-aut", 2, 3, "Class A", make_cur_aut),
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
    cell_w, cell_h = 336, 416
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b05 Victorian Cabinet of Curiosities (4x QA | gothic-manor.json)",
        fill=(228, 234, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 30, 44, 255),
            outline=(62, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 45, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 56, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 40, 56, 255), outline=(108, 122, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(232, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 196, 255))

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

    verify_against_catalog("gm03_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
