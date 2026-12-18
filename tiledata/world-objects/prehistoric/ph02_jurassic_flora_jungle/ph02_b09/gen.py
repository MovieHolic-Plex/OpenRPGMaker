#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b09.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b09
Title: 거대 고대 곤충 둥지·호박 수지 흘러내린 고목·거미줄 굴 (10)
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def outline_mask(self, col: RGBA, y_min: int = 0, y_max: int | None = None) -> None:
        """Add 4-neighbor outer outline around currently opaque pixels."""
        if y_max is None:
            y_max = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y_min), min(self.h - 1, y_max) + 1):
            for x in range(self.w):
                if snap[y, x] == 0:
                    has_nb = (
                        (x > 0 and snap[y, x - 1] > 0)
                        or (x + 1 < self.w and snap[y, x + 1] > 0)
                        or (y > 0 and snap[y - 1, x] > 0)
                        or (y + 1 < self.h and snap[y + 1, x] > 0)
                    )
                    if has_nb:
                        self.px(x, y, col)

    def leaf_cluster(self, cx: int, cy: int, r: int, ramp: list[RGBA]) -> None:
        """Multi-lobed pixel leaf tuft (top-left lit, dark lower pocket)."""
        self.ellipse(cx, cy + 1, r, max(1, r - 1), ramp[1])
        self.ellipse(cx, cy, r, max(1, r - 1), ramp[3])
        self.ellipse(cx - 1, cy - 1, max(1, r - 1), max(1, r - 2), ramp[4])
        if len(ramp) > 5 and r >= 3:
            self.px(cx - 1, cy - 1, ramp[5])
            self.px(cx, cy - 2, ramp[5])

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-bug-ant (3x4 = 48x64, Class A)
# Sculpted fluted terracotta-ochre giant prehistoric termite mound studded with vent holes.
# ---------------------------------------------------------------------------
def make_bug_ant() -> Canvas:
    c = Canvas(3, 4)
    cha = R["cha"]
    rft = R["rooftile"]
    brk = R["brick"]
    sol = R["soil"]
    fol = R["foliage"]
    mos = R["moss"]
    kur = R["kuro"]
    org = R["orange"]

    # Flared earthen base mound (y=44..60)
    c.ellipse(24.0, 54.0, 19.5, 6.5, sol[1])
    c.ellipse(23.5, 53.0, 18.0, 5.8, cha[3])
    c.ellipse(23.0, 52.0, 15.5, 4.8, cha[4])

    # Fluted buttress spires (back-to-front, left-to-right top-left lighting)
    spires = [
        # (cx, top_y, bot_y, top_rx, bot_rx)
        (15, 19, 53, 3.2, 6.5),
        (33, 23, 53, 3.0, 6.2),
        (24, 6, 54, 4.5, 9.5),
        (11, 33, 55, 2.8, 5.2),
        (36, 35, 55, 2.8, 5.0),
        (19, 25, 56, 3.8, 7.0),
        (29, 28, 56, 3.5, 6.5),
    ]
    for cx, ty, by, trx, brx in spires:
        for y in range(ty, by + 1):
            t = (y - ty) / max(1, by - ty)
            rx = trx + (brx - trx) * (t ** 0.85) + 0.4 * math.sin(y * 0.6 + cx)
            x0 = int(round(cx - rx))
            x1 = int(round(cx + rx))
            for x in range(x0, x1 + 1):
                rel = (x - cx) / max(1.0, rx)
                # Fluted vertical rib modulation
                rib = 0.22 * math.sin((x - cx) * 1.45)
                shade = rel + rib
                if shade < -0.45:
                    col = cha[6] if y < ty + 14 else cha[5]
                elif shade < 0.05:
                    col = rft[4] if (x + y) % 5 != 0 else cha[5]
                elif shade < 0.48:
                    col = cha[3] if (x * 3 + y) % 6 != 0 else brk[3]
                else:
                    col = cha[2] if y < by - 6 else sol[1]
                c.px(x, y, col)

        # 3/4 Open chimney vent mouth at top of each spire (clear oval top plane!)
        c.ellipse(cx, ty + 1, trx + 0.6, 2.1, cha[5])
        c.ellipse(cx - 0.4, ty + 0.7, trx + 0.2, 1.7, cha[6])
        c.ellipse(cx + 0.2, ty + 1.1, max(1.2, trx - 1.0), 1.1, cha[0])
        c.px(int(cx), ty + 1, sol[0])

    # Horizontal clay accretion ridges & sculpted mud folds
    for ry in (16, 24, 32, 40, 47):
        span = 6 + (ry - 10) // 3
        for x in range(24 - span, 24 + span):
            if c.get_alpha(x, ry) > 0:
                if x < 23:
                    c.px(x, ry, cha[6])
                    c.px(x, ry + 1, cha[3])
                else:
                    c.px(x, ry, cha[4])
                    c.px(x, ry + 1, cha[1])

    # Dark ventilation pores studded across the mound elevation + lit lower rims
    vents = [
        (22, 14), (26, 18), (15, 27), (23, 23), (32, 30),
        (18, 34), (25, 31), (29, 38), (12, 41), (21, 42),
        (28, 45), (35, 43), (16, 49), (24, 50), (31, 51),
    ]
    for vx, vy in vents:
        c.rect(vx - 1, vy, vx + 1, vy + 1, cha[0])
        c.px(vx, vy, sol[0])
        c.hline(vx - 1, vx + 1, vy + 2, cha[5] if vx < 26 else cha[4])
        c.px(vx - 1, vy - 1, cha[2])

    # Mossy jungle turf & tiny fern tufts around base roots
    for mx, my, mr in [(9, 53, 3), (14, 56, 3), (34, 56, 3), (39, 53, 2), (24, 58, 3)]:
        c.leaf_cluster(mx, my, mr, fol if mx % 2 == 1 else mos)

    c.outline_mask(cha[0])
    c.shadow_ellipse(25.5, 57.5, 20.5, 5.2, kur[0])

    # Giant amber worker termites crawling near vents (drawn AFTER outline)
    for tx, ty in [(20, 20), (25, 36), (18, 46), (30, 48)]:
        c.px(tx, ty, cha[0])
        c.px(tx + 1, ty, org[4])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-bug-coc (2x3 = 32x48, Class A)
