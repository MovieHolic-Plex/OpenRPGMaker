#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b02.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b02
Title: 북방 벽난로·가마솥·장작대·겨울 침실 가구 (10)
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
# 1. sn-w01-hom-fpl (4x3 = 64x48, Class A)
# Stout stacked-granite Nordic hearth fireplace with blazing pine logs and warm stone mantle.
# ---------------------------------------------------------------------------
def make_hom_fpl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    st = R["stone"]
    fg = R["flagstone"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    bl = R["blue"]
    kr = R["kuro"]
    sl = R["steel"]
    ib = R["ibushi"]
    md = R["midori"]

    # Tapered granite chimney breast above mantle (x=14..49, y=2..14)
    c.chamfer_rect(14, 2, 49, 14, 1, st[2])
    c.chamfer_rect(15, 2, 48, 5, 1, st[4])  # 3/4 top chimney stone cap
    c.hline(16, 47, 2, st[5])
    # Ashlar masonry mortar joints on upper chimney
    for my in (6, 10):
        c.hline(15, 48, my, st[1])
    for mx in (22, 32, 41):
        c.vline(mx, 6, 10, st[1])
    for mx in (19, 44):
        c.vline(mx, 10, 14, st[1])

    # Carved Nordic snowflake medallion plaque centered on chimney breast (x=27..36, y=6..13)
    c.chamfer_rect(27, 6, 36, 13, 1, fg[1])
    c.chamfer_rect(28, 7, 35, 12, 1, bl[2])
    # Crisp 8-ray snowflake motif
    c.hline(29, 34, 9, wh[5])
    c.vline(31, 7, 12, wh[5])
    c.vline(32, 7, 12, wh[4])
    for sx, sy in ((29, 8), (34, 8), (29, 11), (34, 11)):
        c.px(sx, sy, bl[5])
    c.px(31, 9, wh[6])
    c.px(32, 9, wh[6])

    # Main stacked-granite fireplace body (x=7..56, y=18..38)
    c.rect(7, 18, 56, 38, st[2])
    # Left lit granite pier vs right shaded granite pier
    c.rect(7, 19, 17, 38, st[3])
    c.vline(8, 19, 37, st[5])
    c.rect(46, 19, 56, 38, st[1])
    # Horizontal stone courses & vertical block seams
    for sy in (22, 26, 30, 34):
        c.hline(7, 18, sy, st[0])
        c.hline(45, 56, sy, st[0])
        c.hline(8, 17, sy + 1, st[4])
    for sy_off, bx_l, bx_r in ((22, 12, 50), (26, 10, 53), (30, 13, 49), (34, 11, 52)):
        c.vline(bx_l, sy_off, sy_off + 4, st[1])
        c.vline(bx_r, sy_off, sy_off + 4, st[0])

    # Heavy dark-spruce & stone mantle shelf (x=5..58, y=14..19)
    c.chamfer_rect(5, 14, 58, 17, 1, fw[4])  # 3/4 horizontal top shelf plane
    c.hline(6, 57, 14, fw[5])
    c.rect(5, 17, 58, 19, dw[2])  # carved front mantle timber fascia
    c.hline(6, 57, 17, fw[2])
    for kx in range(10, 54, 5):
        c.px(kx, 18, ch[5])
        c.px(kx + 1, 18, ch[6])
    # Mantle decor: left pewter tankard, right beeswax candle & pine bough
    c.rect(10, 10, 13, 14, ib[4])
    c.vline(11, 10, 14, ib[6])
    c.hline(18, 23, 14, md[4])
    c.hline(41, 46, 14, md[3])
    c.rect(50, 10, 52, 14, yl[4])
    c.px(51, 8, og[5])
    c.px(51, 9, og[4])

    # Arched stone firebox opening & blazing pine log fire (x=17..46, y=20..38)
    # Stone arch voussoirs
    c.chamfer_rect(16, 20, 47, 38, 3, fg[2])
    for vx in (20, 26, 32, 38, 43):
        c.vline(vx, 20, 22, st[0])
        c.px(vx + 1, 20, st[4])
    # Deep soot-darkened firebox interior
    c.chamfer_rect(18, 22, 45, 38, 3, kr[0])
    c.rect(19, 25, 44, 38, dw[0])
    # Warm firelight glow on inner stone walls
    c.vline(19, 25, 36, rd[1])
    c.vline(44, 25, 36, rd[0])

    # Extended 3/4 granite hearth floor slab in front (x=4..59, y=37..44)
    c.chamfer_rect(4, 37, 59, 44, 2, st[1])
    c.chamfer_rect(5, 37, 58, 41, 2, st[3])  # horizontal hearth top plane
    c.hline(6, 57, 37, st[4])
    # Warm golden firelight spill across front hearth stones!
    c.ellipse(31.5, 39.0, 12.0, 2.2, ch[4])
    c.ellipse(31.5, 38.8, 8.0, 1.5, og[3])
    for gx in (13, 23, 32, 41, 50):
        c.vline(gx, 38, 43, st[0])

    # Wrought-iron andirons + stacked blazing pine logs inside firebox (x=20..43, y=28..37)
    for ax in (21, 41):
        c.rect(ax, 30, ax + 1, 37, kr[2])
        c.px(ax, 29, sl[5])
    # Glowing crimson-orange coal bed
    c.ellipse(31.5, 36.0, 10.5, 2.5, rd[3])
    c.ellipse(31.5, 35.8, 8.0, 1.8, og[4])
    # Crossed split pine logs
    c.thick_line(23, 35, 39, 32, 1, dw[2])
    c.line(23, 34, 39, 31, ch[4])
    c.thick_line(24, 32, 40, 35, 1, dw[1])
    c.line(25, 31, 38, 34, rd[4])
    # Blazing golden-orange flames licking upward (y=24..34)
    for fx, fh, fw_r in ((26, 7, 2), (30, 10, 3), (34, 9, 3), (37, 6, 2)):
        c.poly([(fx - fw_r, 34), (fx, 34 - fh), (fx + fw_r, 34)], rd[4])
        c.poly([(fx - 1, 34), (fx, 35 - fh), (fx + 1, 34)], og[4])
        c.vline(fx, 36 - fh, 34, og[5])
        c.px(fx, 33, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 57, 45, 45, ink[1])

    # Hot embers & sparks inside firebox drawn AFTER outlining
    for sx, sy, col in ((28, 25, yl[5]), (32, 24, yl[5]), (35, 26, og[5]), (31, 35, wh[6])):
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-hom-cld (2x2 = 32x32, Class B)
# Blackened iron cauldron hung from wrought tripod simmering creamy stew over orange coals.
# ---------------------------------------------------------------------------
def make_hom_cld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    cw = R["coolwhite"]
    md = R["midori"]

    # Stone fire ring & glowing orange coal bed on ground (cx=15.5, cy=26.0)
    c.ellipse(15.5, 26.0, 10.0, 3.6, st[2])
    c.ellipse(15.5, 25.8, 7.8, 2.5, rd[3])
    c.ellipse(15.5, 25.8, 5.5, 1.7, og[4])
    c.hline(13, 18, 25, yl[5])
    for sx, sy, scol in ((6, 26, st[4]), (10, 28, st[3]), (15, 28, st[4]), (21, 28, st[2]), (24, 26, st[3])):
        c.rect(sx, sy, sx + 1, sy + 1, scol)

    # Wrought-iron tripod legs wide-set around cauldron + hanging chain (y=3..28)
    c.line(3, 27, 14, 3, kr[2])
    c.line(4, 27, 15, 4, sl[4])
    c.line(28, 27, 17, 3, kr[1])
    c.line(27, 27, 16, 4, sl[3])
    c.vline(15, 5, 12, sl[4])  # vertical hook chain
    c.px(16, 8, sl[6])
    c.rect(14, 3, 17, 5, sl[4])
    c.px(15, 3, sl[6])

    # Round-bellied blackened cast-iron cauldron suspended clearly in front (cx=15.5, cy=19.0)
    c.ellipse(15.5, 19.2, 8.2, 5.8, kr[1])
    c.ellipse(14.8, 18.8, 6.8, 4.6, kr[2])
    # Cast-iron side handle ears
    c.rect(6, 15, 7, 17, sl[3])
    c.rect(24, 15, 25, 17, kr[2])
    # Specular metallic sheen on top-left belly + warm orange fire underglow
    c.ellipse(11.8, 17.8, 2.4, 2.0, kr[4])
    c.px(11, 17, sl[5])
    c.hline(12, 19, 23, rd[3])
    c.hline(14, 17, 24, og[4])

    # Flared 3/4 cauldron lip & simmering creamy Nordic stew surface (cx=15.5, cy=14.0)
    c.ellipse(15.5, 14.0, 7.6, 2.9, sl[3])
    c.ellipse(15.5, 14.2, 6.4, 2.1, cr[5])
    c.ellipse(15.2, 14.2, 4.8, 1.5, yl[4])
    # Stew chunks: root carrot, cream bubble, green herb flecks + arched iron bail
    c.px(13, 14, og[4])
    c.px(18, 14, og[4])
    c.px(15, 13, cr[6])
    c.px(16, 14, md[4])
    c.line(8, 14, 14, 10, sl[4])
    c.line(23, 14, 17, 10, sl[3])
    c.hline(14, 17, 10, sl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 25, 29, 29, ink[1])

    # Delicate pale steam pixels rising above stew (drawn AFTER outlining so no dark ink halo!)
    for sx, sy in ((13, 8), (14, 7), (18, 9), (17, 6)):
        c.px(sx, sy, cw[5])

    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-hom-bed (3x2 = 48x32, Class B)
# Box-framed Nordic spruce bed piled high with quilted red wool blankets and white furs.
# ---------------------------------------------------------------------------
def make_hom_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]

    # Tall carved spruce headboard on left (x=4..10, y=4..28)
    c.rect(4, 5, 10, 28, dw[2])
    c.rect(5, 6, 9, 26, fw[3])
    c.hline(5, 9, 5, cd[5])
    # Dragon-knot headboard post finials
    c.rect(4, 3, 6, 5, ch[5])
    c.px(5, 3, ch[7])
    c.rect(8, 4, 10, 6, ch[4])

    # Rear box-frame rail (x=10..42, y=8..11)
    c.rect(10, 8, 42, 11, wd[3])
    c.hline(10, 42, 8, fw[4])

    # Mattress & quilted crimson wool blanket top plane (x=9..41, y=9..21)
    c.rect(9, 10, 41, 20, mp[2])
    c.rect(10, 10, 40, 19, rd[3])
    c.hline(10, 39, 10, rd[4])
    # Diamond quilt stitching & golden rune hem across red wool blanket
    for qx in range(17, 30, 4):
        c.px(qx, 12, mp[1])
        c.px(qx + 2, 14, mp[1])
        c.px(qx, 16, mp[1])
        c.px(qx + 1, 13, rd[4])
    c.vline(24, 10, 20, ch[6])  # woven golden stripe

    # Plump cream linen & white fur pillows against headboard (x=9..17, y=9..18)
    c.chamfer_rect(9, 9, 16, 14, 1, cr[5])
    c.hline(10, 15, 10, wh[6])
    c.chamfer_rect(10, 13, 17, 18, 1, cr[4])
    c.hline(11, 16, 14, wh[6])

    # Thick shaggy white arctic fur pelt draped over foot half of bed (x=26..40, y=9..24)
    c.chamfer_rect(26, 9, 40, 22, 2, cw[3])
    c.chamfer_rect(27, 10, 39, 20, 1, wh[5])
    c.chamfer_rect(29, 11, 37, 17, 1, wh[6])
    # Shaggy fur tufts hanging down over front spruce rail
    for fx, fy in ((27, 23), (30, 24), (33, 23), (36, 24), (38, 22)):
        c.vline(fx, 20, fy, cw[4])
        c.px(fx + 1, fy - 1, wh[6])

    # Carved front spruce box-bed side panel & corner feet (x=5..43, y=20..28)
    c.rect(6, 20, 42, 26, dw[2])
    c.hline(7, 26, 20, fw[4])
    # Re-draw fur overhang tips cleanly over rail top
    for fx, fy in ((27, 22), (30, 23), (33, 22), (36, 23)):
        c.vline(fx, 20, fy, wh[5])
        c.px(fx, fy + 1, cw[3])
    # Recessed carved knotwork panels on front spruce board
    c.rect(9, 22, 23, 25, wd[2])
    for kx in range(11, 22, 3):
        c.px(kx, 23, ch[5])
        c.px(kx + 1, 24, ch[6])

    # Footboard on right (x=40..43, y=9..28) & grounded block legs
    c.rect(40, 10, 43, 28, dw[1])
    c.rect(41, 11, 42, 26, fw[3])
    c.rect(40, 8, 43, 10, ch[5])
    c.px(41, 8, ch[7])
    c.rect(5, 26, 9, 29, dw[1])
    c.rect(39, 26, 43, 29, dw[1])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 42, 30, 30, ink[1])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-hom-chs (3x2 = 48x32, Class B)
