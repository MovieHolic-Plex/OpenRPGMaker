#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b02.

Slug: ph01_tribal_village_craft / Batch: ph01_b02
Title: 흑요석 타제석기·골각기·석부 공방 (10)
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
# 1. ph-w01-knp-bnk (3x2 = 48x32, Class B)
# Sturdy flat boulder anvil surrounded by glossy dark obsidian flakes and antler billets.
# ---------------------------------------------------------------------------
def make_knp_bnk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    gl = R["glass"]
    cr = R["cream"]
    ch = R["cha"]
    ak = R["aka"]

    # Spread rawhide chip-catcher apron under the boulder anvil (x=4..43, y=15..28)
    c.poly([(7, 15), (40, 15), (44, 24), (38, 28), (9, 28), (4, 23)], ch[2])
    c.poly([(8, 16), (39, 16), (42, 23), (37, 27), (10, 27), (6, 23)], ch[4])

    # Scattered sharp glossy obsidian flakes on rawhide apron (left & right)
    flakes = [(8, 22), (11, 25), (14, 26), (34, 25), (38, 23), (36, 19), (9, 19)]
    for fx, fy in flakes:
        c.rect(fx, fy, fx + 2, fy + 1, kr[1])
        c.px(fx, fy, kr[5])
        c.px(fx + 2, fy + 1, kr[0])

    # Central heavy boulder anvil (front rock elevation y=14..24, 3/4 flat top y=6..15)
    c.poly([(14, 14), (33, 14), (35, 21), (30, 25), (17, 25), (12, 21)], st[1])
    c.poly([(15, 14), (32, 14), (33, 20), (29, 24), (18, 24), (14, 20)], fl[2])
    # Faceted boulder chiseled cracks on front face
    c.line(19, 16, 21, 23, st[1])
    c.line(27, 16, 26, 23, st[1])
    c.vline(16, 16, 21, st[3])

    # 3/4 Top striking surface of boulder anvil
    c.ellipse(23.5, 11.0, 9.5, 4.8, st[3])
    c.ellipse(23.2, 10.6, 8.2, 3.8, st[4])
    c.hline(17, 28, 8, st[6])
    # Pecked striking marks in center
    for px, py in ((22, 11), (24, 12), (25, 10)):
        c.px(px, py, fl[2])

    # Glossy fractured obsidian core sitting on left-center of boulder top
    c.poly([(17, 10), (22, 8), (24, 11), (21, 13), (17, 12)], kr[1])
    c.line(18, 9, 21, 9, kr[4])
    c.line(19, 11, 22, 11, gl[4])  # conchoidal glassy ripple

    # Stag-antler billet hammer & bone pressure flaker on right side of anvil & hide
    c.thick_line(26, 10, 32, 13, 1, cr[4])
    c.px(26, 9, cr[6])
    c.px(32, 13, ak[4])  # rawhide grip wrap
    # Second smaller antler tine flaker on right hide
    c.line(33, 21, 39, 17, cr[5])
    c.px(33, 22, cr[3])

    # Round river hammerstone on front-left of hide
    c.ellipse(13.5, 22.0, 2.5, 1.8, st[2])
    c.px(13, 21, st[5])

    c.outline_silhouette(kr[0], 2, 4, 45, 29)
    c.shadow_under(6, 41, 29, 30, dw[0])
    # Specular obsidian highlights AFTER outlining
    c.px(20, 9, gl[6])
    c.px(9, 22, gl[5])
    c.px(38, 23, gl[5])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-knp-grn (3x2 = 48x32, Class B)
