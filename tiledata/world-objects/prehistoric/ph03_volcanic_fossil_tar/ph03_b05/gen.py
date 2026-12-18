#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b05.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b05
Title: 매머드·검치호·익룡·수장룡 유골·상아 군락 (10)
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

    def get_a(self, x: int, y: int) -> int:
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

    def disk(self, cx: float, cy: float, r: float, col: RGBA) -> None:
        x_min = max(0, int(math.floor(cx - r - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + r + 1)))
        y_min = max(0, int(math.floor(cy - r - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + r + 1)))
        rr = r * r
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rr:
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
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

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

    def shaded_tube(
        self,
        pts: list[tuple[float, float]],
        radii: list[float],
        col_out: RGBA,
        col_dark: RGBA,
        col_mid: RGBA,
        col_hi: RGBA,
        steps_per_seg: int = 24,
        ring_every: int = 0,
        col_ring: RGBA | None = None,
    ) -> None:
        """Render a smooth shaded 3D bone/tusk cylinder along piecewise points with top-left light."""
        samples: list[tuple[float, float, float]] = []
        n = len(pts)
        for i in range(n - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            r0, r1 = radii[i], radii[i + 1]
            for s in range(steps_per_seg):
                t = s / steps_per_seg
                samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
        samples.append((pts[-1][0], pts[-1][1], radii[-1]))

        # Pass 1: outer outline shell
        for x, y, r in samples:
            self.disk(x, y, r + 0.85, col_out)
        # Pass 2: shaded underside shifted bottom-right
        for x, y, r in samples:
            if r >= 0.5:
                self.disk(x + 0.3, y + 0.35, max(0.45, r), col_dark)
        # Pass 3: core bone body
        for idx, (x, y, r) in enumerate(samples):
            c_use = col_ring if (ring_every > 0 and col_ring is not None and (idx // 2) % ring_every == 0) else col_mid
            if r >= 0.45:
                self.disk(x - 0.15, y - 0.2, max(0.35, r - 0.3), c_use)
        # Pass 4: top-left specular ivory ridge
        for idx, (x, y, r) in enumerate(samples):
            if ring_every > 0 and (idx // 2) % ring_every == 0:
                continue
            if r >= 0.8:
                self.disk(x - 0.45, y - 0.55, max(0.35, r * 0.48), col_hi)
            else:
                self.px(int(round(x - 0.3)), int(round(y - 0.3)), col_hi)

    def rock_chunk(
        self,
        cx: int,
        cy: int,
        w_half: int,
        h_top: int,
        h_front: int,
        ramp: list[RGBA],
        out_col: RGBA,
    ) -> None:
        """Draw a faceted 3/4 rock block with distinct top plane, front lip, and shaded vertical face."""
        top_pts = [
            (cx - w_half + 2, cy - h_top),
            (cx + w_half - 3, cy - h_top),
            (cx + w_half, cy - 1),
            (cx + w_half - 2, cy + 1),
            (cx - w_half + 1, cy + 1),
            (cx - w_half, cy - 2),
        ]
        bot_pts = [
            (cx - w_half, cy - 1),
            (cx + w_half, cy - 1),
            (cx + w_half - 1, cy + h_front),
            (cx + 1, cy + h_front + 1),
            (cx - w_half + 1, cy + h_front),
        ]
        self.poly(bot_pts, ramp[1])
        self.poly(
            [
                (cx - w_half, cy - 1),
                (cx, cy),
                (cx - 1, cy + h_front + 1),
                (cx - w_half + 1, cy + h_front),
            ],
            ramp[2],
        )
        self.poly(top_pts, ramp[4])
        self.hline(cx - w_half + 2, cx + w_half - 3, cy + 1, ramp[5])
        self.hline(cx - w_half + 2, cx + w_half - 3, cy + 2, ramp[1])
        # Outline edges
        self.line(cx - w_half + 2, cy - h_top, cx + w_half - 3, cy - h_top, out_col)
        self.line(cx + w_half - 3, cy - h_top, cx + w_half, cy - 1, out_col)
        self.line(cx - w_half + 2, cy - h_top, cx - w_half, cy - 2, out_col)
        self.vline(cx - w_half, cy - 2, cy + h_front, out_col)
        self.vline(cx + w_half, cy - 1, cy + h_front, out_col)
        self.hline(cx - w_half + 1, cx + w_half - 1, cy + h_front + 1, out_col)

    def moss_tuft(self, cx: int, cy: int, moss_r: list[RGBA]) -> None:
        self.px(cx, cy, moss_r[2])
        self.px(cx - 1, cy, moss_r[3])
        self.px(cx + 1, cy, moss_r[1])
        self.px(cx, cy - 1, moss_r[4])
        self.px(cx - 1, cy - 1, moss_r[5])

    def outline_alpha(self, col: RGBA) -> None:
        """Add 1px dark material outline on outer perimeter of existing opaque pixels (inside bounds)."""
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 255:
                    if (
                        x == 0
                        or x == self.w - 1
                        or y == 0
                        or y == self.h - 1
                        or snap[y - 1, x] == 0
                        or snap[y + 1, x] == 0
                        or snap[y, x - 1] == 0
                        or snap[y, x + 1] == 0
                    ):
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-bon-mam (4x3 = 64x48, Class A)
# Towering bleached woolly mammoth skull with two grand sweeping spiral ivory tusks.
# ---------------------------------------------------------------------------
def make_bon_mam() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    sol = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Ground rubble & mossy prehistoric earth mounds at skull base
    c.rock_chunk(22, 37, 8, 3, 5, stn, stn[0])
    c.rock_chunk(41, 38, 8, 3, 5, stn, stn[0])
    c.ellipse(31.5, 40.5, 16.5, 4.5, sol[1])
    c.ellipse(31.0, 39.5, 14.0, 3.5, ear[2])

    # Towering 3/4 Mammoth Cranium (x=20..43, y=3..35)
    # High domed parietal crown (3/4 top plane y=3..12)
    skull_body = [
        (25, 3), (38, 3), (42, 7), (43, 14), (40, 21),
        (41, 32), (36, 35), (33, 29), (30, 29), (27, 35),
        (22, 32), (23, 21), (20, 14), (21, 7),
    ]
    c.poly(skull_body, crm[3])
    # Sunlit top dome plane (8px deep 3/4 crown)
    c.poly([(25, 4), (38, 4), (41, 8), (38, 12), (25, 12), (22, 8)], crm[5])
    c.poly([(25, 4), (34, 4), (36, 8), (33, 11), (24, 11), (22, 8)], crm[6])
    # Front brow lip & suture
    c.hline(24, 39, 12, whi[6])
    c.vline(31, 4, 11, crm[3])
    c.px(32, 6, crm[2])
    c.px(31, 9, crm[2])

    # Shaded right side of cranium & cheekbone arches
    c.poly([(36, 12), (42, 12), (40, 22), (39, 32), (36, 34), (35, 22)], crm[2])
    c.poly([(21, 12), (27, 12), (26, 32), (23, 32), (22, 20)], crm[5])

    # Temporal / eye cavities on left & right temples
    c.poly([(20, 13), (23, 14), (23, 19), (20, 18)], sol[0])
    c.poly([(40, 14), (43, 13), (43, 18), (40, 19)], sol[0])

    # Central Mammoth Nasal Cavity (large keyhole-heart opening on mid-forehead, y=14..20)
    c.ellipse(31.5, 17.0, 5.2, 3.2, sol[0])
    c.ellipse(31.5, 16.5, 4.2, 2.2, wd[0])
    c.hline(27, 36, 14, crm[1])
    c.hline(28, 35, 20, crm[5])
    c.vline(31, 15, 18, crm[2])  # nasal septum stub

    # Twin elongated tusk sockets (alveoli sheaths, y=21..34) & recessed palate molars
    c.rect(29, 23, 34, 31, sol[0])
    for my in (25, 27, 29):
        c.hline(30, 33, my, stw[3])
    # Left & right alveolar bone ridges
    c.vline(24, 21, 32, crm[6])
    c.vline(27, 22, 33, crm[2])
    c.vline(36, 22, 33, crm[4])
    c.vline(39, 21, 32, stw[1])
    # Dark socket openings at bottom of sheaths
    c.ellipse(24.5, 33.0, 2.6, 1.8, wd[0])
    c.ellipse(38.5, 33.0, 2.6, 1.8, wd[0])

    # Skull outline
    for i in range(len(skull_body)):
        p0 = skull_body[i]
        p1 = skull_body[(i + 1) % len(skull_body)]
        c.line(int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1]), wd[1])

    # Grand Sweeping Spiral Ivory Tusks (Left & Right)
    # Left tusk sweeps down-forward, flares wide left, then curls inward & UP in 3D spiral
    left_pts = [
        (24.5, 32.5),
        (21.0, 38.0),
        (14.5, 42.0),
        (7.5, 40.5),
        (4.5, 34.0),
        (5.5, 25.5),
        (10.0, 19.5),
        (15.5, 18.0),
    ]
    left_rad = [2.6, 2.5, 2.3, 2.0, 1.7, 1.4, 1.0, 0.5]
    c.shaded_tube(left_pts, left_rad, wd[1], stw[2], crm[4], crm[6], steps_per_seg=22, ring_every=7, col_ring=stw[3])

    right_pts = [
        (38.5, 32.5),
        (42.0, 38.0),
        (48.5, 42.0),
        (55.5, 40.5),
        (58.5, 34.0),
        (57.5, 25.5),
        (53.0, 19.5),
        (47.5, 18.0),
    ]
    right_rad = [2.6, 2.5, 2.3, 2.0, 1.7, 1.4, 1.0, 0.5]
    c.shaded_tube(right_pts, right_rad, wd[1], stw[1], crm[3], crm[5], steps_per_seg=22, ring_every=7, col_ring=stw[2])

    # Crisp ivory specular highlights along sunlit tusk crests (AFTER outlining)
    for hx, hy in [(15, 41), (13, 41), (8, 39), (5, 33), (6, 26), (10, 19), (15, 18)]:
        c.px(hx, hy, whi[6])
    for hx, hy in [(48, 41), (54, 40), (57, 33), (56, 26), (52, 19)]:
        c.px(hx, hy, crm[6])

    # Moss tufts on base rocks
    c.moss_tuft(18, 39, mos)
    c.moss_tuft(26, 42, mos)
    c.moss_tuft(38, 42, mos)
    c.moss_tuft(45, 39, mos)

    # Bottom-right contact shadow under skull & tusks
    c.shadow_under(32.5, 42.5, 22.0, 4.0, asp[0])
    c.shadow_under(13.0, 44.0, 8.5, 2.5, asp[0])
    c.shadow_under(50.0, 44.0, 8.5, 2.5, asp[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-bon-tsk (3x3 = 48x48, Class A)
# Matched pair of massive weathered ivory tusks arching skyward from mossy rocks.
# ---------------------------------------------------------------------------
def make_bon_tsk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    stn = R["stone"]
    kur = R["kuro"]
    sol = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]
    whi = R["white"]
    cha = R["cha"]

    # Base craggy mossy boulders & earth sockets (y=31..45)
    c.ellipse(24.0, 41.0, 19.0, 4.8, sol[1])
    c.rock_chunk(12, 37, 8, 4, 6, stn, kur[1])
    c.rock_chunk(35, 38, 8, 4, 6, stn, kur[1])
    c.rock_chunk(23, 40, 7, 3, 4, stn, kur[1])

    # Left planted tusk arching skyward and curving inward to crown
    l_pts = [
        (12.5, 36.5),
        (8.5, 29.5),
        (7.0, 21.0),
        (9.5, 13.0),
        (15.5, 7.5),
        (22.5, 5.5),
        (26.5, 7.0),
    ]
    l_rad = [3.1, 2.8, 2.4, 2.0, 1.5, 1.0, 0.5]
    c.shaded_tube(l_pts, l_rad, wd[1], stw[2], crm[4], crm[6], steps_per_seg=24, ring_every=6, col_ring=stw[3])

    # Right planted tusk arching skyward and crossing slightly behind/below apex
    r_pts = [
        (35.5, 37.0),
        (39.5, 30.0),
        (41.0, 21.5),
        (38.5, 13.5),
        (32.5, 8.0),
        (25.5, 6.5),
        (21.0, 8.5),
    ]
    r_rad = [3.1, 2.8, 2.4, 2.0, 1.5, 1.0, 0.5]
    c.shaded_tube(r_pts, r_rad, wd[1], stw[1], crm[3], crm[5], steps_per_seg=24, ring_every=6, col_ring=stw[2])

    # Overlapping foreground rocks & rawhide/vine bindings around buried tusk bases
    c.rock_chunk(15, 41, 6, 3, 3, stn, kur[1])
    c.rock_chunk(33, 41, 6, 3, 3, stn, kur[1])
    # Weathered soil collar around tusk roots
    c.hline(9, 15, 36, cha[3])
    c.hline(10, 15, 37, sol[1])
    c.hline(33, 38, 37, cha[2])
    c.hline(33, 38, 38, sol[1])

    # Lush emerald moss & prehistoric fern shoots hugging rocks
    for mx, my in [(8, 36), (13, 39), (18, 42), (24, 39), (30, 42), (35, 39), (40, 37)]:
        c.moss_tuft(mx, my, mos)
    c.line(18, 39, 16, 34, fol[3])
    c.px(16, 33, fol[5])
    c.line(29, 39, 31, 35, fol[3])
    c.px(31, 34, fol[5])

    # Bright sunlit ivory ridge sparkles (AFTER outlining)
    for hx, hy in [(7, 25), (7, 20), (9, 13), (14, 7), (21, 5), (37, 13), (32, 7)]:
        c.px(hx, hy, whi[6])

    c.shadow_under(24.5, 43.5, 20.5, 3.5, asp[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-bon-elk (3x2 = 48x32, Class B)
# Bleached prehistoric megaloceros skull crowned with wide palmate antlers.
# ---------------------------------------------------------------------------
def make_bon_elk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    sol = R["soil"]
    ear = R["earth"]
    mos = R["moss"]
    yel = R["yellow"]
    asp = R["asphalt"]
    whi = R["white"]

    # Ground pebble & dry grass bed (y=21..29)
    c.ellipse(24.0, 25.5, 16.0, 3.8, ear[1])
    c.ellipse(23.5, 24.5, 12.0, 2.8, ear[3])

    # Wide Palmate Megaloceros Antlers (Left x=2..20, Right x=28..45, y=3..21)
    # Left antler palmate shovel plate (3/4 top scoop + sharp tines)
    l_palm = [
        (20, 15), (15, 13), (11, 8), (6, 5), (3, 7),
        (2, 12), (4, 17), (9, 19), (15, 18),
    ]
    c.poly(l_palm, stw[3])
    c.poly([(19, 15), (14, 13), (11, 9), (6, 6), (4, 9), (5, 14), (11, 16)], crm[5])
    # Right antler palmate shovel plate
    r_palm = [
        (28, 15), (33, 13), (37, 8), (42, 5), (45, 7),
        (46, 12), (44, 17), (39, 19), (33, 18),
    ]
    c.poly(r_palm, stw[2])
    c.poly([(29, 15), (34, 13), (37, 9), (42, 6), (44, 9), (43, 14), (37, 16)], crm[4])

    # Outline palmate plates
    for poly_pts in (l_palm, r_palm):
        for i in range(len(poly_pts)):
            p0 = poly_pts[i]
            p1 = poly_pts[(i + 1) % len(poly_pts)]
            c.line(p0[0], p0[1], p1[0], p1[1], wd[1])

    # Sharp crown tines & brow tines radiating from both palmate shovels
    l_tines = [
        ((11, 8), (11, 3)),
        ((7, 6), (5, 2)),
        ((3, 8), (1, 5)),
        ((3, 13), (1, 13)),
        ((6, 17), (4, 21)),
        ((12, 18), (11, 22)),
        ((17, 16), (15, 11)),  # brow tine
    ]
    for (x0, y0), (x1, y1) in l_tines:
        c.line(x0, y0 + 1, x1, y1 + 1, wd[1])
        c.line(x0, y0, x1, y1, crm[6])

    r_tines = [
        ((37, 8), (37, 3)),
        ((41, 6), (43, 2)),
        ((45, 8), (46, 5)),
        ((45, 13), (46, 13)),
        ((42, 17), (44, 21)),
        ((36, 18), (37, 22)),
        ((31, 16), (33, 11)),  # brow tine
    ]
    for (x0, y0), (x1, y1) in r_tines:
        c.line(x0, y0 + 1, x1, y1 + 1, wd[1])
        c.line(x0, y0, x1, y1, crm[5])

    # Central 3/4 Megaloceros Skull (x=18..30, y=12..29)
    skull_pts = [
        (20, 12), (28, 12), (30, 16), (28, 22),
        (26, 28), (22, 28), (20, 22), (18, 16),
    ]
    c.poly(skull_pts, crm[3])
    # Slanted top frontal & nasal bridge plane
    c.poly([(21, 13), (27, 13), (27, 19), (25, 26), (23, 26), (21, 19)], crm[5])
    c.vline(23, 13, 25, crm[6])
    c.vline(24, 14, 23, stw[2])  # midline nasal suture
    # Eye orbits on sides
    c.rect(18, 17, 20, 19, sol[0])
    c.rect(28, 17, 30, 19, sol[0])
    # Nasal opening & premaxilla tip
    c.rect(23, 25, 25, 27, sol[0])
    c.hline(22, 26, 28, crm[4])
    for i in range(len(skull_pts)):
        p0 = skull_pts[i]
        p1 = skull_pts[(i + 1) % len(skull_pts)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])

    # Dry grass & moss tufts around skull base
    for gx in (13, 17, 31, 35):
        c.line(gx, 26, gx - 1, 23, yel[2])
        c.px(gx - 1, 22, yel[4])
    c.moss_tuft(19, 27, mos)
    c.moss_tuft(29, 27, mos)
    # Specular palmate ridge highlights
    c.hline(6, 10, 7, whi[6])
    c.hline(38, 41, 7, crm[6])

    c.shadow_under(24.5, 27.0, 18.0, 3.2, asp[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-bon-ptr (4x3 = 64x48, Class B, decal=True)
# Delicate fossilized pterosaur skeleton with long crested beak and splayed wing bones.
# ---------------------------------------------------------------------------
def make_bon_ptr() -> Canvas:
    c = Canvas(4, 3)  # 64x48 (FLAT FLOOR DECAL / BEDDING-PLANE FOSSIL)
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    stn = R["stone"]
    ear = R["earth"]
    sol = R["soil"]
    cha = R["cha"]
    whi = R["white"]

    # Flat irregular split-limestone / shale bedding slab hugging ground (1-2px low relief edge)
    slab_outer = [
        (10, 5), (26, 3), (44, 4), (58, 9), (61, 20), (59, 34),
        (51, 43), (34, 45), (15, 43), (4, 36), (2, 22), (5, 11),
    ]
    c.poly([(x, y + 1) for x, y in slab_outer], stn[1])
    c.poly(slab_outer, stn[2])
    slab_inner = [
        (12, 7), (26, 5), (43, 6), (56, 11), (58, 21), (56, 33),
        (49, 41), (34, 42), (16, 41), (7, 34), (5, 22), (8, 12),
    ]
    c.poly(slab_inner, ear[1])
    c.poly(
        [
            (15, 9), (28, 7), (42, 8), (53, 13), (54, 24),
            (47, 38), (32, 39), (17, 38), (9, 31), (8, 19),
        ],
        ear[2],
    )
    # Fine sedimentary bedding cracks on matrix
    c.line(11, 14, 21, 18, stn[1])
    c.line(44, 34, 54, 30, stn[1])
    c.line(18, 36, 26, 41, cha[2])

    def bone_seg(x0: int, y0: int, x1: int, y1: int, thick: bool = False) -> None:
        c.line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, sol[0])
        c.line(x0, y0, x1, y1, crm[4])
        if thick:
            c.line(x0, y0 - 1, x1, y1 - 1, crm[6])
        else:
            c.px((x0 + x1) // 2, (y0 + y1) // 2, crm[6])

    # 1) Long Crested Pteranodon Skull (pointing top-left/right: beak x=18..33, crest x=33..46, y=6..15)
    skull_poly = [(17, 11), (29, 9), (35, 7), (46, 6), (43, 10), (35, 13), (28, 13)]
    c.poly([(x + 1, y + 1) for x, y in skull_poly], sol[0])
    c.poly(skull_poly, crm[4])
    c.line(17, 11, 45, 6, crm[6])       # dorsal beak-to-crest ridge
    c.line(18, 13, 31, 14, stw[3])       # slender lower mandible
    c.rect(31, 9, 33, 11, sol[0])        # orbital fenestra
    c.rect(26, 10, 29, 11, sol[0])       # nasoantorbital fenestra

    # 2) Articulated Cervical Neck & Compact Ribcage + Pelvis (x=27..35, y=14..35)
    for ny in range(14, 21, 2):
        c.rect(31, ny, 33, ny + 1, crm[5])
        c.px(34, ny + 1, sol[0])
    # Keeled sternum & delicate ribs (y=21..30)
    c.vline(31, 21, 33, sol[0])
    c.vline(30, 21, 33, crm[5])
    for ry, rw in [(22, 4), (24, 5), (26, 5), (28, 4), (30, 3)]:
        c.hline(30 - rw, 30 + rw, ry + 1, sol[0])
        c.hline(30 - rw, 30 + rw, ry, crm[4])
        c.px(30 - rw + 1, ry, crm[6])
    # Pelvis & splayed hind limbs with delicate webbed toes (y=32..41)
    c.rect(28, 32, 32, 34, crm[4])
    bone_seg(28, 34, 23, 38)
    bone_seg(23, 38, 21, 41)
    c.line(21, 41, 19, 41, stw[4])
    c.line(21, 41, 21, 42, stw[4])
    bone_seg(32, 34, 37, 38)
    bone_seg(37, 38, 39, 41)
    c.line(39, 41, 41, 41, stw[4])
    c.line(39, 41, 39, 42, stw[4])

    # 3) Dramatic Splayed Left Wing Skeleton (humerus -> radius/ulna -> wrist claws -> 4 elongated phalanges)
    bone_seg(28, 22, 22, 19, thick=True)   # humerus
    bone_seg(22, 19, 15, 16, thick=True)   # radius/ulna
    # Small 3 clawed fingers at wing wrist (x=15, y=16)
    c.line(15, 16, 13, 13, stw[4])
    c.line(15, 16, 15, 12, stw[4])
    c.line(15, 16, 17, 13, stw[4])
    # Giant 4th wing-finger sweeping out and back (4 articulated phalanges!)
    bone_seg(15, 16, 8, 21, thick=True)
    bone_seg(8, 21, 6, 28, thick=True)
    bone_seg(6, 28, 9, 35)
    bone_seg(9, 35, 14, 39)
    # Faint fossilized wing-membrane actinofibril striations in shale
    for mx0, my0, mx1, my1 in [(22, 21, 10, 25), (24, 24, 9, 30), (25, 27, 12, 35)]:
        c.line(mx0, my0, mx1, my1, cha[3])

    # 4) Dramatic Splayed Right Wing Skeleton
    bone_seg(33, 22, 39, 19, thick=True)
    bone_seg(39, 19, 46, 16, thick=True)
    c.line(46, 16, 44, 13, stw[4])
    c.line(46, 16, 46, 12, stw[4])
    c.line(46, 16, 48, 13, stw[4])
    bone_seg(46, 16, 53, 21, thick=True)
    bone_seg(53, 21, 55, 28, thick=True)
    bone_seg(55, 28, 52, 35)
    bone_seg(52, 35, 47, 39)
    for mx0, my0, mx1, my1 in [(38, 21, 51, 25), (37, 24, 52, 30), (36, 27, 49, 35)]:
        c.line(mx0, my0, mx1, my1, cha[3])

    # Crisp slab perimeter outline & bone glints
    for i in range(len(slab_outer)):
        p0 = slab_outer[i]
        p1 = slab_outer[(i + 1) % len(slab_outer)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])
    c.px(24, 10, whi[6])
    c.px(15, 16, whi[6])
    c.px(46, 16, whi[6])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-bon-pls (4x3 = 64x48, Class B)
# Sinuous fossilized plesiosaur neck, flippers, and ribcage stranded on stone.
# ---------------------------------------------------------------------------
def make_bon_pls() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    stn = R["stone"]
    kur = R["kuro"]
    tel = R["teal"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Coastal wet dark-slate & shingle rock platform (x=4..60, y=16..45)
    rock_base = [
        (8, 22), (20, 17), (38, 16), (55, 20), (60, 28),
        (58, 39), (45, 44), (24, 44), (9, 39), (4, 30),
    ]
    c.poly([(x, y + 2) for x, y in rock_base], kur[1])
    c.poly(rock_base, stn[1])
    c.poly([(11, 22), (24, 18), (44, 18), (55, 24), (51, 36), (25, 38), (9, 32)], stn[2])
    # Damp coastal kelp/algae patches
    c.moss_tuft(15, 35, mos)
    c.moss_tuft(36, 41, mos)
    c.px(16, 36, tel[2])
    c.px(37, 41, tel[2])

    # Rear-side paddle flippers peeking behind torso (y=13..19)
    for fx0 in (31, 46):
        c.poly([(fx0, 19), (fx0 - 3, 13), (fx0 + 1, 12), (fx0 + 4, 18)], stw[2])
        c.line(fx0, 18, fx0 - 2, 13, crm[4])

    # 3/4 Barrel-Shaped Plesiosaur Torso Ribcage (x=27..52, y=18..35)
    # Dark interior hollow & ventral gastralia basket
    c.ellipse(39.5, 27.5, 12.0, 6.5, kur[0])
    for gx in range(30, 50, 3):
        c.hline(gx, gx + 1, 31, stw[2])
        c.hline(gx, gx + 1, 33, stw[1])
    # 8 pairs of arched 3D dorsal ribs
    for idx, rx in enumerate(range(29, 51, 3)):
        rh = 6 if 1 <= idx <= 5 else 4
        # Shaded back curve
        c.line(rx, 20, rx + 2, 20 - 2, stw[2])
        # Prominent foreground 3/4 rib arch curving down-left
        pts_rib = [(rx, 20), (rx - 2, 24), (rx - 1, 30), (rx + 1, 33)]
        for s in range(len(pts_rib) - 1):
            x0, y0 = pts_rib[s]
            x1, y1 = pts_rib[s + 1]
            c.line(x0 + 1, y0, x1 + 1, y1, wd[1])
            c.line(x0, y0, x1, y1, crm[5] if s < 2 else stw[3])
        if rh == 6:
            c.px(rx - 1, 22, crm[6])

    # Articulated Dorsal Spine Ridge + Tapering Tail (x=27..60)
    spine_pts = [(27.0, 22.0), (35.0, 20.0), (44.0, 20.5), (52.0, 23.5), (59.5, 29.0)]
    spine_rad = [1.8, 1.9, 1.8, 1.4, 0.5]
    c.shaded_tube(spine_pts, spine_rad, wd[1], stw[2], crm[4], crm[6], steps_per_seg=16, ring_every=3, col_ring=stw[3])

    # Fore-left & Hind-left Articulated Phalange Paddle Flippers splayed onto foreground stone
    for f_root_x, f_root_y, tip_x, tip_y in [(29, 32, 19, 43), (47, 32, 40, 44)]:
        pad_poly = [
            (f_root_x, f_root_y),
            (f_root_x + 4, f_root_y + 2),
            (tip_x + 5, tip_y),
            (tip_x, tip_y + 1),
            (tip_x + 1, tip_y - 4),
        ]
        c.poly(pad_poly, wd[1])
        # 4 rows of round pebble-like flipper phalanges
        for d in range(4):
            for step in range(1, 6):
                t = step / 5.5
                px_x = int(round((f_root_x + d * 0.9) * (1 - t) + (tip_x + d * 1.1) * t))
                px_y = int(round((f_root_y + d * 0.4) * (1 - t) + (tip_y - 1 + d * 0.3) * t))
                c.px(px_x, px_y, crm[5] if d < 2 else stw[3])

    # Signature Long Sinuous S-Curved Plesiosaur Neck (18 cervical vertebrae, x=27..8, y=23..9)
    neck_pts = [
        (27.5, 22.5),
        (22.0, 25.0),
        (16.0, 25.5),
        (11.0, 21.5),
        (9.0, 15.0),
        (11.5, 9.5),
    ]
    neck_rad = [1.8, 1.7, 1.6, 1.5, 1.3, 1.2]
    c.shaded_tube(neck_pts, neck_rad, wd[1], stw[2], crm[4], crm[6], steps_per_seg=18, ring_every=3, col_ring=stw[2])

    # Small Fanged Marine-Reptile Skull at end of neck (x=11..21, y=5..12)
    head_pts = [(11, 8), (15, 5), (21, 7), (21, 9), (15, 11), (11, 11)]
    c.poly(head_pts, crm[4])
    c.hline(13, 20, 6, crm[6])
    c.rect(14, 7, 15, 8, kur[0])  # eye socket
    # Interlocking needle fangs
    for tx in (16, 18, 20):
        c.px(tx, 9, whi[6])
        c.px(tx - 1, 10, crm[5])
    for i in range(len(head_pts)):
        p0 = head_pts[i]
        p1 = head_pts[(i + 1) % len(head_pts)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])

    c.shadow_under(33.0, 42.5, 25.0, 4.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-bon-shk (3x3 = 48x48, Class A)
# Enormous semicircular prehistoric shark jaw lined with rows of triangular serrated teeth.
# ---------------------------------------------------------------------------
def make_bon_shk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    stn = R["stone"]
    kur = R["kuro"]
    ear = R["earth"]
    asp = R["asphalt"]
    whi = R["white"]

    # Left & Right Coastal Stone Buttress Mounds propping the huge Megalodon jaw arch
    c.rock_chunk(10, 38, 7, 3, 5, stn, kur[1])
    c.rock_chunk(37, 38, 7, 3, 5, stn, kur[1])
    c.ellipse(23.5, 42.5, 18.0, 3.5, asp[0])
    c.ellipse(23.5, 41.5, 14.0, 2.5, ear[1])

    # Lower Mandible Cartilage Bar curving across floor (y=29..42)
    low_pts = [
        (7.5, 28.5),
        (11.0, 36.5),
        (17.5, 40.5),
        (23.5, 41.5),
        (29.5, 40.5),
        (36.0, 36.5),
        (39.5, 28.5),
    ]
    low_rad = [2.8, 2.6, 2.5, 2.6, 2.5, 2.6, 2.8]
    c.shaded_tube(low_pts, low_rad, wd[1], stw[1], crm[3], crm[5], steps_per_seg=18)

    # Massive Semicircular Upper Palatoquadrate Jaw Arch (x=4..43, y=4..31)
    # Central cleft notch at top apex (x=23..24, y=6..8) authentic to shark jaws!
    up_pts = [
        (7.0, 28.5),
        (6.0, 20.0),
        (9.5, 12.0),
        (16.5, 6.8),
        (23.5, 6.2),
        (30.5, 6.8),
        (37.5, 12.0),
        (41.0, 20.0),
        (40.0, 28.5),
    ]
    up_rad = [3.2, 3.3, 3.3, 3.1, 2.6, 3.1, 3.3, 3.3, 3.2]
    c.shaded_tube(up_pts, up_rad, wd[1], stw[2], crm[4], crm[6], steps_per_seg=20)

    # Central symphysis notch & jaw hinge cartilage nodules
    c.vline(23, 5, 8, stw[2])
    c.vline(24, 5, 8, wd[1])
    c.ellipse(7.0, 28.5, 3.2, 2.8, stw[3])
    c.ellipse_ring(7.0, 28.5, 3.2, 2.8, wd[1], steps=32)
    c.ellipse(40.0, 28.5, 3.2, 2.8, stw[2])
    c.ellipse_ring(40.0, 28.5, 3.2, 2.8, wd[1], steps=32)

    # Porous calcified cartilage texture speckles
    for px_x, px_y in [(12, 10), (18, 6), (29, 6), (35, 10), (8, 22), (39, 22), (18, 41), (29, 41)]:
        c.px(px_x, px_y, stw[2])

    # Double Rows of Razor-Sharp Triangular Serrated Megalodon Teeth (drawn crisp inside arch!)
    # Upper row: 11 broad triangular teeth pointing inward toward center (23.5, 25.0)
    cx_m, cy_m = 23.5, 25.0
    for deg in range(195, 346, 15):
        rad = math.radians(deg)
        # Gum root on inner rim of upper arch
        rx = cx_m + 14.8 * math.cos(rad)
        ry = cy_m + 15.6 * math.sin(rad)
        # Inward apex pointing toward maw center
        tx = cx_m + 10.6 * math.cos(rad)
        ty = cy_m + 11.2 * math.sin(rad)
        px_perp = -math.sin(rad) * 1.6
        py_perp = math.cos(rad) * 1.6
        tri = [
            (rx - px_perp, ry - py_perp),
            (rx + px_perp, ry + py_perp),
            (tx, ty),
        ]
        c.poly(tri, crm[5])
        c.line(int(round(rx - px_perp)), int(round(ry - py_perp)), int(round(tx)), int(round(ty)), wd[1])
        # Dark root bourlette band + gleaming white serrated enamel tip (AFTER outline)
        c.px(int(round(rx)), int(round(ry)), stw[1])
        c.px(int(round(tx)), int(round(ty)), whi[6])

    # Lower row: 9 sharp upright triangular teeth pointing upward from lower jaw
    for lx, ly in [(12, 34), (15, 37), (18, 38), (21, 39), (24, 39), (27, 39), (30, 38), (33, 37), (36, 34)]:
        c.poly([(lx - 1, ly), (lx + 1, ly), (lx, ly - 4)], crm[5])
        c.px(lx, ly, stw[1])
        c.px(lx, ly - 3, crm[6])
        c.px(lx, ly - 4, whi[6])

    # Sunlit top-left arch highlights
    for hx, hy in [(12, 8), (16, 5), (20, 4), (7, 17)]:
        c.px(hx, hy, whi[6])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-bon-slh (3x2 = 48x32, Class B)
# Heavy fossilized giant ground-sloth pelvis and long curved claw bones.
# ---------------------------------------------------------------------------
def make_bon_slh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    cha = R["cha"]
    stn = R["stone"]
    sol = R["soil"]
    fol = R["foliage"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Rocky ochre boulder & scrub thicket mound (x=4..44, y=10..29)
    c.rock_chunk(13, 21, 8, 4, 5, stn, stn[0])
    c.rock_chunk(35, 22, 8, 4, 5, stn, stn[0])
    c.ellipse(24.0, 25.0, 17.0, 4.0, cha[2])
    c.ellipse(23.5, 24.0, 13.5, 3.0, cha[3])

    # Scrub bush foliage behind pelvis
    for bx, by in [(10, 13), (15, 10), (33, 11), (39, 14)]:
        c.disk(bx, by, 3.2, fol[1])
        c.disk(bx - 0.5, by - 0.6, 2.2, fol[3])
        c.px(bx - 1, by - 1, fol[5])

    # Massive Basin-Like Megatherium (Giant Ground Sloth) Iliac Pelvis (x=14..34, y=5..23)
    pelvis_pts = [
        (16, 7), (21, 5), (24, 8), (27, 5), (32, 7),
        (35, 13), (33, 20), (28, 22), (24, 19), (20, 22),
        (15, 20), (13, 13),
    ]
    c.poly(pelvis_pts, crm[3])
    # Broad flared 3/4 iliac blade top planes (left & right wings)
    c.poly([(16, 8), (21, 6), (22, 13), (15, 14)], crm[6])
    c.poly([(27, 6), (32, 8), (33, 14), (26, 13)], crm[5])
    # Fused sacral spine down center of pelvis
    for sy in range(7, 19, 3):
        c.rect(23, sy, 25, sy + 1, crm[5])
        c.px(24, sy + 2, stw[2])
    # Deep hip sockets (acetabula) & obturator foramina
    c.ellipse(18.0, 17.5, 2.3, 1.8, sol[0])
    c.ellipse(30.0, 17.5, 2.3, 1.8, sol[0])
    for i in range(len(pelvis_pts)):
        p0 = pelvis_pts[i]
        p1 = pelvis_pts[(i + 1) % len(pelvis_pts)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])

    # Heavy Femur Bone jutting out on right (x=29..41, y=18..26)
    c.shaded_tube([(30.0, 19.0), (36.0, 22.0), (40.5, 24.5)], [2.0, 1.6, 2.2], wd[1], stw[2], crm[4], crm[6], steps_per_seg=12)

    # Three Huge Hooked Scythe-Like Sloth Ungual Claw Bones on foreground left (x=4..21, y=15..28)
    for idx, (cx0, cy0, mx, my, tx, ty) in enumerate([
        (16.0, 19.5, 10.0, 17.5, 5.0, 23.5),
        (18.5, 21.5, 12.0, 20.5, 7.0, 26.5),
        (21.0, 23.0, 15.5, 23.0, 11.0, 28.0),
    ]):
        c.shaded_tube(
            [(cx0, cy0), (mx, my), (tx, ty)],
            [1.7, 1.3, 0.45],
            wd[1],
            stw[1],
            stw[4] if idx == 2 else crm[4],
            crm[6],
            steps_per_seg=14,
        )
        c.px(int(mx), int(my - 1), whi[6])

    c.moss_tuft(25, 25, mos)
    c.moss_tuft(34, 26, mos)
    c.shadow_under(24.5, 27.5, 19.5, 3.2, asp[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-bon-arm (3x2 = 48x32, Class B)
# Domed tessellated fossil carapace of a giant prehistoric armadillo half-buried in clay.
# ---------------------------------------------------------------------------
def make_bon_arm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    cha = R["cha"]
    sol = R["soil"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Half-buried Red-Ochre Clay Trench & Mud Rim (x=3..45, y=18..29)
    c.ellipse(24.0, 24.5, 20.5, 5.0, cha[1])
    c.ellipse(23.5, 23.8, 18.5, 4.0, cha[3])

    # High 3/4 Domed Glyptodon Carapace (x=7..38, y=4..25)
    shell_pts = [
        (13, 6), (21, 4), (29, 5), (35, 9), (38, 16),
        (37, 23), (29, 25), (17, 25), (8, 22), (7, 15), (9, 10),
    ]
    c.poly(shell_pts, stw[2])
    # Mid-lit shell body
    c.poly([(13, 6), (28, 5), (34, 10), (33, 21), (17, 23), (8, 19), (9, 10)], crm[3])
    # Sunlit top-left 3/4 dome plane
    c.poly([(14, 6), (25, 5), (29, 9), (26, 15), (14, 16), (10, 11)], crm[5])

    # Polygonal Rosette Osteoderm Scute Tessellation across dome
    scute_centers = [
        (16, 8), (21, 7), (26, 8),
        (12, 12), (17, 12), (22, 11), (27, 12), (32, 12),
        (15, 16), (20, 16), (25, 16), (30, 16), (34, 17),
        (18, 20), (23, 20), (28, 20), (33, 21),
    ]
    for sx, sy in scute_centers:
        in_sun = (sx + sy) < 34
        # Scute suture ring
        c.rect(sx - 2, sy - 1, sx + 1, sy + 1, stw[1] if not in_sun else stw[2])
        # Raised osteoderm rosette boss
        c.rect(sx - 1, sy - 1, sx, sy, crm[5] if in_sun else crm[3])
        c.px(sx - 1, sy - 1, whi[6] if (sx + sy) < 27 else crm[6] if in_sun else crm[4])

    # Arched Cephalic Head-Opening Notch on front-left (x=7..14, y=15..23)
    c.poly([(7, 17), (11, 15), (14, 18), (14, 23), (8, 22)], sol[0])
    c.line(7, 16, 11, 14, crm[6])
    c.line(11, 14, 14, 18, crm[5])

    # Notched border osteoderms along lower rim before sinking into clay
    for bx in range(15, 36, 3):
        c.rect(bx, 22, bx + 1, 24, stw[3])
        c.px(bx, 22, crm[5])

    # Outline carapace
    for i in range(len(shell_pts)):
        p0 = shell_pts[i]
        p1 = shell_pts[(i + 1) % len(shell_pts)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])

    # Armored Spiked Tail-Tube & Mace Club emerging on right (x=37..45, y=17..25)
    c.shaded_tube([(37.0, 19.5), (41.0, 21.0), (44.0, 22.0)], [2.4, 2.0, 2.3], wd[1], stw[1], stw[3], crm[5], steps_per_seg=10, ring_every=2, col_ring=stw[2])
    c.px(43, 19, whi[6])  # tail club spike
    c.px(45, 21, crm[6])

    # Overlapping foreground clay ridge burying lower rim
    c.hline(12, 36, 25, cha[4])
    c.hline(10, 38, 26, cha[2])
    c.hline(14, 34, 27, sol[1])
    c.moss_tuft(13, 25, mos)
    c.moss_tuft(35, 25, mos)

    c.shadow_under(25.0, 27.5, 20.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-bon-tur (3x2 = 48x32, Class B)
# Oversized ribbed prehistoric sea-turtle shell resting on gravel.
# ---------------------------------------------------------------------------
def make_bon_tur() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    asp = R["asphalt"]
    whi = R["white"]

    # Grey Coastal Shingle Gravel & Pebbles (x=3..45, y=17..29)
    c.ellipse(24.5, 24.0, 20.5, 5.2, stn[1])
    c.ellipse(24.0, 23.2, 18.0, 4.2, flg[2])
    for px_x, px_y, col in [(7, 25, stn[4]), (14, 27, stn[3]), (27, 27, stn[4]), (38, 26, stn[3]), (42, 23, stn[4])]:
        c.rect(px_x, px_y, px_x + 1, px_y, col)

    # Hooked Prehistoric Archelon Skull emerging on left (x=3..12, y=13..20)
    skull = [(3, 17), (5, 13), (11, 13), (12, 18), (7, 20), (4, 19)]
    c.poly(skull, crm[4])
    c.hline(5, 10, 14, crm[6])
    c.rect(6, 15, 7, 16, kur[0])  # orbit
    c.px(3, 18, stw[2])           # hooked beak point
    for i in range(len(skull)):
        p0 = skull[i]
        p1 = skull[(i + 1) % len(skull)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])

    # Giant Fenestrated Archelon Skeletal Carapace (x=10..42, y=4..25)
    # Dark interior hollow showing fenestrations between costal ribs
    c.ellipse(26.0, 15.0, 15.5, 9.2, kur[0])
    # Scalloped peripheral marginal bone ring around entire carapace perimeter
    c.ellipse_ring(26.0, 15.0, 15.5, 9.2, wd[1], steps=96)
    c.ellipse_ring(26.0, 15.0, 14.6, 8.4, crm[4], steps=96)
    c.ellipse_ring(25.7, 14.6, 14.2, 8.0, crm[5], steps=80)

    # 7 pairs of wide radiating costal rib bars bridging spine to peripheral ring (with open dark fenestrations!)
    for rx in (15, 19, 23, 27, 31, 35, 38):
        dx = (rx - 26.0) / 15.0
        half_h = max(2, int(round(7.8 * math.sqrt(max(0.05, 1.0 - dx * dx)))))
        # Upper costal rib (sunlit)
        c.line(rx, 14, rx - 1, 14 - half_h, crm[5])
        c.line(rx + 1, 14, rx, 14 - half_h, crm[6])
        # Lower costal rib (foreground 3/4 curvature)
        c.line(rx, 15, rx - 1, 15 + half_h, crm[4])
        c.line(rx + 1, 15, rx, 15 + half_h, stw[3])

    # Prominent Longitudinal Neural Spine Keel down center of Archelon shell (x=11..42, y=13..16)
    c.shaded_tube([(11.5, 15.0), (26.0, 14.0), (42.5, 15.5)], [1.6, 1.8, 0.9], wd[1], stw[2], crm[5], whi[6], steps_per_seg=18, ring_every=3, col_ring=crm[4])

    # Foreground Skeletal Paddle-Flipper resting across gravel (x=10..21, y=22..29)
    flip = [(11, 21), (15, 22), (21, 27), (17, 29), (11, 25)]
    c.poly(flip, wd[1])
    c.line(12, 22, 19, 27, crm[5])
    c.line(13, 24, 17, 28, crm[4])
    c.px(12, 22, whi[6])

    c.shadow_under(25.5, 26.8, 21.0, 3.5, asp[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-bon-hrd (3x2 = 48x32, Class B)
# Group of smaller weathered ancient bison and rhino skulls in dry grass.
# ---------------------------------------------------------------------------
def make_bon_hrd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    kur = R["kuro"]
    ear = R["earth"]
    sol = R["soil"]
    yel = R["yellow"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Dry savannah earth & golden-straw grass patch (x=3..45, y=12..29)
    c.ellipse(24.0, 23.0, 20.0, 6.0, ear[0])
    c.ellipse(23.5, 22.2, 17.5, 4.8, ear[2])

    # Background dry grass blades behind skulls
    for gx in (6, 14, 22, 30, 39, 43):
        c.line(gx, 16, gx - 1, 11, yel[2])
        c.px(gx - 1, 10, yel[4])
        c.line(gx + 1, 16, gx + 2, 12, stw[3])

    # 1) Left-Rear: Ancient Giant Steppe Bison Skull (x=4..24, y=5..22)
    # Wide sweeping lateral horn cores
    c.shaded_tube([(10.0, 10.0), (5.5, 8.5), (3.5, 5.5)], [1.6, 1.2, 0.5], wd[1], kur[2], stw[3], stw[5], steps_per_seg=10)
    c.shaded_tube([(18.0, 10.0), (22.5, 8.5), (24.5, 5.5)], [1.6, 1.2, 0.5], wd[1], kur[2], stw[2], stw[4], steps_per_seg=10)
    bison = [(10, 8), (18, 8), (19, 13), (16, 21), (12, 21), (9, 13)]
    c.poly(bison, crm[4])
    c.poly([(11, 9), (17, 9), (16, 15), (12, 15)], crm[6])  # broad flat frontal plate
    c.rect(9, 13, 10, 14, sol[0])   # left tubular orbit
    c.rect(18, 13, 19, 14, sol[0])  # right tubular orbit
    c.rect(13, 18, 15, 20, sol[0])  # nasal opening
    for i in range(len(bison)):
        p0 = bison[i]
        p1 = bison[(i + 1) % len(bison)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])

    # 2) Right-Front: Woolly Rhinoceros Skull facing right-downward with tandem horns (x=22..44, y=9..27)
    rhino = [(22, 15), (27, 12), (35, 15), (42, 19), (41, 24), (32, 25), (24, 22)]
    c.poly(rhino, crm[3])
    c.poly([(23, 15), (28, 13), (36, 16), (40, 19), (35, 20), (25, 18)], crm[5])
    c.rect(29, 17, 31, 19, sol[0])  # eye cavity
    c.hline(27, 37, 23, stw[2])     # molar row
    for i in range(len(rhino)):
        p0 = rhino[i]
        p1 = rhino[(i + 1) % len(rhino)]
        c.line(p0[0], p0[1], p1[0], p1[1], wd[1])
    # Twin Tandem Rhino Horns (giant anterior nasal horn + smaller frontal horn)
    c.shaded_tube([(39.5, 18.5), (43.0, 14.0), (44.0, 8.5)], [2.1, 1.4, 0.5], wd[1], stw[1], stw[3], crm[5], steps_per_seg=12)
    c.shaded_tube([(33.5, 15.5), (35.0, 12.0), (35.5, 9.5)], [1.5, 1.0, 0.5], wd[1], stw[1], stw[3], crm[5], steps_per_seg=10)
    c.px(44, 8, whi[6])

    # 3) Front-Left: Weathered Antelope Mandible & Ridged Horn Core (x=8..22, y=21..28)
    c.shaded_tube([(10.0, 25.0), (15.5, 26.5), (20.5, 25.5)], [1.2, 1.3, 0.9], wd[1], stw[2], crm[4], crm[6], steps_per_seg=10)
    c.line(9, 24, 6, 20, stw[4])
    c.line(9, 25, 6, 21, wd[1])

    # Foreground grass tufts overlapping bone bases
    for gx, gy in [(8, 27), (18, 28), (26, 27), (37, 27)]:
        c.line(gx, gy, gx - 1, gy - 3, yel[2])
        c.px(gx - 1, gy - 4, yel[5])
        c.moss_tuft(gx + 1, gy, mos)

    c.shadow_under(24.5, 26.8, 20.5, 3.5, asp[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-bon-mam", 4, 3, "Class A", make_bon_mam),
    ("ph-w03-bon-tsk", 3, 3, "Class A", make_bon_tsk),
    ("ph-w03-bon-elk", 3, 2, "Class B", make_bon_elk),
    ("ph-w03-bon-ptr", 4, 3, "Class B (decal)", make_bon_ptr),
    ("ph-w03-bon-pls", 4, 3, "Class B", make_bon_pls),
    ("ph-w03-bon-shk", 3, 3, "Class A", make_bon_shk),
    ("ph-w03-bon-slh", 3, 2, "Class B", make_bon_slh),
    ("ph-w03-bon-arm", 3, 2, "Class B", make_bon_arm),
    ("ph-w03-bon-tur", 3, 2, "Class B", make_bon_tur),
    ("ph-w03-bon-hrd", 3, 2, "Class B", make_bon_hrd),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 368
    stage_box_h = 264
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b05 Megafauna Skulls, Tusks & Marine Reptiles (4x QA | prehistoric.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_box_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 16
        iy = y0 + cell_h - sh - 14
        if iy - 4 <= stage_y + sp4.height:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