# Arched-lid dark oak sea chest bound in heavy riveted iron straps and ring handles.
# ---------------------------------------------------------------------------
def make_hom_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    sl = R["steel"]
    kr = R["kuro"]

    # Barrel-arched 3/4 dark oak chest lid (x=7..40, y=6..15)
    c.chamfer_rect(7, 6, 40, 15, 2, dw[3])
    c.hline(9, 38, 6, fw[3])
    c.hline(8, 39, 7, fw[4])  # top-left bright arched ridge
    c.hline(8, 39, 8, wd[4])
    c.hline(7, 40, 11, dw[2])  # plank seam on lid
    c.hline(7, 40, 14, dw[1])  # lid overhang shadow

    # Heavy sea-chest lower box body (x=7..40, y=15..27)
    c.rect(7, 15, 40, 27, dw[1])
    c.rect(8, 16, 39, 25, wd[2])
    c.hline(8, 39, 16, wd[3])
    c.hline(8, 39, 21, dw[1])  # horizontal oak plank seam

    # Four continuous riveted forged-iron straps wrapping over lid & down front!
    for sx in (9, 17, 29, 37):
        c.rect(sx, 6, sx + 1, 27, kr[2])
        c.vline(sx, 6, 14, sl[4])
        c.vline(sx, 15, 26, sl[3])
        for ry in (8, 12, 18, 24):
            c.px(sx, ry, sl[6])
    # Iron rim band between lid and body + corner iron brackets
    c.hline(7, 40, 15, sl[3])
    for cx0 in (7, 39):
        c.vline(cx0, 15, 27, kr[2])
        c.vline(cx0, 24, 28, sl[2])  # iron corner feet

    # Ornate Viking iron lockplate & brass rune keyhole in center (x=21..26, y=13..21)
    c.chamfer_rect(21, 13, 26, 21, 1, sl[2])
    c.chamfer_rect(22, 14, 25, 20, 1, sl[4])
    c.px(23, 14, sl[6])
    c.px(23, 17, og[5])  # brass lock boss
    c.px(24, 17, ch[6])
    c.px(23, 18, kr[0])  # keyhole

    # Forged iron ring handles on left & right chest ends
    c.frame(4, 17, 6, 21, sl[4])
    c.px(5, 17, sl[6])
    c.frame(41, 17, 43, 21, sl[3])
    c.px(42, 17, sl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 40, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-hom-wdr (3x3 = 48x48, Class A)
# Tall carved cedar wardrobe with iron hinges holding thick winter cloaks.
# ---------------------------------------------------------------------------
def make_hom_wdr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    sl = R["steel"]
    kr = R["kuro"]
    nv = R["navy"]
    rd = R["red"]
    wh = R["white"]
    sl_soil = R["soil"]

    # 3/4 Top roof crown & carved cornice of cedar wardrobe (x=6..40, y=3..11)
    c.chamfer_rect(6, 3, 40, 8, 1, fw[4])  # visible 3/4 top plane
    c.hline(7, 39, 3, cd[5])
    c.rect(6, 8, 40, 11, dw[2])
    c.hline(7, 39, 8, fw[3])
    # Carved golden knotwork frieze along upper cornice
    for kx in range(9, 38, 4):
        c.px(kx, 9, ch[6])
        c.px(kx + 1, 10, ch[5])
        c.px(kx + 2, 9, ch[4])

    # Main cedar cabinet carcass & base drawer (x=7..39, y=11..44)
    c.rect(7, 11, 39, 44, dw[1])
    c.rect(8, 12, 38, 38, wd[2])

    # Left wardrobe door (closed, x=9..22, y=12..37) with cedar planks & iron strap hinges
    c.rect(9, 12, 22, 37, fw[2])
    c.vline(9, 12, 37, cd[4])
    for vx in (13, 18):
        c.vline(vx, 12, 37, dw[2])
    # Carved rune diamond on left door
    c.frame(14, 21, 17, 25, ch[5])
    c.px(15, 23, ch[7])
    # Long forged-iron Viking strap hinges & iron pull ring
    for hy in (15, 33):
        c.rect(8, hy, 18, hy + 1, kr[2])
        c.hline(9, hy, 17, sl[4])
        c.px(10, hy, sl[6])
        c.px(15, hy, sl[6])
    c.rect(20, 23, 21, 25, sl[5])

    # Right wardrobe bay (open, x=24..36, y=12..37) revealing hanging winter cloaks!
    c.rect(24, 12, 36, 37, dw[0])
    c.hline(24, 36, 14, ch[5])  # brass cloak rod
    # Cloak 1: Deep Nordic navy wool cloak with thick white wolf-fur collar (x=25..30, y=15..35)
    c.rect(25, 16, 30, 35, nv[2])
    c.vline(26, 17, 34, nv[4])
    c.vline(29, 18, 35, nv[1])
    c.rect(25, 15, 30, 18, wh[5])  # fluffy white fur collar
    c.hline(26, 29, 15, wh[6])
    # Cloak 2: Crimson wool winter parka with brown bear-fur trim (x=31..35, y=15..34)
    c.rect(31, 16, 35, 34, rd[2])
    c.vline(32, 17, 33, rd[4])
    c.rect(31, 15, 35, 17, sl_soil[4])  # brown fur collar
    c.hline(31, 35, 33, sl_soil[3])  # fur hem

    # Open right cedar door leaf projecting slightly forward at right (x=37..42, y=11..40)
    c.poly([(37, 12), (42, 14), (42, 40), (37, 38)], fw[2])
    c.vline(38, 13, 38, cd[3])
    c.hline(38, 41, 17, sl[4])
    c.hline(38, 41, 34, sl[4])

    # Lower boot drawer & sturdy bracket feet (x=7..39, y=38..44)
    c.rect(8, 39, 38, 42, wd[2])
    c.hline(8, 38, 39, fw[3])
    c.rect(15, 40, 17, 41, sl[5])
    c.rect(29, 40, 31, 41, sl[5])
    c.rect(7, 42, 11, 45, dw[1])
    c.rect(35, 42, 39, 45, dw[1])

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 41, 46, 46, ink[1])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-hom-log (2x2 = 32x32, Class B)
# Wrought-iron log cradle neatly stacked with pale-barked split birch firewood.
# ---------------------------------------------------------------------------
def make_hom_log() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kr = R["kuro"]
    sl = R["steel"]
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]

    # Rear wrought-iron cradle hoop (x=10..26, y=9..24)
    c.vline(26, 9, 23, kr[2])
    c.px(26, 8, sl[4])

    # Stacked split birch logs in 3/4 depth (front-left golden split faces -> back-right white birch bark)
    # Row 1 (bottom 4 logs), Row 2 (3 logs), Row 3 (2 logs)
    logs = [
        (7, 21), (12, 21), (17, 21),
        (9, 17), (14, 17), (19, 17),
        (11, 13), (16, 13),
    ]
    for lx, ly in logs:
        # Birch bark cylinder extending up-right (+6px, -2px) in 3/4 oblique
        for step in range(7):
            bx = lx + step
            by = ly - (step // 3)
            c.rect(bx, by - 1, bx + 2, by + 1, cr[4])
            c.hline(bx, bx + 2, by - 2, wh[6])  # lit white bark top
            c.hline(bx, bx + 2, by + 2, cr[2])  # bark underside
        # Dark horizontal birch bark lenticel marks
        c.px(lx + 4, ly - 1, dw[2])
        c.px(lx + 6, ly - 2, dw[1])
        # Front-left split golden heartwood end-grain face!
        c.ellipse(lx + 1, ly, 2.2, 2.0, ch[5])
        c.px(lx + 1, ly - 1, yl[5])
        c.px(lx + 1, ly, ch[7])
        c.px(lx + 2, ly + 1, ch[3])

    # Front wrought-iron U-cradle hoop, scrolled finials & splayed feet (y=9..28)
    c.vline(5, 10, 24, kr[2])
    c.vline(6, 11, 24, sl[4])
    c.hline(6, 22, 24, kr[2])
    c.hline(7, 21, 25, sl[3])
    c.vline(22, 11, 24, kr[2])
    c.vline(21, 12, 24, sl[4])
    # Scrolled iron finials at top of front hoop
    c.rect(4, 9, 6, 10, sl[5])
    c.px(4, 10, sl[6])
    c.rect(21, 10, 23, 11, sl[5])
    # Four iron feet
    for fx, fy in ((6, 26), (20, 26), (25, 24)):
        c.rect(fx, fy, fx + 1, fy + 2, kr[1])
        c.px(fx, fy, sl[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 26, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-hom-crb (2x2 = 32x32, Class B)
# Carved wooden Nordic rocking cradle lined with warm cream fleece.
# ---------------------------------------------------------------------------
def make_hom_crb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]

    # Twin curved wooden rocker runners at bottom (y=23..28)
    for rx0 in (5, 19):
        c.hline(rx0 + 1, rx0 + 6, 27, dw[2])
        c.hline(rx0 + 2, rx0 + 5, 26, fw[3])
        c.px(rx0, 25, ch[5])      # upturned front rocker tip
        c.px(rx0, 26, fw[4])
        c.px(rx0 + 7, 25, ch[4])  # upturned rear rocker tip
        c.px(rx0 + 7, 26, wd[3])
        c.rect(rx0 + 3, 23, rx0 + 4, 26, dw[2])  # cradle post

    # Hooded cedar draft-shield canopy on left head end (x=5..14, y=6..17)
    c.poly([(5, 16), (6, 8), (11, 6), (15, 9), (15, 16)], fw[3])
    c.line(6, 8, 11, 6, cd[5])  # lit top arch of hood
    c.line(11, 6, 15, 9, fw[4])
    c.poly([(10, 9), (14, 9), (14, 16), (10, 16)], dw[1])  # shaded inner hood recess

    # Warm cream sheep-fleece lining & tiny crimson patchwork quilt inside cradle (x=10..25, y=11..16)
    c.chamfer_rect(10, 11, 25, 16, 1, cr[5])
    c.hline(11, 18, 12, wh[6])  # fluffy fleece pillow
    # Tucked crimson-and-gold baby blanket on right half
    c.rect(17, 12, 24, 16, rd[3])
    c.hline(17, 23, 12, rd[4])
    c.px(19, 14, ch[6])
    c.px(22, 14, ch[6])
    # Fleece tufts spilling slightly over front cradle rim
    for fx in (12, 15, 18, 21, 24):
        c.px(fx, 15, wh[6])
        c.px(fx, 16, cr[4])

    # Flared carved cedar front & foot boards of cradle trough (x=5..26, y=15..23)
    c.poly([(5, 15), (26, 15), (24, 23), (7, 23)], wd[3])
    c.hline(6, 25, 15, cd[4])
    c.hline(7, 24, 23, dw[1])
    # Footboard finial post on right
    c.rect(25, 11, 26, 16, fw[4])
    c.px(25, 10, ch[6])
    # Carved golden Nordic knotwork & heart motif on front cradle side
    c.rect(9, 17, 22, 21, dw[2])
    c.px(15, 18, rd[4])
    c.px(17, 18, rd[4])
    c.hline(15, 17, 19, rd[3])
    c.px(16, 20, rd[3])
    for kx in (11, 13, 19, 21):
        c.px(kx, 19, ch[6])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 26, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-hom-shf (3x2 = 48x32, Class B, hang=True)
# Timber kitchen shelf lined with pewter mugs, stoneware honey crocks, and dried herbs.
# ---------------------------------------------------------------------------
def make_hom_shf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    og = R["orange"]
    ib = R["ibushi"]
    sl = R["steel"]
    cr = R["cream"]
    bl = R["blue"]
    md = R["midori"]
    ms = R["moss"]
    mp = R["maple"]

    # Wall cleat & twin carved corbel brackets underneath shelf (hang=True, no floor shadow)
    c.rect(6, 16, 41, 18, dw[2])
    for bx in (8, 37):
        c.poly([(bx, 16), (bx + 3, 16), (bx + 2, 24), (bx, 24)], wd[2])
        c.vline(bx, 16, 23, fw[3])
        c.px(bx + 1, 21, sl[5])  # wall iron bolt

    # Thick 3/4 horizontal spruce shelf plank (x=4..43, y=13..16)
    c.chamfer_rect(4, 13, 43, 15, 1, fw[4])
    c.hline(5, 42, 13, cd[5])
    c.hline(4, 43, 16, dw[1])

    # --- Items arranged on top of shelf (y=4..13) ---
    # 1) Left: Two stoneware honey crocks with tied linen lids & golden honey drip (x=6..18)
    for hx, hw, hh in ((7, 4, 6), (13, 5, 7)):
        y_top = 13 - hh
        c.chamfer_rect(hx, y_top + 1, hx + hw, 12, 1, ch[4])
        c.vline(hx + 1, y_top + 2, 11, ch[6])
        # Cream linen cloth lid tied with red string
        c.rect(hx, y_top, hx + hw, y_top + 1, cr[5])
        c.hline(hx + 1, hx + hw - 1, y_top, cr[6])
        c.hline(hx, hx + hw, y_top + 2, mp[3])
        # Golden beeswax honey drip
        c.vline(hx + 2, y_top + 3, y_top + 4, og[5])

    # 2) Center: Tall pewter flagon + two pewter tankards (x=20..33)
    # Tall flagon (x=20..24, y=4..12)
    c.rect(21, 5, 24, 12, ib[4])
    c.vline(21, 5, 12, ib[6])
    c.hline(21, 24, 4, ib[7])
    c.vline(25, 6, 10, ib[2])  # flagon handle
    # Two pewter mugs (x=27..30 and x=32..35, y=8..12)
    for mx in (27, 32):
        c.rect(mx, 8, mx + 2, 12, ib[3])
        c.vline(mx, 8, 12, ib[6])
        c.vline(mx + 3, 9, 11, ib[2])

    # 3) Right: Blue-glazed Nordic salt jar with wooden cork (x=37..41, y=7..12)
    c.chamfer_rect(37, 8, 41, 12, 1, bl[3])
    c.vline(38, 8, 11, bl[5])
    c.hline(38, 40, 10, cr[5])  # painted band
    c.rect(38, 6, 40, 7, ch[5])  # cork stopper

    # --- Dried Nordic herb bundles & brass ladle hanging under shelf (y=17..28) ---
    herb_bundles = [
        (15, md[4], md[6], mp[3]),
        (23, ms[3], ms[5], og[4]),
        (30, md[3], md[5], bl[4]),
    ]
    for hx, c_dark, c_lit, c_flr in herb_bundles:
        c.px(hx, 17, sl[4])  # iron hook
        c.px(hx, 18, ch[5])  # twine tie
        c.poly([(hx, 18), (hx - 2, 25), (hx + 2, 25)], c_dark)
        c.vline(hx - 1, 19, 25, c_lit)
        c.px(hx, 26, c_lit)
        c.px(hx - 1, 24, c_flr)  # dried berry/blossom accent
        c.px(hx + 1, 25, c_flr)

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-hom-lmp (1x3 = 16x48, Class A)
# Tall forged-iron floor candelabrum holding four glowing beeswax tallow candles.
# ---------------------------------------------------------------------------
def make_hom_lmp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"]
    kr = R["kuro"]
    sl = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]

    # Forged-iron tripod scrolled base legs (x=2..13, y=38..45)
    c.line(7, 38, 2, 44, kr[2])
    c.line(7, 37, 3, 43, sl[4])
    c.px(2, 43, sl[5])  # left scroll curl
    c.line(8, 38, 13, 44, kr[1])
    c.line(8, 37, 12, 43, sl[3])
    c.px(13, 43, sl[4])  # right scroll curl
    c.vline(7, 38, 45, kr[2])  # center front leg
    c.vline(8, 38, 45, sl[4])

    # Twisted wrought-iron central shaft (x=7..8, y=13..39)
    for y in range(13, 39):
        if y % 3 == 0:
            c.px(7, y, sl[5])
            c.px(8, y, kr[2])
        else:
            c.px(7, y, sl[3])
            c.px(8, y, kr[1])
    # Decorative forged iron collars
    for cy in (18, 28, 37):
        c.hline(6, 9, cy, sl[4])
        c.px(7, cy, sl[6])

    # 3/4 Wrought-iron crown ring & scrolled arms (x=2..13, y=12..16)
    c.hline(2, 13, 14, kr[2])
    c.hline(3, 12, 13, sl[4])
    c.px(3, 15, sl[3])
    c.px(12, 15, sl[3])

    # Four beeswax tallow candles in iron drip cups (staggered 3/4 ring heights)
    candles = [
        (2, 9, 13),   # left candle
        (6, 7, 12),   # rear-left taller candle
        (9, 8, 13),   # front-right candle
        (12, 9, 13),  # right candle
    ]
    for cx0, y_top, y_bot in candles:
        c.hline(cx0, cx0 + 1, y_bot, sl[5])  # iron drip pan
        c.rect(cx0, y_top, cx0 + 1, y_bot - 1, yl[4])
        c.vline(cx0, y_top, y_bot - 1, cr[5])  # lit beeswax side
        # Connected flame base so outline frames candle+flame cleanly
        c.px(cx0, y_top - 1, og[4])
        c.px(cx0 + 1, y_top - 1, rd[4])
        c.px(cx0, y_top - 2, og[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 12, 46, 46, ink[1])

    # Brightest hot flame cores drawn AFTER outlining
    for cx0, y_top, _ in candles:
        c.px(cx0, y_top - 2, yl[5])
        c.px(cx0, y_top - 1, og[5])

    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-hom-mat (3x2 = 48x32, Class B, decal=True)
# Flat woven indigo-and-crimson Scandinavian snowflake wool rug.
# ---------------------------------------------------------------------------
def make_hom_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]

    # Cream wool fringe tassels on left & right short ends (x=2..4 and x=43..45)
    for fy in range(6, 26, 2):
        c.hline(2, 4, fy, cr[5])
        c.px(3, fy + 1, cr[3])
        c.hline(43, 45, fy, cr[4])
        c.px(44, fy + 1, cr[2])

    # Main woven wool rug rectangle (x=5..42, y=5..26, decal=True)
    c.rect(5, 5, 42, 26, nv[1])
    c.frame(6, 6, 41, 25, rd[3])
    c.frame(7, 7, 40, 24, ch[6])
    # Crimson geometric border track (y=8..9 and y=22..23)
    c.rect(8, 8, 39, 23, mp[2])
    for gx in range(9, 39, 3):
        c.px(gx, 8, wh[5])
        c.px(gx + 1, 9, ch[6])
        c.px(gx, 23, wh[5])
        c.px(gx + 1, 22, ch[6])

    # Deep Nordic indigo central field (x=10..37, y=10..21) with subtle horizontal wool weave
    c.rect(10, 10, 37, 21, nv[2])
    for wy in range(11, 21, 2):
        c.hline(10, 37, wy, bl[2])

    # Central crimson-gold divider diamond between twin Selburose snowflakes
    c.vline(23, 11, 20, rd[3])
    c.vline(24, 11, 20, rd[3])
    for dy in (12, 15, 18):
        c.px(23, dy, ch[6])
        c.px(24, dy + 1, ch[6])

    # Twin 8-pointed Scandinavian Selburose snowflake stars at cx=16 and cx=31, cy=15.5
    for cx0 in (16, 31):
        cy0 = 15
        # Cross + diagonal petals in crisp white & frosty cream
        c.hline(cx0 - 4, cx0 + 4, cy0, wh[5])
        c.hline(cx0 - 4, cx0 + 4, cy0 + 1, wh[5])
        c.vline(cx0, cy0 - 4, cy0 + 5, wh[5])
        c.vline(cx0 + 1, cy0 - 4, cy0 + 5, wh[4])
        for dx, dy in ((-3, -3), (4, -3), (-3, 4), (4, 4), (-2, -2), (3, -2), (-2, 3), (3, 3)):
            c.px(cx0 + dx, cy0 + dy, wh[6])
        # Crimson & gold heart of snowflake
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, rd[4])
        c.px(cx0, cy0, ch[7])

    c.outline_silhouette(ink[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-hom-fpl", 4, 3, "Class A", make_hom_fpl),
    ("sn-w01-hom-cld", 2, 2, "Class B", make_hom_cld),
    ("sn-w01-hom-bed", 3, 2, "Class B", make_hom_bed),
    ("sn-w01-hom-chs", 3, 2, "Class B", make_hom_chs),
    ("sn-w01-hom-wdr", 3, 3, "Class A", make_hom_wdr),
    ("sn-w01-hom-log", 2, 2, "Class B", make_hom_log),
    ("sn-w01-hom-crb", 2, 2, "Class B", make_hom_crb),
    ("sn-w01-hom-shf", 3, 2, "Class B (hang)", make_hom_shf),
    ("sn-w01-hom-lmp", 1, 3, "Class A", make_hom_lmp),
    ("sn-w01-hom-mat", 3, 2, "Class B (decal)", make_hom_mat),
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
        "SN01 Nordic Meadhall Village - Batch sn01_b02 Hearth, Cauldron & Winter Bedroom (4x QA | snow-north.json)",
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

    verify_against_catalog("sn01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
