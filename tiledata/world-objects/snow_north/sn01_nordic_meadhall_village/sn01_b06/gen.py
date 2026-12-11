#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b06.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b06
Title: 설원 장터·얼음 저장고·건어물·훈제 연어 노점 (10)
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

BATCH_NAME = "sn01_b06"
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
        """Crisp multi-stop winter snow pillow with top-left light and cool shadow."""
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
# 1. sn-w01-mkt-ice (3x2 = 48x32, Class B)
# Heavy timber icebox packed with translucent blue glacier blocks and insulating straw.
# ---------------------------------------------------------------------------
def make_mkt_ice() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    gl, wh, cw = R["glass"], R["white"], R["coolwhite"]
    sw, ch, st = R["straw"], R["cha"], R["steel"]

    # Heavy spruce icebox outer box (straight vertical sides x=4..43)
    # 3/4 Top rim plane (y=5..17)
    c.rect(4, 5, 43, 17, wd[2])
    c.rect(5, 5, 42, 16, cd[3])
    c.hline(5, 42, 5, cd[5])
    # Interior cavity filled with golden insulating straw (x=7..40, y=7..15)
    c.rect(7, 7, 40, 15, ch[4])
    for y in range(7, 16):
        for x in range(7, 41):
            m = (x * 5 + y * 3) % 7
            if m == 0:
                c.px(x, y, ch[7])
            elif m in (1, 4):
                c.px(x, y, sw[4])
            elif m == 2:
                c.px(x, y, ch[5])

    # Three translucent blue glacier ice blocks packed inside straw
    blocks = [(9, 4, 18, 13), (20, 5, 29, 14), (31, 4, 39, 13)]
    for bx0, by0, bx1, by1 in blocks:
        # 3/4 Top plane of ice block
        c.rect(bx0, by0, bx1, by0 + 4, gl[5])
        c.hline(bx0, bx1, by0, wh[6])
        c.vline(bx0, by0, by0 + 4, wh[6])
        c.hline(bx0 + 1, bx1 - 1, by0 + 4, cw[5])
        # Front crystal elevation of ice block
        c.rect(bx0, by0 + 5, bx1, by1, gl[3])
        c.rect(bx0 + 1, by0 + 5, bx1 - 1, by1 - 1, gl[4])
        # Internal diagonal refraction gleam
        c.line(bx0 + 1, by0 + 2, bx0 + 5, by0 + 7, wh[6])
        c.line(bx0 + 4, by0 + 5, bx1 - 2, by1 - 2, gl[6])
        c.hline(bx0, bx1, by1, gl[2])

    # Wisps of golden straw overlapping front rim
    for sx in (8, 12, 19, 24, 30, 36, 40):
        c.px(sx, 16, ch[7])
        c.px(sx + 1, 17, sw[5])
        if sx % 3 == 0:
            c.px(sx, 18, ch[6])

    # Front elevation heavy planks (y=18..27)
    c.rect(4, 18, 43, 27, wd[1])
    c.hline(4, 43, 18, wd[0])  # lip shadow
    for py, col_hi, col_mid in ((19, wd[4], wd[3]), (22, wd[3], wd[2]), (25, wd[3], wd[2])):
        c.hline(5, 42, py, col_hi)
        c.hline(5, 42, py + 1, col_mid)
    # Corner & center forged iron straps + rivets
    for ix in (5, 23, 41):
        c.rect(ix, 17, ix + 1, 27, st[1])
        c.vline(ix, 17, 27, st[3])
        c.px(ix, 19, st[5])
        c.px(ix, 25, st[5])

    # Snow pillows on back rim corners & front base drift
    c.snow_pillow(5, 13, 3, 2)
    c.snow_pillow(35, 42, 3, 2)
    c.snow_pillow(5, 12, 26, 2)
    c.snow_pillow(36, 42, 26, 2)

    c.outline_silhouette(dw[0], 2, 1, 45, 29)
    c.shadow_under(5, 43, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-mkt-slm (3x3 = 48x48, Class A)
# Snow-topped Nordic wooden A-frame rack hung with rows of split stockfish and orange salmon.
# ---------------------------------------------------------------------------
def make_mkt_slm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ak, og, rd = R["aka"], R["orange"], R["red"]
    cr, sw, gl = R["cream"], R["straw"], R["glass"]
    ku, wh = R["kuro"], R["white"]

    # Back deeper crossbar & rear diagonal brace legs for true 3/4 depth
    for lx in (9, 38):
        c.rect(lx, 10, lx + 2, 39, wd[1])
        c.vline(lx, 10, 39, wd[2])
    c.rect(8, 12, 39, 14, wd[2])
    c.hline(8, 39, 12, cd[3])

    # Lower back row: 6 pale split dried cod / stockfish (y=23..38)
    for fx in (10, 15, 20, 25, 30, 35):
        c.vline(fx + 1, 21, 23, sw[4])  # twine
        c.poly([(fx, 24), (fx + 3, 24), (fx + 2, 36), (fx + 1, 38)], cr[3])
        c.vline(fx + 1, 25, 35, cr[5])
        c.vline(fx + 2, 25, 34, sw[3])
        c.px(fx, 37, cr[4])
        c.px(fx + 2, 37, cr[2])

    # Lower horizontal drying pole (y=21..22)
    c.rect(6, 21, 41, 22, wd[2])
    c.hline(6, 41, 21, cd[4])

    # Front upper row: 5 rich split smoked orange salmon fillets (y=11..25)
    for sx in (10, 16, 22, 28, 34):
        c.vline(sx + 2, 9, 11, sw[5])  # hanging twine
        # Tail collar at top
        c.rect(sx + 1, 11, sx + 3, 12, ku[3])
        # Wide split salmon fillet body
        c.poly([(sx, 13), (sx + 4, 13), (sx + 4, 22), (sx + 2, 25), (sx, 22)], ak[4])
        c.rect(sx + 1, 13, sx + 3, 22, og[4])
        c.vline(sx + 1, 14, 21, ak[6])
        # Crisp white fat chevron striations & center spine
        c.vline(sx + 2, 14, 23, rd[2])
        for gy in (15, 18, 21):
            c.px(sx + 1, gy, cr[6])
            c.px(sx + 3, gy, ak[5])

    # Front sturdy Nordic spruce posts (straight vertical outer profile + pegged A-braces)
    for px0 in (5, 40):
        c.rect(px0, 7, px0 + 3, 42, wd[1])
        c.rect(px0 + 1, 7, px0 + 2, 41, wd[3])
        c.vline(px0 + 1, 7, 41, cd[4])
        # Foot cross-skid
        c.rect(px0 - 1, 40, px0 + 4, 42, wd[2])
        c.hline(px0 - 1, px0 + 4, 40, cd[4])

    # Heavy top ridge timber beam (3/4 top plane y=6..9, front face y=10..11)
    c.rect(3, 6, 44, 11, wd[2])
    c.rect(4, 6, 43, 8, cd[4])
    c.hline(4, 43, 10, wd[3])

    # Thick crisp white snow pillow capping the ridge beam + cyan icicles
    c.snow_pillow(3, 44, 4, 4)
    for ix, ilen in ((8, 3), (19, 2), (31, 3), (40, 2)):
        for dy in range(ilen):
            c.px(ix, 8 + dy, wh[6] if dy == 0 else gl[6 - min(dy, 2)])

    # Small birch salt basket at bottom right
    c.rect(33, 37, 39, 42, R["cha"][3])
    c.rect(34, 38, 38, 41, R["cha"][5])
    c.snow_pillow(34, 38, 36, 2)

    c.outline_silhouette(dw[0], 1, 2, 46, 44)
    c.shadow_under(4, 43, 44, 45, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-mkt-stl (4x3 = 64x48, Class A)
# Snow-laden striped-canvas stall displaying root vegetables, salted pork, and cheese wheels.
# ---------------------------------------------------------------------------
def make_mkt_stl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    tl, cr, wh = R["teal"], R["cream"], R["white"]
    yl, og, ak, mp, md = R["yellow"], R["orange"], R["aka"], R["maple"], R["midori"]
    st = R["steel"]

    # Back vertical timber posts & shadow backdrop (straight vertical sides x=5..58)
    c.rect(7, 18, 56, 28, dw[1])
    for px0 in (5, 56):
        c.rect(px0, 14, px0 + 2, 43, wd[1])
        c.vline(px0 + 1, 14, 42, cd[3])

    # Display counter 3/4 top plane (y=25..33, 9px deep!) + front plank apron (y=34..43)
    c.rect(4, 25, 59, 33, fw[2])
    c.rect(5, 25, 58, 32, fw[4])
    c.hline(5, 58, 25, fw[5])
    c.hline(4, 59, 33, wd[1])
    # Front plank apron
    c.rect(5, 34, 58, 43, wd[2])
    for vx in range(9, 57, 6):
        c.vline(vx, 34, 43, wd[1])
        c.vline(vx + 1, 34, 42, cd[3])
    c.hline(5, 58, 35, wd[0])  # counter overhang shadow
    c.rect(5, 38, 58, 39, wd[1])
    c.hline(5, 58, 38, cd[3])
    # Iron corner straps
    for ix in (5, 57):
        c.rect(ix, 34, ix + 1, 43, st[2])
        c.px(ix, 36, st[5])
        c.px(ix, 41, st[5])

    # Three rich winter food displays on counter top (y=24..32):
    # 1) Left bin (x=7..22): winter turnips, purple beets, leafy tops
    c.rect(7, 25, 22, 32, wd[2])
    c.frame(7, 25, 22, 32, cd[4])
    veggies = [
        (10, 27, cr[5], mp[4]), (14, 26, cr[6], mp[3]), (18, 27, mp[4], md[4]),
        (9, 30, mp[3], md[3]), (13, 29, cr[5], md[5]), (17, 30, cr[6], mp[4]), (20, 29, cr[4], md[4]),
    ]
    for vx, vy, c_body, c_top in veggies:
        c.ellipse(vx, vy, 2.0, 1.6, c_body)
        c.px(vx - 1, vy - 1, wh[6] if c_body == cr[6] else c_top)
        c.px(vx + 1, vy - 1, md[4])

    # 2) Center butcher slab (x=24..40): thick salted pork belly & smoked ribs
    c.rect(25, 26, 39, 31, cd[5])
    c.hline(25, 39, 32, cd[2])
    # Salted pork roast with fat marbling
    c.chamfer_rect(26, 25, 33, 30, 1, ak[3])
    c.chamfer_rect(27, 25, 32, 29, 1, ak[5])
    c.hline(27, 32, 26, wh[5])
    c.hline(27, 31, 28, R["pink"][4])
    # Smoked rib rack beside it
    c.rect(34, 26, 38, 30, mp[3])
    for rx in (35, 37):
        c.vline(rx, 25, 30, cr[5])

    # 3) Right display (x=42..56): golden Nordic wax-rind cheese wheels
    c.ellipse(46.5, 29.0, 4.0, 2.5, og[3])
    c.ellipse(46.5, 27.5, 4.0, 2.3, yl[4])
    c.ellipse(46.5, 27.2, 3.0, 1.5, yl[5])
    # Cut wedge & second stacked wheel
    c.ellipse(53.0, 29.5, 3.2, 2.2, og[2])
    c.ellipse(53.0, 28.2, 3.2, 2.0, og[4])
    c.hline(51, 54, 28, yl[5])

    # Front outer canopy posts (x=5..6, x=57..58 from y=18..33)
    for px0 in (5, 57):
        c.vline(px0, 19, 32, wd[2])
        c.vline(px0 + 1, 19, 32, cd[4])

    # True 3/4 Orthographic Sloped Striped Canopy (x=3..60, y=4..17, straight vertical sides!)
    stripe_w = 5
    for x in range(3, 61):
        s_idx = ((x - 3) // stripe_w) % 2
        is_teal = s_idx == 0
        for y in range(4, 18):
            # Top-to-front shading gradient along roof slope
            t = (y - 4) / 13.0
            if is_teal:
                col = tl[4] if t < 0.25 else (tl[3] if t < 0.7 else tl[2])
            else:
                col = cr[6] if t < 0.25 else (cr[5] if t < 0.7 else cr[3])
            if (x - 3) % stripe_w == 0 and x > 3:
                col = tl[1] if is_teal else cr[2]
            c.px(x, y, col)

    # Scalloped front valance (y=18..21) + 2px eave cast shadow (y=22..23)
    for x in range(3, 61):
        s_idx = ((x - 3) // stripe_w) % 2
        is_teal = s_idx == 0
        sc = 1 if ((x - 3) % stripe_w in (0, stripe_w - 1)) else 0
        for y in range(18, 21 - sc + 1):
            if y == 18:
                c.px(x, y, tl[1] if is_teal else cr[2])
            else:
                c.px(x, y, tl[2] if is_teal else cr[4])
        c.px(x, 22 - sc, dw[0])

    # Crisp thick winter snow pillows crowning ridge & lower awning corners
    c.snow_pillow(3, 60, 2, 4)
    c.snow_pillow(4, 19, 14, 3)
    c.snow_pillow(44, 59, 14, 3)
    c.snow_pillow(4, 13, 42, 2)
    c.snow_pillow(51, 59, 42, 2)

    c.outline_silhouette(dw[0], 1, 1, 62, 45)
    c.shadow_under(5, 59, 45, 46, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-mkt-fur (4x3 = 64x48, Class A)
# Market stall draped with red wool canopy selling fur cloaks, mittens, and antler crafts.
# ---------------------------------------------------------------------------
def make_mkt_fur() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    rd, mp, yl, ch = R["red"], R["maple"], R["yellow"], R["cha"]
    st, cr, cw, bl = R["stone"], R["cream"], R["coolwhite"], R["blue"]

    # Interior dark backdrop & hanging rack under canopy (y=18..29)
    c.rect(7, 19, 56, 29, dw[1])
    c.hline(8, 55, 21, cd[3])
    # Hanging thick winter fur cloaks & knitted mittens along back rack
    # Silver-wolf cloak (x=10..18)
    c.rect(10, 21, 18, 28, st[3])
    c.rect(11, 21, 17, 23, cw[5])  # thick white fur collar
    c.vline(14, 23, 28, st[1])
    # Brown bear parka (x=21..29)
    c.rect(21, 21, 29, 28, ch[3])
    c.rect(22, 21, 28, 23, ch[6])
    c.vline(25, 23, 28, ch[1])
    # Pairs of crimson & Nordic-blue wool mittens hanging (x=33..52)
    for mx, mcol in ((33, rd), (38, bl), (44, rd), (49, bl)):
        c.vline(mx + 1, 21, 22, cr[4])
        c.rect(mx, 23, mx + 2, 26, mcol[3])
        c.hline(mx, mx + 2, 23, cw[5])
        c.px(mx + 1, 24, mcol[4])

    # 3/4 Counter top plane (y=27..34, 8px deep) + front timber wall (y=35..43)
    c.rect(4, 27, 59, 34, fw[2])
    c.rect(5, 27, 58, 33, fw[4])
    c.hline(5, 58, 27, fw[5])
    c.rect(5, 35, 58, 43, wd[2])
    for vx in range(10, 56, 8):
        c.vline(vx, 35, 43, wd[1])
        c.vline(vx + 1, 35, 42, cd[3])
    c.hline(5, 58, 35, dw[0])

    # Folded white arctic-fox & tawny pelts draped over left counter (x=7..24)
    c.chamfer_rect(8, 26, 16, 32, 1, cw[3])
    c.chamfer_rect(9, 26, 15, 31, 1, cw[5])
    # Pelt tail draping down front counter apron
    c.poly([(17, 27), (25, 27), (24, 38), (21, 40), (18, 38)], ch[3])
    c.poly([(18, 27), (24, 27), (23, 37), (21, 39), (19, 37)], ch[5])
    c.hline(18, 24, 27, ch[7])

    # Center display (x=28..42): carved pale reindeer-antler horns & bone charms
    c.line(29, 31, 34, 27, cr[5])
    c.line(34, 27, 39, 31, cr[6])
    c.vline(32, 26, 28, cr[6])
    c.vline(36, 26, 28, cr[6])
    c.hline(30, 38, 32, yl[4])

    # Right display (x=44..56): fur-lined winter boots
    for bx in (45, 51):
        c.rect(bx, 27, bx + 3, 31, ch[2])
        c.rect(bx, 30, bx + 4, 32, ch[4])
        c.hline(bx, bx + 3, 27, cw[5])

    # Straight vertical corner cedar posts
    for px0 in (5, 57):
        c.rect(px0, 18, px0 + 1, 43, wd[2])
        c.vline(px0 + 1, 18, 42, cd[4])

    # True 3/4 Sloped Red Wool Canopy with woven Nordic gold border (x=3..60, y=4..17)
    for y in range(4, 18):
        t = (y - 4) / 13.0
        base = rd[4] if t < 0.25 else (rd[3] if t < 0.65 else mp[3])
        c.hline(3, 60, y, base)
    # Woven crimson-and-gold rune stripe bands across canopy
    for rx in (11, 26, 37, 52):
        c.vline(rx, 4, 17, mp[1])
        c.vline(rx + 1, 4, 17, yl[4])
        c.vline(rx + 2, 4, 17, mp[1])
    c.hline(3, 60, 15, yl[4])
    c.hline(3, 60, 16, mp[2])

    # Gold-fringed crimson front valance (y=18..21)
    c.rect(3, 18, 60, 20, mp[2])
    c.hline(3, 60, 18, mp[1])
    for x in range(4, 60, 2):
        c.px(x, 20, rd[3])
        c.px(x, 21, yl[4])

    # Fluffy winter snow pillows capping the wool canopy & counter corners
    c.snow_pillow(3, 60, 2, 4)
    c.snow_pillow(4, 17, 13, 3)
    c.snow_pillow(45, 59, 13, 3)
    c.snow_pillow(4, 11, 42, 2)
    c.snow_pillow(52, 59, 42, 2)

    c.outline_silhouette(dw[0], 1, 1, 62, 45)
    c.shadow_under(5, 59, 45, 46, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-mkt-brw (3x3 = 48x48, Class A)
# Steaming outdoor wooden counter with copper kettle, ladles, and stacked clay mugs.
# ---------------------------------------------------------------------------
def make_mkt_brw() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ak, og, yl, br = R["aka"], R["orange"], R["yellow"], R["brick"]
    ku, cw, wh, md = R["kuro"], R["coolwhite"], R["white"], R["midori"]

    # Straight vertical kiosk side posts (x=6..7, x=40..41, y=9..42)
    for px0 in (6, 40):
        c.rect(px0, 9, px0 + 1, 42, wd[1])
        c.vline(px0 + 1, 9, 42, cd[4])

    # Hanging utensil cross-rail under hood (y=12)
    c.hline(8, 39, 12, wd[2])
    # Hanging brass soup ladle (x=31) & dried herb bundle (x=36)
    c.vline(31, 12, 17, R["cha"][6])
    c.ellipse(31, 18, 1.6, 1.2, R["cha"][7])
    c.poly([(35, 13), (37, 13), (38, 18), (34, 18)], md[3])
    c.vline(36, 13, 17, md[5])

    # 3/4 Wooden counter top plane (y=24..31, 8px deep!) + front paneled skirt (y=32..42)
    c.rect(4, 24, 43, 31, fw[2])
    c.rect(5, 24, 42, 30, fw[4])
    c.hline(5, 42, 24, fw[5])
    c.rect(5, 32, 42, 42, wd[2])
    # Recessed Nordic wooden panels on front skirt
    for bx0, bx1 in ((8, 22), (25, 39)):
        c.rect(bx0, 34, bx1, 40, wd[1])
        c.rect(bx0 + 1, 35, bx1 - 1, 39, wd[3])
        c.hline(bx0 + 1, bx1 - 1, 35, cd[3])

    # Left: cast-iron fire brazier + large hammered copper kettle (x=10..21)
    c.rect(11, 26, 20, 29, ku[2])
    c.hline(11, 20, 26, ku[4])
    # Copper kettle body & domed lid
    c.ellipse(15.5, 23.0, 5.2, 4.2, ak[3])
    c.ellipse(15.0, 22.5, 4.3, 3.4, ak[5])
    c.ellipse(14.0, 21.2, 2.2, 1.6, ak[7])  # copper highlight
    c.ellipse(15.5, 18.8, 3.2, 1.4, ak[4])  # lid rim
    c.px(15, 17, yl[4])  # brass finial
    # Curved kettle spout on left & iron handle arch
    c.line(10, 23, 8, 20, ak[5])
    c.px(8, 19, ak[7])
    c.ellipse_ring(15.5, 18.0, 4.2, 3.0, ku[2], 32)

    # Center: simmering iron stew pot with ladle handle sticking out (x=22..29)
    c.ellipse(25.5, 27.0, 3.8, 2.4, ku[2])
    c.ellipse(25.5, 25.5, 3.8, 2.0, ku[3])
    c.ellipse(25.5, 25.5, 2.8, 1.3, og[4])  # golden stew inside
    c.line(27, 25, 30, 21, cd[5])  # wooden ladle handle

    # Right: stacked terracotta clay mugs & honey crock (x=31..40)
    for mx, my in ((32, 27), (36, 28), (34, 24)):
        c.rect(mx, my, mx + 3, my + 2, br[3])
        c.hline(mx, mx + 3, my, br[6])
        c.vline(mx + 1, my, my + 2, br[5])
    # Small wax-sealed honey pot
    c.rect(38, 25, 40, 28, R["cha"][5])
    c.hline(38, 40, 25, yl[5])

    # Narrow 3/4 timber roof hood (x=3..44, y=5..11) + snow pillow cap
    c.rect(3, 5, 44, 11, wd[2])
    c.rect(4, 5, 43, 9, cd[3])
    c.hline(4, 43, 10, wd[1])
    c.snow_pillow(3, 44, 3, 4)
    c.snow_pillow(5, 12, 41, 2)
    c.snow_pillow(35, 42, 41, 2)

    c.outline_silhouette(dw[0], 1, 1, 46, 44)
    c.shadow_under(5, 43, 44, 45, R["ink"][0])

    # Draw bright ember coals & pale rising steam wisps AFTER outlining!
    c.hline(13, 18, 28, og[4])
    c.px(15, 28, yl[5])
    c.px(17, 28, og[5])
    for wx, wy in ((9, 17), (10, 15), (9, 13), (24, 22), (25, 20), (24, 18), (26, 16)):
        c.px(wx, wy, wh[6] if wy % 2 == 0 else cw[4])

    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-mkt-brl (3x2 = 48x32, Class B)
# Cluster of three snow-dusted wooden brine barrels with one open showing silver fish.
# ---------------------------------------------------------------------------
def make_mkt_brl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd, ch = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    st, gl, cw, wh = R["steel"], R["glass"], R["coolwhite"], R["white"]

    def draw_barrel(cx: int, y_top: int, y_bot: int, rx: int, open_fish: bool) -> None:
        # Stave body cylinder
        for y in range(y_top + 3, y_bot + 1):
            bulge = 1 if (y_top + 6 <= y <= y_bot - 3) else 0
            x0, x1 = cx - rx - bulge, cx + rx + bulge
            for x in range(x0, x1 + 1):
                rel = (x - x0) / max(1, x1 - x0)
                col = ch[4] if rel < 0.3 else (ch[3] if rel < 0.7 else wd[2])
                if (x - cx) % 3 == 0:
                    col = wd[1] if rel >= 0.5 else ch[2]
                c.px(x, y, col)
        # Twin forged iron hoops
        for hy in (y_top + 6, y_bot - 3):
            b = 1 if (y_top + 6 <= hy <= y_bot - 3) else 0
            c.hline(cx - rx - b, cx + rx + b, hy, st[1])
            c.hline(cx - rx - b + 1, cx + rx + b - 1, hy - 1, st[3])
            c.px(cx - rx // 2, hy - 1, st[5])

        # 3/4 Elliptical top rim (ry=3.5 -> 7px tall ellipse!)
        c.ellipse(cx, y_top + 3, rx, 3.3, wd[2])
        c.ellipse(cx, y_top + 3, rx - 1, 2.5, cd[4] if not open_fish else gl[2])
        if open_fish:
            # Icy brine + gleaming silver herrings & coarse white salt crystals
            c.ellipse(cx, y_top + 3.2, rx - 1.5, 2.2, gl[3])
            herrings = [
                (cx - 4, y_top + 2, cx - 1, y_top + 4),
                (cx - 2, y_top + 1, cx + 2, y_top + 3),
                (cx + 1, y_top + 3, cx + 4, y_top + 4),
                (cx - 3, y_top + 4, cx + 1, y_top + 5),
            ]
            for hx0, hy0, hx1, hy1 in herrings:
                c.line(hx0, hy0, hx1, hy1, st[5])
                c.px(hx0 + 1, hy0, wh[6])
                c.px(hx1, hy1, gl[5])
            # Coarse salt crust on rim
            c.px(cx - 5, y_top + 3, wh[6])
            c.px(cx + 4, y_top + 2, cw[5])
        else:
            c.hline(cx - rx + 2, cx + rx - 2, y_top + 3, wd[2])

    # Back-left barrel (closed + snow pillow)
    draw_barrel(14, 4, 24, 7, open_fish=False)
    c.snow_pillow(9, 19, 3, 3)

    # Back-right barrel (closed + snow drift & burlap salt pouch)
    draw_barrel(33, 5, 25, 7, open_fish=False)
    c.snow_pillow(29, 38, 4, 3)

    # Front-center open herring brine barrel
    draw_barrel(23, 9, 28, 8, open_fish=True)

    # Snow drifts nestled at ground contact
    c.snow_pillow(7, 14, 24, 2)
    c.snow_pillow(33, 40, 25, 2)

    c.outline_silhouette(dw[0], 4, 1, 43, 29)
    c.shadow_under(8, 40, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-mkt-crt (2x2 = 32x32, Class B)
# Sturdy plank produce crate brimming with pale winter turnips, onions, and frost-dusted cabbage.
# ---------------------------------------------------------------------------
def make_mkt_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    cr, pk, ch, og = R["cream"], R["pink"], R["cha"], R["orange"]
    md, gn, cw, wh = R["midori"], R["green"], R["coolwhite"], R["white"]

    # Crate outer box (straight vertical sides x=4..27)
    # 3/4 open top rim (y=5..15, 11px deep!)
    c.rect(4, 5, 27, 15, wd[2])
    c.rect(5, 6, 26, 14, dw[1])  # dark interior
    c.hline(4, 27, 5, cd[4])

    # Three produce mounds inside 3/4 top opening:
    # Back-right: frosty green cabbages (x=16..25, y=5..11)
    for cx, cy in ((18, 8), (23, 8), (20, 10)):
        c.ellipse(cx, cy, 2.6, 2.2, gn[2])
        c.ellipse(cx - 0.3, cy - 0.3, 1.9, 1.5, md[4])
        c.px(cx - 1, cy - 1, cw[5])  # frost sparkle
        c.px(cx + 1, cy, md[5])

    # Left: pale cream-and-purple winter turnips (x=6..15, y=6..14)
    for tx, ty in ((8, 8), (13, 7), (10, 11), (7, 12), (13, 12)):
        c.ellipse(tx, ty, 2.2, 1.8, cr[4])
        c.ellipse(tx - 0.3, ty - 0.4, 1.6, 1.2, cr[6])
        c.px(tx + 1, ty - 1, pk[3])
        c.px(tx, ty - 2, gn[3])

    # Front-right: golden winter onions (x=16..25, y=10..14)
    for ox, oy in ((17, 12), (21, 12), (24, 13), (19, 13)):
        c.ellipse(ox, oy, 2.0, 1.6, ch[5])
        c.px(ox - 1, oy - 1, og[5])
        c.px(ox, oy - 1, ch[7])

    # Front slatted crate elevation (y=15..26)
    c.rect(4, 15, 27, 26, wd[1])
    c.hline(4, 27, 15, fw[4])  # front lip top edge
    for sy in (17, 21, 24):
        c.hline(5, 26, sy, fw[3])
        c.hline(5, 26, sy + 1, wd[3])
    # Vertical corner posts with iron nails
    for px0 in (4, 25):
        c.rect(px0, 15, px0 + 2, 26, wd[2])
        c.vline(px0 + 1, 15, 26, cd[4])
        for ny in (17, 21, 25):
            c.px(px0 + 1, ny, R["steel"][4])

    # Crisp snow pillow on back-left rim & base corner
    c.snow_pillow(4, 11, 4, 2)
    c.snow_pillow(4, 10, 26, 2)

    c.outline_silhouette(dw[0], 2, 2, 29, 28)
    c.shadow_under(5, 27, 28, 29, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-mkt-scl (2x2 = 32x32, Class B)
# Wooden counter stand supporting a forged brass hanging balance scale and iron weights.
# ---------------------------------------------------------------------------
def make_mkt_scl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, yl, og, st, ku = R["cha"], R["yellow"], R["orange"], R["steel"], R["kuro"]

    # Sturdy 3/4 wooden merchant block stand (x=4..27, top plane y=18..23, front y=24..28)
    c.rect(4, 18, 27, 23, fw[3])
    c.rect(5, 18, 26, 22, fw[4])
    c.hline(5, 26, 18, fw[5])
    c.rect(4, 24, 27, 28, wd[2])
    c.hline(4, 27, 24, wd[1])
    # Short stout block legs
    c.rect(5, 25, 8, 28, cd[3])
    c.rect(23, 25, 26, 28, cd[3])
    c.rect(10, 25, 21, 27, wd[1])

    # Brass scale base plate & vertical forged column (x=15..16, y=4..20)
    c.ellipse(15.5, 20.0, 3.5, 1.8, ch[4])
    c.ellipse(15.5, 19.5, 2.5, 1.2, yl[4])
    c.rect(15, 5, 16, 19, ch[5])
    c.vline(15, 5, 19, yl[5])
    c.px(15, 4, R["white"][6])  # snow fleck on finial

    # Ornate horizontal balance beam (slightly tilted: left x=7,y=6 -> right x=24,y=7)
    c.line(7, 6, 24, 7, yl[5])
    c.line(7, 7, 24, 8, ch[5])
    c.rect(14, 5, 17, 8, og[4])
    c.px(15, 6, yl[5])

    # Left hanging chains & brass pan (loaded with pink salmon cut)
    c.line(7, 7, 5, 14, st[4])
    c.line(8, 7, 10, 14, st[3])
    c.ellipse(7.5, 15.0, 3.8, 1.8, ch[4])
    c.ellipse(7.5, 14.5, 3.2, 1.3, yl[4])
    # Salmon cut on pan
    c.rect(6, 13, 9, 14, R["aka"][5])
    c.px(7, 13, R["white"][5])

    # Right hanging chains & brass pan (holding heavy iron weight)
    c.line(23, 8, 21, 15, st[4])
    c.line(24, 8, 26, 15, st[3])
    c.ellipse(23.5, 16.0, 3.8, 1.8, ch[4])
    c.ellipse(23.5, 15.5, 3.2, 1.3, yl[4])
    # Iron bell weight on right pan
    c.rect(23, 13, 24, 15, ku[3])
    c.px(23, 13, st[5])

    # Extra graduated iron weights lined on wooden counter front
    for wx, wh_h in ((10, 3), (19, 2)):
        c.rect(wx, 21 - wh_h, wx + 1, 21, ku[2])
        c.px(wx, 21 - wh_h, st[5])

    # Snow dust on left corner of merchant block
    c.snow_pillow(4, 9, 17, 2)

    c.outline_silhouette(dw[0], 2, 2, 29, 29)
    c.shadow_under(5, 27, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-mkt-wgn (4x3 = 64x48, Class B)
# Wide runner-mounted merchant sled loaded with banded chests and fur-wrapped bales.
# ---------------------------------------------------------------------------
def make_mkt_wgn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    st, ch, bl, tl = R["steel"], R["cha"], R["blue"], R["tile"]
    sw, yl, og, wh = R["straw"], R["yellow"], R["orange"], R["white"]

    # Back sled runner (slightly higher & darker for 3/4 depth: y=34..36)
    c.hline(8, 52, 35, wd[1])
    c.line(52, 35, 57, 29, wd[2])

    # Sturdy 3/4 Sled Deck Platform (x=6..53, y=27..34)
    c.rect(6, 27, 53, 33, fw[2])
    c.rect(7, 27, 52, 31, fw[4])
    c.hline(7, 52, 27, cd[5])
    c.hline(6, 53, 33, wd[1])

    # Cargo 1 (Center-Back, x=20..41, y=8..27): tall roped blue-canvas trade bale + snow pillow!
    c.chamfer_rect(20, 9, 41, 27, 2, tl[2])
    c.chamfer_rect(21, 9, 40, 25, 2, bl[3])
    c.chamfer_rect(22, 9, 39, 16, 1, bl[4])
    # Hemp rope cross-lashing over bale
    for rx in (25, 31, 36):
        c.vline(rx, 9, 27, sw[4])
        c.vline(rx + 1, 9, 27, ch[5])
    c.hline(20, 41, 18, sw[5])
    c.hline(20, 41, 19, ch[4])
    c.snow_pillow(21, 40, 7, 4)

    # Cargo 2 (Left, x=7..22, y=15..29): iron-banded dark oak chest
    c.rect(7, 15, 22, 21, wd[3])  # 3/4 chest lid top
    c.hline(8, 21, 15, cd[4])
    c.rect(7, 22, 22, 29, wd[1])  # front chest face
    c.rect(8, 23, 21, 28, wd[2])
    for ix in (9, 14, 19):
        c.vline(ix, 15, 29, st[3])
        c.px(ix, 17, st[5])
    c.px(14, 23, yl[4])  # brass lock plate
    c.snow_pillow(8, 17, 14, 2)

    # Cargo 3 (Right-Front, x=38..51, y=16..29): rolled fur pelts & small mead keg
    # Rolled silver & brown fur bundles
    c.chamfer_rect(38, 15, 48, 21, 1, R["stone"][3])
    c.chamfer_rect(39, 15, 47, 19, 1, R["stone"][5])
    c.vline(41, 15, 21, R["red"][3])  # leather strap
    c.vline(45, 15, 21, R["red"][3])
    # Small mead barrel in front right
    c.rect(39, 21, 50, 29, ch[3])
    c.rect(40, 21, 49, 25, ch[5])
    c.vline(42, 21, 29, st[2])
    c.vline(47, 21, 29, st[2])
    c.ellipse(50, 25, 1.8, 3.5, cd[3])

    # Front Sled Side Rail & Vertical Stakes (y=24..34)
    for sx in (8, 18, 28, 38, 48):
        c.rect(sx, 25, sx + 1, 34, wd[2])
        c.px(sx, 25, cd[4])
    c.hline(6, 52, 32, cd[4])

    # Front Birch Sled Runner + Iron Shoe + Curved Norse Prow Scroll (y=24..42)
    # Runner struts
    for tx in (12, 25, 38, 49):
        c.rect(tx, 34, tx + 2, 40, wd[2])
        c.vline(tx, 34, 40, cd[4])
    # Horizontal runner beam & steel bottom shoe
    c.rect(5, 40, 52, 41, cd[4])
    c.hline(5, 53, 42, st[4])
    # Sweeping curved front prow scroll (x=52..59, y=22..41)
    prow = [(52, 41), (55, 39), (58, 35), (59, 30), (57, 25), (54, 24)]
    for i in range(len(prow) - 1):
        c.thick_line(prow[i][0], prow[i][1], prow[i + 1][0], prow[i + 1][1], 1, cd[4])
    c.px(54, 24, yl[4])  # brass dragon-curl tip
    # Hanging travel lantern housing under prow curl (x=54..57, y=27..32)
    c.rect(54, 28, 57, 32, st[1])
    c.hline(54, 57, 28, st[4])

    # Snow spray clumps along front runner & rear tail
    c.snow_pillow(48, 56, 41, 2)
    c.snow_pillow(5, 12, 41, 2)

    c.outline_silhouette(dw[0], 2, 5, 61, 44)
    c.shadow_under(6, 56, 44, 45, R["ink"][0])

    # Warm glowing travel lantern core drawn AFTER outlining!
    c.rect(55, 29, 56, 31, og[4])
    c.px(55, 30, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-mkt-brz (3x2 = 48x32, Class B)
# Heavy stone-ringed market fire pit keeping winter merchants warm with bright orange embers.
# ---------------------------------------------------------------------------
def make_mkt_brz() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st, fg, ku, dw = R["stone"], R["flagstone"], R["kuro"], R["darkwood"]
    rd, og, yl, ch = R["red"], R["orange"], R["yellow"], R["cha"]

    # Stacked granite circular hearth wall (3/4 cylinder: outer rx=19, ry=9)
    # Lower front wall elevation (cy from 17 down to 22)
    for dy in range(6, 0, -1):
        c.ellipse(23.5, 16.5 + dy, 19.0, 9.0, st[1] if dy >= 4 else st[2])
    # Top 3/4 granite ring plane (cy=16.5, rx=19, ry=9)
    c.ellipse(23.5, 16.5, 19.0, 9.0, st[3])
    c.ellipse(23.0, 16.0, 17.8, 8.2, st[4])

    # Individual carved cobble joints & warm inner glow on stone rim
    cobble_angles = [0.2, 0.7, 1.2, 1.75, 2.3, 2.85, 3.4, 3.95, 4.5, 5.1, 5.7]
    for ang in cobble_angles:
        x_in = int(round(23.5 + 13.5 * math.cos(ang)))
        y_in = int(round(16.5 + 6.0 * math.sin(ang)))
        x_out = int(round(23.5 + 18.8 * math.cos(ang)))
        y_out = int(round(16.5 + 8.8 * math.sin(ang)))
        c.line(x_in, y_in, x_out, y_out, st[1])
        if y_out > 17:
            c.vline(x_out, y_out, min(28, y_out + 5), fg[0])
            c.px(min(42, x_out + 1), min(27, y_out + 2), st[4])

    # Warm fire-lit inner stone lip
    c.ellipse(23.5, 16.8, 14.5, 6.6, ch[4])
    # Deep ember pit floor
    c.ellipse(23.5, 17.2, 13.5, 6.0, ku[1])
    c.ellipse(23.5, 17.5, 11.8, 5.0, rd[2])
    c.ellipse(23.5, 17.5, 9.5, 4.0, og[2])

    # Crisscrossed charred spruce logs inside fire pit
    logs = [
        (13, 19, 32, 14),
        (15, 14, 34, 19),
        (18, 20, 29, 13),
    ]
    for lx0, ly0, lx1, ly1 in logs:
        c.thick_line(lx0, ly0, lx1, ly1, 1, dw[1])
        c.line(lx0 + 1, ly0, lx1 - 1, ly1, R["wood"][2])

    # Unmelted snow patches clinging to outer cool bottom edge of granite ring
    c.snow_pillow(5, 11, 23, 2)
    c.snow_pillow(36, 42, 23, 2)

    # Flame silhouette body before outlining so outer tips get subtle warm dark-red/char contour
    flame_tongues = [
        [(16, 17), (18, 9), (21, 17)],
        [(20, 18), (23, 4), (27, 18)],
        [(26, 17), (29, 8), (32, 17)],
        [(13, 17), (15, 12), (17, 18)],
        [(30, 18), (33, 11), (35, 17)],
    ]
    for pts in flame_tongues:
        c.poly(pts, rd[3])

    c.outline_silhouette(ku[0], 2, 2, 45, 29)
    c.shadow_ellipse(23.5, 23.0, 20.0, 7.5, R["ink"][0])

    # Roaring bright orange-gold flames & glowing coals drawn AFTER outlining!
    c.ellipse(23.5, 17.5, 8.5, 3.0, og[4])
    c.ellipse(23.5, 17.5, 5.0, 1.8, yl[4])
    inner_flames = [
        ([(17, 17), (18, 10), (20, 17)], og[4], (18, 13, 16)),
        ([(21, 17), (23, 5), (26, 17)], og[5], (23, 9, 16)),
        ([(27, 17), (29, 9), (31, 17)], og[4], (29, 12, 16)),
        ([(14, 17), (15, 13), (16, 17)], og[4], (15, 15, 16)),
        ([(31, 17), (33, 12), (34, 17)], og[4], (33, 14, 16)),
    ]
    for pts, ocol, (yx, yy0, yy1) in inner_flames:
        c.poly(pts, ocol)
        c.vline(yx, yy0, yy1, yl[5])
        if yx == 23:
            c.vline(24, 11, 16, yl[5])
    # Floating bright ember sparks
    for sx, sy, scol in ((19, 6, og[5]), (25, 3, yl[5]), (28, 6, og[4]), (15, 9, rd[4])):
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# Registry, strict verification & 4x QA sheet builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-mkt-ice", 3, 2, "Class B", make_mkt_ice),
    ("sn-w01-mkt-slm", 3, 3, "Class A", make_mkt_slm),
    ("sn-w01-mkt-stl", 4, 3, "Class A", make_mkt_stl),
    ("sn-w01-mkt-fur", 4, 3, "Class A", make_mkt_fur),
    ("sn-w01-mkt-brw", 3, 3, "Class A", make_mkt_brw),
    ("sn-w01-mkt-brl", 3, 2, "Class B", make_mkt_brl),
    ("sn-w01-mkt-crt", 2, 2, "Class B", make_mkt_crt),
    ("sn-w01-mkt-scl", 2, 2, "Class B", make_mkt_scl),
    ("sn-w01-mkt-wgn", 4, 3, "Class B", make_mkt_wgn),
    ("sn-w01-mkt-brz", 3, 2, "Class B", make_mkt_brz),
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
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN01 Snow North Village - Batch sn01_b06 Winter Market & Smoked Salmon Stalls (4x QA | snow-north.json)",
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
