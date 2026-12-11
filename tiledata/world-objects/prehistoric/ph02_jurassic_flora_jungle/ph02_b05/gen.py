#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b05.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b05
Title: 이끼 낀 거대 쓰러진 고목·속빈 통나무·덩굴 아치 (10)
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
                    + 0.17 * math.sin(5.0 * ang + seed)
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

    def bezier_tube(
        self,
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        r0: float,
        r2: float,
        col_hi: RGBA,
        col_mid: RGBA,
        col_sh: RGBA,
        steps: int = 32,
    ) -> None:
        for i in range(steps + 1):
            t = i / steps
            omt = 1.0 - t
            cx = omt * omt * p0[0] + 2 * omt * t * p1[0] + t * t * p2[0]
            cy = omt * omt * p0[1] + 2 * omt * t * p1[1] + t * t * p2[1]
            rad = r0 * (1.0 - t) + r2 * t
            ir = max(1, int(round(rad)))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= rad * rad + 0.35:
                        col = col_hi if (dx + dy < 0) else (col_mid if (dx + dy <= 1) else col_sh)
                        self.px(int(round(cx)) + dx, int(round(cy)) + dy, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-log-hol (4x2 = 64x32, Class B)
# 속 빈 거대 쓰러진 레드우드 — Massive hollow fallen redwood log draped with moss & ferns.
# ---------------------------------------------------------------------------
def make_log_hol() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    aka = R["aka"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    crm = R["cream"]

    # Ground fern tufts behind & around log
    c.fern_sprig(12, 24, 200, 7, 0.4, fol)
    c.fern_sprig(53, 23, -15, 7, 0.4, fol)

    # Massive fallen reddish-brown dawn redwood cylinder (x=6..58, y=9..25)
    for x in range(7, 58):
        t = (x - 7) / 50.0
        cy_l = 16.5 + 1.0 * math.sin(t * math.pi)
        ry_l = 7.4 - 1.1 * t
        y0 = int(round(cy_l - ry_l))
        y1 = int(round(cy_l + ry_l))
        for y in range(y0, y1 + 1):
            ny = (y - cy_l) / max(1.0, ry_l)
            if ny < -0.52:
                col = aka[5]
            elif ny < -0.10:
                col = aka[4]
            elif ny < 0.32:
                col = cha[3]
            elif ny < 0.68:
                col = aka[2]
            else:
                col = dwd[1]
            # Fibrous horizontal redwood bark furrows & ridges
            if (y * 5 + x // 4) % 4 == 0:
                col = aka[2] if ny < 0 else dwd[1]
            elif (y * 3 + x // 5) % 7 == 0 and ny < 0.2:
                col = aka[6]
            c.px(x, y, col)

    # Splintered right broken end (x=55..59)
    for sy, slen in ((12, 3), (15, 4), (18, 2), (20, 3)):
        c.hline(56, 56 + slen, sy, ced[4] if sy < 17 else wod[2])

    # Cavernous left hollow tunnel entrance (cx=8.5, cy=16.5)
    c.ellipse(8.5, 16.5, 4.2, 7.2, ced[4])
    c.ellipse(8.5, 16.5, 3.2, 5.8, cha[2])
    c.ellipse(8.8, 16.8, 2.4, 4.6, dwd[0])
    # Broken top skylight hole along spine showing hollow dark interior (x=36..43, y=11..14)
    c.ellipse(39.5, 13.0, 4.2, 2.0, ced[4])
    c.ellipse(39.5, 13.2, 3.2, 1.3, dwd[0])

    # Lush multi-lobed emerald moss saddles draped over redwood back
    c.foliage_lobe(20.5, 11.5, 8.5, 4.2, mos, seed=0.8)
    c.foliage_lobe(28.0, 12.0, 7.5, 3.8, fol, seed=1.9)
    c.foliage_lobe(48.5, 12.5, 6.5, 3.6, grn, seed=3.2)
    # Hanging moss beards down front bark flank
    for mx, my0, my1 in ((18, 14, 19), (25, 15, 21), (30, 15, 19), (47, 15, 20)):
        c.vline(mx, my0, my1, mos[3])
        c.px(mx, my0, grn[4])
    # Arching fern shoot growing out of mossy top
    c.fern_sprig(24, 10, -125, 7, 0.7, grn)
    c.fern_sprig(25, 10, -55, 7, 0.7, grn)

    # Cluster of pale cream oyster/cap mushrooms on shaded front bark & hollow lip
    for mx, my, rw in ((14, 21, 2), (16, 23, 1), (42, 19, 2), (45, 21, 2), (51, 22, 1)):
        c.hline(mx - rw, mx + rw, my, crm[5])
        c.hline(mx - rw + 1, mx + rw, my + 1, crm[3])

    c.outline(dwd[0])
    c.shadow_under(32.5, 26.8, 27.0, 3.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-log-arc (4x4 = 64x64, Class A)
# 밀림 천연 뿌리·덩굴 아치 — Twisted living banyan roots arching high as a natural gateway.
# ---------------------------------------------------------------------------
def make_log_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    mid = R["midori"]

    # Basal fern & moss cushions anchoring left & right pillar feet (center x=22..41 open!)
    c.foliage_lobe(12.5, 56.0, 8.5, 3.8, fol, seed=0.7)
    c.foliage_lobe(51.5, 56.0, 8.5, 3.8, fol, seed=2.1)

    # Braided banyan root strands forming high archway (leaving walkable center portal open!)
    # Back darker root arch strand
    c.bezier_tube((14, 55), (16, 12), (32, 12), 3.0, 2.6, wod[3], wod[2], dwd[1], steps=36)
    c.bezier_tube((50, 55), (48, 12), (32, 12), 3.0, 2.6, wod[3], wod[2], dwd[1], steps=36)

    # Outer splayed buttress legs
    c.bezier_tube((6, 57), (11, 44), (14, 27), 2.4, 2.0, ced[4], wod[3], dwd[2], steps=24)
    c.bezier_tube((58, 57), (53, 44), (50, 27), 2.2, 2.0, wod[3], wod[2], dwd[1], steps=24)
    c.bezier_tube((19, 57), (16, 45), (16, 28), 2.0, 1.8, wod[4], wod[2], dwd[2], steps=22)
    c.bezier_tube((45, 57), (48, 45), (48, 28), 2.0, 1.8, wod[3], wod[2], dwd[1], steps=22)

    # Hero twisted front living-root arch cables intertwining over the crown
    c.bezier_tube((11, 56), (11, 16), (32, 14), 3.2, 2.8, ced[5], wod[3], dwd[2], steps=38)
    c.bezier_tube((53, 56), (53, 16), (32, 14), 3.0, 2.8, ced[4], wod[3], dwd[1], steps=38)
    # Secondary braided crossover vine-root across top lintel
    c.bezier_tube((15, 30), (24, 9), (44, 17), 1.8, 1.6, ced[4], wod[3], dwd[2], steps=28)

    # Multi-lobed emerald moss, vine leaves & epiphytic ferns crowning the arch lintel
    c.foliage_lobe(32.0, 10.5, 11.5, 5.5, fol, seed=1.1)
    c.foliage_lobe(20.0, 14.0, 8.5, 5.2, grn, seed=2.4)
    c.foliage_lobe(44.0, 14.5, 8.5, 5.2, fol, seed=3.6)
    c.foliage_lobe(12.5, 23.0, 6.5, 4.8, mos, seed=4.5)
    c.foliage_lobe(51.5, 23.5, 6.5, 4.8, mid, seed=5.3)
    c.foliage_lobe(27.0, 11.0, 7.0, 4.0, grn, seed=0.3)
    c.fern_sprig(19, 9, 210, 7, 0.5, grn)
    c.fern_sprig(45, 9, -30, 7, 0.5, fol)

    # Trailing hanging liana tendrils draping inside upper arch shoulders (keeping lower doorway clear)
    for vx, vy0, vy1 in ((20, 18, 29), (24, 16, 25), (39, 16, 26), (43, 18, 30)):
        c.vline(vx, vy0, vy1, fol[3])
        c.px(vx - 1, vy0 + 3, grn[4])
        c.px(vx + 1, vy1 - 2, mos[4])

    c.outline(dwd[0])
    c.shadow_under(12.5, 59.0, 9.5, 2.4, fol[0])
    c.shadow_under(51.5, 59.0, 9.5, 2.4, fol[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-log-brg (5x2 = 80x32, Class B)
# 계곡 가로지른 쓰러진 고목 다리 — Long weathered fallen conifer trunk serving as log bridge.
# ---------------------------------------------------------------------------
def make_log_brg() -> Canvas:
    c = Canvas(5, 2)  # 80x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    org = R["orange"]
    crm = R["cream"]

    # Flared root-buttress anchor on left bank (x=2..13) & forked branch end on right bank (x=67..77)
    c.polygon([(2, 10), (12, 11), (12, 23), (3, 26), (2, 18)], wod[3])
    c.line(3, 11, 11, 13, ced[5])
    c.line(3, 24, 11, 21, dwd[2])
    c.polygon([(67, 11), (77, 8), (77, 14), (69, 17)], ced[4])
    c.polygon([(67, 17), (77, 21), (76, 25), (67, 22)], wod[2])

    # Spanning 5-tile bridge trunk: 3/4 flattened sun-bleached walkable top deck (y=10..15)
    # + rough bark-plated rounded front elevation (y=16..23)
    for x in range(8, 72):
        arch_y = int(round(-1.2 * math.sin((x - 8) / 64.0 * math.pi)))
        # Top walkable weathered timber plane (5px deep!)
        for dy in range(10 + arch_y, 16 + arch_y):
            col = ced[5] if dy <= 11 + arch_y else (stw[4] if dy <= 13 + arch_y else ced[4])
            if (x + dy * 7) % 11 == 0:
                col = ced[3]
            c.px(x, dy, col)
        # Crisp 1px front deck edge highlight
        c.px(x, 15 + arch_y, ced[6] if x % 5 != 0 else stw[3])
        # Front rounded bark elevation (8px tall)
        for dy in range(16 + arch_y, 24 + arch_y):
            t_v = (dy - (16 + arch_y)) / 7.0
            col = wod[3] if t_v < 0.35 else (wod[2] if t_v < 0.72 else dwd[2])
            if (x // 3 + dy) % 3 == 0:
                col = dwd[1] if t_v > 0.4 else wod[4]
            c.px(x, dy, col)

    # Emerald moss cushions along back/front edges & bank anchors (leaving walking strip clear!)
    for mx, my, rx_m in ((10, 11, 4.5), (27, 10, 4.0), (52, 10, 4.5), (69, 12, 4.2)):
        c.foliage_lobe(mx, my, rx_m, 2.2, mos, seed=mx * 0.3)
    for mx, my in ((19, 17), (38, 16), (59, 17)):
        c.foliage_lobe(mx, my, 3.8, 2.0, fol, seed=mx * 0.2)

    # Trailing jungle vines & small shelf fungi hanging beneath the log span
    for vx, vy1 in ((22, 27), (36, 28), (41, 26), (57, 27)):
        c.vline(vx, 22, vy1, fol[3])
        c.px(vx + 1, vy1 - 1, grn[4])
    for fx, fy in ((15, 20), (47, 19), (64, 20)):
        c.hline(fx - 1, fx + 1, fy, crm[5])
        c.px(fx, fy - 1, org[4])

    c.outline(dwd[0])
    # Contact shadows only under left and right bank anchor ends!
    c.shadow_under(8.5, 26.5, 6.5, 2.2, fol[0])
    c.shadow_under(71.5, 25.5, 6.5, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-log-stp (3x3 = 48x48, Class B)
# 거대 고목 뿌리 그루터기 — Enormous flared ancient tree stump ringed by buttress roots.
# ---------------------------------------------------------------------------
def make_log_stp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Fern sprays & moss beds nestled around root bays
    c.fern_sprig(11, 36, 200, 7, 0.4, fol)
    c.fern_sprig(37, 36, -20, 7, 0.4, fol)
    c.foliage_lobe(24.0, 39.5, 16.0, 4.5, fol, seed=1.4)

    # Main stump cylinder & fluted bark body (y=15..38, x=12..36)
    for y in range(15, 39):
        t = (y - 15) / 23.0
        hw = int(round(11.0 + 3.5 * (t ** 1.5)))
        for x in range(24 - hw, 24 + hw + 1):
            nx = (x - 24.0) / max(1.0, float(hw))
            if nx < -0.45:
                col = wod[4]
            elif nx < 0.05:
                col = wod[3]
            elif nx < 0.48:
                col = wod[2]
            else:
                col = dwd[2]
            if (x * 3 + y // 3) % 5 == 0:
                col = dwd[1] if nx > -0.1 else wod[2]
            c.px(x, y, col)

    # 5 dramatic flaring buttress roots sweeping outward to jungle floor
    c.bezier_tube((14, 24), (9, 33), (5, 40), 2.5, 1.8, ced[4], wod[3], dwd[2], steps=18)
    c.bezier_tube((34, 24), (39, 33), (43, 40), 2.4, 1.8, wod[3], wod[2], dwd[1], steps=18)
    c.bezier_tube((18, 27), (15, 36), (13, 43), 2.6, 1.8, ced[4], wod[3], dwd[2], steps=18)
    c.bezier_tube((30, 27), (33, 36), (35, 43), 2.5, 1.8, wod[3], wod[2], dwd[1], steps=18)
    c.bezier_tube((24, 29), (24, 37), (24, 44), 2.6, 1.8, wod[4], wod[3], dwd[2], steps=16)

    # Broad 3/4 elliptical cut top cross-section showing concentric growth rings & central hollow!
    c.ellipse(24.0, 15.5, 11.5, 5.5, wod[2])
    c.ellipse(24.0, 15.3, 10.2, 4.7, ced[5])
    c.ellipse(24.0, 15.3, 8.2, 3.7, fwd[4])
    c.ellipse(24.0, 15.3, 6.2, 2.8, ced[4])
    c.ellipse(24.0, 15.3, 4.0, 1.8, fwd[3])
    c.ellipse(24.0, 15.4, 2.3, 1.0, dwd[0])  # central weathered heartwood rot cavity
    # Jagged splintered bark teeth on back-left rim
    c.polygon([(13, 15), (15, 10), (18, 13)], ced[4])
    c.polygon([(31, 13), (34, 11), (35, 15)], wod[3])

    # Lush moss cushions tucked on buttress shoulders
    c.foliage_lobe(16.5, 22.0, 4.2, 2.5, mos, seed=0.6)
    c.foliage_lobe(19.0, 39.5, 4.2, 2.4, grn, seed=2.2)
    c.foliage_lobe(29.5, 39.5, 4.2, 2.4, mos, seed=3.5)

    c.outline(dwd[0])
    c.shadow_under(24.5, 43.8, 19.5, 3.0, fol[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-log-pil (3x2 = 48x32, Class B)
# 쓰러진 통나무·가지 무더기 — Tangled windfall pile of snapped prehistoric branches & moss.
# ---------------------------------------------------------------------------
def make_log_pil() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Moss & fern litter bed underneath windfall
    c.foliage_lobe(24.0, 23.5, 17.0, 4.5, fol, seed=1.1)

    # Bottom-left thick fallen bough (angled left-down to right)
    c.bezier_tube((6, 22), (20, 21), (36, 24), 3.4, 2.6, wod[4], wod[3], dwd[2], steps=26)
    c.ellipse(6.0, 22.0, 2.0, 3.2, ced[5])

    # Bottom-right reddish conifer limb crossing forward
    c.bezier_tube((17, 25), (30, 21), (42, 18), 3.2, 2.4, aka[4], aka[3], dwd[1], steps=24)
    c.ellipse(42.0, 18.0, 1.8, 2.6, ced[4])

    # Upper diagonal snapped trunk resting over the two lower logs
    c.bezier_tube((10, 12), (24, 16), (39, 24), 3.5, 2.5, ced[4], wod[3], dwd[2], steps=28)
    # Jagged splintered left break on upper log
    c.polygon([(7, 11), (11, 9), (11, 15), (8, 14)], ced[5])
    c.px(6, 12, ced[6])

    # Snapped protruding deadwood twigs & loose bark plates
    c.line(22, 14, 18, 7, ced[4])
    c.line(23, 14, 25, 8, wod[3])
    c.line(33, 19, 39, 12, ced[3])

    # Emerald moss cushions & fern tufts binding the log pile
    c.foliage_lobe(23.5, 16.5, 5.5, 3.0, mos, seed=2.0)
    c.foliage_lobe(31.0, 21.0, 4.8, 2.6, grn, seed=3.4)
    c.fern_sprig(15, 24, 195, 6, 0.3, grn)

    c.outline(dwd[0])
    c.shadow_under(24.5, 27.5, 19.5, 2.8, fol[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-log-vin (3x3 = 48x48, Class A)
# 커튼처럼 늘어진 밀림 덩굴벽 — Thick hanging liana curtains with broad leaves & knotted vines.
# ---------------------------------------------------------------------------
def make_log_vin() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]

    # Overhead gnarled host branch & knotted liana beam (y=5..13, x=4..43)
    c.bezier_tube((4, 10), (24, 7), (43, 10), 2.8, 2.6, ced[4], wod[3], dwd[2], steps=32)
    c.bezier_tube((6, 12), (24, 13), (41, 11), 1.8, 1.8, wod[4], wod[2], dwd[1], steps=28)

    # Hanging curtain of 10 staggered woody lianas & leafy creeper strands (y=12..44)
    strands = [
        (7, 38, True), (11, 43, False), (15, 35, True), (19, 44, False),
        (24, 41, True), (28, 34, False), (32, 44, True), (36, 39, False), (40, 42, True),
    ]
    for sx, y_end, is_woody in strands:
        for y in range(11, y_end + 1):
            wx = sx + int(round(1.1 * math.sin(y * 0.32 + sx)))
            if is_woody:
                c.px(wx, y, ced[3] if y % 4 != 0 else wod[4])
                c.px(wx + 1, y, wod[2])
            else:
                c.px(wx, y, grn[3])
                c.px(wx + 1, y, fol[2])
            # Broad heart-shaped creeper leaves sprouting along hanging curtain
            if y % 5 == (sx % 3) and y < y_end - 2:
                side = -1 if (y // 5) % 2 == 0 else 1
                c.rect(wx + side * 2, y, wx + side * 3, y + 1, grn[4] if side < 0 else fol[3])
                c.px(wx + side * 2, y, grn[5] if side < 0 else mid[5])
        # Coiled tendril tip at bottom
        c.px(sx, y_end + 1, mos[4])

    # Multi-lobed clustered jungle foliage crowning the top beam & mid-curtain knots
    c.foliage_lobe(13.0, 9.5, 8.0, 4.5, fol, seed=0.6)
    c.foliage_lobe(25.0, 8.5, 9.0, 4.8, grn, seed=1.8)
    c.foliage_lobe(36.0, 9.5, 8.0, 4.5, fol, seed=2.9)
    c.foliage_lobe(18.0, 19.5, 5.5, 3.8, mid, seed=4.1)
    c.foliage_lobe(33.0, 21.0, 5.5, 3.8, fol, seed=5.0)

    c.outline(dwd[0])
    c.shadow_under(24.0, 45.2, 18.0, 2.0, fol[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-log-rot (2x2 = 32x32, Class B)
# 버섯 핀 썩은 고목 토막 — Crumbling dark cedar log encrusted with golden shelf mushrooms & lichen.
# ---------------------------------------------------------------------------
def make_log_rot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    aka = R["aka"]
    ced = R["cedar"]
    fol = R["foliage"]
    mos = R["moss"]
    tel = R["teal"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]

    # Damp moss & crumbling punky wood chips on ground
    c.foliage_lobe(16.0, 24.5, 11.5, 3.8, fol, seed=0.8)

    # Short chunky crumbling dark cedar log block (x=5..26, y=11..24)
    for x in range(6, 26):
        # Jagged rotted top contour collapsing slightly in middle
        dip = 2 if 13 <= x <= 18 else 0
        for y in range(11 + dip, 25):
            ny = (y - 17.5) / 7.0
            if dip > 0 and y <= 14:
                col = aka[3] if (x + y) % 2 == 0 else aka[2]  # exposed red-brown punky rot
            elif ny < -0.35:
                col = wod[3]
            elif ny < 0.25:
                col = wod[2]
            else:
                col = dwd[2]
            if (x * 5 + y) % 4 == 0:
                col = dwd[1]
            c.px(x, y, col)

    # Crumbling hollow left face
    c.ellipse(6.5, 18.0, 2.4, 5.5, ced[3])
    c.ellipse(6.5, 18.2, 1.5, 3.6, dwd[0])

    # Pale seafoam-teal crustose lichen patches on dark bark
    for lx, ly in ((9, 13), (10, 14), (21, 13), (22, 14), (23, 13), (12, 22)):
        c.px(lx, ly, mos[5] if (lx + ly) % 2 == 0 else tel[4])

    # 5 warm golden-amber overlapping shelf mushrooms
    for fx, fy, rx_f in ((11, 17, 3.2), (16, 19, 3.4), (21, 17, 2.8), (14, 15, 2.4), (23, 21, 2.4)):
        c.ellipse(fx, fy + 0.6, rx_f, 1.3, dwd[1])
        c.ellipse(fx, fy, rx_f, 1.3, yel[4])
        c.ellipse(fx, fy - 0.2, rx_f * 0.72, 0.9, org[4])
        c.px(int(fx - 1), int(fy), crm[5])

    c.outline(dwd[0])
    c.shadow_under(16.5, 27.5, 12.0, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-log-rut (4x2 = 64x32, Class B, decal: true)
# 땅 위 뻗은 거대 뿌리 줄기 — Thick gnarled mossy surface root snaking across jungle floor.
# ---------------------------------------------------------------------------
def make_log_rut() -> Canvas:
    c = Canvas(4, 2)  # 64x32 (flat ground-hugging root decal!)
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    sol = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]

    # Subtle soil pockets tucked into serpentine root bends
    c.ellipse(22.0, 17.5, 6.5, 2.8, sol[1])
    c.ellipse(42.0, 14.5, 6.5, 2.8, sol[1])

    # Branching secondary lateral rootlets splaying into the earth
    c.bezier_tube((16, 14), (11, 9), (5, 7), 1.6, 0.8, ced[3], wod[2], dwd[2], steps=18)
    c.bezier_tube((27, 19), (23, 24), (16, 26), 1.6, 0.8, wod[3], wod[2], dwd[1], steps=18)
    c.bezier_tube((39, 13), (44, 8), (52, 6), 1.6, 0.8, ced[4], wod[2], dwd[2], steps=18)
    c.bezier_tube((48, 17), (53, 22), (59, 25), 1.5, 0.8, wod[3], wod[2], dwd[1], steps=18)

    # Main S-curving thick gnarled surface root spine (x=4..60)
    c.bezier_tube((4, 19), (16, 10), (32, 18), 3.0, 2.8, ced[4], wod[3], dwd[2], steps=36)
    c.bezier_tube((32, 18), (46, 24), (60, 13), 2.8, 1.8, ced[4], wod[3], dwd[2], steps=36)

    # Creeping emerald moss & tiny clover tufts hugging upper ridge of root
    for mx, my in ((13, 13), (14, 13), (15, 13), (24, 15), (25, 16), (36, 19), (37, 20), (47, 19), (48, 18)):
        c.px(mx, my, mos[4])
        c.px(mx, my + 1, fol[3])

    # Crisp decal outline (no floating drop shadow since decal=True)
    c.outline(dwd[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-log-cnv (4x3 = 64x48, Class A)
# 쓰러진 나무 속 천연 은신처 — Giant uprooted root-ball & leaning trunk forming mossy hollow.
# ---------------------------------------------------------------------------
def make_log_cnv() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    sol = R["soil"]
    stw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    ink = R["ink"]

    # Deep shaded survival cave hollow underneath the leaning trunk & root-plate (x=15..38, y=22..41)
    c.polygon([(14, 41), (15, 22), (35, 24), (40, 40)], ink[0])
    c.ellipse(25.5, 39.5, 11.5, 2.8, stw[2])  # dry golden fern bedding inside shelter floor
    c.hline(17, 33, 40, stw[3])
    c.hline(19, 30, 39, stw[4])

    # Leaning massive fallen trunk angling from high left root-ball down to right floor (x=22..59, y=15..41)
    c.bezier_tube((21, 17), (39, 25), (57, 36), 5.6, 4.0, ced[4], wod[3], dwd[2], steps=42)
    # Splintered right broken trunk end
    c.ellipse(57.5, 36.0, 2.4, 4.0, ced[5])
    c.ellipse(57.5, 36.2, 1.3, 2.4, dwd[1])

    # Towering vertical uprooted root-plate disk on the left (x=6..26, y=6..42)
    c.ellipse(15.5, 24.0, 9.2, 16.5, sol[1])
    c.ellipse(16.2, 24.0, 7.6, 14.5, sol[2])
    # Radiating tangled root tentacles gripping clods of earth across the root-ball
    for ang_d in range(0, 360, 28):
        rad = math.radians(ang_d)
        ex = int(round(16.0 + math.cos(rad) * 10.2))
        ey = int(round(24.0 + math.sin(rad) * 17.5))
        c.bezier_tube(
            (18, 22),
            (16 + math.cos(rad) * 5.0, 24 + math.sin(rad) * 9.0),
            (ex, ey),
            1.7,
            0.9,
            ced[4] if math.cos(rad) < 0 else wod[3],
            wod[2],
            dwd[1],
            steps=16,
        )

    # Lush multi-lobed emerald moss & fern canopy draping over root crown & leaning trunk roof
    c.foliage_lobe(16.5, 9.5, 7.5, 4.5, fol, seed=0.5)
    c.foliage_lobe(27.0, 15.5, 8.5, 4.5, grn, seed=1.7)
    c.foliage_lobe(38.0, 21.5, 8.0, 4.2, mos, seed=2.9)
    c.foliage_lobe(48.0, 27.5, 6.5, 3.5, fol, seed=4.0)
    c.fern_sprig(13, 8, 200, 6, 0.5, grn)
    c.fern_sprig(39, 39, -15, 7, 0.4, fol)

    c.outline(dwd[0])
    c.shadow_under(33.0, 43.5, 26.5, 3.0, fol[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-log-brc (2x3 = 32x48, Class A)
# 바위 감싼 교살 덩굴 기둥 — Mossy basalt boulder tightly caged by woody climbing vines.
# ---------------------------------------------------------------------------
def make_log_brc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Basal moss & fern skirt
    c.foliage_lobe(16.0, 42.0, 11.5, 3.8, fol, seed=1.3)

    # Tall faceted angular basalt monolith boulder (x=7..24, y=9..42)
    c.polygon([(10, 9), (21, 9), (25, 16), (24, 41), (8, 41), (7, 17)], kur[2])
    # Top 3/4 sunlit basalt table facet
    c.polygon([(10, 9), (21, 9), (23, 14), (14, 15), (8, 13)], stn[4])
    # Left sunlit vertical rock plane
    c.polygon([(8, 13), (14, 15), (14, 41), (8, 41)], stn[3])
    # Right shaded vertical rock plane
    c.polygon([(14, 15), (23, 14), (24, 41), (14, 41)], kur[2])
    # Crisp rock ridge highlight & basalt cracks
    c.vline(14, 15, 40, stn[5])
    c.hline(10, 20, 10, stn[5])
    c.line(16, 23, 22, 26, kur[0])

    # Thick crisscrossing woody strangler-fig vines caging the basalt boulder!
    c.bezier_tube((7, 42), (11, 29), (24, 21), 1.8, 1.5, ced[4], wod[3], dwd[2], steps=24)
    c.bezier_tube((24, 42), (20, 31), (8, 22), 1.7, 1.5, ced[4], wod[2], dwd[1], steps=24)
    c.bezier_tube((8, 22), (14, 15), (22, 12), 1.5, 1.3, ced[5], wod[3], dwd[2], steps=20)
    c.bezier_tube((24, 21), (18, 14), (10, 11), 1.5, 1.2, ced[4], wod[3], dwd[2], steps=20)
    c.bezier_tube((15, 43), (16, 35), (13, 27), 1.4, 1.1, wod[4], wod[2], dwd[2], steps=16)

    # Multi-lobed emerald moss pads & strangler-vine leaf clusters bursting at crown & joints
    c.foliage_lobe(15.5, 9.5, 7.0, 4.0, fol, seed=0.7)
    c.foliage_lobe(13.0, 8.5, 5.2, 3.0, grn, seed=2.0)
    c.foliage_lobe(9.5, 22.5, 4.0, 2.8, mos, seed=3.1)
    c.foliage_lobe(22.5, 21.5, 4.0, 2.8, fol, seed=4.2)
    c.foliage_lobe(11.0, 39.5, 4.8, 2.8, grn, seed=5.0)
    c.foliage_lobe(21.5, 40.5, 4.5, 2.6, mos, seed=0.4)

    c.outline(dwd[0])
    c.shadow_under(16.5, 45.0, 12.0, 2.2, fol[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-log-hol", 4, 2, "Class B", make_log_hol),
    ("ph-w02-log-arc", 4, 4, "Class A", make_log_arc),
    ("ph-w02-log-brg", 5, 2, "Class B", make_log_brg),
    ("ph-w02-log-stp", 3, 3, "Class B", make_log_stp),
    ("ph-w02-log-pil", 3, 2, "Class B", make_log_pil),
    ("ph-w02-log-vin", 3, 3, "Class A", make_log_vin),
    ("ph-w02-log-rot", 2, 2, "Class B", make_log_rot),
    ("ph-w02-log-rut", 4, 2, "Class B (decal)", make_log_rut),
    ("ph-w02-log-cnv", 4, 3, "Class A", make_log_cnv),
    ("ph-w02-log-brc", 2, 3, "Class A", make_log_brc),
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
    cell_w, cell_h = 364, 396
    stage_area_h = 284
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b05 Mossy Fallen Redwoods, Hollow Logs & Root Arches (4x QA | prehistoric.json)",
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
