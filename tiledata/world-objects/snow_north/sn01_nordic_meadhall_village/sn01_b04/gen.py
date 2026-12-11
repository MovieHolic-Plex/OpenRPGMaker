#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b04.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b04
Title: 모피 무두질·양모 방적·털신·겨울 의복 공방 (10)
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
# 1. sn-w01-fur-frm (3x3 = 48x48, Class A)
# Snow-dusted cedar frame stretching a silver-grey wolf hide taut with leather cord.
# ---------------------------------------------------------------------------
def make_fur_frm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    ib = R["ibushi"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    sw = R["straw"]

    # Grounded 3/4 timber skid feet & diagonal braces (y=37..44)
    for sx0 in (5, 36):
        c.chamfer_rect(sx0, 39, sx0 + 6, 44, 1, dw[1])
        c.chamfer_rect(sx0 + 1, 39, sx0 + 5, 41, 1, fw[3])
        c.hline(sx0 + 1, sx0 + 5, 39, fw[5])
    c.line(10, 36, 14, 41, wd[2])
    c.line(37, 36, 33, 41, wd[2])

    # Stretched taut silver-grey wolf hide suspended inside frame (x=13..34, y=10..35)
    # Rawhide lacing cords tying hide edges to all four cedar poles!
    lacing = [
        (13, 12, 9, 8), (15, 18, 9, 17), (15, 25, 9, 25), (13, 33, 9, 36),
        (34, 12, 38, 8), (32, 18, 38, 17), (32, 25, 38, 25), (34, 33, 38, 36),
        (20, 12, 19, 7), (27, 12, 28, 7), (20, 34, 19, 37), (27, 34, 28, 37),
    ]
    for x0, y0, x1, y1 in lacing:
        c.line(x0, y0, x1, y1, sw[4])

    # Wolf pelt silhouette: torso + four splayed legs + head/ears at top + bushy tail at bottom
    c.poly([(17, 14), (30, 14), (29, 23), (31, 32), (16, 32), (18, 23)], ib[4])
    # Splayed limbs
    c.poly([(18, 15), (13, 11), (12, 13), (17, 18)], ib[4])  # NW leg
    c.poly([(29, 15), (34, 11), (35, 13), (30, 18)], ib[3])  # NE leg
    c.poly([(17, 30), (13, 34), (14, 35), (19, 32)], ib[3])  # SW leg
    c.poly([(30, 30), (34, 34), (33, 35), (28, 32)], ib[3])  # SE leg
    # Wolf head & pointed ears at top center (x=20..27, y=9..15)
    c.ellipse(23.5, 12.5, 3.2, 2.5, ib[5])
    c.px(21, 9, ib[6])
    c.px(26, 9, ib[5])
    c.px(23, 10, kr[2])
    # Bushy silver-white wolf tail hanging at bottom center (x=22..25, y=32..36)
    c.ellipse(23.5, 34.5, 1.8, 2.5, ib[5])
    c.px(23, 36, wh[6])
    # Rich silver-frost fur coat shading & dark dorsal ridge
    c.ellipse(23.5, 23.0, 4.8, 7.5, ib[6])
    c.ellipse(23.5, 16.5, 4.2, 2.2, wh[5])  # frosty shoulder ruff
    c.vline(23, 14, 31, kr[3])               # dark wolf spine stripe
    c.vline(24, 15, 30, ib[3])

    # Lashed cedar pole frame (uprights x=7..9 & x=38..40, crossbars y=5..7 & y=36..38)
    for px0, lit in ((7, True), (38, False)):
        c.rect(px0, 4, px0 + 2, 41, wd[3] if lit else dw[2])
        c.vline(px0, 4, 40, fw[4] if lit else wd[2])
    for py0 in (5, 36):
        c.rect(5, py0, 42, py0 + 2, wd[2])
        c.hline(5, 42, py0, fw[4])
    # Rawhide X-lashings at all four frame intersections
    for lx, ly in ((7, 5), (38, 5), (7, 36), (38, 36)):
        c.rect(lx, ly, lx + 2, ly + 2, ch[5])
        c.px(lx, ly, ch[7])
        c.px(lx + 2, ly + 2, ch[3])

    # Crisp fresh white snow dusting settled along top cedar crossbar & pole caps!
    c.hline(6, 41, 4, wh[6])
    for sx in range(8, 40, 5):
        c.hline(sx, sx + 2, 5, cw[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 42, 45, 45, ink[1])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-fur-lom (3x3 = 48x48, Class A)
# Upright Nordic warp-weighted loom weaving crimson-and-cream winter geometric wool.
# ---------------------------------------------------------------------------
def make_fur_lom() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    cr = R["cream"]
    wh = R["white"]
    st = R["stone"]

    # Grounded timber skid feet (x=6..12 and x=35..41, y=39..44)
    for fx0 in (6, 35):
        c.chamfer_rect(fx0, 39, fx0 + 6, 44, 1, dw[1])
        c.chamfer_rect(fx0 + 1, 39, fx0 + 5, 41, 1, fw[3])
        c.hline(fx0 + 1, fx0 + 5, 39, fw[5])

    # Vertical taut cream warp threads below woven cloth (x=13..34, y=24..38)
    for wx in range(13, 35, 2):
        c.vline(wx, 24, 38, cr[4])
        c.vline(wx + 1, 24, 38, dw[1])  # dark background/secondary warp depth
    # Row of doughnut-shaped grey soapstone loom weights hanging at bottom of warps (y=36..40)
    for wx in range(13, 35, 3):
        c.rect(wx, 37, wx + 1, 40, st[2])
        c.px(wx, 37, st[5])
        c.px(wx, 39, st[0])

    # Upper woven crimson-and-cream winter geometric wool textile (x=12..35, y=8..25)
    c.rect(12, 8, 35, 25, mp[2])
    c.rect(13, 8, 34, 24, rd[3])
    # Top & mid deep Nordic indigo stripe + cream/gold chevron & snowflake bands
    c.hline(12, 35, 10, nv[2])
    c.hline(12, 35, 11, ch[6])
    for gx in range(13, 34, 4):
        c.px(gx, 14, wh[6])
        c.px(gx + 1, 13, cr[5])
        c.px(gx + 2, 14, wh[6])
        c.px(gx + 1, 15, cr[5])
    c.hline(12, 35, 18, nv[2])
    for gx in range(13, 35, 2):
        c.px(gx, 20, cr[6])
        c.px(gx + 1, 21, ch[6])
    c.hline(12, 35, 23, rd[4])

    # Horizontal wooden heddle rod & weaving shuttle/beater stick across loom (y=24..29)
    c.hline(9, 38, 25, fw[4])
    c.hline(9, 38, 26, dw[2])
    c.hline(9, 38, 30, wd[3])
    # Wooden shuttle wound with crimson yarn resting on heddle bar
    c.rect(19, 23, 26, 25, ch[5])
    c.hline(21, 24, 24, rd[4])

    # Heavy cedar upright side beams & top cylindrical cloth-roller beam
    for px0, lit in ((8, True), (36, False)):
        c.rect(px0, 4, px0 + 3, 42, wd[3] if lit else dw[2])
        c.vline(px0, 4, 41, fw[4] if lit else wd[2])
        # Forked heddle bracket pegs sticking forward
        c.rect(px0 - 1 if lit else px0 + 3, 25, px0 if lit else px0 + 4, 26, ch[5])

    # Thick top roller beam with rolled red wool & right winding peg (x=6..43, y=5..8)
    c.rect(6, 5, 41, 8, wd[3])
    c.hline(6, 41, 5, fw[5])
    c.rect(12, 5, 35, 8, rd[2])
    c.hline(12, 35, 5, rd[4])
    c.line(41, 6, 43, 4, ch[6])  # winding handle peg
    c.line(41, 7, 43, 9, ch[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 41, 45, 45, ink[1])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-fur-spn (2x2 = 32x32, Class B)
# Carved wooden spinning wheel with fluffy cream wool roving and wound yarn spindle.
# ---------------------------------------------------------------------------
def make_fur_spn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]

    # Three-legged slanted Saxony spinning-wheel bench & foot treadle (y=17..29)
    for lx0, ly0, lx1, ly1 in ((8, 20, 6, 28), (15, 20, 14, 29), (22, 19, 24, 28)):
        c.line(lx0, ly0, lx1, ly1, dw[2])
        c.line(lx0 - 1, ly0, lx1 - 1, ly1, fw[3])
    # Foot treadle bar connecting bottom legs
    c.line(9, 27, 21, 26, ch[5])
    c.vline(19, 19, 26, wd[2])  # pitman drive rod

    # Slanted 3/4 carved timber bench table (x=6..24, y=16..20)
    c.poly([(6, 18), (23, 16), (24, 19), (7, 21)], fw[3])
    c.line(6, 18, 23, 16, cd[5])

    # Spoked carved wooden drive wheel on right (cx=20.5, cy=11.5, r=6.5)
    # Spokes first
    for sx, sy in ((20, 5), (20, 18), (14, 11), (27, 11), (16, 7), (25, 16), (16, 16), (25, 7)):
        c.line(20, 11, sx, sy, wd[3])
    # Outer wooden wheel rim (3/4 double-pixel rim)
    for i in range(64):
        ang = 2.0 * math.pi * i / 64.0
        rx = int(round(20.5 + 6.3 * math.cos(ang)))
        ry = int(round(11.5 + 6.3 * math.sin(ang)))
        col = fw[5] if (math.cos(ang) + math.sin(ang)) < 0 else dw[2]
        c.px(rx, ry, col)
        rx2 = int(round(20.5 + 5.4 * math.cos(ang)))
        ry2 = int(round(11.5 + 5.4 * math.sin(ang)))
        c.px(rx2, ry2, fw[3])
    # Wheel axle supports & brass center hub
    c.line(18, 17, 20, 12, dw[2])
    c.rect(19, 10, 21, 12, ch[6])
    c.px(20, 11, ch[7])

    # Taut cream drive cord connecting wheel to flyer bobbin (x=11..20)
    c.line(11, 13, 20, 6, cr[5])
    c.line(11, 15, 20, 17, cr[4])

    # Left flyer maiden posts & crimson-wound yarn spindle (x=8..13, y=12..18)
    c.vline(9, 12, 18, fw[4])
    c.vline(13, 12, 18, wd[3])
    c.rect(10, 13, 12, 15, rd[3])  # spun crimson wool yarn on bobbin!
    c.hline(10, 12, 13, rd[5])

    # Tall distaff rod & fluffy cloud of carded cream wool roving on top-left (x=4..9, y=4..18)
    c.vline(6, 10, 18, ch[5])
    c.ellipse(6.5, 7.5, 3.2, 3.5, cr[4])
    c.ellipse(6.2, 7.0, 2.4, 2.6, wh[6])
    c.px(8, 9, cr[5])
    c.line(7, 10, 10, 13, cr[6])  # unspun wool strand feeding into spindle!

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 25, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-fur-dye (3x2 = 48x32, Class B)
# Twin steaming copper-and-iron dye vats tinted deep Nordic blue and berry red.
# ---------------------------------------------------------------------------
def make_fur_dye() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    ak = R["aka"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Shared low granite furnace hearth curb beneath twin vats (x=4..43, y=21..28)
    c.chamfer_rect(4, 21, 43, 28, 2, st[1])
    c.chamfer_rect(5, 21, 42, 24, 2, st[3])
    c.hline(6, 41, 21, st[5])
    # Twin glowing fireboxes under left & right dye vats
    for fx in (12, 31):
        c.rect(fx, 25, fx + 4, 27, kr[0])
        c.hline(fx + 1, fx + 3, 26, rd[4])
        c.px(fx + 2, 26, og[5])

    # --- Left Vat: Wrought-iron cauldron filled with deep Nordic indigo/woad blue dye ---
    c.ellipse(14.5, 18.0, 8.2, 6.2, kr[1])
    c.ellipse(13.8, 17.5, 6.8, 5.0, kr[2])
    c.ellipse(11.5, 16.5, 2.2, 1.8, sl[4])  # iron metallic highlight
    c.hline(7, 22, 17, sl[3])                # iron belly band
    # 3/4 Top iron rim & steaming Nordic blue dye bath
    c.ellipse(14.5, 12.5, 7.8, 3.0, sl[4])
    c.ellipse(14.5, 12.7, 6.6, 2.2, nv[2])
    c.ellipse(14.2, 12.7, 5.0, 1.5, bl[3])
    c.hline(12, 17, 12, bl[5])  # bright indigo ripple
    # Wooden dye-stirring paddle emerging from blue vat
    c.line(17, 12, 21, 5, ch[5])
    c.line(16, 12, 20, 5, ch[7])
    # Wet blue-dyed wool skein draped over front-left iron rim!
    c.rect(8, 13, 10, 19, bl[3])
    c.vline(8, 13, 18, bl[5])
    c.px(9, 20, bl[4])

    # --- Right Vat: Hammered copper-and-iron cauldron filled with lingonberry crimson dye ---
    c.ellipse(33.5, 18.0, 8.2, 6.2, ak[2])
    c.ellipse(32.8, 17.5, 6.8, 5.0, ak[4])
    c.ellipse(30.5, 16.5, 2.4, 2.0, ak[6])  # warm copper metallic sheen
    c.hline(26, 41, 18, kr[2])               # riveted iron reinforcement band
    for rx in (28, 33, 38):
        c.px(rx, 18, sl[5])
    # 3/4 Top copper rim & steaming berry-red dye bath
    c.ellipse(33.5, 12.5, 7.8, 3.0, ak[5])
    c.ellipse(33.5, 12.7, 6.6, 2.2, mp[2])
    c.ellipse(33.2, 12.7, 5.0, 1.5, rd[3])
    c.hline(31, 36, 12, rd[5])
    # Wet crimson wool skein draped over front-right copper rim!
    c.rect(36, 13, 38, 19, rd[3])
    c.vline(36, 13, 18, rd[5])
    c.px(37, 20, mp[3])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 42, 29, 29, ink[1])

    # Pale steam wisps rising cleanly above both hot dye vats (drawn AFTER outlining!)
    for sx, sy, col in (
        (12, 7, cw[5]), (14, 5, wh[6]), (11, 5, cw[4]),
        (32, 7, cw[5]), (34, 5, wh[6]), (36, 6, cw[4]),
    ):
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-fur-rck (3x3 = 48x48, Class A)
# Stout timber rack hung with thick fur-trimmed winter parkas and hooded wool cloaks.
# ---------------------------------------------------------------------------
def make_fur_rck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    sl_soil = R["soil"]
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    bl = R["blue"]
    ib = R["ibushi"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    sl = R["steel"]

    # Grounded sled feet & lower slatted timber deck (x=5..42, y=38..44)
    for fx0 in (5, 36):
        c.chamfer_rect(fx0, 39, fx0 + 6, 44, 1, dw[1])
        c.chamfer_rect(fx0 + 1, 39, fx0 + 5, 41, 1, fw[3])
        c.hline(fx0 + 1, fx0 + 5, 39, fw[5])
    c.rect(9, 39, 38, 41, dw[2])
    c.hline(9, 38, 39, fw[3])

    # Upright cedar side posts & carved dragon-scroll top rail (x=5..42, y=5..42)
    for px0, lit in ((7, True), (38, False)):
        c.rect(px0, 6, px0 + 2, 42, wd[3] if lit else dw[2])
        c.vline(px0, 6, 41, fw[4] if lit else wd[2])
    c.chamfer_rect(4, 5, 43, 8, 1, fw[3])
    c.hline(5, 42, 5, fw[5])
    c.hline(4, 43, 8, dw[2])
    for hx in (14, 24, 33):
        c.vline(hx, 8, 10, sl[5])  # iron coat hooks

    # 1) Left garment: Reindeer-hide winter parka with snow-white arctic fox fur hood & hem (x=10..18, y=10..36)
    c.poly([(11, 12), (17, 12), (18, 35), (10, 35)], sl_soil[3])
    c.vline(11, 14, 34, ch[5])
    c.vline(14, 15, 34, dw[2])  # center stitched seam
    # Fluffy white fox-fur hood ruff & bottom fur hem
    c.chamfer_rect(11, 10, 17, 14, 1, wh[5])
    c.hline(12, 16, 10, wh[6])
    c.rect(10, 33, 18, 36, cw[4])
    c.hline(10, 17, 34, wh[6])

    # 2) Center garment: Royal crimson hooded wool cloak with silver-wolf fur mantle & gold brooch (x=19..28, y=10..37)
    c.poly([(20, 12), (27, 12), (28, 36), (19, 36)], mp[2])
    c.poly([(20, 13), (25, 13), (26, 35), (20, 35)], rd[3])
    c.vline(21, 15, 35, rd[4])
    # Hood & silver-grey wolf fur shoulder capelet
    c.chamfer_rect(21, 9, 26, 13, 1, rd[2])
    c.chamfer_rect(19, 12, 28, 17, 1, ib[4])
    c.hline(20, 27, 13, ib[6])
    c.px(23, 15, og[5])  # golden Viking ring brooch
    c.px(24, 15, ch[7])
    c.hline(19, 28, 35, ch[6])  # woven golden cloak hem

    # 3) Right garment: Deep fjord-indigo winter coat with cream sheepskin collar (x=29..37, y=11..36)
    c.poly([(30, 13), (36, 13), (37, 35), (29, 35)], nv[2])
    c.vline(30, 15, 34, bl[3])
    c.vline(33, 16, 34, ch[6])  # golden rune trim band
    c.chamfer_rect(30, 11, 36, 15, 1, cr[5])
    c.hline(31, 35, 11, wh[6])
    c.rect(29, 33, 37, 35, cr[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 42, 45, 45, ink[1])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-fur-bot (3x2 = 48x32, Class B)
# Tailor bench littered with fur-lined winter boots, thick mittens, shears, and thread spools.
# ---------------------------------------------------------------------------
def make_fur_bot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    sl_soil = R["soil"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    cr = R["cream"]
    sl = R["steel"]

    # Workbench legs & lower supply shelf with folded pelts/cloth (y=17..29)
    c.rect(7, 23, 40, 26, dw[2])
    c.hline(7, 40, 23, wd[3])
    # Rolled leather & crimson wool bolt under bench
    c.rect(11, 20, 20, 23, sl_soil[3])
    c.hline(11, 20, 20, ch[5])
    c.rect(25, 20, 34, 23, rd[2])
    c.hline(25, 34, 20, rd[4])

    for lx in (5, 39):
        c.rect(lx, 17, lx + 3, 29, dw[1])
        c.vline(lx + 1, 17, 28, fw[3])

    # Broad 3/4 oiled spruce tailor benchtop (x=3..44, y=8..16) + front drawer apron (y=16..19)
    c.chamfer_rect(3, 8, 44, 16, 1, fw[3])
    c.hline(4, 43, 8, fw[5])
    c.hline(4, 43, 12, fw[2])
    c.rect(3, 16, 44, 19, dw[2])
    c.hline(4, 43, 16, wd[3])
    for dx in (15, 32):
        c.px(dx, 17, ch[6])  # brass drawer pulls

    # 1) Left: Pair of fur-lined reindeer-leather winter boots standing on benchtop (x=7..18, y=4..14)
    for bx, by in ((7, 5), (13, 6)):
        # Boot shaft + toe vamp pointing right
        c.rect(bx, by + 2, bx + 3, by + 7, sl_soil[2])
        c.vline(bx, by + 2, by + 7, ch[5])
        c.rect(bx, by + 6, bx + 5, by + 8, sl_soil[1])
        c.hline(bx + 1, bx + 4, by + 6, ch[4])
        c.hline(bx, bx + 5, by + 8, dw[0])  # thick stitched sole
        # Fluffy white sheep-fleece boot cuff!
        c.rect(bx, by, bx + 3, by + 2, cr[5])
        c.hline(bx, bx + 3, by, wh[6])
        c.px(bx + 2, by + 4, cr[5])  # rawhide cross-lace

    # 2) Center: Pair of thick crimson-and-white Nordic winter mittens (x=21..29, y=9..14)
    for mx, my in ((21, 9), (26, 10)):
        c.chamfer_rect(mx, my + 1, mx + 3, my + 4, 1, rd[3])
        c.px(mx + 1, my + 2, wh[6])  # snowflake stitch
        c.hline(mx, mx + 3, my, wh[6])  # white fur wrist cuff

    # 3) Right: Open steel tailor shears & dyed yarn spools (x=31..41, y=7..14)
    c.line(31, 13, 36, 10, sl[5])
    c.line(31, 10, 36, 13, sl[6])
    c.px(32, 13, sl[3])
    c.px(32, 10, sl[3])
    # Crimson & Nordic blue thread spools upright at far right
    for sx, scol_d, scol_l in ((37, rd[3], rd[5]), (40, bl[3], bl[5])):
        c.rect(sx, 8, sx + 1, 12, scol_d)
        c.vline(sx, 8, 12, scol_l)
        c.hline(sx, sx + 1, 7, ch[6])
        c.hline(sx, sx + 1, 12, ch[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 42, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-fur-pil (2x2 = 32x32, Class B)
# Wooden crate piled high with silver-fox, white-hare, and brown-bear pelts.
# ---------------------------------------------------------------------------
def make_fur_pil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    sl_soil = R["soil"]
    ch = R["cha"]
    ib = R["ibushi"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    sl = R["steel"]

    # Slatted 3/4 spruce trading crate at bottom (x=5..26, y=16..28)
    c.rect(5, 16, 26, 28, dw[1])
    c.rect(6, 17, 25, 27, wd[2])
    # Horizontal slats & corner posts
    for sy in (17, 21, 25):
        c.hline(6, 25, sy, fw[3])
    for cx0 in (5, 24):
        c.rect(cx0, 16, cx0 + 2, 28, dw[2])
        c.vline(cx0, 16, 27, fw[4])
        c.px(cx0 + 1, 18, sl[5])
        c.px(cx0 + 1, 26, sl[5])

    # Layer 1 (lowest in pile): Thick folded dark-brown bear pelt (x=4..27, y=12..18)
    c.chamfer_rect(4, 12, 27, 18, 2, sl_soil[1])
    c.chamfer_rect(5, 12, 26, 16, 1, sl_soil[3])
    c.hline(6, 24, 12, ch[4])
    for fx in (7, 11, 15, 23):
        c.px(fx, 18, sl_soil[2])

    # Layer 2 (middle): Sleek silver-fox pelt + bushy white-tipped tail draping down front-right!
    c.chamfer_rect(5, 8, 25, 14, 2, ib[3])
    c.chamfer_rect(6, 8, 24, 12, 1, ib[5])
    c.hline(7, 22, 9, ib[7])
    c.hline(8, 20, 11, kr[2])  # silver-fox dark guard hair stripe
    # Bushy silver-fox tail cascading over front of crate (x=18..23, y=13..23)
    c.poly([(19, 13), (22, 14), (23, 21), (20, 23), (18, 19)], ib[4])
    c.vline(19, 14, 20, ib[6])
    c.rect(20, 21, 22, 23, wh[6])  # iconic white fox-tail tip!

    # Layer 3 (top): Soft folded snow-white arctic hare pelts (x=7..23, y=5..10)
    c.chamfer_rect(7, 5, 23, 10, 2, cw[4])
    c.chamfer_rect(8, 5, 22, 8, 1, wh[5])
    c.hline(9, 20, 5, wh[6])
    c.hline(10, 19, 7, cr[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 26, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-fur-bsk (2x2 = 32x32, Class B)
# Woven birch-bark baskets overflowing with carded cream fleece and dyed yarn skeins.
# ---------------------------------------------------------------------------
def make_fur_bsk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    ch = R["cha"]
    sw = R["straw"]
    sl_soil = R["soil"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    bl = R["blue"]
    og = R["orange"]

    # Helper for diagonal plaited Scandinavian birch-bark basket weave
    def draw_bark_basket(x0: int, y0: int, x1: int, y1: int) -> None:
        c.chamfer_rect(x0, y0, x1, y1, 2, sl_soil[2])
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                lit = 1 if x < (x0 + x1) // 2 else 0
                col = (ch[5 + lit] if (x + y) % 2 == 0 else sw[3 + lit])
                c.px(x, y, col)
        # Rolled birch-bark top rim
        c.hline(x0, x1, y0, ch[6])
        c.hline(x0, x1, y0 + 1, sl_soil[3])

    # 1) Rear-left taller birch-bark basket overflowing with fluffy carded cream sheep fleece (x=4..17, y=6..25)
    draw_bark_basket(4, 12, 17, 25)
    # Fluffy mound of carded cream fleece rising above basket mouth
    c.ellipse(10.5, 10.0, 6.2, 4.2, cr[4])
    c.ellipse(10.0, 9.2, 5.0, 3.3, cr[6])
    c.ellipse(9.2, 8.2, 3.2, 2.2, wh[6])
    c.px(13, 11, cr[3])
    c.px(8, 11, cr[3])

    # 2) Front-right wider birch-bark basket packed with dyed crimson, indigo & amber yarn skeins (x=14..28, y=13..28)
    draw_bark_basket(14, 17, 28, 28)
    # Plump twisted yarn skeins heaped in basket top (y=13..18)
    # Crimson skein
    c.ellipse(17.5, 15.5, 3.2, 2.2, rd[3])
    c.hline(16, 19, 14, rd[5])
    # Nordic indigo blue skein
    c.ellipse(22.0, 15.0, 3.2, 2.4, bl[3])
    c.hline(20, 23, 14, bl[5])
    # Golden amber skein
    c.ellipse(25.5, 16.0, 2.5, 2.0, og[4])
    c.hline(24, 26, 15, og[5])

    # Loose wound crimson yarn ball resting at front-left floor (x=9..13, y=24..28)
    c.ellipse(11.0, 26.0, 2.4, 2.2, rd[3])
    c.px(10, 25, rd[5])
    c.px(11, 25, rd[4])
    c.hline(6, 9, 27, rd[4])  # trailing yarn strand

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 28, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-fur-vat (3x2 = 48x32, Class B)
# Plank soaking trough holding seal-oil softening bath and draped rawhide strips.
# ---------------------------------------------------------------------------
def make_fur_vat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    sw = R["straw"]
    sl = R["steel"]
    kr = R["kuro"]

    # Notched cross-timber cradle feet under trough (y=24..29)
    for fx in (7, 36):
        c.rect(fx, 24, fx + 4, 29, dw[1])
        c.vline(fx + 1, 24, 28, fw[3])

    # Heavy oak-plank rectangular soaking trough (x=4..42, y=9..26)
    c.chamfer_rect(4, 9, 42, 26, 1, dw[2])
    # 3/4 Open trough rim & golden-amber seal-oil bath surface (x=5..41, y=9..17)
    c.rect(5, 9, 41, 17, fw[4])
    c.rect(7, 11, 39, 16, ch[4])
    c.rect(8, 12, 38, 15, og[3])
    c.hline(10, 35, 13, og[5])  # golden oil ripple sheen
    c.hline(14, 26, 14, yl[5])

    # Front oak plank wall bound with two heavy forged-iron straps (y=17..26)
    c.rect(5, 17, 41, 25, wd[2])
    c.hline(5, 41, 17, fw[4])
    c.hline(5, 41, 21, dw[1])  # plank seam
    for sx in (9, 36):
        c.rect(sx, 9, sx + 1, 26, kr[2])
        c.vline(sx, 9, 25, sl[4])
        c.px(sx, 19, sl[6])
        c.px(sx, 24, sl[6])

    # Supple tan rawhide strips draped over front trough edge & soaking into oil bath!
    for rx, rw, rh in ((14, 5, 7), (26, 6, 8)):
        # Upper wet oil-darkened hide end inside bath
        c.rect(rx, 13, rx + rw, 16, ch[3])
        # Draped supple rawhide strip hanging down front wall
        c.rect(rx, 16, rx + rw, 16 + rh, sw[4])
        c.vline(rx, 16, 15 + rh, sw[5])
        c.hline(rx, rx + rw, 16, sw[5])
        c.hline(rx + 1, rx + rw - 1, 16 + rh, sw[3])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 41, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-fur-man (2x3 = 32x48, Class A)
# Timber dressmaker stand dressed in stitched reindeer-hide tunic with fur collar.
# ---------------------------------------------------------------------------
def make_fur_man() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    sl_soil = R["soil"]
    rd = R["red"]
    ib = R["ibushi"]
    cr = R["cream"]
    wh = R["white"]

    # Turned carved spruce tripod/cross base & central mannequin post (y=4..45)
    c.chamfer_rect(7, 40, 24, 44, 1, dw[1])
    c.chamfer_rect(8, 40, 23, 42, 1, fw[3])
    c.hline(9, 22, 40, fw[5])
    c.rect(14, 34, 17, 41, dw[2])
    c.vline(14, 34, 41, fw[4])
    # Turned wooden neck finial knob at top (x=14..17, y=4..9)
    c.rect(14, 5, 17, 9, fw[3])
    c.hline(14, 17, 4, ch[6])
    c.px(15, 5, ch[7])

    # Stitched reindeer-hide winter tunic fitted on dressmaker torso (x=6..25, y=13..35)
    # Tunic torso & split riding-skirt panels
    c.rect(9, 14, 22, 26, sl_soil[3])
    c.rect(10, 14, 16, 26, ch[4])  # top-left lit tanned reindeer hide
    c.poly([(9, 26), (15, 26), (14, 34), (8, 34)], ch[4])     # left skirt panel
    c.poly([(16, 26), (22, 26), (23, 34), (17, 34)], sl_soil[2])  # right skirt panel
    # Short leather sleeves with white fur cuffs
    c.rect(6, 15, 9, 21, ch[4])
    c.hline(6, 9, 21, wh[5])
    c.rect(22, 15, 25, 21, sl_soil[2])
    c.hline(22, 25, 21, cr[4])
    # Crisp pale sinew cross-stitching down chest & hem fur trim!
    for sy in range(16, 25, 2):
        c.px(15, sy, cr[6])
        c.px(16, sy + 1, cr[5])
    c.hline(8, 14, 34, wh[5])
    c.hline(17, 23, 34, cr[4])

    # Tablet-woven crimson & gold sash belt + hanging leather pouch at waist (y=25..29)
    c.rect(9, 25, 22, 26, rd[3])
    for bx in range(10, 22, 3):
        c.px(bx, 25, ch[7])
    c.rect(18, 26, 21, 29, dw[1])  # belt pouch
    c.px(19, 27, ch[6])

    # Thick fluffy arctic wolf-fur collar wrapping neck & shoulders (x=8..23, y=9..15)
    c.chamfer_rect(8, 10, 23, 15, 2, ib[4])
    c.chamfer_rect(9, 10, 22, 13, 1, wh[5])
    c.hline(10, 20, 10, wh[6])
    for fx in (10, 13, 18, 21):
        c.px(fx, 15, ib[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 24, 46, 46, ink[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-fur-frm", 3, 3, "Class A", make_fur_frm),
    ("sn-w01-fur-lom", 3, 3, "Class A", make_fur_lom),
    ("sn-w01-fur-spn", 2, 2, "Class B", make_fur_spn),
    ("sn-w01-fur-dye", 3, 2, "Class B", make_fur_dye),
    ("sn-w01-fur-rck", 3, 3, "Class A", make_fur_rck),
    ("sn-w01-fur-bot", 3, 2, "Class B", make_fur_bot),
    ("sn-w01-fur-pil", 2, 2, "Class B", make_fur_pil),
    ("sn-w01-fur-bsk", 2, 2, "Class B", make_fur_bsk),
    ("sn-w01-fur-vat", 3, 2, "Class B", make_fur_vat),
    ("sn-w01-fur-man", 2, 3, "Class A", make_fur_man),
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
        "SN01 Nordic Meadhall Village - Batch sn01_b04 Furrier, Wool Loom & Winter Craft (4x QA | snow-north.json)",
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

    verify_against_catalog("sn01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
