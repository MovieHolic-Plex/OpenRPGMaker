#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b06.

Slug: ph01_tribal_village_craft / Batch: ph01_b06
Title: 사냥꾼 무기 거치대·투창기·올무·함정 도구 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, col)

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
# 1. ph-w01-hnt-spr (3x2 = 48x32, Class B)
# Heavy lashed-wood rack holding diagonal rows of flint-tipped hunting spears.
# ---------------------------------------------------------------------------
def make_hnt_spr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    kr = R["kuro"]
    gl = R["glass"]
    rd = R["red"]
    ak = R["aka"]

    # Rear A-frame struts & lower butt-trough rail (y=8..27)
    for sx in (6, 39):
        c.line(sx + 1, 9, sx + 4, 26, wd[2])
    c.rect(5, 23, 42, 25, wd[2])
    c.hline(6, 41, 23, cd[4])

    # Upper notched crossbar (x=5..42, y=13..14)
    c.rect(5, 13, 42, 14, wd[2])
    c.hline(5, 42, 13, cd[5])

    # Eight diagonal obsidian/flint-tipped hunting spears leaning right-up!
    spear_xs = [8, 12, 16, 20, 24, 28, 32, 36]
    for idx, bx in enumerate(spear_xs):
        tx = bx + 3
        # Ash/yew spear shaft from lower trough (bx, 25) to upper neck (tx, 7)
        shaft_col = fw[4] if (idx % 2 == 0) else cd[5]
        c.line(bx, 25, tx, 7, shaft_col)
        c.line(bx + 1, 25, tx + 1, 7, wd[3])
        # Sinew hafting wrap + crimson feather tuft under spearhead
        c.rect(tx, 7, tx + 1, 8, ak[5])
        if idx % 2 == 0:
            c.px(tx - 1, 8, rd[4])
        # Leaf-shaped flaked obsidian / dark-chert spearhead (y=3..6)
        c.poly([(tx + 1, 3), (tx + 2, 5), (tx + 1, 7), (tx, 5)], kr[1])
        c.vline(tx + 1, 4, 6, kr[3])

    # Front A-frame upright cedar posts & rawhide corner bindings
    for px0 in (5, 40):
        c.rect(px0, 8, px0 + 2, 27, wd[1])
        c.vline(px0 + 1, 8, 26, cd[5])
        c.rect(px0, 12, px0 + 2, 14, ak[4])
        c.rect(px0, 22, px0 + 2, 24, ak[4])

    c.outline_silhouette(dw[0], 3, 1, 45, 29)
    c.shadow_under(5, 43, 28, 30, dw[0])

    # Razor obsidian spearhead specular glints AFTER outlining
    for bx in spear_xs:
        c.px(bx + 4, 4, gl[5])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-hnt-clb (3x2 = 48x32, Class B)
