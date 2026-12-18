#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 Batch j20_b01:
Spring Sakura, Hanami & Nanohana (10 sprites).

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Binary alpha only (0 or 255), zero pure black (#000000 = 0px), strict 3/4 orthographic perspective.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for k, vals in data["ramps"].items():
        ramps[k] = [hex_to_rgba(v) for v in vals]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.r = ramps
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = c

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if thick <= 1:
                self.px(x, y, c)
            else:
                r = thick // 2
                for oy in range(-r, thick - r):
                    for ox in range(-r, thick - r):
                        self.px(x + ox, y + oy, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int] | None) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def ground_shadow(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Crisp 2-step opaque dithered RPG ground contact shadow matching keyaki reference."""
        c_core = self.r["asphalt"][0]
        c_mid = self.r["pavement"][0]
        c_edge = self.r["asphalt"][1]
        x0 = int(math.floor(cx - rx - 2))
        x1 = int(math.ceil(cx + rx + 2))
        y0 = int(math.floor(cy - ry - 2))
        y1 = int(math.ceil(cy + ry + 2))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d = nx * nx + ny * ny
                if d <= 0.72:
                    self.px(x, y, c_core)
                elif d <= 0.94:
                    self.px(x, y, c_mid)
                elif d <= 1.14 and (x + y) % 2 == 0:
                    self.px(x, y, c_edge)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_floret(cv: Canvas, cx: int, cy: int, tone: str = "mid") -> None:
    """Tiny 5px crisp sakura blossom rosette."""
    pk = cv.r["pink"]
    kn = cv.r["kinari"]
    wh = cv.r["white"]
    if tone == "bright":
        pet = wh[5]
        hi = wh[6]
        ctr = pk[3]
    elif tone == "pale":
        pet = pk[5]
        hi = kn[5]
        ctr = pk[3]
    elif tone == "mid":
        pet = pk[4]
        hi = pk[5]
        ctr = pk[2]
    else:
        pet = pk[3]
        hi = pk[4]
        ctr = pk[1]
    cv.px(cx, cy, ctr)
    cv.px(cx - 1, cy, hi)
    cv.px(cx, cy - 1, hi)
    cv.px(cx + 1, cy, pet)
    cv.px(cx, cy + 1, pet)


def sculpt_sakura_lobe(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int,
    *,
    pale_bias: float = 0.0,
    shade_bias: float = 0.0,
) -> None:
    """Sculpt an organic scalloped sakura cloud cluster (not a smooth circle!)."""
    rng = random.Random(seed)
    pk = cv.r["pink"]
    kn = cv.r["kinari"]
    wh = cv.r["white"]

    tufts: list[tuple[float, float, float, float]] = [(cx, cy, rx * 0.80, ry * 0.78)]
    n_ring = 8
    for i in range(n_ring):
        ang = (2.0 * math.pi * i / n_ring) + rng.uniform(-0.22, 0.22)
        dist = rng.uniform(0.45, 0.64)
        tx = cx + math.cos(ang) * rx * dist
        ty = cy + math.sin(ang) * ry * dist
        trx = rx * rng.uniform(0.36, 0.48)
        try_ = ry * rng.uniform(0.36, 0.48)
        tufts.append((tx, ty, trx, try_))

    x0 = int(math.floor(cx - rx * 1.25))
    x1 = int(math.ceil(cx + rx * 1.25))
    y0 = int(math.floor(cy - ry * 1.25))
    y1 = int(math.ceil(cy + ry * 1.25))

    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for tx, ty, trx, try_ in tufts:
                dx = (x - tx) / max(1.0, trx)
                dy = (y - ty) / max(1.0, try_)
                if dx * dx + dy * dy <= 1.0:
                    mask.add((x, y))
                    break

    extra: set[tuple[int, int]] = set()
    for (x, y) in list(mask):
        if (x * 7 + y * 13 + seed) % 5 == 0:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (x + ox, y + oy) not in mask:
                    extra.add((x + ox, y + oy))
                    break
    mask |= extra

    for (x, y) in mask:
        nx = (x - cx) / max(1.0, rx)
        ny = (y - cy) / max(1.0, ry)
        light = -0.58 * nx - 0.74 * ny + pale_bias - shade_bias

        best_tuft_l = -1.0
        for tx, ty, trx, try_ in tufts[1:]:
            tdx = (x - tx) / max(1.0, trx)
            tdy = (y - ty) / max(1.0, try_)
            td2 = tdx * tdx + tdy * tdy
            if td2 < 1.1:
                tl = (1.0 - td2) * 0.26 - 0.14 * tdx - 0.18 * tdy
                if tl > best_tuft_l:
                    best_tuft_l = tl
        if best_tuft_l > -0.5:
            light += best_tuft_l

        grain = (((x // 2) * 11 + (y // 2) * 17 + seed) % 7 - 3) * 0.045
        val = light + grain

        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_bottom_edge = (x, y + 1) not in mask or (x + 1, y + 1) not in mask

        if is_edge:
            if ny > 0.32 or (nx > 0.38 and ny > -0.1) or (is_bottom_edge and ny > 0.05):
                col = pk[1] if val > -0.45 else pk[0]
            elif ny < -0.25 and nx < 0.25:
                col = pk[3] if pale_bias < 0.12 else pk[4]
            else:
                col = pk[2]
        else:
            if val > 0.66:
                col = wh[6] if pale_bias > 0.1 else wh[5]
            elif val > 0.44:
                col = kn[5] if pale_bias > 0.05 else pk[5]
            elif val > 0.20:
                col = pk[5]
            elif val > -0.06:
                col = pk[4]
            elif val > -0.32:
                col = pk[3]
            elif val > -0.56:
                col = pk[2]
            else:
                col = pk[1]
        cv.px(x, y, col)

    for _ in range(4):
        fx = int(round(cx + rng.uniform(-rx * 0.55, rx * 0.25)))
        fy = int(round(cy + rng.uniform(-ry * 0.55, ry * 0.20)))
        if (fx, fy) in mask and (fx + 1, fy + 1) in mask and (fx - 1, fy - 1) in mask:
            tone = "bright" if (pale_bias > 0.08 and fy < cy) else ("pale" if fy <= cy else "mid")
            draw_floret(cv, fx, fy, tone=tone)


def draw_cherry_trunk(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    half_w: int,
    *,
    flare: int = 3,
    lean: float = 0.0,
) -> None:
    """Draw gnarled dark Japanese cherry bark trunk with horizontal lenticel markings & root flare."""
    dw = cv.r["darkwood"]
    wd = cv.r["wood"]
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, y_bot - y_top)
        row_cx = cx + lean * (1.0 - t)
        extra = 0.0
        if t > 0.68:
            extra = ((t - 0.68) / 0.32) ** 1.5 * flare
        x0 = int(round(row_cx - half_w - extra))
        x1 = int(round(row_cx + half_w + extra))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / span
            if x == x0:
                c = dw[1]
            elif x == x1:
                c = dw[0]
            elif u < 0.34:
                c = wd[3] if (y + x) % 5 != 0 else wd[4]
            elif u < 0.64:
                c = dw[4] if (y % 4 != 0) else dw[3]
            else:
                c = dw[2]
            if x0 < x < x1 and y % 4 == 1 and 0.2 <= u <= 0.72 and (y // 4 + x) % 2 == 0:
                c = wd[4] if u < 0.45 else dw[5]
            cv.px(x, y, c)


# ==============================================================================
# 1. jp-j20-sakura-weeping (3x4 = 48x64, formClass B, urbanClass tree-boulevard)
# ==============================================================================
def gen_sakura_weeping(ramps: dict) -> Canvas:
    cv = Canvas(48, 64, ramps)
    pk = ramps["pink"]
    kn = ramps["kinari"]
    dw = ramps["darkwood"]
    wd = ramps["wood"]
    fl = ramps["foliage"]

    cv.ground_shadow(24, 57.5, 16.5, 4.2)

    # Background shaded weeping curtain strands (behind trunk, deep rose-plum depth)
    rear_strands = [(9, 24, 46), (13, 25, 48), (17, 26, 44), (31, 26, 45), (35, 25, 49), (39, 24, 47)]
    for idx, (sx, y0, y1) in enumerate(rear_strands):
        for y in range(y0, y1 + 1):
            sway = int(round(math.sin((y + idx * 3) * 0.22) * 0.6))
            c = pk[0] if y > y1 - 3 else (pk[1] if y > 36 else pk[2])
            cv.px(sx + sway, y, c)
            if (y + idx) % 4 == 0 and y < y1 - 1:
                cv.px(sx + sway + (1 if sx > 24 else -1), y, pk[1])

    # Gnarled cherry trunk & arching boughs
    draw_cherry_trunk(cv, 24, 30, 58, 3, flare=4, lean=-0.4)
    cv.line(23, 34, 13, 24, dw[2], thick=2)
    cv.line(25, 34, 35, 25, dw[1], thick=2)
    cv.line(24, 31, 18, 20, dw[3], thick=2)
    cv.line(24, 31, 30, 21, dw[2], thick=2)
    cv.line(20, 57, 17, 59, dw[2])
    cv.line(24, 57, 24, 59, wd[2])
    cv.line(28, 57, 31, 59, dw[1])

    # Multi-clustered upper dome crown with staggered lower skirt lobes
    sculpt_sakura_lobe(cv, 24, 22, 16.5, 10.5, seed=101, shade_bias=0.24)
    sculpt_sakura_lobe(cv, 11, 22, 8.2, 7.5, seed=102, pale_bias=0.08)
    sculpt_sakura_lobe(cv, 37, 23, 8.2, 7.5, seed=103, shade_bias=0.12)
    sculpt_sakura_lobe(cv, 17, 13, 9.8, 7.2, seed=104, pale_bias=0.12)
    sculpt_sakura_lobe(cv, 31, 14, 9.5, 7.2, seed=105, shade_bias=0.04)
    sculpt_sakura_lobe(cv, 24, 9, 9.2, 6.5, seed=106, pale_bias=0.16)
    sculpt_sakura_lobe(cv, 23, 19, 9.5, 6.8, seed=107, pale_bias=0.06)

    # Staggered mid-skirt drooping tufts bridging dome into weeping strands organically!
    skirt_tufts = [
        (7, 26, 3.6, 4.2, 111, 0.10, 0.0),
        (14, 27, 4.0, 4.5, 112, 0.06, 0.02),
        (20, 26, 3.6, 3.8, 113, 0.04, 0.04),
        (28, 26, 3.6, 3.8, 114, 0.0, 0.08),
        (34, 27, 4.0, 4.5, 115, 0.0, 0.12),
        (41, 26, 3.6, 4.2, 116, 0.0, 0.16),
    ]
    for tx, ty, trx, try_, tseed, pb, sb in skirt_tufts:
        sculpt_sakura_lobe(cv, tx, ty, trx, try_, seed=tseed, pale_bias=pb, shade_bias=sb)

    # Foreground cascading shidarezakura blossom garlands (well-spaced so strands don't fuse horizontally)
    strands = [
        (5,  25, 45, -1.0, 0.12),
        (8,  26, 51, -0.8, 0.16),
        (11, 24, 48, -0.5, 0.13),
        (15, 27, 46, -0.4, 0.08),
        (18, 26, 41, -0.2, 0.04),
        (21, 25, 36,  0.0, 0.02),
        (27, 25, 37,  0.0, -0.04),
        (30, 26, 42,  0.3, -0.06),
        (33, 27, 47,  0.5, -0.08),
        (37, 25, 51,  0.8, -0.10),
        (40, 26, 48,  1.0, -0.14),
        (43, 25, 44,  1.0, -0.18),
    ]
    for idx, (sx, y0, y1, cdx, br) in enumerate(strands):
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            x = int(round(sx + cdx * (t ** 1.25)))
            local_l = br + (1.0 - t) * 0.24 - (sx - 24) * 0.007
            if y % 5 == 2 and y > y0 + 2:
                cv.px(x, y, dw[2] if sx < 24 else dw[1])
            elif (y + idx * 2) % 3 == 0:
                c_hi = kn[5] if local_l > 0.20 else (pk[5] if local_l > 0.04 else pk[4])
                c_md = pk[4] if local_l > 0.04 else pk[3]
                c_sh = pk[2] if local_l > -0.06 else pk[1]
                cv.px(x, y, c_hi if sx < 24 else c_md)
                cv.px(x, min(62, y + 1), c_md)
                if idx % 2 == 0 and y < y1 - 1:
                    cv.px(x - 1 if sx < 24 else x + 1, y, c_hi if sx < 24 else c_sh)
            else:
                c_st = pk[4] if local_l > 0.10 else (pk[3] if local_l > -0.06 else pk[2])
                cv.px(x, y, c_st)
        tx = int(round(sx + cdx))
        cv.px(tx, y1 + 1, pk[4] if sx < 26 else pk[3])

    # Tiny dark branch forks & tender spring leaf buds tucked in upper crown
    for bx, by in ((18, 22), (19, 21), (29, 22), (30, 21), (24, 16)):
        cv.px(bx, by, dw[1])
    for lx, ly in ((14, 15), (28, 12), (34, 18)):
        cv.px(lx, ly, fl[4])
        cv.px(lx - 1, ly, fl[5])

    # Fallen petals on ground shadow
    for px_, py_, pc in (
        (11, 57, pk[4]), (12, 57, pk[5]), (15, 59, pk[5]),
        (29, 58, pk[4]), (33, 57, pk[5]), (34, 57, pk[4]), (36, 59, pk[3]),
    ):
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# 2. jp-j20-sakura-yoshino (3x4 = 48x64, formClass B, urbanClass tree-boulevard)
# ==============================================================================
def gen_sakura_yoshino(ramps: dict) -> Canvas:
    cv = Canvas(48, 64, ramps)
    pk = ramps["pink"]
    dw = ramps["darkwood"]
    fl = ramps["foliage"]

    cv.ground_shadow(24, 57.5, 17.0, 4.2)

    draw_cherry_trunk(cv, 24, 36, 58, 3, flare=4, lean=0.0)
    cv.line(23, 40, 14, 29, dw[2], thick=2)
    cv.line(25, 40, 34, 30, dw[1], thick=2)
    cv.line(24, 38, 22, 26, dw[3], thick=2)
    cv.line(20, 57, 17, 59, dw[2])
    cv.line(28, 57, 31, 59, dw[1])

    # Back/lower shaded canopy lobes
    sculpt_sakura_lobe(cv, 12, 31, 9.5, 7.5, seed=201, pale_bias=0.06, shade_bias=0.10)
    sculpt_sakura_lobe(cv, 36, 31, 9.8, 7.8, seed=202, pale_bias=0.02, shade_bias=0.22)
    sculpt_sakura_lobe(cv, 24, 33, 10.2, 7.0, seed=203, pale_bias=0.02, shade_bias=0.18)

    # Mid-tier billowing cloud clusters
    sculpt_sakura_lobe(cv, 11, 20, 9.5, 8.2, seed=204, pale_bias=0.18)
    sculpt_sakura_lobe(cv, 36, 20, 10.0, 8.2, seed=205, pale_bias=0.08, shade_bias=0.08)

    # Dark cherry branch forks visible in interior canopy gaps
    for bx, by in (
        (19, 28), (20, 29), (21, 30),
        (28, 28), (27, 29), (26, 30),
        (17, 19), (18, 20), (30, 20), (29, 21),
    ):
        cv.px(bx, by, dw[1])
        cv.px(bx, by - 1, dw[2])

    # Upper crown puff & bright foreground sunlit cloud clusters
    sculpt_sakura_lobe(cv, 23, 9, 9.5, 7.2, seed=206, pale_bias=0.22)
    sculpt_sakura_lobe(cv, 17, 22, 9.2, 7.5, seed=207, pale_bias=0.20)
    sculpt_sakura_lobe(cv, 29, 23, 9.2, 7.5, seed=208, pale_bias=0.10, shade_bias=0.04)
    sculpt_sakura_lobe(cv, 23, 16, 8.8, 6.8, seed=209, pale_bias=0.24)

    # Main crotch cherry bark peek right where trunk meets lower boughs
    for bx, by, bc in ((22, 36, dw[3]), (23, 35, dw[2]), (25, 36, dw[1]), (26, 35, dw[1])):
        cv.px(bx, by, bc)

    # Crisp dark separation crevices between overlapping cloud clusters
    crevices = [
        (15, 26), (16, 27), (17, 27),
        (31, 27), (32, 27), (33, 26),
        (18, 14), (19, 15), (28, 15), (29, 14),
        (22, 29), (23, 30), (25, 30),
    ]
    for cx_, cy_ in crevices:
        cv.px(cx_, cy_, pk[1])
        cv.px(cx_ + 1, cy_ + 1, pk[2])

    for lx, ly in ((8, 26), (39, 25), (24, 4), (15, 36), (33, 36)):
        cv.px(lx, ly, fl[4])
        cv.px(lx, ly - 1, fl[5])

    # Natural single & paired fallen petals around trunk base
    for px_, py_, pc in (
        (10, 58, pk[5]), (11, 58, pk[4]), (15, 56, pk[4]), (18, 59, pk[5]),
        (29, 59, pk[4]), (33, 56, pk[5]), (34, 57, pk[4]), (37, 58, pk[3]),
    ):
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# 3. jp-j20-sakura-sapling (2x3 = 32x48, formClass B, urbanClass tree-sidewalk)
# ==============================================================================
def gen_sakura_sapling(ramps: dict) -> Canvas:
    cv = Canvas(32, 48, ramps)
    pk = ramps["pink"]
    dw = ramps["darkwood"]
    wd = ramps["wood"]
    st = ramps["stone"]
    sl = ramps["soil"]
    ms = ramps["moss"]
    sw = ramps["straw"]
    fl = ramps["foliage"]

    cv.ground_shadow(16, 43.5, 11.5, 2.8)
    # Stone sidewalk planter square (x=6..25, y=36..44)
    cv.rect(6, 36, 25, 41, st[4])
    cv.hline(6, 25, 36, st[2])
    cv.hline(7, 24, 37, st[6])
    cv.vline(6, 36, 43, st[2])
    cv.vline(25, 36, 43, st[1])
    cv.rect(8, 38, 23, 40, sl[1])
    cv.hline(8, 23, 38, sl[0])
    cv.hline(9, 21, 39, sl[2])
    cv.hline(7, 24, 41, st[5])
    cv.hline(7, 24, 42, st[3])
    cv.hline(7, 24, 43, st[2])
    cv.hline(6, 25, 44, st[0])
    for jx in (12, 19):
        cv.vline(jx, 41, 43, st[1])

    # Rear bamboo tripod leg
    cv.line(16, 27, 19, 39, ms[2])

    # Slender young cherry sapling trunk
    for y in range(19, 41):
        cv.px(15, y, wd[3] if y % 3 != 0 else wd[4])
        cv.px(16, y, dw[3])
        if y >= 37:
            cv.px(14, y, wd[2])
            cv.px(17, y, dw[2])

    # Straw bark-protection wrap (komo-maki)
    cv.rect(14, 26, 17, 30, sw[4])
    cv.vline(17, 26, 30, sw[2])

    # Triangular Japanese bamboo tree-support frame (支柱 / Mitsudake tripod)
    cv.line(15, 27, 9, 40, ms[4])
    cv.line(14, 27, 8, 40, ms[3])
    cv.line(16, 27, 22, 40, ms[4])
    cv.line(17, 27, 23, 40, ms[2])
    cv.hline(11, 20, 34, sw[3])
    cv.hline(11, 20, 35, ms[2])
    cv.rect(14, 27, 17, 28, dw[0])
    cv.px(15, 27, dw[2])
    cv.rect(10, 34, 11, 35, dw[0])
    cv.rect(20, 34, 21, 35, dw[0])

    # Young sapling forked twigs
    cv.line(15, 21, 10, 16, dw[2])
    cv.line(16, 21, 21, 16, dw[1])

    # Fuller, balanced 5-cluster youthful sakura crown (x=3..28, y=3..23)
    sculpt_sakura_lobe(cv, 9,  15, 6.5, 5.4, seed=301, pale_bias=0.14)
    sculpt_sakura_lobe(cv, 22, 16, 6.5, 5.4, seed=302, shade_bias=0.10)
    sculpt_sakura_lobe(cv, 12, 10, 6.2, 5.0, seed=305, pale_bias=0.18)
    sculpt_sakura_lobe(cv, 19, 10, 6.2, 5.0, seed=303, pale_bias=0.14)
    sculpt_sakura_lobe(cv, 15, 16, 6.2, 5.0, seed=304, pale_bias=0.10)

    for lx, ly in ((6, 11), (24, 11), (16, 4), (8, 20), (23, 20)):
        cv.px(lx, ly, fl[5])
        cv.px(lx + 1, ly, fl[3])

    cv.px(11, 39, pk[5])
    cv.px(18, 40, pk[4])
    cv.px(21, 41, pk[5])
    cv.px(8, 42, pk[4])

    return cv


# ==============================================================================
# 4. jp-j20-hanami-blue-mt (4x3 = 64x48, formClass A) — 100% UNMANNED!
# ==============================================================================
def gen_hanami_blue_mt(ramps: dict) -> Canvas:
    cv = Canvas(64, 48, ramps)
    bl = ramps["blue"]
    nv = ramps["navy"]
    st = ramps["steel"]
    dw = ramps["darkwood"]
    wd = ramps["wood"]
    cd = ramps["cedar"]
    rd = ramps["red"]
    yl = ramps["yellow"]
    or_ = ramps["orange"]
    pk = ramps["pink"]
    wh = ramps["white"]
    cr = ramps["cream"]
    fl = ramps["foliage"]
    as_ = ramps["asphalt"]

    # Strict orthographic 3/4 rectangular blue hanami tarp (x=4..59, y=6..43)
    # Extended up to y=6 so all picnic props sit comfortably ON the blue sheet!
    cv.rect(5, 43, 60, 44, as_[0])
    cv.vline(60, 8, 44, as_[0])
    for x in range(6, 60, 2):
        cv.px(x, 45, as_[1])

    for y in range(6, 42):
        for x in range(4, 60):
            rib = (y % 4 == 2)
            crease = ((x + y * 2) % 19 in (0, 1))
            if crease and 8 < x < 55 and 8 < y < 39:
                c = bl[4] if (x + y) % 2 == 0 else bl[5]
            elif rib:
                c = bl[2] if x > 42 or y > 34 else bl[3]
            else:
                c = bl[3] if (x < 46 and y < 36) else bl[2]
            cv.px(x, y, c)

    # Double-stitched tarp border hem + 2px front folded thickness
    cv.hline(4, 59, 6, bl[1])
    cv.hline(5, 58, 7, bl[4])
    cv.vline(4, 6, 42, bl[1])
    cv.vline(5, 7, 41, bl[4])
    cv.vline(59, 6, 42, nv[1])
    cv.vline(58, 7, 41, bl[2])
    cv.hline(5, 58, 40, bl[4])
    cv.hline(4, 59, 41, bl[1])
    cv.hline(4, 59, 42, nv[0])

    # Subtle folded-up corner flap at bottom-right
    for dy in range(4):
        for dx in range(4 - dy):
            cv.px(56 + dx, 38 + dy, bl[4] if dy == 0 else bl[5])

    # 4 silver metal corner grommets
    for gx, gy in ((6, 8), (57, 8), (6, 39), (55, 39)):
        cv.rect(gx, gy, gx + 1, gy + 1, st[5])
        cv.px(gx, gy, st[6])
        cv.px(gx + 1, gy + 1, st[2])

    # Prop 1 (Class A box): Woven Wicker Picnic Basket sitting firmly on back-center of tarp (x=29..42, y=8..20)
    cv.rect(30, 20, 44, 21, nv[1])
    cv.rect(29, 15, 42, 20, wd[1])
    for y in range(15, 20):
        for x in range(30, 42):
            weave = cd[4] if (x + y) % 2 == 0 else cd[2]
            if y == 15:
                weave = wd[2]
            cv.px(x, y, weave)
    # 6px 3/4 flat top lid (y=8..13) + 1px bright front lid edge (y=14)
    cv.rect(29, 8, 42, 14, wd[2])
    for y in range(9, 14):
        for x in range(30, 42):
            cv.px(x, y, cd[5] if (x + y) % 2 == 0 else cd[4])
    cv.hline(30, 41, 14, cd[6])
    cv.hline(33, 38, 7, wd[2])
    cv.hline(34, 37, 8, cd[6])
    cv.rect(35, 16, 36, 17, yl[4])

    # Prop 2 (Class A box): Tiered Lacquerware Jubako Bento Box (x=9..25, y=12..28)
    cv.rect(10, 28, 27, 29, nv[1])
    cv.rect(9, 12, 25, 27, dw[0])
    cv.rect(10, 13, 24, 21, rd[2])
    cv.hline(10, 24, 13, rd[3])
    cv.vline(17, 14, 20, dw[1])
    cv.hline(11, 23, 17, dw[1])
    # Steamed rice + umeboshi
    cv.rect(11, 14, 16, 16, wh[5])
    cv.px(12, 14, wh[6])
    cv.px(15, 15, wh[6])
    cv.rect(13, 15, 14, 15, rd[3])
    # Golden Tamagoyaki
    cv.rect(18, 14, 23, 16, yl[4])
    cv.hline(18, 23, 14, yl[5])
    cv.px(20, 15, or_[3])
    cv.px(22, 15, or_[3])
    # Pink kamaboko & salmon
    cv.rect(11, 18, 16, 20, pk[4])
    cv.hline(11, 15, 18, pk[5])
    cv.px(13, 19, wh[5])
    cv.px(15, 19, or_[4])
    # Edamame & karaage
    cv.rect(18, 18, 20, 20, fl[4])
    cv.px(18, 18, fl[5])
    cv.rect(21, 18, 23, 20, or_[3])
    cv.px(22, 18, or_[4])

    # 1px front rim + 5px front 2-tier lacquer elevation
    cv.hline(10, 24, 21, rd[4])
    cv.rect(10, 22, 24, 26, dw[1])
    cv.hline(10, 24, 24, rd[2])
    cv.px(14, 23, yl[4])
    cv.px(15, 23, yl[5])
    cv.px(20, 25, yl[4])

    # White napkin + 2 pairs of waribashi chopsticks in paper sleeves
    cv.rect(10, 32, 23, 36, wh[3])
    cv.rect(10, 32, 22, 35, wh[5])
    cv.hline(12, 21, 33, cd[5])
    cv.rect(12, 33, 14, 33, rd[3])
    cv.hline(12, 21, 35, cd[5])
    cv.rect(12, 35, 14, 35, rd[3])

    # Prop 3: Tricolor Hanami Dango Plate (三色団子 — Pink, White, Green!) (x=28..45, y=25..37)
    cv.ellipse(37.0, 33.2, 8.5, 4.6, nv[1])
    cv.ellipse(36.5, 32.0, 8.2, 4.3, wh[2])
    cv.ellipse(36.5, 30.8, 8.2, 4.0, wh[5])
    cv.ellipse(36.5, 31.0, 6.2, 2.7, wh[4])

    # Two distinct skewers of round 3x3 tricolor dango balls
    for idx_s, (sx0, sy0) in enumerate(((30, 28), (31, 32))):
        cv.hline(sx0 + 10, sx0 + 13, sy0 + 1, cd[5])
        cv.px(sx0 + 13, sy0 + 1, wd[3])
        # Pink ball
        cv.rect(sx0 + 1, sy0, sx0 + 3, sy0 + 2, pk[4])
        cv.px(sx0 + 1, sy0, pk[5])
        cv.px(sx0 + 3, sy0 + 2, pk[2])
        # White ball
        cv.rect(sx0 + 4, sy0, sx0 + 6, sy0 + 2, wh[5])
        cv.px(sx0 + 4, sy0, wh[6])
        cv.px(sx0 + 6, sy0 + 2, wh[3])
        # Green yomogi ball
        cv.rect(sx0 + 7, sy0, sx0 + 9, sy0 + 2, fl[4])
        cv.px(sx0 + 7, sy0, fl[5])
        cv.px(sx0 + 9, sy0 + 2, fl[2])

    # Prop 4 (Class A cylinder): Tea Thermos Flask & Two Yunomi Cups (x=46..56, y=10..35)
    cv.ellipse(51.5, 25.0, 4.5, 2.2, nv[1])
    for y in range(13, 25):
        for x in range(47, 55):
            if x == 47:
                c = st[1]
            elif x == 54:
                c = st[0]
            elif y in (16, 17):
                c = rd[4] if x in (48, 49) else (rd[3] if x < 52 else rd[1])
            elif y >= 22:
                c = st[5] if x in (48, 49) else (st[4] if x < 52 else st[2])
            else:
                c = cr[6] if x in (48, 49) else (cr[5] if x < 52 else cr[3])
            cv.px(x, y, c)
    cv.hline(48, 53, 25, st[2])
    # 4px elliptical 3/4 top cap (y=10..13)
    cv.hline(48, 53, 10, st[2])
    cv.hline(47, 54, 11, st[5])
    cv.hline(47, 54, 12, st[6])
    cv.hline(48, 53, 13, st[3])
    cv.rect(49, 11, 52, 12, rd[3])
    cv.px(50, 11, rd[4])

    for cx_cup, cy_cup in ((46, 28), (52, 30)):
        cv.rect(cx_cup + 1, cy_cup + 5, cx_cup + 5, cy_cup + 5, nv[1])
        cv.rect(cx_cup, cy_cup + 1, cx_cup + 4, cy_cup + 4, cr[3])
        cv.vline(cx_cup + 1, cy_cup + 2, cy_cup + 4, cr[5])
        cv.vline(cx_cup + 4, cy_cup + 1, cy_cup + 4, cr[1])
        cv.hline(cx_cup, cx_cup + 4, cy_cup, cr[6])
        cv.hline(cx_cup + 1, cx_cup + 3, cy_cup + 1, fl[4])
        cv.px(cx_cup + 1, cy_cup + 1, fl[5])

    # Scattered fallen pink cherry petals on blue tarp
    for px_, py_, pc in (
        (7, 14, pk[5]), (8, 15, pk[4]), (13, 9, pk[5]), (26, 10, pk[4]),
        (26, 23, pk[5]), (26, 37, pk[4]), (48, 37, pk[5]), (49, 37, pk[4]),
        (54, 37, pk[5]), (44, 16, pk[4]), (7, 28, pk[5]),
    ):
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# 5. jp-j20-sakura-bench (4x2 = 64x32, formClass A)
# ==============================================================================
def gen_sakura_bench(ramps: dict) -> Canvas:
    cv = Canvas(64, 32, ramps)
    cd = ramps["cedar"]
    wd = ramps["wood"]
    dw = ramps["darkwood"]
    st = ramps["steel"]
    kr = ramps["kuro"]
    pk = ramps["pink"]
    wh = ramps["white"]
    as_ = ramps["asphalt"]
    pv = ramps["pavement"]

    # Ground contact shadow underneath bench & legs (y=25..30)
    cv.rect(6, 26, 58, 29, pv[0])
    cv.rect(8, 27, 56, 28, as_[0])
    for x in range(5, 60, 2):
        cv.px(x, 25, as_[1])
        cv.px(x, 30, as_[1])

    # Rear cast-iron legs (recessed slightly inward & higher y=21..25 for crisp 3/4 depth)
    for lx in (8, 31, 53):
        cv.rect(lx, 21, lx + 2, 25, kr[1])
        cv.vline(lx, 21, 25, kr[2])

    # Cast-iron backrest vertical supports (x=8..10, x=31..32, x=53..55)
    for sx in (8, 31, 53):
        cv.rect(sx, 3, sx + 2, 15, kr[1])
        cv.vline(sx, 3, 15, st[3])

    # Vertical Backrest wooden slats (y=4..7 and y=9..12):
    # Shaded slightly deeper than horizontal seat plane so vertical vs horizontal L-angle pops!
    for sy in (4, 9):
        cv.rect(7, sy, 56, sy + 3, wd[2])
        cv.hline(8, 55, sy, cd[5])      # 1px top plank thickness bevel
        cv.hline(8, 55, sy + 1, cd[3])  # vertical front face upper
        cv.hline(8, 55, sy + 2, wd[4])  # vertical front face lower
        cv.hline(7, 56, sy + 3, wd[1])  # bottom shadow edge
        for bx in (9, 31, 54):
            cv.px(bx, sy + 1, st[4])

    # Deep 3/4 Horizontal Seat Top Plane (y=14..20 -> 7px sunlit top plane!) + 2px front apron (y=21..22)
    cv.rect(5, 14, 58, 22, wd[1])
    # Slat 1 (rear horizontal slat, y=14..15, tucked slightly under backrest shadow)
    cv.hline(6, 57, 14, cd[4])
    cv.hline(6, 57, 15, cd[5])
    # Slat 2 (mid horizontal slat, y=16..18, bright sunlit horizontal top!)
    cv.hline(6, 57, 16, wd[2])
    cv.hline(6, 57, 17, cd[6])
    cv.hline(6, 57, 18, cd[5])
    # Slat 3 (front horizontal slat, y=19..20 + bright front edge + 2px front apron y=21..22)
    cv.hline(6, 57, 19, wd[2])
    cv.hline(6, 57, 20, cd[6])
    cv.hline(6, 57, 21, cd[3])
    cv.hline(6, 57, 22, wd[2])
    cv.hline(5, 58, 23, dw[1])

    # Cast-iron 3/4 armrests stepping forward from backrest (x=7/54) out to front legs (x=5/56)!
    # Left armrest
    cv.rect(6, 10, 8, 12, kr[2])
    cv.hline(6, 8, 10, st[4])
    cv.rect(5, 12, 7, 14, kr[2])
    cv.hline(5, 7, 12, st[5])
    cv.rect(5, 14, 7, 28, kr[1])
    cv.vline(5, 14, 28, st[4])
    cv.vline(6, 14, 28, st[2])
    cv.hline(4, 8, 28, st[3])
    cv.hline(4, 8, 29, kr[0])

    # Right armrest
    cv.rect(55, 10, 57, 12, kr[2])
    cv.hline(55, 57, 10, st[4])
    cv.rect(56, 12, 58, 14, kr[2])
    cv.hline(56, 58, 12, st[5])
    cv.rect(56, 14, 58, 28, kr[1])
    cv.vline(56, 14, 28, st[3])
    cv.vline(57, 14, 28, st[2])
    cv.hline(55, 59, 28, st[3])
    cv.hline(55, 59, 29, kr[0])

    # Center front iron support leg
    cv.rect(31, 23, 33, 28, kr[1])
    cv.vline(31, 23, 28, st[3])
    cv.hline(30, 34, 28, st[2])

    # Soft pink cherry-blossom petals dusted across backrest, seat slats, and ground base
    for px_, py_, pc in (
        (12, 4, pk[5]), (13, 4, pk[4]), (21, 4, pk[5]),
        (43, 4, pk[4]), (44, 4, pk[5]), (45, 5, pk[3]), (50, 9, pk[5]),
    ):
        cv.px(px_, py_, pc)

    seat_petals = [
        (11, 17, pk[4]), (12, 17, pk[5]), (13, 18, pk[3]), (10, 18, pk[3]),
        (15, 20, pk[4]), (24, 15, pk[4]), (25, 15, pk[5]),
        (41, 17, pk[3]), (42, 17, pk[4]), (43, 17, pk[5]), (44, 18, pk[4]),
        (45, 18, pk[3]), (47, 15, pk[5]), (48, 15, pk[4]), (51, 20, pk[4]), (52, 20, pk[3]),
    ]
    for px_, py_, pc in seat_petals:
        cv.px(px_, py_, pc)

    ground_petals = [
        (10, 27, pk[4]), (11, 28, pk[5]), (12, 28, pk[4]), (14, 29, pk[3]),
        (18, 27, pk[5]), (22, 29, pk[4]), (27, 28, pk[5]),
        (37, 28, pk[4]), (38, 29, pk[5]), (44, 27, pk[5]), (45, 28, wh[5]),
        (46, 28, pk[4]), (49, 29, pk[3]), (52, 27, pk[4]),
    ]
    for px_, py_, pc in ground_petals:
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# 6. jp-j20-sakura-canal-r (4x2 = 64x32, formClass A)
# ==============================================================================
def gen_sakura_canal_r(ramps: dict) -> Canvas:
    cv = Canvas(64, 32, ramps)
    st = ramps["stone"]
    cc = ramps["concrete"]
    as_ = ramps["asphalt"]
    pk = ramps["pink"]
    kn = ramps["kinari"]
    dw = ramps["darkwood"]
    fl = ramps["foliage"]

    cv.rect(1, 29, 62, 30, as_[0])
    for x in range(2, 62, 2):
        cv.px(x, 31, as_[1])

    # Lower stone canal curb sill (x=1..62, y=22..28)
    cv.rect(1, 22, 62, 28, st[1])
    cv.hline(2, 61, 22, st[4])
    cv.hline(2, 61, 23, st[5])
    cv.hline(2, 61, 24, st[6])
    cv.hline(2, 61, 25, st[3])
    cv.hline(2, 61, 26, st[4])
    cv.hline(2, 61, 27, st[2])
    cv.hline(1, 62, 28, st[0])
    for jx in (16, 32, 48):
        cv.vline(jx, 25, 27, st[1])

    # Carved vertical stone balusters (y=14..22)
    for bx in (12, 17, 22, 38, 43, 48):
        cv.rect(bx, 14, bx + 3, 22, st[1])
        cv.vline(bx + 1, 14, 22, st[5])
        cv.vline(bx + 2, 14, 22, st[3])
        cv.px(bx, 16, None)
        cv.px(bx + 3, 16, None)
        cv.px(bx + 1, 14, st[2])
        cv.px(bx + 2, 14, st[1])

    # Top granite coping rail (x=9..54, y=8..13)
    cv.rect(9, 8, 54, 13, st[1])
    cv.hline(9, 54, 8, st[2])
    cv.hline(9, 54, 9, st[5])
    cv.hline(9, 54, 10, st[6])
    cv.hline(9, 54, 11, cc[6])
    cv.hline(9, 54, 12, st[3])
    cv.hline(9, 54, 13, st[1])

    # Three Meguro-style square granite main posts (oyabashira)
    for px0, px1 in ((1, 9), (27, 36), (54, 62)):
        cv.rect(px0, 11, px1, 28, st[0])
        cv.rect(px0 + 1, 11, px1 - 1, 27, st[3])
        cv.vline(px0 + 1, 12, 27, st[5])
        cv.vline(px1 - 1, 12, 27, st[2])
        cv.rect(px0 + 3, 14, px1 - 3, 22, st[2])
        cv.vline(px0 + 3, 14, 22, st[4])
        cv.hline(px0 + 1, px1 - 1, 11, st[1])
        cv.hline(px0 + 1, px1 - 1, 24, st[5])
        cv.hline(px0 + 1, px1 - 1, 27, st[2])

        cx0 = max(0, px0 - 1) if px0 > 1 else px0
        cx1 = min(63, px1 + 1) if px1 < 62 else px1
        cv.rect(cx0, 5, cx1, 10, st[1])
        cv.rect(cx0 + 1, 6, cx1 - 1, 9, st[5])
        cv.hline(cx0 + 1, cx1 - 1, 6, st[4])
        cv.vline(cx0 + 1, 6, 9, st[6])
        cv.hline(cx0 + 1, cx1 - 1, 9, cc[6])
        cv.hline(cx0 + 1, cx1 - 1, 10, st[3])

    # Overhanging blooming Meguro sakura twigs draping over the balustrade & balusters
    cv.line(0, 2, 15, 7, dw[1], thick=2)
    cv.line(15, 7, 24, 15, dw[2])
    cv.line(12, 7, 15, 18, dw[2])
    sculpt_sakura_lobe(cv, 9,  5, 7.2, 4.8, seed=601, pale_bias=0.14)
    sculpt_sakura_lobe(cv, 18, 9, 6.5, 4.6, seed=602, pale_bias=0.10)
    draw_floret(cv, 23, 15, "pale")
    draw_floret(cv, 15, 17, "mid")
    cv.px(25, 16, pk[4])

    cv.line(63, 2, 47, 7, dw[1], thick=2)
    cv.line(47, 7, 38, 15, dw[2])
    sculpt_sakura_lobe(cv, 51, 5, 7.0, 4.8, seed=603, pale_bias=0.08)
    sculpt_sakura_lobe(cv, 42, 9, 6.0, 4.4, seed=604, pale_bias=0.06)
    draw_floret(cv, 38, 15, "pale")
    draw_floret(cv, 45, 16, "mid")

    for lx, ly in ((4, 9), (20, 5), (46, 4), (56, 9)):
        cv.px(lx, ly, fl[4])
        cv.px(lx + 1, ly, fl[5])

    for px_, py_, pc in (
        (26, 10, pk[5]), (30, 8, pk[4]), (31, 8, kn[5]),
        (15, 23, pk[5]), (16, 23, pk[4]), (25, 24, pk[5]),
        (39, 23, pk[4]), (40, 24, pk[5]), (51, 23, pk[4]),
    ):
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# 7. jp-j20-nanohana-bed (4x2 = 64x32, formClass B)
# ==============================================================================
def gen_nanohana_bed(ramps: dict) -> Canvas:
    cv = Canvas(64, 32, ramps)
    yl = ramps["yellow"]
    or_ = ramps["orange"]
    fl = ramps["foliage"]
    gr = ramps["green"]
    ms = ramps["moss"]
    st = ramps["stone"]
    sl = ramps["soil"]
    as_ = ramps["asphalt"]

    cv.rect(3, 29, 61, 30, as_[0])
    for x in range(4, 61, 2):
        cv.px(x, 31, as_[1])

    # Low park stone flowerbed border (x=2..61, y=19..28)
    cv.rect(2, 19, 61, 28, st[1])
    cv.rect(4, 20, 59, 23, sl[1])
    cv.hline(4, 59, 20, sl[0])
    cv.rect(2, 19, 4, 27, st[4])
    cv.vline(2, 19, 28, st[1])
    cv.rect(59, 19, 61, 27, st[3])
    cv.vline(61, 19, 28, st[0])
    cv.hline(3, 60, 23, st[5])
    cv.hline(3, 60, 24, st[6])
    cv.hline(3, 60, 25, st[3])
    cv.hline(3, 60, 26, st[4])
    cv.hline(3, 60, 27, st[2])
    cv.hline(2, 61, 28, st[0])
    for jx in (12, 22, 32, 42, 52):
        cv.vline(jx, 25, 27, st[1])

    # Lush overlapping leafy green nanohana base (sculpted out of organic leaf rosettes, NOT vertical barcode!)
    for x in range(5, 59):
        top_y = 12 + int(round(math.sin(x * 0.35) * 1.5))
        for y in range(top_y, 23):
            cv.px(x, y, fl[1] if y > 19 else fl[2])
    for y in range(13, 22):
        cv.px(4, y, fl[0])
        cv.px(59, y, fl[0])

    # Sculpt broad curving basal cabbage-like rapeseed leaves across y=13..22
    leaf_clusters = [
        (7, 19, -2), (12, 18, 2), (16, 20, -2), (21, 18, 2), (25, 19, -2),
        (30, 18, 2), (34, 20, -2), (39, 18, 2), (44, 19, -2), (49, 18, 2),
        (53, 20, -2), (56, 18, 1),
    ]
    for idx, (lx, ly, dir_x) in enumerate(leaf_clusters):
        c_hi = fl[5] if idx % 2 == 0 else gr[4]
        c_md = fl[4] if idx % 2 == 0 else gr[3]
        c_sh = fl[2]
        # Arching 4x4 broad leaf blade
        cv.rect(lx - 1, ly - 1, lx + 1, ly + 2, c_md)
        cv.px(lx + dir_x, ly - 2, c_hi)
        cv.px(lx + dir_x, ly - 1, c_hi)
        cv.px(lx, ly - 2, c_hi)
        cv.px(lx - dir_x, ly + 1, c_sh)
        cv.px(lx, ly + 2, fl[3])

    # Varied branching green stems reaching up to flower heads
    stalks = [
        (6, 9, 0), (10, 5, -1), (14, 8, 1), (18, 3, 0), (22, 6, -1),
        (26, 4, 1), (30, 8, 0), (33, 2, -1), (37, 6, 1), (41, 3, 0),
        (45, 7, -1), (48, 4, 1), (52, 6, 0), (55, 5, -1), (58, 9, 0),
    ]
    for sx, hy, lean_dx in stalks:
        cv.line(sx + lean_dx, 21, sx, hy + 5, fl[4])
        cv.px(sx, hy + 6, fl[5])

    # Vibrant golden-yellow nanohana raceme blossom clouds at varied heights & organic cluster shapes
    order = sorted(range(len(stalks)), key=lambda i: stalks[i][1])
    for idx in order:
        sx, hy, _ = stalks[idx]
        is_left = sx < 36
        h_span = 8 if idx % 2 == 0 else 7
        for dy in range(0, h_span):
            wob = ((idx + dy) % 2)
            hw = 2 if dy in (0, h_span - 1) else (3 + (1 if dy in (3, 4) and wob == 0 else 0))
            for dx in range(-hw, hw + 1):
                px_ = sx + dx
                py_ = hy + dy
                if abs(dx) == hw or dy == h_span - 1:
                    if dy <= 2 and dx <= 0:
                        c = yl[4]
                    elif dy >= h_span - 2 or dx == hw:
                        c = yl[1] if dy >= h_span - 2 else yl[2]
                    else:
                        c = yl[3]
                else:
                    # Distinct 4-petal tiny cross florets inside cluster
                    if (dx + dy) % 3 == 0 and dy <= 4 and dx <= 1:
                        c = yl[5]
                    elif dy <= 3 and dx <= 0:
                        c = yl[5] if is_left else yl[4]
                    elif dy >= h_span - 3 and dx >= 1:
                        c = or_[3] if (px_ + py_) % 2 == 0 else yl[2]
                    else:
                        c = yl[4] if (px_ * 3 + py_) % 3 != 0 else yl[3]
                cv.px(px_, py_, c)
        cv.px(sx, hy, ms[5] if idx % 3 == 0 else yl[5])
        cv.px(sx - 1, hy + 1, yl[5])
        cv.px(sx + 1, hy + 4, or_[4])

    # Fallen yellow petals on front stone curb
    for px_, py_ in ((9, 23), (18, 24), (35, 23), (36, 24), (49, 23)):
        cv.px(px_, py_, yl[4])

    return cv


# ==============================================================================
# 8. jp-j20-spring-flower-arch (4x3 = 64x48, formClass A)
#    CRITICAL: Walkthrough arch with CLEAR OPEN CENTER PASSAGE!
# ==============================================================================
def gen_spring_flower_arch(ramps: dict) -> Canvas:
    cv = Canvas(64, 48, ramps)
    cd = ramps["cedar"]
    wd = ramps["wood"]
    dw = ramps["darkwood"]
    st = ramps["stone"]
    pk = ramps["pink"]
    fl = ramps["foliage"]

    # Separate left & right ground shadows ONLY under the two side piers!
    cv.ground_shadow(11.0, 44.5, 6.8, 2.2)
    cv.ground_shadow(53.0, 44.5, 6.8, 2.2)

    def draw_pier(x_rear: int, x_front: int) -> None:
        cv.rect(x_rear - 1, 38, x_rear + 3, 41, st[1])
        cv.hline(x_rear, x_rear + 2, 38, st[4])
        cv.hline(x_rear, x_rear + 2, 39, st[3])
        cv.rect(x_rear, 10, x_rear + 2, 38, wd[1])
        cv.vline(x_rear + 1, 10, 38, wd[3])

        lo_x = min(x_rear, x_front)
        hi_x = max(x_rear, x_front) + 2
        for ry in (18, 24, 30, 36):
            cv.hline(lo_x, hi_x, ry, cd[4])
            cv.hline(lo_x, hi_x, ry + 1, wd[2])

        cv.rect(x_front - 1, 41, x_front + 4, 45, st[0])
        cv.hline(x_front, x_front + 3, 41, st[5])
        cv.hline(x_front, x_front + 3, 42, st[6])
        cv.hline(x_front, x_front + 3, 43, st[3])
        cv.hline(x_front, x_front + 3, 44, st[2])

        cv.rect(x_front, 11, x_front + 3, 41, wd[1])
        cv.vline(x_front + 1, 12, 40, cd[5])
        cv.vline(x_front + 2, 12, 40, cd[3])

    draw_pier(7, 12)
    draw_pier(54, 48)

    # Overhead 3/4 Arched Wooden Pergola Crown (y=4..16, spanning x=4..59)
    for x in range(4, 60):
        u = (x - 31.5) / 27.5
        arch_dy = int(round((u * u) * 4.0))
        y_rear = 5 + arch_dy
        y_front = 10 + arch_dy
        cv.vline(x, y_rear, y_front, wd[3] if x % 5 != 0 else cd[5])
        cv.px(x, y_rear, wd[1])
        cv.px(x, y_rear + 1, cd[4])
        cv.px(x, y_front, cd[6])
        cv.px(x, y_front + 1, cd[4])
        cv.px(x, y_front + 2, cd[3])
        cv.px(x, y_front + 3, wd[1])

    for y_off in (6, 11):
        cv.rect(2, y_off + 3, 4, y_off + 5, wd[2])
        cv.hline(2, 4, y_off + 3, cd[5])
        cv.rect(59, y_off + 3, 61, y_off + 5, wd[1])
        cv.hline(59, 61, y_off + 3, cd[4])

    # Twining cherry vines wrapping side posts
    cv.line(8, 35, 14, 27, dw[2])
    cv.line(14, 27, 9, 19, dw[2])
    cv.line(54, 35, 49, 27, dw[1])
    cv.line(49, 27, 54, 19, dw[1])

    # Lush sakura clusters crowning the arch roof & side pillars
    arch_lobes = [
        (10, 11, 6.0, 4.6, 801, 0.14, 0.0),
        (18, 8,  5.6, 3.8, 802, 0.16, 0.0),
        (27, 6,  5.6, 3.6, 803, 0.18, 0.0),
        (36, 6,  5.6, 3.6, 804, 0.14, 0.02),
        (45, 8,  5.6, 3.8, 805, 0.10, 0.05),
        (53, 11, 6.0, 4.6, 806, 0.06, 0.10),
        (10, 20, 4.8, 4.2, 807, 0.10, 0.0),
        (11, 28, 4.2, 3.6, 808, 0.08, 0.04),
        (53, 20, 4.8, 4.2, 809, 0.04, 0.10),
        (52, 28, 4.2, 3.6, 810, 0.02, 0.12),
    ]
    for lx, ly, lrx, lry, lseed, pb, sb in arch_lobes:
        sculpt_sakura_lobe(cv, lx, ly, lrx, lry, seed=lseed, pale_bias=pb, shade_bias=sb)

    # Carve graceful curved walkthrough arch opening (x=16..47) + clean wooden inner arch soffit & corner braces!
    for x in range(16, 48):
        u = (x - 31.5) / 27.5
        y_soffit = 13 + int(round((u * u) * 4.0))
        # Clear everything below the curved wooden arch soffit!
        for y in range(y_soffit + 1, 48):
            cv.px(x, y, None)
        # Re-establish clean curved wooden arch underside line so the portal curve is crisp!
        if 19 <= x <= 44:
            cv.px(x, y_soffit - 2, cd[4])
            cv.px(x, y_soffit - 1, cd[3])
            cv.px(x, y_soffit, wd[1])

    # Crisp diagonal wooden corner knee-braces tucked neatly at x=16..20 and x=43..47
    for step in range(5):
        # Left brace: from post (x=16, y=19) up-right to arch soffit (x=20, y=15)
        cv.px(16 + step, 18 - step, cd[5])
        cv.px(16 + step, 19 - step, cd[3])
        cv.px(16 + step, 20 - step, wd[1])
        # Right brace: from post (x=47, y=19) up-left to arch soffit (x=43, y=15)
        cv.px(47 - step, 18 - step, cd[4])
        cv.px(47 - step, 19 - step, cd[2])
        cv.px(47 - step, 20 - step, wd[1])

    # Crisp green spring leaves accenting the sakura wreath
    for gx, gy in ((6, 15), (15, 5), (23, 3), (32, 3), (41, 4), (50, 5), (57, 15), (8, 32), (55, 32)):
        cv.px(gx, gy, fl[4])
        cv.px(gx, gy - 1, fl[5])

    # A few fallen petals ONLY near the left & right stone post shoes (center passage 28px wide 100% open!)
    for px_, py_, pc in ((9, 44, pk[5]), (16, 45, pk[4]), (47, 45, pk[4]), (54, 44, pk[5])):
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# 9. jp-j20-hanami-lantern (4x3 = 64x48, formClass A)
# ==============================================================================
def gen_hanami_lantern(ramps: dict) -> Canvas:
    cv = Canvas(64, 48, ramps)
    fl = ramps["foliage"]
    gr = ramps["green"]
    ms = ramps["moss"]
    cd = ramps["cedar"]
    wd = ramps["wood"]
    dw = ramps["darkwood"]
    pk = ramps["pink"]
    wh = ramps["white"]
    cr = ramps["cream"]
    yl = ramps["yellow"]
    rd = ramps["red"]
    kr = ramps["kuro"]

    cv.ground_shadow(8.5, 44.5, 6.2, 2.2)
    cv.ground_shadow(55.5, 44.5, 6.2, 2.2)

    def draw_bamboo_pole_and_base(px_center: int) -> None:
        bx0, bx1 = px_center - 4, px_center + 4
        cv.rect(bx0, 35, bx1, 44, wd[1])
        cv.rect(bx0 + 1, 36, bx1 - 1, 38, cd[4])
        cv.hline(bx0 + 1, bx1 - 1, 36, cd[3])
        cv.hline(bx0 + 1, bx1 - 1, 39, cd[6])
        cv.hline(bx0 + 1, bx1 - 1, 40, wd[2])
        for y in range(41, 44):
            cv.hline(bx0 + 1, bx1 - 1, y, cd[4] if y == 41 else cd[3])
        cv.px(bx0 + 1, 41, kr[2])
        cv.px(bx1 - 1, 41, kr[2])
        cv.px(bx0 + 1, 43, kr[2])
        cv.px(bx1 - 1, 43, kr[2])

        x0 = px_center - 1
        for y in range(4, 38):
            cv.px(x0 - 1, y, fl[1])
            cv.px(x0, y, gr[5] if y % 7 != 0 else ms[5])
            cv.px(x0 + 1, y, gr[3])
            cv.px(x0 + 2, y, fl[1])
            if y in (10, 17, 24, 31):
                cv.hline(x0 - 1, x0 + 2, y, ms[5])
                cv.hline(x0 - 1, x0 + 2, y + 1, fl[2])
        cv.hline(x0 - 1, x0 + 2, 3, ms[5])
        cv.hline(x0, x0 + 1, 4, cd[5])
        cv.rect(x0 - 1, 8, x0 + 2, 9, rd[3])
        cv.px(x0, 8, wh[6])
        cv.px(x0 + 1, 9, rd[4])

    draw_bamboo_pole_and_base(8)
    draw_bamboo_pole_and_base(55)

    draw_floret(cv, 6, 6, "pale")
    cv.px(5, 8, fl[5])
    draw_floret(cv, 57, 6, "pale")
    cv.px(58, 8, fl[4])

    # Catenary overhead festival cord
    prev_y = 8
    for x in range(10, 54):
        u = (x - 31.5) / 22.0
        cy = int(round(12.2 - 3.8 * (u * u)))
        cv.px(x, cy, dw[1])
        if abs(cy - prev_y) > 0:
            cv.px(x, min(cy, prev_y), dw[2])
        prev_y = cy

    # 4 Plump Oval Glowing Pink-and-White Hanami Paper Chochin Lanterns (9px wide x 11px tall!)
    lantern_xs = [16, 26, 37, 47]
    half_widths = {1: 2, 2: 3, 3: 4, 4: 4, 5: 4, 6: 4, 7: 4, 8: 4, 9: 3, 10: 2}
    for idx, lx in enumerate(lantern_xs):
        u = (lx - 31.5) / 22.0
        cord_y = int(round(12.2 - 3.8 * (u * u)))
        top_y = cord_y + 2

        cv.vline(lx, cord_y, top_y, kr[1])

        for dy in range(1, 11):
            y = top_y + dy
            hw = half_widths[dy]
            for dx in range(-hw, hw + 1):
                x = lx + dx
                is_rib = (dy in (3, 6, 8))
                is_pink_zone = (dy <= 5) if (idx % 2 == 0) else (4 <= dy <= 7)

                if abs(dx) == hw:
                    if is_pink_zone:
                        c = pk[2] if dx < 0 else pk[1]
                    else:
                        c = cr[2] if dx < 0 else cr[1]
                else:
                    glow = (abs(dx) <= 1 and 3 <= dy <= 8)
                    if is_pink_zone:
                        if glow and dx <= 0:
                            c = pk[5]
                        elif dx < 0:
                            c = pk[4] if not is_rib else pk[3]
                        else:
                            c = pk[3] if not is_rib else pk[2]
                    else:
                        if glow and dx == 0 and dy in (5, 6):
                            c = yl[5]
                        elif glow:
                            c = wh[6] if not is_rib else cr[5]
                        elif dx < 0:
                            c = wh[5] if not is_rib else cr[4]
                        else:
                            c = cr[5] if not is_rib else cr[3]
                cv.px(x, y, c)

        # Tiny sakura blossom crest on lantern belly
        if idx % 2 == 0:
            cv.px(lx, top_y + 7, pk[3])
            cv.px(lx - 1, top_y + 7, pk[4])
        else:
            cv.px(lx, top_y + 5, wh[6])

        # 3/4 Elliptical dark-lacquer top cap & bottom ring
        cv.hline(lx - 2, lx + 2, top_y, kr[2])
        cv.hline(lx - 2, lx + 2, top_y + 1, kr[1])
        cv.px(lx - 1, top_y, kr[4])
        cv.hline(lx - 2, lx + 2, top_y + 11, kr[1])

        # Fluttering paper strip tassel below lantern
        cv.px(lx, top_y + 12, rd[3])
        cv.px(lx, top_y + 13, pk[5] if idx % 2 == 0 else wh[5])
        cv.px(lx, top_y + 14, pk[4] if idx % 2 == 0 else pk[5])

    for px_, py_, pc in ((4, 44, pk[5]), (12, 45, pk[4]), (51, 45, pk[5]), (59, 44, pk[4])):
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# 10. jp-j20-sakura-petal-dc (4x2 = 64x32, formClass C) — Flat Walkable Ground Decal
# ==============================================================================
def gen_sakura_petal_dc(ramps: dict) -> Canvas:
    cv = Canvas(64, 32, ramps)
    pk = ramps["pink"]
    kn = ramps["kinari"]
    wh = ramps["white"]
    ln = ramps["lane"]

    # Calm low-contrast flat park flagstones (irregular transparent outer edge, zero box height)
    stones = [
        (14, 17, 8.2, 4.6),
        (29, 14, 9.0, 4.8),
        (45, 18, 8.6, 4.6),
        (25, 22, 7.6, 4.0),
        (52, 13, 6.4, 3.6),
    ]
    for idx, (cx, cy, rx, ry) in enumerate(stones):
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                wobble = math.sin(x * 0.7 + idx) * 0.08 + math.cos(y * 0.9 - idx) * 0.08
                d = nx * nx + ny * ny + wobble
                if d <= 0.96:
                    if d > 0.78:
                        c = ln[0] if ny > 0 else ln[3]
                    else:
                        c = ln[3] if ((x // 2 + y // 2 + idx) % 3 == 0) else ln[2]
                        if nx < -0.25 and ny < -0.2:
                            c = ln[4]
                    cv.px(x, y, c)

    # Organic wind-drifted crescent puddles of sakura petals (hana-mushiro) nestled along flagstone seams
    # 3 distinct irregular drifts with stone peeking between them (not a single uniform snake ribbon!)
    drifts = [
        # (cx, cy, rx, ry, angle_rad, seed)
        (16.0, 19.5, 10.5, 4.2,  0.18, 1001),
        (33.0, 13.5, 9.5,  3.8, -0.22, 1002),
        (47.5, 19.0, 10.0, 4.2,  0.15, 1003),
        (26.5, 23.0, 6.5,  2.8, -0.10, 1004),
    ]
    for cx, cy, rx, ry, ang, dseed in drifts:
        ca, sa = math.cos(ang), math.sin(ang)
        x0, x1 = int(cx - rx - 3), int(cx + rx + 3)
        y0, y1 = int(cy - ry - 3), int(cy + ry + 3)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx, dy = x - cx, y - cy
                ux = (dx * ca + dy * sa) / rx
                uy = (-dx * sa + dy * ca) / ry
                # Crescent bend: offset uy by ux^2
                cres_y = uy - 0.32 * (ux * ux)
                d = math.sqrt(ux * ux + cres_y * cres_y)
                hval = ((x * 23 + y * 37 + dseed) % 19) / 19.0
                if d <= 0.65 or (d <= 1.05 and hval > (d - 0.48) * 1.45):
                    if d < 0.36:
                        c = kn[5] if (x + y) % 3 == 0 else pk[5]
                    elif d < 0.66:
                        c = pk[5] if cres_y < 0 else pk[4]
                    else:
                        c = pk[4] if (x + y) % 2 == 0 else pk[3]
                    cv.px(x, y, c)

    # Scattered whole 5-px fallen florets & 1-2px wind-blown petals around the drifts
    for fx, fy, ft in ((12, 18, "pale"), (32, 13, "bright"), (47, 18, "pale"), (22, 13, "mid"), (39, 21, "mid")):
        draw_floret(cv, fx, fy, tone=ft)

    loose_petals = [
        (4, 16, pk[4]), (5, 16, pk[5]), (7, 13, pk[4]),
        (9, 24, pk[4]), (10, 24, pk[3]), (15, 11, pk[5]), (16, 12, pk[4]),
        (19, 26, pk[5]), (20, 26, pk[4]), (24, 8, pk[4]), (25, 8, pk[5]),
        (30, 26, pk[4]), (35, 24, pk[5]), (36, 25, pk[3]),
        (38, 8, pk[5]), (39, 9, wh[5]), (43, 12, pk[4]),
        (48, 9, pk[5]), (49, 10, pk[4]), (53, 24, pk[4]), (54, 24, pk[5]),
        (58, 16, pk[5]), (59, 17, pk[4]), (56, 11, pk[4]),
    ]
    for px_, py_, pc in loose_petals:
        cv.px(px_, py_, pc)

    return cv


# ==============================================================================
# QA Contact Sheet Renderer (4x nearest-neighbor + 1x true-scale inset)
# ==============================================================================
def render_preview_4x(items: list[dict], pieces_dir: Path, out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 308, 344
    header_h = 38
    W = cols * cell_w + 16
    H = header_h + rows * cell_h + 12

    sheet = Image.new("RGBA", (W, H), (20, 24, 33, 255))
    draw = ImageDraw.Draw(sheet)
    title = (
        "J20 Japanese Seasons & Nature Vignette - Batch j20_b01 "
        "Spring Sakura, Hanami & Nanohana (4x QA + 1x | fable-city.json)"
    )
    draw.text((14, 12), title, fill=(226, 232, 240, 255))

    for idx, item in enumerate(items):
        c = idx % cols
        r = idx // cols
        x0 = 8 + c * cell_w
        y0 = header_h + r * cell_h
        x1 = x0 + cell_w - 8
        y1 = y0 + cell_h - 8

        draw.rectangle([x0, y0, x1, y1], fill=(28, 33, 45, 255), outline=(55, 65, 84, 255))

        sp_path = pieces_dir / f"{item['id']}.png"
        im = Image.open(sp_path).convert("RGBA")
        w, h = im.size
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)

        stg_w = im4.width + 16
        stg_h = im4.height + 16
        sx0 = x0 + (cell_w - 8 - stg_w) // 2
        sy0 = y0 + 10 + (272 - stg_h) // 2
        for cy in range(sy0, sy0 + stg_h, 8):
            for cx in range(sx0, sx0 + stg_w, 8):
                chk = (40, 46, 61, 255) if ((cx - sx0) // 8 + (cy - sy0) // 8) % 2 == 0 else (34, 39, 52, 255)
                draw.rectangle([cx, cy, min(cx + 7, sx0 + stg_w - 1), min(cy + 7, sy0 + stg_h - 1)], fill=chk)
        draw.rectangle([sx0, sy0, sx0 + stg_w - 1, sy0 + stg_h - 1], outline=(68, 78, 99, 255))
        sheet.alpha_composite(im4, (sx0 + 8, sy0 + 8))

        short_id = item["id"].replace("jp-j20-", "")
        fc = item.get("formClass", "A")
        uc = f" | {item['urbanClass']}" if item.get("urbanClass") else ""
        draw.text((x0 + 10, y1 - 38), f"{idx + 1}. {short_id}", fill=(238, 242, 248, 255))
        draw.text(
            (x0 + 10, y1 - 21),
            f"{item['w']}x{item['h']} ({w}x{h}px) | Class {fc}{uc}",
            fill=(148, 163, 184, 255),
        )

        # 1x true-scale inset box at bottom-right
        in_w = max(w + 10, 34)
        in_h = max(h + 10, 34)
        ix0 = x1 - in_w - 8
        iy0 = y1 - in_h - 8
        draw.rectangle([ix0, iy0, ix0 + in_w, iy0 + in_h], fill=(38, 44, 58, 255), outline=(82, 94, 118, 255))
        sheet.alpha_composite(im, (ix0 + (in_w - w) // 2, iy0 + (in_h - h) // 2))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


GENERATORS = {
    "jp-j20-sakura-weeping": gen_sakura_weeping,
    "jp-j20-sakura-yoshino": gen_sakura_yoshino,
    "jp-j20-sakura-sapling": gen_sakura_sapling,
    "jp-j20-hanami-blue-mt": gen_hanami_blue_mt,
    "jp-j20-sakura-bench": gen_sakura_bench,
    "jp-j20-sakura-canal-r": gen_sakura_canal_r,
    "jp-j20-nanohana-bed": gen_nanohana_bed,
    "jp-j20-spring-flower-arch": gen_spring_flower_arch,
    "jp-j20-hanami-lantern": gen_hanami_lantern,
    "jp-j20-sakura-petal-dc": gen_sakura_petal_dc,
}


def main() -> None:
    ramps = load_ramps()
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = catalog["batches"]["j20_b01"]["items"]

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    for item in items:
        sid = item["id"]
        exp_w, exp_h = item["w"] * 16, item["h"] * 16
        fn = GENERATORS[sid]
        cv = fn(ramps)
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{sid}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / f"{sid}.png"
        cv.save(out_p)
        print(f"Generated {out_p.name} ({cv.w}x{cv.h})")

    render_preview_4x(items, PIECES_DIR, PREVIEW_PATH)
    print(f"Rendered {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
