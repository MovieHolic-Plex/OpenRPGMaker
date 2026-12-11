#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b08.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b08
Title: 월광 천문탑 황동 망원경·달 위상 모형·성도·점성술 탁자 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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
# 1. gm-w03-ast-tel (4x4 = 64x64, Class A)
# Long gleaming brass Victorian telescope mounted on a carved ebony geared pier.
# ---------------------------------------------------------------------------
def make_ast_tel() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    wd = R["wood"]
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # 1) Carved Ebony & Cast-Iron Observatory Pier Base (cx=30, y=45..59)
    # 3/4 elliptical/octagonal lower floor plate (y=50..59)
    c.ellipse(30.0, 54.5, 14.5, 4.8, ku[2])
    c.ellipse(30.0, 52.8, 14.5, 4.5, dw[3])
    c.ellipse(30.0, 52.2, 12.5, 3.6, wd[3])
    # Brass bolted claw feet around pier base
    for fx, fy in ((16, 55), (23, 58), (37, 58), (44, 55)):
        c.rect(fx - 1, fy - 1, fx + 1, fy + 1, ch[5])
        c.px(fx, fy - 1, ch[7])

    # Fluted carved ebony pier column rising from base (x=25..35, y=31..53)
    c.ellipse(30.0, 49.0, 7.5, 2.6, ch[5])  # brass base collar
    c.rect(25, 32, 35, 49, dw[2])
    c.vline(26, 32, 49, wd[3])
    c.vline(29, 32, 49, wd[2])
    c.vline(32, 32, 49, dw[1])
    c.vline(34, 32, 49, dw[0])
    # Brass trim bands & handwheel on pier
    c.hline(24, 36, 39, ch[5])
    c.hline(25, 35, 40, ch[3])
    c.ellipse(30.0, 32.0, 6.2, 2.2, ch[6])  # 3/4 top cap of pier!

    # 2) Equatorial Geared Mount Head + Counterweight Rod (cx=30, cy=26)
    # Counterweight steel rod & heavy iron/brass disk extending down-right (x=31..42, y=26..37)
    c.line(31, 26, 41, 36, st[4])
    c.line(31, 27, 40, 36, ku[3])
    c.ellipse(39.0, 34.5, 3.2, 3.2, ku[4])
    c.ellipse(38.5, 34.0, 2.0, 2.0, st[5])

    # Large toothed brass setting-circle gear wheel behind mount yoke
    c.ellipse(30.0, 26.5, 6.2, 6.2, ch[4])
    c.ellipse_ring(30.0, 26.5, 6.2, 6.2, ch[6], 36)
    c.ellipse(30.0, 26.5, 3.5, 3.5, ku[3])
    c.px(30, 26, ch[7])

    # 3) Long Gleaming Brass Victorian Refractor Tube (angled bottom-left -> top-right!)
    # Axis from eyepiece (10, 37) through cradle (30, 23) to objective hood (53, 8)
    # Draw wide tapered brass cylinder using layered parallel lines for metallic sheen!
    # Main tube outer shadow & body
    c.thick_line(13, 35, 51, 9, 4.2, ch[3])
    c.thick_line(13, 34, 51, 8, 3.5, ch[5])
    # Upper-left specular gold reflection stripe along entire brass barrel
    c.thick_line(12, 33, 50, 7, 1.4, ch[7])
    c.line(14, 32, 49, 8, og[5])

    # Wide flared brass objective dew-shield hood at top-right (46,12 -> 54,7)
    c.thick_line(46, 12, 53, 7, 5.4, ch[4])
    c.thick_line(46, 11, 53, 6, 4.5, ch[6])
    c.line(45, 9, 51, 5, og[5])
    # 3/4 Tilted elliptical objective lens opening at front-top-right (cx=54, cy=8)
    c.ellipse(54.0, 8.0, 3.4, 5.2, ch[3])
    c.ellipse(54.2, 8.2, 2.4, 4.0, gl[3])
    c.ellipse(54.0, 7.5, 1.6, 2.6, gl[5])

    # Dark-iron & brass cradle clamps gripping the tube at center (around 27,25 and 33,21)
    for rx, ry in ((27, 25), (33, 21)):
        c.line(rx - 2, ry - 4, rx + 3, ry + 3, ku[3])
        c.line(rx - 1, ry - 4, rx + 4, ry + 3, st[4])

    # Stepped narrow brass drawtube & eyepiece at bottom-left (x=6..14, y=34..41)
    c.thick_line(8, 38, 13, 35, 2.2, ch[5])
    c.line(8, 37, 13, 34, ch[7])
    c.ellipse(7.0, 39.0, 2.0, 2.4, ku[3])  # black ebonite eyepiece cup
    c.px(7, 38, gl[5])
    # Brass focus knob wheel near eyepiece
    c.ellipse(13.0, 38.5, 1.8, 1.8, ch[6])
    c.px(13, 38, og[5])

    # Slender parallel brass finder-scope mounted above main barrel (20,25 -> 36,14)
    c.line(19, 25, 35, 14, ch[6])
    c.line(19, 26, 35, 15, ch[4])
    c.line(23, 23, 25, 26, ku[3])  # finder bracket 1
    c.line(31, 17, 33, 20, ku[3])  # finder bracket 2

    c.outline_silhouette(ku[0], 3, 1, 60, 61)
    # Re-pop crisp moonlight glint on objective lens AFTER outline!
    c.px(54, 6, cw[5])
    c.px(55, 7, gl[6])
    c.px(54, 8, gl[5])

    c.shadow_ellipse(31.0, 57.5, 16.0, 3.5, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-ast-lun (3x3 = 48x48, Class A)
# Ornate brass astronomical lunarium orbiting a crimson blood-moon and silver earth.
# ---------------------------------------------------------------------------
def make_ast_lun() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    bl = R["blue"]
    cw = R["coolwhite"]
    rd = R["red"]
    pk = R["pink"]
    ku = R["kuro"]

    # 1) Turned Mahogany & Geared Brass 3/4 Pedestal Base (cx=23.5, y=31..43)
    # Front base drum
    c.ellipse(23.5, 40.5, 13.5, 3.8, dw[1])
    c.rect(10, 36, 37, 40, dw[2])
    c.vline(12, 36, 40, wd[3])
    c.vline(16, 36, 41, wd[2])
    # 3/4 Top Geared Brass Horizon Plate (y=31..38 -> 8px deep!)
    c.ellipse(23.5, 35.0, 14.0, 4.5, ch[4])
    c.ellipse(23.5, 34.6, 12.2, 3.7, dw[2])
    c.ellipse_ring(23.5, 34.6, 10.5, 3.1, ch[6], 48)
    c.ellipse(23.5, 34.6, 5.5, 1.8, ch[5])
    # Hand crank sticking out at front-right of base
    c.line(36, 38, 41, 40, ch[6])
    c.px(41, 39, wd[4])

    # 2) Central Brass Clockwork Axle & Orbital Swing Arms
    c.rect(22, 22, 25, 34, ch[5])
    c.vline(22, 22, 34, ch[7])
    c.ellipse(23.5, 27.5, 5.0, 1.6, ch[6])  # horizontal spur gear on stem

    # Wide curved brass outer orbital arm reaching right-up to the Blood Moon (x=24..37)
    c.line(24, 27, 36, 22, ch[5])
    c.line(24, 28, 36, 23, ch[3])
    c.vline(36, 15, 22, ch[6])
    c.vline(37, 16, 22, ch[4])
    # Left orbital arm reaching left to silver-gold crescent counterweight / sun-lamp (x=10..22)
    c.line(22, 27, 11, 24, ch[6])
    c.vline(11, 19, 24, ch[6])

    # 3) Tilted Brass Meridian Ring & Silver-Blue Earth Globe in Center (cx=22.5, cy=17.5, r=5.5)
    c.ellipse_ring(22.5, 17.5, 7.2, 6.8, ch[5], 48)
    for y in range(12, 24):
        for x in range(17, 29):
            dx = (x - 22.5) / 5.2
            dy = (y - 17.5) / 5.2
            if dx * dx + dy * dy <= 1.0:
                ld = math.hypot(dx + 0.35, dy + 0.35)
                if ld < 0.45:
                    col = cw[5]
                elif (x + y) % 3 == 0:
                    col = cw[3]  # silver continent relief
                elif ld < 0.9:
                    col = bl[4]
                else:
                    col = bl[2]
                c.px(x, y, col)
    # Diagonal brass equatorial band across Earth
    c.line(17, 19, 28, 16, ch[6])

    # 4) Left Golden Sun / Counterweight Sphere (cx=11.0, cy=17.0, r=2.8)
    c.ellipse(11.0, 17.0, 2.8, 2.8, og[3])
    c.ellipse(10.5, 16.5, 1.6, 1.6, og[5])

    # 5) Glowing Crimson Blood-Moon Orb on Right Arm (cx=36.5, cy=12.0, r=4.4)
    c.ellipse(36.5, 12.0, 4.4, 4.4, rd[1])
    c.ellipse(36.2, 11.7, 3.4, 3.4, rd[3])
    c.ellipse(35.5, 11.0, 2.0, 2.0, rd[4])

    c.outline_silhouette(ku[0], 5, 5, 43, 45)
    # Re-pop glowing crimson blood-moon highlights AFTER outline!
    c.px(35, 10, pk[5])
    c.px(36, 10, rd[5])
    c.px(35, 11, rd[5])
    c.px(37, 12, rd[4])
    c.px(38, 13, rd[2])  # blood-moon crater shadow

    c.shadow_ellipse(24.5, 43.5, 15.0, 2.5, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-ast-tbl (3x3 = 48x48, Class B)
# Inlaid dark-wood octagonal astrology table etched with golden zodiac glyphs and candles.
# ---------------------------------------------------------------------------
def make_ast_tbl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    nv = R["navy"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    rd = R["red"]

    # Carved gothic pedestal & 4 curved legs under octagonal table (y=27..43)
    c.rect(20, 30, 27, 40, dw[2])
    c.vline(21, 30, 40, wd[2])
    # Four splayed gothic legs (back legs higher y=34..39, front legs lower y=36..43)
    c.poly([(9, 28), (12, 28), (11, 39), (8, 39)], dw[2])
    c.poly([(35, 28), (38, 28), (39, 39), (36, 39)], dw[1])
    c.poly([(14, 31), (17, 31), (15, 43), (12, 43)], wd[2])
    c.vline(14, 32, 42, wd[3])
    c.poly([(30, 31), (33, 31), (35, 43), (32, 43)], wd[1])
    # Cross stretcher & brass finial at center bottom
    c.hline(15, 32, 38, dw[3])
    c.rect(22, 36, 25, 41, ch[4])

    # Carved front apron of octagonal table (y=25..30)
    c.chamfer_rect(6, 23, 41, 29, 6, dw[2])
    c.hline(13, 34, 29, dw[1])
    # Golden star trim on front apron panels
    for sx in (16, 23, 30):
        c.px(sx, 27, ch[6])
        c.px(sx + 1, 27, ch[5])

    # True 3/4 Octagonal Tabletop (x=5..42, y=7..25 -> 19px deep octagonal plane!)
    c.chamfer_rect(5, 7, 42, 25, 7, wd[3])
    c.hline(12, 35, 7, wd[4])
    c.hline(12, 35, 25, fw[4])  # crisp front bevel edge!
    c.line(5, 18, 12, 25, fw[3])
    c.line(42, 18, 35, 25, wd[4])

    # Deep Midnight-Navy Slate Zodiac Inlay inside tabletop (chamfered y=9..23)
    c.chamfer_rect(8, 9, 39, 23, 5, nv[1])
    c.chamfer_rect(10, 10, 37, 22, 4, nv[0])

    # Etched Golden Zodiac Ring + 8-Pointed Star Compass on tabletop!
    c.ellipse_ring(23.5, 16.0, 11.0, 5.2, ch[5], 48)
    c.ellipse_ring(23.5, 16.0, 6.5, 3.0, ch[4], 36)
    c.hline(13, 34, 16, ch[5])
    c.vline(23, 11, 21, ch[5])
    c.line(16, 12, 31, 20, ch[4])
    c.line(16, 20, 31, 12, ch[4])
    # Golden zodiac glyph dots around outer ring + central ruby astrolabe
    for ang_deg in range(0, 360, 30):
        rad = math.radians(ang_deg)
        gx = int(round(23.5 + 8.8 * math.cos(rad)))
        gy = int(round(16.0 + 4.1 * math.sin(rad)))
        c.px(gx, gy, ch[7])
    c.rect(23, 15, 24, 17, rd[3])
    c.px(23, 15, rd[5])

    # Rolled star scroll & brass compass resting at front-left of tabletop
    c.hline(11, 17, 21, cr[4])
    c.hline(12, 18, 22, cr[5])
    c.px(14, 21, rd[3])  # red ribbon around scroll

    # Three ritual candles perched on corners of octagonal rim
    candles = [(10, 11), (37, 11), (35, 22)]
    for cx0, cy0 in candles:
        c.rect(cx0, cy0 - 3, cx0 + 1, cy0, cr[5])
        c.px(cx0, cy0, ch[5])  # brass candle saucer

    c.outline_silhouette(dw[0], 3, 4, 44, 45)
    # Draw glowing candle flames AFTER outline!
    for cx0, cy0 in candles:
        c.vline(cx0, cy0 - 6, cy0 - 4, og[4])
        c.px(cx0, cy0 - 5, og[5])
        c.px(cx0 + 1, cy0 - 4, og[3])

    c.shadow_ellipse(24.0, 43.5, 16.0, 3.0, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-ast-arm (2x3 = 32x48, Class A)
# Interlocking engraved brass celestial sphere perched atop a clawed dark-oak plinth.
# ---------------------------------------------------------------------------
def make_ast_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # 1) Clawed Dark-Oak 3/4 Plinth Pedestal (x=7..24, y=32..44)
    # 3/4 square top of plinth (y=32..36 -> 5px deep)
    c.rect(7, 32, 24, 36, wd[3])
    c.hline(7, 24, 32, wd[4])
    c.hline(7, 24, 36, R["floorwood"][3])
    # Front carved oak body (y=37..43)
    c.rect(8, 37, 23, 43, dw[2])
    c.frame(9, 38, 22, 42, wd[2])
    c.px(15, 40, ch[6])
    c.px(16, 40, ch[5])
    # Brass ball-and-claw corner feet (y=42..45)
    for fx in (6, 23):
        c.rect(fx, 42, fx + 2, 44, ch[5])
        c.px(fx, 44, ch[7])

    # Turned brass pedestal stem + semi-circular cradle (y=22..34)
    c.rect(14, 27, 17, 34, ch[5])
    c.vline(15, 27, 34, ch[7])
    c.hline(13, 18, 30, ch[6])

    # 2) Interlocking Engraved Brass Armillary Sphere (cx=15.5, cy=16.5, r=10.5)
    # Back meridian & colure rings (darker antique bronze cha[3..4])
    c.ellipse_ring(15.5, 16.5, 6.2, 10.2, ch[3], 64)
    c.ellipse_ring(15.5, 16.5, 10.2, 4.2, ch[4], 64)

    # Diagonal celestial polar axis rod piercing sphere from bottom-left (9,25) to top-right (22,7)
    c.line(9, 25, 22, 7, ch[6])
    c.px(22, 6, og[5])  # arrow finial at North celestial pole
    c.px(23, 6, ch[7])

    # Glowing silver-cyan celestial core orb suspended at center (cx=15.5, cy=16.5, r=2.8)
    c.ellipse(15.5, 16.5, 2.8, 2.8, gl[4])
    c.ellipse(15.0, 16.0, 1.6, 1.6, gl[6])

    # Wide diagonal engraved Brass Zodiac Ecliptic Band sweeping across front!
    for offset in (-1, 0, 1):
        col = ch[7] if offset == -1 else (ch[5] if offset == 0 else ch[4])
        c.line(6, 19 + offset, 25, 14 + offset, col)
    # Zodiac tick marks on ecliptic band
    for tx, ty in ((9, 18), (13, 17), (18, 16), (22, 15)):
        c.px(tx, ty, og[5])

    # Outer primary brass meridian ring + horizon ring in foreground
    c.ellipse_ring(15.5, 16.5, 10.5, 10.5, ch[5], 80)
    c.ellipse_ring(15.5, 16.5, 9.8, 9.8, ch[6], 80)
    # Top-left bright gold specular arc
    for sx, sy in ((8, 9), (9, 8), (10, 7), (12, 6), (14, 6), (7, 11)):
        c.px(sx, sy, og[5])

    c.outline_silhouette(dw[0], 3, 4, 28, 46)
    # Re-pop celestial center core glint AFTER outline
    c.px(15, 16, cw[5])

    c.shadow_ellipse(16.0, 45.0, 10.5, 2.0, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-ast-chr (3x3 = 48x48, Class A, hang=True)
# Framed deep-navy parchment astronomical wall chart inked with gold lunar eclipses.
# ---------------------------------------------------------------------------
def make_ast_chr() -> Canvas:
    c = Canvas(3, 3)  # 48x48, wall-mounted (hang=True, NO floor shadow)
    dw = R["darkwood"]
    wd = R["wood"]
    nv = R["navy"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    cw = R["coolwhite"]
    gl = R["glass"]

    # Ornate mahogany & brass-cornered observatory chart frame (x=4..43, y=4..43)
    # Slim 2px 3/4 top edge
    c.rect(4, 4, 43, 5, wd[4])
    c.hline(5, 42, 4, wd[5])
    # Moulded frame front
    c.rect(4, 6, 43, 43, dw[2])
    c.frame(5, 7, 42, 42, wd[2])
    c.frame(7, 9, 40, 40, ch[4])  # inner thin gold fillet border
    for cx0, cy0 in ((4, 6), (41, 6), (4, 41), (41, 41)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, ch[6])
        c.px(cx0, cy0, og[5])

    # Deep Midnight-Navy Parchment Background (x=8..39, y=10..39)
    c.rect(8, 10, 39, 39, nv[0])
    c.rect(9, 11, 38, 38, nv[1])
    c.rect(11, 17, 36, 36, nv[0])

    # Top Banner: 5-Stage Gold & Blood-Moon Lunar Eclipse Progression (y=12..15)
    # 1) Waxing gold crescent
    c.rect(12, 12, 13, 14, ch[6])
    # 2) Half gold/shadow moon
    c.rect(17, 12, 19, 14, ch[5])
    c.vline(19, 12, 14, nv[2])
    # 3) Center Total Blood-Moon Eclipse (glowing crimson ringed in gold!)
    c.ellipse(23.5, 13.0, 2.4, 2.4, ch[7])
    c.ellipse(23.5, 13.0, 1.6, 1.6, rd[3])
    c.px(23, 13, rd[5])
    # 4) Half waning moon
    c.rect(28, 12, 30, 14, ch[5])
    c.vline(28, 12, 14, nv[2])
    # 5) Waning crescent
    c.rect(34, 12, 35, 14, ch[6])

    # Twin Interlocking Golden Celestial Hemisphere Circles (cx=18, cy=26 & cx=29, cy=26, r=7.5)
    c.ellipse_ring(18.0, 26.5, 7.5, 7.5, ch[5], 48)
    c.ellipse_ring(29.5, 26.5, 7.5, 7.5, ch[5], 48)
    # Celestial equator & meridian grid lines
    c.hline(11, 36, 26, nv[3])
    c.vline(18, 19, 34, nv[3])
    c.vline(29, 19, 34, nv[3])
    c.line(12, 31, 35, 21, ch[4])  # golden ecliptic sine/diagonal

    # Constellation star clusters & connecting lines
    stars = [(15, 23), (17, 22), (20, 24), (27, 23), (31, 22), (33, 25), (16, 30), (30, 31)]
    c.line(15, 23, 17, 22, nv[4])
    c.line(17, 22, 20, 24, nv[4])
    c.line(27, 23, 31, 22, nv[4])
    c.line(31, 22, 33, 25, nv[4])
    for sx, sy in stars:
        c.px(sx, sy, cw[5])

    # Blazing golden-cyan comet streaking across lower-right -> center (x=24..36, y=31..37)
    c.line(25, 35, 35, 37, gl[4])
    c.line(25, 35, 33, 38, ch[5])
    c.rect(24, 34, 25, 35, og[5])
    c.px(24, 34, cw[5])

    c.outline_silhouette(dw[0], 2, 2, 45, 45)
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-ast-snd (2x3 = 32x48, Class A)
# Brass observatory mount cradling a pale-blue moonstone lens focusing moonlight.
# ---------------------------------------------------------------------------
def make_ast_snd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]

    # 1) Carved Dark-Wood & Brass Octagonal Observatory Base (cx=15.5, y=34..44)
    c.ellipse(15.5, 41.5, 9.5, 3.2, dw[1])
    c.rect(7, 37, 24, 41, dw[2])
    c.vline(9, 37, 41, wd[3])
    # 3/4 Top surface of pedestal (y=34..38 -> 5px deep)
    c.ellipse(15.5, 36.5, 9.5, 3.0, wd[3])
    c.ellipse(15.5, 36.2, 6.5, 2.0, ch[5])

    # Geared brass elevation column + focusing dish + side handwheel (y=24..36)
    c.rect(14, 25, 17, 36, ch[4])
    c.vline(14, 25, 36, ch[6])
    # Small brass focal collector dish at y=26..28 catching focused blue beam!
    c.ellipse(15.5, 27.5, 4.5, 1.8, ch[5])
    c.ellipse(15.5, 27.3, 2.8, 1.0, gl[5])
    # Side brass adjustment wheel at x=19..22, y=29..32
    c.vline(18, 30, 31, ch[5])
    c.rect(20, 29, 21, 32, ch[6])
    c.px(20, 29, og[5])

    # 2) U-Shaped Antique Brass Gimbal Fork (x=5..26, y=13..25)
    c.hline(7, 24, 24, ch[5])
    c.hline(8, 23, 25, ch[3])
    c.vline(6, 13, 24, ch[6])
    c.vline(7, 13, 24, ch[4])
    c.vline(24, 13, 24, ch[5])
    c.vline(25, 13, 24, ch[3])
    # Gimbal pivot trunnions
    c.rect(4, 13, 6, 15, ch[6])
    c.rect(25, 13, 27, 15, ch[5])

    # 3) Faceted Pale-Blue Moonstone Prism Lens in Brass Bezel (cx=15.5, cy=13.5, rx=7.5, ry=8.5)
    c.ellipse(15.5, 13.5, 7.6, 8.6, ch[5])
    c.ellipse_ring(15.5, 13.5, 7.6, 8.6, ch[7], 56)
    # Multi-faceted translucent-looking moonstone crystal interior
    c.ellipse(15.5, 13.5, 6.0, 7.0, bl[2])
    c.ellipse(15.2, 13.0, 5.0, 5.8, gl[3])
    c.ellipse(14.8, 12.5, 3.6, 4.2, gl[5])
    # Crisp diagonal crystal facet & specular refraction highlight
    c.line(12, 9, 18, 17, gl[6])
    c.line(12, 15, 18, 10, gl[4])

    c.outline_silhouette(dw[0], 2, 3, 29, 46)
    # Re-pop dazzling moonlight refraction core & focused beam spot AFTER outline!
    c.rect(13, 10, 15, 12, gl[6])
    c.px(13, 10, wh[6])
    c.px(14, 11, wh[6])
    c.px(17, 15, cw[5])
    # Focused vertical moonlight ray hitting focal collector dish
    c.vline(15, 22, 27, gl[5])
    c.px(15, 27, wh[6])
    c.px(16, 27, gl[6])

    c.shadow_ellipse(16.0, 44.5, 10.5, 2.0, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-ast-clk (2x3 = 32x48, Class A, hang=True)
# Circular ornate brass-and-navy zodiac observatory wall dial.
# ---------------------------------------------------------------------------
def make_ast_clk() -> Canvas:
    c = Canvas(2, 3)  # 32x48, wall-mounted (hang=True, NO floor shadow)
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    rd = R["red"]
    cw = R["coolwhite"]

    # Sculpted gothic mahogany wall plaque backing (pointed spire top + bottom tail)
    c.poly([(15, 3), (22, 10), (22, 36), (15, 44), (9, 36), (9, 10)], dw[2])
    c.poly([(15, 4), (21, 10), (21, 35), (15, 42), (10, 35), (10, 10)], wd[2])
    # Golden crescent finial at top spire & brass sun medallion at bottom tail
    c.px(15, 3, og[5])
    c.hline(14, 16, 6, ch[6])
    c.ellipse(15.5, 39.0, 2.2, 2.2, ch[6])
    c.px(15, 39, og[5])

    # Circular Ornate Brass-and-Navy Zodiac Dial (cx=15.5, cy=22.5, r=11.5)
    # 2px 3/4 upper brass rim depth
    c.ellipse(15.5, 21.5, 11.5, 11.2, ch[6])
    c.ellipse(15.5, 22.5, 11.5, 11.2, ch[4])
    c.ellipse_ring(15.5, 22.5, 11.2, 11.0, ch[6], 64)
    # Outer Midnight-Navy Zodiac Ring
    c.ellipse(15.5, 22.5, 9.6, 9.4, nv[1])
    c.ellipse_ring(15.5, 22.5, 6.4, 6.2, ch[5], 48)
    # Inner deep night-sky sub-dial
    c.ellipse(15.5, 22.5, 5.6, 5.4, nv[0])

    # 12 Golden Zodiac numeral/glyph markers around navy ring
    for hr in range(12):
        ang = math.radians(hr * 30 - 90)
        mx = int(round(15.5 + 8.0 * math.cos(ang)))
        my = int(round(22.5 + 7.8 * math.sin(ang)))
        c.px(mx, my, og[5] if hr % 3 == 0 else ch[6])

    # Lunar Phase Window inside upper sub-dial (half silver moon / half crimson eclipse)
    c.rect(14, 19, 15, 20, cw[5])
    c.rect(16, 19, 17, 20, rd[3])

    # Filigree Golden Astronomical Hands (pointing 10:10)
    c.line(15, 23, 11, 19, ch[7])
    c.line(16, 23, 21, 18, og[5])
    c.px(15, 22, og[5])
    c.px(16, 23, ch[7])

    c.outline_silhouette(dw[0], 2, 1, 29, 46)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-ast-shf (3x3 = 48x48, Class A)
# Dark mahogany observatory cabinet stocked with star-chart tubes and brass sextants.
# ---------------------------------------------------------------------------
def make_ast_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    cr = R["cream"]
    rd = R["red"]
    gl = R["glass"]

    # 1) True 3/4 Top Mahogany Cornice Plane (x=5..42, y=5..10 -> 6px deep parallel top!)
    c.rect(5, 5, 42, 10, wd[3])
    c.hline(5, 42, 5, wd[4])
    c.hline(5, 42, 10, fw[3])
    # Small brass celestial globe & folded chart sitting atop cabinet cornice (y=2..7)
    c.ellipse(13.0, 4.5, 2.4, 2.4, nv[3])
    c.px(12, 4, gl[5])
    c.hline(11, 15, 7, ch[6])
    c.rect(28, 6, 36, 8, cr[4])
    c.hline(28, 36, 6, cr[5])

    # 2) Upper Open Observatory Cubby & Instrument Shelves (x=6..41, y=11..29)
    c.rect(6, 11, 41, 29, dw[2])
    c.vline(6, 11, 29, wd[3])
    c.vline(41, 11, 29, dw[1])
    # Left Bay (x=8..23): Pigeonhole grid packed with rolled star-chart scroll ends!
    c.rect(8, 12, 23, 28, dw[0])
    c.hline(8, 23, 20, wd[2])
    for vx in (13, 18):
        c.vline(vx, 12, 28, wd[2])
    # Rolled scroll ends & leather/navy chart tubes facing viewer in 6 cubbies
    scroll_cols = [
        (10, 15, cr[5], rd[3]), (15, 15, nv[4], ch[6]), (20, 16, cr[4], ch[5]),
        (10, 24, ch[6], nv[2]), (15, 24, cr[5], rd[4]), (20, 23, gl[5], cr[5]),
    ]
    for sx, sy, c_main, c_core in scroll_cols:
        c.rect(sx - 1, sy - 1, sx + 1, sy + 1, c_main)
        c.px(sx, sy, c_core)

    # Center vertical divider post
    c.rect(24, 12, 25, 28, wd[3])

    # Right Bay (x=26..39): Two shelves holding brass sextant, lenses & astrolabe!
    c.rect(26, 12, 39, 28, dw[0])
    c.hline(26, 39, 20, wd[3])
    # Top right shelf: Antique Brass Sextant triangle + optical glass lens
    c.poly([(28, 18), (33, 18), (31, 13)], ch[5])
    c.hline(28, 33, 18, ch[7])
    c.px(31, 13, og[5])
    c.ellipse(36.5, 16.5, 2.0, 2.0, gl[5])
    c.px(36, 16, R["white"][6])
    # Second right shelf: Brass spyglass + glowing starlight ink bottle + tome
    c.hline(27, 33, 26, ch[6])
    c.px(27, 26, gl[6])
    c.rect(35, 24, 38, 27, nv[3])
    c.px(36, 25, gl[6])
    c.px(36, 23, ch[6])

    # 3) Lower Closed Double-Door Cabinet (3/4 waist ledge y=29..31 + doors y=32..43 + feet y=43..45)
    c.rect(5, 29, 42, 31, wd[3])
    c.hline(5, 42, 31, fw[3])
    c.rect(6, 32, 41, 43, wd[1])
    c.hline(6, 41, 32, dw[1])
    # Left & Right panelled doors inlaid with golden crescent & star emblems
    c.frame(8, 33, 22, 41, dw[2])
    c.rect(9, 34, 21, 40, nv[0])
    # Golden crescent emblem on left door
    c.px(15, 36, ch[7])
    c.px(14, 37, ch[7])
    c.px(15, 38, ch[7])
    c.vline(23, 32, 42, dw[0])  # door split
    c.frame(25, 33, 39, 41, dw[2])
    c.rect(26, 34, 38, 40, nv[0])
    # Golden 4-point star emblem on right door
    c.vline(32, 36, 38, ch[7])
    c.hline(31, 33, 37, ch[7])
    c.px(32, 37, og[5])
    # Brass door knobs
    c.px(21, 37, ch[6])
    c.px(26, 37, ch[6])

    # Bracket feet
    c.rect(6, 43, 10, 45, dw[2])
    c.rect(37, 43, 41, 45, dw[2])

    c.outline_silhouette(dw[0], 3, 1, 44, 46)
    c.shadow_under(6, 43, 46, 47, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-ast-lmp (1x3 = 16x48, Class A)
# Slender gilded moon-crescent floor lamp casting soft pale-blue light.
# ---------------------------------------------------------------------------
def make_ast_lmp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    gl = R["glass"]
    wh = R["white"]
    dw = R["darkwood"]

    # 3/4 Tiered Brass & Midnight-Marble Pedestal Foot (cx=7.5, y=39..45)
    c.ellipse(7.5, 43.0, 5.2, 2.0, ch[4])
    c.ellipse(7.5, 42.0, 4.4, 1.6, nv[1])
    c.ellipse(7.5, 41.0, 3.0, 1.2, ch[6])

    # Slender fluted gilded-brass stem (x=7..8, y=16..41)
    c.vline(7, 16, 41, ch[6])
    c.vline(8, 16, 41, ch[4])
    for ky in (23, 32):
        c.hline(6, 9, ky, ch[6])
        c.px(7, ky, og[5])

    # Sculpted Gilded Crescent Moon Finial Head (x=3..12, y=3..16)
    # Outer crescent curve minus inner cutout
    for y in range(3, 17):
        for x in range(3, 13):
            dx1 = (x - 7.5) / 4.8
            dy1 = (y - 9.5) / 6.2
            dx2 = (x - 9.8) / 3.8
            dy2 = (y - 9.5) / 4.8
            if dx1 * dx1 + dy1 * dy1 <= 1.0 and dx2 * dx2 + dy2 * dy2 > 0.85:
                col = ch[7] if x <= 6 else ch[5]
                c.px(x, y, col)
    c.px(6, 5, og[5])
    c.px(5, 8, og[5])

    # Suspended Pale-Blue Moonlight Crystal Orb inside Crescent (cx=9.5, cy=9.5, r=2.8)
    c.vline(9, 5, 7, ch[5])  # tiny suspension chain from upper horn of crescent
    c.ellipse(9.5, 9.8, 2.8, 2.8, gl[4])

    c.outline_silhouette(dw[0], 1, 1, 14, 46)
    # Re-pop soft pale-blue glowing moonstone lamp core AFTER outline!
    c.ellipse(9.5, 9.8, 2.2, 2.2, gl[5])
    c.rect(9, 9, 10, 10, gl[6])
    c.px(9, 9, wh[6])

    c.shadow_ellipse(8.0, 45.0, 5.5, 1.5, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-ast-rug (4x3 = 64x48, Class B, decal=True)
# Flat deep-navy circular velvet observatory rug embroidered with golden zodiac ring.
# ---------------------------------------------------------------------------
def make_ast_rug() -> Canvas:
    c = Canvas(4, 3)  # 64x48, flat floor rug decal (decal=True, NO vertical box, NO cast shadow!)
    nv = R["navy"]
    bl = R["blue"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    cw = R["coolwhite"]

    cx, cy = 31.5, 23.5
    rx_out, ry_out = 28.0, 19.5

    # Fine golden silk fringe tassels around left/right/top/bottom perimeter
    for ang_deg in range(0, 360, 6):
        rad = math.radians(ang_deg)
        fx = int(round(cx + (rx_out + 1.4) * math.cos(rad)))
        fy = int(round(cy + (ry_out + 1.0) * math.sin(rad)))
        c.px(fx, fy, ch[5] if (ang_deg // 6) % 2 == 0 else ch[3])

    # Flat Deep-Navy Velvet Carpet Body in 3/4 elliptical perspective
    for y in range(2, 46):
        for x in range(2, 62):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                r = math.sqrt(r2)
                if r > 0.94:
                    col = nv[0]  # neat dark woven bound edge
                elif 0.87 < r <= 0.92:
                    col = ch[5] if (x + y) % 2 == 0 else ch[4]  # outer golden border band
                elif 0.62 < r <= 0.82:
                    col = nv[0]  # deep midnight zodiac track band
                elif 0.58 < r <= 0.62 or 0.82 < r <= 0.85:
                    col = ch[5]  # twin golden zodiac rings
                else:
                    # Inner plush midnight-navy velvet field with subtle soft nap
                    col = nv[2] if ((x // 2 + y) % 5 == 0 and r < 0.52) else nv[1]
                c.px(x, y, col)

    # 12 Embroidered Golden Zodiac Constellation Glyphs inside the Zodiac Track (r ~ 0.72)
    for idx in range(12):
        rad = math.radians(idx * 30)
        gx = int(round(cx + rx_out * 0.72 * math.cos(rad)))
        gy = int(round(cy + ry_out * 0.72 * math.sin(rad)))
        c.px(gx, gy, ch[7])
        c.px(gx + (1 if idx % 2 == 0 else -1), gy, ch[6])
        if idx % 3 == 0:
            c.px(gx, gy - 1, og[5])

    # Central Embroidered Golden 8-Pointed Celestial Compass Rose + Crescent & Blood-Moon Motif
    # Diagonal secondary rays
    c.line(23, 18, 40, 29, ch[4])
    c.line(23, 29, 40, 18, ch[4])
    # Cardinal golden star rays
    c.hline(18, 45, 23, ch[6])
    c.hline(20, 43, 24, ch[5])
    c.vline(31, 14, 33, ch[6])
    c.vline(32, 15, 32, ch[5])

    # Center medallion disc
    c.ellipse(cx, cy, 6.5, 4.6, nv[0])
    c.ellipse_ring(cx, cy, 6.5, 4.6, ch[6], 36)
    # Silver-gold crescent moon embracing glowing crimson eclipse star at very center
    c.ellipse(30.5, 23.5, 3.5, 2.5, ch[7])
    c.ellipse(32.0, 23.5, 2.6, 1.9, nv[0])
    c.rect(32, 23, 33, 24, rd[3])
    c.px(32, 23, cw[5])
    c.px(25, 21, bl[4])
    c.px(38, 26, bl[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-ast-tel", 4, 4, "Class A", make_ast_tel),
    ("gm-w03-ast-lun", 3, 3, "Class A", make_ast_lun),
    ("gm-w03-ast-tbl", 3, 3, "Class B", make_ast_tbl),
    ("gm-w03-ast-arm", 2, 3, "Class A", make_ast_arm),
    ("gm-w03-ast-chr", 3, 3, "Class A (hang)", make_ast_chr),
    ("gm-w03-ast-snd", 2, 3, "Class A", make_ast_snd),
    ("gm-w03-ast-clk", 2, 3, "Class A (hang)", make_ast_clk),
    ("gm-w03-ast-shf", 3, 3, "Class A", make_ast_shf),
    ("gm-w03-ast-lmp", 1, 3, "Class A", make_ast_lmp),
    ("gm-w03-ast-rug", 4, 3, "Class B (decal)", make_ast_rug),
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
    cell_w, cell_h = 328, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b08 Moonlight Observatory & Astrology Tower (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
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

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(230, 236, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 174, 198, 255))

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

    verify_against_catalog("gm03_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
