#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b05.

Slug: de02_sultan_palace_courtyard / Batch: de02_b05
Title: 천일야화 보물 창고·황금 궤짝·마법 양탄자·요술 램프 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left warm sunlight)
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
        self,
        col: RGBA,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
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
# 1. de-w02-trs-pil (4x3 = 64x48, Class B)
# Dazzling Arabian Nights hoard of glittering gold coins, rubies, sapphires, and jeweled goblets.
# ---------------------------------------------------------------------------
def make_trs_pil() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    bl = R["blue"]
    tl = R["teal"]
    gr = R["green"]
    wh = R["white"]
    ik = R["ink"]

    # Multi-mound sprawling 3/4 golden coin mountain (x=4..59, y=12..42)
    c.ellipse(31.5, 34.5, 26.0, 8.5, yl[1])
    c.ellipse(21.0, 31.0, 14.5, 8.0, og[2])
    c.ellipse(43.0, 32.0, 13.5, 7.5, yl[2])
    c.ellipse(31.0, 26.5, 16.5, 11.5, yl[2])
    # Sunlit top-left slopes of coin hoard
    c.ellipse(29.5, 25.0, 14.0, 9.8, yl[3])
    c.ellipse(19.5, 29.5, 11.5, 6.2, yl[3])
    c.ellipse(41.5, 30.8, 10.2, 5.5, og[3])
    c.ellipse(28.0, 22.5, 10.5, 7.2, yl[4])
    c.ellipse(18.0, 28.0, 7.5, 4.2, yl[4])

    # Crisp gold dinar coin ridges & texture across hoard
    for cy in range(18, 41, 3):
        for cx0 in range(9, 54, 4):
            off = (cy % 2) * 2
            tx = cx0 + off
            if c.get_alpha(tx, cy) == 255 and c.get_alpha(tx + 1, cy) == 255:
                c.hline(tx, tx + 1, cy, yl[4] if tx < 38 else yl[3])
                c.px(tx, cy + 1, og[2] if tx >= 34 else yl[2])

    # Stacked gold ingots embedded front-right (x=35..44, y=31..37)
    for ix, iy in ((36, 34), (40, 34), (38, 31)):
        c.rect(ix, iy, ix + 4, iy + 2, yl[3])
        c.hline(ix, ix + 4, iy, yl[4])
        c.vline(ix + 4, iy, iy + 2, og[2])

    # Golden long-necked ewer half-buried on left slope (x=14..20, y=14..25)
    c.ellipse(17.0, 21.5, 3.0, 3.2, yl[3])
    c.ellipse(16.5, 21.0, 2.0, 2.2, yl[4])
    c.rect(16, 15, 18, 19, yl[4])
    c.line(15, 19, 13, 16, yl[4])
    c.px(17, 21, tl[4])

    # Tilted royal golden crown at apex of treasure pile (x=26..35, y=8..16)
    c.poly([(26, 15), (27, 9), (29, 13), (31, 8), (33, 13), (35, 10), (35, 15)], yl[4])
    c.hline(26, 35, 15, yl[3])
    c.px(29, 14, rd[4])
    c.px(32, 14, bl[4])

    # Tilted jeweled goblet on right slope (x=42..47, y=20..26)
    c.poly([(42, 22), (46, 20), (47, 24), (43, 25)], yl[4])
    c.line(42, 24, 40, 26, yl[3])
    c.px(45, 22, rd[4])

    # Cut rubies, sapphires, emeralds, turquoise & trailing pearl necklace
    gems = [
        (13, 33, rd[3], rd[5]), (22, 36, bl[3], bl[5]), (28, 32, gr[3], gr[5]),
        (32, 38, rd[3], rd[5]), (47, 35, tl[3], tl[5]), (24, 24, rd[3], rd[5]),
        (36, 23, bl[3], bl[5]), (20, 29, tl[3], tl[5]), (44, 29, gr[3], gr[5]),
    ]
    for gx, gy, g0, g1 in gems:
        c.rect(gx, gy, gx + 2, gy + 1, g0)
        c.px(gx, gy, g1)
    # Draped pearl necklace
    for px0, py0 in ((24, 27), (26, 29), (28, 30), (30, 30), (32, 29), (34, 27)):
        c.px(px0, py0, wh[6])

    # Scattered loose coins on floor in front
    for sx, sy in ((8, 40), (14, 43), (26, 44), (49, 42), (55, 39)):
        c.hline(sx, sx + 1, sy, yl[4])

    c.outline_silhouette(yl[0], 3, 7, 60, 45)
    c.shadow_under(10, 56, 43, 45, ik[1])

    # Post-outline dazzling 4-point star sparkles!
    for kx, ky in ((31, 8), (19, 17), (27, 21), (43, 21), (13, 33), (38, 31)):
        c.px(kx, ky, wh[6])
        c.px(kx - 1, ky, yl[5])
        c.px(kx + 1, ky, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-trs-chs (3x2 = 48x32, Class B)
# Ornate gold-banded cedar treasure chest thrown open to spill pearls, gold dinars, and crowns.
# ---------------------------------------------------------------------------
def make_trs_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    ik = R["ink"]

    # Thrown-open vaulted chest lid tilted back at top (x=9..38, y=3..14)
    c.chamfer_rect(9, 3, 38, 13, 3, wd[3])
    c.chamfer_rect(10, 4, 37, 13, 2, mp[1])  # Dark crimson velvet lid lining
    c.hline(11, 36, 3, yl[4])
    for bx in (10, 23, 36):
        c.vline(bx, 4, 13, yl[3])

    # Main 3/4 cedar chest body bound in embossed golden straps (x=8..39, y=13..26)
    c.rect(8, 13, 39, 26, wd[3])
    c.rect(9, 14, 38, 25, cd[3])
    # Golden rim, corner brackets & vertical straps
    c.hline(8, 39, 13, yl[4])
    c.hline(8, 39, 25, yl[3])
    for sx in (8, 9, 17, 30, 38, 39):
        c.vline(sx, 13, 26, yl[3] if sx > 25 else yl[4])
    # Ornate front golden lockplate with turquoise gem
    c.rect(21, 17, 26, 22, yl[4])
    c.px(23, 19, tl[4])
    c.px(24, 19, yl[1])

    # Heaped glittering treasure overflowing inside open chest (x=10..37, y=9..15)
    c.ellipse(23.5, 12.5, 13.0, 3.2, yl[3])
    c.ellipse(22.5, 12.0, 11.0, 2.5, yl[4])
    # Gems & miniature crown peeking out of chest
    c.poly([(28, 12), (29, 8), (31, 11), (33, 8), (34, 12)], yl[4])
    c.px(15, 11, rd[4])
    c.px(19, 12, bl[4])
    c.px(25, 11, tl[4])
    c.px(31, 11, rd[5])

    # Luminous white pearl strand draping down over front-left lip + spilled floor coins
    for px0, py0 in ((13, 13), (12, 15), (12, 17), (13, 19), (14, 20), (15, 18), (15, 15)):
        c.px(px0, py0, wh[6])
    for cx0, cy0, col in ((11, 28, yl[4]), (15, 29, yl[5]), (29, 28, rd[4]), (34, 28, yl[4])):
        c.hline(cx0, cx0 + 1, cy0, col)

    c.outline_silhouette(dw[0], 6, 2, 41, 30)
    c.shadow_under(9, 41, 27, 29, ik[1])

    # Post-outline treasure sparkles
    c.px(22, 11, wh[6])
    c.px(29, 8, yl[5])
    c.px(33, 8, yl[5])
    c.px(13, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-trs-lmp (2x2 = 32x32, Class B)
# Velvet-draped marble plinth holding an ornate golden genie oil lamp venting luminous cyan smoke.
# ---------------------------------------------------------------------------
def make_trs_lmp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["stone"]
    ik = R["ink"]

    # Carved white-marble plinth draped with crimson-and-gold velvet cloth (x=7..24, y=17..28)
    c.chamfer_rect(7, 20, 24, 28, 2, wh[3])
    c.rect(8, 20, 23, 26, wh[5])
    # Velvet top cloth & front triangular drape with golden tassel
    c.chamfer_rect(7, 17, 24, 21, 2, mp[2])
    c.chamfer_rect(8, 17, 23, 20, 2, rd[3])
    c.hline(9, 22, 17, rd[4])
    c.poly([(11, 21), (20, 21), (15.5, 25)], rd[3])
    c.line(11, 21, 15, 25, yl[4])
    c.line(20, 21, 16, 25, yl[3])
    c.px(15, 26, yl[5])

    # Ornate Golden Genie Oil Lamp on plinth (x=6..25, y=10..18)
    # Footed lamp base
    c.hline(14, 19, 18, yl[3])
    c.hline(15, 18, 17, yl[4])
    # Swelling engraved golden lamp belly
    c.ellipse(16.8, 14.5, 4.8, 2.6, og[3])
    c.ellipse(16.2, 14.2, 3.8, 2.0, yl[4])
    c.px(16, 14, tl[4])
    c.px(18, 14, tl[3])
    # Pointed dome lid
    c.hline(15, 18, 12, yl[4])
    c.px(16, 11, yl[5])
    # Long graceful sweeping spout extending left to (x=7, y=12)
    c.thick_line(12, 15, 7, 12, 1, yl[3])
    c.line(12, 14, 7, 12, yl[4])
    # High ring-scroll handle on right (x=21..24, y=12..16)
    c.line(21, 13, 24, 12, yl[4])
    c.vline(24, 12, 15, yl[3])
    c.line(24, 15, 21, 16, yl[2])

    # Outline plinth & lamp BEFORE drawing luminous cyan genie smoke!
    c.outline_silhouette(yl[0], 5, 10, 26, 19)
    c.outline_silhouette(st[0], 6, 18, 25, 29)
    c.shadow_under(8, 25, 29, 30, ik[1])

    # Post-outline luminous cyan genie smoke billowing in an S-curve above lamp! (y=1..12)
    c.px(7, 12, yl[5])
    c.px(15, 13, yl[5])
    # Outer cyan aura (glass[4..5], teal[4])
    c.line(6, 11, 5, 9, gl[4])
    c.ellipse(6.5, 8.0, 2.2, 1.8, gl[4])
    c.ellipse(10.5, 5.5, 3.5, 2.2, gl[4])
    c.ellipse(15.0, 3.5, 4.2, 2.2, tl[4])
    # Inner glowing cyan & white smoke core
    c.ellipse(6.5, 8.0, 1.3, 1.1, gl[6])
    c.ellipse(10.5, 5.5, 2.3, 1.4, gl[6])
    c.ellipse(15.0, 3.5, 2.8, 1.4, gl[6])
    c.px(10, 5, wh[6])
    c.px(14, 3, wh[6])
    c.px(16, 3, wh[6])
    # Twinkling magic cyan motes around smoke
    c.px(4, 6, gl[6])
    c.px(19, 6, tl[5])
    c.px(21, 3, gl[6])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-trs-cpt (3x3 = 48x48, Class B)
# Hovering richly patterned crimson-and-gold flying carpet casting soft shadow and cyan sparkles.
# ---------------------------------------------------------------------------
def make_trs_cpt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    wh = R["white"]
    ik = R["ink"]

    # 1) Ground shadow cast FAR below on the floor (y=37..44, separated by air gap y=28..36!)
    c.ellipse(24.5, 40.5, 15.5, 3.6, ik[1])
    c.ellipse(24.5, 40.5, 10.5, 2.2, ik[0])

    # 2) Hovering undulating S-wave 3/4 flying carpet (x=6..41, y=9..27)
    def wave_dy(x: int) -> int:
        return int(round(2.2 * math.sin((x - 6) * math.pi / 16.0)))

    for x in range(7, 41):
        w = wave_dy(x)
        # Skew slightly for crisp 3/4 perspective rectangle
        y_top = 11 + w
        y_bot = 25 + w
        is_crest = math.cos((x - 6) * math.pi / 16.0) < 0.2
        border_navy = nv[2] if is_crest else nv[1]
        field_red = rd[3] if is_crest else mp[2]
        gold_col = yl[4] if is_crest else yl[3]

        c.vline(x, y_top, y_bot, field_red)
        # Outer gold & royal-blue border bands
        c.px(x, y_top, gold_col)
        c.px(x, y_top + 1, border_navy)
        c.px(x, y_top + 2, gold_col)
        c.px(x, y_bot - 2, gold_col)
        c.px(x, y_bot - 1, border_navy)
        c.px(x, y_bot, yl[2])

        # Left & right vertical border bands
        if x in (7, 40):
            c.vline(x, y_top, y_bot, gold_col)
        elif x in (8, 39):
            c.vline(x, y_top + 1, y_bot - 1, border_navy)
        elif x in (9, 38):
            c.vline(x, y_top + 2, y_bot - 2, gold_col)

        # Central woven turquoise & gold diamond medallion (x=18..29)
        dx = abs(x - 23.5)
        if dx <= 6.0:
            span = int(round((6.0 - dx) * 0.65))
            cy = (y_top + y_bot) // 2
            c.vline(x, cy - span, cy + span, yl[4])
            if span >= 1:
                c.vline(x, cy - span + 1, cy + span - 1, tl[4] if dx <= 3 else bl[3])
            if dx <= 1.2:
                c.px(x, cy, yl[5])

    # Outline main carpet fabric BEFORE painting curled lively golden tassels & magic sparkles
    c.outline_silhouette(mp[0], 5, 6, 42, 30)

    # Playful upward/downward-curling golden silk corner tassels (levitation cues!)
    # Top-left tassel curling up-left
    c.line(6, 11 + wave_dy(7), 3, 8, yl[4])
    c.px(3, 7, yl[5])
    c.px(4, 9, og[4])
    # Top-right tassel curling up-right
    c.line(41, 11 + wave_dy(40), 44, 8, yl[4])
    c.px(44, 7, yl[5])
    # Front-left tassel fluttering left-down
    c.line(6, 25 + wave_dy(7), 3, 27, yl[4])
    c.px(2, 27, yl[5])
    c.px(4, 26, og[4])
    # Front-right tassel fluttering right
    c.line(41, 25 + wave_dy(40), 45, 25, yl[4])
    c.px(45, 24, yl[5])

    # Luminous cyan levitation sparkles floating in the open air beneath carpet!
    sparkles = [
        (10, 31, gl[6]), (16, 33, wh[6]), (23, 30, tl[5]),
        (31, 32, gl[6]), (38, 30, wh[6]), (5, 19, gl[6]), (43, 16, tl[5]),
    ]
    for sx, sy, scol in sparkles:
        c.px(sx, sy, scol)
        if scol == wh[6]:
            c.px(sx - 1, sy, gl[5])
            c.px(sx + 1, sy, gl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-trs-urn (2x2 = 32x32, Class B)
# Pair of ornate painted treasure jars brimming over with gleaming gold necklaces and gems.
# ---------------------------------------------------------------------------
def make_trs_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bl = R["blue"]
    tl = R["teal"]
    rt = R["rooftile"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]
    ik = R["ink"]

    # 1) Rear-left taller cobalt & gold amphora brimming with gold coins (x=4..17, y=5..26)
    c.ellipse(10.5, 18.0, 5.8, 7.2, bl[2])
    c.ellipse(9.8, 17.5, 4.5, 6.0, bl[3])
    c.ellipse(8.8, 16.5, 2.5, 3.8, bl[4])
    for gx in range(6, 16, 2):
        c.px(gx, 17, yl[4])
        c.px(gx + 1, 18, tl[4])
    # Flared mouth overflowing with gold dinars & draping ruby necklace
    c.ellipse(10.5, 9.0, 4.6, 1.8, yl[4])
    c.ellipse(10.5, 8.2, 3.6, 1.6, yl[5])
    c.px(9, 7, rd[4])
    c.px(12, 7, yl[4])
    for nx, ny in ((7, 10), (7, 12), (8, 14), (10, 14), (11, 12)):
        c.px(nx, ny, yl[4] if ny % 2 == 0 else rd[4])

    # 2) Front-right terracotta & turquoise treasure jar overflowing with gems & pearls (x=14..27, y=11..28)
    c.ellipse(20.5, 21.0, 6.2, 6.2, rt[3])
    c.ellipse(19.8, 20.5, 5.0, 5.0, rt[4])
    c.ellipse(18.5, 19.5, 3.0, 3.2, og[4])
    # Turquoise belly band
    c.hline(15, 26, 21, tl[3])
    c.hline(16, 25, 22, yl[4])
    # Mouth brimming with gold, emerald & draping white pearls
    c.ellipse(20.5, 14.0, 4.8, 1.8, yl[4])
    c.ellipse(20.5, 13.0, 3.8, 1.6, yl[4])
    c.px(19, 12, gr[4])
    c.px(21, 12, rd[4])
    c.px(22, 13, gr[5])
    for px0, py0 in ((22, 15), (23, 17), (23, 19), (21, 19), (20, 17)):
        c.px(px0, py0, wh[6])

    # Spilled coins at front base
    c.hline(11, 12, 27, yl[4])
    c.px(14, 28, rd[4])

    c.outline_silhouette(yl[0], 3, 5, 28, 29)
    c.shadow_under(6, 27, 28, 30, ik[1])

    c.px(10, 7, wh[6])
    c.px(20, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-trs-crw (2x2 = 32x32, Class B)
# Gilded velvet pedestal displaying a jeweled feathered sultan crown with massive ruby.
# ---------------------------------------------------------------------------
def make_trs_crw() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    ik = R["ink"]

    # Gilded cedar & marble display pedestal + crimson velvet cushion (x=5..26, y=19..28)
    c.chamfer_rect(5, 21, 26, 28, 2, wd[2])
    c.rect(6, 22, 25, 26, cd[3])
    c.frame(7, 23, 24, 26, yl[3])
    c.px(15, 24, tl[4])
    c.chamfer_rect(6, 18, 25, 21, 2, mp[2])
    c.chamfer_rect(7, 18, 24, 20, 2, rd[3])

    # Glass vitrine interior backdrop tint (subtle deep glass depth so crown pops!)
    c.rect(7, 5, 24, 18, gl[1])

    # Sumptuous Sultan Turban-Crown inside glass vitrine (cx=15.5, y=6..18)
    # Golden jeweled diadem band at base of turban
    c.ellipse(15.5, 16.5, 5.8, 2.0, yl[4])
    # Pleated silk turban lobes
    c.ellipse(13.2, 13.5, 4.2, 3.2, cr[5])
    c.ellipse(17.8, 13.5, 4.2, 3.2, cr[4])
    c.ellipse(15.5, 12.8, 3.8, 3.0, cr[6])
    # Diagonal gold brocade bands across turban
    c.line(10, 14, 14, 11, yl[4])
    c.line(21, 14, 17, 11, yl[3])
    # Massive central crimson ruby brooch & sweeping turquoise-white royal plume!
    c.rect(14, 12, 17, 15, yl[4])
    c.rect(15, 13, 16, 14, rd[4])
    c.line(15, 11, 17, 6, wh[6])
    c.line(16, 11, 18, 7, tl[4])

    # Gilded brass vitrine corner frame & top pyramid cap (x=6..25, y=3..19)
    c.poly([(6, 5), (10, 3), (21, 3), (25, 5)], yl[3])
    c.hline(10, 21, 3, yl[4])
    c.frame(6, 5, 25, 19, yl[4])
    c.vline(25, 5, 19, yl[2])
    # Crisp diagonal glass reflection streaks on front pane
    c.line(9, 8, 12, 5, gl[6])
    c.line(8, 14, 11, 11, gl[5])

    c.outline_silhouette(wd[0], 4, 2, 27, 29)
    c.shadow_under(7, 26, 29, 30, ik[1])

    c.px(15, 13, rd[5])
    c.px(17, 6, wh[6])
    c.px(10, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-trs-swd (3x2 = 48x32, Class B)
# Carved inlaid presentation stand cradling a gleaming jeweled gold-hilted scimitar.
# ---------------------------------------------------------------------------
def make_trs_swd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    ik = R["ink"]

    # Carved inlaid presentation stand plinth (x=7..40, y=21..28)
    c.chamfer_rect(7, 22, 40, 28, 2, wd[2])
    c.chamfer_rect(8, 21, 39, 25, 2, cd[3])
    c.hline(10, 37, 21, cd[5])
    for px0 in range(11, 37, 5):
        c.px(px0, 26, wh[6])  # Mother-of-pearl stars
        c.px(px0 + 2, 26, yl[4])

    # Crimson-and-gold jeweled scabbard resting horizontally on lower plinth (x=12..36, y=22..24)
    c.thick_line(13, 23, 35, 22, 1, rd[3])
    c.rect(12, 22, 14, 24, yl[4])
    c.rect(23, 22, 25, 24, yl[4])
    c.rect(34, 21, 36, 23, yl[4])

    # Twin sculpted golden crescent uprights holding the scimitar (x=15, x=32, y=13..22)
    for ux in (15, 32):
        c.rect(ux, 14, ux + 2, 22, yl[3])
        c.vline(ux, 14, 22, yl[4])
        c.hline(ux - 1, ux + 3, 14, yl[4])

    # Legendary Curved Arabian Scimitar (Shamshir) spanning x=5..43, y=5..16!
    # Sweeping curved Damascus steel blade (x=13..43)
    for x in range(13, 43):
        t = (x - 13) / 29.0
        # Gentle downward belly then dramatic upswept tip on right!
        cy = 13.0 + 2.2 * math.sin(t * math.pi * 0.8) - 6.5 * (t ** 2.6)
        iy = int(round(cy))
        blade_h = 3 if 0.55 <= t <= 0.88 else 2  # Classic shamshir/kilij yelman flare near tip
        if t > 0.93:
            blade_h = 1
        c.vline(x, iy, iy + blade_h, cw[4])
        c.px(x, iy, wh[6])  # Sunlit spine/edge gleam
        c.px(x, iy + blade_h, cw[5])
        if 16 <= x <= 32 and x % 3 == 0:
            c.px(x, iy + 1, yl[4])  # Golden Damascene rune inlay along fuller!

    # Opulent S-quillon golden crossguard, jeweled grip & lion-head pommel on left (x=5..13)
    c.vline(13, 9, 17, yl[4])
    c.px(14, 9, yl[5])
    c.px(12, 17, yl[3])
    c.rect(7, 12, 12, 14, rd[3])
    c.px(9, 13, yl[4])
    c.px(11, 13, tl[4])
    c.ellipse(6.0, 13.0, 2.0, 2.0, yl[4])  # Lion pommel

    c.outline_silhouette(dw[0], 3, 4, 44, 29)
    c.shadow_under(8, 41, 29, 30, ik[1])

    # Post-outline razor-blade star glint & pommel ruby
    c.px(6, 13, rd[5])
    c.px(37, 9, wh[6])
    c.px(38, 8, wh[6])
    c.px(13, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-trs-gem (2x3 = 32x48, Class A)
# Four-clawed golden pedestal cradling a radiant oversized turquoise-and-gold royal orb.
# ---------------------------------------------------------------------------
def make_trs_gem() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["stone"]
    ik = R["ink"]

    # Stepped octagonal white-marble & gold pedestal column (x=6..25, y=25..44)
    c.chamfer_rect(6, 39, 25, 44, 2, wh[3])
    c.chamfer_rect(7, 38, 24, 41, 2, wh[5])
    c.rect(10, 25, 21, 39, wh[4])
    c.rect(11, 25, 16, 39, wh[5])
    c.vline(12, 25, 38, wh[6])
    # Crimson velvet & gold collar band around column waist
    c.rect(9, 31, 22, 33, rd[3])
    c.hline(9, 22, 31, yl[4])
    c.px(15, 32, yl[5])
    c.rect(8, 23, 23, 25, yl[3])
    c.hline(9, 22, 23, yl[4])

    # Radiant oversized turquoise-and-gold royal orb (cx=15.5, cy=14.5, r=7.6)
    c.ellipse(15.5, 14.5, 7.6, 7.6, tl[2])
    c.ellipse(14.8, 13.8, 6.4, 6.4, tl[3])
    c.ellipse(13.8, 12.8, 4.6, 4.6, tl[4])
    c.ellipse(12.8, 11.8, 2.8, 2.8, gl[5])
    # Golden royal equator band & apex ruby finial around orb
    c.ellipse_ring(15.5, 15.2, 7.8, 2.4, yl[4], 48)
    c.rect(14, 5, 17, 7, yl[4])
    c.px(15, 4, rd[4])

    # Four dramatic upward-curving golden dragon claws cradling the orb (y=14..24)
    c.thick_line(10, 23, 7, 16, 1, yl[4])
    c.px(7, 14, yl[5])
    c.thick_line(21, 23, 24, 16, 1, yl[3])
    c.px(24, 14, yl[4])
    c.vline(13, 20, 23, yl[4])
    c.vline(18, 20, 23, yl[2])

    c.outline_silhouette(tl[0], 5, 3, 26, 24)
    c.outline_silhouette(st[0], 5, 23, 26, 45)
    c.shadow_under(8, 26, 45, 46, ik[1])

    # Post-outline luminous orb core & floating magic motes
    c.rect(12, 11, 13, 12, wh[6])
    c.px(11, 12, gl[6])
    c.px(15, 17, rd[5])
    c.px(5, 10, gl[6])
    c.px(26, 9, tl[5])
    c.px(24, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-trs-dor (4x4 = 64x64, Class A)
# Massive studded bronze-and-gold arched treasure vault double doors inlaid with gems.
# ---------------------------------------------------------------------------
def make_trs_dor() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cr = R["cream"]
    st = R["stone"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    bl = R["blue"]
    gr = R["green"]
    wh = R["white"]
    ik = R["ink"]

    # 3/4 Sandstone vault lintel roof slab & stepped crown (x=5..58, y=4..13)
    c.poly([(5, 10), (10, 4), (53, 4), (58, 10)], cr[4])
    c.hline(10, 53, 4, cr[6])
    c.rect(5, 10, 58, 13, yl[3])
    c.hline(6, 57, 10, yl[4])

    # Massive carved sandstone portal piers & wide 3/4 stone threshold step (y=13..60)
    c.rect(6, 13, 57, 55, cr[3])
    c.rect(7, 13, 14, 54, cr[4])
    c.rect(49, 13, 56, 54, cr[2])
    # Relief carved stars & turquoise inlays on stone piers
    for px0 in (10, 52):
        for py0 in (20, 32, 44):
            c.rect(px0 - 1, py0 - 1, px0 + 1, py0 + 1, yl[3])
            c.px(px0, py0, tl[4])
    # Threshold step (y=54..60)
    c.chamfer_rect(4, 54, 59, 60, 2, st[3])
    c.rect(5, 54, 58, 57, cr[5])
    c.hline(6, 57, 54, wh[6])

    # Deeply recessed bronze-and-gold arched vault double doors (x=15..48, y=14..54)
    c.rect(15, 25, 48, 54, rt[1])
    c.ellipse(31.5, 26.0, 16.5, 11.5, rt[1])
    # Left & right bronze door leaves framed in hammered gold
    c.rect(17, 26, 31, 53, rt[2])
    c.rect(32, 26, 46, 53, rt[1])
    c.ellipse(31.5, 26.5, 14.5, 10.0, rt[2])
    # Golden arch molding & center meeting stile
    c.ellipse_ring(31.5, 26.5, 15.0, 10.5, yl[4], 96)
    c.vline(17, 26, 53, yl[4])
    c.vline(46, 26, 53, yl[3])
    c.rect(31, 16, 32, 53, yl[3])
    c.vline(31, 17, 53, yl[4])

    # Glowing "Open Sesame" keystone medallion at arch apex (cx=31.5, cy=12.0)
    c.chamfer_rect(28, 9, 35, 15, 2, yl[4])
    c.rect(30, 11, 33, 13, tl[4])
    c.px(31, 11, tl[5])

    # Embossed golden rows of vault studs + inlaid ruby/emerald/sapphire gems
    for sy in (24, 30, 42, 49):
        for sx in (20, 24, 28, 35, 39, 43):
            if c.get_alpha(sx, sy) == 255:
                c.px(sx, sy, yl[4] if sx < 32 else yl[3])
                c.px(sx, sy + 1, og[2])

    # Central 8-point golden star seal & twin lion-head ring knockers (y=33..39)
    c.ellipse(31.5, 35.5, 4.5, 4.5, yl[4])
    c.ellipse(31.5, 35.5, 2.5, 2.5, rd[4])
    for kx in (23, 40):
        c.rect(kx - 1, 34, kx + 1, 36, yl[4])
        c.frame(kx - 1, 36, kx + 1, 39, yl[3])
    # Corner gems on door panels
    for gx, gy, gcol in ((21, 27, gr[4]), (42, 27, gr[3]), (21, 46, bl[4]), (42, 46, bl[3])):
        c.rect(gx, gy, gx + 1, gy + 1, gcol)

    c.outline_silhouette(st[0], 3, 3, 60, 61)
    c.shadow_under(6, 59, 61, 62, ik[1])

    c.px(31, 35, rd[5])
    c.px(30, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-trs-key (2x2 = 32x32, Class B)
# Inlaid pearl casket holding an oversized gleaming golden master vault key.
# ---------------------------------------------------------------------------
def make_trs_key() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    nv = R["navy"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    ik = R["ink"]

    # Open tilted mother-of-pearl inlaid lid at rear (x=6..25, y=5..14)
    c.chamfer_rect(6, 5, 25, 13, 2, wd[3])
    c.rect(7, 6, 24, 13, nv[1])  # Midnight-blue velvet lid lining
    c.hline(7, 24, 5, yl[4])
    for px0 in (9, 15, 21):
        c.px(px0, 6, wh[6])

    # Lower 3/4 inlaid pearl casket box & crimson velvet cushion bed (x=5..26, y=13..27)
    c.rect(5, 13, 26, 26, wd[2])
    c.rect(6, 19, 25, 25, cd[3])
    # Mother-of-pearl & gold diamond inlay across front face
    c.hline(5, 26, 19, yl[4])
    c.hline(5, 26, 25, yl[3])
    for px0 in (8, 12, 16, 20, 23):
        c.px(px0, 22, wh[6])
        c.px(px0 + 1, 22, tl[4] if px0 % 2 == 0 else yl[4])
    # Brass feet
    c.rect(5, 26, 7, 27, yl[4])
    c.rect(24, 26, 26, 27, yl[3])

    # Plush crimson velvet cushion bed on top plane (x=6..25, y=13..18)
    c.rect(6, 13, 25, 18, rd[2])
    c.rect(7, 14, 24, 17, rd[3])

    # Oversized Gleaming Golden Master Vault Key resting across velvet bed! (x=4..27, y=11..19)
    # Ornate trefoil bow on left set with turquoise gem (x=4..12, y=11..18)
    c.ellipse(8.0, 15.0, 3.8, 3.4, yl[4])
    c.ellipse(8.0, 15.0, 1.8, 1.6, rd[2])  # Open bow cutout showing velvet
    c.rect(10, 14, 12, 16, yl[4])
    c.px(11, 15, tl[4])
    # Long turned golden key shaft (x=12..26, y=14..15)
    c.rect(12, 14, 26, 15, yl[4])
    c.hline(12, 26, 14, yl[5])
    c.vline(15, 13, 16, og[3])
    # Complex stepped golden ward bit teeth on right (x=21..26, y=16..19)
    c.rect(21, 16, 26, 19, yl[4])
    c.px(23, 18, rd[2])  # Ward notch
    c.px(24, 17, rd[2])

    c.outline_silhouette(dw[0], 3, 4, 28, 28)
    c.shadow_under(7, 27, 28, 29, ik[1])

    # Post-outline master key gold gleams
    c.px(6, 12, yl[5])
    c.px(7, 12, wh[6])
    c.px(25, 14, wh[6])
    c.px(11, 15, tl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-trs-pil", 4, 3, "Class B", make_trs_pil),
    ("de-w02-trs-chs", 3, 2, "Class B", make_trs_chs),
    ("de-w02-trs-lmp", 2, 2, "Class B", make_trs_lmp),
    ("de-w02-trs-cpt", 3, 3, "Class B", make_trs_cpt),
    ("de-w02-trs-urn", 2, 2, "Class B", make_trs_urn),
    ("de-w02-trs-crw", 2, 2, "Class B", make_trs_crw),
    ("de-w02-trs-swd", 3, 2, "Class B", make_trs_swd),
    ("de-w02-trs-gem", 2, 3, "Class A", make_trs_gem),
    ("de-w02-trs-dor", 4, 4, "Class A", make_trs_dor),
    ("de-w02-trs-key", 2, 2, "Class B", make_trs_key),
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
    cell_w, cell_h = 368, 436
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b05 Arabian Nights Treasure Vault & Genie Lamp (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 42, 255),
            outline=(84, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 104, 126, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 56, 255), outline=(124, 110, 134, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 192, 255))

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

    verify_against_catalog("de02_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
