#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b07.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b07
Title: 강가 나루터·낚시터·통나무배·나무다리·물고기 건조대 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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
# 1. wf-w01-riv-rft (4x3 = 64x48, formClass C)
# Rope-lashed pine log frontier river raft equipped with a patched cloth sail and steering paddle.
# ---------------------------------------------------------------------------
def make_riv_rft() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    st = R["straw"]
    tl = R["teal"]
    gl = R["glass"]
    rt = R["rooftile"]

    # Five parallel 3/4 pine logs staggered slightly for perspective raft deck (y=26..41)
    log_rows = [
        (8, 52, 26),
        (7, 53, 29),
        (6, 54, 32),
        (5, 55, 35),
        (4, 56, 38),
    ]
    for lx0, lx1, ly in log_rows:
        c.hline(lx0, lx1, ly, cd[5])
        c.hline(lx0, lx1, ly + 1, cd[3])
        c.hline(lx0, lx1, ly + 2, wd[2])
        # Cut end-grain rings on left & right ends
        c.rect(lx0 - 1, ly, lx0, ly + 2, cr[4])
        c.px(lx0, ly + 1, cd[4])
        c.rect(lx1, ly, lx1 + 1, ly + 2, cd[4])
    # Front log lower belly & wet waterline
    c.hline(4, 56, 41, dw[2])
    c.hline(6, 55, 42, tl[3])
    for fx in (9, 17, 26, 35, 44, 51):
        c.hline(fx, fx + 2, 42, gl[6])

    # Twin transverse cross-poles & hemp rope lashings binding the 5 logs
    for bx_top, bx_bot in ((15, 11), (45, 49)):
        c.line(bx_top, 26, bx_bot, 40, wd[4])
        c.line(bx_top + 1, 26, bx_bot + 1, 40, cd[4])
        for step in range(5):
            ky = 27 + step * 3
            kx = int(round(bx_top + (bx_bot - bx_top) * (step / 4.0)))
            c.rect(kx, ky, kx + 1, ky + 1, st[4])

    # Small lashed wooden supply crate & coiled rope on left deck (x=17..24, y=23..32)
    c.poly([(17, 25), (23, 25), (24, 23), (18, 23)], cd[5])
    c.rect(17, 26, 23, 31, wd[4])
    c.frame(17, 26, 23, 31, wd[2])
    c.line(18, 26, 22, 30, cd[4])

    # Guy ropes behind sail & central pine mast (x=30..31, y=3..33)
    c.line(30, 5, 13, 28, st[3])
    c.line(31, 5, 47, 29, st[3])
    c.rect(30, 3, 31, 34, wd[4])
    c.vline(30, 3, 34, cd[5])
    c.rect(28, 32, 33, 34, wd[3])  # Mast step collar

    # Billowing patched cream-and-teal square cloth sail (x=17..44, y=6..23)
    c.hline(16, 45, 6, wd[4])  # Upper yardarm spar
    c.hline(16, 45, 5, cd[5])
    for sy in range(7, 24):
        belly = int(round(2.0 * math.sin(math.pi * (sy - 7) / 16.0)))
        xl = 18 - belly
        xr = 44 - belly // 2
        for sx in range(xl, xr + 1):
            if sx < xl + 4 or sy < 10:
                col_s = cr[6]
            elif sx < 33:
                col_s = cr[5]
            else:
                col_s = cr[4]
            c.px(sx, sy, col_s)
    # Stitched teal & rust cloth patches on sail
    c.rect(33, 10, 38, 14, tl[3])
    c.hline(33, 38, 10, tl[4])
    c.rect(21, 16, 25, 20, rt[4])
    c.hline(21, 25, 16, rt[5])
    # Sail vertical seam lines & mast lashing band
    c.vline(28, 7, 23, cr[3])
    c.hline(17, 43, 23, cr[3])

    # Long wooden steering sweep paddle extending off right stern (x=42..60, y=31..44)
    c.rect(47, 31, 48, 35, wd[3])  # Stern oarlock fork
    c.line(42, 31, 56, 40, cd[5])
    c.line(42, 32, 56, 41, wd[3])
    c.poly([(55, 39), (60, 41), (59, 44), (54, 41)], cd[4])
    c.hline(56, 60, 44, gl[5])  # Water splash on paddle blade

    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-riv-can (3x2 = 48x32, formClass B)
