#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF02 batch wf02_b02.

Slug: wf02_ancient_shrine_flora_highland / Batch: wf02_b02
Title: 폐허 왕국 성벽 잔해·부서진 석상·고대 병기 잔해 (10)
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
# 1. wf-w02-run-wal (4x3 = 64x48, formClass C)
# Crumbling mossy cut-stone ancient kingdom fortress wall section draped with green ivy.
# ---------------------------------------------------------------------------
def make_run_wal() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    pv = R["pavement"]
    fg = R["flagstone"]
    ms = R["moss"]
    fl = R["foliage"]

    # 3/4 Top parapet wallwalk behind crenellations (x=5..45, y=10..15)
    c.poly([(7, 10), (43, 10), (46, 15), (4, 15)], fg[4])
    c.hline(7, 43, 10, st[5])

    # Battlement merlons along front parapet (2 intact merlons + 1 crumbling right merlon)
    for mx0, mx1, my_top in ((5, 14, 5), (20, 29, 5), (35, 41, 8)):
        c.poly([(mx0 + 1, my_top), (mx1 - 1, my_top), (mx1, my_top + 3), (mx0, my_top + 3)], st[5])
        c.hline(mx0 + 1, mx1 - 1, my_top, st[6])
        c.rect(mx0, my_top + 4, mx1, 15, st[4])

    # Main cut-stone fortress wall elevation collapsing diagonally on right (x=4..54, y=15..42)
    for y in range(16, 43):
        t = (y - 16) / 26.0
        xr = int(round(43 + 11 * t)) + ((y // 3) % 2)
        c.hline(4, xr, y, st[4] if y < 30 else pv[3])
        c.px(4, y, st[5])
        c.px(5, y, st[5])

    # Ashlar cut-stone courses (6px courses) & staggered vertical mortar joints
    for cy_course in range(16, 43, 6):
        c.hline(4, min(55, 43 + (cy_course - 16) // 2), cy_course, pv[2])
        offset = 5 if (cy_course // 6) % 2 == 0 else 10
        for jx in range(4 + offset, 52, 10):
            for jy in range(cy_course + 1, min(43, cy_course + 6)):
                if c.get_alpha(jx, jy) == 255:
                    c.px(jx, jy, pv[2])

    # Recessed dark arrow-slit embrasure on left-center wall (x=17..19, y=22..31)
    c.rect(17, 23, 19, 31, pv[1])
    c.vline(18, 22, 31, R["kuro"][0])
    c.vline(20, 23, 31, st[5])

    # Tumbled fallen stone blocks scattered at crumbling right end (x=46..59, y=34..43)
    rubble_blocks = [
        (46, 35, 52, 41, st[4], st[5]),
        (53, 37, 59, 43, pv[3], st[5]),
        (42, 39, 48, 43, fg[3], st[4]),
    ]
    for rx0, ry0, rx1, ry1, body_c, top_c in rubble_blocks:
        c.rect(rx0, ry0, rx1, ry1, body_c)
        c.hline(rx0, rx1, ry0, top_c)

    # Cascading green ivy vines & lush moss blankets draping merlons, wall cracks & rubble
    ivy_columns = [
        (9, 6, 26), (11, 7, 21), (26, 6, 34), (28, 8, 29), (38, 10, 37), (41, 14, 33),
    ]
    for vx, vy0, vy1 in ivy_columns:
        for vy in range(vy0, vy1 + 1):
            dx = ((vy * 3 + vx) % 3) - 1
            c.px(vx + dx, vy, fl[3] if vy % 2 == 0 else fl[4])
            if vy % 3 == 0:
                c.px(vx + dx + 1, vy, ms[4])
    # Moss cushions along merlon tops & base plinth
    for mx, my, mw in ((6, 5, 5), (22, 5, 5), (7, 41, 8), (30, 41, 9), (47, 35, 4)):
        c.hline(mx, mx + mw, my, ms[4])
        c.hline(mx, mx + mw - 1, my + 1, ms[3])

    c.shadow_under(4, 59, 43, 44, pv[1])
    c.outline_silhouette(pv[0])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w02-run-gdn (3x3 = 48x48, formClass B)
# Overgrown dormant ancient cylindrical stone-and-bronze spider automaton relic half-buried in turf.
# ---------------------------------------------------------------------------
def make_run_gdn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ib = R["ibushi"]
    kr = R["kuro"]
    sr = R["straw"]
    ms = R["moss"]
    fl = R["foliage"]
    lw = R["lawn"]
    gl = R["glass"]

    # Overgrown mossy highland turf mound around buried lower hull (x=4..43, y=33..43)
    c.ellipse(23.5, 38.5, 19.5, 5.2, lw[2])
    c.ellipse(23.5, 38.0, 17.0, 4.2, ms[3])

    # Segmented jointed bronze-and-stone spider legs splaying onto turf (left 2 + right 2 broken)
    # Left front & rear jointed claw legs
    leg_l1 = [(14, 27), (8, 24), (5, 31), (4, 39)]
    leg_l2 = [(15, 31), (10, 29), (8, 36), (7, 42)]
    # Right broken/collapsed jointed legs
    leg_r1 = [(32, 28), (38, 25), (42, 32), (43, 39)]
    leg_r2 = [(31, 32), (36, 31), (38, 38)]
    for leg in (leg_l1, leg_l2, leg_r1, leg_r2):
        for i in range(len(leg) - 1):
            c.line(leg[i][0], leg[i][1], leg[i + 1][0], leg[i + 1][1], kr[3])
            c.line(leg[i][0], leg[i][1] - 1, leg[i + 1][0], leg[i + 1][1] - 1, sr[3])
        for jx, jy in leg[1:-1]:
            c.rect(jx - 1, jy - 1, jx + 1, jy + 1, ib[4])  # Segmented ball joints

    # Tilted bell-shaped ancient stone-and-bronze automaton chassis (cx~23.5, y=15..37)
    for y in range(16, 38):
        t = (y - 16) / 21.0
        tilt_x = int(round(1.5 * t))  # Subtle dormant tilt into turf
        half_w = 7.0 + 4.5 * t
        xl = int(round(23.0 + tilt_x - half_w))
        xr = int(round(23.0 + tilt_x + half_w))
        for x in range(xl, xr + 1):
            nx = (x - (23.0 + tilt_x)) / max(1.0, half_w)
            if y in (20, 21, 28, 29):
                col_b = sr[4] if nx < 0 else sr[2]  # Tarnished bronze armor bands
            else:
                col_b = ib[5] if nx < -0.35 else (ib[3] if nx < 0.3 else kr[2])
            c.px(x, y, col_b)

    # Domed rotating head turret & dormant cyclops eye housing (y=6..16)
    c.ellipse(22.5, 13.0, 7.2, 6.2, ib[3])
    c.ellipse(22.0, 12.2, 5.8, 4.8, ib[4])
    c.hline(16, 29, 16, sr[3])  # Neck gear ring
    c.rect(21, 6, 24, 7, sr[4])  # Top finial cap
    # Circular cyclops eye bezel on front-left of head dome (cx=21, cy=13)
    c.ellipse(21, 13, 3.0, 2.8, sr[3])
    c.ellipse(21, 13, 2.0, 1.8, kr[1])
    c.px(21, 13, gl[2])

    # Thick moss blanket & trailing vines covering top-right dome, shoulder & buried skirt
    moss_blobs = [
        (23, 8, 4, 2), (26, 11, 4, 3), (27, 17, 5, 3), (15, 34, 6, 3), (28, 35, 6, 3),
    ]
    for mcx, mcy, mrx, mry in moss_blobs:
        c.ellipse(mcx, mcy, mrx, mry, ms[3])
        c.ellipse(mcx - 0.5, mcy - 0.5, max(1.2, mrx - 1), max(1.0, mry - 0.8), ms[4])
    # Tiny highland yellow & blue wildflowers in turf
    c.px(11, 39, R["yellow"][4])
    c.px(35, 40, R["blue"][4])
    c.px(18, 41, fl[5])

    c.outline_silhouette(kr[0])

    # Post-outline tiny dormant lens reflection (powered-down relic)
    c.px(20, 12, gl[5])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w02-run-fnt (3x3 = 48x48, formClass B)
# Cracked mossy limestone ruin plaza fountain basin sprouting wildflowers and turquoise rainwater.
# ---------------------------------------------------------------------------
def make_run_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    pv = R["pavement"]
    cr = R["cream"]
    ms = R["moss"]
    fl = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]

    # Outer 3/4 circular carved limestone plaza fountain basin (cx=23.5, cy=30, rx=19, ry=10.5)
    c.ellipse(23.5, 32.5, 19.0, 10.5, pv[3])
    c.ellipse(23.5, 29.5, 19.0, 9.8, st[5])
    c.ellipse(23.5, 29.8, 16.0, 7.8, pv[2])

    # Basin interior: left side collects sparkling turquoise rainwater, right side is mossy wildflower turf
    for y in range(22, 38):
        for x in range(8, 40):
            dx = (x - 23.5) / 15.2
            dy = (y - 30.0) / 7.2
            if dx * dx + dy * dy <= 1.0:
                if x < 24 + (y - 30) // 2:
                    c.px(x, y, tl[3] if (x + y) % 4 != 0 else gl[4])
                else:
                    c.px(x, y, ms[2] if (x + y) % 2 == 0 else fl[3])
    # Water surface glints on left pool
    c.hline(12, 17, 29, gl[6])
    c.hline(14, 19, 32, tl[5])

    # Cracked gap broken out of front-right fountain wall + spilled rubble & moss (x=30..38, y=33..42)
    c.poly([(30, 33), (36, 33), (35, 40), (31, 40)], ms[3])
    c.rect(34, 40, 39, 43, st[4])
    c.hline(34, 39, 40, st[5])
    c.rect(29, 41, 33, 43, pv[3])

    # Weathered central fluted column & tilted chipped upper fountain bowl (cx=23.5, y=8..29)
    c.rect(21, 17, 26, 29, st[4])
    c.vline(21, 17, 29, st[5])
    c.vline(26, 17, 29, pv[2])
    # Chipped tilted upper bowl (cx=23.5, cy=15)
    c.ellipse(23.5, 16.0, 8.0, 3.5, pv[3])
    c.ellipse(23.5, 14.5, 8.0, 3.2, st[5])
    c.ellipse(23.0, 14.5, 5.8, 2.0, tl[2])  # Rainwater in upper saucer
    # Broken spire stump at top center
    c.poly([(22, 9), (25, 10), (25, 14), (22, 14)], st[5])
    c.px(22, 9, st[6])

    # Wildflowers & hanging moss tufts sprouting inside right basin & upper bowl lip
    for wx, wy, wcol in (
        (29, 28, R["yellow"][5]), (33, 30, R["blue"][5]), (31, 33, R["pink"][4]),
        (35, 29, R["white"][6]), (27, 32, R["yellow"][4]),
    ):
        c.px(wx, wy, wcol)
        c.px(wx, wy + 1, fl[4])
    for mx, my in ((17, 16), (18, 17), (18, 18), (9, 35), (10, 36), (11, 36)):
        c.px(mx, my, ms[4])

    c.shadow_under(6, 40, 43, 44, pv[1])
    c.outline_silhouette(pv[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w02-run-kng (2x4 = 32x64, formClass C)
# Weathered moss-streaked ancient knight statue leaning on a stone greatsword with chipped shoulder.
# ---------------------------------------------------------------------------
def make_run_kng() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ib = R["ibushi"]
    kr = R["kuro"]
    pv = R["pavement"]
    ms = R["moss"]

    # Tall stepped weathered stone pedestal (x=4..27, y=45..60)
    c.poly([(6, 45), (25, 45), (27, 49), (4, 49)], ib[5])
    c.hline(6, 25, 45, ib[6])
    c.rect(4, 50, 27, 60, ib[3])
    c.hline(4, 27, 50, ib[4])
    c.rect(7, 52, 24, 58, kr[3])
    c.frame(7, 52, 24, 58, ib[2])
    # Hairline fracture crack down pedestal front
    c.line(19, 50, 21, 59, kr[1])

    # Stone knight armored greaves & sabatons planted on plinth (y=32..46)
    c.rect(10, 32, 13, 46, ib[4])
    c.vline(10, 32, 46, ib[5])
    c.rect(18, 32, 21, 46, ib[3])
    c.vline(21, 32, 46, kr[2])

    # Draped stone surcoat, tassets & sculpted plate torso (x=9..22, y=15..33)
    c.poly([(10, 15), (21, 15), (22, 33), (9, 33)], ib[4])
    c.vline(10, 16, 32, ib[5])
    c.vline(21, 16, 32, kr[3])
    # Intact bold left stone pauldron (x=6..11, y=14..20) vs chipped fractured right shoulder (x=20..23, y=17..20)
    c.ellipse(8.5, 17.0, 3.0, 3.2, ib[5])
    c.px(7, 15, ib[6])
    # Chipped jagged right shoulder stump + fallen stone fragment on plinth corner
    c.poly([(20, 16), (23, 18), (22, 21), (20, 20)], kr[3])
    c.rect(23, 46, 26, 48, ib[4])

    # Visored ancient knight great-helm (cx=15.5, y=5..14)
    c.poly([(12, 6), (19, 6), (20, 14), (11, 14)], ib[4])
    c.hline(13, 18, 5, ib[6])
    c.vline(12, 6, 14, ib[5])
    # Dark T-shaped visor slit
    c.hline(13, 18, 9, kr[1])
    c.vline(15, 9, 13, kr[1])
    c.vline(16, 9, 13, kr[2])

    # Monumental stone greatsword planted point-down vertically at center + gauntlets resting on pommel
    c.rect(15, 19, 16, 46, ib[5])
    c.vline(16, 25, 46, pv[3])
    c.hline(11, 20, 24, ib[6])  # Stone crossguard
    c.hline(11, 20, 25, kr[3])
    # Clasped stone gauntlets resting atop pommel/crossguard (x=13..18, y=20..23)
    c.rect(13, 20, 18, 23, ib[5])
    c.hline(14, 17, 19, ib[6])

    # Moss streaks draping helm, intact left pauldron, sword base & pedestal corners
    moss_pts = [
        (13, 5), (14, 5), (7, 15), (8, 15), (8, 16),
        (14, 45), (17, 46), (5, 49), (6, 49), (7, 50), (24, 59), (25, 59),
    ]
    for mx, my in moss_pts:
        c.px(mx, my, ms[4])
        c.px(mx, my + 1, ms[2])

    c.shadow_under(4, 27, 61, 61, kr[1])
    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w02-run-brg (4x2 = 64x32, formClass B)
# Broken weathered stone viaduct bridge stub with mossy parapet stones and trailing roots.
# ---------------------------------------------------------------------------
def make_run_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    pv = R["pavement"]
    fg = R["flagstone"]
    ms = R["moss"]
    fl = R["foliage"]
    wd = R["wood"]

    # Rear low mossy cut-stone parapet wall along intact left span (x=3..40, y=5..9)
    c.rect(3, 6, 40, 9, st[4])
    c.hline(3, 40, 5, st[6])
    for jx in range(9, 40, 7):
        c.vline(jx, 6, 9, pv[2])

    # 3/4 Flagstone viaduct roadway deck ending in jagged collapsed fracture on right (x=3..46, y=9..17)
    c.poly([(3, 9), (41, 9), (46, 13), (43, 17), (3, 17)], fg[4])
    for sx in range(10, 42, 8):
        c.line(sx, 9, sx - 2, 17, fg[2])
    c.hline(3, 42, 13, fg[3])

    # Front stone parapet curb (broken mid-span, x=3..38, y=16..19)
    c.rect(3, 16, 38, 18, st[5])
    c.hline(3, 38, 19, pv[3])

    # Heavy left stone pier & broken semicircular viaduct arch underside (y=19..28)
    c.rect(3, 19, 17, 28, st[3])
    c.vline(3, 19, 28, st[4])
    for cy_line in (22, 25):
        c.hline(3, 17, cy_line, pv[2])
    # Broken stone arch spandrel cantilevering right from pier (x=18..43, y=18..25)
    for x in range(18, 44):
        t = (x - 18) / 25.0
        arch_bot = int(round(27 - 8.5 * math.sin(0.55 * math.pi * min(1.0, t * 1.15))))
        if arch_bot >= 18:
            c.vline(x, 18, arch_bot, pv[3] if x < 34 else pv[2])
            c.px(x, arch_bot, st[4])

    # Fallen broken stone viaduct blocks scattered on ground at right (x=48..60, y=21..28)
    c.poly([(48, 23), (54, 21), (56, 27), (47, 28)], st[4])
    c.line(48, 23, 54, 21, st[5])
    c.rect(55, 24, 60, 28, pv[3])
    c.hline(55, 60, 24, st[4])

    # Gnarled woody roots & green ivy trailing off the broken right fracture edge
    c.line(42, 18, 44, 26, wd[3])
    c.line(45, 15, 47, 23, wd[4])
    c.line(39, 19, 38, 25, fl[3])
    for mx, my, mw in ((6, 5, 6), (23, 5, 7), (14, 16, 5), (33, 16, 5), (49, 22, 4)):
        c.hline(mx, mx + mw, my, ms[4])
        c.hline(mx + 1, mx + mw - 1, my + 1, ms[3])

    c.shadow_under(3, 18, 29, 29, pv[1])
    c.shadow_under(47, 60, 29, 29, pv[1])
    c.outline_silhouette(pv[0])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w02-run-swd (2x3 = 32x48, formClass B)
# Ancient mossy granite pedestal rock with a gleaming silver-and-cyan legendary broadsword embedded upright.
# ---------------------------------------------------------------------------
def make_run_swd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    pv = R["pavement"]
    ms = R["moss"]
    fl = R["foliage"]
    sl = R["steel"]
    cw = R["coolwhite"]
    nv = R["navy"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]

    # Sculpted ancient mossy granite pedestal boulder (x=4..27, y=27..44)
    c.poly([(9, 27), (22, 27), (26, 33), (5, 33)], st[5])  # 3/4 Sloped altar top plane
    c.hline(9, 22, 27, st[6])
    c.poly([(5, 33), (26, 33), (28, 43), (3, 43)], st[3])  # Craggy front granite facets
    c.poly([(5, 33), (15, 34), (14, 43), (4, 43)], st[4])  # Left sunlit rock facet
    c.poly([(22, 33), (26, 33), (28, 43), (21, 43)], pv[2])
    # Deep socket cleft around embedded sword blade at (13..18, 30)
    c.hline(12, 19, 30, pv[1])

    # Velvety emerald moss blankets & wild sky-blue Silent-Princess blooms around pedestal rock
    for mx, my, mw in ((6, 32, 5), (20, 28, 4), (4, 41, 6), (21, 41, 6)):
        c.hline(mx, mx + mw, my, ms[4])
        c.hline(mx, mx + mw - 1, my + 1, ms[2])
    # Tiny glowing sky-blue & white sanctuary flowers at left and right base
    c.px(7, 39, R["blue"][5])
    c.px(8, 39, R["white"][6])
    c.px(7, 40, fl[4])
    c.px(23, 39, R["blue"][4])
    c.px(23, 40, fl[4])

    # Legendary broadsword embedded vertically upright into the stone cleft (cx=15.5, y=3..30)
    # Double-edged forged silver-steel blade (x=14..17, y=16..30)
    c.rect(14, 16, 17, 30, sl[5])
    c.vline(14, 16, 30, cw[5])
    c.vline(17, 16, 30, sl[3])

    # Sweeping winged royal-indigo & gold crossguard (x=10..21, y=13..16)
    c.poly([(10, 13), (13, 14), (18, 14), (21, 13), (20, 16), (11, 16)], nv[3])
    c.px(10, 13, yl[4])
    c.px(21, 13, yl[4])
    c.hline(12, 19, 14, nv[4])

    # Wrapped royal-blue hilt grip (x=15..16, y=6..13) & golden winged pommel (y=3..5)
    c.rect(15, 6, 16, 13, nv[4])
    for gy in (7, 9, 11):
        c.px(15, gy, R["blue"][5])
    c.rect(14, 4, 17, 5, yl[4])
    c.hline(15, 16, 3, yl[5])

    c.shadow_under(3, 28, 44, 45, pv[1])
    c.outline_silhouette(pv[0])

    # Post-outline legendary sword fuller cyan rune gleam & starlight blade glint!
    c.px(15, 15, gl[6])  # Crossguard sacred jewel
    c.px(16, 15, tl[4])
    for ry in range(17, 29, 2):
        c.px(15, ry, gl[6] if ry < 23 else tl[5])
    c.px(14, 19, R["white"][6])
    c.px(15, 4, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w02-run-bel (2x2 = 32x32, formClass B)
# Monumental cracked verdigris-patina ancient temple bronze bell tilted half-buried in grass.
# ---------------------------------------------------------------------------
def make_run_bel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    md = R["midori"]
    tl = R["teal"]
    sr = R["straw"]
    cd = R["cedar"]
    kr = R["kuro"]
    lw = R["lawn"]
    ms = R["moss"]
    sl_r = R["soil"]

    # Buried earth pocket & mossy highland turf around base (x=3..28, y=21..29)
    c.ellipse(16, 25.5, 12.0, 3.5, lw[2])
    c.ellipse(16, 25.0, 9.5, 2.5, sl_r[2])

    # Tilted monumental verdigris-bronze temple bell (axis tilted ~18 deg up-left to down-right)
    # Dragon-loop suspension crown at upper-left (x=9..15, y=3..8)
    c.ellipse_ring(12, 6, 2.5, 2.2, sr[3], 20)
    c.px(11, 4, sr[4])

    # Bell dome & flared sound-bow skirt (y=7..25)
    for y in range(7, 26):
        t = (y - 7) / 18.0
        cx_row = 13.5 + 3.5 * t
        half_w = 4.2 + 4.8 * (t ** 1.15)
        if t > 0.82:
            half_w += 1.2  # Flared bell rim lip
        xl = int(round(cx_row - half_w))
        xr = int(round(cx_row + half_w))
        for x in range(xl, xr + 1):
            nx = (x - cx_row) / max(1.0, half_w)
            # Horizontal tarnished bronze relief bands vs verdigris turquoise-green patina
            is_bronze_band = y in (11, 12, 18, 19, 24)
            if is_bronze_band:
                col_b = sr[4] if nx < -0.25 else (cd[3] if nx < 0.35 else sr[1])
            else:
                if nx < -0.35:
                    col_b = md[6]
                elif nx < 0.2:
                    col_b = md[4] if (x + y) % 4 != 0 else tl[3]
                else:
                    col_b = md[2]
            c.px(x, y, col_b)

    # Jagged fracture crack splitting up front bell wall (x=16..18, y=15..24)
    crack_pts = [(18, 24), (17, 22), (18, 20), (16, 18), (17, 16)]
    for i in range(len(crack_pts) - 1):
        c.line(crack_pts[i][0], crack_pts[i][1], crack_pts[i + 1][0], crack_pts[i + 1][1], kr[0])
        c.px(crack_pts[i][0] - 1, crack_pts[i][1], md[5])

    # Overlapping grass blades & moss tufts hugging the half-buried lower rim
    for gx, gy in ((6, 24), (8, 25), (11, 26), (15, 26), (20, 26), (23, 25), (25, 24)):
        c.vline(gx, gy - 1, gy + 1, lw[4] if gx % 2 == 0 else ms[4])
        c.px(gx + 1, gy, lw[2])

    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w02-run-wgn (3x2 = 48x32, formClass B)
# Rotted mossy wooden ruin wagon chassis with broken iron-rimmed wheel half-sunk in soil.
# ---------------------------------------------------------------------------
def make_run_wgn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fg = R["flagstone"]
    sl = R["steel"]
    rt = R["rooftile"]
    ms = R["moss"]
    fl = R["foliage"]
    sl_r = R["soil"]

    # Soil & mossy turf patch along ground line (x=5..43, y=23..28)
    c.ellipse(23, 25.5, 18.0, 3.0, sl_r[2])
    c.ellipse(16, 25.5, 11.0, 2.5, ms[2])

    # Tilted rotted 3/4 wooden wagon bed & broken side slats (x=5..36, y=8..22)
    # Slanted toward sunk front-right axle
    c.poly([(7, 9), (33, 11), (36, 17), (5, 15)], fg[3])  # Weathered gray-wood interior bed
    # Broken missing floorboard dark gaps inside bed
    c.line(14, 10, 13, 15, dw[0])
    c.line(23, 11, 22, 16, dw[0])
    c.line(28, 12, 27, 16, dw[0])

    # Front broken wagon sideboard & jagged snapped plank rail (y=14..21)
    c.poly([(5, 15), (22, 16), (24, 14), (36, 17), (35, 21), (5, 19)], wd[3])
    c.hline(5, 21, 15, cd[4])
    for px0 in (7, 13, 19, 28, 34):
        c.vline(px0, 14, 20, wd[2])

    # Snapped wooden draft-horse shafts dipping into dirt on right (x=35..44, y=18..25)
    c.line(34, 16, 43, 22, fg[3])
    c.line(35, 19, 44, 25, wd[4])

    # Broken spoked wooden wagon wheel with rusted iron tire half-sunk in soil (cx=20, cy=21, r=6)
    # Missing broken top-right arc segment for authentic ruin silhouette!
    for i in range(48):
        ang = 2.0 * math.pi * i / 48.0
        # Skip broken upper-right sector (-0.9 .. -0.15 rad) and buried bottom (> 25)
        if -0.95 < ang < -0.12:
            continue
        wx = int(round(20 + 6.0 * math.cos(ang)))
        wy = int(round(21 + 5.8 * math.sin(ang)))
        if wy <= 25:
            c.px(wx, wy, rt[3] if i % 5 == 0 else sl[2])
        wx_in = int(round(20 + 4.8 * math.cos(ang)))
        wy_in = int(round(21 + 4.6 * math.sin(ang)))
        if wy_in <= 25:
            c.px(wx_in, wy_in, wd[4])
    # Intact & snapped wheel spokes + iron hub
    for sx, sy in ((15, 21), (20, 16), (16, 18), (17, 24), (24, 23)):
        c.line(20, 21, sx, sy, cd[3])
    c.rect(19, 20, 21, 22, sl[3])

    # Moss cushions, ferns & wildflowers overgrowing left wagon corner & buried wheel rim
    for mx, my, mw in ((6, 9, 6), (8, 14, 5), (14, 25, 11), (30, 24, 5)):
        c.hline(mx, mx + mw, my, ms[4])
        c.hline(mx, mx + mw - 1, my + 1, ms[3])
    c.px(9, 8, R["yellow"][4])
    c.px(10, 9, fl[4])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w02-run-bnc (3x2 = 48x32, formClass B)
# Weathered carved limestone ruin garden bench wrapped in flowering green ivy.
# ---------------------------------------------------------------------------
def make_run_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    pv = R["pavement"]
    cr = R["cream"]
    ms = R["moss"]
    fl = R["foliage"]

    # Sculpted twin limestone lion-paw / fluted leg pedestals (x=7..12 and x=35..40, y=20..28)
    for lx0 in (7, 35):
        c.rect(lx0, 20, lx0 + 5, 26, st[4])
        c.vline(lx0, 20, 26, st[5])
        c.vline(lx0 + 5, 20, 26, pv[2])
        c.rect(lx0 - 1, 26, lx0 + 6, 28, st[3])
        c.hline(lx0 - 1, lx0 + 6, 26, st[5])

    # Carved low limestone backrest with chipped upper-right crest (x=6..41, y=6..14)
    c.rect(6, 7, 41, 14, st[4])
    c.hline(6, 30, 6, st[6])
    c.hline(36, 41, 6, st[5])
    # Chipped missing notch in backrest top-right (x=31..35, y=6..8)
    c.rect(31, 6, 35, 7, None)
    c.hline(31, 35, 8, pv[3])
    # Recessed carved decorative frieze panels along backrest
    c.frame(9, 9, 22, 12, pv[3])
    c.frame(25, 9, 38, 12, pv[3])

    # Broad 3/4 carved limestone seat slab (top plane y=14..18, bullnose front lip y=19..20)
    c.poly([(6, 14), (41, 14), (43, 18), (4, 18)], st[5])
    c.hline(6, 41, 14, cr[5])
    c.rect(4, 19, 43, 20, st[4])
    c.hline(4, 43, 20, pv[3])
    # Hairline age crack across right side of stone seat
    c.line(31, 14, 33, 20, pv[2])

    # Flowering emerald ivy vines wrapping up left leg, draping over left seat & backrest
    ivy_pts = [
        (7, 27), (8, 25), (9, 23), (8, 21), (9, 19), (10, 17), (12, 16), (14, 15),
        (11, 14), (10, 12), (9, 10), (11, 8), (13, 7), (15, 7),
        (37, 27), (38, 25), (39, 23),
    ]
    for ix, iy in ivy_pts:
        c.rect(ix, iy, ix + 1, iy + 1, fl[3])
        c.px(ix, iy, fl[4])
    for mx, my in ((16, 6), (17, 7), (36, 18), (37, 18)):
        c.px(mx, my, ms[4])

    # Dainty white & rosy-pink ivy blossoms
    c.px(10, 18, R["white"][6])
    c.px(12, 9, R["pink"][5])
    c.px(15, 16, R["pink"][4])
    c.px(38, 26, R["white"][6])

    c.shadow_under(5, 14, 29, 29, pv[1])
    c.shadow_under(33, 42, 29, 29, pv[1])
    c.outline_silhouette(pv[0])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w02-run-til (3x2 = 48x32, formClass B, decal=True)
# Flat weathered broken sandstone ruin paving slabs with grass tufts sprouting between cracks.
# ---------------------------------------------------------------------------
def make_run_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal: True (flat fractured ruin mosaic paving slabs)
    cr = R["cream"]
    fg = R["flagstone"]
    tl = R["teal"]
    rt = R["rooftile"]
    lw = R["lawn"]
    ms = R["moss"]

    # Irregular fractured sandstone & mosaic ruin paving slabs (low-contrast flat ground tones)
    slabs = [
        [(5, 6), (19, 5), (21, 14), (6, 16)],
        [(23, 5), (39, 6), (37, 15), (22, 13)],
        [(7, 18), (22, 16), (20, 26), (5, 25)],
        [(24, 16), (42, 17), (40, 27), (23, 26)],
    ]
    for idx, pts in enumerate(slabs):
        c.poly(pts, cr[3] if idx % 2 == 0 else fg[4])

    # Faded ancient royal mosaic border band (muted teal & terracotta tesserae inset flush in slabs)
    for tx in range(8, 38, 2):
        if c.get_alpha(tx, 9) == 255:
            c.rect(tx, 9, tx + 1, 10, tl[2] if (tx // 2) % 2 == 0 else rt[3])
        if c.get_alpha(tx + 1, 22) == 255:
            c.rect(tx + 1, 22, tx + 2, 23, rt[3] if (tx // 2) % 2 == 0 else tl[2])

    # Subtle weathered stone surface variation (2-3px low-contrast runs, zero 1px noise)
    for sx, sy in ((11, 12), (12, 12), (28, 11), (29, 11), (13, 19), (14, 19), (31, 19), (32, 19)):
        c.px_if_opaque(sx, sy, cr[4])

    # Lush meadow grass & moss tufts sprouting naturally out of the cracks between slabs
    grass_clusters = [
        (21, 14), (22, 15), (15, 16), (16, 17), (30, 15), (31, 16), (22, 24), (39, 15), (6, 16),
    ]
    for gx, gy in grass_clusters:
        c.rect(gx, gy, gx + 1, gy + 1, lw[3])
        c.px(gx, gy - 1, lw[4])
        c.px(gx + 1, gy, ms[3])

    # Soft flush flagstone[0] contour around fractured slab cluster
    c.outline_silhouette(fg[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w02-run-wal", 4, 3, "formClass C", make_run_wal),
    ("wf-w02-run-gdn", 3, 3, "formClass B", make_run_gdn),
    ("wf-w02-run-fnt", 3, 3, "formClass B", make_run_fnt),
    ("wf-w02-run-kng", 2, 4, "formClass C", make_run_kng),
    ("wf-w02-run-brg", 4, 2, "formClass B", make_run_brg),
    ("wf-w02-run-swd", 2, 3, "formClass B", make_run_swd),
    ("wf-w02-run-bel", 2, 2, "formClass B", make_run_bel),
    ("wf-w02-run-wgn", 3, 2, "formClass B", make_run_wgn),
    ("wf-w02-run-bnc", 3, 2, "formClass B", make_run_bnc),
    ("wf-w02-run-til", 3, 2, "formClass B | decal", make_run_til),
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
        "WF02 Ancient Kingdom Ruins - Batch wf02_b02 Ruin Wall, Relic, Sword & Bell (4x QA | fable-city.json)",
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

        short_id = item_id.replace("wf-w02-", "")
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

    verify_against_catalog("wf02_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
