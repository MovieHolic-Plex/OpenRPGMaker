#!/usr/bin/env python3
"""1-Pass Blank-Slate Pixel-Art Generator for j20_b09 (Winter Kanazawa Yukizuri, Kadomatsu, Illumination & Snow).

Generates 10 sprites into pieces/<id>.png strictly locked to harness/object-gen-v2/palettes/fable-city.json
with binary alpha (0 or 255) and zero #000000 pixels, plus a 4x + 1x inset QA sheet (preview_4x.png).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw["ramps"].items():
        cols: list[RGBA] = []
        for hx in hexes:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> RGBA:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            v = self.buf[y, x]
            return (int(v[0]), int(v[1]), int(v[2]), int(v[3]))
        return CLEAR

    def is_opaque(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h and int(self.buf[y, x, 3]) == 255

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        steps = max(24, int(2 * math.pi * max(rx, ry) * 2))
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def fill_poly(self, pts: Sequence[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k]))
                xb = int(math.floor(xs[k + 1]))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None = None) -> None:
        sc = col or C("pavement", 0)
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d = nx * nx + ny * ny
                if d <= 0.88 or (d <= 1.04 and ((x + y) % 2 == 0)):
                    if not self.is_opaque(x, y):
                        self.px(x, y, sc)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(out_path)


def draw_pine_pad(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    snow_cap: bool = True,
    snow_ratio: float = 0.38,
    seed: int = 0,
) -> set[tuple[int, int]]:
    """Sculpted multi-tuft Japanese pine foliage pad with upper-left snow pillow (not a smooth ellipse)."""
    offsets = [
        (-rx + 3, 1, max(3, rx // 2), max(2, ry - 1)),
        (rx - 3, 1, max(3, rx // 2), max(2, ry - 1)),
        (0, -1, max(4, rx - 2), ry),
        (-rx // 2, -1, max(3, rx // 2), max(2, ry - 1)),
        (rx // 2, 0, max(3, rx // 2), max(2, ry - 1)),
    ]
    mask: set[tuple[int, int]] = set()
    for ox, oy, trx, try_ in offsets:
        for y in range(cy + oy - try_ - 1, cy + oy + try_ + 2):
            for x in range(cx + ox - trx - 1, cx + ox + trx + 2):
                nx = (x - (cx + ox)) / max(1.0, trx)
                ny = (y - (cy + oy)) / max(1.0, try_)
                jag = 0.14 * math.sin((x * 2.3 + y * 1.7 + seed))
                if nx * nx + ny * ny <= 1.0 + jag:
                    if 0 <= x < cv.w and 0 <= y < cv.h:
                        mask.add((x, y))

    snow_pixels: set[tuple[int, int]] = set()
    if not mask:
        return snow_pixels

    for x, y in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        rel_y = (y - (cy - ry)) / max(1.0, 2 * ry)
        rel_x = (x - (cx - rx)) / max(1.0, 2 * rx)
        if is_edge:
            if rel_y < snow_ratio - 0.04 and snow_cap:
                cv.px(x, y, C("coolwhite", 2))
            else:
                cv.px(x, y, C("foliage", 0))
        else:
            needle = ((x * 7 + y * 13 + seed) % 7)
            if rel_y > 0.68 or rel_x > 0.84:
                col = C("foliage", 1 if needle < 4 else 0)
            elif rel_y > 0.42:
                col = C("foliage", 2 if needle < 4 else 1)
            else:
                col = C("foliage", 3 if needle < 5 else 4)
            cv.px(x, y, col)

    if snow_cap:
        for x, y in mask:
            rel_y = (y - (cy - ry)) / max(1.0, 2 * ry)
            rel_x = (x - (cx - rx)) / max(1.0, 2 * rx)
            drip = 0.08 * math.sin(x * 1.3 + seed)
            limit = snow_ratio - 0.08 * rel_x + drip
            if rel_y <= limit:
                snow_pixels.add((x, y))
                top_out = (x, y - 1) not in mask
                bot_snow = rel_y > limit - 0.13
                if top_out:
                    cv.px(x, y, C("coolwhite", 3) if rel_x > 0.68 else C("white", 5))
                elif bot_snow:
                    cv.px(x, y, C("coolwhite", 3))
                elif rel_x < 0.55 and rel_y < 0.22:
                    cv.px(x, y, C("white", 6))
                else:
                    cv.px(x, y, C("coolwhite", 5) if (x + y) % 3 != 0 else C("coolwhite", 4))
    return snow_pixels


# ---------------------------------------------------------------------------
# 1. jp-j20-yukizuri-pine (3x4 = 48x64, formClass B, urbanClass tree-boulevard)
# ---------------------------------------------------------------------------
def gen_yukizuri_pine() -> Canvas:
    cv = Canvas(48, 64)

    # Grounded winter shadow + mossy garden curb & snow-dusted root mound
    cv.shadow_ellipse(25, 58, 17, 5, C("pavement", 0))
    cv.fill_ellipse(23, 57, 13, 4, C("stone", 1))
    cv.fill_ellipse(23, 56, 12, 3.3, C("stone", 3))
    cv.fill_ellipse(23, 56, 9.5, 2.3, C("soil", 1))
    for sx in (12, 15, 19, 23, 27, 31, 34):
        sy = 58 if 16 <= sx <= 30 else 57
        cv.rect(sx - 1, sy, sx + 1, sy + 1, C("stone", 2))
        cv.px(sx - 1, sy - 1, C("coolwhite", 4))
        cv.px(sx, sy - 1, C("white", 5))
    cv.hline(14, 19, 56, C("coolwhite", 4))
    cv.hline(15, 18, 55, C("white", 6))
    cv.hline(27, 32, 56, C("coolwhite", 3))

    # Gnarled Kenrokuen black pine trunk + spreading horizontal limbs
    trunk_pts = [
        (21, 57), (22, 52), (21, 47), (20, 42), (22, 37), (23, 33),
        (26, 33), (25, 37), (24, 42), (25, 47), (26, 52), (27, 57),
    ]
    cv.fill_poly(trunk_pts, C("darkwood", 2))
    for y in range(34, 58):
        for x in range(18, 29):
            if cv.is_opaque(x, y) and y < 56:
                if not cv.is_opaque(x - 1, y):
                    cv.px(x, y, C("darkwood", 1))
                elif not cv.is_opaque(x + 1, y):
                    cv.px(x, y, C("darkwood", 0))
                elif x <= 22:
                    cv.px(x, y, C("wood", 3) if (x + y) % 3 != 0 else C("darkwood", 4))
                elif x == 23:
                    cv.px(x, y, C("darkwood", 3))
                else:
                    cv.px(x, y, C("darkwood", 1))

    # Spreading lower wooden branches & traditional wooden crutch post (hoo-zue)
    cv.line(21, 46, 9, 43, C("darkwood", 1))
    cv.line(21, 45, 9, 42, C("wood", 3))
    cv.line(25, 46, 38, 44, C("darkwood", 0))
    cv.line(25, 45, 38, 43, C("darkwood", 2))
    cv.vline(11, 44, 56, C("cedar", 4))
    cv.vline(12, 44, 56, C("cedar", 2))
    cv.px(11, 43, C("straw", 4))
    cv.px(12, 43, C("straw", 2))

    # Cloud-pruned pine bough tiers positioned lower (y=21..48) so upper yukizuri rope cone (y=6..22)
    # stands out cleanly in open air above the snow-dusted green pads!
    all_snow: set[tuple[int, int]] = set()
    all_snow |= draw_pine_pad(cv, 12, 34, 9, 5, snow_cap=True, snow_ratio=0.35, seed=1)
    all_snow |= draw_pine_pad(cv, 35, 35, 9, 5, snow_cap=True, snow_ratio=0.35, seed=2)
    all_snow |= draw_pine_pad(cv, 24, 29, 11, 5, snow_cap=True, snow_ratio=0.34, seed=3)

    # Broad lower horizontal boughs (characteristic wide Kenrokuen Karasaki-no-matsu silhouette)
    all_snow |= draw_pine_pad(cv, 9, 43, 8, 5, snow_cap=True, snow_ratio=0.36, seed=4)
    all_snow |= draw_pine_pad(cv, 38, 43, 8, 5, snow_cap=True, snow_ratio=0.36, seed=5)
    all_snow |= draw_pine_pad(cv, 19, 40, 9, 5, snow_cap=True, snow_ratio=0.34, seed=6)
    all_snow |= draw_pine_pad(cv, 29, 41, 9, 4, snow_cap=True, snow_ratio=0.34, seed=7)

    # Compact upper pine crown pad at y=23 (leaving y=6..19 open for the dramatic golden rope cone!)
    all_snow |= draw_pine_pad(cv, 24, 23, 7, 4, snow_cap=True, snow_ratio=0.34, seed=8)

    # Central tall cedar/bamboo yukizuri pole (shinbashira) rising high above crown to y=5
    cv.vline(23, 6, 35, C("cedar", 4))
    cv.vline(24, 6, 35, C("cedar", 5))
    cv.vline(25, 6, 35, C("wood", 2))
    # Tuck pole slightly into upper & middle pine clusters
    for dx in (-1, 0, 1):
        cv.px(24 + dx, 24, C("foliage", 2))
        cv.px(24 + dx, 25, C("foliage", 1))
        cv.px(24 + dx, 36, C("foliage", 1))
    cv.hline(23, 25, 23, C("white", 6))

    # Iconic Kanazawa Yukizuri Golden Conical Ropes radiating from top ring (24, 7) to outer boughs
    rope_anchors = [
        (4, 42, True),
        (9, 44, True),
        (12, 32, False),
        (15, 42, True),
        (20, 41, True),
        (24, 42, True),
        (29, 42, True),
        (34, 42, True),
        (36, 33, False),
        (39, 44, True),
        (43, 42, True),
    ]
    apex_x, apex_y = 24, 7
    for ax, ay, is_front in rope_anchors:
        steps = max(abs(ax - apex_x), abs(ay - apex_y))
        for s in range(1, steps + 1):
            t = s / steps
            rx = int(round(apex_x + (ax - apex_x) * t))
            ry = int(round(apex_y + (ay - apex_y) * t))
            if not is_front and 20 <= ry <= 29 and cv.is_opaque(rx, ry):
                continue
            on_snow = (rx, ry) in all_snow
            if on_snow:
                # Warm golden-ochre contrast over white snow pillows so ropes stay razor-sharp!
                col = C("yellow", 2) if s % 2 == 0 else C("yellow", 3)
            elif is_front:
                col = C("yellow", 5) if (rx <= 24 and s % 3 == 0) else C("yellow", 4)
            else:
                col = C("straw", 4) if rx < 24 else C("straw", 3)
            cv.px(rx, ry, col)
        # Golden straw tie-knot on bough tip
        cv.px(ax, ay, C("yellow", 4))
        cv.px(ax, ay + 1, C("yellow", 2))

    # Ornamental woven straw warabocchi finial cap at top of mast (y=2..8)
    cv.rect(22, 6, 26, 8, C("straw", 2))
    cv.hline(22, 25, 6, C("yellow", 4))
    cv.hline(23, 25, 5, C("yellow", 4))
    cv.hline(23, 25, 4, C("yellow", 5))
    cv.px(24, 2, C("yellow", 5))
    cv.hline(23, 25, 3, C("straw", 5))
    cv.px(22, 7, C("yellow", 1))
    cv.px(26, 7, C("yellow", 1))

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j20-kadomatsu-pr (3x3 = 48x48, formClass A)
# ---------------------------------------------------------------------------
def _draw_single_kadomatsu(cv: Canvas, cx: int, base_y: int) -> None:
    """Draw one festive 3/4 New Year Kadomatsu gate ornament centered at cx."""
    cv.shadow_ellipse(cx + 2, base_y - 1, 9.5, 3.5, C("pavement", 0))

    bx0, bx1 = cx - 7, cx + 7
    top_y = base_y - 14
    bot_y = base_y - 2

    # Woven straw barrel wrap (komo-maki)
    for y in range(top_y, bot_y + 1):
        curve = 1 if y >= bot_y - 1 else 0
        for x in range(bx0 + curve, bx1 - curve + 1):
            dx = x - cx
            if x == bx0 + curve or x == bx1 - curve or y == bot_y:
                col = C("straw", 0)
            elif dx <= -4:
                col = C("straw", 3)
            elif dx <= 0:
                col = C("straw", 5) if (x + y) % 2 == 0 else C("straw", 4)
            elif dx <= 4:
                col = C("straw", 3) if y % 2 == 0 else C("straw", 2)
            else:
                col = C("straw", 1)
            cv.px(x, y, col)

    # Three black palm-fiber rope bindings (7-5-3 New Year tradition)
    for ry in (top_y + 3, top_y + 7, top_y + 10):
        cv.hline(bx0 + 1, bx1 - 1, ry, C("kuro", 0))
        cv.px(bx0 + 2, ry, C("kuro", 2))
        cv.px(bx0 + 4, ry, C("kuro", 1))

    # 3/4 Elliptical barrel rim (5px deep ellipse!)
    cv.fill_ellipse(cx, top_y, 7.6, 3.0, C("straw", 1))
    cv.fill_ellipse(cx, top_y, 6.6, 2.2, C("soil", 1))
    cv.stroke_ellipse(cx, top_y, 7.3, 2.8, C("straw", 4))

    # Wide festive dark-green pine needle sprays (matsu) fanning left & right of collar
    pine_clusters = [
        (cx - 8, top_y - 3, 3.2),
        (cx + 8, top_y - 3, 3.2),
        (cx - 6, top_y - 6, 3.6),
        (cx + 6, top_y - 6, 3.6),
        (cx - 3, top_y - 8, 3.8),
        (cx + 3, top_y - 8, 3.8),
        (cx, top_y - 4, 4.5),
    ]
    for px, py, pr in pine_clusters:
        cv.fill_ellipse(px, py, pr + 0.5, pr - 0.5, C("foliage", 0))
        cv.fill_ellipse(px, py, pr - 0.3, pr - 1.0, C("foliage", 2))
        cv.px(int(px - 1), int(py - 1), C("foliage", 4))
        cv.px(int(px), int(py - 1), C("green", 3))

    # Three tall green bamboo stalks (take) with smiling diagonal sogi cuts
    stalks = [
        (cx, top_y - 24, top_y - 3),       # center tallest
        (cx - 4, top_y - 18, top_y - 2),   # front-left medium
        (cx + 4, top_y - 16, top_y - 2),   # front-right shorter
    ]
    for sx, sy_top, sy_bot in stalks:
        for y in range(sy_top + 4, sy_bot + 1):
            node = (y - sy_top) % 6 == 0
            cv.px(sx - 2, y, C("green", 0))
            cv.px(sx - 1, y, C("foliage", 4) if node else C("foliage", 5))
            cv.px(sx, y, C("green", 2) if node else C("green", 3))
            cv.px(sx + 1, y, C("green", 1) if node else C("green", 2))
            cv.px(sx + 2, y, C("green", 0))
        # Diagonal sliced open mouth (sogi: bright inner bamboo ellipse)
        cv.fill_ellipse(sx, sy_top + 3, 2.4, 3.2, C("green", 1))
        cv.fill_ellipse(sx, sy_top + 3, 1.7, 2.4, C("cream", 5))
        cv.px(sx, sy_top + 2, C("cream", 6))
        cv.hline(sx - 1, sx + 1, sy_top + 4, C("straw", 3))
        cv.px(sx, sy_top + 3, C("straw", 2))

    # Festive New Year pleated red-white-gold fan ornament (ogi) + plum blossoms & nandina berries at front
    # Pleated fan crest at (cx-3..cx+3, top_y-3..top_y)
    cv.fill_poly([(cx, top_y + 1), (cx - 4, top_y - 3), (cx + 4, top_y - 3)], C("red", 3))
    cv.hline(cx - 3, cx + 3, top_y - 3, C("white", 6))
    cv.px(cx - 2, top_y - 2, C("red", 4))
    cv.px(cx, top_y - 2, C("yellow", 5))
    cv.px(cx + 2, top_y - 2, C("red", 4))
    cv.px(cx, top_y - 1, C("yellow", 4))
    # Red-and-white mizuhiki knot & golden straw tassels on front of barrel
    ky = top_y + 5
    cv.rect(cx - 1, ky, cx + 1, ky + 1, C("red", 4))
    cv.px(cx, ky, C("white", 6))
    cv.px(cx - 2, ky + 1, C("yellow", 4))
    cv.px(cx + 2, ky + 1, C("yellow", 4))
    # Red nandina berries & white/pink plum florets flanking collar
    for bx, by, bc in (
        (cx - 6, top_y - 1, C("red", 4)), (cx - 5, top_y, C("red", 5)),
        (cx + 6, top_y - 1, C("red", 4)), (cx + 5, top_y, C("red", 3)),
        (cx - 4, top_y - 5, C("white", 6)), (cx + 4, top_y - 4, C("pink", 5)),
    ):
        cv.px(bx, by, bc)


def gen_kadomatsu_pair() -> Canvas:
    cv = Canvas(48, 48)
    _draw_single_kadomatsu(cv, 12, 44)
    _draw_single_kadomatsu(cv, 35, 44)
    return cv


# ---------------------------------------------------------------------------
# 3. jp-j20-winter-bench (4x2 = 64x32, formClass A)
# ---------------------------------------------------------------------------
def gen_winter_bench() -> Canvas:
    cv = Canvas(64, 32)

    # Ground drop shadow beneath bench
    cv.rect(7, 26, 58, 29, C("pavement", 0))
    cv.hline(9, 57, 30, C("pavement", 0))

    # Rear cast-iron leg posts
    for lx in (10, 31, 52):
        cv.rect(lx, 11, lx + 2, 26, C("steel", 0))
        cv.vline(lx + 1, 12, 25, C("steel", 1))

    # Backrest horizontal timber slats (strictly parallel 3/4 orthographic)
    cv.rect(6, 5, 57, 8, C("darkwood", 1))
    cv.hline(7, 56, 6, C("wood", 4))
    cv.hline(7, 56, 7, C("wood", 3))
    cv.rect(6, 10, 57, 13, C("darkwood", 1))
    cv.hline(7, 56, 11, C("wood", 3))
    cv.hline(7, 56, 12, C("wood", 2))
    for sx in (11, 32, 53):
        cv.vline(sx, 5, 13, C("steel", 1))
        cv.px(sx, 6, C("steel", 3))
        cv.px(sx, 11, C("steel", 3))

    # Crisp ridge of fresh white snow along top of backrest (brushed thinner on right)
    for x in range(6, 57):
        if x < 28:
            cv.px(x, 3, C("white", 6) if x % 4 != 0 else C("coolwhite", 5))
            cv.px(x, 4, C("coolwhite", 5))
            if x in (10, 11, 16, 17, 22):
                cv.px(x, 5, C("coolwhite", 3))
        elif x < 39 or x > 50:
            cv.px(x, 4, C("white", 5) if x % 3 != 0 else C("coolwhite", 4))

    # 3/4 Seat Top Plane (y=14..20 -> 7px deep flat horizontal seat!)
    cv.rect(5, 14, 58, 20, C("darkwood", 1))
    for y, tone in ((15, 4), (16, 5), (17, 3), (18, 4), (19, 5)):
        cv.hline(6, 57, y, C("wood", tone))
    cv.hline(6, 57, 17, C("darkwood", 2))
    for gx in (28, 35, 43, 50):
        cv.hline(gx, gx + 3, 15, C("cedar", 4))
        cv.hline(gx + 1, gx + 4, 18, C("cedar", 4))

    # Front 1px bright lip (y=20) + 2px under-seat apron shadow (y=21..22)
    cv.hline(5, 58, 20, C("cedar", 4))
    cv.px(5, 20, C("darkwood", 1))
    cv.px(58, 20, C("darkwood", 1))
    cv.rect(6, 21, 57, 22, C("darkwood", 0))

    # Front cast-iron legs + armrests (offset forward/lower to y=28)
    for ax in (7, 55):
        cv.rect(ax, 11, ax + 2, 19, C("steel", 0))
        cv.hline(ax, ax + 2, 11, C("steel", 4))
        cv.vline(ax + 1, 12, 18, C("steel", 2))
        cv.rect(ax, 21, ax + 2, 28, C("steel", 0))
        cv.vline(ax + 1, 22, 27, C("steel", 3))
        cv.px(ax + 1, 28, C("steel", 1))
    cv.rect(31, 21, 33, 28, C("steel", 0))
    cv.vline(32, 22, 27, C("steel", 2))

    # Left side of seat covered in untouched soft sculpted snow drift (x=6..24, y=13..20)
    for x in range(6, 25):
        y_top = 13 if 8 <= x <= 21 else 14
        y_bot = 20 if x < 22 else 19
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                cv.px(x, y, C("white", 6))
            elif y == y_bot:
                cv.px(x, y, C("coolwhite", 3))
            elif x >= 22:
                cv.px(x, y, C("coolwhite", 4))
            else:
                cv.px(x, y, C("coolwhite", 5) if (x + y) % 4 != 0 else C("white", 6))
    cv.hline(9, 16, 21, C("coolwhite", 2))
    cv.hline(10, 15, 20, C("coolwhite", 4))

    # Cozy knit scarf draped across cleared middle seat & hanging over front edge (x=28..38)
    cv.rect(28, 15, 37, 19, C("navy", 1))
    for x in range(29, 37):
        stripe = C("cream", 5) if x % 3 == 0 else (C("red", 3) if x % 3 == 1 else C("navy", 3))
        cv.vline(x, 15, 19, stripe)
    cv.rect(31, 20, 36, 24, C("navy", 1))
    for y in range(20, 24):
        stripe = C("cream", 5) if y % 2 == 0 else C("navy", 3)
        cv.hline(32, 35, y, stripe)
    cv.px(33, 21, C("red", 4))
    cv.px(34, 23, C("red", 4))
    for fx in (31, 33, 35):
        cv.px(fx, 25, C("cream", 4))

    # Upright glossy red thermos flask (x=42..47, y=8..19) cleanly framed against dark backrest!
    cv.rect(42, 10, 47, 19, C("red", 0))
    cv.vline(43, 11, 18, C("red", 4))
    cv.vline(44, 11, 18, C("red", 5))
    cv.vline(45, 11, 18, C("red", 3))
    cv.vline(46, 11, 18, C("red", 2))
    # Silver stainless shoulder & 3/4 cap on thermos (y=8..10, cleanly below y=5 backrest top!)
    cv.hline(43, 46, 10, C("steel", 5))
    cv.rect(43, 8, 46, 9, C("steel", 1))
    cv.hline(43, 45, 8, C("steel", 6))
    cv.px(44, 9, C("steel", 5))
    cv.px(45, 9, C("steel", 3))
    # Small open cup with hot tea resting beside thermos (x=49..52, y=15..19)
    cv.rect(49, 15, 52, 19, C("steel", 1))
    cv.vline(50, 16, 18, C("steel", 5))
    cv.vline(51, 16, 18, C("steel", 3))
    cv.hline(50, 51, 15, C("orange", 4))

    # Snow tufts at bench feet
    cv.hline(5, 11, 28, C("coolwhite", 4))
    cv.hline(6, 10, 27, C("white", 6))
    cv.hline(53, 58, 28, C("coolwhite", 4))
    cv.hline(54, 57, 27, C("white", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j20-snow-pole-mk (2x4 = 32x64, formClass A)
# ---------------------------------------------------------------------------
def gen_snow_pole() -> Canvas:
    cv = Canvas(32, 64)

    # Roadside snowdrift mound + ground shadow at base
    cv.shadow_ellipse(18, 58, 10, 4, C("pavement", 0))
    cv.fill_ellipse(16, 57, 10, 4.2, C("coolwhite", 2))
    cv.fill_ellipse(16, 56, 9.2, 3.6, C("coolwhite", 4))
    cv.fill_ellipse(15, 55, 7.5, 2.6, C("white", 6))

    # Heavy steel anchor collar emerging from snow
    cv.rect(13, 49, 20, 55, C("steel", 1))
    cv.vline(14, 50, 54, C("steel", 4))
    cv.vline(15, 50, 54, C("steel", 5))
    cv.vline(16, 50, 54, C("steel", 3))
    cv.vline(17, 50, 54, C("steel", 2))
    cv.hline(14, 19, 49, C("steel", 5))
    cv.hline(12, 16, 54, C("white", 6))
    cv.hline(11, 18, 55, C("coolwhite", 5))

    # Main vertical cylindrical snow-depth indicator pole (x=15..19, y=5..49)
    for y in range(5, 49):
        band = ((48 - y) // 6) % 2
        is_seam = ((48 - y) % 6 == 0)
        if band == 0:
            cols = [C("red", 0), C("red", 4), C("red", 5), C("red", 3), C("red", 1)]
        else:
            cols = [C("coolwhite", 1), C("white", 5), C("white", 6), C("coolwhite", 4), C("coolwhite", 2)]
        for dx, col in enumerate(cols):
            cv.px(15 + dx, y, col)
        if is_seam:
            cv.px(16, y, C("kuro", 2))
            cv.px(17, y, C("kuro", 2))
        elif (48 - y) % 3 == 0 and band == 1:
            cv.px(17, y, C("kuro", 3))

    # Top solar blinker / reflector cap on pole apex
    cv.rect(14, 4, 20, 6, C("steel", 1))
    cv.hline(15, 19, 3, C("white", 6))
    cv.px(16, 5, C("yellow", 5))
    cv.px(17, 5, C("orange", 4))

    # Cantilever horizontal steel arm extending left
    cv.rect(5, 9, 19, 11, C("steel", 1))
    cv.hline(5, 18, 9, C("steel", 5))
    cv.hline(6, 16, 8, C("white", 6))
    cv.line(11, 11, 15, 15, C("steel", 2))
    cv.line(12, 11, 15, 14, C("steel", 4))

    # Iconic Snow-Country Downward Arrow Reflector Sign (Kotei Shisenhyo)
    cv.rect(6, 12, 10, 18, C("red", 0))
    cv.rect(7, 13, 9, 18, C("red", 4))
    cv.vline(8, 13, 18, C("white", 6))
    arrow_rows = [
        (18, 4, 12),
        (19, 4, 12),
        (20, 5, 11),
        (21, 6, 10),
        (22, 7, 9),
        (23, 8, 8),
    ]
    for ay, ax0, ax1 in arrow_rows:
        cv.hline(ax0, ax1, ay, C("red", 0))
        if ax1 - ax0 >= 2:
            cv.hline(ax0 + 1, ax1 - 1, ay, C("red", 4))
        if ax1 - ax0 >= 4:
            cv.px(8, ay, C("white", 6))
    cv.px(5, 19, C("white", 6))
    cv.px(11, 19, C("white", 5))
    cv.px(6, 20, C("white", 6))
    cv.px(10, 20, C("white", 5))
    cv.px(7, 21, C("white", 6))
    cv.px(9, 21, C("white", 5))
    cv.px(8, 22, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j20-snow-shovel-b (3x2 = 48x32, formClass A)
# ---------------------------------------------------------------------------
def gen_snow_shovel_bin() -> Canvas:
    cv = Canvas(48, 32)

    # Ground shadow under grit box & angled snow shovel
    cv.rect(6, 26, 44, 29, C("pavement", 0))
    cv.hline(8, 43, 30, C("pavement", 0))

    # Class A Yellow Roadside De-Icing Grit Bin (x=4..32, y=6..27)
    # 1) Deep 3/4 hinged molded lid top plane (y=6..13 -> 8px deep flat/ribbed top!)
    cv.rect(4, 6, 32, 13, C("yellow", 0))
    cv.rect(5, 7, 31, 12, C("yellow", 4))
    for rx in (8, 14, 20, 26):
        cv.rect(rx, 8, rx + 2, 11, C("yellow", 5))
        cv.vline(rx + 2, 8, 11, C("yellow", 3))
    cv.hline(5, 31, 13, C("yellow", 5))
    cv.hline(5, 31, 14, C("yellow", 0))
    cv.hline(5, 31, 15, C("orange", 1))

    # Snow patch resting on upper-left corner of grit bin lid
    cv.rect(5, 6, 15, 9, C("coolwhite", 4))
    cv.hline(6, 14, 6, C("white", 6))
    cv.hline(6, 13, 7, C("white", 6))
    cv.hline(6, 12, 10, C("coolwhite", 3))

    # 2) Vertical front body of yellow grit box (x=5..31, y=16..27)
    cv.rect(5, 16, 31, 27, C("yellow", 0))
    cv.rect(6, 16, 30, 26, C("yellow", 3))
    cv.vline(6, 16, 26, C("yellow", 4))
    cv.vline(29, 16, 26, C("yellow", 2))
    cv.vline(30, 16, 26, C("orange", 2))
    for lx in (10, 25):
        cv.rect(lx, 14, lx + 1, 17, C("kuro", 0))
        cv.px(lx, 15, C("kuro", 3))
    # Municipal grit-box label plaque on front
    cv.rect(13, 18, 23, 23, C("blue", 1))
    cv.rect(14, 19, 22, 22, C("white", 6))
    cv.hline(15, 21, 20, C("blue", 3))
    cv.px(16, 21, C("red", 3))
    cv.hline(18, 20, 21, C("kuro", 2))
    cv.rect(6, 27, 10, 28, C("kuro", 1))
    cv.rect(26, 27, 30, 28, C("kuro", 1))

    # Wide Red Snow-Pusher Shovel leaning diagonally against the grit bin!
    # Angled wooden shaft leaning from upper-left near bin lid (x=33, y=5) down-right to scoop neck (x=38, y=18)
    # Red D-grip handle at top (x=31..35, y=2..6)
    cv.rect(31, 2, 35, 5, C("red", 0))
    cv.hline(32, 34, 2, C("red", 4))
    cv.px(32, 3, C("red", 5))
    cv.px(33, 4, CLEAR)  # open D-grip finger loop!
    # Diagonal ash-wood shovel shaft (y=6..18)
    for sy in range(6, 19):
        sx = 33 + (sy - 6) * 5 // 12
        cv.px(sx - 1, sy, C("wood", 1))
        cv.px(sx, sy, C("cedar", 5))
        cv.px(sx + 1, sy, C("cedar", 3))

    # Wide Sculpted 3/4 Curved Red Poly Snow-Pusher Scoop Blade (x=32..45, y=17..28)
    # Tapered/curved flared scoop silhouette + dark concave inner shadow + central socket boss
    scoop_pts = [(33, 17), (43, 17), (45, 27), (32, 27)]
    cv.fill_poly(scoop_pts, C("red", 3))
    # Outline & curved side flanges of snow scoop
    cv.hline(33, 43, 17, C("red", 0))
    cv.hline(34, 42, 18, C("red", 5))  # sunlit top scoop rim
    cv.line(33, 17, 32, 27, C("red", 0))
    cv.line(34, 18, 33, 26, C("red", 5))  # bright left curved wall
    cv.line(43, 17, 45, 27, C("red", 0))
    cv.line(42, 18, 44, 26, C("red", 1))  # shaded right curved wall
    # Concave scoop bowl ribs & center shaft socket rib
    cv.rect(34, 19, 42, 21, C("red", 2))  # concave top shadow pocket inside scoop
    for rx in (36, 39, 41):
        cv.vline(rx, 20, 25, C("red", 4))
    cv.rect(37, 17, 39, 22, C("red", 1))  # central reinforced shaft socket collar
    cv.vline(38, 17, 21, C("red", 4))
    # Galvanized steel bottom scraper blade edge (y=27..28)
    cv.hline(32, 45, 27, C("steel", 5))
    cv.hline(32, 45, 28, C("steel", 2))
    cv.px(32, 28, C("steel", 0))
    cv.px(45, 28, C("steel", 0))

    # Fresh plowed snow clumps at base of grit box & shovel blade
    cv.rect(28, 26, 33, 28, C("coolwhite", 4))
    cv.hline(29, 32, 26, C("white", 6))
    cv.hline(42, 46, 29, C("coolwhite", 4))
    cv.hline(43, 45, 28, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j20-winter-illum-arch (4x3 = 64x48, formClass A — walkthrough open center!)
# ---------------------------------------------------------------------------
def gen_winter_illum_arch() -> Canvas:
    cv = Canvas(64, 48)

    # Walkthrough guarantee: center passage x=18..45, y=18..47 remains 100% transparent!

    # Ground shadows only under left & right pillar bases
    cv.rect(4, 43, 17, 46, C("pavement", 0))
    cv.rect(47, 43, 60, 46, C("pavement", 0))

    # Left & Right Stone Plinth Bases (x=4..16 and x=47..59, y=36..45)
    for px0 in (4, 47):
        px1 = px0 + 12
        # 3/4 stone slab top (y=36..39 -> 4px top face)
        cv.rect(px0, 36, px1, 39, C("stone", 0))
        cv.rect(px0 + 1, 37, px1 - 1, 38, C("stone", 5))
        cv.hline(px0 + 1, px1 - 1, 39, C("stone", 6))
        cv.hline(px0 + 1, px0 + 5, 36, C("white", 6))
        cv.hline(px0 + 1, px0 + 6, 37, C("coolwhite", 4))
        # Front stone block elevation (y=40..45)
        cv.rect(px0, 40, px1, 45, C("stone", 0))
        cv.rect(px0 + 1, 40, px1 - 1, 44, C("stone", 3))
        cv.hline(px0 + 1, px1 - 1, 40, C("stone", 1))
        cv.vline(px0 + 1, 41, 44, C("stone", 4))
        cv.vline(px0 + 6, 41, 44, C("stone", 2))

    # Wrought-Iron Box-Truss Lattice Pillars (left x=6..15, right x=48..57, y=15..37)
    for lx0 in (6, 48):
        lx1 = lx0 + 9
        cv.rect(lx0, 15, lx1, 37, C("kuro", 0))
        for y in range(16, 36):
            cv.px(lx0 + 1, y, C("kuro", 3))
            cv.px(lx0 + 3, y, C("kuro", 2))  # 3/4 front-left vertical post
            cv.px(lx1 - 1, y, C("kuro", 2))
            if y % 4 == 0:
                cv.hline(lx0 + 1, lx1 - 1, y, C("kuro", 2))
            else:
                for gx in range(lx0 + 2, lx1 - 1):
                    if gx != lx0 + 3:
                        cv.px(gx, y, C("foliage", 1) if (gx + y) % 2 == 0 else C("teal", 0))
        pillar_leds = [
            (lx0 + 2, 17, "gold"), (lx0 + 6, 19, "ice"),
            (lx0 + 4, 22, "ice"),  (lx0 + 7, 25, "gold"),
            (lx0 + 2, 27, "gold"), (lx0 + 6, 30, "ice"),
            (lx0 + 4, 33, "gold"), (lx0 + 7, 35, "ice"),
        ]
        for bx, by, kind in pillar_leds:
            if kind == "gold":
                cv.px(bx, by, C("cream", 6))
                cv.px(bx + 1, by, C("yellow", 4))
                cv.px(bx, by + 1, C("orange", 4))
            else:
                cv.px(bx, by, C("white", 6))
                cv.px(bx - 1, by, C("glass", 5))
                cv.px(bx, by + 1, C("blue", 4))

    # Smooth inner corner brackets joining pillars to arch soffit (strictly outside x=18..45!)
    for dx_sign, ix in ((1, 16), (1, 17), (-1, 47), (-1, 46)):
        dist = 0 if ix in (16, 47) else 1
        cv.vline(ix, 14, 19 - dist * 2, C("kuro", 1))
        cv.px(ix, 16 - dist, C("yellow", 5) if dist == 0 else C("glass", 6))

    # Overhead 3/4 Double-Ribbed Wrought-Iron Illumination Arch Vault (x=5..58, y=2..17)
    for x in range(5, 59):
        nx = (x - 31.5) / 26.5
        arch_rise = int(round(6.5 * (nx * nx)))
        y_top = 2 + arch_rise
        y_mid = 6 + arch_rise
        y_bot = min(11 + arch_rise, 17)

        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                cv.px(x, y, C("kuro", 0))
            elif y < y_mid:
                cv.px(x, y, C("kuro", 2) if (x + y) % 3 == 0 else C("foliage", 1))
            elif y == y_mid:
                cv.px(x, y, C("kuro", 4))
            else:
                cv.px(x, y, C("foliage", 0) if (x + y) % 2 == 0 else C("navy", 0))

        if x % 5 in (0, 1, 2) and y_top >= 2:
            cv.px(x, y_top, C("white", 6))
            cv.px(x, y_top + 1, C("coolwhite", 4))

    # Dense sparkling warm-gold & icy-blue LED fairy lights across the arch vault
    for x in range(7, 57, 3):
        nx = (x - 31.5) / 26.5
        arch_rise = int(round(6.5 * (nx * nx)))
        ly1 = 5 + arch_rise
        ly2 = 9 + arch_rise
        if (x // 3) % 2 == 0:
            cv.px(x, ly1, C("yellow", 5))
            cv.px(x + 1, ly1, C("yellow", 3))
            cv.px(x + 1, ly2, C("cream", 6))
            cv.px(x, ly2, C("orange", 4))
        else:
            cv.px(x, ly1, C("glass", 6))
            cv.px(x + 1, ly1, C("blue", 4))
            cv.px(x + 1, ly2, C("white", 6))
            cv.px(x + 2, ly2, C("glass", 5))

    # Delicate hanging icicle light drops along soffit (y <= 17 so y=18..47 center is open!)
    for ix in range(18, 46, 3):
        nx = (ix - 31.5) / 26.5
        y_soffit = 11 + int(round(6.5 * (nx * nx)))
        drop_len = 3 if (ix // 3) % 2 == 0 else 2
        for dy in range(1, drop_len + 1):
            yy = y_soffit + dy
            if yy <= 17:
                col = C("glass", 6) if dy < drop_len else (C("yellow", 5) if ix % 2 == 0 else C("white", 6))
                cv.px(ix, yy, col)

    # Central Glowing Winter Star / Snowflake Crest Medallion at Arch Crown
    cx, cy = 31, 7
    cv.fill_ellipse(cx + 0.5, cy, 4.4, 4.4, C("navy", 1))
    cv.stroke_ellipse(cx + 0.5, cy, 4.4, 4.4, C("yellow", 3))
    for d in range(-3, 4):
        cv.px(cx + d, cy, C("yellow", 5))
        cv.px(cx, cy + d, C("yellow", 5))
    for d in (-2, -1, 1, 2):
        cv.px(cx + d, cy + d, C("glass", 6))
        cv.px(cx + d, cy - d, C("glass", 6))
    cv.rect(cx, cy, cx + 1, cy, C("white", 6))

    # Strict walkthrough clearance guarantee: center x=18..45, y=18..47 is 100% alpha=0
    for y in range(18, 48):
        for x in range(18, 46):
            cv.buf[y, x] = CLEAR

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j20-frozen-pond-k (4x3 = 64x48, formClass A)
# ---------------------------------------------------------------------------
def gen_frozen_pond() -> Canvas:
    cv = Canvas(64, 48)

    # Outer ground shadow around organic garden rockery rim
    cv.shadow_ellipse(33, 27, 29, 19, C("pavement", 0))

    def pond_dist(x: float, y: float) -> float:
        nx = (x - 31.5) / 23.5
        ny = (y - 25.5) / 14.5
        wobble = 0.08 * math.sin(x * 0.22 + 0.5) + 0.07 * math.cos(y * 0.31)
        return nx * nx + ny * ny + wobble

    # 1) Water & translucent winter shore-ice interior + 4px 3/4 north vertical wet rock wall
    for y in range(7, 43):
        for x in range(5, 59):
            d = pond_dist(x, y)
            if d <= 1.05:
                d_up = pond_dist(x, y - 4)
                if y < 23 and d_up > 1.05:
                    depth_row = y - 10
                    cv.px(x, y, C("kuro", 1) if (x + depth_row) % 3 != 0 else C("stone", 1))
                elif d > 0.54:
                    ice_band = d - 0.54
                    if ice_band < 0.08:
                        cv.px(x, y, C("white", 6) if (x + y) % 2 == 0 else C("glass", 6))
                    elif (x * 3 + y * 5) % 11 == 0:
                        cv.px(x, y, C("white", 5))
                    elif x < 30 and y < 26:
                        cv.px(x, y, C("glass", 6) if (x + y) % 3 != 0 else C("coolwhite", 4))
                    else:
                        cv.px(x, y, C("glass", 5) if (x + y) % 2 == 0 else C("coolwhite", 3))
                else:
                    if d > 0.45:
                        cv.px(x, y, C("glass", 2))
                    elif (x + y * 2) % 7 == 0:
                        cv.px(x, y, C("teal", 1))
                    else:
                        cv.px(x, y, C("glass", 1) if y < 26 else C("glass", 0))

    # 2) Three vivid ornamental Koi Carp swimming beneath clear center water
    kohaku_body = [
        (26, 23, C("white", 5)), (27, 23, C("white", 6)), (28, 22, C("red", 4)),
        (29, 22, C("red", 5)),   (30, 22, C("white", 6)), (31, 21, C("red", 4)),
        (32, 21, C("red", 5)),   (33, 21, C("white", 6)),
        (27, 24, C("white", 4)), (28, 23, C("red", 3)),   (29, 23, C("red", 4)),
        (30, 23, C("coolwhite", 4)), (31, 22, C("red", 3)), (32, 22, C("white", 5)),
        (25, 24, C("glass", 5)), (25, 22, C("white", 5)),
        (30, 20, C("glass", 5)), (31, 23, C("glass", 5)),
    ]
    for kx, ky, kc in kohaku_body:
        cv.px(kx, ky, kc)

    ogon_body = [
        (32, 28, C("yellow", 5)), (33, 28, C("orange", 4)), (34, 28, C("yellow", 5)),
        (35, 29, C("orange", 4)), (36, 29, C("orange", 3)), (37, 30, C("yellow", 4)),
        (33, 29, C("orange", 3)), (34, 29, C("orange", 4)), (35, 30, C("orange", 2)),
        (38, 29, C("yellow", 5)), (38, 31, C("orange", 4)),
        (33, 27, C("yellow", 4)), (34, 30, C("orange", 3)),
    ]
    for kx, ky, kc in ogon_body:
        cv.px(kx, ky, kc)

    for kx, ky, kc in (
        (21, 27, C("glass", 4)), (22, 27, C("red", 4)), (23, 28, C("red", 5)),
        (24, 28, C("white", 5)), (25, 29, C("glass", 5)),
    ):
        cv.px(kx, ky, kc)

    cv.hline(23, 25, 19, C("glass", 5))
    cv.hline(36, 38, 25, C("glass", 4))
    cv.line(16, 22, 19, 24, C("white", 6))
    cv.line(43, 28, 47, 30, C("white", 5))

    # 3) Organic Japanese Garden Rockery (Iwagumi): varied large anchor boulders, mossy dark stones & cobbles
    # (cx, cy, rx, ry, snow_amount: 0=mossy bare stone, 1=light frost dust, 2=thick snow pillow)
    boulders = [
        (14, 10, 7.2, 4.5, 2),  # Large feature boulder behind bamboo spout
        (23, 8,  4.8, 3.2, 1),
        (31, 8,  6.5, 3.6, 2),
        (39, 8,  4.2, 3.0, 0),  # Dark mossy stone breaking repetition!
        (46, 10, 6.2, 3.9, 2),
        (53, 14, 4.6, 3.6, 1),
        (57, 20, 5.0, 4.8, 2),
        (57, 27, 3.8, 3.5, 0),
        (54, 33, 5.6, 4.0, 2),
        (47, 38, 5.2, 3.5, 1),
        (39, 41, 6.8, 3.6, 2),
        (30, 41, 4.6, 3.2, 1),
        (22, 40, 6.4, 3.8, 2),
        (13, 36, 5.5, 3.9, 2),
        (8,  30, 4.5, 4.0, 0),
        (6,  23, 5.2, 4.6, 2),
        (8,  15, 4.6, 3.8, 1),
    ]
    for idx_b, (bx, by, brx, bry, snow_mode) in enumerate(boulders):
        cv.fill_ellipse(bx, by, brx, bry, C("stone", 0))
        cv.fill_ellipse(bx, by - 0.3, brx - 0.8, bry - 0.8, C("stone", 2))
        cv.fill_ellipse(bx - 0.6, by - 0.8, max(1.2, brx - 1.5), max(1.0, bry - 1.3), C("stone", 3 if snow_mode == 0 else 4))
        if snow_mode == 0:
            # Winter moss accent on bare wet garden rock
            cv.fill_ellipse(bx - 0.5, by - 0.8, max(1.2, brx - 2.2), max(1.0, bry - 2.0), C("moss", 2))
            cv.px(int(bx - 1), int(by - 1), C("moss", 3))
        elif snow_mode == 1:
            # Partial frost/snow dusting on upper-left shoulder of rock
            cv.fill_ellipse(bx - 1.0, by - 1.2, max(1.4, brx - 2.1), max(1.0, bry - 2.2), C("coolwhite", 4))
            cv.px(int(bx - 1), int(by - 2), C("white", 6))
        else:
            # Thick sculpted white winter snow pillow
            cv.fill_ellipse(bx - 0.3, by - 1.3, max(1.6, brx - 1.3), max(1.2, bry - 1.9), C("coolwhite", 4))
            cv.fill_ellipse(bx - 0.7, by - 1.6, max(1.3, brx - 2.1), max(1.0, bry - 2.3), C("white", 6))

    # Small Bamboo Garden Water Spout (Kakehi) on upper-left feature boulder with frozen icicle!
    cv.vline(11, 5, 13, C("green", 1))
    cv.vline(12, 5, 13, C("foliage", 4))
    cv.hline(11, 12, 5, C("white", 6))
    cv.line(10, 9, 19, 13, C("green", 1))
    cv.line(10, 8, 19, 12, C("foliage", 5))
    cv.px(13, 9, C("kuro", 0))
    cv.px(13, 10, C("kuro", 0))
    cv.vline(19, 13, 17, C("glass", 6))
    cv.px(19, 14, C("white", 6))
    cv.px(20, 13, C("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j20-winter-brazier (2x2 = 32x32, formClass A)
# ---------------------------------------------------------------------------
def gen_winter_brazier() -> Canvas:
    cv = Canvas(32, 32)

    cv.shadow_ellipse(17, 27, 11, 4, C("pavement", 0))
    for fx, fy in ((8, 27), (15, 29), (23, 27)):
        cv.rect(fx, fy - 1, fx + 2, fy, C("darkwood", 0))
        cv.px(fx + 1, fy - 1, C("darkwood", 3))

    # Barrel-shaped Namako-blue glazed ceramic Hibachi body
    for y in range(10, 28):
        bulge = 1 if 14 <= y <= 22 else (0 if 11 <= y <= 25 else -1)
        x0 = 6 - bulge
        x1 = 25 + bulge
        for x in range(x0, x1 + 1):
            dx = x - 15.5
            if x == x0 or x == x1 or y == 27:
                col = C("navy", 0)
            elif dx < -6:
                col = C("glass", 3)
            elif dx < -2:
                col = C("glass", 4) if y < 19 else C("blue", 3)
            elif dx < 3:
                col = C("blue", 3) if y < 21 else C("navy", 2)
            elif dx < 7:
                col = C("navy", 2)
            else:
                col = C("navy", 1)
            cv.px(x, y, col)

    cv.vline(9, 14, 19, C("glass", 5))
    cv.px(10, 14, C("glass", 6))
    cv.px(10, 15, C("glass", 5))
    for x in range(7, 25):
        if x % 3 != 0:
            cv.px(x, 18, C("navy", 1) if x > 16 else C("blue", 2))
        else:
            cv.px(x, 17, C("glass", 5) if x < 16 else C("blue", 4))

    # Cast-iron ring lug handles
    cv.rect(4, 16, 5, 19, C("kuro", 0))
    cv.px(4, 17, C("kuro", 3))
    cv.rect(26, 16, 27, 19, C("kuro", 0))
    cv.px(26, 17, C("kuro", 2))

    # Deep 3/4 Elliptical Ceramic Rim & Ash Bowl Opening (10px tall ellipse!)
    cv.fill_ellipse(15.5, 9.0, 10.2, 4.8, C("navy", 0))
    cv.fill_ellipse(15.5, 9.0, 9.2, 4.0, C("glass", 4))
    for x in range(8, 22):
        if x < 17:
            cv.px(x, 5 if 11 <= x <= 19 else 6, C("glass", 6))
    cv.fill_ellipse(15.5, 9.3, 7.6, 3.0, C("stone", 4))
    cv.fill_ellipse(15.5, 9.2, 6.8, 2.5, C("concrete", 6))
    cv.hline(10, 13, 10, C("stone", 5))
    cv.hline(18, 21, 9, C("stone", 5))

    # Cast-iron trivet prongs (gotoku)
    for gx, gy in ((11, 8), (20, 8), (15, 11)):
        cv.px(gx, gy, C("kuro", 1))
        cv.px(gx, gy - 1, C("steel", 3))

    # Blazing Crimson & Amber Binchotan Charcoal Embers
    cv.rect(12, 8, 19, 10, C("red", 2))
    cv.px(12, 8, C("darkwood", 1))
    cv.px(19, 10, C("darkwood", 1))
    cv.px(14, 7, C("darkwood", 1))
    cv.hline(13, 18, 9, C("red", 4))
    cv.hline(14, 17, 8, C("orange", 4))
    cv.px(15, 9, C("yellow", 5))
    cv.px(16, 8, C("yellow", 4))
    cv.px(14, 9, C("orange", 5))
    cv.px(17, 9, C("red", 5))

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j20-snow-woodpile (4x2 = 64x32, formClass A)
# ---------------------------------------------------------------------------
def _draw_split_log_end(cv: Canvas, x: int, y: int, kind: int) -> None:
    if kind % 3 == 0:
        cv.hline(x + 1, x + 3, y, C("darkwood", 1))
        cv.px(x, y + 1, C("darkwood", 1))
        cv.px(x + 4, y + 1, C("darkwood", 0))
        cv.hline(x + 1, x + 3, y + 1, C("cedar", 5))
        cv.px(x + 2, y + 1, C("cream", 5))
        cv.hline(x, x + 4, y + 2, C("cedar", 3))
        cv.px(x + 1, y + 2, C("cedar", 4))
    elif kind % 3 == 1:
        cv.hline(x, x + 3, y, C("wood", 1))
        cv.hline(x + 1, x + 3, y + 1, C("floorwood", 4))
        cv.px(x + 1, y + 1, C("cedar", 6))
        cv.px(x, y + 1, C("darkwood", 1))
        cv.hline(x + 1, x + 2, y + 2, C("floorwood", 3))
        cv.px(x + 3, y + 2, C("darkwood", 1))
    else:
        cv.rect(x, y, x + 3, y + 2, C("darkwood", 1))
        cv.rect(x + 1, y + 1, x + 2, y + 2, C("cedar", 4))
        cv.px(x + 1, y + 1, C("cream", 5))


def gen_snow_woodpile() -> Canvas:
    cv = Canvas(64, 32)

    cv.rect(5, 26, 60, 29, C("pavement", 0))
    cv.hline(7, 59, 30, C("pavement", 0))

    cv.rect(5, 11, 50, 27, C("darkwood", 0))
    cv.rect(6, 26, 49, 27, C("wood", 2))
    cv.hline(6, 49, 26, C("wood", 4))
    for px in (7, 20, 34, 47):
        cv.rect(px, 27, px + 2, 28, C("darkwood", 1))

    row_idx = 0
    for ly in (23, 20, 17, 14):
        x_cursor = 8 + (1 if row_idx % 2 == 1 else 0)
        k = row_idx * 5
        while x_cursor <= 43:
            _draw_split_log_end(cv, x_cursor, ly, k)
            x_cursor += 5
            k += 1
        row_idx += 1

    cv.hline(8, 47, 12, C("darkwood", 0))
    cv.hline(8, 47, 13, C("darkwood", 1))

    for vx in (5, 27, 48):
        cv.rect(vx, 11, vx + 2, 28, C("darkwood", 0))
        cv.vline(vx + 1, 12, 27, C("wood", 3))
        if vx == 5:
            cv.vline(vx, 12, 27, C("wood", 4))

    tarp_pts = [(38, 11), (50, 11), (51, 23), (44, 24), (40, 19)]
    cv.fill_poly(tarp_pts, C("blue", 1))
    cv.line(39, 12, 44, 22, C("blue", 3))
    cv.line(40, 12, 45, 22, C("blue", 4))
    cv.line(44, 12, 49, 21, C("blue", 3))
    cv.line(47, 12, 50, 19, C("blue", 2))
    cv.px(44, 23, C("yellow", 4))
    cv.vline(44, 24, 27, C("straw", 3))

    # Deep 3/4 Sloped Snow-Capped Eaves Roof Plane (9px deep!)
    cv.rect(3, 10, 52, 11, C("wood", 1))
    cv.hline(4, 51, 10, C("wood", 4))
    cv.rect(4, 4, 51, 9, C("coolwhite", 4))
    cv.hline(5, 50, 3, C("white", 6))
    cv.rect(4, 4, 48, 6, C("white", 6))
    cv.hline(4, 51, 9, C("coolwhite", 3))
    for sx in (11, 22, 35, 45):
        cv.hline(sx, sx + 4, 7, C("white", 6))
    for ix in (9, 17, 25, 33, 42):
        cv.px(ix, 11, C("glass", 6))
        cv.px(ix, 12, C("white", 6))
        if ix in (17, 33):
            cv.px(ix, 13, C("glass", 5))

    # Rustic Cedar Chopping Block beside woodpile
    cv.rect(52, 20, 59, 28, C("darkwood", 1))
    cv.vline(53, 21, 27, C("wood", 3))
    cv.vline(54, 21, 27, C("wood", 4))
    cv.vline(55, 21, 27, C("wood", 2))
    cv.vline(56, 21, 27, C("darkwood", 2))
    cv.fill_ellipse(55.5, 19.5, 3.6, 1.8, C("cedar", 5))
    cv.px(55, 19, C("cream", 5))
    cv.hline(51, 55, 28, C("coolwhite", 4))
    cv.hline(4, 9, 28, C("coolwhite", 4))
    cv.hline(5, 8, 27, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j20-frost-cobble-dc (3x2 = 48x32, formClass C — calm walkable ground decal!)
# ---------------------------------------------------------------------------
def gen_frost_cobble_decal() -> Canvas:
    cv = Canvas(48, 32)

    # Calm walkable ground decal palette band (oklab_dl_span <= 19.0, adj_oklab_dl <= 3.0):
    # lane[4] (#969199, L=66.3), lane[5] (#a09ba1, L=69.6),
    # coolwhite[2] (#a4acbe, L=73.8), glass[5] (#86b8c8, L=74.9),
    # pavement[5] (#b2aca8, L=74.7), coolwhite[3] (#c4cad6, L=83.8)
    def in_patch(x: int, y: int) -> bool:
        nx = (x - 23.5) / 22.5
        ny = (y - 15.5) / 14.5
        wob = 0.12 * math.sin(x * 0.35 + y * 0.2) + 0.08 * math.cos(x * 0.21 - y * 0.4)
        return (nx * nx + ny * ny + wob) <= 0.96

    # Fill calm hoarfrost mortar bed
    for y in range(1, 31):
        for x in range(1, 47):
            if in_patch(x, y):
                cv.px(x, y, C("coolwhite", 2))

    # Hand-laid irregular rounded winter cobblestone setts (smooth 2-4px blocks, low-contrast joints)
    row_defs = [
        (2, 6,   [3, 11, 19, 27, 35, 42]),
        (8, 12,  [2, 9, 17, 25, 33, 40, 45]),
        (14, 18, [3, 11, 20, 28, 36, 43]),
        (20, 24, [2, 10, 18, 26, 34, 41]),
        (26, 29, [6, 14, 22, 30, 38]),
    ]
    for r_i, (y0, y1, xs) in enumerate(row_defs):
        for i in range(len(xs) - 1):
            x0 = xs[i] + 1
            x1 = xs[i + 1] - 1
            if x1 - x0 < 3:
                continue
            body_col = C("lane", 5) if (i + r_i) % 2 == 0 else C("pavement", 5)
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if (x in (x0, x1)) and (y in (y0, y1)):
                        continue
                    if not in_patch(x, y):
                        continue
                    if y == y0:
                        col = C("coolwhite", 3) if x < x1 - 1 else C("coolwhite", 2)
                    elif y == y1:
                        col = C("lane", 4)
                    else:
                        col = body_col
                    cv.px(x, y, col)

    # Organic Shallow Frozen Slush Puddle across center-right stones (x=15..39, y=8..23)
    for y in range(8, 24):
        for x in range(14, 40):
            nx = (x - 27.0) / 11.8
            ny = (y - 15.5) / 6.8
            wob = 0.14 * math.sin(x * 0.42) + 0.11 * math.cos(y * 0.55)
            d = nx * nx + ny * ny + wob
            if d <= 1.0 and in_patch(x, y):
                if d > 0.78:
                    cv.px(x, y, C("coolwhite", 3))
                elif (x + y) in (36, 37, 43, 44):
                    cv.px(x, y, C("coolwhite", 3))
                else:
                    cv.px(x, y, C("glass", 5))

    # One half-emerged frost-dusted cobble crest inside puddle
    cv.rect(20, 16, 23, 18, C("lane", 5))
    cv.hline(20, 23, 15, C("coolwhite", 3))

    return cv


# ---------------------------------------------------------------------------
# Batch Orchestration + 4x & 1x Inset QA Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j20-yukizuri-pine",     3, 4, "B", gen_yukizuri_pine),
    ("jp-j20-kadomatsu-pr",      3, 3, "A", gen_kadomatsu_pair),
    ("jp-j20-winter-bench",      4, 2, "A", gen_winter_bench),
    ("jp-j20-snow-pole-mk",      2, 4, "A", gen_snow_pole),
    ("jp-j20-snow-shovel-b",     3, 2, "A", gen_snow_shovel_bin),
    ("jp-j20-winter-illum-arch", 4, 3, "A", gen_winter_illum_arch),
    ("jp-j20-frozen-pond-k",     4, 3, "A", gen_frozen_pond),
    ("jp-j20-winter-brazier",    2, 2, "A", gen_winter_brazier),
    ("jp-j20-snow-woodpile",     4, 2, "A", gen_snow_woodpile),
    ("jp-j20-frost-cobble-dc",   3, 2, "C", gen_frost_cobble_decal),
]


def build_preview_4x(written: list[tuple[str, int, int, str, Path]]) -> None:
    """Render crisp 5x2 QA contact sheet with unscaled 4x nearest-neighbor + 1x inset."""
    cols, rows = 5, 2
    cell_w, cell_h = 308, 348
    pad = 12
    header_h = 38
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad + 4, 11),
        "J20 Batch j20_b09 - Winter Yukizuri, Kadomatsu, Illumination & Snow (4x Nearest + 1x Inset)",
        fill=(235, 240, 248, 255),
    )

    for idx, (item_id, tw, th, fcls, png_path) in enumerate(written):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 41, 54, 255),
            outline=(68, 77, 98, 255),
        )
        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        title = f"{idx + 1}. {item_id}"
        meta = f"{tw}x{th} ({w}x{h}px) | Class {fcls}"
        draw.text((x0 + 10, y0 + 9), title, fill=(238, 242, 250, 255))
        draw.text((x0 + 10, y0 + 23), meta, fill=(160, 174, 198, 255))

        st_x0, st_y0 = x0 + 10, y0 + 40
        st_x1, st_y1 = x0 + cell_w - 11, y0 + cell_h - 11
        draw.rectangle([st_x0, st_y0, st_x1, st_y1], fill=(46, 52, 66, 255))
        for cy in range(st_y0, st_y1, 16):
            for cx in range(st_x0, st_x1, 16):
                if ((cx - st_x0) // 16 + (cy - st_y0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, st_x1), min(cy + 15, st_y1)],
                        fill=(53, 60, 76, 255),
                    )

        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = st_x0 + ((st_x1 - st_x0 + 1) - im4.width) // 2
        py = st_y0 + ((st_y1 - st_y0 + 1) - im4.height) // 2 + 8
        sheet.alpha_composite(im4, (px, py))

        in_w = max(w + 10, 46)
        in_h = max(h + 10, 46)
        ix0 = st_x1 - in_w - 4
        iy0 = st_y0 + 4
        draw.rectangle(
            [ix0, iy0, ix0 + in_w, iy0 + in_h],
            fill=(28, 32, 42, 255),
            outline=(92, 104, 130, 255),
        )
        draw.text((ix0 + 3, iy0 + 2), "1x", fill=(150, 165, 190, 255))
        sheet.alpha_composite(im, (ix0 + (in_w - w) // 2, iy0 + (in_h - h) // 2 + 3))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, int, int, str, Path]] = []
    for item_id, tw, th, fcls, fn in ITEMS:
        cv = fn()
        assert (cv.w, cv.h) == (tw * 16, th * 16), f"{item_id}: expected {tw*16}x{th*16}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / f"{item_id}.png"
        cv.save(out_p)
        written.append((item_id, tw, th, fcls, out_p))
        print(f"Generated {out_p.name} ({cv.w}x{cv.h})")
    build_preview_4x(written)
    print(f"Generated {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