# Gnarled mossy limb suspending oversized silken amber prehistoric insect cocoons.
# ---------------------------------------------------------------------------
def make_bug_coc() -> Canvas:
    c = Canvas(2, 3)
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    fol = R["foliage"]
    mos = R["moss"]
    org = R["orange"]
    rft = R["rooftile"]
    yel = R["yellow"]
    crm = R["cream"]
    kur = R["kuro"]

    # Sturdy gnarled anchor trunk on left (x=3..12, y=6..43)
    c.poly([(3, 43), (13, 44), (11, 24), (10, 8), (5, 7), (4, 26)], wod[2])
    # Bark ridges and top-left highlight on trunk
    c.vline(5, 8, 42, ced[4])
    c.vline(6, 8, 42, wod[4])
    c.vline(8, 10, 42, wod[2])
    c.vline(10, 12, 43, dkw[1])
    # Flared root toes
    c.poly([(2, 43), (7, 41), (8, 44), (2, 45)], wod[3])
    c.poly([(9, 42), (15, 44), (14, 45), (8, 45)], wod[1])
    # 3/4 Top plane of broken upper trunk stub (x=5..10, y=5..8)
    c.ellipse(7.5, 6.5, 3.2, 2.0, ced[5])
    c.px(7, 6, wod[3])

    # Heavy horizontal gnarled bough extending right (x=8..29, y=7..15)
    c.poly([(8, 9), (20, 7), (29, 9), (29, 13), (20, 13), (9, 15)], wod[2])
    # Clear 3/4 visible top bark plane + lush emerald moss blanket on limb top
    c.hline(9, 27, 8, ced[4])
    c.hline(10, 28, 9, wod[4])
    c.hline(10, 27, 12, dkw[1])
    c.hline(9, 19, 13, dkw[0])
    for mx, my in [(11, 7), (16, 7), (22, 8), (26, 9), (6, 22), (8, 38)]:
        c.leaf_cluster(mx, my, 2, fol if mx % 2 == 0 else mos)

    # Three suspended oversized ribbed amber cocoons at staggered depths
    cocoons = [
        # (cx, anchor_y, top_y, bot_y, max_rx)
        (25, 12, 16, 30, 3.2),  # back-right cocoon
        (15, 13, 19, 37, 4.2),  # large front-center cocoon
        (22, 13, 25, 41, 3.6),  # lower right-front cocoon
    ]
    for cx, ay, ty, by, mrx in cocoons:
        # Silken suspension anchor threads + silk web collar
        c.vline(cx, ay, ty, crm[5])
        c.vline(cx - 1, ay + 1, ty, yel[4])
        c.hline(cx - 1, cx + 1, ty, crm[6])

        # Spindle-shaped metameric amber cocoon body
        mid_y = (ty + by) * 0.52
        half_h = (by - ty) * 0.5
        for y in range(ty + 1, by + 1):
            dy = (y - mid_y) / max(1.0, half_h)
            profile = max(0.0, 1.0 - dy * dy) ** 0.62
            rx = max(1.0, mrx * profile)
            x0 = int(round(cx - rx))
            x1 = int(round(cx + rx))
            is_seg_groove = ((y - ty) % 3 == 0)
            for x in range(x0, x1 + 1):
                rel = (x - cx) / max(1.0, rx)
                if is_seg_groove:
                    col = org[2] if rel < 0.2 else org[1]
                else:
                    if rel < -0.45:
                        col = org[5]
                    elif rel < 0.05:
                        col = org[4]
                    elif rel < 0.5:
                        col = rft[4]
                    else:
                        col = org[1]
                c.px(x, y, col)
        # Specular translucent inner glow & silk cross-wraps
        c.px(cx - 1, int(mid_y) - 2, crm[6])
        c.px(cx - 1, int(mid_y) - 1, org[5])
        c.line(cx - 2, int(mid_y) - 3, cx + 2, int(mid_y) - 1, yel[5])
        c.line(cx - 2, int(mid_y) + 2, cx + 2, int(mid_y) + 4, yel[4])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(16.0, 44.5, 13.0, 3.0, kur[0])
    # Tiny glowing silk droplets AFTER outline
    c.px(15, 38, yel[5])
    c.px(22, 42, org[5])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-bug-web (3x3 = 48x48, Class A)
