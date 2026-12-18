#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b06.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b06
Title: 태고 밀림 열매덤불·야생 뿌리·약초·수액 나무 (10)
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
                raise ValueError(f"Pure black forbidden in palette ramp {name}")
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline(self, col: RGBA) -> None:
        orig = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and orig[ny, nx] == 255:
                            self.px(x, y, col)
                            break

    def shadow_under(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.px(x, y, col)

    def foliage_lobe(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[RGBA],
        seed: float = 0.0,
    ) -> None:
        x_min = max(0, int(cx - rx - 3))
        x_max = min(self.w - 1, int(cx + rx + 3))
        y_min = max(0, int(cy - ry - 3))
        y_max = min(self.h - 1, int(cy + ry + 3))
        n = len(ramp)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                jag = (
                    1.0
                    + 0.18 * math.sin(5.0 * ang + seed)
                    + 0.13 * math.cos(8.0 * ang - seed * 1.4)
                    + 0.09 * math.sin(13.0 * ang + seed * 2.1)
                )
                if rad <= jag:
                    if rad > jag - 0.19 and dy > 0.12:
                        idx = 0
                    else:
                        lit = -0.55 * dx - 0.65 * dy + 0.12 * math.sin(x * 1.7 + y * 1.3 + seed)
                        if lit < -0.35:
                            idx = 1
                        elif lit < -0.05:
                            idx = min(2, n - 1)
                        elif lit < 0.25:
                            idx = min(3, n - 1)
                        elif lit < 0.52:
                            idx = min(4, n - 1)
                        else:
                            idx = min(5, n - 1)
                    self.px(x, y, ramp[idx])

    def pointed_leaf(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        half_w: float,
        col_dark: RGBA,
        col_mid: RGBA,
        col_hi: RGBA,
    ) -> None:
        dx = x1 - x0
        dy = y1 - y0
        dist = max(1.0, math.hypot(dx, dy))
        nx = -dy / dist
        ny = dx / dist
        p_left = (x0 + dx * 0.45 + nx * half_w, y0 + dy * 0.45 + ny * half_w)
        p_right = (x0 + dx * 0.45 - nx * half_w, y0 + dy * 0.45 - ny * half_w)
        self.polygon([(x0, y0), p_left, (x1, y1), p_right], col_mid)
        self.polygon([(x0, y0), p_left, (x1, y1)], col_hi if ny + nx < 0 else col_dark)
        self.line(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)), col_dark)

    def fern_sprig(
        self,
        x0: float,
        y0: float,
        ang_deg: float,
        length: int,
        arch: float,
        ramp: list[RGBA],
    ) -> None:
        rad = math.radians(ang_deg)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        for i in range(length + 1):
            t = i / max(1, length)
            px_f = x0 + cos_a * i
            py_f = y0 + sin_a * i + arch * (t * t) * length * 0.25
            ix, iy = int(round(px_f)), int(round(py_f))
            c_stem = ramp[min(4, len(ramp) - 1)] if t < 0.7 else ramp[min(5, len(ramp) - 1)]
            self.px(ix, iy, c_stem)
            if 1 <= i < length and i % 2 == 1:
                wing = max(1, int(round((1.0 - t * 0.7) * 2.3)))
                nx = -sin_a
                ny = cos_a
                for w in range(1, wing + 1):
                    lx = int(round(px_f + nx * w))
                    ly = int(round(py_f + ny * w))
                    rx_p = int(round(px_f - nx * w))
                    ry_p = int(round(py_f - ny * w))
                    self.px(lx, ly, ramp[min(3 + (w == 1), len(ramp) - 1)])
                    self.px(rx_p, ry_p, ramp[min(1 + (w == 1), len(ramp) - 1)])

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-frg-bry (2x2 = 32x32, Class B)
# 진홍 태고 야생 열매 덤불 — Dense multi-lobed prehistoric shrub speckled with crimson berries.
# ---------------------------------------------------------------------------
def make_frg_bry() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    wod = R["wood"]
    dwd = R["darkwood"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]

    # Gnarled woody shrub twigs anchored at bottom
    c.line(12, 27, 15, 21, wod[3])
    c.line(20, 27, 17, 21, dwd[2])

    # 7 asymmetric jagged overlapping leaf clusters + protruding serrated leaves (NO smooth ball!)
    c.foliage_lobe(10.0, 20.5, 6.2, 4.8, fol, seed=0.6)
    c.foliage_lobe(22.0, 20.8, 6.2, 4.8, fol, seed=1.9)
    c.foliage_lobe(16.0, 12.0, 7.2, 5.2, grn, seed=3.1)
    c.foliage_lobe(9.5, 14.5, 5.8, 4.5, grn, seed=4.2)
    c.foliage_lobe(22.5, 15.0, 5.8, 4.5, mid, seed=5.0)
    c.foliage_lobe(15.5, 21.5, 6.8, 4.8, fol, seed=6.1)
    c.foliage_lobe(15.0, 16.5, 6.0, 4.2, grn, seed=1.3)

    # Protruding pointed leaf tips breaking silhouette
    for x0, y0, x1, y1 in ((8, 17, 3, 15), (24, 17, 28, 15), (13, 9, 10, 5), (19, 9, 22, 6), (7, 22, 4, 24), (25, 22, 28, 24)):
        c.pointed_leaf(x0, y0, x1, y1, 1.8, fol[0], fol[3], grn[5])

    # Deep inter-bough dark crevices
    c.line(12, 16, 15, 19, fol[0])
    c.line(20, 16, 17, 19, fol[0])

    c.outline(fol[0])
    c.shadow_under(16.5, 27.8, 12.0, 2.4, fol[0])

    # Bright crimson berry clusters tucked among boughs AFTER outline
    berry_clusters = [(10, 14), (20, 13), (15, 18), (8, 20), (22, 20), (14, 11)]
    for bx, by in berry_clusters:
        c.rect(bx, by, bx + 2, by + 2, mpl[2])
        c.px(bx, by, red[4])
        c.px(bx + 2, by + 1, red[3])
        c.px(bx + 1, by + 2, red[3])
        c.px(bx, by, pnk[5])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-frg-gld (2x2 = 32x32, Class B)
