#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b10.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b10
Title: 설원 마을 거리등·눈사람·이정표·제설 장식 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light; respects hang=true)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "sn01_b10"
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

    def snow_pillow(self, x0: int, x1: int, y_top: int, thickness: int = 3) -> None:
        wh = R["white"]
        cw = R["coolwhite"]
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            edge = 1 if (x == x0 or x == x1) else 0
            wave = 1 if ((x * 7 + y_top * 3) % 5 == 0) else 0
            yt = y_top + edge
            yb = y_top + thickness - 1 + wave - edge
            if yb < yt:
                yb = yt
            for y in range(yt, yb + 1):
                if y == yt:
                    self.px(x, y, wh[6] if x < (x0 + x1) // 2 + 4 else wh[5])
                elif y == yb:
                    self.px(x, y, cw[3])
                else:
                    self.px(x, y, wh[5] if (x + y) % 3 != 0 else wh[4])

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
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
# 1. sn-w01-vil-lmp (2x3 = 32x48, Class A)
# Curved wrought-iron street lamppost topped with snow cap and warm amber lantern glow.
# ---------------------------------------------------------------------------
def make_vil_lmp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st_rock, ku, st = R["stone"], R["kuro"], R["steel"]
    og, yl = R["orange"], R["yellow"]

    # Carved stepped granite plinth base (x=6..16, y=38..44)
    c.chamfer_rect(6, 39, 16, 44, 1, st_rock[2])
    c.chamfer_rect(7, 38, 15, 42, 1, st_rock[4])
    c.hline(8, 14, 38, st_rock[5])
    c.snow_pillow(6, 16, 42, 2)

    # Wrought-iron octagonal lamppost column (x=10..12, y=7..38)
    c.rect(10, 7, 12, 38, ku[2])
    c.vline(10, 7, 38, st[4])
    # Molded iron collars along column
    for cy in (15, 27, 36):
        c.hline(9, 13, cy, st[3])
        c.px(10, cy, st[5])

    # Sweeping curved wrought-iron gooseneck bracket & decorative Nordic scroll (x=11..23, y=4..14)
    arm_pts = [(11, 8), (14, 5), (18, 4), (22, 6), (23, 10)]
    for i in range(len(arm_pts) - 1):
        c.thick_line(arm_pts[i][0], arm_pts[i][1], arm_pts[i + 1][0], arm_pts[i + 1][1], 0, ku[2])
        c.line(arm_pts[i][0], arm_pts[i][1], arm_pts[i + 1][0], arm_pts[i + 1][1], st[4])
    # Inner wrought-iron C-scroll brace
    c.line(12, 12, 17, 7, st[3])
    c.px(16, 9, st[4])
    c.snow_pillow(14, 21, 3, 2)

    # Suspended hexagonal wrought-iron street lantern (x=19..27, y=10..22)
    # Conical iron roof hood + plump snow cap
    c.poly([(23, 10), (27, 13), (19, 13)], ku[2])
    c.snow_pillow(19, 27, 9, 3)
    # Lantern glass cage & bottom iron finial
    c.rect(20, 14, 26, 20, ku[2])
    c.poly([(20, 20), (26, 20), (23, 23)], ku[2])

    c.outline_silhouette(ku[0], 4, 1, 29, 45)
    c.shadow_under(6, 18, 45, 46, R["ink"][0])

    # Warm amber-gold lantern panes & bright oil-wick core drawn AFTER outlining!
    c.rect(21, 14, 25, 19, og[3])
    c.rect(22, 15, 24, 19, og[5])
    c.vline(23, 15, 18, yl[5])
    c.vline(23, 14, 20, ku[1])  # slender center iron mullion? Wait - keep flame bright behind side mullions!
    c.vline(23, 15, 18, yl[5])
    c.px(21, 16, og[4])
    c.px(25, 16, og[4])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-vil-snm (2x2 = 32x32, Class B)
# Cheerful three-tier snowman wearing knitted red scarf, coal eyes, and pine-twig arms.
# ---------------------------------------------------------------------------
def make_vil_snm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh, cw = R["white"], R["coolwhite"]
    rd, cr, og, ku = R["red"], R["cream"], R["orange"], R["kuro"]
    wd, fl = R["wood"], R["foliage"]

    def snow_sphere(cx: float, cy: float, rx: float, ry: float) -> None:
        x_min, x_max = int(cx - rx - 1), int(cx + rx + 1)
        y_min, y_max = int(cy - ry - 1), int(cy + ry + 1)
        for y in range(max(0, y_min), min(c.h, y_max + 1)):
            for x in range(max(0, x_min), min(c.w, x_max + 1)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    light = -0.65 * dx - 0.75 * dy
                    if light > 0.45:
                        col = wh[6]
                    elif light > -0.05:
                        col = wh[5]
                    elif light > -0.45:
                        col = wh[4]
                    else:
                        col = cw[3] if light > -0.75 else wh[2]
                    c.px(x, y, col)

    # Bottom snow drift apron & three cheerful stacked snow tiers!
    c.snow_pillow(6, 25, 26, 2)
    snow_sphere(15.5, 22.8, 7.2, 4.8)
    snow_sphere(15.5, 15.8, 5.5, 4.0)
    snow_sphere(15.5, 9.2, 4.0, 3.5)

    # Branching pine-twig arms with evergreen spruce tufts on left & right!
    # Left twig arm
    c.line(10, 15, 4, 12, wd[2])
    c.line(6, 13, 5, 10, wd[3])
    c.px(4, 11, fl[4])
    c.px(5, 12, fl[3])
    # Right twig arm
    c.line(21, 15, 27, 11, wd[2])
    c.line(25, 12, 27, 14, wd[3])
    c.px(26, 10, fl[4])

    # Cozy Nordic knitted wool pom-pom cap on head (x=12..19, y=3..6)
    c.poly([(12, 6), (19, 6), (17, 3), (14, 3)], rd[3])
    c.hline(12, 19, 6, cr[5])  # cream fleece brim
    c.rect(15, 2, 16, 3, wh[6])  # fluffy white pom-pom

    # Coal eyes, bright orange carrot nose & three coal buttons
    c.px(14, 8, ku[0])
    c.px(17, 8, ku[0])
    c.hline(16, 19, 9, og[4])  # carrot nose jutting slightly right
    c.px(17, 9, og[5])
    for by in (15, 18, 22):
        c.px(16, by, ku[1])

    # Warm knitted crimson-and-cream scarf wrapped around neck + fringed tail!
    c.rect(11, 11, 20, 13, rd[3])
    c.hline(12, 19, 11, rd[4])
    c.px(14, 12, cr[5])
    c.px(18, 12, cr[5])
    # Hanging scarf tail on left chest (x=11..13, y=13..19)
    c.rect(11, 13, 13, 18, rd[3])
    c.vline(11, 13, 18, rd[4])
    c.hline(11, 13, 17, cr[5])
    c.px(11, 19, rd[4])
    c.px(13, 19, rd[4])

    c.outline_silhouette(R["ink"][1], 2, 0, 29, 29)
    c.shadow_under(7, 25, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-vil-bnc (3x2 = 48x32, Class B)
# Hefty hewn-cedar village bench with crisp white snow pillow along backrest and seat.
# ---------------------------------------------------------------------------
def make_vil_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, st = R["cha"], R["steel"]

    # Rear recessed leg posts for 3/4 depth
    for lx in (8, 38):
        c.rect(lx, 7, lx + 2, 26, wd[1])

    # Hewn-cedar backrest slats (x=6..41, y=7..16)
    for ry in (8, 12):
        c.rect(6, ry, 41, ry + 2, wd[2])
        c.hline(6, 41, ry, cd[4])
        c.hline(6, 41, ry + 1, wd[3])

    # Wide 3/4 plank seat top plane (x=5..42, y=16..21, 6px deep!) + front seat lip (y=22)
    c.rect(5, 16, 42, 21, fw[3])
    c.rect(6, 16, 41, 20, fw[4])
    c.hline(6, 41, 16, ch[6])
    c.hline(6, 41, 18, wd[2])  # plank gap between front & rear seat boards
    c.hline(5, 42, 22, wd[1])

    # Stout front slab legs & armrest blocks (straight vertical x=5..7, x=40..42)
    for px0 in (5, 40):
        c.rect(px0, 13, px0 + 2, 28, wd[2])
        c.vline(px0 + 1, 13, 27, cd[4])
        c.rect(px0 - 1, 13, px0 + 3, 15, cd[4])  # armrest cap
        c.px(px0 + 1, 20, st[5])  # iron bolt
    # Under-seat stretcher beam
    c.hline(8, 39, 25, wd[2])

    # Crisp white snow pillows capping entire backrest rail, armrests & untouched seat ends!
    c.snow_pillow(6, 41, 6, 3)
    c.snow_pillow(4, 8, 12, 2)
    c.snow_pillow(39, 43, 12, 2)
    c.snow_pillow(8, 17, 16, 3)
    c.snow_pillow(30, 39, 16, 3)
    c.snow_pillow(4, 9, 27, 2)
    c.snow_pillow(38, 43, 27, 2)

    c.outline_silhouette(dw[0], 2, 4, 45, 29)
    c.shadow_under(5, 43, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-vil-brd (3x3 = 48x48, Class A)
# Snow-capped steep-eaved timber noticeboard pinned with parchment quests and fur seals.
# ---------------------------------------------------------------------------
def make_vil_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    cr, yl, rd, st_fur, gl, wh = R["cream"], R["yellow"], R["red"], R["stone"], R["glass"], R["white"]

    # Straight vertical heavy spruce side posts anchored in stone footings (x=6..8, x=39..41)
    for px0 in (6, 39):
        c.rect(px0 - 1, 39, px0 + 3, 43, st_fur[2])
        c.hline(px0 - 1, px0 + 3, 39, st_fur[4])
        c.rect(px0, 13, px0 + 2, 41, wd[1])
        c.vline(px0 + 1, 13, 40, cd[4])

    # Recessed framed wooden bulletin backing board (x=9..38, y=14..34)
    c.rect(9, 14, 38, 34, wd[2])
    c.rect(10, 15, 37, 32, fw[2])
    c.hline(9, 38, 33, cd[4])  # bottom wooden ledge

    # Four pinned parchment quest notices with ink lines, red wax seals & wolf-fur bounty tail!
    # 1) Large bounty scroll on left (x=12..19, y=17..28)
    c.rect(12, 17, 19, 28, cr[5])
    c.hline(12, 19, 17, cr[6])
    for ly in (19, 21, 23, 25):
        c.hline(13, 18, ly, wd[3])
    c.rect(17, 26, 18, 27, rd[4])  # crimson wax seal

    # 2) Golden royal decree notice top-center (x=21..28, y=16..24)
    c.rect(21, 16, 28, 24, yl[5])
    for ly in (18, 20, 22):
        c.hline(22, 27, ly, R["cha"][4])
    c.px(24, 16, rd[4])  # top pin

    # 3) Small note bottom-center (x=21..26, y=26..31)
    c.rect(21, 26, 26, 31, cr[4])
    c.hline(22, 25, 28, wd[2])
    c.px(25, 30, rd[3])

    # 4) Hunter guild notice on right + hanging grey fur trophy seal (x=30..36, y=18..28)
    c.rect(30, 18, 36, 27, cr[5])
    for ly in (20, 22, 24):
        c.hline(31, 35, ly, wd[3])
    c.px(33, 26, rd[4])
    # Fur tail bounty charm dangling below seal (x=32..34, y=28..33)
    c.poly([(33, 27), (35, 31), (33, 33), (32, 31)], st_fur[4])
    c.px(33, 29, wh[5])

    # Steep-eaved 3/4 Nordic Timber Hood Roof (x=3..44, y=4..14, 11px deep!)
    c.rect(3, 5, 44, 14, wd[2])
    c.rect(4, 5, 43, 12, cd[3])
    for rx in range(8, 42, 6):
        c.vline(rx, 5, 13, wd[1])
    c.hline(3, 44, 14, dw[0])

    # Thick winter snow blanket crowning roof + icicles & base snowdrifts
    c.snow_pillow(3, 44, 3, 4)
    c.snow_pillow(4, 16, 11, 3)
    c.snow_pillow(31, 43, 11, 3)
    for ix in (19, 24, 29):
        c.px(ix, 15, wh[6])
        c.px(ix, 16, gl[5])
    c.snow_pillow(5, 11, 42, 2)
    c.snow_pillow(36, 42, 42, 2)

    c.outline_silhouette(dw[0], 1, 1, 46, 45)
    c.shadow_under(5, 43, 45, 46, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-vil-chr (2x3 = 32x48, Class A)
# Festive Nordic Yule pole wrapped in evergreen boughs, red ribbons, and glowing lanterns.
# ---------------------------------------------------------------------------
def make_vil_chr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    fl, gn, rd, yl, og, st = R["foliage"], R["green"], R["red"], R["yellow"], R["orange"], R["steel"]

    # Snow-dusted stone & timber cross base (x=7..24, y=39..44)
    c.chamfer_rect(7, 39, 24, 44, 1, R["stone"][2])
    c.chamfer_rect(8, 39, 23, 42, 1, R["stone"][4])
    c.snow_pillow(7, 24, 42, 2)

    # Tall central cedar Yule pole (x=14..17, y=7..41) + horizontal cross-arm (x=5..26, y=13..15)
    c.rect(14, 7, 17, 41, wd[2])
    c.vline(15, 7, 40, cd[4])
    c.rect(5, 13, 26, 15, wd[2])
    c.hline(5, 26, 13, cd[4])

    # Woven golden-straw Yule Sun-Star finial at peak (cx=15.5, cy=5)
    c.hline(13, 18, 5, yl[5])
    c.vline(15, 2, 8, yl[5])
    c.vline(16, 3, 7, R["cha"][6])
    c.px(14, 4, yl[4])
    c.px(17, 6, yl[4])

    # Lush evergreen spruce wreath suspended around cross-arm intersection (cx=15.5, cy=15.5, r=6.5)
    for ang_i in range(36):
        ang = 2.0 * math.pi * ang_i / 36.0
        wx = int(round(15.5 + 6.2 * math.cos(ang)))
        wy = int(round(15.5 + 6.2 * math.sin(ang)))
        c.ellipse(wx, wy, 1.8, 1.8, fl[2] if wy > 15 else gn[2])
        c.px(wx - 1, wy - 1, gn[4] if ang_i % 2 == 0 else fl[4])

    # Evergreen garland & crimson Yule ribbon spiraled down pole shaft (y=22..38)
    for gy in range(23, 38, 3):
        c.rect(13, gy, 18, gy + 1, gn[2])
        c.px(14, gy, gn[4])
        c.px(16, gy + 1, rd[4])
    # Big festive crimson Yule ribbon bow & fluttering tails at base of wreath (y=20..27)
    c.rect(13, 20, 18, 22, rd[3])
    c.px(13, 20, rd[5])
    c.px(18, 20, rd[4])
    c.line(14, 22, 11, 27, rd[4])
    c.line(17, 22, 20, 27, rd[3])
    # Crimson berry dots around wreath
    for bx, by in ((15, 9), (10, 15), (21, 15)):
        c.px(bx, by, rd[4])

    # Twin miniature hanging iron-and-brass lanterns at left (x=5..8) & right (x=23..26) tips!
    for lx in (5, 23):
        c.vline(lx + 1, 15, 16, st[4])
        c.rect(lx, 17, lx + 3, 21, st[1])
        c.hline(lx, lx + 3, 17, st[4])

    # Snow tufts on cross-arm & top of wreath
    c.snow_pillow(5, 9, 12, 2)
    c.snow_pillow(22, 26, 12, 2)
    c.snow_pillow(13, 18, 8, 2)

    c.outline_silhouette(dw[0], 2, 0, 29, 45)
    c.shadow_under(7, 24, 45, 46, R["ink"][0])

    # Warm glowing amber lantern cores drawn AFTER outlining!
    for lx in (5, 23):
        c.rect(lx + 1, 18, lx + 2, 20, og[4])
        c.px(lx + 1, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-vil-bel (2x3 = 32x48, Class A)
# Steep-roofed timber belfry frame housing a frost-rimmed bronze blizzard warning bell.
# ---------------------------------------------------------------------------
def make_vil_bel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, og, yl, st, sw = R["cha"], R["orange"], R["yellow"], R["steel"], R["straw"]
    cw, wh, gl = R["coolwhite"], R["white"], R["glass"]

    # Granite plinth base & straight vertical belfry timber posts (x=6..8, x=23..25)
    c.chamfer_rect(4, 39, 27, 44, 1, R["stone"][2])
    c.chamfer_rect(5, 39, 26, 42, 1, R["stone"][4])
    for px0 in (6, 23):
        c.rect(px0, 14, px0 + 2, 40, wd[1])
        c.vline(px0 + 1, 14, 39, cd[4])
    # Knee braces & bottom timber tie-beam
    c.line(8, 19, 12, 15, wd[3])
    c.line(23, 19, 19, 15, wd[3])
    c.rect(8, 35, 23, 37, wd[2])
    c.hline(8, 23, 35, cd[4])

    # Forged-iron bell yoke & heavy cast-bronze blizzard warning bell (cx=15.5, y=16..29)!
    c.rect(13, 16, 18, 18, st[2])
    c.hline(12, 19, 17, st[4])
    # Classic flared bronze bell silhouette (y=18..28)
    for y in range(18, 29):
        hw = 3 if y < 22 else (4 if y < 26 else 6)
        x0, x1 = 15 - hw, 16 + hw
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            col = yl[5] if (0.18 <= rel <= 0.35) else (og[4] if rel < 0.55 else (ch[5] if rel < 0.8 else ch[3]))
            c.px(x, y, col)
    # Frost-rimmed lower bell lip & dark iron clapper ball beneath!
    c.hline(10, 21, 28, cw[5])
    c.px(12, 28, wh[6])
    c.rect(15, 29, 16, 30, st[3])
    c.px(15, 29, st[5])

    # Braided hemp pull-rope dangling down right inside post (x=21, y=17..37)
    c.vline(21, 17, 36, sw[5])
    c.rect(20, 35, 21, 37, ch[6])  # knotted rope pull-loop

    # Steep-roofed 3/4 Nordic Timber Belfry Gable (x=3..28, y=3..16) + thick snow cap!
    c.poly([(15, 3), (28, 15), (3, 15)], wd[2])
    c.poly([(15, 4), (26, 14), (5, 14)], cd[3])
    for dx in range(13):
        y_s = 3 + (dx * 11) // 12
        c.snow_pillow(15 - dx, 16 + dx, max(2, y_s - 1), 3)
    for ix in (5, 26):
        c.px(ix, 16, wh[6])
        c.px(ix, 17, gl[5])
    c.snow_pillow(4, 10, 42, 2)
    c.snow_pillow(21, 27, 42, 2)

    c.outline_silhouette(dw[0], 1, 0, 30, 45)
    c.shadow_under(4, 27, 45, 46, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-vil-fnt (3x3 = 48x48, Class A)
# Tiered granite village fountain frozen into sparkling cyan icicle curtains.
# ---------------------------------------------------------------------------
def make_vil_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st_rock, fg, ku = R["stone"], R["flagstone"], R["kuro"]
    gl, cw, wh = R["glass"], R["coolwhite"], R["white"]

    # Lower 3/4 circular fjord-granite basin (cx=23.5, cy=33.5, rx=19, ry=8, wall down to y=42)
    for dy in range(7, 0, -1):
        c.ellipse(23.5, 33.5 + dy, 19.0, 8.0, st_rock[1] if dy >= 5 else st_rock[2])
    # Carved masonry joints around front stone basin wall
    for jx in (9, 16, 24, 31, 38):
        c.vline(jx, 38, 43, fg[0])
        c.px(jx + 1, 40, st_rock[4])
    # Top 3/4 granite rim of lower basin
    c.ellipse(23.5, 33.5, 19.0, 8.0, st_rock[4])
    c.ellipse(23.5, 33.5, 15.8, 6.2, gl[3])  # solid frozen glacier-blue basin surface!
    c.ellipse(22.5, 33.0, 12.5, 4.6, gl[5])
    # Diagonal specular ice sheen across frozen lower pool
    c.line(13, 34, 22, 31, wh[6])
    c.line(25, 36, 34, 33, cw[5])

    # Central granite pedestal shaft rising out of frozen pool (x=20..27, y=20..34)
    c.rect(20, 20, 27, 34, st_rock[2])
    c.rect(21, 20, 25, 34, st_rock[4])

    # Upper 3/4 granite fountain bowl (cx=23.5, cy=18.5, rx=11, ry=4.5)
    c.ellipse(23.5, 20.0, 10.5, 4.2, st_rock[2])
    c.ellipse(23.5, 18.0, 11.2, 4.5, st_rock[4])
    c.ellipse(23.5, 18.0, 9.0, 3.3, gl[5])  # frozen upper bowl water

    # Sparkling cyan-and-white icicle curtains frozen mid-cascade around upper bowl (y=19..33)!
    icicles = [
        (13, 20, 8), (15, 21, 10), (17, 21, 7), (19, 22, 11),
        (22, 22, 9), (25, 22, 11), (28, 22, 8), (30, 21, 10), (32, 21, 7), (34, 20, 8),
    ]
    for ix, iy0, ilen in icicles:
        for dy in range(ilen):
            if dy < 2:
                col = wh[6]
            elif dy < ilen - 2:
                col = gl[6] if (ix + dy) % 2 == 0 else cw[5]
            else:
                col = gl[4]
            c.px(ix, iy0 + dy, col)

    # Carved granite finial spout at crown (x=21..26, y=7..18) + snow cap & top icicles!
    c.rect(21, 10, 26, 18, st_rock[3])
    c.vline(22, 10, 17, st_rock[5])
    c.ellipse(23.5, 9.5, 3.5, 2.0, st_rock[4])
    c.snow_pillow(20, 27, 6, 3)
    for tx in (20, 27):
        c.vline(tx, 10, 15, gl[6])
        c.px(tx, 10, wh[6])

    # Snow pillows resting along lower stone rim
    c.snow_pillow(5, 12, 34, 2)
    c.snow_pillow(35, 42, 34, 2)

    c.outline_silhouette(ku[0], 2, 4, 45, 44)
    c.shadow_ellipse(23.5, 39.0, 20.0, 6.8, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-vil-box (2x2 = 32x32, Class B)
# Snow-topped red-painted Nordic timber parcel box mounted on a cedar post.
# ---------------------------------------------------------------------------
def make_vil_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    rd, mp, yl, st = R["red"], R["maple"], R["yellow"], R["steel"]

    # Snowy stone footing & stout cedar mounting post (x=13..18, y=20..28)
    c.chamfer_rect(10, 25, 21, 28, 1, R["stone"][2])
    c.rect(13, 20, 18, 27, wd[2])
    c.vline(14, 20, 26, cd[4])
    c.snow_pillow(10, 21, 26, 2)

    # Red-painted 3/4 Nordic timber parcel cabinet (straight vertical walls x=6..25, y=10..21)
    c.rect(6, 10, 25, 21, mp[2])
    c.rect(7, 11, 24, 20, rd[3])
    c.vline(7, 11, 20, rd[4])
    # Dark brass-trimmed mail drop slot (x=10..21, y=12..13)
    c.rect(10, 12, 21, 13, yl[4])
    c.hline(11, 20, 13, dw[0])
    # Painted golden Nordic post-horn emblem & iron latch on front door (y=15..19)
    c.hline(13, 17, 17, yl[5])
    c.px(12, 16, yl[5])
    c.px(18, 16, yl[5])
    c.px(15, 18, R["cha"][6])
    c.rect(22, 15, 23, 17, st[4])  # iron latch

    # Pitched 3/4 wooden eave lid (x=4..27, y=5..10) + plump white snow pillow cap!
    c.rect(4, 6, 27, 10, wd[2])
    c.rect(5, 6, 26, 9, cd[3])
    c.hline(4, 27, 10, mp[1])
    c.snow_pillow(4, 27, 4, 4)

    c.outline_silhouette(dw[0], 2, 2, 29, 29)
    c.shadow_under(9, 22, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-vil-lan (1x2 = 16x32, Class A)
# Carved low granite trail bollard housing a sheltered warm orange oil flame.
# ---------------------------------------------------------------------------
def make_vil_lan() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    st_rock, ku = R["stone"], R["kuro"]
    og, yl = R["orange"], R["yellow"]

    # Stepped granite base & chiseled stone shaft (x=3..12, y=18..28)
    c.rect(3, 24, 12, 28, st_rock[2])
    c.hline(3, 12, 24, st_rock[4])
    c.rect(4, 18, 11, 24, st_rock[3])
    c.vline(4, 18, 24, st_rock[5])
    c.vline(11, 18, 24, st_rock[1])
    # Carved vertical rune notch on bollard shaft
    c.vline(7, 20, 23, st_rock[1])
    c.px(8, 21, st_rock[4])

    # Sheltered stone lantern firebox chamber (x=3..12, y=10..18)
    c.rect(3, 10, 12, 18, st_rock[2])
    c.vline(3, 10, 18, st_rock[4])
    c.rect(5, 11, 10, 16, ku[1])  # dark iron firebox window

    # 3/4 Pyramidal granite cap (x=2..13, y=6..10) + plump white snow pillow!
    c.poly([(7, 5), (13, 10), (2, 10)], st_rock[3])
    c.hline(3, 12, 9, st_rock[4])
    c.snow_pillow(2, 13, 4, 3)
    c.snow_pillow(3, 12, 27, 2)

    c.outline_silhouette(ku[0], 0, 2, 15, 29)
    c.shadow_under(3, 13, 29, 30, R["ink"][0])

    # Sheltered warm orange-gold oil flame drawn AFTER outlining!
    c.rect(6, 12, 9, 16, og[3])
    c.rect(7, 12, 8, 15, og[5])
    c.vline(7, 13, 15, yl[5])
    c.px(8, 14, yl[4])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-vil-wre (2x2 = 32x32, Class B, hang=true)
# Evergreen spruce wall wreath accented with crimson berries and gold ribbon.
# ---------------------------------------------------------------------------
def make_vil_wre() -> Canvas:
    c = Canvas(2, 2)  # 32x32 (wall-mounted hang=true: transparent center hole, no floor drop-shadow!)
    fl, gn, md = R["foliage"], R["green"], R["midori"]
    rd, yl, ch = R["red"], R["yellow"], R["cha"]
    wh, cw = R["white"], R["coolwhite"]

    # Circular spruce bough wreath ring (cx=15.5, cy=13.5, outer r=10.2, inner hole r=4.6)
    cx, cy = 15.5, 13.5
    for y in range(2, 26):
        for x in range(3, 29):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            # Organic pine-needle silhouette wave around inner & outer ring
            ang = math.atan2(dy, dx)
            tuft = 0.65 * math.sin(ang * 11.0) + 0.35 * math.cos(ang * 7.0)
            if 4.5 + tuft * 0.4 <= dist <= 10.0 + tuft:
                light = -0.6 * (dx / 10.0) - 0.75 * (dy / 10.0)
                h = ((x * 73) ^ (y * 37)) % 7
                if light > 0.25:
                    col = gn[4] if h in (0, 1) else (md[5] if h == 2 else gn[3])
                elif light > -0.25:
                    col = gn[3] if h in (0, 1) else (fl[4] if h == 2 else gn[2])
                else:
                    col = fl[2] if h != 0 else fl[1]
                c.px(x, y, col)

    # Three nestled brown spruce pinecones (top-left, top-right, left-low)
    for px0, py0 in ((9, 8), (21, 8), (9, 17)):
        c.rect(px0, py0, px0 + 1, py0 + 2, ch[3])
        c.px(px0, py0, ch[6])
        c.px(px0 + 1, py0 + 1, ch[5])

    # Clusters of bright crimson winter holly berries around the wreath
    berry_clusters = [(15, 6), (22, 13), (8, 13), (21, 18)]
    for bx, by in berry_clusters:
        c.px(bx, by, rd[4])
        c.px(bx + 1, by + 1, rd[3])
        c.px(bx - 1, by + 1, rd[5])

    # Light frost & snow dusting along the top arch of the outdoor door wreath
    for sx, sy in ((12, 4), (13, 4), (14, 3), (15, 3), (16, 3), (17, 4), (18, 4)):
        c.px(sx, sy, wh[6] if sx < 16 else cw[5])
        c.px(sx, sy + 1, wh[4])

    # Festive crimson-and-gold Yule ribbon bow & twin swallowtail tails at bottom (y=20..29)!
    # Bow loops (x=11..20, y=20..23)
    c.poly([(11, 20), (14, 21), (14, 23), (11, 23)], rd[4])
    c.poly([(20, 20), (17, 21), (17, 23), (20, 23)], rd[3])
    c.hline(11, 13, 20, rd[5])
    c.hline(18, 20, 20, yl[4])  # gold trim edge
    # Golden knot center
    c.rect(15, 21, 16, 22, yl[5])
    # Twin swallowtail ribbon tails fluttering downward (y=23..29, no ground shadow!)
    c.poly([(14, 23), (15, 23), (13, 29), (11, 28)], rd[4])
    c.vline(12, 25, 28, yl[4])
    c.poly([(16, 23), (17, 23), (20, 28), (18, 29)], rd[3])
    c.vline(19, 25, 28, yl[4])

    # Crisp dark evergreen contour (including inner ring hole!) — NO ground shadow_under since hang=true!
    c.outline_silhouette(fl[0], 1, 1, 30, 30)
    return c


# ---------------------------------------------------------------------------
# Registry, strict verification & 4x QA sheet builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-vil-lmp", 2, 3, "Class A", make_vil_lmp),
    ("sn-w01-vil-snm", 2, 2, "Class B", make_vil_snm),
    ("sn-w01-vil-bnc", 3, 2, "Class B", make_vil_bnc),
    ("sn-w01-vil-brd", 3, 3, "Class A", make_vil_brd),
    ("sn-w01-vil-chr", 2, 3, "Class A", make_vil_chr),
    ("sn-w01-vil-bel", 2, 3, "Class A", make_vil_bel),
    ("sn-w01-vil-fnt", 3, 3, "Class A", make_vil_fnt),
    ("sn-w01-vil-box", 2, 2, "Class B", make_vil_box),
    ("sn-w01-vil-lan", 1, 2, "Class A", make_vil_lan),
    ("sn-w01-vil-wre", 2, 2, "Class B (hang)", make_vil_wre),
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
    cols, rows = 5, 2
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN01 Snow North Village - Batch sn01_b10 Street Lanterns, Snowman & Yule Decor (4x QA | snow-north.json)",
        fill=(232, 242, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(62, 80, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 86, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 86, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 118, 144, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(98, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(235, 244, 254, 255))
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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