# Twin mossy trunks bridged by thick glistening concentric giant spider-silk webs.
# ---------------------------------------------------------------------------
def make_bug_web() -> Canvas:
    c = Canvas(3, 3)
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    fol = R["foliage"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    crm = R["cream"]
    kur = R["kuro"]
    red = R["red"]

    # Dark subterranean spider burrow hollow nestled between the two trunks (x=12..35, y=24..42)
    c.ellipse(23.5, 35.0, 14.0, 8.5, dkw[1])
    c.ellipse(23.5, 35.5, 11.5, 6.5, dkw[0])
    c.ellipse(23.5, 36.0, 9.0, 5.0, kur[0])

    # Left mossy gnarled stump pillar (x=3..15, y=8..43)
    c.poly([(3, 42), (15, 43), (14, 12), (5, 10)], wod[2])
    c.vline(5, 12, 41, ced[4])
    c.vline(7, 12, 41, wod[4])
    c.vline(11, 13, 42, wod[1])
    c.vline(13, 13, 42, dkw[1])
    # 3/4 Top plane of left stump (y=8..13)
    c.ellipse(9.5, 10.5, 5.2, 2.8, ced[5])
    c.ellipse(9.5, 10.5, 3.5, 1.7, ced[3])
    c.leaf_cluster(7, 9, 3, fol)
    c.leaf_cluster(6, 40, 3, mos)

    # Right mossy gnarled stump pillar (x=33..45, y=7..43)
    c.poly([(33, 43), (45, 42), (43, 9), (34, 11)], wod[2])
    c.vline(35, 12, 42, ced[4])
    c.vline(37, 12, 42, wod[3])
    c.vline(41, 11, 41, wod[1])
    c.vline(43, 11, 41, dkw[1])
    # 3/4 Top plane of right stump
    c.ellipse(38.5, 9.5, 5.0, 2.8, ced[5])
    c.ellipse(38.5, 9.5, 3.2, 1.6, ced[3])
    c.leaf_cluster(41, 8, 3, fol)
    c.leaf_cluster(41, 40, 3, mos)

    # Silken funnel apron draping out onto ground (3/4 horizontal silk sheet)
    c.poly([(11, 39), (36, 39), (40, 44), (8, 44)], cwh[1])
    c.poly([(14, 40), (33, 40), (36, 43), (12, 43)], cwh[3])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(24.0, 44.0, 20.5, 3.5, kur[0])

    # Crisp glistening concentric giant spider-silk web (drawn AFTER trunk outline for airy silk!)
    cx, cy = 24, 24
    anchors = [
        (13, 11), (19, 10), (24, 10), (29, 10), (35, 10),
        (36, 17), (35, 24), (35, 32), (34, 39),
        (24, 41), (14, 39), (13, 32), (12, 24), (12, 17),
    ]
    # Top canopy bridge line
    c.line(12, 10, 36, 9, whi[5])
    for ax, ay in anchors:
        c.line(cx, cy, ax, ay, cwh[3])

    # Concentric polygonal orb-web rings
    for ring_scale, col in [(0.26, whi[5]), (0.46, cwh[4]), (0.68, whi[5]), (0.88, cwh[3])]:
        ring_pts: list[tuple[int, int]] = []
        for ax, ay in anchors:
            px = int(round(cx + (ax - cx) * ring_scale))
            py = int(round(cy + (ay - cy) * ring_scale))
            ring_pts.append((px, py))
        for i in range(len(ring_pts)):
            x1, y1 = ring_pts[i]
            x2, y2 = ring_pts[(i + 1) % len(ring_pts)]
            c.line(x1, y1, x2, y2, col)

    # Wrapped silk prey cocoon bundle stuck in web (x=28..32, y=18..23)
    c.ellipse(30.0, 20.5, 2.3, 3.0, crm[3])
    c.ellipse(29.6, 20.0, 1.7, 2.3, whi[5])
    c.hline(29, 31, 20, cwh[2])

    # Subtle glowing red arachnid eyes deep inside burrow + glistening dewdrop pearls
    c.px(22, 35, red[4])
    c.px(25, 35, red[4])
    for dx, dy in [(18, 17), (28, 15), (20, 29), (30, 28), (24, 19)]:
        c.px(dx, dy, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-bug-hiv (3x3 = 48x48, Class A)
# Layered papery grey-ochre giant hornet hive anchored to a dark mossy rock ledge.
# ---------------------------------------------------------------------------
def make_bug_hiv() -> Canvas:
    c = Canvas(3, 3)
    stn = R["stone"]
    kur = R["kuro"]
    fol = R["foliage"]
    mos = R["moss"]
    stw = R["straw"]
    yel = R["yellow"]
    crm = R["cream"]
    cha = R["cha"]
    org = R["orange"]
    dkw = R["darkwood"]

    # Rugged basalt rock cliff ledge on left & top-back supporting the hive (x=4..42, y=4..43)
    # Left rock pillar base
    c.poly([(4, 42), (18, 43), (17, 14), (6, 12)], kur[2])
    c.poly([(5, 41), (13, 41), (13, 15), (6, 13)], stn[2])
    c.vline(7, 14, 39, stn[3])
    # Overhanging 3/4 rocky shelf top plane (x=5..42, y=5..17)
    c.poly([(6, 8), (26, 4), (42, 8), (43, 15), (24, 17), (5, 14)], stn[3])
    c.poly([(8, 8), (25, 5), (39, 8), (38, 12), (24, 13), (8, 11)], stn[4])
    # Front lip & dark under-ledge overhang shadow
    c.hline(7, 40, 14, stn[5])
    c.hline(8, 41, 15, kur[1])
    c.hline(12, 40, 16, kur[0])

    # Emerald moss cushions crowning the 3/4 rock shelf top
    for mx, my, mr in [(12, 7, 3), (20, 6, 4), (30, 7, 3), (37, 9, 2), (8, 41, 3)]:
        c.leaf_cluster(mx, my, mr, fol if mx % 3 != 0 else mos)

    # Giant layered papery grey-ochre hornet hive (x=15..41, y=14..42)
    cx = 28
    tiers = [
        (15, 18, 8.5, stw[2], yel[3]),
        (18, 22, 11.2, stw[3], crm[4]),
        (22, 26, 12.5, cha[5], yel[4]),
        (26, 30, 12.0, stw[3], crm[4]),
        (30, 34, 10.5, yel[2], yel[4]),
        (34, 38, 8.2, stw[2], stw[4]),
        (38, 41, 5.2, cha[3], yel[3]),
    ]
    for y0, y1, rx, mid_col, lit_col in tiers:
        for y in range(y0, y1 + 1):
            wave = 0.5 * math.sin(y * 1.2)
            x_start = int(round(cx - rx + wave))
            x_end = int(round(cx + rx + wave))
            for x in range(x_start, x_end + 1):
                rel = (x - cx) / max(1.0, rx)
                if y == y1:
                    col = stw[0]  # crisp papery envelope overlap shadow
                elif rel < -0.4:
                    col = lit_col
                elif rel < 0.25:
                    col = mid_col
                elif rel < 0.65:
                    col = stw[1]
                else:
                    col = stw[0]
                c.px(x, y, col)

    # Dark entrance vestibule & glowing golden hexagonal brood comb visible at lower front
    c.ellipse(28.0, 36.5, 4.5, 3.2, dkw[0])
    for hx, hy in [(26, 36), (28, 35), (30, 36), (27, 37), (29, 37)]:
        c.px(hx, hy, org[4])
        c.px(hx, hy + 1, org[2])

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.0, 44.0, 19.5, 3.2, kur[0])

    # Hovering giant amber-striped hornets (drawn AFTER outline)
    for wx, wy in [(42, 21), (13, 27), (39, 36)]:
        c.px(wx, wy, dkw[0])
        c.px(wx + 1, wy, org[4])
        c.px(wx + 2, wy, dkw[0])
        c.px(wx + 1, wy - 1, whi_col := R["white"][5])
        _ = whi_col

    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-bug-amb (3x4 = 48x64, Class A)
# Ancient redwood trunk encrusted with glowing translucent golden amber resin nodules.
# ---------------------------------------------------------------------------
def make_bug_amb() -> Canvas:
    c = Canvas(3, 4)
    wod = R["wood"]
    brk = R["brick"]
    cha = R["cha"]
    dkw = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    org = R["orange"]
    rft = R["rooftile"]
    yel = R["yellow"]
    whi = R["white"]
    kur = R["kuro"]

    # Towering fluted redwood trunk with flared buttress roots (y=12..59)
    for y in range(14, 59):
        t = max(0.0, (y - 36) / 22.0)
        rx = 9.5 + 7.5 * (t ** 1.6)
        x0 = int(round(24 - rx))
        x1 = int(round(24 + rx))
        for x in range(x0, x1 + 1):
            rel = (x - 24) / max(1.0, rx)
            flute = 0.2 * math.sin((x - 16) * 1.1)
            v = rel + flute
            if v < -0.45:
                col = cha[5]
            elif v < -0.05:
                col = brk[2] if (x + y) % 7 != 0 else cha[4]
            elif v < 0.42:
                col = wod[2]
            else:
                col = dkw[1]
            c.px(x, y, col)

    # Deep scarred bark crevice where golden sap exudes
    c.poly([(20, 20), (26, 22), (28, 48), (19, 46)], dkw[0])

    # Lush layered 3/4 prehistoric redwood needle crown clusters at top (y=3..22)
    crown_lobes = [
        (14, 15, 7), (34, 16, 7), (24, 14, 9),
        (11, 11, 6), (36, 12, 6), (18, 8, 7), (30, 9, 7), (24, 6, 7),
    ]
    for lx, ly, lr in crown_lobes:
        c.ellipse(lx, ly + 2, lr, lr * 0.65, fol[1])
        c.ellipse(lx, ly, lr, lr * 0.62, fol[3])
        c.ellipse(lx - 1, ly - 1, lr * 0.72, lr * 0.45, fol[5])
        c.px(lx - 2, ly - 2, grn[5])

    # Moss & base fern tufts around roots
    for mx, my, mr in [(9, 55, 3), (15, 58, 3), (33, 58, 3), (39, 55, 3)]:
        c.leaf_cluster(mx, my, mr, fol)

    # Cascading golden resin streams + bulbous translucent amber nodules
    c.poly([(21, 21), (25, 22), (26, 51), (21, 50)], org[2])
    c.vline(22, 22, 49, org[4])
    c.vline(23, 23, 50, org[5])

    nodules = [
        (23, 27, 4.2, 3.6),  # hero central amber gem (with trapped insect!)
        (18, 36, 3.0, 2.6),
        (27, 39, 3.4, 3.0),
        (22, 47, 3.6, 2.8),
        (16, 23, 2.2, 2.0),
        (30, 29, 2.3, 2.1),
    ]
    for nx, ny, nrx, nry in nodules:
        c.ellipse(nx, ny, nrx, nry, org[1])
        c.ellipse(nx - 0.3, ny - 0.3, nrx * 0.85, nry * 0.85, org[3])
        c.ellipse(nx - 0.6, ny - 0.5, nrx * 0.62, nry * 0.62, org[4])
        c.ellipse(nx - 0.9, ny - 0.9, max(1.0, nrx * 0.38), max(1.0, nry * 0.38), rft[6])
        c.px(int(nx - nrx * 0.4), int(ny - nry * 0.4), whi[6])

    # Tiny dark fossilized insect silhouette suspended inside hero amber gem (23, 27)
    c.px(23, 27, dkw[0])
    c.px(24, 27, cha[1])
    c.px(23, 26, yel[5])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(25.0, 58.5, 19.5, 4.5, kur[0])
    # Sparkling amber glints AFTER outline
    c.px(21, 25, whi[6])
    c.px(26, 38, whi[6])
    c.px(21, 46, yel[5])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-bug-mol (2x2 = 32x32, Class B)
# Translucent amber-brown shed exoskeleton of a giant prehistoric arthropod on moss.
# ---------------------------------------------------------------------------
def make_bug_mol() -> Canvas:
    c = Canvas(2, 2)
    fol = R["foliage"]
    mos = R["moss"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Lush emerald mossy forest floor cushion underneath (x=3..28, y=14..28)
    c.ellipse(16.0, 21.5, 12.5, 6.5, fol[1])
    c.ellipse(15.5, 20.5, 11.2, 5.6, fol[3])
    c.leaf_cluster(7, 21, 3, mos)
    c.leaf_cluster(25, 22, 3, fol)
    c.leaf_cluster(13, 25, 2, mos)

    # Jointed chitinous legs splayed onto moss (back & front pairs)
    legs = [
        [(11, 16), (6, 13), (4, 17)],
        [(13, 19), (7, 19), (5, 23)],
        [(16, 21), (11, 24), (9, 27)],
        [(19, 14), (24, 10), (27, 13)],
        [(21, 17), (27, 17), (28, 21)],
        [(22, 20), (26, 24), (25, 27)],
    ]
    for p0, p1, p2 in legs:
        c.line(p0[0], p0[1], p1[0], p1[1], cha[4])
        c.line(p1[0], p1[1], p2[0], p2[1], cha[6])

    # Curved 3/4 segmented arthropod dorsal carapace arching diagonally (head top-left -> tail bottom-right)
    segs = [
        (10, 12, 3.8, 2.8),  # cephalothorax / head shield
        (13, 14, 4.2, 3.0),
        (16, 16, 4.4, 3.1),
        (19, 18, 4.0, 2.8),
        (22, 20, 3.4, 2.4),
        (24, 22, 2.5, 1.9),
    ]
    for sx, sy, srx, sry in segs:
        c.ellipse(sx, sy + 1, srx, sry, cha[2])
        c.ellipse(sx, sy, srx, sry * 0.85, cha[5])
        c.ellipse(sx - 0.6, sy - 0.6, srx * 0.7, sry * 0.55, yel[4])
        c.px(int(sx - 1), int(sy - 1), crm[5])

    # Split dorsal molting ecdysis fissure along top ridge (revealing hollow dark husk inside!)
    c.line(11, 12, 20, 18, dkw[0])
    c.line(11, 11, 20, 17, crm[6])
    c.line(10, 13, 19, 19, yel[5])

    # Translucent papery shed wing-sheath wisps & compound eye shells + antennae
    c.poly([(14, 12), (23, 7), (25, 9), (16, 14)], crm[4])
    c.line(15, 12, 23, 8, crm[6])
    c.px(8, 11, org[4])
    c.px(10, 10, org[4])
    c.line(8, 11, 4, 8, cha[5])
    c.line(10, 9, 8, 5, cha[5])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(16.5, 25.0, 12.5, 4.5, kur[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-bug-bur (3x2 = 48x32, Class B)
# Funnel-shaped dark earthen burrow rimmed with excavated red clay pellets.
# ---------------------------------------------------------------------------
def make_bug_bur() -> Canvas:
    c = Canvas(3, 2)
    sol = R["soil"]
    cha = R["cha"]
    brk = R["brick"]
    rft = R["rooftile"]
    dkw = R["darkwood"]
    kur = R["kuro"]
    fol = R["foliage"]
    mos = R["moss"]

    # Raised 3/4 excavated earthen crater mound (x=4..43, y=6..28)
    c.ellipse(24.0, 19.0, 19.5, 9.5, sol[1])
    c.ellipse(23.5, 17.5, 17.8, 8.2, cha[3])
    c.ellipse(23.0, 16.0, 15.8, 7.0, cha[4])
    # Top-left sunlit crater rim crest
    c.ellipse(22.0, 14.5, 14.2, 5.8, cha[5])
    c.ellipse(24.5, 17.5, 13.5, 5.8, cha[2])

    # Stepped funnel walls descending into pitch-dark beetle burrow mouth
    c.ellipse(24.0, 16.8, 10.5, 4.8, sol[1])
    c.ellipse(24.0, 17.2, 8.4, 3.8, dkw[1])
    c.ellipse(24.0, 17.6, 6.5, 2.9, dkw[0])
    c.ellipse(24.0, 18.0, 4.8, 2.0, kur[0])
    # Sunlit lower-right inner lip of tunnel entrance catching top-left light
    c.hline(21, 28, 20, cha[5])
    c.hline(19, 29, 21, cha[4])

    # Clawed drag-furrows radiating out the front lip
    for gx in (20, 23, 26, 29):
        c.line(gx, 20, gx + (gx - 24) // 2, 26, sol[1])
        c.px(gx + 1, 23, cha[5])

    # Heaps of round excavated terracotta-red clay pellets piled around the rim
    pellets = [
        (9, 17), (11, 19), (8, 20), (13, 22), (10, 23),
        (36, 16), (39, 18), (37, 20), (40, 21), (35, 22),
        (16, 25), (32, 25), (14, 12), (34, 12),
    ]
    for px, py in pellets:
        c.rect(px, py, px + 1, py + 1, brk[3])
        c.px(px, py, rft[5])
        c.px(px + 1, py + 1, brk[1])

    # Crushed fern shoots at outer edges
    c.leaf_cluster(7, 15, 2, fol)
    c.leaf_cluster(41, 15, 2, mos)
    c.leaf_cluster(12, 25, 2, mos)

    c.outline_mask(dkw[0])
    c.shadow_ellipse(24.5, 25.0, 19.5, 5.5, kur[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-bug-trp (3x2 = 48x32, Class B, decal=True)
# Conical sunken ochre sand funnel pit surrounded by scattered dry leaves.
# ---------------------------------------------------------------------------
def make_bug_trp() -> Canvas:
    c = Canvas(3, 2)
    yel = R["yellow"]
    stw = R["straw"]
    cha = R["cha"]
    crm = R["cream"]
    org = R["orange"]
    rft = R["rooftile"]
    dkw = R["darkwood"]
    sol = R["soil"]

    # Flat ground-hugging irregular outer sand apron (decal: true, no boxy vertical cliff)
    cx, cy = 24.0, 16.0
    for y in range(3, 29):
        for x in range(3, 45):
            dx = (x - cx) / 19.5
            dy = (y - cy) / 11.2
            ang = math.atan2(dy, dx)
            wobble = 0.08 * math.sin(ang * 5.0) + 0.05 * math.cos(ang * 3.0)
            r = math.sqrt(dx * dx + dy * dy) + wobble
            if r <= 1.0:
                if r > 0.84:
                    # Flat feathered outer sand rim
                    col = stw[3] if (x + y) % 3 != 0 else yel[3]
                elif r > 0.18:
                    # Conical sunken funnel slope: top-left interior wall is in shadow,
                    # bottom-right interior wall faces the top-left sun!
                    lit = dx * 0.65 + dy * 0.75
                    step_band = int(r * 10) % 2
                    if lit < -0.32:
                        col = yel[1] if step_band == 0 else stw[1]
                    elif lit < 0.05:
                        col = yel[2] if step_band == 0 else stw[2]
                    elif lit < 0.35:
                        col = yel[3] if step_band == 0 else yel[4]
                    else:
                        col = yel[4] if step_band == 0 else crm[5]
                else:
                    # Deep central ambush apex pit
                    col = dkw[0] if r < 0.11 else sol[0]
                c.px(x, y, col)

    # Fine concentric sand-slide grain ripples inside funnel
    for rx, ry in [(13.5, 7.5), (9.5, 5.2), (5.5, 3.0)]:
        for i in range(48):
            a = 2.0 * math.pi * i / 48
            if i % 3 == 0:
                px = int(round(cx + rx * math.cos(a)))
                py = int(round(cy + ry * math.sin(a)))
                c.px(px, py, yel[4] if math.cos(a) + math.sin(a) > 0 else stw[1])

    # Hidden giant antlion amber mandibles peeking from central sand pit
    c.line(23, 16, 21, 14, cha[6])
    c.line(25, 16, 27, 14, org[4])
    c.px(21, 14, crm[5])
    c.px(27, 14, crm[5])

    # Scattered dry golden/terracotta prehistoric leaves around outer sand rim
    leaves = [
        (7, 11, org[4], org[2]),
        (11, 7, yel[4], cha[4]),
        (37, 8, rft[5], rft[3]),
        (41, 15, org[4], cha[3]),
        (36, 24, yel[5], org[3]),
        (10, 23, rft[4], cha[2]),
        (20, 27, org[4], cha[3]),
    ]
    for lx, ly, c_hi, c_lo in leaves:
        c.px(lx, ly, c_hi)
        c.px(lx + 1, ly, c_hi)
        c.px(lx, ly + 1, c_lo)
        c.px(lx - 1, ly + 1, sol[1])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-bug-lgt (2x3 = 32x48, Class A)
# Hollow mossy stump shimmering with tiny pale-teal bioluminescent glowworm threads.
# ---------------------------------------------------------------------------
def make_bug_lgt() -> Canvas:
    c = Canvas(2, 3)
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    whi = R["white"]
    kur = R["kuro"]
    ink = R["ink"]

    # Gnarled ancient tree stump body with buttress roots (x=3..28, y=10..43)
    for y in range(13, 44):
        t = max(0.0, (y - 26) / 17.0)
        rx = 9.0 + 4.5 * (t ** 1.4)
        x0 = int(round(16 - rx))
        x1 = int(round(16 + rx))
        for x in range(x0, x1 + 1):
            rel = (x - 16) / max(1.0, rx)
            groove = ((x * 3 + y // 3) % 5 == 0)
            if groove:
                col = dkw[1]
            elif rel < -0.35:
                col = ced[3]
            elif rel < 0.25:
                col = wod[2]
            else:
                col = dkw[2]
            c.px(x, y, col)

    # Clear 3/4 oval cut/rotted top plane of stump (y=9..16)
    c.ellipse(16.0, 12.5, 9.2, 3.8, ced[4])
    c.ellipse(16.0, 12.8, 7.0, 2.6, dkw[0])

    # Lush emerald cushion moss blanket draping across the 3/4 stump crown & root toes
    for mx, my, mr in [(9, 11, 3), (14, 9, 3), (20, 10, 3), (23, 13, 3), (6, 41, 3), (26, 41, 3)]:
        c.leaf_cluster(mx, my, mr, fol if mx % 2 == 1 else mos)

    # Wide cavernous hollow arched opening on front elevation (x=10..22, y=18..42)
    c.poly([(11, 42), (21, 42), (22, 24), (19, 19), (13, 19), (10, 24)], dkw[0])
    c.poly([(12, 42), (20, 42), (20, 25), (18, 20), (14, 20), (12, 25)], ink[0])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(16.5, 43.5, 13.5, 3.2, kur[0])

    # Shimmering bioluminescent cyan-teal glowworm silk threads (drawn AFTER outline!)
    threads = [
        (13, 20, 31),
        (15, 19, 35),
        (17, 20, 29),
        (19, 21, 34),
        (11, 15, 22),
        (22, 16, 23),
    ]
    for tx, ty0, ty1 in threads:
        for y in range(ty0, ty1 + 1):
            if (y - ty0) % 3 == 0:
                c.px(tx, y, tel[5])
            else:
                c.px(tx, y, tel[3])
        # Bright glowing terminal lure droplet
        c.px(tx, ty1, whi[6])
        c.px(tx, ty1 - 1, gls[6])

    # Soft bioluminescent bounce light on inner moss rim & cavern floor
    for gx, gy in [(14, 41), (16, 40), (18, 41), (12, 19), (20, 19), (16, 14)]:
        c.px(gx, gy, tel[4])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-bug-rot (3x2 = 48x32, Class B)
# Fallen timber riddled with oversized smooth beetle tunnels and pale sawdust.
# ---------------------------------------------------------------------------
def make_bug_rot() -> Canvas:
    c = Canvas(3, 2)
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    crm = R["cream"]
    yel = R["yellow"]
    stw = R["straw"]
    fol = R["foliage"]
    mos = R["moss"]
    kur = R["kuro"]

    # Horizontal 3/4 cylindrical fallen timber trunk (x=7..43, y=7..24)
    # 3/4 Top bark plane (y=7..14) + front elevation (y=15..24)
    for x in range(8, 43):
        sag = int(round(1.2 * math.sin((x - 8) * 0.1)))
        y_top = 7 + sag
        y_bot = 23 + sag
        for y in range(y_top, y_bot + 1):
            rel = (y - y_top) / max(1.0, y_bot - y_top)
            grain = ((x + y * 2) % 7 == 0)
            if rel < 0.25:
                col = ced[4] if not grain else ced[5]
            elif rel < 0.52:
                col = wod[4] if not grain else wod[3]
            elif rel < 0.80:
                col = wod[2] if not grain else dkw[2]
            else:
                col = dkw[1]
            c.px(x, y, col)

    # Left angled 3/4 cross-section heartwood face with concentric rings & beetle bore notch
    c.ellipse(8.0, 15.5, 3.6, 8.0, ced[5])
    c.ellipse(8.0, 15.5, 2.5, 5.8, crm[4])
    c.ellipse(8.0, 15.5, 1.3, 3.0, ced[3])
    c.rect(7, 14, 9, 16, dkw[0])

    # Snapped ragged wood splinters on right end
    c.poly([(41, 9), (45, 11), (43, 15), (45, 19), (41, 23)], wod[3])
    c.hline(41, 44, 11, crm[4])

    # Moss cushions along the 3/4 upper log spine
    for mx, my in [(15, 8), (27, 8), (36, 9)]:
        c.leaf_cluster(mx, my, 3, fol if mx != 27 else mos)

    # Oversized smooth oval beetle gallery tunnels bored into the front & top face
    tunnels = [
        (14, 16, 2.4, 2.2),
        (22, 14, 2.6, 2.0),
        (25, 19, 2.2, 1.9),
        (32, 16, 2.8, 2.3),
        (38, 18, 2.1, 1.8),
        (19, 10, 2.0, 1.3),
    ]
    for tx, ty, trx, try_ in tunnels:
        c.ellipse(tx, ty + 0.5, trx + 0.5, try_ + 0.4, ced[5])  # chewed pale sapwood rim
        c.ellipse(tx, ty, trx, try_, dkw[0])
        c.px(int(tx - 1), int(ty - 1), dkw[2])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(25.5, 25.0, 20.5, 4.5, kur[0])

    # Conical pale sawdust / frass mounds spilled onto the ground under the beetle holes (AFTER outline)
    frass_piles = [
        (14, 25, 4.2, 2.2),
        (24, 26, 5.0, 2.5),
        (33, 25, 4.5, 2.3),
        (39, 25, 3.0, 1.8),
    ]
    for fx, fy, frx, fry in frass_piles:
        c.ellipse(fx, fy, frx, fry, stw[3])
        c.ellipse(fx - 0.5, fy - 0.5, frx * 0.75, fry * 0.75, yel[4])
        c.ellipse(fx - 0.8, fy - 0.8, frx * 0.45, fry * 0.45, crm[5])
        # Trickle of pale sawdust grains from tunnel lip
        c.px(fx, fy - 3, yel[4])
        c.px(fx - 2, fy + 1, crm[4])
        c.px(fx + 3, fy + 1, stw[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-bug-ant", 3, 4, "Class A", make_bug_ant),
    ("ph-w02-bug-coc", 2, 3, "Class A", make_bug_coc),
    ("ph-w02-bug-web", 3, 3, "Class A", make_bug_web),
    ("ph-w02-bug-hiv", 3, 3, "Class A", make_bug_hiv),
    ("ph-w02-bug-amb", 3, 4, "Class A", make_bug_amb),
    ("ph-w02-bug-mol", 2, 2, "Class B", make_bug_mol),
    ("ph-w02-bug-bur", 3, 2, "Class B", make_bug_bur),
    ("ph-w02-bug-trp", 3, 2, "Class B (decal)", make_bug_trp),
    ("ph-w02-bug-lgt", 2, 3, "Class A", make_bug_lgt),
    ("ph-w02-bug-rot", 3, 2, "Class B", make_bug_rot),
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
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 344, 368
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 22, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b09 Giant Insect Nests, Amber & Webs (4x QA | prehistoric.json)",
        fill=(228, 242, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(26, 34, 32, 255), outline=(56, 76, 70, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

        stage_area_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 48, 46, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(48, 60, 56, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 82, 76, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 82, 76, 255))

        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(list(box4), outline=(86, 110, 102, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        footer_top = y0 + 12 + stage_area_h + 10
        ix = x0 + cell_w - sw - 16
        iy = footer_top + max(0, (68 - sh) // 2)
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box1[0] > box4[2] or box1[3] < box4[1] or box1[1] > box4[3])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 44, 255), outline=(88, 114, 104, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        draw.text((x0 + 14, footer_top + 12), f"{idx + 1}. {short_id}", fill=(235, 246, 240, 255))
        draw.text((x0 + 14, footer_top + 30), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 180, 168, 255))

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
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