# 황금 과실 달린 소철 관목 — Low glossy-leaved cycad bush carrying glowing golden-orange fruits.
# ---------------------------------------------------------------------------
def make_frg_gld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    cha = R["cha"]
    dwd = R["darkwood"]
    org = R["orange"]
    yel = R["yellow"]
    rft = R["rooftile"]
    crm = R["cream"]

    # Scaly short cycad caudex base (x=12..19, y=20..26)
    c.ellipse(16.0, 23.5, 5.2, 3.4, cha[2])
    for y in range(20, 26):
        for x in range(13, 20):
            c.px(x, y, cha[4] if (x + y) % 2 == 0 else dwd[2])

    # Radiating stiff glossy fern-cycad fronds & multi-lobed broad leaves
    for ang, ln in ((195, 11), (165, 11), (220, 10), (-15, 11), (15, 11), (-40, 10), (-115, 10), (-65, 10)):
        c.fern_sprig(16, 19, ang, ln, 0.45, fol if abs(ang) < 90 else grn)
    c.foliage_lobe(11.0, 18.0, 5.5, 3.8, lwn, seed=1.1)
    c.foliage_lobe(21.0, 18.5, 5.5, 3.8, fol, seed=2.5)
    c.foliage_lobe(16.0, 14.5, 6.0, 4.0, grn, seed=3.7)

    c.outline(fol[0])
    c.shadow_under(16.5, 27.8, 12.0, 2.4, fol[0])

    # 4 glowing golden-orange prehistoric fruits nestled inside frond crown AFTER outline
    fruits = [(15, 15, 2.2, 2.6), (11, 19, 1.9, 2.2), (20, 18, 1.9, 2.2), (16, 20, 1.8, 2.0)]
    for fx, fy, rx_f, ry_f in fruits:
        c.ellipse(fx, fy, rx_f, ry_f, rft[3])
        c.ellipse(fx - 0.3, fy - 0.3, rx_f * 0.76, ry_f * 0.76, org[4])
        c.px(int(fx - 1), int(fy - 1), yel[5])
        c.px(int(fx), int(fy - 1), crm[6])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-frg-rot (2x2 = 32x32, Class B)