# Graceful curved birchbark frontier river canoe resting on shore with wooden paddle and creel.
# ---------------------------------------------------------------------------
def make_riv_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    st = R["straw"]

    # 3/4 Open canoe interior cavity (x=6..41, y=10..19)
    c.ellipse(23.5, 15, 18.0, 4.2, wd[2])
    c.ellipse(23.5, 15.5, 16.5, 3.2, cd[3])
    # Interior cedar hull ribs & three transverse thwarts
    for rx in range(10, 38, 4):
        c.vline(rx, 13, 18, wd[3])
    for tx in (14, 24, 33):
        c.vline(tx, 12, 18, cd[5])

    # Woven wicker creel resting inside canoe midships (x=17..22, y=11..16)
    c.rect(17, 12, 22, 16, st[3])
    c.hline(17, 22, 12, st[5])
    c.hline(17, 22, 14, cd[3])

    # Upturned curved bow (left x=3..9, y=6..20) & stern (right x=38..44, y=6..20) + front birchbark hull side
    for x in range(4, 44):
        norm = (x - 23.5) / 19.5  # -1..1
        arch = norm * norm
        y_gun = int(round(17 - 7 * (arch ** 1.6)))
        y_keel = int(round(24 - 4 * (arch ** 1.4)))
        for y in range(y_gun, y_keel + 1):
            if y == y_gun:
                col_h = cd[4]  # Cedar gunwale trim
            elif y == y_keel:
                col_h = cr[3]
            elif x < 28 and y < y_keel - 1:
                col_h = wh[5] if (y - y_gun) <= 2 else cr[5]
            else:
                col_h = cr[4]
            c.px(x, y, col_h)

    # Curled high bow & stern stem tips sealed with dark spruce pitch & lashing
    c.rect(4, 7, 6, 13, wh[5])
    c.vline(4, 7, 15, dw[2])
    c.px(5, 9, dw[2])
    c.px(5, 12, dw[2])

    c.rect(41, 7, 43, 13, cr[4])
    c.vline(43, 7, 15, dw[2])
    c.px(42, 9, dw[2])
    c.px(42, 12, dw[2])

    # Characteristic horizontal dark birchbark lenticel dashes across white hull
    for lx, ly in ((10, 19), (15, 21), (20, 20), (26, 22), (31, 20), (36, 19)):
        c.hline(lx, lx + 1, ly, wd[2])

    # Rear gunwale rim visible behind interior cavity
    for x in range(8, 40):
        norm = (x - 23.5) / 16.0
        yg = int(round(11 + 1.5 * (1.0 - min(1.0, norm * norm))))
        c.px(x, yg, cd[5])

    # Carved cedar canoe paddle leaning diagonally across front gunwale (x=23..36, y=13..27)
    c.line(23, 13, 31, 22, cd[5])
    c.poly([(30, 21), (36, 25), (34, 27), (29, 23)], cd[4])
    c.px(22, 12, wd[4])  # T-grip handle

    c.shadow_under(8, 39, 25, 26, R["stone"][1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-riv-brg (4x2 = 64x32, formClass B)
# Hand-hewn arched timber frontier creek footbridge with mossy log rails.
# ---------------------------------------------------------------------------
def make_riv_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    st = R["stone"]
    ms = R["moss"]
    sr = R["straw"]

    def arch_y(x: int) -> int:
        norm = (x - 31.5) / 26.0
        return int(round(3.5 * min(1.0, norm * norm)))

    # Rear handrail stanchions & top mossy log rail (drawn behind deck)
    for px0 in (9, 23, 40, 54):
        ay = arch_y(px0)
        c.rect(px0, 4 + ay, px0 + 1, 13 + ay, wd[2])
    for x in range(8, 56):
        ay = arch_y(x)
        c.px(x, 5 + ay, cd[4])
        c.px(x, 6 + ay, wd[2])
        if x in (13, 14, 28, 29, 46, 47):
            c.px(x, 5 + ay, ms[3])

    # Left & right stone creek-bank abutment boulders
    for cx0 in (5, 58):
        c.ellipse(cx0, 21, 4.0, 4.5, st[3])
        c.ellipse(cx0 - 0.5, 20, 3.0, 3.2, st[4])
        c.hline(cx0 - 2, cx0 + 1, 17, ms[3])

    # Arched underside heavy timber stringer beam & shadow arch
    for x in range(8, 56):
        ay = arch_y(x)
        c.vline(x, 19 + ay, 22 + ay, dw[2])
        c.px(x, 19 + ay, wd[3])

    # 3/4 Arched transverse split-log walkway planks (x=6..57)
    plank_idx = 0
    for x in range(6, 58, 3):
        ay = arch_y(x + 1)
        y_top = 11 + ay
        y_bot = 18 + ay
        col_top = cd[5] if plank_idx % 2 == 0 else fw[4]
        col_mid = cd[4] if plank_idx % 2 == 0 else fw[3]
        c.rect(x, y_top, min(57, x + 1), y_bot, col_mid)
        c.hline(x, min(57, x + 1), y_top, col_top)
        c.hline(x, min(57, x + 1), y_bot + 1, wd[3])  # Plank front thickness
        if x + 2 <= 57:
            c.vline(x + 2, y_top, y_bot + 1, dw[1])  # Gap between planks
        plank_idx += 1

    # Moss cushions creeping onto outer bridge planks
    for mx, my in ((8, 15), (9, 15), (10, 16), (52, 15), (53, 16), (54, 15), (26, 12), (27, 12)):
        c.px(mx, my, ms[4])

    # Front timber handrail posts + sagging hemp rope & top log handrail
    for px0 in (8, 22, 41, 55):
        ay = arch_y(px0)
        c.rect(px0, 9 + ay, px0 + 1, 22 + ay, wd[4])
        c.vline(px0, 9 + ay, 22 + ay, cd[5])
        c.hline(px0, px0 + 1, 11 + ay, sr[4])  # Rope lashing knot

    for x in range(7, 57):
        ay = arch_y(x)
        c.px(x, 10 + ay, cd[5])
        c.px(x, 11 + ay, wd[3])
        # Mid-height hemp safety rope
        c.px(x, 15 + ay, sr[4])

    c.shadow_under(3, 10, 26, 27, st[1])
    c.shadow_under(53, 60, 26, 27, st[1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-riv-rod (2x2 = 32x32, formClass B)
# Shoreline forked-branch fishing stand propping bamboo rods beside a wicker creel and bait bucket.
# ---------------------------------------------------------------------------
def make_riv_rod() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    st = R["straw"]
    sl = R["steel"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]
    ms = R["moss"]

    # Mossy river stone & dirt mound anchoring Y-forked rod rest (x=5..12, y=14..28)
    c.ellipse(9, 26, 4.0, 2.0, R["stone"][3])
    c.hline(7, 10, 25, ms[3])
    c.vline(9, 17, 26, wd[3])
    c.vline(8, 17, 26, cd[4])
    c.line(9, 17, 7, 14, cd[5])
    c.line(9, 17, 11, 14, wd[4])

    # Two segmented golden bamboo fishing rods propped diagonally up-right
    c.line(4, 24, 26, 3, st[4])
    c.line(6, 26, 28, 7, cd[5])
    # Bamboo node joints
    for nx, ny in ((11, 17), (17, 11), (22, 6), (14, 19), (20, 14), (25, 10)):
        c.px(nx, ny, wd[3])
    # Small brass reel on front rod
    c.rect(9, 22, 10, 23, R["yellow"][4])

    # Hanging taut fishing lines & red-white bobber floats
    c.vline(26, 4, 12, gl[4])
    c.px(26, 12, wh[6])
    c.px(26, 13, rd[4])
    c.vline(28, 8, 15, gl[4])
    c.px(28, 15, wh[6])
    c.px(28, 16, rd[4])

    # Woven wicker creel basket with leather strap & silver trout tail peeking out (x=11..19, y=19..27)
    c.rect(11, 20, 18, 27, st[3])
    c.hline(11, 18, 20, st[5])
    for wx in range(12, 18, 2):
        c.px(wx, 22, cd[3])
        c.px(wx + 1, 24, cd[3])
    c.vline(14, 20, 25, R["brick"][3])  # Leather buckle strap
    # Silver trout tail sticking out of creel lid
    c.poly([(16, 19), (19, 17), (19, 20)], sl[5])

    # Wooden iron-hooped water/bait bucket on right (x=20..27, y=20..28)
    c.rect(20, 21, 27, 28, wd[4])
    c.vline(21, 21, 28, cd[4])
    c.hline(20, 27, 23, sl[2])
    c.hline(20, 27, 26, sl[2])
    c.ellipse(23.5, 21, 3.5, 1.4, gl[4])
    c.hline(22, 25, 21, gl[6])

    c.shadow_under(5, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-riv-dry (3x2 = 48x32, formClass B)
# Riverside timber drying rack hung with freshly caught silver trout and pink salmon.
# ---------------------------------------------------------------------------
def make_riv_dry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    st = R["straw"]
    sl = R["steel"]
    tl = R["tile"]
    pk = R["pink"]
    rt = R["rooftile"]
    wh = R["white"]

    # Rear A-frame legs (3/4 depth) & secondary rear drying pole
    c.line(8, 5, 12, 26, wd[2])
    c.line(39, 5, 35, 26, wd[2])
    c.hline(8, 39, 8, wd[2])

    # Low wicker catch basket sitting under rack center (x=19..29, y=23..27)
    c.ellipse(24, 26, 5.0, 2.2, st[2])
    c.ellipse(24, 25, 4.8, 1.8, st[4])
    c.hline(21, 26, 25, sl[5])  # Fresh fish lying in basket

    # Five hung river fish dangling from upper cedar ridge bar (y=7..23)
    fish_specs = [
        (13, "trout", 21),
        (19, "salmon", 23),
        (24, "trout", 20),
        (30, "salmon", 22),
        (35, "trout", 21),
    ]
    for fx, kind, y_head in fish_specs:
        # Twine loop & tail fin at top (hung tail-up frontier style)
        c.vline(fx, 7, 9, st[4])
        c.poly([(fx - 2, 9), (fx + 2, 9), (fx, 11)], sl[3] if kind == "trout" else wd[2])
        if kind == "trout":
            # Sleek shimmering silver-blue river trout
            c.ellipse(fx, (11 + y_head) / 2.0, 2.0, (y_head - 11) / 2.0, tl[4])
            c.vline(fx - 1, 12, y_head - 1, sl[6])
            c.vline(fx, 12, y_head - 1, tl[5])
            c.px(fx, 14, tl[2])
            c.px(fx, 17, tl[2])
            c.px(fx, y_head - 1, R["ink"][0])  # Trout eye
        else:
            # Split smoked pink-coral salmon fillet
            c.rect(fx - 2, 11, fx + 1, y_head - 2, pk[3])
            c.vline(fx - 1, 11, y_head - 2, rt[5])
            c.vline(fx + 1, 11, y_head - 2, tl[2])  # Silver-gray skin edge
            for sy in range(13, y_head - 2, 3):
                c.hline(fx - 1, fx, sy, wh[5])  # White fat marbling chevrons
            c.hline(fx - 1, fx, y_head - 1, pk[2])

    # Main horizontal upper cedar ridge pole (x=4..43, y=5..7)
    c.rect(4, 5, 43, 6, wd[4])
    c.hline(4, 43, 5, cd[5])

    # Front A-frame timber legs on left & right + hemp cross lashings
    c.line(8, 4, 4, 28, cd[5])
    c.line(9, 4, 5, 28, wd[4])
    c.rect(7, 5, 9, 7, st[4])

    c.line(39, 4, 43, 28, cd[4])
    c.line(38, 4, 42, 28, wd[3])
    c.rect(38, 5, 40, 7, st[4])

    c.shadow_under(4, 12, 28, 29, R["stone"][1])
    c.shadow_under(35, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-riv-trp (2x2 = 32x32, formClass B)
# Conical woven-willow river fish trap basket partially resting on wet river stones.
# ---------------------------------------------------------------------------
def make_riv_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sr = R["straw"]
    st = R["stone"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]

    # Shallow cyan creek puddle & wet mossy river stones beneath trap (y=19..28)
    c.ellipse(16, 25, 11.0, 3.0, tl[2])
    c.hline(9, 22, 26, gl[5])
    c.ellipse(8, 24, 3.5, 2.2, st[3])
    c.px(7, 23, ms[3])
    c.ellipse(24, 24, 3.8, 2.4, st[4])
    c.hline(23, 25, 22, ms[4])

    # Conical woven-willow fish trap tapering from wide left mouth (x=6, ry=6.5) to narrow tied right tail (x=26, ry=2)
    for x in range(7, 27):
        t = (x - 7) / 19.0
        cy = 16.5 - 1.0 * t
        ry = 6.2 * (1.0 - 0.68 * t)
        y0 = int(round(cy - ry))
        y1 = int(round(cy + ry))
        for y in range(y0, y1 + 1):
            if y <= y0 + 1:
                col_w = sr[5] if (x + y) % 2 == 0 else cd[5]
            elif y >= y1 - 1:
                col_w = cd[2]
            else:
                col_w = sr[3] if (x + y) % 2 == 0 else cd[4]
            c.px(x, y, col_w)

    # Vertical braided willow hoop ribs spaced along cone
    for hx in (11, 16, 21, 25):
        t = (hx - 7) / 19.0
        cy = 16.5 - 1.0 * t
        ry = 6.4 * (1.0 - 0.68 * t)
        c.vline(hx, int(round(cy - ry)), int(round(cy + ry)), wd[3])
        c.px(hx, int(round(cy - ry)), sr[5])

    # Silver fish glimpsed inside willow weave
    c.hline(14, 18, 16, R["steel"][5])
    c.px(18, 16, R["white"][6])

    # Wide 3/4 flared willow funnel entrance mouth on left (cx=7, cy=16.5, rx=3, ry=6.5)
    c.ellipse(7, 16.5, 3.0, 6.5, cd[4])
    c.ellipse(7, 16.5, 2.2, 5.2, sr[4])
    c.ellipse(7.5, 16.5, 1.5, 3.6, dw[1])  # Dark recessed funnel throat

    # Tied tail cord & painted red/wood marker float on right
    c.line(26, 15, 28, 19, sr[4])
    c.rect(27, 19, 28, 21, R["red"][4])

    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-riv-wel (3x3 = 48x48, formClass B)
# Mossy fieldstone frontier village well topped with a cedar-shingle winch roof and oak bucket.
# ---------------------------------------------------------------------------
def make_riv_wel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    pv = R["pavement"]
    fg = R["flagstone"]
    ms = R["moss"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sr = R["straw"]
    tl = R["teal"]
    gl = R["glass"]
    sl = R["steel"]

    # Cylindrical fieldstone well base (x=9..38, y=27..43)
    c.ellipse(23.5, 40.5, 14.5, 3.8, pv[2])
    c.rect(9, 29, 38, 40, pv[2])
    # Individual rounded mossy fieldstones around drum wall
    stones = [
        (12, 33, st[4]), (18, 34, fg[4]), (25, 34, st[5]), (32, 33, st[4]), (36, 33, pv[3]),
        (11, 38, pv[4]), (16, 39, st[4]), (22, 39, st[3]), (29, 39, fg[3]), (35, 38, pv[3]),
        (14, 42, st[3]), (24, 42, fg[3]), (32, 42, pv[3]),
    ]
    for sx, sy, scol in stones:
        c.ellipse(sx, sy, 2.8, 1.8, pv[1])
        c.ellipse(sx, sy, 2.2, 1.3, scol)
        c.px(sx - 1, sy - 1, st[6])
    # Lush moss cushions draped over fieldstones
    for mx, my in ((13, 35), (14, 35), (15, 36), (27, 35), (28, 35), (33, 36), (19, 41), (20, 41)):
        c.px(mx, my, ms[3])
        c.px(mx, my - 1, ms[4])

    # 3/4 Oval stone coping lip & deep sparkling well water inside (cy=29)
    c.ellipse(23.5, 29, 14.5, 4.2, st[5])
    c.ellipse(23.5, 29.3, 13.0, 3.4, st[4])
    c.ellipse(23.5, 29.5, 10.5, 2.4, tl[1])
    c.ellipse(23.5, 29.8, 8.5, 1.7, tl[3])
    c.hline(20, 26, 30, gl[5])

    # Twin timber upright roof posts anchored to well rim (x=11..13 & 34..36, y=13..30)
    c.rect(11, 13, 13, 30, wd[4])
    c.vline(11, 13, 30, cd[5])
    c.rect(34, 13, 36, 30, wd[3])
    c.vline(34, 13, 30, cd[4])

    # Wooden winch roller axle, wound hemp rope, iron crank & oak water bucket (y=19..29)
    c.rect(14, 19, 33, 20, cd[4])
    c.hline(14, 33, 19, cd[5])
    c.rect(21, 18, 25, 21, sr[4])  # Coiled rope drum
    # Iron hand-crank on right post
    c.hline(37, 39, 19, sl[3])
    c.vline(39, 19, 23, sl[3])
    c.hline(39, 41, 23, wd[4])
    # Hanging oak bucket brimming with clear water
    c.vline(23, 21, 23, sr[4])
    c.rect(21, 24, 26, 28, wd[4])
    c.hline(21, 26, 25, sl[3])
    c.hline(21, 26, 27, sl[2])
    c.hline(22, 25, 24, gl[6])

    # Steep pitched 3/4 cedar-shingle canopy roof (x=6..41, y=3..15)
    c.hline(10, 37, 3, cd[6])  # Roof ridge beam
    c.hline(10, 37, 4, cd[5])
    for ry in range(5, 15):
        t = (ry - 5) / 9.0
        xl = int(round(10 - 4 * t))
        xr = int(round(37 + 4 * t))
        base_col = cd[5] if ry < 8 else (cd[4] if ry < 12 else wd[4])
        c.hline(xl, xr, ry, base_col)
        if ry % 2 == 0:
            for sx in range(xl + 1, xr, 4):
                c.px(sx, ry, wd[2])  # Shingle lap seams
    c.hline(6, 41, 15, dw[2])  # Eave shadow
    # Moss patches on cedar shingles
    for mx, my in ((13, 8), (14, 8), (15, 9), (31, 11), (32, 11), (33, 12)):
        c.px(mx, my, ms[4])

    c.shadow_under(9, 38, 44, 45, pv[0])
    c.outline_silhouette(R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-riv-lnt (2x3 = 32x48, formClass B)
# Weathered river-ferry mooring post topped with a warm glowing trail lantern and bell.
# ---------------------------------------------------------------------------
def make_riv_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sr = R["straw"]
    st = R["stone"]
    ms = R["moss"]
    sl = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # Mossy river-stone & timber piling base (x=5..17, y=38..44)
    c.ellipse(11, 42, 6.0, 2.5, st[3])
    c.ellipse(10.5, 41, 5.0, 2.0, st[4])
    c.hline(7, 10, 40, ms[4])
    c.hline(13, 15, 41, ms[3])

    # Heavy weathered cedar mooring post (x=9..13, y=5..41)
    c.rect(9, 6, 13, 41, wd[3])
    c.vline(9, 6, 41, cd[5])
    c.vline(10, 6, 41, cd[4])
    c.vline(13, 6, 41, dw[2])
    c.poly([(9, 5), (13, 5), (14, 6), (8, 6)], cd[5])  # Chamfered cap
    c.hline(9, 13, 4, cd[6])

    # Coiled thick hemp ferry mooring rope & iron mooring ring at lower post (y=29..36)
    for ry in range(30, 36):
        c.hline(8, 14, ry, sr[4] if ry % 2 == 0 else sr[3])
        c.px(9, ry, sr[5])
    # Trailing rope end resting on stone base
    c.line(14, 35, 17, 41, sr[4])
    # Iron mooring ring on left side
    c.ellipse_ring(7, 27, 1.8, 2.0, sl[3], 16)

    # Projecting crossarm & diagonal knee brace (x=14..26, y=8..16)
    c.rect(8, 8, 26, 10, wd[4])
    c.hline(8, 26, 8, cd[5])
    c.line(14, 16, 19, 11, wd[3])
    c.line(14, 15, 18, 11, cd[4])

    # Small bronze ferryman signal bell hung near post (x=15..18, y=11..16)
    c.vline(16, 11, 12, sl[3])
    c.poly([(15, 13), (17, 13), (18, 16), (14, 16)], yl[3])
    c.vline(15, 13, 16, yl[4])
    c.vline(16, 17, 20, rd[3])  # Crimson bell pull cord

    # Hanging wrought-iron ferry beacon lantern on right end of arm (x=20..26, y=11..23)
    c.vline(23, 11, 13, sl[3])
    c.poly([(21, 14), (25, 14), (27, 16), (19, 16)], sl[2])  # Iron lantern roof
    c.px(23, 13, sl[4])
    c.rect(20, 17, 26, 21, rd[3])  # Warm red-amber ferry beacon glass
    c.rect(21, 17, 25, 21, og[4])
    c.vline(20, 17, 21, sl[2])
    c.vline(26, 17, 21, sl[2])
    c.hline(20, 26, 22, sl[2])
    c.px(23, 23, sl[1])

    c.shadow_under(5, 17, 44, 45, st[1])
    c.outline_silhouette(wd[0])

    # Post-outline luminous ferry beacon flame & bronze bell glint
    c.rect(22, 18, 24, 20, yl[5])
    c.px(23, 19, R["white"][6])
    c.px(21, 18, og[5])
    c.px_if_opaque(15, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-riv-rck (3x2 = 48x32, formClass B)
# Cluster of smooth water-worn mossy granite river boulders splashed with sparkling cyan foam.
# ---------------------------------------------------------------------------
def make_riv_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    pv = R["pavement"]
    cw = R["coolwhite"]
    ms = R["moss"]
    fl = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]

    # Sparkling turquoise river splash ring around base of boulders (y=21..28)
    c.ellipse(24, 23, 19.5, 4.8, tl[3])
    c.ellipse(24, 23.5, 17.5, 3.8, gl[5])

    def draw_boulder(cx: float, cy: float, rx: float, ry: float, moss_cap: bool = True) -> None:
        c.ellipse(cx, cy + 1, rx, ry, pv[1])           # Wet dark waterline base
        c.ellipse(cx, cy, rx, ry - 0.5, pv[3])         # Granite mid-shadow
        c.ellipse(cx - 0.8, cy - 0.8, rx * 0.82, ry * 0.76, st[4])
        c.ellipse(cx - 1.5, cy - 1.5, rx * 0.58, ry * 0.52, st[5])
        c.ellipse(cx - 2.2, cy - 2.2, rx * 0.32, ry * 0.28, cw[4])  # Wet granite sheen
        if moss_cap:
            c.ellipse(cx - 0.5, cy - ry * 0.52, rx * 0.52, ry * 0.30, ms[2])
            c.ellipse(cx - 1.0, cy - ry * 0.56, rx * 0.40, ry * 0.22, ms[4])
            c.px(int(cx - 2), int(cy - ry * 0.6), fl[5])

    # Rear-center dominant river boulder
    draw_boulder(23.5, 14.5, 11.0, 8.5, moss_cap=True)
    # Front-left mossy boulder
    draw_boulder(12.5, 19.0, 7.8, 5.8, moss_cap=True)
    # Front-right smooth granite boulder
    draw_boulder(34.5, 19.5, 7.2, 5.4, moss_cap=True)
    # Small wet river cobbles in foreground
    draw_boulder(22.5, 22.5, 4.2, 2.8, moss_cap=False)

    c.outline_silhouette(pv[0])

    # Post-outline sparkling white & cyan water spray droplets
    for fx, fy, fcol in (
        (6, 23, wh[6]), (9, 25, gl[6]), (16, 26, wh[6]), (17, 26, gl[6]),
        (27, 26, wh[6]), (32, 25, gl[6]), (40, 23, wh[6]), (20, 10, cw[5]),
    ):
        c.px_if_opaque(fx, fy, fcol)
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-riv-ltx (3x2 = 48x32, formClass B, decal=True)
# Flat floating emerald river lily pads accented with blooming white-and-pink water lilies.
# ---------------------------------------------------------------------------
def make_riv_ltx() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal: True (flat floating water-lily pads)
    fl = R["foliage"]
    gn = R["green"]
    pk = R["pink"]
    wh = R["white"]
    yl = R["yellow"]

    def draw_pad(cx: float, cy: float, rx: float, ry: float, notch_ang: float) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(c.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(c.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    ang = math.atan2(dy, dx)
                    diff = abs((ang - notch_ang + math.pi) % (2 * math.pi) - math.pi)
                    # Authentic radial V-notch cut all the way to pad center
                    if diff < 0.34 and d2 > 0.04:
                        continue
                    if d2 > 0.76:
                        col_p = fl[4] if (dx + dy) < 0 else fl[2]
                    elif (dx + dy) < -0.25:
                        col_p = gn[4]
                    else:
                        col_p = fl[3]
                    c.px(x, y, col_p)
        c.px(int(round(cx)), int(round(cy)), fl[5])

    # Five naturally arranged 3/4 floating emerald lily pads with radial V-notches
    draw_pad(13.5, 14.0, 8.2, 5.2, 0.55)
    draw_pad(32.0, 11.5, 7.5, 4.8, -2.3)
    draw_pad(25.0, 22.0, 7.2, 4.5, 1.9)
    draw_pad(39.5, 20.5, 4.8, 3.2, -0.7)
    draw_pad(8.5, 23.5, 4.4, 2.8, 2.5)

    #Soft dark foliage water-leaf edge contour before placing bright blooms on top
    c.outline_silhouette(fl[0])

    def draw_lily_flower(cx: int, cy: int, outer_col: RGBA, inner_col: RGBA) -> None:
        for dx, dy in ((-3, 0), (3, 0), (-2, -1), (2, -1), (-2, 1), (2, 1), (0, -2), (0, 2)):
            c.px(cx + dx, cy + dy, outer_col)
        for dx, dy in ((-1, -1), (1, -1), (-1, 0), (1, 0), (0, -1), (-1, 1), (1, 1), (0, 1)):
            c.px(cx + dx, cy + dy, inner_col)
        c.px(cx, cy, yl[5])
        c.px(cx, cy + 1, yl[3])

    # Blooming white-and-pink water lily on left pad + rosy pink water lily on upper-right pad
    draw_lily_flower(14, 12, pk[4], wh[6])
    draw_lily_flower(32, 10, pk[3], pk[5])
    # Closed pink lotus bud near lower-center pad
    c.rect(22, 19, 23, 21, pk[4])
    c.px(22, 19, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-riv-rft", 4, 3, "formClass C", make_riv_rft),
    ("wf-w01-riv-can", 3, 2, "formClass B", make_riv_can),
    ("wf-w01-riv-brg", 4, 2, "formClass B", make_riv_brg),
    ("wf-w01-riv-rod", 2, 2, "formClass B", make_riv_rod),
    ("wf-w01-riv-dry", 3, 2, "formClass B", make_riv_dry),
    ("wf-w01-riv-trp", 2, 2, "formClass B", make_riv_trp),
    ("wf-w01-riv-wel", 3, 3, "formClass B", make_riv_wel),
    ("wf-w01-riv-lnt", 2, 3, "formClass B", make_riv_lnt),
    ("wf-w01-riv-rck", 3, 2, "formClass B", make_riv_rck),
    ("wf-w01-riv-ltx", 3, 2, "formClass B | decal", make_riv_ltx),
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
    cell_w, cell_h = 340, 392
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WF01 River Ferry & Fishing - Batch wf01_b07 Raft, Canoe, Bridge & Well (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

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

    verify_against_catalog("wf01_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
