#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b04.

Slug: ph01_tribal_village_craft / Batch: ph01_b04
Title: 부족 무두질·가죽 가공·털실·바구니 직조 (10)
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
# 1. ph-w01-tan-frm (4x3 = 64x48, Class A)
# Heavy lashed cedar frame stretching a wide tawny hide taut with rawhide thongs.
# ---------------------------------------------------------------------------
def make_tan_frm() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    fw = R["floorwood"]
    cr = R["cream"]
    ak = R["aka"]
    st = R["stone"]

    # 3/4 Base ground sleepers & diagonal brace struts on left & right posts (y=36..44)
    for sx in (5, 53):
        c.rect(sx, 39, sx + 5, 43, wd[2])
        c.hline(sx, sx + 5, 39, cd[4])
        # Stone weight chock on sleeper foot
        c.ellipse(sx + 2.5, 42.5, 2.5, 1.5, st[3])
        c.px(sx + 2, 42, st[5])
    # Angled wooden knee braces
    c.line(8, 30, 5, 40, wd[3])
    c.line(9, 30, 6, 40, cd[4])
    c.line(54, 30, 57, 40, wd[3])
    c.line(53, 30, 56, 40, cd[3])

    # Lower horizontal stretcher log (x=6..57, y=34..37)
    c.rect(6, 35, 57, 37, wd[2])
    c.hline(7, 56, 35, cd[4])

    # Upper horizontal cedar beam (x=5..58, y=5..8)
    c.rect(5, 5, 58, 8, wd[2])
    c.hline(6, 57, 5, cd[5])
    c.hline(6, 57, 6, cd[4])

    # Left and right heavy upright cedar posts (x=8..11, x=52..55, y=3..42)
    for px0 in (8, 52):
        c.rect(px0, 3, px0 + 3, 42, wd[1])
        c.vline(px0 + 1, 4, 41, cd[5])
        c.vline(px0 + 2, 4, 41, wd[3])
        c.hline(px0 + 1, px0 + 2, 3, cd[6])  # top cut log end-grain

    # Corner rawhide cross-lashings
    for lx in (8, 52):
        for ly in (5, 35):
            c.rect(lx, ly, lx + 3, ly + 3, ak[3])
            c.px(lx + 1, ly + 1, ak[6])
            c.px(lx + 2, ly + 2, ak[5])

    # Stretched scalloped tawny mammoth/bison hide suspended taut inside frame!
    # Scalloped tensioned hide polygon (x=15..48, y=11..32)
    hide_pts = [
        (16, 11), (22, 13), (28, 11), (35, 11), (41, 13), (47, 11),
        (45, 17), (48, 22), (45, 26), (47, 31),
        (41, 29), (35, 31), (28, 31), (22, 29), (16, 31),
        (18, 26), (15, 22), (18, 17),
    ]
    c.poly(hide_pts, ch[3])
    inner_pts = [
        (18, 13), (23, 14), (29, 13), (34, 13), (40, 14), (45, 13),
        (44, 18), (46, 22), (44, 26), (45, 29),
        (40, 28), (34, 29), (29, 29), (23, 28), (18, 29),
        (19, 26), (17, 22), (19, 18),
    ]
    c.poly(inner_pts, ch[5])
    # Sunlit center scraped hide grain & spine tone variation
    c.ellipse(31.5, 21.0, 10.5, 5.5, ch[6])
    c.hline(23, 39, 21, fw[4])
    for gx, gy in ((25, 17), (32, 16), (38, 18), (27, 25), (35, 24)):
        c.hline(gx, gx + 2, gy, ch[4])

    # Taut rawhide tension thongs radiating from hide grommets to frame poles!
    top_knots = [(16, 11, 15, 8), (22, 13, 22, 8), (28, 11, 28, 8), (35, 11, 35, 8), (41, 13, 41, 8), (47, 11, 48, 8)]
    bot_knots = [(16, 31, 15, 35), (22, 29, 22, 35), (28, 31, 28, 35), (35, 31, 35, 35), (41, 29, 41, 35), (47, 31, 48, 35)]
    side_knots = [
        (16, 11, 11, 11), (18, 17, 11, 17), (15, 22, 11, 22), (18, 26, 11, 26), (16, 31, 11, 31),
        (47, 11, 52, 11), (45, 17, 52, 17), (48, 22, 52, 22), (45, 26, 52, 26), (47, 31, 52, 31),
    ]
    for x0, y0, x1, y1 in top_knots + bot_knots + side_knots:
        c.line(x0, y0, x1, y1, cr[5])
        c.px(x0, y0, dw[1])  # grommet slit in hide

    c.outline_silhouette(dw[0], 3, 2, 60, 45)
    c.shadow_under(5, 58, 44, 46, dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-tan-vat (3x2 = 48x32, Class B)
# Hollowed log soaking trough filled with dark tannin liquor and submerged hides.
# ---------------------------------------------------------------------------
def make_tan_vat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mp = R["maple"]
    rt = R["rooftile"]
    ch = R["cha"]
    st = R["stone"]

    # Stone chocks supporting heavy hollowed log trough
    for sx in (8, 36):
        c.rect(sx, 24, sx + 4, 27, st[2])
        c.px(sx + 1, 25, st[4])

    # Hollowed oak trunk exterior (front bark face y=14..26, rounded log ends x=4..43)
    c.chamfer_rect(4, 10, 43, 26, 3, wd[1])
    c.chamfer_rect(5, 14, 42, 25, 2, wd[2])
    # Horizontal bark ridges along front belly of hollowed trunk
    for ry in (17, 20, 23):
        c.hline(7, 40, ry, wd[3] if ry != 20 else dw[2])
    for fx in range(9, 39, 6):
        c.hline(fx, fx + 3, 19, cd[3])

    # 3/4 Top carved wood rim of trough (x=5..42, y=8..16)
    c.chamfer_rect(5, 8, 42, 16, 2, cd[4])
    c.hline(7, 40, 8, cd[6])
    c.vline(5, 10, 14, cd[5])
    c.vline(42, 10, 14, cd[3])

    # Deep interior cavity filled with dark reddish-brown oak-bark tannin liquor (x=8..39, y=10..14)
    c.rect(8, 10, 39, 14, mp[0])
    c.rect(9, 11, 38, 14, mp[2])
    c.hline(10, 36, 11, mp[1])  # inner back shadow under rim
    # Tannin liquid ripples & crushed oak-bark chips floating at right
    c.hline(25, 31, 12, mp[4])
    c.px(34, 12, cd[4])
    c.px(36, 13, cd[5])

    # Soaking tanned deer/bison hide half-submerged in liquor & draped wet over front-left lip!
    c.poly([(12, 11), (22, 11), (21, 21), (17, 23), (13, 20)], ch[2])
    c.poly([(13, 11), (20, 11), (19, 20), (17, 22), (14, 19)], ch[4])
    c.hline(14, 19, 15, ch[5])  # fold crest over log rim
    # Darker wet tannin-stained lower edge + Submerged hide fold inside vat
    c.hline(19, 24, 13, mp[3])
    c.px(17, 23, mp[2])

    c.outline_silhouette(dw[0], 2, 6, 45, 29)
    c.shadow_under(6, 42, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-tan-bmk (3x2 = 48x32, Class B)
# Slanted debarked fleshing beam with draped deer hide and bone scraper leaning nearby.
# ---------------------------------------------------------------------------
def make_tan_bmk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    kn = R["kinari"]
    cr = R["cream"]
    ak = R["aka"]
    st = R["stone"]

    # Left A-frame support legs propping high end of fleshing beam (x=6..15, y=10..27)
    c.thick_line(11, 10, 6, 26, 1, wd[2])
    c.line(11, 10, 6, 26, cd[4])
    c.thick_line(12, 10, 16, 27, 1, wd[1])
    c.line(12, 10, 16, 27, wd[3])

    # Right low stone chock anchoring lower end of beam (x=36..42, y=22..26)
    c.ellipse(39.0, 24.5, 3.5, 2.0, st[2])
    c.px(38, 23, st[4])

    # Slanted smooth debarked cedar fleshing beam (high left x=7,y=8 -> low right x=41,y=22)
    c.poly([(7, 7), (10, 5), (43, 19), (40, 24), (7, 11)], cd[3])
    c.poly([(8, 7), (10, 6), (42, 19), (40, 22), (8, 9)], cd[5])
    c.line(10, 6, 42, 19, cd[6])  # smooth sunlit top spine of beam

    # Rawhide strap binding left beam neck to support legs
    c.line(10, 7, 12, 11, ak[4])
    c.line(11, 7, 13, 11, ak[5])

    # Draped deer hide across center of slanted beam (x=18..33, y=10..26)
    c.poly([(19, 10), (31, 15), (32, 24), (25, 27), (18, 23)], ch[3])
    c.poly([(20, 11), (30, 15), (30, 23), (25, 26), (19, 22)], ch[5])
    # Freshly scraped pale inner rawhide band along center of draped hide
    c.poly([(22, 12), (27, 14), (27, 21), (22, 19)], kn[4])
    c.line(23, 13, 26, 14, kn[5])

    # Two-handed curved mammoth-rib bone fleshing scraper resting across upper hide (x=21..29)
    c.line(21, 16, 29, 12, cr[6])
    c.line(21, 17, 29, 13, cr[3])
    c.px(21, 16, ak[4])  # wrapped grip left
    c.px(29, 12, ak[4])  # wrapped grip right

    # Small wooden bucket / scraping pile below beam (x=20..24, y=25..28)
    c.ellipse(32.5, 26.0, 2.5, 1.4, kn[3])

    c.outline_silhouette(dw[0], 3, 3, 45, 29)
    c.shadow_under(5, 43, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-tan-lom (3x3 = 48x48, Class A)
# Upright log warp-weighted loom hung with stone weights and coarse ochre textile.
# ---------------------------------------------------------------------------
def make_tan_lom() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    rt = R["rooftile"]
    rd = R["red"]
    cr = R["cream"]
    st = R["stone"]
    ak = R["aka"]

    # Rear lean-back support struts for 3/4 depth (y=6..40)
    c.line(10, 6, 14, 39, wd[2])
    c.line(37, 6, 33, 39, wd[2])

    # Vertical pale warp threads hanging from top beam down to stone loom weights (x=13..34, y=8..38)
    for wx in range(13, 35, 3):
        c.vline(wx, 8, 38, cr[4] if (wx % 2 == 0) else sw[4])

    # Woven coarse kudzu/hemp ochre textile on upper half of loom (x=12..35, y=8..25)
    for y in range(8, 26):
        for x in range(12, 36):
            # Coarse over-under weave texture
            if 13 <= y <= 15 or 20 <= y <= 22:
                # Red-ochre tribal chevron pattern bands!
                zig = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
                col = rd[3] if zig else rt[4]
            elif y == 17:
                col = dw[2]
            else:
                col = sw[4] if ((x + y) % 2 == 0) else sw[3]
            if x > 32:
                col = sw[2] if col == sw[3] else col
            c.px(x, y, col)

    # Horizontal wooden heddle rod & bone shuttle across middle of textile (x=8..39, y=24..25)
    c.hline(8, 39, 24, cd[5])
    c.hline(8, 39, 25, wd[3])
    # Bone weaving shuttle wound with red-ochre yarn resting on rod
    c.rect(20, 23, 27, 24, cr[6])
    c.hline(22, 25, 23, rd[4])

    # Row of 8 perforated river-stone loom weights dangling at bottom of warp threads (y=36..41)
    for idx, wx in enumerate(range(13, 35, 3)):
        wy = 38 + (idx % 2)
        c.ellipse(wx, wy, 1.6, 2.0, st[3])
        c.px(wx, wy - 1, st[5])
        c.px(wx, wy, dw[1])  # bored cord hole

    # Main upright tilted cedar loom posts (left x=8..11, right x=36..39)
    c.thick_line(10, 5, 7, 43, 1, wd[1])
    c.line(9, 5, 6, 43, cd[5])
    c.thick_line(37, 5, 40, 43, 1, wd[1])
    c.line(37, 5, 40, 43, cd[4])

    # Top horizontal cloth-roller log beam + rawhide corner bindings (x=6..41, y=5..7)
    c.rect(6, 5, 41, 7, wd[2])
    c.hline(7, 40, 5, cd[6])
    for lx in (9, 36):
        c.rect(lx, 5, lx + 2, 7, ak[4])
        c.px(lx + 1, 6, ak[6])

    c.outline_silhouette(dw[0], 3, 3, 44, 45)
    c.shadow_under(5, 42, 44, 46, dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-tan-dye (3x2 = 48x32, Class B)
# Twin clay-lined dye basins holding crimson ochre and emerald fern pigment.
# ---------------------------------------------------------------------------
def make_tan_dye() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    sl = R["soil"]
    ak = R["aka"]
    st = R["stone"]
    rd = R["red"]
    fl = R["foliage"]
    md = R["midori"]
    cd = R["cedar"]
    sw = R["straw"]

    # Molded earthen & fired-clay twin-basin surround (x=3..44, y=8..27)
    c.ellipse(15.0, 18.0, 11.5, 8.2, sl[1])
    c.ellipse(32.5, 18.0, 11.5, 8.2, sl[1])
    c.ellipse(15.0, 17.0, 10.8, 7.2, ak[3])
    c.ellipse(32.5, 17.0, 10.8, 7.2, ak[3])
    # Raised sunlit clay rims
    c.ellipse(15.0, 16.2, 9.8, 6.2, ak[5])
    c.ellipse(32.5, 16.2, 9.8, 6.2, ak[5])

    # Stone cobbles reinforcing central bridge & front curb
    for sx, sy in ((23.8, 13.0), (23.8, 21.0), (7.0, 23.0), (40.5, 23.0)):
        c.ellipse(sx, sy, 2.4, 1.8, st[3])
        c.px(int(sx - 1), int(sy - 1), st[5])

    # Left Basin: Deep crimson-ochre liquid dye bath (cx=15.0, cy=16.5)
    c.ellipse(15.0, 16.5, 7.8, 4.6, rd[1])
    c.ellipse(15.0, 16.8, 6.8, 3.8, rd[3])
    c.hline(12, 18, 16, rd[4])
    c.hline(13, 16, 15, rd[5])  # glossy pigment ripple

    # Dyed cloth strip dipped into crimson vat & draped over front-left clay lip
    c.poly([(9, 17), (13, 17), (12, 24), (8, 23)], rd[3])
    c.hline(9, 12, 22, sw[4])  # undyed pale hem tip!
    c.hline(9, 12, 20, rd[4])

    # Right Basin: Deep emerald jungle-fern pigment bath (cx=32.5, cy=16.5)
    c.ellipse(32.5, 16.5, 7.8, 4.6, fl[1])
    c.ellipse(32.5, 16.8, 6.8, 3.8, fl[3])
    c.hline(29, 35, 16, fl[4])
    c.hline(30, 33, 15, fl[5])

    # Wooden dye-stirring paddle leaning out of right green basin + fresh fern frond beside rim
    c.line(33, 16, 41, 7, cd[5])
    c.line(33, 17, 41, 8, cd[3])
    c.px(33, 16, fl[5])
    # Crushed fern leaf cluster at front-right
    c.line(36, 23, 41, 25, md[4])
    c.px(38, 23, fl[5])
    c.px(40, 24, fl[5])

    c.outline_silhouette(dw[0], 2, 5, 45, 29)
    c.shadow_under(6, 42, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-tan-rol (2x2 = 32x32, Class B)
# Neat stack of rolled tanned furs and bound leather bundles on a wooden pallet.
# ---------------------------------------------------------------------------
def make_tan_rol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    fw = R["floorwood"]
    cr = R["cream"]
    rd = R["red"]
    ak = R["aka"]

    # Low lashed cedar branch pallet keeping hides off damp floor (x=4..27, y=22..27)
    c.rect(4, 23, 27, 26, wd[1])
    for px in range(5, 27, 4):
        c.rect(px, 23, px + 2, 26, cd[3])
        c.hline(px, px + 2, 23, cd[5])

    def draw_hide_roll(x0: int, y0: int, length: int, r: int, body_ramp: list[RGBA], tie_col: RGBA) -> None:
        # 3/4 angled cylinder running from front-left (x0, y0) to slightly higher right (x0+length, y0-2)
        for i in range(length):
            cx = x0 + i
            cy = int(round(y0 - (i * 2.0 / max(length, 1))))
            c.vline(cx, cy - r, cy + r, body_ramp[2])
            c.vline(cx, cy - r, cy, body_ramp[4])
            c.px(cx, cy - r, body_ramp[5])
            # Binding cord bands around cylinder waist
            if i in (length // 3, (2 * length) // 3):
                c.vline(cx, cy - r, cy + r, tie_col)
        # Front-left circular spiral end-cap showing rolled layers!
        c.ellipse(x0, y0, r * 0.9, r, body_ramp[5])
        c.ellipse(x0, y0, r * 0.5, r * 0.55, body_ramp[2])
        c.px(x0, y0, body_ramp[6] if len(body_ramp) > 6 else body_ramp[5])

    # Bottom row: 3 thick tanned leather & dark fur rolls
    draw_hide_roll(6, 20, 11, 3, ch, rd[3])
    draw_hide_roll(13, 21, 12, 3, fw, rd[3])
    draw_hide_roll(18, 19, 9, 3, ak, dw[2])

    # Top row: 2 plush ivory fur & warm buckskin rolls stacked pyramid-style
    draw_hide_roll(9, 14, 12, 3, cr, rd[4])
    draw_hide_roll(15, 15, 11, 3, ch, rd[4])
    # Spotted fur marks on upper-right roll
    c.px(19, 13, dw[2])
    c.px(22, 14, dw[2])

    c.outline_silhouette(dw[0], 2, 8, 29, 28)
    c.shadow_under(4, 28, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-tan-rop (3x2 = 48x32, Class B)
# Low wooden twisting stakes strung with braided vine cordage and hemp coils.
# ---------------------------------------------------------------------------
def make_tan_rop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    md = R["midori"]
    yl = R["yellow"]

    # Left driven twisting stake with wooden turning crank handle (x=5..10, y=7..26)
    c.rect(6, 7, 9, 26, wd[1])
    c.vline(7, 7, 25, cd[5])
    c.vline(8, 7, 25, wd[3])
    c.hline(7, 8, 7, cd[6])
    # Rotating crank bar through left post
    c.hline(3, 11, 13, cd[4])
    c.vline(3, 13, 16, cd[5])

    # Right driven anchor stake with notched separator paddle (x=38..41, y=7..26)
    c.rect(38, 7, 41, 26, wd[1])
    c.vline(39, 7, 25, cd[5])
    c.vline(40, 7, 25, wd[3])
    c.hline(39, 40, 7, cd[6])
    # Wooden 3-hole strand separator block at x=27..29, y=10..17
    c.rect(27, 10, 29, 17, wd[3])
    c.vline(28, 10, 17, cd[5])

    # Left half (x=9..27): Thick freshly twisted 2-color braided vine & hemp rope!
    for x in range(9, 28):
        col_top = sw[5] if (x % 2 == 0) else md[4]
        col_bot = md[3] if (x % 2 == 0) else sw[3]
        c.px(x, 13, col_top)
        c.px(x, 14, col_bot)

    # Right half (x=29..38): 3 separated individual raw strands feeding from right post
    c.line(29, 11, 38, 9, sw[4])
    c.line(29, 14, 38, 14, md[4])
    c.line(29, 16, 38, 18, yl[4])

    # Neat round coiled hemp rope spool resting on ground in front-left (cx=16.5, cy=23.5)
    c.ellipse(16.5, 24.0, 5.5, 3.2, sw[2])
    c.ellipse(16.5, 23.2, 5.2, 2.8, sw[4])
    c.ellipse(16.5, 23.2, 3.4, 1.8, yl[3])
    c.ellipse(16.5, 23.2, 1.8, 0.9, dw[1])  # hollow spool center
    c.hline(13, 19, 21, sw[5])

    # Bundle of raw green-brown jungle vine fibers on ground at front-right (x=27..36, y=22..26)
    c.line(26, 25, 36, 22, md[3])
    c.line(27, 26, 37, 23, md[4])
    c.line(26, 24, 35, 21, md[5])
    c.vline(31, 22, 25, sw[5])  # tie wrap

    c.outline_silhouette(dw[0], 1, 5, 43, 28)
    c.shadow_under(5, 42, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-tan-bsk (2x2 = 32x32, Class B)
# Bundle of damp green reeds beside a half-woven basket and bone awl.
# ---------------------------------------------------------------------------
def make_tan_bsk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    sw = R["straw"]
    yl = R["yellow"]
    md = R["midori"]
    fl = R["foliage"]
    cr = R["cream"]
    ak = R["aka"]

    # Diagonal sheaf of damp emerald-green cattail reeds at back-left (x=4..18, y=6..24)
    for off in range(-2, 3):
        col = fl[4] if off < 0 else (md[5] if off == 0 else md[3])
        c.line(5 + off, 21 + (off // 2), 16 + off, 6 + (off // 2), col)
    #Straw binding cord tying the reed sheaf waist
    c.line(9, 12, 13, 15, sw[5])
    c.line(9, 13, 13, 16, ak[4])

    # Half-woven coiled reed basket in center-right (cx=19.0, y=14..26)
    # Unfinished upright radial warp ribs splaying outward from half-built rim!
    spokes = [(12, 11), (14, 9), (17, 8), (20, 8), (23, 9), (26, 11), (27, 14), (11, 14)]
    for sx, sy in spokes:
        c.line(19, 16, sx, sy, sw[5] if sx < 20 else yl[3])

    # Woven lower bowl of basket (y=15..26)
    for y in range(15, 26):
        t = (y - 15) / 10.0
        hw = int(round(6.8 - t * 1.6))
        for x in range(19 - hw, 19 + hw + 1):
            nx = (x - 19.0) / max(hw, 1)
            if y % 2 == 0:
                col = sw[4] if nx < 0.2 else sw[2]
            else:
                col = yl[4] if ((x + y) % 2 == 0 and nx < 0.3) else sw[3]
            c.px(x, y, col)
    # Dark interior hollow of unfinished basket bowl
    c.ellipse(19.0, 15.5, 5.2, 2.2, sw[1])
    c.ellipse(19.0, 15.8, 4.0, 1.5, yl[2])
    # Loose active green reed strand trailing out from rim
    c.line(25, 15, 28, 19, fl[5])

    # Polished white carved bone basketry awl resting on front-left ground (x=6..14, y=25..27)
    c.line(6, 26, 13, 25, cr[6])
    c.line(6, 27, 11, 26, cr[3])
    c.px(6, 26, ak[4])  # bone knuckle grip wrap

    c.outline_silhouette(dw[0], 2, 4, 29, 29)
    c.shadow_under(5, 27, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-tan-fur (3x3 = 48x48, Class A)
# T-shaped pole stand airing out heavy wolf-fur and spotted cat pelts.
# ---------------------------------------------------------------------------
def make_tan_fur() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    ch = R["cha"]
    ak = R["aka"]
    st = R["stone"]

    # Crossed log & cobble base anchoring T-pole stand (y=38..44)
    c.thick_line(14, 43, 33, 39, 1, wd[2])
    c.line(14, 42, 33, 38, cd[4])
    c.thick_line(15, 39, 32, 43, 1, wd[1])
    for sx, sy in ((19, 42), (28, 42)):
        c.ellipse(sx, sy, 2.5, 1.6, st[3])
        c.px(sx - 1, sy - 1, st[5])

    # Central tall upright cedar post (x=22..25, y=6..42)
    c.rect(22, 6, 25, 42, wd[1])
    c.vline(23, 6, 41, cd[5])
    c.vline(24, 6, 41, wd[3])
    c.hline(23, 24, 6, cd[6])

    # Top horizontal T-crossbar pole (x=5..42, y=8..10) + diagonal knee braces
    c.line(22, 16, 16, 10, wd[3])
    c.line(25, 16, 31, 10, wd[3])
    c.rect(5, 8, 42, 10, wd[2])
    c.hline(5, 42, 8, cd[5])
    # Rawhide center cross-lashing at T-junction
    c.rect(21, 7, 26, 11, ak[4])
    c.px(23, 8, ak[6])
    c.px(24, 9, ak[5])

    # Left arm: Heavy silver-grey dire-wolf pelt airing out (x=7..19, y=8..35)
    wolf_pts = [
        (8, 8), (18, 8), (19, 17), (18, 28), (15, 32), (13, 36), (11, 32), (8, 28), (7, 17),
    ]
    c.poly(wolf_pts, kr[3])
    c.poly([(9, 9), (17, 9), (18, 17), (17, 27), (13, 34), (9, 27), (8, 17)], kr[5])
    # Dark dorsal wolf stripe down center + pale frosted ruff & bushy tail tip
    c.vline(13, 10, 29, kr[2])
    c.vline(12, 11, 27, kr[3])
    for wx in (9, 17):
        c.vline(wx, 10, 25, cw[4])
    c.rect(12, 33, 14, 35, cw[5])  # white-tipped wolf tail!

    # Right arm: Warm golden spotted sabertooth-cat pelt airing out (x=28..40, y=8..34)
    cat_pts = [
        (29, 8), (39, 8), (40, 17), (39, 27), (37, 31), (34, 34), (31, 30), (29, 27), (28, 17),
    ]
    c.poly(cat_pts, ch[3])
    c.poly([(30, 9), (38, 9), (39, 17), (38, 26), (34, 32), (30, 26), (29, 17)], ch[5])
    c.vline(30, 10, 25, ch[6])
    # Crisp dark leopard/jaguar rosettes across cat pelt
    for rx, ry in ((32, 12), (36, 13), (34, 17), (31, 20), (36, 21), (33, 25), (35, 28)):
        c.px(rx, ry, dw[1])
        c.px(rx + 1, ry, ch[2])
        c.px(rx, ry + 1, ch[7])

    c.outline_silhouette(dw[0], 3, 4, 44, 45)
    c.shadow_under(6, 41, 44, 46, dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-tan-tallow (2x2 = 32x32, Class B)
# Stone bowl simmering pale tallow over embers with bundled rush torches beside it.
# ---------------------------------------------------------------------------
def make_tan_tallow() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    st = R["stone"]
    fl = R["flagstone"]
    yl = R["yellow"]
    cr = R["cream"]
    sw = R["straw"]
    og = R["orange"]
    rd = R["red"]
    ak = R["aka"]

    # Small cobble hearth ring on left-center (cx=12.5, cy=21.5)
    for sx, sy in ((5, 21), (8, 25), (13, 26), (18, 25), (20, 21)):
        c.ellipse(sx, sy, 2.5, 1.8, st[1])
        c.px(sx - 1, sy - 1, st[4])
    c.ellipse(12.5, 21.5, 5.2, 2.5, dw[1])

    # Carved grey soapstone tallow-rendering basin resting over embers (cx=12.5, y=11..21)
    c.ellipse(12.5, 16.5, 6.8, 4.5, st[2])
    c.ellipse(12.2, 15.8, 6.0, 3.8, fl[3])
    c.px(8, 15, st[5])
    # 3/4 Top rim + simmering creamy-pale rendered tallow pool
    c.ellipse(12.5, 12.8, 6.2, 2.6, st[4])
    c.ellipse(12.5, 12.9, 5.0, 1.9, yl[4])
    c.ellipse(12.0, 12.7, 3.6, 1.2, cr[6])

    # Bundled rush torches dipped in pale tallow wax leaning at right (x=19..28, y=7..27)
    for idx, (tx0, ty0, tx1, ty1) in enumerate(((21, 26, 25, 8), (23, 27, 27, 10), (19, 26, 23, 9))):
        col_s = sw[4] if idx == 0 else sw[3]
        c.line(tx0, ty0, tx1, ty1, col_s)
        c.line(tx0 + 1, ty0, tx1 + 1, ty1, sw[2])
        # Tallow-coated golden-cream torch head at top (3px)
        c.rect(tx1 - 1, ty1, tx1 + 1, ty1 + 3, yl[4])
        c.px(tx1, ty1, cr[6])
    # Sinew tie cord binding the rush torch bundle together
    c.hline(20, 26, 19, ak[4])
    c.hline(20, 26, 20, ak[3])

    c.outline_silhouette(dw[0], 2, 6, 30, 29)
    c.shadow_under(5, 28, 28, 30, dw[0])

    # Glowing hearth embers under stone tallow bowl drawn AFTER outlining!
    for ex, ey, col in ((10, 22, rd[3]), (12, 23, og[4]), (14, 23, og[5]), (16, 22, rd[4])):
        c.px(ex, ey, col)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-tan-frm", 4, 3, "Class A", make_tan_frm),
    ("ph-w01-tan-vat", 3, 2, "Class B", make_tan_vat),
    ("ph-w01-tan-bmk", 3, 2, "Class B", make_tan_bmk),
    ("ph-w01-tan-lom", 3, 3, "Class A", make_tan_lom),
    ("ph-w01-tan-dye", 3, 2, "Class B", make_tan_dye),
    ("ph-w01-tan-rol", 2, 2, "Class B", make_tan_rol),
    ("ph-w01-tan-rop", 3, 2, "Class B", make_tan_rop),
    ("ph-w01-tan-bsk", 2, 2, "Class B", make_tan_bsk),
    ("ph-w01-tan-fur", 3, 3, "Class A", make_tan_fur),
    ("ph-w01-tan-tallow", 2, 2, "Class B", make_tan_tallow),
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
        "PH01 Prehistoric Tribal Village - Batch ph01_b04 Tanning, Hide Craft, Cordage & Weaving (4x QA | prehistoric.json)",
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

    verify_against_catalog("ph01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