# Sturdy log weapon stand loaded with jawbone clubs, stone axes, and rawhide bucklers.
# ---------------------------------------------------------------------------
def make_hnt_clb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    st = R["stone"]
    fw = R["floorwood"]
    ch = R["cha"]
    rd = R["red"]
    ak = R["aka"]

    # Heavy log weapon stand frame (base sleeper y=23..26, upright end logs, notched middle bar y=13..15)
    c.rect(4, 23, 43, 26, wd[1])
    c.hline(5, 42, 23, cd[4])
    for px0 in (5, 40):
        c.rect(px0, 9, px0 + 2, 27, wd[1])
        c.vline(px0 + 1, 9, 26, cd[4])
    c.rect(5, 13, 41, 15, wd[2])
    c.hline(6, 40, 13, cd[5])

    # Left section (x=9..18): Two mammoth/bear jawbone war-clubs studded with serrated white molars!
    for jx in (10, 15):
        # Rawhide-wrapped handle bottom -> curved thick bone mandible club head at top
        c.vline(jx, 18, 24, ak[4])
        c.thick_line(jx, 18, jx + 2, 7, 1, cr[4])
        c.line(jx, 17, jx + 1, 6, cr[6])
        # Serrated molar teeth jutting out along right curve
        for ty in (7, 9, 11):
            c.px(jx + 3, ty, cr[6])
            c.px(jx + 3, ty + 1, cr[3])

    # Center section (x=20..30): Two heavy lashed stone war-axes resting upright
    for ax in (22, 28):
        c.vline(ax, 7, 24, fw[4])
        c.vline(ax + 1, 7, 24, wd[3])
        # Heavy wedge-chiseled granite axe blade
        c.poly([(ax - 3, 7), (ax + 2, 8), (ax + 2, 11), (ax - 3, 12)], st[3])
        c.vline(ax - 3, 7, 12, st[6])  # ground cutting edge
        c.rect(ax, 8, ax + 1, 11, rd[3])  # red sinew cross-lashing

    # Right foreground (x=30..42, y=12..27): Round stretched rawhide tribal buckler shield leaning against stand!
    c.ellipse(35.5, 20.0, 6.2, 6.8, ch[2])
    c.ellipse(35.5, 19.8, 5.2, 5.8, ch[5])
    c.ellipse(35.0, 19.5, 4.2, 4.8, ch[6])
    # Painted red-ochre war cross & carved central bone shield-boss
    c.hline(32, 39, 19, rd[3])
    c.vline(35, 15, 24, rd[3])
    c.ellipse(35.5, 19.5, 1.8, 1.8, cr[5])
    c.px(35, 19, cr[6])

    c.outline_silhouette(dw[0], 2, 4, 45, 29)
    c.shadow_under(4, 43, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-hnt-bow (2x3 = 32x48, Class A)
# Upright notched post holding curved yew bows and fur-trimmed feather arrow quivers.
# ---------------------------------------------------------------------------
def make_hnt_bow() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    cr = R["cream"]
    rd = R["red"]
    st = R["stone"]

    # Cross-timber & stone-weighted post base (y=39..44)
    c.rect(8, 41, 23, 43, wd[2])
    c.hline(9, 22, 41, cd[4])
    c.ellipse(12.0, 42.5, 2.5, 1.6, st[3])
    c.ellipse(19.5, 42.5, 2.5, 1.6, st[3])
    c.px(11, 42, st[5])

    # Central notched upright cedar weapon post + peg arms (x=14..17, y=6..42)
    c.rect(14, 6, 17, 42, wd[1])
    c.vline(15, 6, 41, cd[5])
    c.vline(16, 6, 41, wd[3])
    c.hline(15, 16, 6, cd[6])
    # Angled wooden pegs jutting left & right
    c.line(14, 13, 9, 10, cd[4])
    c.line(17, 15, 22, 12, cd[4])
    c.line(14, 27, 10, 24, cd[4])
    c.line(17, 26, 21, 23, cd[4])

    # Two curved golden-yew hunting bows hung on upper pegs!
    # Left yew bow (curving left x=5..12, y=8..28) + vertical taut sinew bowstring at x=12
    bow_L = [(12, 8), (8, 12), (5, 18), (8, 24), (12, 28)]
    for i in range(len(bow_L) - 1):
        c.line(bow_L[i][0], bow_L[i][1], bow_L[i + 1][0], bow_L[i + 1][1], fw[4])
        c.line(bow_L[i][0] + 1, bow_L[i][1], bow_L[i + 1][0] + 1, bow_L[i + 1][1], fw[2])
    c.vline(12, 9, 27, cr[5])  # taut sinew string
    c.rect(5, 17, 6, 19, rd[3])  # red leather bow grip

    # Right smaller recurve bow (x=19..26, y=10..27)
    bow_R = [(19, 10), (24, 14), (26, 19), (24, 24), (19, 27)]
    for i in range(len(bow_R) - 1):
        c.line(bow_R[i][0], bow_R[i][1], bow_R[i + 1][0], bow_R[i + 1][1], fw[3])
    c.vline(19, 11, 26, cr[4])

    # Fur-trimmed rawhide arrow quiver slung diagonally on lower-right peg (x=17..25, y=22..39)
    # Feather-fletched arrows bristling out top of quiver (y=18..24)
    for ax, ay in ((20, 18), (22, 17), (24, 19)):
        c.line(ax, ay + 6, ax + 1, ay, cd[5])
        c.px(ax + 1, ay, rd[4])
        c.px(ax + 2, ay + 1, cr[6])
    # Cylindrical rawhide quiver body + fluffy ivory fur trim collar
    c.poly([(18, 24), (24, 25), (22, 38), (17, 37)], ch[3])
    c.poly([(19, 25), (23, 25), (21, 37), (18, 36)], ch[5])
    c.rect(18, 23, 24, 25, cr[5])
    c.hline(19, 23, 23, cr[6])
    c.hline(18, 22, 31, rd[3])  # red-ochre quiver band

    # Second compact bone-tipped atlatl & spare quiver pouch on lower-left (x=8..13, y=25..37)
    c.rect(9, 26, 13, 36, ch[2])
    c.rect(10, 27, 12, 35, ch[4])
    c.hline(9, 13, 26, cr[5])
    c.vline(11, 21, 25, cr[6])  # carved bone atlatl spur hook

    c.outline_silhouette(dw[0], 3, 4, 28, 45)
    c.shadow_under(7, 24, 44, 46, dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-hnt-trp (3x2 = 48x32, Class B)
# Rigged deadfall log trap propped by notched trigger sticks and braided vine rope.
# ---------------------------------------------------------------------------
def make_hnt_trp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    md = R["midori"]
    sw = R["straw"]
    rd = R["red"]
    st = R["stone"]

    # Rear guide stakes & flat stone anvil plate underneath trap zone (y=18..28)
    c.ellipse(17.0, 25.0, 7.5, 2.8, st[2])
    c.ellipse(17.0, 24.5, 6.2, 2.0, st[4])
    c.vline(24, 11, 24, wd[2])
    c.vline(35, 13, 25, wd[2])

    # Figure-4 notched wooden deadfall trigger mechanism under raised left end of log!
    # Vertical post (x=14, y=13..25)
    c.vline(14, 13, 25, fw[4])
    c.vline(15, 13, 25, fw[2])
    # Angled diagonal trigger strut (x=14,y=13 -> x=20,y=19)
    c.line(14, 13, 20, 19, fw[5])
    # Horizontal notched bait bar (x=11..22, y=19) tipped with red raw meat bait!
    c.hline(11, 22, 19, cd[5])
    c.ellipse(22.0, 19.5, 1.8, 1.4, rd[3])
    c.px(22, 19, rd[5])

    # Taut braided vine trip-line tied from trigger bar to low front stake (x=20..30, y=20..26)
    c.line(20, 19, 29, 25, md[4])
    c.rect(29, 23, 30, 27, wd[3])
    c.px(29, 23, sw[5])

    # Massive rigged crushing deadfall log: raised high on left (x=6,y=7), resting grounded on right (x=42,y=22)
    c.poly([(7, 5), (43, 19), (41, 26), (5, 12)], wd[1])
    c.poly([(8, 6), (42, 19), (41, 24), (6, 11)], wd[3])
    c.line(8, 6, 42, 19, cd[4])  # sunlit top bark spine
    # Heavy stone weight lashed onto top of deadfall log for extra crushing force!
    c.ellipse(26.0, 14.5, 4.2, 2.5, st[3])
    c.ellipse(25.5, 14.0, 3.0, 1.6, st[5])
    c.line(24, 12, 23, 18, md[3])
    c.line(28, 13, 27, 19, md[4])

    # Raised front-left circular cut log end-grain face (cx=6.5, cy=9.0)
    c.ellipse(6.5, 9.0, 2.6, 3.6, cd[4])
    c.ellipse(6.5, 9.0, 1.6, 2.3, cd[6])
    c.px(6, 9, wd[3])

    # Front wooden guide stakes keeping falling log aligned
    c.rect(33, 15, 34, 27, wd[2])
    c.vline(33, 15, 26, cd[4])

    c.outline_silhouette(dw[0], 2, 3, 45, 29)
    c.shadow_under(8, 43, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-hnt-net (3x2 = 48x32, Class B)
# Weighted vine-mesh hunting net draped across low drying stakes with stone sinkers.
# ---------------------------------------------------------------------------
def make_hnt_net() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    md = R["midori"]
    st = R["stone"]
    cr = R["cream"]

    # Three low driven wooden drying stakes at x=6, x=23, x=40 (y=7..27)
    for sx in (6, 23, 40):
        c.rect(sx, 7, sx + 2, 27, wd[1])
        c.vline(sx + 1, 7, 26, cd[5])
        c.hline(sx, sx + 2, 7, cd[6])

    # Catenary upper headline cord sagging gracefully between the 3 stakes
    def top_y_at(x: int) -> int:
        if x <= 23:
            t = (x - 7) / 16.0
        else:
            t = (x - 24) / 16.0
        t = max(0.0, min(1.0, t))
        return int(round(8 + math.sin(t * math.pi) * 3.2))

    # Crisp open diamond vine-and-hemp mesh draped across x=7..40 down to y=25!
    for x in range(7, 41):
        ty = top_y_at(x)
        by = 24 + int(round(math.sin((x - 7) * 0.25) * 1.2))
        # Thick braided top headline rope
        c.px(x, ty, sw[5])
        c.px(x, ty + 1, md[3])
        # Bottom lead-line rope
        c.px(x, by, md[3])
        # Diagonal open diamond mesh cords (leaving transparent gaps inside diamonds so it reads as a true net!)
        for y in range(ty + 2, by):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                c.px(x, y, sw[5])  # knot intersection!
            elif d1:
                c.px(x, y, md[4])
            elif d2:
                c.px(x, y, sw[3])

    # Carved white bone toggle floats spaced along top headline
    for fx in (11, 18, 29, 36):
        fy = top_y_at(fx)
        c.rect(fx - 1, fy - 1, fx + 1, fy, cr[5])
        c.px(fx, fy - 1, cr[6])

    # Seven grooved grey river-stone sinker weights tied along bottom hem of net (y=24..28)
    for wx in (9, 14, 19, 24, 29, 34, 39):
        c.ellipse(wx, 26.2, 2.0, 1.6, st[2])
        c.px(wx - 1, 25, st[5])
        c.vline(wx, 25, 27, sw[4])  # binding wrap groove around stone sinker

    # Outline stakes and stone sinkers without clogging open diamond net holes:
    # Selective outer frame & ground contact shadow
    for sx in (5, 22, 39):
        c.vline(sx, 7, 27, dw[0])
        c.vline(sx + 3, 7, 27, dw[0])
        c.hline(sx + 1, sx + 2, 6, dw[0])
    c.shadow_under(5, 42, 28, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-hnt-bol (2x2 = 32x32, Class B)
# Low wooden crate displaying braided stone-weighted bolas and leather slings.
# ---------------------------------------------------------------------------
def make_hnt_bol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    st = R["stone"]
    ch = R["cha"]
    ak = R["aka"]
    cr = R["cream"]

    # Low open split-log crate filled with dry straw bedding (x=4..27, y=9..27)
    # Front plank elevation (y=17..26)
    c.rect(4, 17, 27, 26, wd[1])
    c.rect(5, 18, 26, 25, wd[3])
    c.hline(5, 26, 21, wd[1])  # plank seam
    c.hline(5, 26, 18, cd[4])
    # Corner cleats
    for cx0 in (5, 25):
        c.vline(cx0, 11, 26, wd[2])

    # 3/4 Open crate top interior padded with golden straw (x=5..26, y=9..17)
    c.rect(4, 9, 27, 17, wd[2])
    c.hline(5, 26, 9, cd[5])
    c.rect(6, 11, 25, 16, sw[2])
    for sx in range(7, 25, 2):
        c.px(sx, 12 + (sx % 3), sw[4])
        c.px(sx, 14, sw[3])

    # Left inside crate: 3-stone braided hunting bola!
    # Central knot at (12, 13) radiating to 3 grooved stone/rawhide bola weights
    knot_x, knot_y = 12, 13
    bola_balls = [(8, 12, st[4], st[6]), (11, 16, st[3], st[5]), (16, 12, ch[4], ch[6])]
    for bx, by, c_mid, c_hi in bola_balls:
        c.line(knot_x, knot_y, bx, by, cr[5])
        c.ellipse(bx, by, 2.0, 1.6, c_mid)
        c.px(bx - 1, by - 1, c_hi)
        c.px(bx, by, ak[4])  # rawhide equatorial strap
    c.px(knot_x, knot_y, ak[5])

    # Right side & draping over front crate edge: Braided leather projectile sling + smooth river shot stones!
    # Leather diamond pouch draping over front lip (x=19..23, y=15..21)
    c.poly([(19, 16), (23, 16), (24, 19), (21, 21), (18, 19)], ch[4])
    c.hline(20, 22, 17, ch[6])
    # Twin braided sling cords trailing up into crate & down front face
    c.line(19, 16, 18, 12, ak[5])
    c.line(23, 16, 24, 24, ak[5])
    c.px(24, 25, cr[5])  # finger loop knot
    # Cluster of 3 smooth grey river sling-stones in back-right corner of crate
    for rx, ry in ((21, 12), (23, 13), (22, 14)):
        c.ellipse(rx, ry, 1.5, 1.2, st[4])
        c.px(rx, ry - 1, st[6])

    c.outline_silhouette(dw[0], 2, 7, 29, 28)
    c.shadow_under(4, 28, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-hnt-but (3x2 = 48x32, Class B)
# Broad slab-trunk butchering table with flint cleavers and tied bone bundle.
# ---------------------------------------------------------------------------
def make_hnt_but() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    gl = R["glass"]
    rd = R["red"]
    rt = R["rooftile"]
    cr = R["cream"]
    ak = R["aka"]

    # Four thick notched stump legs under slab table (y=18..28)
    for lx in (6, 36):
        c.rect(lx, 18, lx + 5, 28, wd[1])
        c.rect(lx + 1, 19, lx + 3, 27, wd[3])
        c.vline(lx + 1, 19, 26, cd[3])

    # Massive hewn slab-trunk tabletop: rough bark front apron (y=16..20), broad 3/4 wood top (y=6..16)
    c.chamfer_rect(3, 15, 44, 20, 2, wd[1])
    c.rect(5, 16, 42, 19, wd[2])
    for bx in range(7, 41, 5):
        c.hline(bx, bx + 2, 18, wd[3])

    c.chamfer_rect(4, 6, 43, 16, 2, cd[4])
    c.chamfer_rect(5, 7, 42, 15, 1, cd[5])
    c.hline(6, 41, 6, cd[6])
    # Hewn wood grain & seasoned chop-block stain in center
    c.ellipse(22.0, 11.5, 6.5, 3.0, cd[3])
    c.ellipse(22.0, 11.5, 4.0, 1.8, rt[2])
    for lx in (15, 20, 25):
        c.line(lx, 10, lx + 2, 13, wd[3])

    # Left side of slab: Heavy chipped obsidian/flint meat cleaver + bone-handled skinning knife
    c.poly([(8, 9), (14, 8), (15, 12), (9, 13)], kr[1])
    c.hline(9, 13, 12, kr[4])  # sharp chipped cutting edge
    c.line(14, 10, 17, 10, ak[4])  # rawhide handle wrap
    # Second smaller flint blade below it
    c.poly([(10, 14), (14, 14), (13, 15), (9, 15)], kr[2])

    # Center of slab: Freshly butchered red-meat rib roast cut
    c.ellipse(22.5, 11.0, 4.2, 2.4, rd[2])
    c.ellipse(22.5, 10.6, 3.4, 1.8, rd[4])
    c.px(21, 10, cr[6])  # white rib bone end
    c.px(24, 11, cr[5])

    # Right side of slab: Tied bundle of cleaned bleached marrow bones (x=29..40, y=8..14)
    for by in (9, 11, 13):
        c.hline(30, 39, by, cr[5] if by != 13 else cr[4])
        # Knuckle condyle knobs at both ends of bones
        c.px(29, by, cr[6])
        c.px(29, by - 1, cr[4])
        c.px(40, by, cr[5])
    # Crossed red-rawhide binding cord cinching bone bundle waist
    c.vline(34, 8, 14, rd[3])
    c.vline(35, 8, 14, ak[5])

    c.outline_silhouette(dw[0], 2, 4, 45, 29)
    c.shadow_under(5, 42, 28, 30, dw[0])
    c.px(11, 10, gl[5])  # flint cleaver sheen AFTER outline
    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-hnt-crg (3x2 = 48x32, Class B)
# Pair of long carrying poles laced with rawhide straps resting across stump supports.
# ---------------------------------------------------------------------------
def make_hnt_crg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    ak = R["aka"]
    cr = R["cream"]

    # Left and right notched oak stump trestle supports (x=7..12 and x=35..40, y=13..27)
    for sx in (7, 35):
        c.poly([(sx - 1, 27), (sx, 14), (sx + 5, 14), (sx + 6, 27)], wd[1])
        c.rect(sx + 1, 15, sx + 4, 26, wd[2])
        c.vline(sx + 1, 15, 26, cd[3])
        c.vline(sx + 3, 16, 26, wd[1])

    # Rear parallel debarked carrying pole (x=2..45, y=9..11)
    c.hline(2, 45, 9, cd[6])
    c.hline(2, 45, 10, cd[4])
    c.hline(2, 45, 11, wd[2])

    # Woven rawhide & tanned-leather strap hammock webbing laced between the two poles (x=11..36, y=11..18)
    c.rect(12, 11, 35, 17, ch[2])
    for x in range(12, 36):
        for y in range(11, 18):
            # Criss-cross wide rawhide strap lattice
            s1 = ((x + y) % 4) in (0, 1)
            s2 = ((x - y) % 4) in (0, 1)
            if s1 and s2:
                c.px(x, y, ch[5])
            elif s1:
                c.px(x, y, ch[4])
            elif s2:
                c.px(x, y, ak[4])
            else:
                c.px(x, y, dw[1])  # gap shadow under strap mesh

    # Coiled sinew tie-down rope & bone toggle resting on middle of webbing
    c.ellipse(23.5, 14.0, 3.5, 1.8, cr[4])
    c.ellipse(23.5, 13.8, 2.2, 1.0, ch[3])
    c.hline(22, 25, 13, cr[6])

    # Front parallel debarked carrying pole (x=2..45, y=17..19)
    c.hline(2, 45, 17, cd[6])
    c.hline(2, 45, 18, cd[4])
    c.hline(2, 45, 19, wd[2])

    # Rawhide wrapping loops along both poles where webbing attaches
    for wx in range(13, 36, 4):
        c.vline(wx, 9, 11, ak[5])
        c.vline(wx, 17, 19, ak[5])
    # Grip leather wraps near all 4 protruding handle ends
    for gx in (4, 42):
        c.rect(gx, 9, gx + 1, 10, ak[3])
        c.rect(gx, 17, gx + 1, 18, ak[3])

    c.outline_silhouette(dw[0], 1, 7, 46, 28)
    c.shadow_under(5, 42, 28, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-hnt-lur (2x2 = 32x32, Class B)
# Carved wooden waterfowl decoy and bundled bone whistles on a mossy rock.
# ---------------------------------------------------------------------------
def make_hnt_lur() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    st = R["stone"]
    fl = R["flagstone"]
    ms = R["moss"]
    md = R["midori"]
    fw = R["floorwood"]
    tl = R["teal"]
    yl = R["yellow"]
    cr = R["cream"]
    rd = R["red"]

    # Broad flat-topped creek boulder covered in lush moss patches (x=3..28, y=13..27)
    c.poly([(5, 17), (26, 17), (28, 23), (23, 27), (8, 27), (3, 23)], st[1])
    c.poly([(6, 17), (25, 17), (26, 22), (22, 26), (9, 26), (5, 22)], fl[2])
    # 3/4 Top plane of boulder (y=12..19)
    c.ellipse(15.5, 16.0, 11.2, 4.5, st[3])
    c.ellipse(15.2, 15.6, 9.8, 3.6, st[4])
    # Clustered green moss blankets hugging left & front-right rock crevices
    c.ellipse(8.5, 19.5, 3.8, 2.4, ms[2])
    c.ellipse(8.2, 19.0, 2.8, 1.6, ms[4])
    c.px(7, 18, md[5])
    c.ellipse(22.5, 22.0, 3.2, 2.0, ms[2])
    c.hline(21, 24, 21, ms[4])

    # Left-top of boulder: Hand-carved wooden duck/waterfowl hunting decoy (x=7..18, y=6..16)
    # Plump carved cedar duck body + upturned tail
    c.ellipse(12.5, 13.0, 4.5, 2.4, fw[2])
    c.ellipse(12.5, 12.5, 4.0, 2.0, fw[4])
    c.poly([(15, 12), (18, 10), (17, 14)], fw[3])  # carved tail feathers
    # Painted iridescent teal wing speculum stripe + reed neck wrap
    c.hline(11, 15, 12, tl[4])
    c.hline(12, 15, 13, tl[2])
    # Upright duck neck, rounded head, eye dot & flat yellow-ochre bill facing left!
    c.rect(9, 8, 10, 12, fw[4])
    c.ellipse(9.5, 7.5, 2.0, 1.6, tl[3])
    c.px(9, 7, cr[6])  # painted decoy eye
    c.hline(6, 7, 8, yl[4])  # duck bill
    c.hline(9, 10, 10, cr[5])  # white neck ring

    # Right-top of boulder: Bundled trio of carved hollow bird-bone lure whistles (x=18..25, y=12..18)
    for idx, wy in enumerate((14, 16, 17)):
        c.hline(19, 25 - idx, wy, cr[5] if idx != 2 else cr[4])
        c.px(19, wy, cr[6])
        c.px(21, wy, dw[0])  # carved whistle fipple sound-notch!
    # Crimson leather lanyard binding the 3 bone whistles together
    c.vline(22, 14, 17, rd[4])
    c.line(22, 17, 25, 20, rd[3])

    c.outline_silhouette(dw[0], 2, 5, 29, 29)
    c.shadow_under(5, 26, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-hnt-dog (2x2 = 32x32, Class B)
# Small bark-roofed lean-to shelter padded with straw and chewed mammoth knucklebone.
# ---------------------------------------------------------------------------
def make_hnt_dog() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    cr = R["cream"]
    st = R["stone"]
    gl = R["glass"]

    # Cozy golden straw bedding nest spilling out of shelter floor (x=7..25, y=18..26)
    c.ellipse(16.0, 22.5, 9.2, 4.0, sw[2])
    c.ellipse(16.0, 22.0, 8.0, 3.2, sw[4])
    for sx in range(9, 23, 2):
        c.px(sx, 23 + (sx % 2), yl[4])
        c.px(sx + 1, 21, sw[5])

    # Dark sheltered interior cave under the bark A-frame roof (x=9..21, y=11..20)
    c.poly([(15, 9), (22, 18), (9, 18)], dw[0])
    c.ellipse(15.5, 19.5, 5.5, 2.0, yl[3])  # deep straw inside

    # Pitched bark-slab A-frame / lean-to roof sloping back & sides in 3/4 view!
    # Left sunlit bark roof slope (ridge x=14..18,y=5 -> left eaves x=4..10,y=21)
    c.poly([(13, 5), (19, 5), (11, 22), (4, 20)], wd[2])
    c.poly([(13, 6), (18, 6), (10, 21), (5, 19)], cd[3])
    # Overlapping bark shingle courses & warm hide weather-flap draped over ridge
    for by in (10, 14, 18):
        c.line(6, by, 14, by - 3, wd[1])
        c.line(6, by - 1, 14, by - 4, cd[4])
    # Right bark roof cheek (ridge x=18,y=5 -> right eaves x=26,y=20)
    c.poly([(18, 5), (20, 6), (27, 20), (24, 22)], wd[1])
    c.line(18, 6, 25, 20, wd[3])

    # Patch of warm tawny fur hide lashed over top ridgepole for rainproofing
    c.poly([(11, 6), (20, 6), (22, 11), (16, 10), (9, 12)], ch[4])
    c.hline(12, 19, 6, ch[6])
    # Protruding ridgepole end & front branch uprights
    c.rect(15, 5, 17, 7, cd[5])
    c.vline(10, 13, 24, wd[2])
    c.vline(23, 14, 24, wd[2])

    # Chewed bleached mammoth knucklebone lying on straw threshold at front-center (x=12..19, y=23..26)
    c.hline(13, 18, 24, cr[5])
    c.hline(13, 18, 25, cr[3])
    # Twin rounded condyle knobs at both ends of bone
    c.rect(11, 23, 12, 25, cr[6])
    c.px(12, 26, cr[4])
    c.rect(19, 24, 20, 26, cr[5])
    c.px(19, 23, cr[6])

    # Small hollowed river-stone dog water bowl at front-right (cx=25.5, cy=24.5)
    c.ellipse(25.5, 25.0, 3.0, 2.0, st[2])
    c.ellipse(25.5, 24.3, 2.6, 1.5, st[4])
    c.ellipse(25.5, 24.3, 1.6, 0.9, gl[4])  # clean water glint

    c.outline_silhouette(dw[0], 2, 3, 29, 28)
    c.shadow_under(5, 28, 27, 29, dw[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-hnt-spr", 3, 2, "Class B", make_hnt_spr),
    ("ph-w01-hnt-clb", 3, 2, "Class B", make_hnt_clb),
    ("ph-w01-hnt-bow", 2, 3, "Class A", make_hnt_bow),
    ("ph-w01-hnt-trp", 3, 2, "Class B", make_hnt_trp),
    ("ph-w01-hnt-net", 3, 2, "Class B", make_hnt_net),
    ("ph-w01-hnt-bol", 2, 2, "Class B", make_hnt_bol),
    ("ph-w01-hnt-but", 3, 2, "Class B", make_hnt_but),
    ("ph-w01-hnt-crg", 3, 2, "Class B", make_hnt_crg),
    ("ph-w01-hnt-lur", 2, 2, "Class B", make_hnt_lur),
    ("ph-w01-hnt-dog", 2, 2, "Class B", make_hnt_dog),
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
    cell_w, cell_h = 320, 356
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 24, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Prehistoric Tribal Village - Batch ph01_b06 Hunter Weapon Racks, Traps, Nets & Gear (4x QA | prehistoric.json)",
        fill=(240, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 36, 255),
            outline=(78, 66, 74, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 62, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 70, 82, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 70, 82, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 98, 104, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 48, 255), outline=(118, 102, 108, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(182, 166, 160, 255))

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

    verify_against_catalog("ph01_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