# 거대 식용 야생 뿌리 덩이 — Broad-leaved wild tuber plant with bulbous ochre roots peeking out.
# ---------------------------------------------------------------------------
def make_frg_rot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sol = R["soil"]
    dwd = R["darkwood"]
    cha = R["cha"]
    rft = R["rooftile"]
    fwd = R["floorwood"]
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]

    # Rich dark humus mound cracked open by swelling tubers (y=21..28)
    c.ellipse(16.0, 25.0, 11.8, 3.8, sol[1])
    c.ellipse(16.0, 24.5, 9.8, 3.0, sol[2])

    # 3 plump ringed ochre-terracotta edible tubers peeking half-exposed above soil (y=16..26)
    tubers = [(15.5, 21.0, 4.0, 4.6), (10.5, 22.8, 3.0, 3.4), (21.0, 22.8, 3.0, 3.4)]
    for tx, ty, rx_t, ry_t in tubers:
        c.ellipse(tx, ty, rx_t, ry_t, cha[3])
        c.ellipse(tx - 0.4, ty - 0.4, rx_t * 0.78, ry_t * 0.78, fwd[4])
        c.ellipse(tx - 0.8, ty - 0.8, rx_t * 0.48, ry_t * 0.48, rft[5])
        # Horizontal taro-corm growth rings
        c.hline(int(tx - rx_t + 1), int(tx + rx_t - 1), int(ty), cha[2])
        c.px(int(tx - 1), int(ty - 2), yel[4])
    # Fine rootlet whiskers at soil base
    for wx, wy in ((7, 25), (12, 26), (19, 26), (24, 25)):
        c.px(wx, wy, cha[5])

    # Broad taro/arrow-shaped tropical foliage crown sprouting from tubers (y=5..19)
    c.line(15, 18, 9, 10, grn[3])
    c.line(16, 18, 16, 8, grn[4])
    c.line(17, 18, 23, 11, fol[3])
    c.pointed_leaf(12, 14, 4, 8, 3.4, fol[1], grn[3], grn[5])
    c.pointed_leaf(20, 14, 28, 9, 3.4, fol[1], fol[3], grn[4])
    c.pointed_leaf(16, 13, 16, 4, 3.6, fol[2], grn[4], grn[5])
    c.pointed_leaf(13, 17, 6, 17, 2.6, fol[0], fol[3], grn[4])
    c.pointed_leaf(19, 17, 26, 17, 2.6, fol[0], fol[2], fol[4])

    c.outline(dwd[0])
    c.shadow_under(16.5, 28.2, 12.2, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-frg-sap (3x4 = 48x64, Class A)
# 황금 수액 흐르는 원시 고목 — Ancient conifer oozing glistening golden-amber resin streams.
# ---------------------------------------------------------------------------
def make_frg_sap() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    mos = R["moss"]
    org = R["orange"]
    yel = R["yellow"]
    fwd = R["floorwood"]
    crm = R["cream"]

    # Mossy buttressed base & fern shoots (y=52..60)
    c.foliage_lobe(24.0, 56.5, 15.0, 4.0, fol, seed=0.9)
    c.fern_sprig(11, 56, 195, 7, 0.4, fol)
    c.fern_sprig(37, 56, -15, 7, 0.4, fol)

    # Thick scarred ancient conifer trunk (y=24..57, x=17..31)
    for y in range(24, 58):
        t = (y - 24) / 33.0
        flare = int(round(4.5 * (t ** 2.2)))
        x0 = 18 - flare
        x1 = 29 + flare
        for x in range(x0, x1 + 1):
            nx = (x - 23.5) / max(1.0, (x1 - x0) * 0.5)
            if nx < -0.45:
                col = ced[4]
            elif nx < 0.05:
                col = wod[3]
            elif nx < 0.48:
                col = wod[2]
            else:
                col = dwd[2]
            if (x * 5 + y // 3) % 4 == 0:
                col = dwd[1] if nx > -0.1 else wod[2]
            c.px(x, y, col)

    # Diagonal bark wound scars across mid-trunk
    c.line(19, 33, 27, 37, dwd[0])
    c.line(20, 41, 28, 45, dwd[0])

    # Tiered multi-lobed ancient conifer needle canopy (10 jagged overlapping clusters — NO lollipop!)
    boughs = [
        (13.0, 25.0, 9.5, 5.5, fol, 0.4),
        (35.0, 25.5, 9.5, 5.5, fol, 1.5),
        (24.0, 26.5, 10.5, 5.8, fol, 2.6),
        (15.5, 17.5, 9.0, 5.5, grn, 3.4),
        (32.5, 18.0, 9.0, 5.5, fol, 4.3),
        (24.0, 19.0, 9.5, 5.5, grn, 5.1),
        (19.0, 11.5, 7.8, 4.8, grn, 6.0),
        (29.0, 12.0, 7.8, 4.8, tel, 0.8),
        (24.0, 8.0, 6.8, 4.5, grn, 2.1),
    ]
    for bx, by, rx_b, ry_b, rmp, sd in boughs:
        c.foliage_lobe(bx, by, rx_b, ry_b, rmp, seed=sd)
    # Deep horizontal tier crevices separating conifer whorls
    c.hline(14, 33, 21, fol[0])
    c.hline(17, 30, 14, fol[0])
    c.foliage_lobe(16.0, 54.0, 4.5, 2.5, mos, seed=1.7)

    c.outline(dwd[0])
    c.shadow_under(24.5, 59.5, 17.5, 2.8, fol[0])

    # Glistening golden-amber resin streams, hanging teardrops & pooled amber nodules AFTER outline!
    # Left resin stream from upper wound (y=34..53)
    c.vline(21, 34, 51, fwd[4])
    c.vline(20, 34, 48, org[4])
    c.vline(20, 36, 43, yel[5])
    c.rect(19, 48, 21, 50, org[4])  # swollen amber nodule
    c.px(19, 48, crm[6])
    # Right resin stream from lower wound (y=43..56)
    c.vline(26, 43, 55, fwd[3])
    c.vline(25, 43, 54, org[4])
    c.rect(25, 53, 27, 55, org[5])  # pooled amber resin at root flare
    c.px(25, 53, yel[5])
    c.px(25, 45, crm[6])
    # Hanging amber resin drop under left lower branch!
    c.vline(13, 30, 32, org[4])
    c.px(13, 33, yel[5])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-frg-hrb (2x2 = 32x32, Class B)
# 향기로운 태고 약초 꽃밭 — Broad emerald medicinal leaves dotted with pale teal & yellow blossoms.
# ---------------------------------------------------------------------------
def make_frg_hrb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    tel = R["teal"]
    gls = R["glass"]
    yel = R["yellow"]
    crm = R["cream"]

    # Multi-clump serrated medicinal herb leaf rosettes
    c.foliage_lobe(10.5, 21.0, 6.5, 4.5, fol, seed=0.7)
    c.foliage_lobe(21.5, 21.5, 6.5, 4.5, fol, seed=1.8)
    c.foliage_lobe(16.0, 17.5, 7.5, 5.0, mid, seed=3.0)
    c.foliage_lobe(15.5, 22.5, 7.0, 4.2, grn, seed=4.4)

    for x0, y0, x1, y1 in ((10, 20, 3, 18), (22, 20, 28, 19), (12, 23, 6, 26), (20, 23, 26, 26)):
        c.pointed_leaf(x0, y0, x1, y1, 2.0, fol[0], grn[3], mid[6])

    # Upright slender medicinal flower spikes
    for sx, sy0, sy1 in ((11, 10, 18), (16, 7, 16), (21, 11, 18)):
        c.vline(sx, sy0, sy1, grn[4])

    c.outline(fol[0])
    c.shadow_under(16.5, 27.8, 12.0, 2.2, fol[0])

    # Pale cyan-teal & warm yellow star blossoms AFTER outline
    blossoms = [
        (16, 7, True), (11, 10, False), (21, 11, True),
        (14, 14, False), (19, 16, True), (9, 17, True), (23, 18, False),
    ]
    for bx, by, is_teal in blossoms:
        petal_c = gls[6] if is_teal else yel[5]
        shade_c = tel[4] if is_teal else yel[3]
        c.px(bx - 1, by, petal_c)
        c.px(bx + 1, by, shade_c)
        c.px(bx, by - 1, petal_c)
        c.px(bx, by + 1, shade_c)
        c.px(bx, by, yel[5] if is_teal else crm[6])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-frg-nut (2x2 = 32x32, Class B)
# 거대 솔방울·견과 떨어진 덤불 — Low fern edge scattered with oversized woody araucaria cones & nuts.
# ---------------------------------------------------------------------------
def make_frg_nut() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    crm = R["cream"]

    # Low asymmetrical fern & moss edge across back-left (y=8..24)
    c.foliage_lobe(11.5, 15.5, 7.2, 5.2, fol, seed=0.8)
    c.foliage_lobe(19.5, 14.5, 6.8, 4.6, grn, seed=2.1)
    c.fern_sprig(11, 15, 195, 7, 0.5, grn)
    c.fern_sprig(19, 14, -25, 7, 0.5, fol)
    c.fern_sprig(14, 12, -110, 6, 0.4, grn)
    c.foliage_lobe(15.5, 22.5, 10.5, 4.2, mos, seed=3.3)

    # 1) Hero oversized scaly spherical-ovoid woody Araucaria cone (cx=12.5, cy=21.5)
    for y in range(17, 27):
        for x in range(8, 18):
            dx = (x - 12.5) / 4.8
            dy = (y - 21.5) / 4.8
            if dx * dx + dy * dy <= 1.0:
                scale_grid = ((x + y) % 2 == 0)
                if dx + dy < -0.3:
                    col = cha[6] if scale_grid else cha[4]
                elif dx + dy < 0.35:
                    col = cha[5] if scale_grid else wod[3]
                else:
                    col = cha[3] if scale_grid else dwd[2]
                c.px(x, y, col)

    # 2) Secondary tilted woody cone on right (cx=22.0, cy=20.5)
    for y in range(17, 25):
        for x in range(18, 27):
            dx = (x - 22.0) / 4.0
            dy = (y - 20.5) / 3.6
            if dx * dx + dy * dy <= 1.0:
                scale_grid = ((x - y) % 2 == 0)
                col = cha[5] if (scale_grid and dx < 0.2) else (wod[3] if dx < 0 else dwd[2])
                c.px(x, y, col)

    # 3) Scattered glossy edible nuts + 1 cracked nut showing pale cream kernel
    c.ellipse(18.0, 24.5, 2.2, 1.8, fwd[4])
    c.px(17, 24, fwd[5])
    c.ellipse(24.0, 24.5, 2.2, 1.6, dwd[2])
    c.rect(23, 24, 24, 24, crm[5])  # exposed pale nut kernel

    c.outline(dwd[0])
    c.shadow_under(16.5, 27.8, 12.5, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-frg-ban (3x3 = 48x48, Class A)
# 거대 야생 바나나형 광엽초 — Towering paddle-shaped prehistoric banana leaves with hanging fruit stalk.
# ---------------------------------------------------------------------------
def make_frg_ban() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    mpl = R["maple"]
    brk = R["brick"]

    # Basal moss & sucker shoot clump (y=38..44)
    c.foliage_lobe(24.0, 41.5, 12.0, 3.6, fol, seed=1.2)

    # Sheathed fibrous green-and-tan banana pseudostem (x=21..27, y=20..42) + side pup (x=16..19, y=30..42)
    for y in range(20, 43):
        hw = 3 + (y - 20) // 10
        for x in range(24 - hw, 24 + hw + 1):
            col = mid[5] if x < 23 else (grn[3] if x <= 25 else fol[2])
            if (y + x) % 5 == 0:
                col = ced[3]  # dried fibrous sheath margin
            c.px(x, y, col)
    for y in range(31, 43):
        c.px(17, y, grn[4])
        c.px(18, y, fol[2])

    def draw_paddle_leaf(x0: int, y0: int, x1: int, y1: int, arch_y: float, hw: float, bright: bool) -> None:
        steps = 22
        for i in range(steps + 1):
            t = i / steps
            cx_l = x0 + (x1 - x0) * t
            cy_l = y0 + (y1 - y0) * t - arch_y * math.sin(t * math.pi)
            # Broad paddle blade profile with wind-split notches!
            w_t = hw * math.sin(max(0.08, t) * math.pi * 0.88)
            if i in (9, 15):
                w_t *= 0.45  # natural tropical wind-tear notch in banana leaf!
            ang = math.atan2(y1 - y0, x1 - x0)
            nx = -math.sin(ang)
            ny = math.cos(ang)
            ir = int(round(w_t))
            for s in range(-ir, ir + 1):
                px_i = int(round(cx_l + nx * s))
                py_i = int(round(cy_l + ny * s))
                if s == 0:
                    col = mid[6] if bright else grn[4]  # crisp pale midrib
                elif s < 0:
                    col = grn[4] if bright else lwn[3]
                else:
                    col = lwn[4] if bright else fol[2]
                c.px(px_i, py_i, col)

    # Back paddle leaves
    draw_paddle_leaf(23, 21, 6, 10, 4.5, 3.8, False)
    draw_paddle_leaf(25, 21, 42, 11, 4.5, 3.8, False)
    draw_paddle_leaf(24, 19, 24, 5, 1.0, 4.0, True)
    # Front sweeping paddle leaves
    draw_paddle_leaf(22, 22, 4, 23, 5.5, 4.2, True)
    draw_paddle_leaf(26, 22, 44, 22, 5.5, 4.2, True)
    draw_paddle_leaf(22, 24, 11, 33, 3.0, 3.2, True)
    # Side sucker small leaves
    draw_paddle_leaf(17, 32, 8, 36, 2.0, 2.2, False)

    # Arching pendulous fruiting stalk with golden wild banana hands & crimson flower bell (x=27..34, y=22..38)
    c.line(25, 22, 31, 24, grn[4])
    c.vline(31, 24, 35, grn[3])
    # 3 tiered hands of golden-yellow prehistoric bananas
    for hy in (25, 28, 31):
        c.rect(29, hy, 33, hy + 1, org[4])
        c.hline(29, 32, hy, yel[5])
    # Hanging maroon-crimson terminal banana heart blossom bell at bottom of stalk
    c.polygon([(31, 34), (29, 36), (31, 39), (33, 36)], mpl[2])
    c.px(30, 36, brk[4])
    c.px(31, 35, brk[5])

    c.outline(dwd[0])
    c.shadow_under(24.5, 44.5, 14.5, 2.5, fol[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-frg-msh (2x2 = 32x32, Class B)
# 식용 황금 꾀꼬리버섯 무리 — Tidy patch of warm golden-orange fluted chanterelle mushrooms.
# ---------------------------------------------------------------------------
def make_frg_msh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    org = R["orange"]
    yel = R["yellow"]
    rft = R["rooftile"]
    cha = R["cha"]

    # Soft multi-lobed emerald moss bed
    c.foliage_lobe(16.0, 24.0, 12.0, 4.6, fol, seed=0.5)
    c.foliage_lobe(10.0, 24.5, 6.2, 3.2, mos, seed=1.9)
    c.foliage_lobe(22.0, 24.5, 6.2, 3.2, grn, seed=3.2)

    def draw_chanterelle(cx: int, top_y: int, bot_y: int, top_rx: float) -> None:
        h = max(1, bot_y - top_y)
        # Flaring trumpet/vase silhouette with decurrent golden gill folds
        for y in range(top_y + 1, bot_y + 1):
            t = (y - top_y) / h
            # Vase flare: wide wavy top tapering smoothly into stem
            hw = max(1.0, top_rx * ((1.0 - t) ** 1.25) + 1.2)
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(1.0, hw)
                if nx < -0.35:
                    col = yel[5]
                elif nx < 0.15:
                    col = org[4]
                elif nx < 0.55:
                    col = rft[4]
                else:
                    col = org[2]
                # Vertical decurrent chanterelle gill ridges
                if y < bot_y - 2 and (x - cx) % 2 == 0:
                    col = yel[4] if nx < 0 else org[3]
                c.px(x, y, col)
        # Wavy upturned funnel cap top with sunken darker apricot center!
        c.ellipse(cx, top_y + 1.0, top_rx, 2.2, org[4])
        for dx in range(-int(top_rx), int(top_rx) + 1):
            wy = top_y + int(round(0.6 * math.sin(dx * 1.4)))
            c.px(cx + dx, wy, yel[5] if dx <= 0 else org[4])
        c.ellipse(cx, top_y + 1.0, max(1.2, top_rx * 0.45), 1.0, rft[3])

    # 5 clustered golden chanterelles in 3/4 depth order
    draw_chanterelle(18, 10, 23, 5.2)  # tall back-right chanterelle
    draw_chanterelle(11, 12, 25, 5.6)  # hero left chanterelle
    draw_chanterelle(23, 16, 25, 4.0)  # mid-right chanterelle
    draw_chanterelle(16, 18, 26, 3.6)  # front-center chanterelle
    draw_chanterelle(7, 19, 25, 2.8)   # small outer-left chanterelle

    c.outline(cha[1])
    c.shadow_under(16.5, 28.2, 12.2, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-frg-hny (2x3 = 32x48, Class A)
# 고목 속 야생 원시 벌집 — Split mossy tree trunk housing dripping golden honeycomb combs.
# ---------------------------------------------------------------------------
def make_frg_hny() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    org = R["orange"]
    yel = R["yellow"]
    fwd = R["floorwood"]
    crm = R["cream"]

    # Mossy base & roots (y=39..45)
    c.foliage_lobe(16.0, 42.5, 11.5, 3.5, fol, seed=1.0)

    # Ancient hollow tree snag trunk (x=7..24, y=9..43)
    for y in range(9, 44):
        flare = max(0, (y - 35) // 2)
        x0 = 8 - flare
        x1 = 23 + flare
        for x in range(x0, x1 + 1):
            nx = (x - 15.5) / 8.0
            col = ced[4] if nx < -0.4 else (wod[3] if nx < 0.1 else (wod[2] if nx < 0.5 else dwd[2]))
            if (x * 5 + y // 3) % 4 == 0:
                col = dwd[1] if nx > -0.1 else wod[2]
            c.px(x, y, col)

    # Moss & fern crown on jagged broken snag top (y=5..13)
    c.foliage_lobe(15.5, 9.0, 7.8, 4.0, fol, seed=0.6)
    c.foliage_lobe(12.5, 8.5, 5.2, 3.0, grn, seed=2.2)
    c.foliage_lobe(20.0, 41.0, 4.8, 2.4, mos, seed=3.4)

    # Split vertical front tree hollow cavity (x=11..20, y=15..36)
    c.ellipse(15.5, 25.5, 5.2, 10.8, ced[3])
    c.ellipse(15.5, 25.5, 4.4, 9.8, dwd[0])

    # 4 stacked tiers of golden honeycomb slabs hanging inside cavity
    for idx, cy_comb in enumerate((18, 22, 26, 30)):
        rx_c = 3.8 if idx in (1, 2) else 3.0
        c.ellipse(15.5, cy_comb, rx_c, 2.0, fwd[3])
        c.ellipse(15.3, cy_comb - 0.3, rx_c * 0.82, 1.5, org[4])
        # Hex-cell honeycomb stipple
        for hx in range(int(15.5 - rx_c + 1), int(15.5 + rx_c)):
            c.px(hx, cy_comb, yel[5] if (hx + idx) % 2 == 0 else fwd[4])

    c.outline(dwd[0])
    c.shadow_under(16.5, 45.2, 12.0, 2.2, fol[0])

    # Glistening golden honey ribbons & droplets dripping from lower comb AFTER outline!
    c.vline(14, 31, 37, org[4])
    c.vline(17, 31, 35, org[4])
    c.px(14, 32, yel[5])
    c.px(14, 38, yel[5])
    c.px(17, 36, yel[5])
    c.px(13, 18, crm[6])
    c.px(15, 22, crm[6])
    # Two tiny golden prehistoric bees hovering near hive mouth
    c.px(7, 21, yel[5])
    c.px(6, 20, crm[6])
    c.px(25, 24, yel[5])
    c.px(26, 23, crm[6])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-frg-bmb (2x3 = 32x48, Class A)
# 단단한 원시 마디줄기 숲 — Tight stand of thick pale-green jointed prehistoric reed stalks.
# ---------------------------------------------------------------------------
def make_frg_bmb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    stw = R["straw"]
    dwd = R["darkwood"]

    # Mossy rhizome root bed (y=39..45)
    c.foliage_lobe(16.0, 42.5, 10.5, 3.4, fol, seed=1.5)
    c.foliage_lobe(12.0, 43.0, 5.5, 2.5, mos, seed=2.7)

    # Background darker lance-leaf sprays behind culms
    for lx, ly in ((9, 14), (23, 16), (8, 26), (24, 27)):
        c.pointed_leaf(lx, ly, lx + (-5 if lx < 16 else 5), ly - 3, 1.6, fol[0], fol[2], grn[3])
        c.pointed_leaf(lx, ly, lx + (-6 if lx < 16 else 6), ly + 2, 1.6, fol[0], fol[2], fol[4])

    # 6 sturdy jointed pale-green prehistoric bamboo/reed culms
    culms = [
        (11, 10, 42, 1),  # back-left culm
        (21, 11, 42, 1),  # back-right culm
        (8, 18, 43, 1),   # outer-left culm
        (24, 20, 43, 1),  # outer-right culm
        (15, 6, 43, 2),   # central hero thick culm
        (18, 14, 44, 1),  # front-right culm
    ]
    for cx_b, y_top, y_bot, hw in culms:
        for y in range(y_top, y_bot + 1):
            is_node = (y - y_top) % 7 == 0 and y > y_top + 1
            for x in range(cx_b - hw, cx_b + hw + 1):
                if is_node:
                    c.px(x, y, stw[4] if x <= cx_b else mid[2])
                    if y + 1 <= y_bot:
                        c.px(x, y + 1, fol[1])
                else:
                    if x == cx_b - hw:
                        c.px(x, y, mid[6])
                    elif x <= cx_b:
                        c.px(x, y, mid[5])
                    else:
                        c.px(x, y, mid[3])
        # Tapered shoot tip
        c.px(cx_b, y_top - 1, mid[6])

    # Foreground feathery pointed lance-leaf tufts sprouting from joints
    sprays = [
        (13, 13, 5, 10), (13, 13, 6, 16),
        (17, 12, 26, 9), (17, 12, 25, 15),
        (13, 27, 4, 25), (20, 28, 28, 26),
        (15, 6, 10, 3), (15, 6, 20, 3),
    ]
    for x0, y0, x1, y1 in sprays:
        c.pointed_leaf(x0, y0, x1, y1, 1.5, fol[1], grn[4], mid[6])

    c.outline(dwd[0])
    c.shadow_under(16.5, 45.2, 11.5, 2.2, fol[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-frg-bry", 2, 2, "Class B", make_frg_bry),
    ("ph-w02-frg-gld", 2, 2, "Class B", make_frg_gld),
    ("ph-w02-frg-rot", 2, 2, "Class B", make_frg_rot),
    ("ph-w02-frg-sap", 3, 4, "Class A", make_frg_sap),
    ("ph-w02-frg-hrb", 2, 2, "Class B", make_frg_hrb),
    ("ph-w02-frg-nut", 2, 2, "Class B", make_frg_nut),
    ("ph-w02-frg-ban", 3, 3, "Class A", make_frg_ban),
    ("ph-w02-frg-msh", 2, 2, "Class B", make_frg_msh),
    ("ph-w02-frg-hny", 2, 3, "Class A", make_frg_hny),
    ("ph-w02-frg-bmb", 2, 3, "Class A", make_frg_bmb),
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
            raise ValueError(f"{name}: pure #000000 pixel!")
        if rgb in allowed_rgbs:
            continue
        raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 384
    stage_area_h = 280
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b06 Berry Bushes, Wild Tubers, Herbs & Resin Trees (4x QA | prehistoric.json)",
        fill=(228, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(26, 34, 38, 255), outline=(54, 72, 76, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 48, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(46, 58, 62, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(62, 78, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(62, 78, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(82, 106, 112, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box4[2] < box1[0] or box1[3] < box4[1] or box4[3] < box1[1])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 50, 255), outline=(88, 112, 118, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 244, 240, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 176, 172, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
