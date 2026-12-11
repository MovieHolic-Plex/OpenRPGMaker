#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b03.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b03
Title: 뱀파이어 영주 알현실·진홍 옥좌·박쥐 문장 배너·혈주 분수 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects decal=true on vmp-dai & hang=true on vmp-prf)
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
# 1. gm-w03-vmp-thr (3x4 = 48x64, Class A)
# Imposing towering ebony-and-crimson throne framed by spread obsidian bat wings and gold spikes.
# ---------------------------------------------------------------------------
def make_vmp_thr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kr = R["kuro"]
    ib = R["ibushi"]
    dw = R["darkwood"]
    wd = R["wood"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # --- Spread Sculpted Obsidian Bat Wings framing upper throne (y=8..35) ---
    # Left obsidian wing (x=2..14, y=9..34)
    c.poly([(14, 16), (9, 10), (3, 12), (2, 20), (6, 26), (5, 32), (14, 34)], kr[2])
    c.line(13, 16, 9, 10, kr[5])
    c.line(9, 10, 3, 12, kr[4])
    c.line(9, 11, 4, 19, kr[4])  # inner wing bone rib
    c.line(10, 14, 7, 26, kr[3])
    c.px(9, 9, og[4])  # gold wing-claw spur
    c.px(3, 11, ib[5])

    # Right obsidian wing (x=33..45, y=9..34)
    c.poly([(33, 16), (38, 10), (44, 12), (45, 20), (41, 26), (42, 32), (33, 34)], kr[1])
    c.line(34, 16, 38, 10, kr[4])
    c.line(38, 10, 44, 12, kr[3])
    c.line(38, 11, 43, 19, kr[3])
    c.line(37, 14, 40, 26, kr[2])
    c.px(38, 9, og[4])
    c.px(44, 11, ib[4])

    # Stepped ebony & crimson-runner foot plinth (x=6..41, y=53..60)
    c.rect(6, 53, 41, 56, kr[3])
    c.hline(6, 41, 53, kr[4])
    c.rect(6, 57, 41, 60, kr[1])
    c.rect(16, 53, 31, 60, mp[2])  # royal carpet strip under throne
    c.vline(16, 53, 60, ch[6])
    c.vline(31, 53, 60, ch[5])

    # Towering Gothic pointed-arch ebony backrest frame (x=12..35, y=4..42)
    c.rect(12, 13, 35, 42, dw[2])
    # Pointed Gothic crown arch (y=4..13)
    for dy in range(0, 9):
        hw = 11 - int(dy * 1.1)
        c.hline(24 - hw, 23 + hw, 12 - dy, dw[2])
    # Gold Gothic spires atop central peak & side stiles
    for sx, sy0, sy1 in ((13, 7, 13), (23, 2, 6), (24, 2, 6), (34, 7, 13)):
        c.vline(sx, sy0, sy1, og[4] if sx <= 23 else ch[6])
    c.px(23, 2, og[5])

    # Tufted crimson-velvet inner backrest panel (x=15..32, y=12..39)
    c.rect(15, 14, 32, 39, mp[2])
    c.chamfer_rect(17, 10, 30, 15, 3, mp[2])
    c.frame(14, 13, 33, 39, ch[6])
    # Diamond-tufted velvet shading & gold tuft buttons
    for ty in range(16, 37, 5):
        offset = 2 if ((ty - 16) // 5) % 2 == 1 else 0
        for tx in range(17 + offset, 31, 5):
            c.px(tx, ty, mp[0])
            c.px(tx + 1, ty + 1, rd[3])
            c.px(tx, ty - 1, ch[6])

    # Deep 3/4 plush crimson seat cushion (x=13..34, y=39..47 -> 8px deep parallel top!)
    c.rect(13, 39, 34, 46, rd[2])
    c.hline(13, 34, 39, rd[3])
    c.hline(14, 33, 42, mp[2])
    c.hline(13, 34, 46, og[4])  # gold piped front cushion edge
    # Carved ebony front seat apron (y=47..53)
    c.rect(13, 47, 34, 53, dw[1])
    c.hline(14, 33, 49, ch[5])
    c.rect(22, 48, 25, 51, og[4])

    # Heavy 3/4 forward-projecting carved ebony & gold armrests (x=8..13, x=34..39, y=33..56)
    for ax0, ax1, hi in ((8, 13, dw[4]), (34, 39, dw[3])):
        # 6px 3/4 top arm pad (y=33..38)
        c.rect(ax0, 33, ax1, 38, mp[2])
        c.hline(ax0, ax1, 33, rd[3])
        c.vline(ax0, 33, 38, hi)
        # Golden lion/skull front arm pommel (y=38..40)
        c.rect(ax0, 38, ax1, 40, ch[6])
        c.hline(ax0 + 1, ax1 - 1, 38, og[5])
        # Front vertical pillar & gilded claw foot (y=41..56)
        c.rect(ax0 + 1, 41, ax1 - 1, 55, dw[2])
        c.vline(ax0 + 1, 41, 55, hi)
        c.rect(ax0, 54, ax1, 56, ch[6])

    # Royal ruby medallion set in throne crown (x=22..25, y=8..11)
    c.rect(22, 8, 25, 11, ch[6])
    c.rect(23, 9, 24, 10, rd[3])

    c.outline_silhouette(kr[0], 1, 1, 46, 61)
    c.shadow_under(7, 42, 61, 62, kr[0])

    # Post-outline blazing crown ruby & gold spire glints
    c.px(23, 9, rd[5])
    c.px(24, 10, rd[4])
    c.px(23, 8, wh[6])
    c.px(23, 2, wh[6])
    c.px(9, 38, wh[5])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-vmp-fnt (3x4 = 48x64, Class A)
# Ornate dark-marble gothic fountain pouring deep shimmering crimson wine into scalloped bowls.
# ---------------------------------------------------------------------------
def make_vmp_fnt() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kr = R["kuro"]
    st = R["stone"]
    ib = R["ibushi"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    ch = R["cha"]
    wh = R["white"]

    # Lower monumental dark-marble basin plinth & scalloped wall (cx=23.5, y=40..59)
    c.cylinder(23.5, 53, 58, 19.5, 5.0, [kr[1], kr[2], kr[3], st[2]], kr[3], kr[2])
    c.cylinder(23.5, 45, 54, 18.5, 5.5, [kr[1], kr[2], st[2], st[3]], st[3], st[4])
    # Carved stone fluting ribs along lower basin wall
    for fx in range(9, 39, 5):
        c.vline(fx, 48, 55, kr[1])
        c.vline(fx + 1, 48, 54, st[3])

    # Wide 3/4 elliptical lower marble rim + brimming crimson blood-wine pool (cy=45)
    c.ellipse(23.5, 45, 19.2, 6.2, st[4])
    c.ellipse(23.5, 45, 17.5, 5.2, kr[2])
    c.ellipse(23.5, 45.5, 16.5, 4.6, mp[1])
    c.ellipse(23.5, 45.8, 14.0, 3.8, rd[1])

    # Central sculpted dark-marble pedestal rising out of lower pool (y=30..45)
    c.cylinder(23.5, 30, 45, 4.8, 1.8, [kr[1], kr[3], st[2], st[3]], st[3])

    # Middle scalloped marble bowl + crimson pool (cy=27, rx=12.0, ry=4.0)
    for dy, rx in ((32, 6.0), (31, 8.5), (30, 10.2), (29, 11.4), (28, 12.0)):
        c.hline(int(23.5 - rx), int(23.5 + rx), dy, kr[2])
        c.hline(int(23.5 - rx + 2), 24, dy, st[3])
    c.ellipse(23.5, 27, 12.2, 4.0, st[4])
    c.ellipse(23.5, 27.3, 10.4, 3.0, mp[2])
    c.ellipse(23.5, 27.5, 8.2, 2.2, rd[2])

    # Upper gargoyle/bat-head marble finial & blood-chalice crown (y=5..27)
    c.cylinder(23.5, 13, 27, 3.5, 1.3, [kr[2], st[2], st[4]], st[4])
    # Sculpted bat/gargoyle wings flanking upper spout (x=17..30, y=14..19)
    c.line(20, 16, 16, 13, st[3])
    c.line(20, 17, 17, 18, kr[3])
    c.line(27, 16, 31, 13, st[2])
    c.line(27, 17, 30, 18, kr[2])
    # Top blood-urn crown (cy=8)
    c.ellipse(23.5, 10, 5.2, 2.2, st[3])
    c.ellipse(23.5, 8.5, 5.5, 2.0, st[4])
    c.ellipse(23.5, 8.7, 4.0, 1.3, rd[3])
    c.rect(22, 4, 25, 7, ib[5])  # spire finial

    c.outline_silhouette(kr[0], 2, 2, 45, 61)
    c.shadow_ellipse(24, 59, 20.0, 4.0, kr[0])

    # Post-outline cascading streams of shimmering crimson blood-wine & splash ripples!
    # Upper streams falling into middle bowl (x=18, x=29, y=10..27)
    for sx in (18, 29):
        c.vline(sx, 10, 27, rd[3])
        c.vline(sx, 13, 24, rd[4])
        c.px(sx, 27, pk[4])  # crimson foam splash
    # Four cascading crimson streams pouring from middle bowl into wide lower pool!
    for sx, y_end in ((13, 45), (19, 47), (28, 47), (34, 45)):
        c.vline(sx, 29, y_end, rd[3])
        c.vline(sx, 32, y_end - 2, rd[4])
        c.hline(sx - 1, sx + 1, y_end, rd[5])
        c.px(sx, y_end, pk[5])
    # Shimmering concentric wine highlights on lower & middle pools
    c.hline(14, 21, 44, rd[3])
    c.hline(26, 33, 46, rd[3])
    c.px(16, 45, wh[6])
    c.px(23, 16, rd[5])  # glowing gargoyle eye
    c.px(24, 16, rd[5])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-vmp-bnr (2x4 = 32x64, Class A)
# Tall iron-pike crimson velvet throne-room standard emblazoned with golden bat-wing crest.
# ---------------------------------------------------------------------------
def make_vmp_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    ib = R["ibushi"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Heavy octagonal iron & brass standard base (cx=15.5, y=52..60)
    c.cylinder(15.5, 54, 59, 8.5, 2.8, [kr[1], kr[2], kr[3], kr[4]], kr[3], ch[5])
    c.cylinder(15.5, 51, 55, 4.0, 1.5, [ch[3], ch[5], og[4]], og[4])

    # Tall black-iron pike shaft (x=15..16, y=3..52)
    c.vline(15, 4, 52, ib[5])
    c.vline(16, 4, 52, kr[2])
    # Gothic silver halberd/bat-spear finial at top (y=2..9)
    c.vline(15, 2, 8, ib[7])
    c.line(15, 5, 12, 8, ib[5])
    c.line(16, 5, 19, 8, ib[4])
    c.rect(14, 8, 17, 10, og[4])

    # Gilded horizontal crossbar with golden finials & tassels (x=4..27, y=10..11)
    c.hline(4, 27, 10, og[5])
    c.hline(4, 27, 11, ch[5])
    c.rect(3, 9, 4, 12, og[4])
    c.rect(27, 9, 28, 12, ch[6])
    # Side gold tassel cords
    c.vline(5, 12, 19, ch[6])
    c.vline(26, 12, 19, ch[5])
    c.px(5, 20, og[5])
    c.px(26, 20, og[4])

    # Long royal blood-crimson velvet banner (x=7..24, y=12..50) with twin swallowtail points
    for y in range(12, 44):
        for x in range(7, 25):
            # Rich vertical velvet drapery folds
            if x in (7, 24):
                col = ch[6] if x == 7 else ch[5]  # gold brocade edge
            elif x in (10, 11, 18):
                col = rd[3]
            elif x in (14, 15, 22, 23):
                col = mp[1]
            else:
                col = mp[2]
            c.px(x, y, col)

    # Twin swallowtail Gothic bottom pennants (y=44..50)
    for dy in range(0, 7):
        y = 44 + dy
        # Left tail tapering toward x=10
        lx0 = 7 + dy // 2
        lx1 = 14 - dy
        if lx0 <= lx1:
            c.hline(lx0, lx1, y, mp[2])
            c.px(lx0, y, og[4])
            c.px(lx1, y, ch[6])
        # Right tail tapering toward x=21
        rx0 = 17 + dy
        rx1 = 24 - dy // 2
        if rx0 <= rx1:
            c.hline(rx0, rx1, y, mp[1])
            c.px(rx0, y, ch[6])
            c.px(rx1, y, og[4])

    # Golden Bat-Wing & Chalice Royal Crest emblazoned at banner center (y=19..34)
    # Outer golden diamond/shield ring
    c.line(15, 18, 9, 25, ch[6])
    c.line(16, 18, 22, 25, ch[6])
    c.line(9, 26, 15, 33, ch[6])
    c.line(22, 26, 16, 33, ch[6])
    # Spread golden bat wings inside crest
    c.poly([(15, 25), (10, 21), (9, 26), (13, 28)], og[4])
    c.poly([(16, 25), (21, 21), (22, 26), (18, 28)], ch[7])
    c.rect(14, 23, 17, 28, og[5])  # central bat torso/chalice
    c.px(14, 21, og[5])  # bat ear left
    c.px(17, 21, og[5])  # bat ear right

    c.outline_silhouette(kr[0], 2, 1, 29, 61)
    c.shadow_ellipse(16, 60, 9.5, 2.5, kr[0])

    # Post-outline blazing blood-ruby in banner crest & spearhead gleam
    c.rect(15, 25, 16, 26, rd[5])
    c.px(15, 2, wh[6])
    c.px(15, 9, rd[5])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-vmp-dai (4x2 = 64x32, Class B, decal=true)
# Low dark-marble dais steps draped with plush crimson carpet and gold stair rods.
# ---------------------------------------------------------------------------
def make_vmp_dai() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kr = R["kuro"]
    st = R["stone"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Walkable low architectural dais (decal=true: crisp 3/4 upper platform + 2 stepped risers, flush to floor)
    # 1) Upper 3/4 marble platform deck (x=4..59, y=3..14 -> 12px deep walkable top plane)
    c.rect(4, 3, 59, 14, kr[3])
    c.hline(4, 59, 3, st[3])
    c.vline(4, 3, 14, st[2])
    c.vline(59, 3, 14, kr[2])
    # Marble slab joint lines on upper deck
    for sx in (11, 52):
        c.vline(sx, 4, 14, kr[2])
    c.hline(5, 58, 9, kr[2])
    # Upper bullnose lip (y=15) + 3px front riser (y=16..18)
    c.hline(4, 59, 15, st[4])
    c.rect(4, 16, 59, 18, kr[1])
    c.hline(4, 59, 16, kr[0])

    # 2) Middle step tread (x=2..61, y=19..23 -> 5px deep 3/4 tread) + bullnose (y=23) + riser (y=24..26)
    c.rect(2, 19, 61, 22, kr[3])
    c.hline(2, 61, 23, st[4])
    c.rect(2, 24, 61, 26, kr[1])
    c.hline(2, 61, 24, kr[0])

    # 3) Bottom floor-flush marble base trim tread (x=1..62, y=27..29)
    c.rect(1, 27, 62, 28, kr[3])
    c.hline(1, 62, 29, st[3])
    c.hline(1, 62, 30, kr[1])

    # --- Plush Royal Crimson Velvet Carpet Runner (x=17..46) draped down steps ---
    # Upper platform carpet plane (y=3..15)
    c.rect(17, 3, 46, 15, rd[2])
    c.hline(17, 46, 15, rd[3])  # rounded carpet fold over bullnose
    # Upper riser carpet (y=16..18, shaded darker in vertical fold)
    c.rect(17, 16, 46, 18, mp[1])
    # Middle tread carpet (y=19..23)
    c.rect(17, 19, 46, 22, rd[2])
    c.hline(17, 46, 23, rd[3])
    # Lower riser carpet (y=24..26)
    c.rect(17, 24, 46, 26, mp[1])
    # Bottom runner apron & golden fringe on floor step (y=27..30)
    c.rect(17, 27, 46, 29, rd[2])
    for fx in range(18, 46, 2):
        c.px(fx, 30, og[4])

    # Ornate gold brocade borders running seamlessly down both sides of carpet
    for bx in (17, 18, 45, 46):
        col = og[4] if bx in (18, 45) else ch[6]
        c.vline(bx, 3, 29, col)
    # Subtle woven crimson-gold fleur motif on upper carpet deck
    c.rect(29, 7, 34, 10, mp[2])
    c.frame(28, 6, 35, 11, ch[6])

    # Gleaming brass/gold stair rods locked into the step creases (y=18 and y=26)!
    for ry in (18, 26):
        c.hline(15, 48, ry, og[4])
        c.hline(20, 32, ry, og[5])
        # Finial knobs on ends of stair rods
        c.rect(15, ry - 1, 16, ry, og[5])
        c.rect(47, ry - 1, 48, ry, ch[6])

    c.outline_silhouette(kr[0], 0, 2, 63, 31)
    # Post-outline stair-rod speculars
    c.px(15, 17, wh[6])
    c.px(15, 25, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-vmp-brz (2x4 = 32x64, Class A)
# Spired black-iron gothic hall pillar blazing high with crimson-orange flames.
# ---------------------------------------------------------------------------
def make_vmp_brz() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    ib = R["ibushi"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Stepped black-stone & wrought-iron Gothic plinth (x=5..26, y=50..60 -> 5px 3/4 top y=50..54)
    c.chamfer_rect(5, 50, 26, 54, 2, kr[3])
    c.hline(7, 24, 50, kr[4])
    c.chamfer_rect(5, 55, 26, 60, 2, kr[1])
    c.hline(7, 24, 55, kr[4])
    c.rect(13, 56, 18, 59, ch[5])  # brass relief plate

    # Tall fluted wrought-iron pillar column (cx=15.5, y=24..51)
    c.cylinder(15.5, 24, 51, 4.0, 1.5, [kr[1], kr[2], kr[4], ib[4]], kr[3])
    # Crimson-and-gold heraldic collar band at mid-shaft (y=34..38)
    c.rect(11, 34, 20, 38, mp[2])
    c.hline(11, 20, 34, og[4])
    c.hline(11, 20, 38, ch[6])
    # Bat-wing iron scroll buttresses supporting upper fire basket (y=24..31)
    c.line(11, 30, 7, 23, kr[4])
    c.line(11, 27, 8, 23, ch[5])
    c.line(20, 30, 24, 23, kr[2])
    c.line(20, 27, 23, 23, ch[4])

    # Spired black-iron Gothic cresset basket (cx=15.5, y=15..24)
    for dy, rx in ((24, 5.0), (23, 6.5), (22, 7.8), (21, 8.6), (20, 9.2), (19, 9.5)):
        c.hline(int(15.5 - rx), int(15.5 + rx), dy, kr[2])
        c.hline(int(15.5 - rx + 1), 16, dy, kr[4])
    c.ellipse(15.5, 18.5, 9.5, 2.8, kr[4])
    c.ellipse(15.5, 18.8, 7.8, 2.0, rd[1])
    # Sharp Gothic iron crown spikes ringing the cresset basket
    for sx, sy0 in ((6, 14), (10, 13), (15, 12), (21, 13), (25, 14)):
        c.vline(sx, sy0, 19, kr[4] if sx <= 15 else kr[2])
        c.px(sx, sy0, ib[6])

    # Base flame core mass before outline
    c.ellipse(15.5, 13, 6.0, 5.5, rd[2])
    c.ellipse(15.5, 8, 4.0, 4.5, og[2])
    c.vline(15, 3, 7, og[3])

    c.outline_silhouette(kr[0], 3, 1, 28, 61)
    c.shadow_ellipse(16, 60, 11.0, 2.8, kr[0])

    # Post-outline roaring crimson-orange Gothic hall flames & sparks!
    c.ellipse(15.5, 15, 6.2, 3.8, rd[3])
    c.ellipse(15.5, 13, 5.0, 4.5, og[3])
    c.ellipse(15.5, 14, 3.8, 3.8, og[4])
    c.ellipse(15.5, 15, 2.5, 2.5, og[5])
    c.ellipse(15.5, 16, 1.5, 1.5, wh[6])
    # High dancing flame tongues
    c.line(12, 15, 10, 8, rd[4])
    c.line(13, 14, 11, 9, og[4])
    c.line(15, 15, 16, 3, og[4])
    c.vline(15, 6, 15, og[5])
    c.vline(15, 11, 16, wh[6])
    c.line(19, 15, 21, 8, rd[3])
    c.line(18, 14, 20, 10, og[4])
    # Re-assert front center iron spike tip in front of fire for 3/4 overlap!
    c.vline(15, 16, 20, kr[1])
    c.px(15, 15, ib[5])
    # Floating sparks
    c.px(9, 5, og[5])
    c.px(21, 6, rd[4])
    c.px(17, 2, og[5])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-vmp-chs (3x2 = 48x32, Class B)
# Heavy riveted ebony-and-gold chest cracked open to reveal gleaming rubies and antique coins.
# ---------------------------------------------------------------------------
def make_vmp_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]

    # Raised 3/4 arched ebony-and-gold chest lid tilted open at back (x=6..41, y=4..14)
    c.chamfer_rect(6, 4, 41, 11, 2, dw[3])
    c.hline(8, 39, 4, wd[4])
    # Gold reinforcing straps over arched lid top
    for sx in (7, 16, 31, 40):
        c.vline(sx, 5, 11, ch[6])
        c.px(sx, 5, og[5])
    # Crimson velvet inner lid lining visible under open rim (y=10..13)
    c.rect(7, 10, 40, 13, mp[2])
    c.hline(6, 41, 10, og[4])  # gleaming gold lid lip

    # Overflowing hoard of antique gold coins, silver goblets & blood-rubies inside (x=8..39, y=12..18)
    c.rect(8, 13, 39, 18, ch[5])
    for gx in range(9, 39, 3):
        c.px(gx, 14, og[4])
        c.px(gx + 1, 15, og[5])
        c.px(gx, 16, ch[7])
    # Large faceted rubies & silver pearls nestled in the gold hoard
    for rx, ry in ((12, 15), (20, 14), (27, 15), (35, 14)):
        c.rect(rx, ry, rx + 1, ry + 1, rd[3])
    c.rect(16, 13, 17, 15, ib[6])  # silver chalice rim peeking out
    c.rect(31, 15, 32, 16, ib[7])

    # Lower heavy ebony & gilded chest box front elevation (x=6..41, y=17..28)
    c.rect(6, 17, 41, 27, dw[2])
    c.hline(6, 41, 17, og[4])  # gold upper rim of lower box
    c.hline(6, 41, 18, dw[0])
    # Gilded vertical iron-gold straps & rivets
    for sx in (6, 7, 15, 16, 31, 32, 40, 41):
        c.vline(sx, 17, 27, ch[6] if sx % 2 == 0 else ch[4])
    for sy in (20, 25):
        c.px(7, sy, og[5])
        c.px(40, sy, og[4])
    # Gilded lion-paw corner feet (y=27..29)
    c.rect(5, 27, 9, 29, ch[6])
    c.rect(38, 27, 42, 29, ch[5])

    # Ornate golden bat-escutcheon lockplate at front center (x=21..26, y=19..24)
    c.rect(21, 19, 26, 24, og[4])
    c.rect(22, 20, 25, 23, ch[6])
    c.vline(23, 21, 22, dw[0])  # keyhole
    # Ruby necklace draped out over front-right lip (x=33..36, y=17..22)
    c.vline(34, 17, 21, og[5])
    c.rect(34, 21, 35, 22, rd[3])

    c.outline_silhouette(dw[0], 4, 3, 43, 30)
    c.shadow_under(6, 43, 29, 30, kr[0])

    # Post-outline dazzling ruby sparkles & gold coin glints!
    for rx, ry in ((12, 15), (20, 14), (27, 15), (35, 14), (34, 21)):
        c.px(rx, ry, rd[5])
    c.px(20, 13, wh[6])
    c.px(28, 14, wh[6])
    c.px(14, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-vmp-tbl (4x2 = 64x32, Class B)
# Carved mahogany gothic war table laid with parchment valley maps and red wax pawns.
# ---------------------------------------------------------------------------
def make_vmp_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    bl = R["blue"]
    rd = R["red"]
    mp = R["maple"]
    ib = R["ibushi"]
    wh = R["white"]
    kr = R["kuro"]

    # Rear recessed Gothic legs (3/4 depth)
    for lx in (9, 51):
        c.rect(lx, 20, lx + 3, 26, dw[1])

    # Front carved mahogany legs with gilded claw feet
    for lx in (5, 30, 55):
        c.rect(lx, 21, lx + 3, 29, dw[2])
        c.vline(lx + 1, 21, 28, fw[2])
        c.hline(lx, lx + 3, 28, ch[6])

    # Carved Gothic pointed-arch front apron (x=5..58, y=18..23)
    c.rect(5, 18, 58, 22, dw[2])
    c.hline(5, 58, 18, dw[0])
    for ax0, ax1 in ((10, 28), (35, 53)):
        c.rect(ax0, 19, ax1, 21, mp[1])  # burgundy velvet inset frieze
        c.hline(ax0, ax1, 21, ch[5])

    # Deep parallel rectangular 3/4 mahogany tabletop (x=3..60, y=7..17 -> 10px top + 1px lip)
    c.rect(3, 7, 60, 16, fw[1])
    c.hline(3, 60, 7, fw[3])
    c.vline(3, 7, 16, fw[2])
    c.vline(60, 7, 16, dw[2])
    c.rect(6, 9, 57, 14, dw[3])  # inlaid dark leather/ebony war-table field
    c.hline(3, 60, 16, fw[3])
    c.hline(3, 60, 17, dw[1])
    # Gilded brass corner clasps
    for cx0 in (3, 59):
        c.rect(cx0, 7, cx0 + 1 if cx0 == 3 else cx0, 8, og[4])
        c.rect(cx0, 15, cx0 + 1 if cx0 == 3 else cx0, 16, og[4])

    # --- Large Unrolled Parchment Valley War Map (x=13..50, y=8..15) ---
    c.rect(14, 8, 49, 15, kn[4])
    c.rect(13, 8, 14, 15, cr[5])  # rolled left scroll edge
    c.rect(49, 8, 50, 15, cr[3])  # rolled right scroll edge
    # Inked valley river & dark mountain contours on map
    c.line(17, 14, 26, 11, bl[2])
    c.line(26, 11, 39, 13, bl[2])
    c.line(39, 13, 46, 10, bl[3])
    for mx, my in ((20, 9), (22, 10), (34, 9), (36, 9)):
        c.px(mx, my, wd[2])
    # Silver dagger pinning top-left corner of map (x=15, y=5..10)
    c.vline(15, 7, 10, ib[7])
    c.hline(14, 16, 6, og[4])
    c.px(15, 5, rd[4])
    # Brass dividers/compass & candlestick on flanks
    c.line(52, 11, 51, 14, og[4])
    c.line(52, 11, 54, 14, ch[6])
    # Left brass taper candle (x=8, y=4..11)
    c.hline(7, 9, 11, ch[6])
    c.vline(8, 6, 10, cr[5])

    # Crimson wax bat/fortress tactical pawns positioned on map
    pawns = [(23, 12), (31, 10), (41, 12)]
    for px0, py0 in pawns:
        c.rect(px0, py0 - 1, px0 + 1, py0, rd[2])

    c.outline_silhouette(dw[0], 2, 2, 61, 30)
    c.shadow_under(5, 60, 29, 30, kr[0])

    # Post-outline candle flame & glowing crimson tactical wax pawns
    c.px(8, 5, og[4])
    c.px(8, 4, og[5])
    c.px(8, 5, wh[6])
    for px0, py0 in pawns:
        c.px(px0, py0 - 1, rd[5])
        c.px(px0 + 1, py0, rd[4])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-vmp-cup (2x2 = 32x32, Class B)
# Velvet-draped dark pedestal showcasing a gleaming ruby-encrusted gothic golden chalice.
# ---------------------------------------------------------------------------
def make_vmp_cup() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["stone"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Dark-marble 3/4 display pedestal (x=5..26, y=18..29 -> 5px 3/4 top y=18..22)
    c.rect(5, 18, 26, 22, kr[3])
    c.hline(5, 26, 18, st[3])
    c.rect(5, 23, 26, 28, kr[2])
    c.hline(5, 26, 23, kr[1])
    c.rect(4, 27, 27, 29, kr[3])
    # Draped crimson-velvet diamond cloth over pedestal top & front point
    c.rect(8, 18, 23, 22, rd[2])
    c.poly([(10, 22), (21, 22), (15.5, 27)], mp[2])
    c.line(10, 22, 15, 27, og[4])
    c.line(21, 22, 16, 27, ch[6])

    # --- Gleaming Ruby-Encrusted Gothic Golden Chalice (cx=15.5, y=4..20) ---
    # Flared golden foot
    c.ellipse(15.5, 19.5, 4.8, 1.6, ch[6])
    c.ellipse(15.5, 19.0, 4.0, 1.2, og[4])
    # Stem & ruby knop
    c.rect(14, 13, 17, 19, ch[6])
    c.vline(15, 13, 19, og[5])
    c.rect(13, 15, 18, 16, og[4])
    # Sculpted golden bat-wing side handles (x=9..11, x=20..22, y=7..12)
    c.line(11, 8, 9, 7, og[4])
    c.line(9, 7, 10, 11, ch[6])
    c.line(10, 11, 12, 12, ch[6])
    c.line(20, 8, 22, 7, ch[6])
    c.line(22, 7, 21, 11, ch[5])
    c.line(21, 11, 19, 12, ch[5])

    # Deep golden goblet bowl (y=6..13)
    for dy, rx in ((13, 3.2), (12, 4.2), (11, 4.8), (10, 5.2), (9, 5.5), (8, 5.5), (7, 5.5)):
        x0 = int(round(15.5 - rx))
        x1 = int(round(15.5 + rx))
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            col = og[5] if 0.14 <= t < 0.44 else (og[4] if t < 0.70 else ch[5])
            c.px(x, dy, col)
    # 3/4 elliptical golden rim brimming with dark blood-wine (cy=6.5)
    c.ellipse(15.5, 6.5, 5.5, 2.0, og[5])
    c.ellipse(15.5, 6.7, 4.4, 1.3, mp[2])
    c.ellipse(15.5, 6.8, 3.2, 0.9, rd[3])

    c.outline_silhouette(kr[0], 3, 3, 28, 30)
    c.shadow_under(5, 28, 29, 30, kr[0])

    # Post-outline encrusted blood-rubies & golden specular gleam!
    for rx, ry in ((12, 10), (15, 10), (19, 10), (15, 15)):
        c.px(rx, ry, rd[5])
    c.px(15, 11, rd[4])
    c.px(13, 8, wh[6])
    c.px(14, 6, rd[5])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-vmp-crw (2x2 = 32x32, Class B)
# Dark marble display column holding a spiked silver-and-ruby vampire lord diadem.
# ---------------------------------------------------------------------------
def make_vmp_crw() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["stone"]
    ib = R["ibushi"]
    gl = R["glass"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]

    # Dark veined marble display column (x=4..27, y=19..29 -> 5px 3/4 top y=19..23)
    c.rect(4, 19, 27, 23, kr[3])
    c.hline(4, 27, 19, st[3])
    c.hline(4, 27, 23, st[4])
    c.rect(5, 24, 26, 29, kr[2])
    c.hline(5, 26, 24, kr[1])
    c.rect(4, 28, 27, 29, kr[3])
    # Brass museum plaque on front
    c.rect(13, 26, 18, 27, ch[6])

    # Dark-tinted glass vitrine interior (x=6..25, y=4..21)
    c.rect(6, 7, 25, 21, gl[0])
    # Plush crimson velvet cushion inside vitrine (x=8..23, y=17..21)
    c.chamfer_rect(8, 17, 23, 21, 1, mp[2])
    c.hline(9, 22, 17, rd[2])

    # --- Spiked Silver-and-Ruby Vampire Lord Diadem (cx=15.5, y=9..18) ---
    c.ellipse(15.5, 16.5, 5.8, 2.0, ib[5])
    c.ellipse(15.5, 16.0, 4.6, 1.3, mp[1])  # inner velvet visible through circlet
    c.hline(11, 20, 17, ib[6])
    # Five razor-sharp Gothic silver crown spires
    for sx, sy0, col in ((10, 13, ib[5]), (13, 11, ib[7]), (15, 9, ib[7]), (16, 9, ib[6]), (18, 11, ib[6]), (21, 13, ib[4])):
        c.vline(sx, sy0, 16, col)
    # Central blood-ruby set in crown brow
    c.rect(15, 14, 16, 16, rd[3])

    # Glass vitrine 4px 3/4 top skylight + slim antique-brass corner frames (y=4..21)
    c.rect(6, 4, 25, 7, gl[2])
    c.hline(6, 25, 4, ch[6])
    c.hline(7, 24, 5, gl[4])
    c.hline(6, 25, 7, ch[6])
    c.vline(6, 4, 21, ch[6])
    c.vline(25, 4, 21, ch[4])
    c.hline(6, 25, 21, ch[5])

    c.outline_silhouette(kr[0], 3, 3, 28, 30)
    c.shadow_under(5, 28, 30, 30, kr[0])

    # Post-outline blazing crown rubies, silver spire tip & diagonal glass reflection
    c.px(15, 14, rd[5])
    c.px(16, 15, rd[4])
    c.px(12, 16, rd[4])
    c.px(19, 16, rd[4])
    c.px(15, 9, wh[6])
    c.line(8, 12, 11, 9, gl[5])
    c.px(9, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-vmp-prf (3x2 = 48x32, Class B, hang=true)
# Carved gothic crest shield displaying metallic bat wings over deep ruby lacquer.
# ---------------------------------------------------------------------------
def make_vmp_prf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    ib = R["ibushi"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Wall-mounted heraldic plaque (hang=true: crisp 2px 3/4 top wall-ledge thickness, NO floor base!)
    # Crossed silver pikes/rapiers behind the crest shield
    c.line(6, 4, 41, 27, ib[5])
    c.line(6, 5, 40, 27, ib[3])
    c.line(41, 4, 6, 27, ib[6])
    c.line(41, 5, 7, 27, ib[3])
    # Golden rapier hilts at top-left & top-right corners
    for hx0, hx1 in ((5, 8), (39, 42)):
        c.rect(hx0, 3, hx1, 5, og[4])

    # Carved dark-ebony Gothic heraldic shield backing (x=9..38, y=3..28)
    # 2px 3/4 top bevel ledge of wall-mounted shield (y=3..4)
    c.hline(11, 36, 3, wd[4])
    c.hline(10, 37, 4, wd[3])
    # Heater-shield polygon tapering to bottom point at (23.5, 28)
    c.poly([(10, 5), (37, 5), (37, 17), (31, 24), (23.5, 28), (16, 24), (10, 17)], dw[2])
    # Gilded inner border & glossy deep-ruby lacquer field
    c.poly([(12, 7), (35, 7), (35, 16), (30, 22), (23.5, 26), (17, 22), (12, 16)], ch[6])
    c.poly([(13, 8), (34, 8), (34, 16), (29, 21), (23.5, 25), (18, 21), (13, 16)], mp[2])
    # Diagonal ruby lacquer sheen on top-left quadrant of shield
    c.poly([(13, 8), (24, 8), (18, 19), (13, 15)], rd[2])
    # Gold rivets around ebony rim
    for rx, ry in ((11, 6), (23, 6), (36, 6), (11, 15), (36, 15), (23, 27)):
        c.px(rx, ry, og[4])

    # --- Sculpted Metallic Silver & Gold Spread-Wing Bat Relief across Ruby Field (x=11..36, y=10..21) ---
    # Left metallic bat wing
    c.poly([(22, 14), (15, 10), (11, 13), (14, 18), (19, 17)], ib[5])
    c.line(21, 13, 15, 10, ib[7])
    c.line(15, 10, 11, 13, ib[7])
    c.line(16, 11, 14, 17, ib[3])
    # Right metallic bat wing
    c.poly([(25, 14), (32, 10), (36, 13), (33, 18), (28, 17)], ib[4])
    c.line(26, 13, 32, 10, ib[6])
    c.line(32, 10, 36, 13, ib[5])
    c.line(31, 11, 33, 17, ib[2])
    # Central silver bat torso, fanged head & tiny golden crown
    c.rect(22, 12, 25, 19, ib[6])
    c.px(22, 11, ib[7])  # bat ear left
    c.px(25, 11, ib[6])  # bat ear right
    c.hline(22, 25, 9, og[5])  # tiny lord crown over bat crest

    c.outline_silhouette(kr[0], 3, 2, 44, 29)
    # Subtle 1px downward wall shadow directly under bottom shield point (no floor puddle)
    c.shadow_under(21, 26, 29, 30, kr[0])

    # Post-outline blazing blood-ruby heart in bat chest & silver speculars
    c.rect(23, 14, 24, 16, rd[4])
    c.px(23, 14, rd[5])
    c.px(23, 9, wh[6])
    c.px(15, 10, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-vmp-thr", 3, 4, "Class A", make_vmp_thr),
    ("gm-w03-vmp-fnt", 3, 4, "Class A", make_vmp_fnt),
    ("gm-w03-vmp-bnr", 2, 4, "Class A", make_vmp_bnr),
    ("gm-w03-vmp-dai", 4, 2, "Class B (decal)", make_vmp_dai),
    ("gm-w03-vmp-brz", 2, 4, "Class A", make_vmp_brz),
    ("gm-w03-vmp-chs", 3, 2, "Class B", make_vmp_chs),
    ("gm-w03-vmp-tbl", 4, 2, "Class B", make_vmp_tbl),
    ("gm-w03-vmp-cup", 2, 2, "Class B", make_vmp_cup),
    ("gm-w03-vmp-crw", 2, 2, "Class B", make_vmp_crw),
    ("gm-w03-vmp-prf", 3, 2, "Class B (hang)", make_vmp_prf),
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
        "GM03 Gothic Manor - Batch gm03_b03 Vampire Lord Throne Room (4x QA | gothic-manor.json)",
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

    verify_against_catalog("gm03_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
