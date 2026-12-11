#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b08.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b08
Title: 순록 목장·눈덮인 울타리·건초 더미·겨울 여물통 (10)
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

BATCH_NAME = "sn01_b08"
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
# 1. sn-w01-rnc-fen (4x2 = 64x32, Class B)
# Rustic split-rail Nordic timber paddock fence crowned with soft snow pillows.
# ---------------------------------------------------------------------------
def make_rnc_fen() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw, wd, cd, ch = R["darkwood"], R["wood"], R["cedar"], R["cha"]

    # Two horizontal split-spruce paddock rails (upper y=12..15, lower y=20..23)
    for ry in (12, 20):
        c.rect(3, ry, 60, ry + 3, wd[2])
        c.hline(3, 60, ry, cd[4])
        c.hline(3, 60, ry + 1, wd[3])
        c.hline(3, 60, ry + 3, dw[1])
        # Rustic split-bark grain dashes
        for gx in range(7, 58, 7):
            c.hline(gx, gx + 2, ry + 2, dw[2])

    # Four stout upright hewn-cedar fence posts (straight vertical)
    posts = (5, 22, 39, 55)
    for px0 in posts:
        c.rect(px0, 7, px0 + 3, 27, wd[1])
        c.rect(px0 + 1, 7, px0 + 2, 26, wd[3])
        c.vline(px0 + 1, 7, 26, cd[4])
        # Rawhide / iron cross-lashing where rails meet post
        for ly in (13, 21):
            c.hline(px0, px0 + 3, ly, ch[5])
            c.px(px0 + 1, ly, ch[7])

    # Soft winter snow pillows crowning each post cap, top rail spans & post footings!
    c.snow_pillow(9, 21, 10, 3)
    c.snow_pillow(26, 38, 10, 3)
    c.snow_pillow(43, 54, 10, 3)
    for px0 in posts:
        c.snow_pillow(px0 - 1, px0 + 4, 5, 3)
        c.snow_pillow(px0 - 1, px0 + 4, 26, 2)

    c.outline_silhouette(dw[0], 1, 3, 62, 29)
    c.shadow_under(4, 60, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-rnc-gat (3x2 = 48x32, Class B)
# Sturdy latched timber corral gate flanked by snow-capped cedar posts.
# ---------------------------------------------------------------------------
def make_rnc_gat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    st, ch = R["steel"], R["cha"]

    # Hinged corral gate frame spanning x=10..37, y=10..25
    # Vertical end stiles of gate
    for gx in (10, 35):
        c.rect(gx, 10, gx + 2, 25, fw[3])
        c.vline(gx, 10, 25, fw[5])
    # Top, middle & bottom horizontal gate rails
    for ry in (11, 17, 22):
        c.rect(10, ry, 37, ry + 2, fw[3])
        c.hline(10, 37, ry, ch[6])
        c.hline(10, 37, ry + 2, wd[2])
    # Diagonal Z-brace plank across gate
    c.thick_line(12, 22, 34, 13, 1, ch[5])
    c.line(12, 21, 34, 12, ch[7])

    # Left & right thick squared cedar gateposts (x=4..8, x=39..43)
    for px0 in (4, 39):
        # Stone footing collar at bottom
        c.rect(px0 - 1, 24, px0 + 5, 27, R["stone"][2])
        c.hline(px0 - 1, px0 + 5, 24, R["stone"][4])
        # Cedar post shaft
        c.rect(px0, 6, px0 + 4, 26, wd[2])
        c.rect(px0 + 1, 6, px0 + 3, 25, wd[3])
        c.vline(px0 + 1, 6, 25, cd[5])

    # Forged-iron strap hinges on left post & sliding latch bolt on right post
    for hy in (12, 23):
        c.rect(7, hy, 14, hy + 1, st[2])
        c.hline(8, 13, hy, st[4])
        c.px(13, hy, st[6])
    # Right latch bar
    c.rect(33, 17, 40, 18, st[2])
    c.hline(34, 39, 17, st[5])
    c.vline(36, 15, 18, st[4])  # lift handle

    # Fluffy snow caps on both tall gateposts & top gate rail
    c.snow_pillow(3, 9, 4, 4)
    c.snow_pillow(38, 44, 4, 4)
    c.snow_pillow(12, 34, 9, 2)
    c.snow_pillow(3, 9, 26, 2)
    c.snow_pillow(38, 44, 26, 2)

    c.outline_silhouette(dw[0], 1, 2, 46, 29)
    c.shadow_under(3, 44, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-rnc-hay (3x3 = 48x48, Class B)
# Tall stacked golden-straw winter haystack capped with a thick blanket of white snow.
# ---------------------------------------------------------------------------
def make_rnc_hay() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, yl, sw = R["cha"], R["yellow"], R["straw"]
    wh, cw, st = R["white"], R["coolwhite"], R["steel"]

    # Low slatted timber pallet base keeping winter hay dry off snow (x=8..38, y=39..43)
    c.rect(8, 40, 38, 43, wd[2])
    c.hline(8, 38, 40, cd[4])
    for kx in (11, 19, 27, 35):
        c.rect(kx, 41, kx + 2, 43, dw[2])

    # Central Nordic wooden hay-pole tip rising out of crown (x=22..24, y=3..9)
    c.rect(22, 3, 24, 9, wd[2])
    c.vline(22, 3, 9, cd[5])

    # Domed beehive golden-straw haystack body (y=9..41)
    for y in range(9, 42):
        t = (y - 9) / 32.0
        half_w = int(round(6 + 13.5 * math.sin(min(1.0, t * 1.15) * math.pi * 0.52)))
        if y > 36:
            half_w -= (y - 36) // 2
        x0, x1 = 23 - half_w, 23 + half_w
        for x in range(x0, x1 + 1):
            rel_x = (x - x0) / max(1, x1 - x0)
            base = ch[6] if rel_x < 0.35 else (ch[5] if rel_x < 0.7 else ch[3])
            # Shaggy thatched straw wisps texture (organic radial thatch clusters)
            h = ((x * 73) ^ (y * 37) ^ ((x // 2) * 19)) % 11
            if h in (0, 1) and rel_x < 0.65:
                base = yl[5]
            elif h in (2, 3):
                base = ch[7] if rel_x < 0.5 else sw[3]
            elif h == 5:
                base = ch[4] if rel_x < 0.5 else wd[2]
            c.px(x, y, base)
        # Shaggy outer straw fringes
        if y % 3 == 0 and y > 20:
            c.px(x0 - 1, y, ch[6])
            c.px(x1 + 1, y, ch[3])

    # Thick draped white snow blanket capping upper dome (y=7..22) with scalloped overhang!
    for y in range(7, 23):
        t = (y - 7) / 15.0
        half_w = int(round(5 + 12.5 * math.sin(min(1.0, t * 1.1) * math.pi * 0.5)))
        x0, x1 = 23 - half_w, 23 + half_w
        for x in range(x0, x1 + 1):
            wave_bot = 20 + int(2.2 * math.sin(x * 0.55))
            if y <= wave_bot:
                rel_x = (x - x0) / max(1, x1 - x0)
                if y <= 9 or (rel_x < 0.45 and y < wave_bot - 2):
                    col = wh[6]
                elif y >= wave_bot - 1:
                    col = cw[3]
                else:
                    col = wh[5] if rel_x < 0.75 else wh[4]
                c.px(x, y, col)
    c.snow_pillow(21, 25, 2, 2)  # snow tuft on pole tip

    # Two-prong iron & ash pitchfork leaning against right side (x=35..42, y=18..42)
    c.line(41, 18, 36, 36, ch[6])
    c.line(42, 18, 37, 36, wd[3])
    # Curved steel fork tines at bottom
    c.hline(34, 38, 36, st[4])
    c.line(34, 36, 33, 42, st[5])
    c.line(38, 36, 37, 42, st[4])

    c.snow_pillow(6, 13, 41, 2)

    c.outline_silhouette(dw[0], 3, 1, 44, 44)
    c.shadow_under(7, 41, 44, 45, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-rnc-fed (3x3 = 48x48, Class A)
# Timber A-frame covered hay manger stuffed with dry lichen and golden fodder.
# ---------------------------------------------------------------------------
def make_rnc_fed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, yl, md, ms = R["cha"], R["yellow"], R["midori"], R["moss"]
    gl, wh = R["glass"], R["white"]

    # Heavy timber ground skids & straight vertical corner posts (x=6..7, x=40..41)
    c.rect(4, 40, 10, 42, wd[2])
    c.rect(37, 40, 43, 42, wd[2])
    for px0 in (6, 40):
        c.rect(px0, 14, px0 + 1, 42, wd[1])
        c.vline(px0 + 1, 14, 41, cd[4])

    # Lower 3/4 catch-trough manger box (x=6..41, y=31..39)
    c.rect(6, 31, 41, 35, dw[1])  # trough interior
    # Fallen golden hay & pale reindeer lichen in lower trough
    for x in range(8, 40):
        c.px(x, 33, ch[6] if x % 3 != 0 else md[5])
        c.px(x, 34, yl[4] if x % 2 == 0 else ms[4])
    c.rect(5, 35, 42, 39, wd[2])  # front trough plank
    c.hline(5, 42, 35, fw[4])
    c.hline(6, 41, 37, wd[3])

    # Central V-cradle fodder basket stuffed with golden hay & silvery reindeer lichen (y=17..31)
    c.rect(9, 18, 38, 30, ch[4])
    for y in range(18, 31):
        for x in range(9, 39):
            k = (x * 7 + y * 5) % 8
            if k in (0, 1):
                c.px(x, y, yl[5])
            elif k in (2, 3):
                c.px(x, y, md[5])  # pale Nordic reindeer moss/lichen
            elif k == 4:
                c.px(x, y, ms[5])
            elif k == 5:
                c.px(x, y, ch[6])
    # Angled wooden manger slats in front of fodder so animals pull hay through!
    for sx in range(10, 39, 4):
        c.vline(sx, 18, 31, wd[2])
        c.vline(sx + 1, 18, 31, cd[4])
    c.hline(8, 39, 18, wd[2])
    c.hline(8, 39, 30, wd[1])

    # True 3/4 Sloped Timber Shelter Roof (x=3..44, y=5..16, 12px deep!)
    c.rect(3, 5, 44, 16, wd[2])
    c.rect(4, 5, 43, 14, cd[3])
    for rx in range(8, 42, 6):
        c.vline(rx, 5, 15, wd[1])
    c.hline(3, 44, 16, dw[0])

    # Thick snow blanket crowning the feeder roof + cyan icicles
    c.snow_pillow(3, 44, 3, 5)
    c.snow_pillow(4, 15, 13, 3)
    c.snow_pillow(32, 43, 13, 3)
    for ix in (18, 25, 30):
        c.px(ix, 17, wh[6])
        c.px(ix, 18, gl[5])
    c.snow_pillow(4, 10, 41, 2)
    c.snow_pillow(37, 43, 41, 2)

    c.outline_silhouette(dw[0], 1, 1, 46, 44)
    c.shadow_under(4, 43, 44, 45, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-rnc-wat (3x2 = 48x32, Class B)
# Hollowed granite livestock trough steaming gently with floating ice shards.
# ---------------------------------------------------------------------------
def make_rnc_wat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st, fg, ku = R["stone"], R["flagstone"], R["kuro"]
    gl, cw, wh = R["glass"], R["coolwhite"], R["white"]

    # Heavy chiseled fjord-granite rectangular trough (straight vertical sides x=4..43)
    # 3/4 Thick stone top rim plane (y=7..18, 12px deep!)
    c.chamfer_rect(4, 7, 43, 18, 1, st[3])
    c.chamfer_rect(5, 7, 42, 17, 1, st[4])
    c.hline(6, 41, 7, st[5])

    # Hollowed water basin inside stone rim (x=8..39, y=9..16)
    c.rect(8, 9, 39, 16, st[1])  # inner stone wall shadow
    c.rect(8, 10, 39, 16, gl[2])  # deep winter spring water
    c.rect(10, 11, 37, 15, gl[3])
    c.hline(14, 32, 12, gl[4])  # water surface ripple

    # Floating pale-cyan & white ice shards clinging to trough corners
    c.poly([(8, 10), (15, 10), (13, 14), (8, 15)], gl[5])
    c.hline(9, 14, 10, wh[6])
    c.poly([(33, 11), (39, 10), (39, 15), (35, 15)], gl[5])
    c.hline(34, 38, 11, cw[5])
    # Small drifting ice crystal in middle-right
    c.rect(26, 13, 28, 14, gl[6])
    c.px(26, 13, wh[6])

    # Chiseled granite front elevation (y=19..27)
    c.rect(4, 19, 43, 27, st[2])
    c.hline(4, 43, 19, st[1])  # rim bevel shadow
    c.rect(5, 20, 42, 25, fg[3])
    # Carved Nordic masonry joints & rune-like chisel marks
    for jx in (14, 24, 34):
        c.vline(jx, 19, 27, st[1])
        c.vline(jx + 1, 20, 26, st[4])
    # Stout stone pedestal feet at ends
    c.rect(4, 25, 11, 28, st[1])
    c.rect(36, 25, 43, 28, st[1])

    # Crisp snow pillows resting on stone corners & ground base
    c.snow_pillow(5, 13, 6, 2)
    c.snow_pillow(35, 42, 6, 2)
    c.snow_pillow(4, 11, 26, 2)
    c.snow_pillow(36, 43, 26, 2)

    c.outline_silhouette(ku[0], 2, 3, 45, 29)
    c.shadow_under(5, 43, 29, 30, R["ink"][0])

    # Gentle pale steam wisps rising above warm water drawn AFTER outlining!
    for sx, sy in ((19, 8), (20, 6), (19, 4), (25, 7), (24, 5), (29, 8), (30, 6)):
        c.px(sx, sy, wh[6] if sy % 2 == 0 else cw[4])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-rnc-shd (4x3 = 64x48, Class A)
# Open-front timber lean-to animal shelter with snow-heavy roof and straw floor.
# ---------------------------------------------------------------------------
def make_rnc_shd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, yl, sw = R["cha"], R["yellow"], R["straw"]
    gl, wh, st, og = R["glass"], R["white"], R["steel"], R["orange"]

    # Enclosed horizontal notched-log back wall & sheltered dark interior (x=7..56, y=18..35)
    c.rect(7, 18, 56, 35, dw[1])
    for ly in range(20, 35, 3):
        c.hline(8, 55, ly, wd[2])
        c.hline(8, 55, ly + 1, dw[2])

    # Wide 3/4 interior straw bedding floor (x=7..56, y=33..43, 11px deep!)
    c.rect(7, 33, 56, 43, ch[4])
    for y in range(33, 44):
        for x in range(7, 57):
            m = ((x * 67) ^ (y * 41) ^ ((x // 3) * 13)) % 11
            if m in (0, 1):
                c.px(x, y, ch[6])
            elif m == 2:
                c.px(x, y, yl[4])
            elif m in (3, 4):
                c.px(x, y, sw[4])
            elif m == 5 and y < 37:
                c.px(x, y, wd[2])  # interior rear shadow falloff
    # Wooden water bucket tucked inside left corner (x=10..16, y=33..40)
    c.rect(10, 35, 16, 40, wd[3])
    c.hline(10, 16, 37, st[3])
    c.ellipse(13.0, 35.0, 3.0, 1.3, gl[4])
    # Stacked fodder bale tucked inside right corner (x=44..53, y=29..38)
    c.rect(44, 29, 53, 38, ch[5])
    c.rect(45, 29, 52, 33, ch[7])
    c.vline(47, 29, 38, R["red"][3])
    c.vline(50, 29, 38, R["red"][3])

    # Small hanging storm lantern frame under front beam center (x=30..33, y=20..25)
    c.vline(31, 19, 20, st[3])
    c.rect(30, 21, 33, 25, st[1])

    # Straight vertical corner log pillars & front lintel beam (x=5..7, x=56..58)
    for px0 in (5, 56):
        c.rect(px0, 17, px0 + 2, 43, wd[1])
        c.vline(px0 + 1, 17, 42, cd[4])
        # Diagonal knee braces under lintel
    c.thick_line(8, 24, 13, 19, 1, wd[3])
    c.thick_line(55, 24, 50, 19, 1, wd[3])
    c.rect(5, 17, 58, 19, wd[2])
    c.hline(5, 58, 18, cd[3])

    # True 3/4 Sloped Heavy Timber Roof (x=3..60, y=4..16, 13px deep!)
    c.rect(3, 4, 60, 16, wd[2])
    c.rect(4, 4, 59, 14, cd[3])
    for rx in range(9, 58, 7):
        c.vline(rx, 4, 15, wd[1])

    # Heavy winter snow blanket covering roof + eave snowdrifts & icicles
    c.snow_pillow(3, 60, 2, 5)
    c.snow_pillow(4, 22, 12, 4)
    c.snow_pillow(39, 59, 12, 4)
    for ix, ilen in ((24, 3), (28, 2), (35, 3), (38, 2)):
        for dy in range(ilen):
            c.px(ix, 17 + dy, wh[6] if dy == 0 else gl[6 - min(dy, 2)])
    c.snow_pillow(3, 10, 42, 2)
    c.snow_pillow(53, 60, 42, 2)

    c.outline_silhouette(dw[0], 1, 1, 62, 45)
    c.shadow_under(5, 59, 45, 46, R["ink"][0])

    # Warm amber lantern core drawn AFTER outlining!
    c.rect(31, 22, 32, 24, og[4])
    c.px(31, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-rnc-mil (2x2 = 32x32, Class B)
# Wooden milk pail, three-legged milking stool, and coiled braided leather lasso.
# ---------------------------------------------------------------------------
def make_rnc_mil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, st, wh, cr, rd = R["cha"], R["steel"], R["white"], R["cream"], R["red"]

    # Right-back: rustic 3-legged round spruce milking stool (cx=21, y=14..26)
    # Three splayed wooden legs (back leg darker for 3/4 depth)
    c.line(21, 17, 21, 24, wd[1])
    c.thick_line(18, 17, 16, 26, 0, wd[2])
    c.vline(17, 18, 26, cd[4])
    c.thick_line(24, 17, 26, 26, 0, wd[2])
    c.vline(25, 18, 26, cd[4])
    # Chunky 3/4 round wooden seat slab (cy=16, rx=5.5, ry=2.6)
    c.ellipse(21.0, 17.0, 5.5, 2.5, wd[2])
    c.ellipse(21.0, 15.8, 5.5, 2.5, fw[4])
    c.ellipse(20.5, 15.5, 4.2, 1.7, fw[5])

    # Coiled braided brown-and-crimson leather herding lasso draped by stool (x=17..27, y=19..27)
    c.ellipse_ring(22.0, 23.5, 4.5, 2.5, ch[4], 36)
    c.ellipse_ring(22.0, 23.0, 3.8, 2.0, ch[6], 32)
    for rx, ry in ((19, 22), (24, 22), (21, 25)):
        c.px(rx, ry, rd[4])

    # Left-front: coopered cedar milk pail brimming with fresh white reindeer milk (cx=10.5, y=9..26)
    for y in range(14, 27):
        taper = 1 if y >= 23 else 0
        x0, x1 = 6 + taper, 15 - taper
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            col = ch[6] if rel < 0.35 else (ch[5] if rel < 0.75 else wd[3])
            if x in (8, 12):
                col = ch[3]
            c.px(x, y, col)
    # Twin forged iron pail hoops
    for hy in (17, 24):
        t = 1 if hy >= 23 else 0
        c.hline(6 + t, 15 - t, hy, st[2])
        c.px(8 + t, hy, st[5])
    # 3/4 Elliptical pail opening filled with frothy creamy white milk
    c.ellipse(10.5, 13.5, 4.8, 2.3, wd[2])
    c.ellipse(10.5, 13.8, 4.0, 1.7, cr[5])
    c.ellipse(10.2, 13.6, 3.2, 1.3, wh[6])
    # Raised iron wire bail handle arch above milk pail (y=9..13)
    c.ellipse_ring(10.5, 12.0, 4.5, 3.2, st[4], 24)
    c.hline(9, 12, 9, cd[5])  # wooden carry grip sleeve

    c.outline_silhouette(dw[0], 3, 7, 29, 28)
    c.shadow_under(6, 27, 28, 29, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-rnc-hrn (2x3 = 32x48, Class A)
# Timber hitching post draped with red-tasseled reindeer harness and brass sleigh bells.
# ---------------------------------------------------------------------------
def make_rnc_hrn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, rd, yl, og, st = R["cha"], R["red"], R["yellow"], R["orange"], R["steel"]

    # Stone-collared snowy footing around base of post (x=9..22, y=38..43)
    c.ellipse(15.5, 41.0, 6.5, 2.5, R["stone"][2])
    c.ellipse(15.5, 40.0, 5.5, 2.0, R["stone"][4])

    # Tall carved Nordic cedar hitching post (x=13..18, y=6..41)
    c.rect(13, 6, 18, 41, wd[2])
    c.rect(14, 6, 17, 40, wd[3])
    c.vline(14, 6, 40, cd[5])
    # Horizontal hitching crossbar peg (x=7..24, y=13..16)
    c.rect(7, 13, 24, 16, wd[2])
    c.hline(7, 24, 13, cd[5])
    c.hline(7, 24, 14, wd[3])
    # Forged iron tie ring on left arm
    c.ellipse_ring(8.5, 18.0, 2.0, 2.2, st[4], 20)

    # Draped reindeer leather collar & festive crimson-trimmed harness (x=9..23, y=13..35)
    # Padded leather collar loop hanging over crossbar
    c.ellipse_ring(15.5, 21.5, 5.5, 7.5, ch[4], 48)
    c.ellipse_ring(15.5, 21.5, 4.5, 6.5, rd[3], 44)  # crimson Nordic felt trim
    c.ellipse_ring(15.2, 21.2, 5.2, 7.2, ch[6], 36)

    # Hanging leather reins & crimson wool tassels (y=26..36)
    for tx, ty_end in ((10, 34), (13, 36), (19, 35), (21, 33)):
        c.vline(tx, 24, ty_end - 2, ch[5])
        # Festive crimson wool tassel
        c.rect(tx - 1, ty_end - 2, tx + 1, ty_end, rd[3])
        c.px(tx, ty_end - 2, rd[5])

    # Gleaming round golden-brass sleigh bells studded along collar!
    bells = [(11, 18), (10, 23), (15, 28), (21, 23), (20, 18)]
    for bx, by in bells:
        c.rect(bx, by, bx + 1, by + 1, og[4])
        c.px(bx, by, yl[5])

    # Plump white snow caps on post finial, crossbar tips & base
    c.snow_pillow(12, 19, 4, 3)
    c.snow_pillow(7, 11, 12, 2)
    c.snow_pillow(20, 24, 12, 2)
    c.snow_pillow(9, 22, 41, 2)

    c.outline_silhouette(dw[0], 4, 2, 27, 44)
    c.shadow_under(8, 23, 44, 45, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-rnc-slt (2x2 = 32x32, Class B)
# Short snow-dusted wooden stand holding a large pale crystalline livestock salt lick.
# ---------------------------------------------------------------------------
def make_rnc_slt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    pk, cw, gl, wh = R["pink"], R["coolwhite"], R["glass"], R["white"]

    # Sturdy 3/4 notched timber tray stand (straight vertical legs x=5..26, y=16..27)
    for lx in (6, 23):
        c.rect(lx, 21, lx + 2, 27, wd[1])
        c.vline(lx + 1, 21, 26, cd[4])
    # 3/4 Tray rim & top bed (x=5..26, y=16..22)
    c.rect(5, 16, 26, 22, wd[2])
    c.rect(6, 16, 25, 20, fw[3])
    c.hline(5, 26, 21, wd[3])
    c.hline(5, 26, 16, cd[5])

    # Large crystalline Himalayan/glacier rock-salt lick block seated in tray (x=9..22, y=6..19)
    # 3/4 Top crystal face with smooth licked hollow (y=6..11)
    c.poly([(10, 6), (21, 6), (22, 11), (9, 11)], pk[4])
    c.poly([(11, 7), (20, 7), (20, 10), (11, 10)], pk[5])
    # Smooth pale-icy concave licked depression in top center
    c.ellipse(15.5, 8.5, 3.2, 1.4, cw[5])
    c.hline(13, 17, 8, wh[6])

    # Front faceted crystalline elevation (y=11..19)
    c.rect(9, 11, 22, 19, pk[3])
    c.poly([(9, 11), (15, 11), (14, 19), (9, 19)], pk[4])
    c.poly([(15, 11), (22, 11), (22, 19), (14, 19)], pk[2])
    # Frosty cyan-white mineral veins & crystal highlights
    c.line(10, 7, 10, 17, wh[6])
    c.line(11, 12, 16, 16, cw[5])
    c.line(17, 12, 20, 15, gl[6])
    c.hline(9, 21, 11, wh[6])

    # Snow dust on wooden tray corners & foot
    c.snow_pillow(5, 9, 15, 2)
    c.snow_pillow(22, 26, 26, 2)

    c.outline_silhouette(dw[0], 3, 4, 28, 28)
    c.shadow_under(5, 26, 28, 29, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-rnc-dog (2x2 = 32x32, Class B)
# Cozy snow-roofed husky kennel padded with straw and heavy fur entry flap.
# ---------------------------------------------------------------------------
def make_rnc_dog() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, yl, st_fur, cw, rd, cr = R["cha"], R["yellow"], R["stone"], R["coolwhite"], R["red"], R["cream"]

    # Cozy notched-spruce kennel cabin body (straight vertical walls x=5..24, y=13..26)
    c.rect(5, 13, 24, 26, wd[2])
    for ly in range(15, 26, 3):
        c.hline(6, 23, ly, fw[3])
        c.hline(6, 23, ly + 1, wd[3])
    # Log corner interlocking notches on left & right walls
    for ly in (15, 18, 21, 24):
        c.px(5, ly, cd[5])
        c.px(24, ly, cd[4])

    # Arched doorway opening (x=10..19, y=15..26)
    c.rect(10, 17, 19, 26, dw[0])
    c.ellipse(14.5, 17.5, 4.5, 2.5, dw[0])
    c.ellipse_ring(14.5, 17.5, 5.0, 2.8, cd[4], 24)  # wooden door trim arch

    # Warm golden straw bedding spilling out across kennel threshold (x=9..20, y=24..27)
    for sx in range(10, 20):
        c.px(sx, 25, ch[6] if sx % 2 == 0 else yl[4])
        c.px(sx, 26, ch[7] if sx % 3 == 0 else ch[5])

    # Rolled/tied-back heavy wolf-fur weather flap across upper doorway (x=10..18, y=15..20)
    c.poly([(10, 16), (19, 16), (15, 21), (10, 22)], st_fur[3])
    c.poly([(11, 16), (17, 16), (14, 20), (11, 20)], st_fur[5])
    c.hline(11, 17, 16, cw[5])
    c.px(13, 18, rd[4])  # red toggle tie

    # Pitched 3/4 Nordic Gable Roof (x=3..26, y=4..14) + heavy snow pillow cap!
    c.poly([(14, 4), (26, 13), (3, 13)], wd[2])
    c.poly([(14, 5), (25, 12), (4, 12)], cd[3])
    # Thick fluffy snow blanket draped over both roof slopes
    for dx in range(12):
        y_slope = 4 + (dx * 8) // 11
        c.snow_pillow(14 - dx, 15 + dx, max(2, y_slope - 1), 3)

    # Red ceramic dog bowl with meaty bone sitting outside right corner (x=23..28, y=23..27)
    c.rect(23, 25, 27, 27, rd[3])
    c.hline(23, 27, 25, rd[5])
    c.hline(24, 27, 24, cr[6])  # chewed marrow bone sticking out!
    c.px(27, 23, R["white"][6])

    c.outline_silhouette(dw[0], 1, 1, 29, 28)
    c.shadow_under(4, 28, 28, 29, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# Registry, strict verification & 4x QA sheet builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-rnc-fen", 4, 2, "Class B", make_rnc_fen),
    ("sn-w01-rnc-gat", 3, 2, "Class B", make_rnc_gat),
    ("sn-w01-rnc-hay", 3, 3, "Class B", make_rnc_hay),
    ("sn-w01-rnc-fed", 3, 3, "Class A", make_rnc_fed),
    ("sn-w01-rnc-wat", 3, 2, "Class B", make_rnc_wat),
    ("sn-w01-rnc-shd", 4, 3, "Class A", make_rnc_shd),
    ("sn-w01-rnc-mil", 2, 2, "Class B", make_rnc_mil),
    ("sn-w01-rnc-hrn", 2, 3, "Class A", make_rnc_hrn),
    ("sn-w01-rnc-slt", 2, 2, "Class B", make_rnc_slt),
    ("sn-w01-rnc-dog", 2, 2, "Class B", make_rnc_dog),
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
        "SN01 Snow North Village - Batch sn01_b08 Reindeer Ranch, Snow Fences & Winter Manger (4x QA | snow-north.json)",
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