# Grooved sandstone grinding block set in packed earth with water gourd and stone axe.
# ---------------------------------------------------------------------------
def make_knp_grn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    sl = R["soil"]
    ak = R["aka"]
    yl = R["yellow"]
    md = R["midori"]
    fw = R["floorwood"]
    sw = R["straw"]
    gl = R["glass"]
    st = R["stone"]

    # Packed earth bed anchoring the grinding stone (x=4..43, y=14..27)
    c.ellipse(23.5, 21.0, 19.5, 6.8, sl[1])
    c.ellipse(23.5, 20.2, 18.0, 5.8, sl[2])
    for sx, sy in ((8, 22), (13, 25), (34, 25), (39, 21), (7, 19)):
        c.px(sx, sy, st[3])  # embedded pebbles

    # Thick grooved ochre-sandstone grinding slab (x=9..33, y=7..23)
    # Front vertical sandstone thickness (y=17..23)
    c.poly([(9, 16), (33, 16), (34, 21), (31, 23), (11, 23), (8, 20)], ak[2])
    c.poly([(10, 17), (32, 17), (32, 21), (11, 21)], ak[4])
    c.hline(11, 31, 22, ak[2])
    # 3/4 Top plane of sandstone slab (y=7..17)
    c.poly([(11, 7), (31, 7), (34, 12), (33, 17), (9, 17), (8, 12)], ak[5])
    c.poly([(12, 8), (30, 8), (32, 12), (31, 16), (11, 16), (10, 12)], yl[3])
    c.hline(12, 30, 8, yl[5])

    # Three deep wet concave polishing grooves carved longitudinally
    for gy in (10, 13, 15):
        c.hline(13, 29, gy, ak[2])
        c.hline(14, 28, gy + 1, ak[3])
        # Wet water film reflection inside grinding channels
        c.px(16, gy, gl[4])
        c.px(25, gy, gl[5])

    # Half-polished greenstone/jadeite stone axe head resting diagonally across center groove
    c.poly([(19, 10), (24, 9), (25, 13), (20, 14)], md[2])
    c.poly([(20, 10), (23, 10), (24, 12), (20, 13)], md[4])
    c.line(19, 10, 19, 13, md[6])  # ground razor bevel edge!

    # Bottleneck dried calabash water gourd sitting on right packed earth (x=35..42, y=10..22)
    c.ellipse(38.0, 18.5, 3.8, 3.4, fw[2])
    c.ellipse(37.8, 18.0, 3.0, 2.6, fw[4])
    c.ellipse(38.0, 13.5, 2.2, 2.0, fw[3])
    c.px(37, 13, fw[5])
    c.px(37, 17, fw[5])
    # Straw cord waist wrap & dark open spout
    c.hline(36, 40, 15, sw[4])
    c.rect(37, 10, 39, 11, dw[1])
    c.px(38, 10, gl[4])  # water rim

    c.outline_silhouette(dw[0], 3, 5, 44, 29)
    c.shadow_under(6, 42, 28, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-knp-crt (2x2 = 32x32, Class B)
# Woven willow crate overflowing with nodular grey chert and black obsidian cores.
# ---------------------------------------------------------------------------
def make_knp_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    cn = R["concrete"]
    kr = R["kuro"]
    gl = R["glass"]
    cr = R["cream"]

    # Sturdy square-ish woven willow crate (front face y=14..27, side stakes x=5..26)
    c.rect(5, 13, 26, 27, wd[1])
    for y in range(14, 27):
        for x in range(6, 26):
            band = (y - 14) % 2
            stake = (x in (6, 11, 16, 20, 25))
            if stake:
                col = wd[3] if x < 18 else wd[2]
            else:
                if band == 0:
                    col = cd[4] if ((x // 3) % 2 == 0) else sw[3]
                else:
                    col = wd[3] if ((x // 3) % 2 == 1) else sw[2]
                if x > 21:
                    col = wd[2]
            c.px(x, y, col)

    # Thick braided willow rim around 3/4 top opening (y=10..14)
    c.chamfer_rect(4, 10, 27, 14, 2, wd[2])
    c.chamfer_rect(5, 10, 26, 13, 2, sw[3])
    c.hline(7, 24, 14, sw[4])

    # Overflowing pile of nodular grey chert & glossy black obsidian cores (y=5..13)
    # Grey chert nodules with pale chalky cortex
    nodules_chert = [(9.5, 10.5, 3.2, 2.4), (16.0, 8.2, 3.5, 2.5), (22.0, 10.8, 3.0, 2.2), (13.0, 11.5, 2.8, 2.0)]
    for cx, cy, rx, ry in nodules_chert:
        c.ellipse(cx, cy, rx, ry, cn[2])
        c.ellipse(cx - 0.5, cy - 0.4, rx - 0.8, ry - 0.6, cn[4])
        c.px(int(cx - 1), int(cy - 1), cr[5])  # chalky limestone cortex

    # Jet-dark fractured obsidian cores nestled among chert
    nodules_obs = [(12.5, 9.0, 2.8, 2.2), (19.5, 9.5, 3.2, 2.5), (16.0, 11.2, 2.8, 2.0), (8.0, 11.8, 2.0, 1.5)]
    for cx, cy, rx, ry in nodules_obs:
        c.ellipse(cx, cy, rx, ry, kr[0])
        c.ellipse(cx - 0.4, cy - 0.4, rx - 0.7, ry - 0.6, kr[2])

    c.outline_silhouette(dw[0], 2, 4, 29, 29)
    c.shadow_under(5, 27, 28, 30, dw[0])

    # Sharp obsidian glass fracture highlights AFTER outlining
    for hx, hy in ((12, 8), (19, 8), (20, 9), (15, 11)):
        c.px(hx, hy, gl[5])
        c.px(hx + 1, hy, kr[5])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-knp-drl (2x2 = 32x32, Class B)
# Wooden bow-drill jig anchored over slate slabs for boring stone axe sockets.
# ---------------------------------------------------------------------------
def make_knp_drl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    pv = R["pavement"]
    st = R["stone"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    yl = R["yellow"]
    ak = R["aka"]

    # Layered dark slate workbase slabs (y=19..27)
    c.chamfer_rect(4, 20, 27, 27, 2, pv[1])
    c.chamfer_rect(5, 19, 26, 25, 2, pv[3])
    c.hline(7, 24, 19, pv[5])
    c.hline(6, 25, 26, pv[0])

    # Clamped granite stone-axe head on slate slab being socket-bored (x=11..20, y=19..24)
    c.poly([(11, 21), (19, 20), (21, 23), (12, 24)], st[2])
    c.poly([(12, 21), (18, 20), (19, 22), (12, 23)], st[5])
    # Bored socket pit + ring of pale quartz sand abrasive dust
    c.rect(14, 21, 17, 22, yl[4])
    c.rect(15, 21, 16, 22, pv[0])

    # Twin wooden jig uprights + rawhide lashing + top stone-socket cap (y=5..24)
    for ux in (7, 23):
        c.rect(ux, 7, ux + 2, 23, wd[1])
        c.vline(ux + 1, 7, 22, cd[4])
        c.hline(ux, ux + 2, 22, ak[4])
    # Top guide crossbar beam (x=6..26, y=6..8)
    c.rect(6, 6, 26, 8, wd[2])
    c.hline(6, 26, 6, cd[5])
    # Soapstone top hand/bearing cap block over spindle
    c.rect(13, 4, 18, 7, st[4])
    c.hline(14, 17, 4, st[6])

    # Vertical hardwood drill spindle shaft (x=15..16, y=7..21)
    c.vline(15, 7, 21, cd[5])
    c.vline(16, 7, 21, wd[3])

    # Curved willow drill-bow & taut twisted sinew string wrapped around spindle (y=12..17)
    # Bow arc across x=3..28
    bow_pts = [(3, 16), (7, 13), (15, 12), (24, 13), (28, 16)]
    for i in range(len(bow_pts) - 1):
        c.line(bow_pts[i][0], bow_pts[i][1], bow_pts[i + 1][0], bow_pts[i + 1][1], fw[4])
        c.line(bow_pts[i][0], bow_pts[i][1] + 1, bow_pts[i + 1][0], bow_pts[i + 1][1] + 1, fw[2])
    # Taut pale sinew string & spindle coil
    c.hline(4, 27, 16, cr[5])
    c.rect(15, 14, 16, 16, cr[6])

    c.outline_silhouette(dw[0], 1, 2, 30, 29)
    c.shadow_under(4, 27, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-knp-bnd (3x2 = 48x32, Class B)
# Notched log bench holding unfinished stone adzes, wet sinew strips, and resin pot.
# ---------------------------------------------------------------------------
def make_knp_bnd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    kr = R["kuro"]
    ak = R["aka"]
    kn = R["kinari"]
    rt = R["rooftile"]
    ap = R["asphalt"]
    fw = R["floorwood"]

    # Chunky cross-log bench legs (y=19..28)
    for lx in (7, 34):
        c.rect(lx, 19, lx + 6, 28, wd[1])
        c.rect(lx + 1, 19, lx + 4, 27, wd[3])
        c.vline(lx + 2, 20, 27, cd[3])

    # Split half-log workbench body: rough bark front face (y=15..22), flat split-cedar top (y=8..15)
    c.chamfer_rect(4, 14, 43, 22, 2, wd[1])
    c.rect(5, 15, 42, 21, wd[2])
    for bx in range(6, 42, 4):
        c.hline(bx, bx + 2, 18, wd[3])
        c.hline(bx + 1, bx + 3, 20, dw[2])

    # Flat split-wood 3/4 top plane with hafting V-notches
    c.chamfer_rect(5, 8, 42, 15, 1, cd[4])
    c.hline(6, 41, 8, cd[6])
    c.hline(6, 41, 11, cd[5])
    # End-grain semicircles on left & right ends
    c.vline(5, 9, 14, cd[5])
    c.vline(42, 9, 14, cd[3])
    # Carved V-notches cradling axe handles
    for nx in (13, 23):
        c.rect(nx, 13, nx + 2, 15, wd[1])

    # Left-center: Two stone adzes being hafted onto wooden handles
    # Adze 1 (x=10..17)
    c.line(13, 7, 15, 18, fw[4])
    c.line(14, 7, 16, 18, fw[2])
    c.poly([(9, 9), (14, 8), (14, 11), (9, 12)], st[4])
    c.vline(9, 9, 12, st[6])
    c.rect(13, 9, 15, 11, ak[4])  # wet rawhide sinew cross-binding

    # Adze 2 (obsidian blade, x=20..27)
    c.line(23, 7, 24, 18, cd[5])
    c.line(24, 7, 25, 18, wd[3])
    c.poly([(19, 9), (24, 8), (24, 11), (19, 11)], kr[1])
    c.px(20, 9, kr[5])
    c.rect(23, 9, 25, 11, ak[5])

    # Center-right: Coiled bundle of wet pale sinew strips (x=28..33, y=10..14)
    c.ellipse(30.5, 11.8, 2.8, 1.8, kn[2])
    c.ellipse(30.5, 11.5, 2.0, 1.1, kn[5])
    c.line(32, 13, 34, 16, kn[4])  # trailing sinew strand

    # Right end: Small terracotta resin pot filled with glossy dark pine pitch (x=35..40, y=8..14)
    c.ellipse(37.5, 12.2, 2.8, 2.0, rt[2])
    c.ellipse(37.5, 11.0, 2.6, 1.6, rt[4])
    c.ellipse(37.5, 10.6, 1.8, 1.0, ap[0])  # black pine tar
    c.px(37, 10, fw[4])  # amber sheen + applicator stick
    c.line(38, 10, 41, 6, cd[5])

    c.outline_silhouette(dw[0], 2, 4, 45, 29)
    c.shadow_under(5, 42, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-knp-ant (2x2 = 32x32, Class B)
# Low chopping stump littered with split stag antlers, bone needles, and scraping flints.
# ---------------------------------------------------------------------------
def make_knp_ant() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    ak = R["aka"]
    kr = R["kuro"]
    gl = R["glass"]

    # Flared root base of chopping stump (y=21..28)
    c.poly([(4, 27), (8, 20), (23, 20), (27, 27), (22, 28), (16, 27), (9, 28)], wd[1])
    # Cylindrical oak bark trunk (x=7..24, y=11..26)
    c.rect(7, 11, 24, 26, wd[2])
    for vx, col in ((8, wd[3]), (10, cd[3]), (12, wd[1]), (15, wd[3]), (18, wd[1]), (21, wd[2]), (23, dw[2])):
        c.vline(vx, 12, 26, col)
    # Flared root highlights
    c.line(8, 23, 5, 27, wd[3])
    c.line(23, 23, 26, 27, wd[2])

    # 3/4 Cut wood top plane with concentric growth rings & chop scars (cx=15.5, cy=10.5)
    c.ellipse(15.5, 10.8, 8.8, 4.2, cd[3])
    c.ellipse(15.5, 10.5, 7.8, 3.6, cd[5])
    c.ellipse(15.5, 10.5, 5.2, 2.3, cd[4])
    c.ellipse(15.5, 10.5, 2.5, 1.1, cd[6])
    c.line(12, 10, 16, 11, wd[2])  # old chop scar

    # Split branching stag antler resting across stump top (x=8..22, y=6..12)
    c.thick_line(9, 11, 18, 8, 1, cr[4])
    c.line(14, 9, 12, 5, cr[6])   # upper tine 1
    c.line(17, 8, 19, 4, cr[5])   # upper tine 2
    c.line(18, 8, 22, 9, cr[5])   # split beam showing marrow core
    c.hline(17, 21, 9, ak[4])     # reddish spongy antler marrow inside split!

    # Fine carved white bone sewing needles on front-left of stump top
    c.hline(10, 14, 12, cr[6])
    c.hline(11, 15, 13, cr[5])

    # Chipped black flint burin / scraper tool on right of stump top
    c.poly([(19, 11), (22, 10), (23, 12), (19, 13)], kr[1])

    # Scattered bone shavings on ground around roots
    for sx, sy in ((5, 25), (12, 28), (20, 28), (26, 25)):
        c.px(sx, sy, cr[5])

    c.outline_silhouette(dw[0], 2, 3, 29, 29)
    c.shadow_under(5, 26, 28, 30, dw[0])
    c.px(20, 11, gl[5])  # flint sheen AFTER outline
    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-knp-kil (3x3 = 48x48, Class A)
# Domed red-clay pit kiln venting faint embers with stacked terracotta pots beside it.
# ---------------------------------------------------------------------------
def make_knp_kil() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    rt = R["rooftile"]
    ak = R["aka"]
    rd = R["red"]
    og = R["orange"]
    st = R["stone"]
    sl = R["soil"]

    # Earthen ash apron & river-cobble ring base around kiln (x=3..35, y=28..43)
    c.ellipse(19.0, 35.5, 15.5, 7.5, sl[1])
    c.ellipse(19.0, 34.8, 14.5, 6.8, sl[2])

    # Beehive domed red-clay kiln body (cx=19, base y=36, crown y=9)
    for y in range(10, 36):
        t = (y - 10) / 25.0
        # Dome profile: wider toward bottom
        hw = int(round(5.5 + math.sin(t * 0.55 * math.pi) * 8.5))
        x0 = 19 - hw
        x1 = 19 + hw
        for x in range(x0, x1 + 1):
            nx = (x - 19.0) / max(hw, 1)
            # Top-left warm sunlight on hand-packed red clay courses
            if nx < -0.45:
                col = ak[4]
            elif nx < 0.05:
                col = ak[6] if y < 20 else ak[5]
            elif nx < 0.50:
                col = rt[3]
            else:
                col = rt[1]
            # Hand-coiled clay horizontal course lines & heat cracks
            if y % 5 == 0 and abs(nx) < 0.7:
                col = ak[3] if nx < 0 else rt[2]
            c.px(x, y, col)

    # Top smoke/ember vent collar (3/4 ellipse at cx=19, cy=10.5)
    c.ellipse(19.0, 10.5, 5.2, 2.4, ak[3])
    c.ellipse(19.0, 10.2, 3.6, 1.5, dw[1])  # dark flue opening

    # Stone cobble buttress ring around kiln base
    for sx in (6, 10, 28, 31):
        c.ellipse(sx, 35.0, 2.6, 2.0, st[2])
        c.px(sx - 1, 34, st[4])

    # Arched front stoke-hole mouth (cx=19, y=26..36) + soot halo above arch
    c.ellipse(19.0, 27.0, 5.5, 3.5, dw[2])  # soot smudge
    c.ellipse(19.0, 31.0, 5.2, 4.8, st[2])  # stone arch lintel
    c.rect(15, 30, 23, 36, dw[0])           # interior fire chamber
    c.ellipse(19.0, 30.0, 4.0, 3.0, dw[0])

    # Stacked finished comb-pattern (빗살무늬) terracotta pots on right (x=33..44, y=24..42)
    pots = [(37.0, 36.0, 4.5, 5.5), (41.0, 32.0, 3.8, 4.8), (35.5, 29.0, 3.5, 4.2)]
    for px, py, rx, ry in pots:
        c.ellipse(px, py, rx, ry, rt[2])
        c.ellipse(px - 0.5, py - 0.5, rx - 0.8, ry - 0.8, rt[4])
        # 3/4 pot mouth rim
        c.ellipse(px, py - ry + 1.2, rx * 0.78, 1.5, ak[5])
        c.ellipse(px, py - ry + 1.2, rx * 0.52, 0.9, rt[1])
        # Comb-pattern chevron incisions across belly
        for cx_off in (-2, 0, 2):
            c.px(int(px + cx_off), int(py), rt[1])
            c.px(int(px + cx_off - 1), int(py - 1), ak[6])

    c.outline_silhouette(dw[0], 2, 5, 46, 44)
    c.shadow_under(5, 44, 43, 45, dw[0])

    # Glowing kiln embers & rising sparks drawn AFTER outlining!
    # Stoke-mouth ember bed
    c.ellipse(19.0, 34.2, 3.5, 1.6, rd[3])
    c.ellipse(19.0, 34.0, 2.4, 1.0, og[4])
    c.px(18, 34, rt[6])
    c.px(20, 33, og[5])
    c.px(16, 32, rd[4])
    # Top flue faint ember glow & floating sparks
    c.hline(18, 20, 10, rd[3])
    c.px(19, 10, og[4])
    c.px(18, 7, og[4])
    c.px(21, 5, og[5])
    c.px(17, 4, rd[4])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-knp-pot (3x1 = 48x16, Class B)
# Row of four wet ochre pointed-bottom clay vessels drying on a bark plank.
# ---------------------------------------------------------------------------
def make_knp_pot() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sl = R["soil"]
    ak = R["aka"]
    rt = R["rooftile"]
    st = R["stone"]

    # Flat rough bark drying plank resting on small stone chocks (x=2..45, y=9..14)
    for sx in (7, 23, 39):
        c.rect(sx, 12, sx + 3, 14, st[2])
        c.px(sx + 1, 13, st[4])
    c.chamfer_rect(2, 9, 45, 13, 1, wd[1])
    c.rect(3, 9, 44, 11, cd[3])
    c.hline(4, 43, 9, cd[4])
    # Straw rings cushioning pointed pot bases
    for cx in (9, 19, 29, 39):
        c.hline(cx - 2, cx + 2, 10, R["straw"][3])

    # Four pointed-bottom comb-patterned (빗살무늬) pots drying from damp clay (left) to warm ochre (right)
    pot_specs = [
        (9, sl[1], sl[3], sl[4]),    # freshly shaped wet dark clay
        (19, ak[2], ak[4], ak[5]),   # leather-hard damp ochre
        (29, rt[2], rt[4], ak[6]),   # sun-drying warm terracotta
        (39, rt[3], ak[5], ak[7]),   # bone-dry pale ochre ready for kiln
    ]
    for cx, c_dark, c_mid, c_lit in pot_specs:
        # Pointed V-egg Neolithic vessel body (y=3..11)
        c.poly([(cx - 3, 3), (cx + 3, 3), (cx + 3, 7), (cx, 11), (cx - 3, 7)], c_dark)
        c.poly([(cx - 2, 3), (cx + 2, 3), (cx + 2, 7), (cx, 10), (cx - 2, 7)], c_mid)
        c.vline(cx - 2, 4, 7, c_lit)
        # 3/4 Open circular rim at top (y=2..4)
        c.hline(cx - 2, cx + 2, 2, c_lit)
        c.hline(cx - 1, cx + 1, 3, dw[1])
        # Comb-pattern herringbone incisions
        c.px(cx - 1, 5, c_dark)
        c.px(cx + 1, 5, c_dark)
        c.px(cx, 6, c_lit)
        c.px(cx - 1, 8, c_dark)
        c.px(cx + 1, 8, c_dark)

    c.outline_silhouette(dw[0], 1, 1, 46, 14)
    c.shadow_under(3, 44, 14, 15, dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-knp-tar (2x2 = 32x32, Class B)
# Small stone hearth heating a blackened bowl of amber pine pitch with stirring sticks.
# ---------------------------------------------------------------------------
def make_knp_tar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    st = R["stone"]
    kr = R["kuro"]
    fw = R["floorwood"]
    og = R["orange"]
    rd = R["red"]
    cd = R["cedar"]
    rt = R["rooftile"]

    # Ring of soot-darkened hearth cobbles (cx=15.5, cy=21.5)
    cobbles = [(7, 21), (10, 25), (16, 26), (22, 25), (25, 21), (23, 17), (8, 17)]
    for sx, sy in cobbles:
        c.ellipse(sx, sy, 3.0, 2.2, st[1])
        c.ellipse(sx - 0.4, sy - 0.4, 2.1, 1.4, st[3])
        c.px(sx - 1, sy - 1, st[4])

    # Dark charcoal bed inside stone ring
    c.ellipse(15.5, 21.5, 6.2, 3.2, kr[0])

    # Fire-blackened thick stone/clay pitch cauldron nested over hearth (cx=15.5, y=10..21)
    c.ellipse(15.5, 16.5, 6.8, 4.8, kr[1])
    c.ellipse(15.2, 15.8, 6.0, 4.0, kr[2])
    c.px(11, 16, kr[4])  # soot-polished highlight
    # 3/4 Top rim of bowl (cy=12.5)
    c.ellipse(15.5, 12.5, 6.4, 2.8, kr[3])
    # Simmering glossy amber pine-pitch pool inside bowl
    c.ellipse(15.5, 12.6, 5.2, 2.0, fw[2])
    c.ellipse(15.2, 12.5, 4.0, 1.4, fw[4])

    # Two wooden stirring / hafting sticks resting out of the amber tar (top-right)
    c.line(16, 12, 25, 5, cd[5])
    c.line(16, 13, 25, 6, cd[3])
    c.line(18, 13, 27, 9, cd[4])
    # Sticky pitch drip on stick tip
    c.px(17, 12, fw[3])

    # Small pile of raw yellow-amber pine resin chunks on front-left ground
    c.ellipse(6.5, 25.5, 2.0, 1.4, fw[3])
    c.px(6, 25, fw[5])

    c.outline_silhouette(dw[0], 2, 3, 29, 29)
    c.shadow_under(6, 25, 28, 30, dw[0])

    # Glowing hearth embers & hot amber pitch bubble sheen AFTER outlining!
    for ex, ey, col in ((12, 22, rd[3]), (14, 23, og[4]), (16, 23, rt[6]), (18, 22, og[3]), (20, 22, rd[4])):
        c.px(ex, ey, col)
    c.px(14, 12, og[5])  # hot amber bubble highlight
    c.px(17, 13, fw[5])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-knp-shf (3x2 = 48x32, Class B)
# Two-tier lashed branch rack displaying obsidian blades, handaxes, and bone harpoons.
# ---------------------------------------------------------------------------
def make_knp_shf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ak = R["aka"]
    kr = R["kuro"]
    gl = R["glass"]
    st = R["stone"]
    cr = R["cream"]

    # Four upright notched branch posts (back y=4..24, front y=8..28)
    for bx in (7, 39):
        c.rect(bx, 4, bx + 2, 24, wd[2])
        c.vline(bx + 1, 4, 23, cd[3])
    for fx in (5, 40):
        c.rect(fx, 8, fx + 2, 28, wd[1])
        c.vline(fx + 1, 8, 27, cd[4])

    # Lower shelf split-branch slats (y=19..23)
    c.rect(6, 19, 41, 22, wd[2])
    c.hline(7, 40, 19, cd[4])
    c.hline(7, 40, 21, cd[3])

    # Upper shelf split-branch slats (y=9..13)
    c.rect(6, 9, 41, 12, wd[2])
    c.hline(7, 40, 9, cd[5])
    c.hline(7, 40, 11, cd[4])

    # Rawhide sinew lashings at all 4 shelf joints
    for jx in (5, 40):
        for jy in (10, 20):
            c.rect(jx, jy, jx + 2, jy + 1, ak[4])
            c.px(jx + 1, jy, ak[6])

    # Upper tier left: 4 flaked glossy obsidian leaf-blades (x=10..24, y=6..11)
    for ox in (10, 14, 18, 22):
        c.poly([(ox + 1, 5), (ox + 2, 8), (ox + 1, 11), (ox, 8)], kr[1])
        c.vline(ox + 1, 6, 10, kr[3])

    # Upper tier right: 3 chipped granite/chert teardrop Acheulean handaxes (x=27..38, y=6..11)
    for hx in (27, 32, 36):
        c.poly([(hx + 1, 6), (hx + 3, 9), (hx + 2, 11), (hx, 11), (hx, 9)], st[2])
        c.vline(hx + 1, 7, 10, st[5])
        c.px(hx + 1, 6, st[6])

    # Lower tier: 3 long barbed carved mammoth-bone harpoon points resting horizontally (y=17..21)
    for hy, x_start, x_end in ((17, 10, 25), (19, 23, 38), (20, 9, 22)):
        c.hline(x_start, x_end, hy, cr[5])
        c.px(x_end, hy, cr[6])  # sharp tip
        # Unilateral carved bone barbs
        for bx in range(x_start + 3, x_end - 1, 3):
            c.px(bx, hy - 1, cr[6])
            c.px(bx - 1, hy + 1, cr[3])
        c.px(x_start + 1, hy, ak[4])  # line-hole lashing

    c.outline_silhouette(dw[0], 3, 2, 44, 29)
    c.shadow_under(5, 42, 28, 30, dw[0])

    # Obsidian blade specular edge glints AFTER outlining
    for ox in (10, 14, 18, 22):
        c.px(ox + 1, 7, gl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-knp-bnk", 3, 2, "Class B", make_knp_bnk),
    ("ph-w01-knp-grn", 3, 2, "Class B", make_knp_grn),
    ("ph-w01-knp-crt", 2, 2, "Class B", make_knp_crt),
    ("ph-w01-knp-drl", 2, 2, "Class B", make_knp_drl),
    ("ph-w01-knp-bnd", 3, 2, "Class B", make_knp_bnd),
    ("ph-w01-knp-ant", 2, 2, "Class B", make_knp_ant),
    ("ph-w01-knp-kil", 3, 3, "Class A", make_knp_kil),
    ("ph-w01-knp-pot", 3, 1, "Class B", make_knp_pot),
    ("ph-w01-knp-tar", 2, 2, "Class B", make_knp_tar),
    ("ph-w01-knp-shf", 3, 2, "Class B", make_knp_shf),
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
        "PH01 Prehistoric Tribal Village - Batch ph01_b02 Obsidian Knapping & Bone/Stone Craft (4x QA | prehistoric.json)",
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

    verify_against_catalog("ph01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
