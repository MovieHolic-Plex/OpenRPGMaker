#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b03.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b03
Title: 바이킹 대장간·화로·모루·룬 검 제작·방패 공방 (10)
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
# 1. sn-w01-frg-hrt (4x3 = 64x48, Class A)
# Heavy stone blacksmith forge glowing white-orange with twin leather bellows attached.
# ---------------------------------------------------------------------------
def make_frg_hrt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    st = R["stone"]
    fg = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    sl_soil = R["soil"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    # Stone chimney stack & riveted iron smoke hood at rear-left (x=10..35, y=3..19)
    c.chamfer_rect(14, 3, 31, 10, 1, st[2])
    c.hline(15, 30, 3, st[5])
    c.hline(14, 31, 6, st[1])
    c.vline(22, 3, 10, st[1])
    # Sloped forged-iron smoke hood (y=10..18)
    c.poly([(14, 10), (31, 10), (36, 17), (9, 17)], kr[2])
    c.poly([(14, 10), (23, 10), (24, 17), (10, 17)], sl[3])  # top-left lit hood plane
    c.hline(9, 36, 17, sl[4])
    for rx in range(11, 35, 4):
        c.px(rx, 16, sl[6])
    # Hood support iron struts down to stone forge deck
    c.vline(10, 18, 22, kr[2])
    c.vline(35, 18, 22, kr[1])

    # Massive stacked-granite blacksmith forge table (x=4..41, y=19..43)
    c.chamfer_rect(4, 19, 41, 43, 2, st[1])
    c.chamfer_rect(5, 19, 40, 29, 2, st[3])  # 3/4 flat stone hearth top plane
    c.hline(6, 39, 19, st[5])
    c.vline(5, 20, 28, st[4])
    # Front stone masonry elevation (y=29..43)
    c.rect(5, 30, 40, 42, st[2])
    c.hline(5, 40, 30, fg[4])
    for sy in (34, 38):
        c.hline(5, 40, sy, st[0])
    for sx in (11, 33):
        c.vline(sx, 30, 42, st[0])
    # Arched lower charcoal vault opening under forge (x=16..29, y=33..43)
    c.chamfer_rect(16, 33, 29, 43, 2, kr[0])
    for cx_coal in range(18, 28, 2):
        c.rect(cx_coal, 39, cx_coal + 1, 42, kr[2])
        c.px(cx_coal, 39, kr[4])

    # Recessed forge coal pit glowing crimson -> orange -> white-hot! (cx=22.5, cy=24.0)
    c.ellipse(22.5, 24.0, 12.0, 4.2, kr[1])
    c.ellipse(22.5, 24.2, 10.0, 3.4, rd[2])
    c.ellipse(22.5, 24.2, 7.8, 2.6, rd[4])
    c.ellipse(22.5, 24.2, 5.5, 1.9, og[4])
    c.ellipse(22.5, 24.2, 3.2, 1.2, og[5])
    c.hline(21, 24, 24, yl[5])
    # Red-hot sword blank heating in the coals (hilt sticking out front-left!)
    c.line(8, 27, 21, 24, sl[4])
    c.line(15, 25, 22, 24, og[5])
    c.hline(7, 9, 27, dw[2])  # iron tongs/tang handle

    # Twin reindeer-leather & oak bellows on timber frame at right (x=40..59, y=17..42)
    # Timber support legs
    for lx in (44, 56):
        c.rect(lx, 28, lx + 2, 42, dw[1])
        c.vline(lx, 28, 41, wd[3])
    c.hline(44, 57, 37, dw[2])

    # Forged iron tuyere nozzles feeding air into right wall of forge (x=38..44)
    for ny in (22, 26):
        c.rect(38, ny, 44, ny + 1, sl[3])
        c.hline(38, 44, ny, sl[5])

    # Upper & lower teardrop bellows chambers (pleated leather + oak paddles)
    for by_off, lit_top in ((4, False), (0, True)):
        y_base = 20 + by_off
        # Pleated dark leather accordion sides
        c.poly([(43, y_base + 2), (57, y_base - 1), (58, y_base + 6), (43, y_base + 4)], sl_soil[1])
        for px_pleat in (47, 51, 55):
            c.vline(px_pleat, y_base, y_base + 5, dw[0])
        # Top oak & brass-studded bellows paddle
        if lit_top:
            c.poly([(43, 21), (56, 17), (59, 21), (56, 25), (43, 23)], ch[4])
            c.line(44, 21, 56, 17, ch[6])
            c.line(56, 17, 59, 21, ch[5])
            # Iron hinge strap & brass rivets on paddle
            c.hline(43, 47, 22, sl[4])
            for rx, ry in ((49, 20), (53, 19), (56, 21), (53, 23)):
                c.px(rx, ry, ch[7])
    # Wooden pump lever pole extending above bellows
    c.line(46, 18, 59, 14, wd[3])
    c.line(46, 17, 59, 13, ch[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 58, 44, 44, ink[1])

    # White-hot coal heart & rising forge sparks drawn AFTER outlining!
    c.hline(22, 23, 24, wh[6])
    for sx, sy, col in ((20, 20, yl[5]), (24, 19, og[5]), (26, 21, yl[5]), (18, 22, og[5])):
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-frg-anv (2x2 = 32x32, Class B)
# Massive horned iron anvil spiked onto an iron-banded spruce stump beside forge hammer.
# ---------------------------------------------------------------------------
def make_frg_anv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    kr = R["kuro"]
    sl = R["steel"]

    # Heavy spruce tree stump with flared root spurs (x=6..25, y=15..29)
    c.poly([(8, 16), (23, 16), (25, 28), (6, 28)], wd[2])
    # Cylindrical wood bark shading + bark vertical furrows
    for x in range(8, 24):
        col = fw[3] if x <= 12 else (wd[3] if x <= 17 else (wd[1] if x <= 21 else dw[1]))
        c.vline(x, 17, 28, col)
    for bx in (11, 15, 19):
        c.vline(bx, 18, 27, dw[1])
    # 3/4 Cut golden heartwood top plane of stump (cx=15.5, cy=16.5)
    c.ellipse(15.5, 16.5, 7.8, 2.4, ch[5])
    c.hline(10, 21, 15, ch[6])
    # Riveted forged-iron bands tightening the stump
    for by in (20, 25):
        c.hline(7, 24, by, kr[2])
        c.hline(8, 18, by, sl[4])
        for rx in (9, 14, 19, 22):
            c.px(rx, by, sl[6])

    # Massive horned forged-steel Nordic anvil on top (x=3..28, y=6..17)
    # Flared anvil foot & iron hold-down spikes
    c.rect(10, 14, 22, 16, kr[2])
    c.hline(10, 20, 14, sl[4])
    c.vline(10, 15, 17, sl[5])
    c.vline(22, 15, 17, sl[3])
    # Concave forged waist (x=12..20, y=10..14)
    c.rect(12, 10, 20, 13, kr[2])
    c.rect(13, 10, 17, 13, sl[3])
    # Conical tapered anvil horn pointing left (x=3..11, y=7..11)
    c.poly([(11, 7), (3, 9), (11, 11)], sl[3])
    c.line(3, 9, 11, 7, sl[6])  # bright top horn ridge
    c.hline(5, 11, 8, sl[5])
    # Main flat 3/4 rectangular working face & heel (x=10..27, y=6..10)
    c.rect(10, 8, 27, 10, kr[2])
    c.rect(10, 6, 26, 8, sl[5])  # gleaming flat 3/4 steel face
    c.hline(10, 25, 6, sl[6])
    c.px(23, 7, kr[0])  # hardy square tool hole
    c.px(25, 7, kr[1])  # pritchel hole

    # Cross-peen blacksmith hammer resting across stump & anvil base (x=17..27, y=17..27)
    c.line(19, 18, 27, 27, ch[5])
    c.line(19, 19, 26, 27, wd[2])
    c.rect(17, 17, 21, 19, sl[4])
    c.hline(17, 20, 17, sl[6])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 26, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-frg-qnc (2x2 = 32x32, Class B)
# Iron-hooped oak quenching barrel venting pale steam with red-hot tongs resting on rim.
# ---------------------------------------------------------------------------
def make_frg_qnc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    sl = R["steel"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]

    # Cylindrical oak barrel body shaded left-to-right (x=6..25, y=10..28)
    for x in range(6, 26):
        if x <= 9:
            col = fw[3]
        elif x <= 14:
            col = fw[4]
        elif x <= 19:
            col = wd[3]
        elif x <= 22:
            col = wd[2]
        else:
            col = dw[1]
        y_bot = 28 if 8 <= x <= 23 else 27
        c.vline(x, 11, y_bot, col)
    # Vertical oak stave joints
    for sx in (9, 13, 17, 21):
        c.vline(sx, 12, 27, dw[2])

    # Three heavy riveted forged-iron barrel hoops
    for hy in (14, 20, 25):
        c.hline(6, 25, hy, kr[2])
        c.hline(7, 19, hy + 1, sl[4])
        c.hline(20, 25, hy + 1, kr[1])
        for rx in (8, 13, 18, 23):
            c.px(rx, hy, sl[6])

    # 3/4 Open barrel mouth filled with icy fjord quenching water (cx=15.5, cy=10.5)
    c.ellipse(15.5, 10.5, 9.6, 3.6, dw[2])
    c.ellipse(15.5, 10.5, 8.8, 3.0, fw[4])  # lit stave rim
    c.ellipse(15.5, 10.8, 7.8, 2.4, gl[3])  # deep ice water
    c.ellipse(15.0, 10.8, 5.8, 1.7, gl[5])
    c.hline(12, 18, 10, gl[6])  # bright water ripple

    # Forged-iron blacksmith tongs resting across rim holding red-hot iron piece in water!
    c.line(3, 13, 19, 9, kr[2])
    c.line(3, 12, 19, 8, sl[5])
    c.line(4, 14, 18, 10, sl[3])
    # Red-hot glowing steel bar hissing half-submerged at right side of water!
    c.hline(18, 23, 10, rd[4])
    c.hline(19, 22, 9, og[5])
    c.px(20, 9, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 24, 29, 29, ink[1])

    # Pale steam wisps venting above the quenched metal (drawn AFTER outlining!)
    for sx, sy, col in (
        (18, 6, cw[5]), (19, 5, wh[6]), (20, 4, cw[4]),
        (15, 5, cw[4]), (16, 3, cw[5]), (22, 6, cw[5]),
    ):
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-frg-wep (3x2 = 48x32, Class B)
# Heavy timber rack showcasing bearded axes, broadswords, and iron-rimmed spears.
# ---------------------------------------------------------------------------
def make_frg_wep() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    sl = R["steel"]
    kr = R["kuro"]

    # Heavy timber A-frame base trough & upright side posts (x=5..42, y=8..29)
    c.chamfer_rect(5, 23, 42, 28, 1, dw[1])
    c.chamfer_rect(6, 23, 41, 25, 1, fw[3])  # 3/4 horizontal bottom trough plane
    c.hline(7, 40, 23, fw[5])
    # Left & right notched upright rack standards + upper notched crossbar
    for px0, lit in ((6, True), (39, False)):
        c.rect(px0, 8, px0 + 2, 29, wd[3] if lit else dw[2])
        c.vline(px0, 8, 28, fw[4] if lit else wd[2])
        c.hline(px0, px0 + 2, 27, sl[3])
    c.rect(8, 11, 39, 13, dw[2])
    c.hline(8, 39, 11, fw[4])

    # 1) Twin Viking broadswords on left (x=12 and x=18, y=4..25)
    for sx in (12, 18):
        # Double-edged fuller steel blade
        c.rect(sx, 8, sx + 2, 24, sl[4])
        c.vline(sx, 8, 24, sl[6])
        c.vline(sx + 1, 9, 22, sl[2])  # central fuller groove
        # Brass crossguard, dark leather grip & trilobate Viking pommel
        c.hline(sx - 2, sx + 4, 8, ch[6])
        c.px(sx - 1, 8, og[5])
        c.vline(sx + 1, 5, 7, dw[1])
        c.hline(sx, sx + 2, 4, ch[7])
        c.px(sx + 1, 3, og[4])

    # 2) Twin bearded Viking battle axes in center-right (x=25 and x=31, y=5..25)
    for ax in (25, 31):
        c.vline(ax, 5, 25, ch[5])
        c.vline(ax + 1, 5, 25, wd[2])
        # Bearded crescent steel axe head facing right
        c.poly([(ax + 1, 6), (ax + 4, 5), (ax + 5, 10), (ax + 2, 9)], sl[4])
        c.vline(ax + 4, 5, 9, sl[6])
        c.px(ax + 5, 7, sl[6])

    # 3) Tall winged Nordic boar spear on right (x=36..38, y=2..25)
    c.vline(37, 6, 25, ch[5])
    c.vline(38, 7, 25, wd[2])
    # Leaf-shaped steel spearhead + iron cross-wings
    c.poly([(37, 2), (35, 6), (39, 6)], sl[5])
    c.vline(37, 2, 6, sl[6])
    c.hline(35, 39, 7, sl[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 41, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-frg-shd (3x2 = 48x32, Class B)
# Sturdy plank workbench with half-painted round shield, steel boss dome, and rivets.
# ---------------------------------------------------------------------------
def make_frg_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    bl = R["blue"]
    sl = R["steel"]
    kr = R["kuro"]
    sw = R["straw"]

    # Four sturdy workbench legs & lower supply stretcher shelf (y=17..29)
    c.rect(7, 23, 40, 26, dw[2])
    c.hline(7, 40, 23, wd[3])
    # Red paint crock & rawhide roll on lower shelf
    c.rect(13, 20, 16, 23, rd[3])
    c.hline(13, 16, 20, rd[5])
    c.rect(25, 21, 32, 23, sw[3])
    c.hline(25, 32, 21, sw[5])

    for lx in (5, 39):
        c.rect(lx, 17, lx + 3, 29, dw[1])
        c.vline(lx + 1, 17, 28, fw[3])
        c.hline(lx, lx + 3, 27, sl[3])

    # Thick 3/4 spruce workbench top plane (x=3..44, y=7..16) + front apron (y=16..18)
    c.chamfer_rect(3, 7, 44, 16, 1, fw[3])
    c.hline(4, 43, 7, fw[5])
    c.hline(4, 43, 11, fw[1])  # plank seam
    c.hline(4, 43, 12, fw[4])
    c.rect(3, 16, 44, 18, dw[2])
    c.hline(4, 43, 16, wd[3])
    # Front-left wooden bench vise screw
    c.rect(8, 16, 12, 20, wd[3])
    c.hline(7, 13, 19, ch[5])
    c.px(10, 18, sl[5])

    # Foreshortened 3/4 round shield under assembly on left-center of bench (cx=19.5, cy=11.5)
    rx, ry = 10.0, 4.2
    for y in range(7, 17):
        for x in range(9, 31):
            dx = (x - 19.5) / rx
            dy = (y - 11.5) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.78 and x <= 21:
                    # Half-installed forged iron rim band on left side!
                    col = sl[5] if y <= 11 else sl[3]
                elif x <= 19:
                    # Painted crimson & Nordic blue half
                    col = rd[3] if y <= 11 else bl[3]
                    if y == 9 and x <= 17:
                        col = rd[4]
                else:
                    # Unpainted raw cedar planks half!
                    col = cd[5] if y <= 11 else cd[3]
                if x in (15, 19, 23):
                    col = dw[2]
                c.px(x, y, col)
    # Center boss cutout hole awaiting steel umbo
    c.ellipse(19.5, 11.5, 2.2, 1.2, kr[0])

    # Detached gleaming steel umbo boss dome, riveting hammer & rivets on right of bench!
    c.ellipse(34.0, 10.5, 3.0, 1.8, sl[3])
    c.ellipse(34.0, 9.8, 2.2, 1.5, sl[5])
    c.px(33, 9, sl[6])
    # Small peen hammer & bright steel rivets
    c.line(37, 14, 41, 11, ch[5])
    c.rect(39, 10, 41, 12, sl[5])
    for rvx, rvy in ((32, 14), (34, 14), (35, 13)):
        c.px(rvx, rvy, sl[6])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 42, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-frg-grn (2x2 = 32x32, Class B)
# Circular wet sandstone grinding wheel mounted in wooden trough frame with hand crank.
# ---------------------------------------------------------------------------
def make_frg_grn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]
    sl = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]

    # Splayed timber trestle legs & foot treadle pedal (y=18..29)
    for lx in (5, 24):
        c.rect(lx, 18, lx + 2, 29, dw[1])
        c.vline(lx, 18, 28, fw[3])
    c.hline(6, 25, 25, dw[2])
    # Foot treadle plank & iron pitman rod
    c.line(10, 28, 21, 25, ch[5])
    c.line(10, 29, 21, 26, wd[2])

    # Rear half of wooden water trough (x=5..26, y=15..18)
    c.rect(5, 15, 26, 18, dw[2])
    c.hline(6, 25, 15, fw[4])
    c.hline(8, 23, 17, gl[4])  # wet trough water glint

    # Thick circular sandstone grinding wheel (3/4 rim thickness on left + circular face)
    # 3/4 Stone thickness cylinder offset 2px left
    c.ellipse(14.2, 12.5, 7.2, 7.2, yl[2])
    c.ellipse(14.2, 11.5, 6.8, 6.2, sw[4])
    # Front circular sandstone wheel face (cx=16.2, cy=12.5, r=7.2)
    for y in range(5, 21):
        for x in range(9, 24):
            dx = (x - 16.2) / 7.2
            dy = (y - 12.5) / 7.2
            if dx * dx + dy * dy <= 1.0:
                if y >= 16:
                    col = yl[1]  # wet darkened sandstone emerging from water trough!
                elif (dx + dy) < -0.35:
                    col = sw[5]
                elif (dx + dy) < 0.35:
                    col = sw[3]
                else:
                    col = yl[2]
                c.px(x, y, col)
    # Concentric grit rings & iron hub flange
    c.ellipse(16.2, 12.5, 2.2, 2.2, kr[2])
    c.px(15, 12, sl[5])
    c.px(16, 12, sl[6])

    # Front wooden trough wall & axle journal blocks (x=4..27, y=16..22)
    c.poly([(4, 16), (27, 16), (25, 22), (6, 22)], wd[2])
    c.hline(5, 26, 16, fw[4])
    c.hline(6, 25, 22, dw[1])
    c.rect(14, 14, 18, 16, sl[3])  # iron axle pillow block

    # Forged-iron S-crank & wooden handle grip in front (x=16..22, y=12..19)
    c.line(16, 13, 20, 16, sl[5])
    c.line(16, 14, 20, 17, kr[2])
    c.hline(20, 23, 16, ch[6])  # wooden crank knob
    c.hline(20, 23, 17, wd[3])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 26, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-frg-ing (2x2 = 32x32, Class B)
# Low timber skid stacked neatly with dark forged-iron and pale frosty steel ingots.
# ---------------------------------------------------------------------------
def make_frg_ing() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    sl = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    ch = R["cha"]

    # Low 3/4 timber pallet skid (x=3..28, y=21..28)
    # Runner beams
    for rx in (5, 15, 24):
        c.rect(rx, 25, rx + 2, 28, dw[1])
    # Top deck planks
    c.chamfer_rect(3, 21, 28, 25, 1, fw[3])
    c.hline(4, 27, 21, fw[5])
    c.hline(4, 27, 23, dw[2])
    c.hline(3, 28, 25, dw[1])

    # Helper to draw one 3/4 trapezoidal metal ingot bar (width 9px, height 4px)
    def draw_ingot(x0: int, y0: int, c_dark: RGBA, c_mid: RGBA, c_top: RGBA, c_spec: RGBA) -> None:
        # Front-side trapezoid body
        c.rect(x0, y0 + 2, x0 + 8, y0 + 3, c_dark)
        c.hline(x0 + 1, x0 + 7, y0 + 2, c_mid)
        # Beveled 3/4 top flat plane
        c.hline(x0 + 1, x0 + 7, y0, c_top)
        c.hline(x0 + 1, x0 + 7, y0 + 1, c_top)
        c.hline(x0 + 1, x0 + 5, y0, c_spec)

    # Left stack: Dark forged-iron ingots (x=5..14, 3 pyramid tiers)
    draw_ingot(5, 19, kr[1], kr[3], sl[3], sl[5])
    draw_ingot(6, 15, kr[1], kr[3], sl[3], sl[5])
    draw_ingot(5, 11, kr[1], kr[3], sl[4], sl[6])

    # Right stack: Pale frosty Nordic steel / mithril ingots (x=17..26, 3 pyramid tiers)
    draw_ingot(17, 19, sl[3], sl[5], gl[5], wh[6])
    draw_ingot(16, 15, sl[3], sl[5], gl[6], wh[6])
    draw_ingot(17, 11, sl[4], sl[5], gl[6], wh[6])
    draw_ingot(11, 8, sl[3], sl[5], gl[6], wh[6])  # crowning mithril ingot spanning top!

    # Leather & brass binding strap securing the pallet load
    c.vline(9, 11, 24, ch[4])
    c.vline(21, 11, 24, ch[4])
    c.px(9, 17, ch[7])
    c.px(21, 17, ch[7])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 27, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-frg-arm (2x3 = 32x48, Class A)
# Wooden T-stand fitted with riveted iron mail hauberk, fur mantle, and spectacle helm.
# ---------------------------------------------------------------------------
def make_frg_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    sl = R["steel"]
    kr = R["kuro"]
    ib = R["ibushi"]
    cr = R["cream"]
    wh = R["white"]

    # Cross-footed heavy spruce T-stand base & post (x=6..25, y=33..45)
    c.chamfer_rect(6, 40, 25, 44, 1, dw[1])
    c.chamfer_rect(7, 40, 24, 42, 1, fw[3])
    c.hline(8, 23, 40, fw[5])
    c.rect(14, 34, 17, 41, dw[2])
    c.vline(14, 34, 41, fw[3])

    # Crimson wool undertunic skirt peeking below chainmail (x=9..22, y=33..36)
    c.rect(9, 33, 22, 36, rd[2])
    c.hline(10, 21, 35, ch[6])  # golden hem trim

    # Riveted iron chainmail hauberk with short sleeves (x=5..26, y=16..33)
    c.rect(9, 17, 22, 33, kr[2])
    c.rect(5, 17, 9, 24, kr[2])   # left mail sleeve
    c.rect(22, 17, 26, 24, kr[1])  # right mail sleeve
    # Interlocking chainmail ring dither texture (lit left -> shaded right)
    for y in range(18, 33):
        for x in range(6, 26):
            if 18 <= y <= 24 or 9 <= x <= 22:
                if (x + y) % 2 == 0:
                    col = sl[5] if x <= 14 else (sl[4] if x <= 19 else sl[2])
                    c.px(x, y, col)
    # Heavy leather war-belt & forged brass ring buckle at waist (y=27..28)
    c.rect(9, 27, 22, 28, dw[1])
    c.hline(9, 18, 27, ch[4])
    c.frame(14, 26, 17, 29, ch[6])
    c.px(15, 26, og[5])

    # Thick shaggy wolf-fur shoulder mantle & brass ring clasps (x=6..25, y=13..19)
    c.chamfer_rect(6, 14, 25, 18, 2, ib[3])
    c.chamfer_rect(7, 14, 24, 17, 1, ib[5])
    c.hline(8, 22, 14, wh[5])
    for fx in (8, 11, 14, 17, 20, 23):
        c.px(fx, 19, ib[4])
    c.px(11, 16, og[5])  # left brass cloak brooch
    c.px(20, 16, og[4])  # right brass cloak brooch

    # Iconic Viking Gjermundbu spectacle helm with curved bone horns atop stand (y=3..14)
    # Chainmail aventail neck curtain
    c.rect(11, 11, 20, 14, kr[2])
    for ax in range(12, 20, 2):
        c.px(ax, 12, sl[4])
    # Rounded steel helm dome (x=10..21, y=4..11)
    c.chamfer_rect(10, 4, 21, 11, 2, sl[3])
    c.chamfer_rect(11, 4, 19, 8, 2, sl[5])
    c.hline(12, 17, 4, sl[6])
    c.vline(15, 4, 11, ch[6])  # brass crest ridge & nasal guard
    # Spectacle eye-guard mask & dark hollow eye sockets
    c.hline(11, 20, 8, ch[5])
    c.rect(12, 9, 13, 10, kr[0])
    c.rect(18, 9, 19, 10, kr[0])
    c.hline(12, 13, 11, sl[4])
    c.hline(18, 19, 11, sl[4])

    # Sweeping curved ivory horns mounted on helm temples!
    c.poly([(10, 6), (6, 4), (7, 2), (10, 8)], cr[5])
    c.px(7, 3, wh[6])
    c.poly([(21, 6), (25, 4), (24, 2), (21, 8)], cr[4])
    c.px(24, 3, wh[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 24, 46, 46, ink[1])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-frg-col (3x2 = 48x32, Class B)
# Timber bunker bin brimming with black forge charcoal dusted lightly with fresh snow.
# ---------------------------------------------------------------------------
def make_frg_col() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ap = R["asphalt"]
    sl = R["steel"]
    br = R["brick"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Rear & side heavy spruce bunker walls (x=4..39, y=7..28)
    c.rect(4, 8, 39, 28, dw[1])
    c.rect(5, 8, 38, 14, wd[3])
    c.hline(5, 38, 7, wh[5])   # snow dusting along back plank top!
    c.hline(6, 36, 8, cw[4])

    # Heaped mound of black forge charcoal lumps & raw iron-ore chunks inside bin (x=6..37, y=9..19)
    c.ellipse(21.5, 15.0, 15.5, 5.5, kr[0])
    c.ellipse(21.5, 14.5, 13.5, 4.5, kr[1])
    # Faceted charcoal chunks + rust-iron ore glints
    lumps = [
        (9, 15, kr[2]), (13, 13, ap[2]), (17, 15, kr[3]), (21, 12, ap[3]),
        (25, 14, kr[2]), (29, 13, ap[2]), (33, 15, kr[2]), (15, 17, kr[2]),
        (23, 16, kr[3]), (28, 17, ap[2]),
    ]
    for lx, ly, lcol in lumps:
        c.rect(lx, ly, lx + 2, ly + 1, lcol)
    # Iron-ore rust & metallic flecks
    for ox, oy, ocol in ((14, 15, br[4]), (20, 14, sl[5]), (26, 15, br[5]), (31, 16, sl[4])):
        c.px(ox, oy, ocol)
    # Fresh snow dusting settled on upper-left charcoal peaks!
    for sx, sy in ((12, 12), (13, 12), (20, 11), (21, 11), (22, 12), (28, 12), (29, 12)):
        c.px(sx, sy, wh[6])
        c.px(sx, sy + 1, cw[4])

    # Lower open-front scoop plank wall & iron corner posts (x=4..39, y=18..28)
    c.rect(5, 18, 38, 28, wd[2])
    c.hline(5, 38, 18, fw[4])
    c.hline(5, 38, 23, dw[1])  # plank seam
    for px0 in (4, 37):
        c.rect(px0, 9, px0 + 2, 29, dw[2])
        c.vline(px0, 9, 28, fw[3])
        c.hline(px0, px0 + 2, 8, wh[6])  # snow cap on corner post
        c.px(px0 + 1, 20, sl[5])
        c.px(px0 + 1, 26, sl[5])

    # Forged-iron coal shovel leaning against right end of bin (x=39..44, y=7..29)
    c.line(42, 8, 40, 22, ch[5])
    c.hline(41, 44, 7, fw[4])  # wooden T-grip
    c.poly([(38, 22), (43, 22), (44, 28), (37, 28)], sl[3])
    c.vline(38, 22, 27, sl[5])
    c.hline(38, 43, 28, kr[1])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 43, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-frg-tlr (2x2 = 32x32, Class B, hang=True)
# Timber tool board displaying forged tongs, sledges, chisels, and horseshoe pairs.
# ---------------------------------------------------------------------------
def make_frg_tlr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    sl = R["steel"]
    kr = R["kuro"]

    # Iron-strapped spruce wall toolboard (x=3..28, y=5..26, hang=True)
    c.chamfer_rect(3, 5, 28, 26, 1, dw[2])
    c.rect(4, 6, 27, 25, wd[2])
    c.hline(4, 27, 5, fw[4])
    for py in (11, 16, 21):
        c.hline(4, 27, py, dw[1])
    # Forged iron corner brackets
    for cx0, cy0 in ((3, 5), (26, 5), (3, 24), (26, 24)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, sl[4])
        c.px(cx0, cy0, sl[6])

    # 1) Left: Forged blacksmith jaw tongs (x=6..10, y=8..23)
    c.px(8, 7, ch[6])  # brass peg
    # Pincer jaws at top
    c.frame(7, 8, 9, 11, sl[5])
    c.px(8, 12, sl[6])  # pivot rivet
    c.line(7, 13, 6, 23, sl[4])
    c.line(9, 13, 10, 23, kr[2])

    # 2) Center-left: Heavy blacksmith sledgehammer (x=12..16, y=8..23)
    c.rect(12, 8, 16, 11, kr[2])
    c.rect(12, 8, 15, 10, sl[4])
    c.hline(12, 15, 8, sl[6])
    c.vline(14, 12, 23, ch[5])

    # 3) Center-right: Cold chisel & fuller punch (x=18..20, y=9..21)
    c.px(19, 8, ch[6])
    c.vline(18, 9, 21, sl[5])
    c.vline(19, 9, 20, sl[3])
    c.px(18, 21, sl[6])

    # 4) Right: Pair of forged-iron horseshoes on pegs (x=22..26, y=8..23)
    for hy in (8, 16):
        c.px(24, hy, ch[6])  # peg
        c.vline(22, hy + 1, hy + 5, sl[5])
        c.vline(26, hy + 1, hy + 5, sl[3])
        c.hline(23, 25, hy + 6, sl[4])
        c.px(22, hy + 1, sl[6])
        c.px(26, hy + 1, sl[5])

    c.outline_silhouette(ink[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-frg-hrt", 4, 3, "Class A", make_frg_hrt),
    ("sn-w01-frg-anv", 2, 2, "Class B", make_frg_anv),
    ("sn-w01-frg-qnc", 2, 2, "Class B", make_frg_qnc),
    ("sn-w01-frg-wep", 3, 2, "Class B", make_frg_wep),
    ("sn-w01-frg-shd", 3, 2, "Class B", make_frg_shd),
    ("sn-w01-frg-grn", 2, 2, "Class B", make_frg_grn),
    ("sn-w01-frg-ing", 2, 2, "Class B", make_frg_ing),
    ("sn-w01-frg-arm", 2, 3, "Class A", make_frg_arm),
    ("sn-w01-frg-col", 3, 2, "Class B", make_frg_col),
    ("sn-w01-frg-tlr", 2, 2, "Class B (hang)", make_frg_tlr),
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
        "SN01 Nordic Meadhall Village - Batch sn01_b03 Viking Blacksmith, Anvil & Shield Forge (4x QA | snow-north.json)",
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

    verify_against_catalog("sn01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
