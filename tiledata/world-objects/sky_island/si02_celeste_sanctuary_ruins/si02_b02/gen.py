#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b02.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b02
Title: 날개 천사·그리핀·페가수스·천공 수호자 대리석 석상 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

INK_DARK = R["ink"][0]
INK_MID = R["ink"][1]
SHADOW_COL = R["stone"][1]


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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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

    def sparkle(self, cx: int, cy: int, core: RGBA, ray: RGBA) -> None:
        self.px(cx, cy, core)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.px(cx + dx, cy + dy, ray)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Plinth & Marble Sculpture Helpers
# ---------------------------------------------------------------------------

def draw_plinth_34(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 4, emblem: bool = True) -> None:
    """Draw a 3/4 stepped white-marble & gold statue plinth with top plane + front elevation."""
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]
    # Wider lower step
    c.chamfer_rect(x0 - 2, y1 - 4, x1 + 2, y1, 1, CW[2])
    c.chamfer_rect(x0 - 2, y1 - 4, x1 + 2, y1 - 3, 1, W[5])

    # Main plinth block
    y_split = min(y1 - 4, y0 + top_h)
    c.chamfer_rect(x0, y0, x1, y_split, 2, W[5])
    c.chamfer_rect(x0 + 1, y0 + 1, x1 - 1, y_split - 1, 1, W[6])
    width = max(1, x1 - x0)
    for y in range(y_split + 1, y1 - 3):
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            col = W[5] if t < 0.24 else (W[4] if t < 0.65 else (CW[3] if t < 0.85 else CW[2]))
            c.px(x, y, col)
    c.hline(x0 + 1, x1 - 1, y_split, W[6])
    c.hline(x0 + 1, x1 - 1, y_split + 1, G[4])
    c.px(x0 + 2, y_split + 1, Y[5])

    if emblem and (y1 - 4) - (y_split + 2) >= 5 and width >= 12:
        mx = (x0 + x1) // 2
        my = (y_split + 2 + y1 - 4) // 2
        c.frame(x0 + 3, y_split + 3, x1 - 3, y1 - 5, CW[3])
        c.hline(mx - 2, mx + 2, my, G[4])
        c.vline(mx, my - 1, my + 1, Y[5])


def draw_fluted_shaft(c: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    W, CW = R["white"], R["coolwhite"]
    width = x1 - x0 + 1
    for y in range(y0, y1 + 1):
        for i in range(width):
            x = x0 + i
            t = i / max(1, width - 1)
            if i == 0:
                col = W[3]
            elif i == 1:
                col = W[6]
            elif i == width - 1:
                col = CW[0]
            elif i == width - 2:
                col = CW[1]
            else:
                flute = (i - 2) % 3 == 1
                if flute and y0 + 1 <= y <= y1 - 1:
                    col = CW[3] if t < 0.55 else CW[1]
                else:
                    col = W[6] if t < 0.35 else (W[5] if t < 0.7 else W[3])
            c.px(x, y, col)


def draw_wing_pair(
    c: Canvas,
    cx_left: int,
    cx_right: int,
    y_shoulder: int,
    span: int,
    rise: int,
    drop: int,
    gold_tips: bool = False,
) -> None:
    """Sculpted layered white-marble wings (left sunlit, right softly shaded) with optional gilded tips."""
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]
    # Left wing
    pts_l = [
        (cx_left, y_shoulder),
        (cx_left - span * 0.55, y_shoulder - rise),
        (cx_left - span, y_shoulder - rise + 3),
        (cx_left - span + 2, y_shoulder + drop * 0.45),
        (cx_left - span * 0.45, y_shoulder + drop),
        (cx_left, y_shoulder + 5),
    ]
    c.poly(pts_l, W[5])
    # Top bright primary ridge
    c.thick_line(cx_left, y_shoulder, int(cx_left - span * 0.55), y_shoulder - rise, 1.4, W[6])
    c.line(int(cx_left - span * 0.55), y_shoulder - rise, cx_left - span, y_shoulder - rise + 3, W[6])
    # Feather tiers
    for k in range(1, 5):
        fy = y_shoulder - rise + 4 + k * max(2, (rise + drop - 4) // 5)
        fx_tip = cx_left - span + k * 2
        c.line(cx_left - 2, y_shoulder + min(4, k), fx_tip, fy, CW[3])
        if gold_tips:
            c.hline(fx_tip, fx_tip + 2, fy - 1, Y[5] if k <= 2 else G[4])

    # Right wing
    pts_r = [
        (cx_right, y_shoulder),
        (cx_right + span * 0.55, y_shoulder - rise),
        (cx_right + span, y_shoulder - rise + 3),
        (cx_right + span - 2, y_shoulder + drop * 0.45),
        (cx_right + span * 0.45, y_shoulder + drop),
        (cx_right, y_shoulder + 5),
    ]
    c.poly(pts_r, W[4])
    c.thick_line(cx_right, y_shoulder, int(cx_right + span * 0.55), y_shoulder - rise, 1.3, W[5])
    for k in range(1, 5):
        fy = y_shoulder - rise + 4 + k * max(2, (rise + drop - 4) // 5)
        fx_tip = cx_right + span - k * 2
        c.line(cx_right + 2, y_shoulder + min(4, k), fx_tip, fy, CW[2])
        if gold_tips:
            c.hline(fx_tip - 2, fx_tip, fy - 1, G[4] if k <= 2 else G[3])


# ---------------------------------------------------------------------------
# 10 Celestial Marble Statues for Batch si02_b02
# ---------------------------------------------------------------------------

def make_stt_ang() -> Canvas:
    """si-w02-stt-ang (4x5 = 64x80): Majestic white-marble winged seraph raising glowing cyan crystal star above plinth."""
    c = Canvas(4, 5)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Grand 3/4 stepped marble plinth (y=58..77)
    draw_plinth_34(c, 13, 58, 50, 77, top_h=5, emblem=True)
    # Upper circular statue socle on plinth top
    c.ellipse(31.5, 59.0, 11.0, 2.5, CW[3])
    c.ellipse(31.5, 58.0, 10.5, 2.2, W[6])

    # Sweeping grand seraph wings behind shoulders (x=4..59, y=12..46)
    draw_wing_pair(c, 27, 36, y_shoulder=25, span=22, rise=13, drop=19, gold_tips=True)

    # Flowing pleated marble seraph robes (y=26..58)
    robe_pts = [(26, 26), (37, 26), (41, 57), (22, 57)]
    c.poly(robe_pts, W[5])
    # Sunlit left folds & cool right folds
    for fx, col in ((25, W[6]), (27, CW[3]), (29, W[6]), (32, CW[3]), (34, W[4]), (36, CW[2]), (38, CW[1])):
        c.vline(fx, 31, 57, col)
    # Golden celestial sash & waist girdle
    c.hline(26, 37, 32, G[4])
    c.px(28, 32, Y[5])
    c.vline(31, 33, 52, Y[4])
    c.vline(32, 33, 52, G[4])

    # Seraph torso, haloed head & upraised arms (y=13..28)
    c.rect(27, 23, 36, 31, W[5])
    c.vline(28, 23, 30, W[6])
    # Upraised marble arms holding crystal star aloft
    c.thick_line(27, 25, 25, 13, 1.5, W[6])
    c.thick_line(36, 25, 38, 13, 1.5, W[4])
    # Golden halo ring behind head
    c.ellipse(31.5, 19.5, 5.5, 5.0, G[4])
    c.ellipse(31.5, 19.5, 4.2, 3.8, W[4])
    # Seraph head & sculpted hair
    c.ellipse(31.5, 20.0, 3.2, 3.5, W[6])
    c.hline(29, 34, 17, Y[4])  # golden circlet
    c.px(33, 20, CW[3])

    # Radiant cyan crystal star raised at (31.5, 8.5)
    star_v = [(31.5, 2.0), (33.5, 7.0), (38.5, 8.5), (33.5, 10.0), (31.5, 15.0), (29.5, 10.0), (24.5, 8.5), (29.5, 7.0)]
    c.poly(star_v, TL[4])
    c.poly([(31.5, 4.0), (33.0, 7.5), (36.5, 8.5), (33.0, 9.5), (31.5, 13.0), (30.0, 9.5), (26.5, 8.5), (30.0, 7.5)], GL[6])
    c.rect(31, 8, 32, 9, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 62, 78)
    c.shadow_ellipse(31.5, 78.2, 21.0, 1.5, SHADOW_COL)
    c.sparkle(23, 5, W[6], TL[5])
    c.sparkle(40, 6, W[6], Y[5])
    return c


def make_stt_grf() -> Canvas:
    """si-w02-stt-grf (3x3 = 48x48): Noble white-marble griffin guardian statue with gilded wingtips and proud beak."""
    c = Canvas(3, 3)
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]

    # 3/4 marble plinth (y=34..45)
    draw_plinth_34(c, 8, 34, 39, 45, top_h=3, emblem=True)

    # Rear wing (right/back) & front-swept wing with gilded wingtips
    c.poly([(24, 20), (37, 6), (42, 9), (38, 22), (28, 25)], W[3])
    for wy in (9, 13, 17):
        c.hline(36, 40, wy, G[3])
    c.poly([(19, 20), (29, 5), (35, 7), (33, 21), (23, 25)], W[5])
    c.thick_line(19, 20, 29, 5, 1.2, W[6])
    for k, (gx, gy) in enumerate(((30, 6), (33, 9), (33, 13), (31, 17))):
        c.hline(gx, gx + 3, gy, Y[5] if k < 2 else G[4])

    # Muscular seated lion hindquarters (right x=23..35, y=23..35) & curled tail
    c.ellipse(28.5, 29.5, 6.2, 5.5, W[4])
    c.ellipse(27.5, 29.0, 5.0, 4.5, W[5])
    # Curled lion tail with gilded tuft
    c.line(34, 31, 39, 25, W[4])
    c.line(39, 25, 37, 21, W[5])
    c.ellipse(37.0, 21.0, 1.8, 1.5, G[4])

    # Proud feathered eagle chest & planted forelegs (left-front x=13..25, y=16..35)
    c.ellipse(19.5, 23.0, 5.5, 6.5, W[6])
    # Sculpted chest feather scallops
    for fy in (20, 23, 26):
        c.px(17, fy, CW[3])
        c.px(20, fy + 1, CW[3])
    # Planted forelegs & gilded talons on plinth top
    c.rect(14, 27, 17, 35, W[6])
    c.rect(19, 28, 22, 35, W[4])
    c.hline(13, 17, 35, Y[4])
    c.hline(18, 22, 35, G[4])
    # Rear paw
    c.rect(28, 33, 33, 35, CW[3])

    # Regal aquiline head facing left-front (x=10..21, y=8..18)
    c.ellipse(17.5, 13.0, 4.2, 4.0, W[6])
    # Swept ear-tuft feathers
    c.line(18, 9, 23, 6, W[6])
    c.line(19, 10, 24, 8, Y[4])
    # Gleaming gilded hooked eagle beak!
    c.poly([(10, 14), (14, 11), (14, 15)], Y[5])
    c.px(10, 15, G[4])
    c.px(11, 14, G[4])
    # Glowing cyan-gold guardian eye
    c.px(15, 12, R["teal"][4])
    c.px(16, 12, Y[5])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 46.2, 18.0, 1.3, SHADOW_COL)
    c.sparkle(31, 5, W[6], Y[5])
    return c


def make_stt_peg() -> Canvas:
    """si-w02-stt-peg (3x4 = 48x64): Sculpted rearing winged horse statue in white marble atop cloud-carved plinth."""
    c = Canvas(3, 4)
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]

    # 3/4 marble plinth (y=49..61)
    draw_plinth_34(c, 8, 49, 39, 61, top_h=3, emblem=True)

    # Billowing cloud-carved marble support on plinth top (y=42..50)
    for cx_p, cy_p, rx_p, ry_p, col in (
        (16.0, 47.5, 5.5, 3.0, W[5]),
        (30.0, 47.0, 6.0, 3.2, CW[3]),
        (23.5, 45.5, 6.5, 3.8, W[6]),
        (19.0, 47.5, 4.5, 2.5, W[6]),
    ):
        c.ellipse(cx_p, cy_p, rx_p, ry_p, col)

    # Sweeping grand marble wings flaring upward & right (y=4..32)
    c.poly([(23, 24), (35, 5), (41, 8), (38, 23), (28, 28)], CW[3])
    c.poly([(20, 23), (30, 4), (37, 7), (35, 23), (24, 28)], W[5])
    c.thick_line(20, 23, 30, 4, 1.4, W[6])
    for fy, fx_end in ((9, 36), (13, 35), (17, 34), (21, 32)):
        c.line(23, 23, fx_end, fy, CW[3])
        c.px(fx_end, fy - 1, W[6])

    # Rearing Pegasus body: hind legs planted in marble clouds, torso angled steeply up-left
    # Hind legs & flowing marble tail (x=23..39, y=32..47)
    c.thick_line(26, 34, 23, 45, 2.0, W[5])
    c.thick_line(30, 34, 29, 46, 2.0, CW[3])
    # Sculpted flowing tail cascading to cloud base
    c.poly([(31, 32), (39, 36), (41, 44), (35, 45), (32, 36)], W[4])
    c.line(33, 34, 39, 42, W[6])

    # Muscular equine barrel & chest (y=21..36)
    c.ellipse(24.5, 31.0, 6.0, 5.2, W[5])
    c.ellipse(19.5, 24.5, 5.0, 5.5, W[6])

    # Tucked rearing forelegs & gilded hooves (x=8..18, y=21..33)
    c.line(16, 23, 10, 25, W[6])
    c.line(10, 25, 11, 30, W[5])
    c.px(11, 31, Y[5])
    c.line(18, 25, 13, 28, W[4])
    c.line(13, 28, 14, 33, CW[3])
    c.px(14, 34, G[4])

    # Arched equine neck, flowing gilded-marble mane, and noble horse head (y=9..22)
    c.thick_line(19, 21, 16, 12, 2.6, W[6])
    # Flowing golden-accented mane along neck crest
    for my in range(10, 21, 2):
        c.hline(18, 21, my, Y[4] if my % 4 == 2 else W[5])
    # Horse head & muzzle pointing left-upward (x=9..18, y=9..15)
    c.poly([(16, 9), (18, 13), (10, 15), (9, 12)], W[6])
    c.px(15, 7, W[6])
    c.px(17, 8, W[5])
    c.px(13, 11, R["teal"][4])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 62)
    c.shadow_ellipse(23.5, 62.2, 18.0, 1.3, SHADOW_COL)
    c.sparkle(30, 3, W[6], R["glass"][6])
    return c


def make_stt_knt() -> Canvas:
    """si-w02-stt-knt (3x5 = 48x80): Tall armored celestial knight marble statue holding gilded winged spear & shield."""
    c = Canvas(3, 5)
    W, CW, G, Y, B, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["glass"]

    # Tall 3/4 fluted marble pedestal (y=55..77)
    draw_plinth_34(c, 10, 68, 37, 77, top_h=3, emblem=False)
    draw_fluted_shaft(c, 13, 34, 59, 68)
    draw_plinth_34(c, 10, 54, 37, 60, top_h=3, emblem=False)

    # Flowing marble knight cape behind armor (x=15..34, y=24..53)
    c.poly([(16, 24), (32, 24), (35, 53), (14, 53)], CW[2])

    # Armored greaves & sabatons planted on pedestal top (y=41..55)
    c.rect(18, 41, 22, 54, W[5])
    c.vline(19, 41, 54, W[6])
    c.rect(25, 41, 29, 54, W[4])
    c.vline(28, 41, 54, CW[2])
    # Golden knee poleyns
    c.rect(18, 45, 22, 46, Y[4])
    c.rect(25, 45, 29, 46, G[4])

    # Sculpted breastplate, tassets & broad winged pauldrons (y=23..41)
    c.rect(18, 24, 29, 40, W[5])
    c.vline(19, 25, 39, W[6])
    c.vline(23, 25, 38, Y[4])  # gilded cuirass ridge
    c.hline(18, 29, 34, G[4])  # belt
    # Broad marble & gold pauldrons
    c.ellipse(16.0, 26.0, 3.8, 3.0, W[6])
    c.hline(13, 18, 27, Y[4])
    c.ellipse(31.0, 26.0, 3.8, 3.0, W[4])
    c.hline(29, 34, 27, G[4])

    # Winged marble knight helm with golden cross visor (y=13..23)
    c.ellipse(23.5, 18.5, 4.2, 4.8, W[6])
    c.vline(23, 16, 22, G[3])
    c.vline(24, 16, 22, Y[5])
    c.hline(21, 26, 18, G[3])
    # Mini helm side-wings
    c.poly([(19, 18), (15, 13), (15, 19)], W[6])
    c.poly([(28, 18), (32, 13), (32, 19)], W[4])

    # Large celestial kite shield held on knight's left (viewer right: x=26..38, y=28..48)
    sh_pts = [(26, 28), (38, 28), (38, 39), (32, 48), (26, 39)]
    c.poly(sh_pts, G[4])
    c.poly([(27, 29), (37, 29), (37, 38.5), (32, 46.5), (27, 38.5)], W[5])
    # Winged azure-and-gold sun emblem on shield face
    c.hline(28, 36, 35, Y[5])
    c.vline(32, 31, 42, Y[4])
    c.rect(31, 34, 33, 36, B[4])
    c.px(32, 35, GL[6])

    # Right gauntleted hand gripping tall vertical gilded winged spear (x=11..12, y=3..55)
    c.rect(12, 29, 15, 32, W[6])
    c.vline(11, 11, 54, Y[5])
    c.vline(12, 11, 54, G[3])
    # Winged golden spearhead & cyan star core (y=3..13)
    c.poly([(11.5, 2.0), (14.5, 9.0), (11.5, 12.0), (8.5, 9.0)], Y[5])
    c.poly([(8, 10), (5, 7), (6, 12), (10, 12)], Y[4])
    c.poly([(15, 10), (18, 7), (17, 12), (13, 12)], G[4])
    c.rect(11, 8, 12, 10, GL[6])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 78)
    c.shadow_ellipse(23.5, 78.2, 16.5, 1.4, SHADOW_COL)
    c.sparkle(11, 3, W[6], Y[5])
    return c


def make_stt_owl() -> Canvas:
    """si-w02-stt-owl (2x3 = 32x48): Serene perched marble owl statue wearing golden star-crown on fluted column."""
    c = Canvas(2, 3)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Fluted column pedestal (y=27..45)
    draw_plinth_34(c, 6, 40, 25, 45, top_h=2, emblem=False)
    draw_fluted_shaft(c, 9, 22, 31, 40)
    draw_plinth_34(c, 6, 26, 25, 31, top_h=3, emblem=False)

    # Carved marble perch bough & golden talons (y=24..27)
    c.hline(8, 23, 25, CW[3])
    c.hline(9, 21, 24, W[5])
    c.rect(12, 24, 13, 26, Y[4])
    c.rect(18, 24, 19, 26, G[4])

    # Plump serene white-marble owl body (x=9..22, y=10..24)
    c.ellipse(15.5, 18.0, 6.5, 6.8, W[5])
    c.ellipse(14.5, 17.5, 5.2, 5.8, W[6])
    # Folded wing contours left & right
    c.poly([(9, 14), (11, 14), (11, 23), (9, 21)], W[6])
    c.poly([(20, 14), (22, 14), (22, 21), (20, 23)], CW[2])
    # Scalloped breast feathers
    for fx, fy in ((13, 17), (16, 17), (14, 20), (17, 20), (15, 22)):
        c.px(fx, fy, CW[3])

    # Owl head & heart/round facial disc (y=7..15)
    c.ellipse(15.5, 11.5, 5.5, 4.2, W[6])
    # Ear tufts
    c.px(10, 8, W[6])
    c.px(21, 8, W[4])
    # Big serene eyes inlaid with azure-cyan & gold rims
    for ex in (13, 18):
        c.rect(ex - 1, 10, ex + 1, 12, G[4])
        c.px(ex, 11, TL[4])
        c.px(ex - 1, 10, GL[6])
    # Petite golden diamond beak
    c.vline(15, 12, 14, Y[5])
    c.px(16, 13, G[4])

    # Subtle golden star-crown perched atop owl's head (y=4..7)
    c.hline(12, 19, 7, G[4])
    c.hline(13, 18, 6, Y[5])
    for cx_pt, top_y in ((13, 5), (15, 3), (18, 5)):
        c.vline(cx_pt, top_y, 6, Y[5] if cx_pt <= 15 else G[4])
    c.px(15, 5, GL[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 46.0, 11.5, 1.3, SHADOW_COL)
    c.sparkle(15, 3, W[6], Y[5])
    return c


def make_stt_phx() -> Canvas:
    """si-w02-stt-phx (3x4 = 48x64): Rising phoenix sculpture crafted from white marble and gleaming golden feather crests."""
    c = Canvas(3, 4)
    W, CW, G, Y, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["glass"]

    # Stepped 3/4 marble & gold plinth (y=49..61)
    draw_plinth_34(c, 9, 49, 38, 61, top_h=3, emblem=True)

    # Sculpted golden & marble flame-tail ribbons rising from plinth (y=35..50)
    c.poly([(18, 50), (29, 50), (27, 35), (20, 35)], G[4])
    c.poly([(15, 49), (19, 38), (22, 48)], Y[5])
    c.poly([(32, 49), (28, 38), (25, 48)], G[3])
    # Flowing white-marble central tail plumes
    c.thick_line(23, 33, 21, 48, 1.6, W[6])
    c.thick_line(25, 33, 27, 48, 1.5, W[4])

    # Grand upswept marble & gold phoenix wings (x=3..44, y=9..33)
    # Left sunlit wing
    c.poly([(21, 25), (10, 9), (3, 12), (7, 27), (18, 31)], W[6])
    for k, (wx, wy) in enumerate(((4, 14), (5, 19), (7, 24), (11, 28))):
        c.hline(wx, wx + 4, wy, Y[5] if k < 2 else G[4])
        c.line(wx + 4, wy, 20, 26, CW[3])
    # Right shaded wing
    c.poly([(26, 25), (37, 9), (44, 12), (40, 27), (29, 31)], W[4])
    for k, (wx, wy) in enumerate(((39, 14), (38, 19), (36, 24), (32, 28))):
        c.hline(wx, wx + 4, wy, G[4] if k < 2 else G[3])
        c.line(wx, wy, 27, 26, CW[2])

    # Ascending white-marble avian body & arched neck (y=13..35)
    c.ellipse(23.5, 27.5, 4.8, 6.8, W[6])
    c.vline(26, 23, 33, CW[3])
    # Golden breast sunburst medallion
    c.ellipse(23.5, 25.0, 2.2, 2.2, Y[5])
    c.px(23, 25, GL[6])

    # Upturned phoenix head & gleaming 3-plume golden feather crest (y=3..17)
    c.ellipse(23.5, 15.5, 3.0, 3.2, W[6])
    # Upturned golden beak
    c.poly([(22, 12), (25, 12), (23.5, 9.0)], Y[5])
    # Sweeping 3-plume golden crest
    c.line(23, 13, 23, 4, Y[5])
    c.line(22, 13, 18, 6, Y[5])
    c.line(25, 13, 29, 6, G[4])
    c.px(18, 5, Y[5])
    c.px(23, 3, W[6])
    c.px(29, 5, G[5])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 62)
    c.shadow_ellipse(23.5, 62.2, 17.5, 1.3, SHADOW_COL)
    c.sparkle(23, 3, W[6], Y[5])
    c.sparkle(8, 8, Y[5], G[4])
    return c


def make_stt_hrp() -> Canvas:
    """si-w02-stt-hrp (2x4 = 32x64): Graceful draped white-marble muse statue cradling a gilded celestial lyre."""
    c = Canvas(2, 4)
    W, CW, G, Y, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["glass"]

    # Stepped 3/4 marble pedestal (y=47..61)
    draw_plinth_34(c, 5, 47, 26, 61, top_h=3, emblem=True)

    # Graceful classical muse figure in flowing chiton/peplos (x=9..21, y=10..47)
    # Lower draped skirt
    c.poly([(11, 28), (19, 28), (21, 47), (9, 47)], W[5])
    for fx, col in ((11, W[6]), (13, CW[3]), (15, W[6]), (17, CW[3]), (19, CW[2])):
        c.vline(fx, 30, 47, col)
    # Diagonal peplos overfold & golden waist belt
    c.line(11, 29, 19, 33, W[6])
    c.hline(11, 19, 28, Y[4])

    # Torso & right arm plucking strings
    c.rect(11, 19, 18, 28, W[6])
    c.vline(18, 20, 27, CW[3])
    c.line(10, 21, 9, 26, W[6])
    c.line(9, 26, 17, 26, W[6])

    # Inclined classical head with sculpted bun & golden fillet (y=9..18)
    c.ellipse(14.5, 13.5, 3.2, 3.6, W[6])
    c.ellipse(11.5, 12.5, 1.8, 2.0, W[5])  # classical chignon bun
    c.hline(12, 17, 11, Y[5])
    c.px(16, 14, CW[3])

    # Gilded wing-horned celestial lyre cradled on right (x=17..26, y=17..31)
    # Soundbox base
    c.rect(18, 28, 25, 31, G[4])
    c.hline(18, 25, 28, Y[5])
    # Curved golden lyre arms (left & right horns)
    c.line(18, 28, 17, 18, Y[5])
    c.line(25, 28, 26, 18, G[4])
    c.px(16, 17, Y[5])
    c.px(27, 17, G[4])
    # Golden crossbar yoke
    c.hline(17, 26, 19, Y[5])
    # Luminous cyan-silver harp strings!
    for sx in (19, 21, 23):
        c.vline(sx, 20, 27, GL[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 62)
    c.shadow_ellipse(15.5, 62.0, 12.0, 1.3, SHADOW_COL)
    c.sparkle(22, 16, W[6], Y[5])
    return c


def make_stt_wng() -> Canvas:
    """si-w02-stt-wng (3x3 = 48x48): Paired curving white-marble angel wings framing a glowing floating teal orb."""
    c = Canvas(3, 3)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Wide 3/4 sanctuary monument base (y=34..45)
    draw_plinth_34(c, 6, 34, 41, 45, top_h=4, emblem=True)
    # Glowing teal reflection pool inlaid on plinth top plane
    c.ellipse(23.5, 35.8, 8.0, 1.6, TL[4])
    c.hline(19, 28, 36, GL[6])

    # Paired curving crescent marble wings rising from gilded base sockets (x=10..15 & x=32..37)
    c.rect(10, 32, 15, 35, G[4])
    c.hline(10, 15, 32, Y[5])
    c.rect(32, 32, 37, 35, G[3])
    c.hline(32, 37, 32, G[4])

    # Left wing curving outward then arching inward toward top
    l_pts = [(10, 32), (4, 23), (5, 11), (15, 4), (18, 7), (12, 14), (12, 23), (16, 32)]
    c.poly(l_pts, W[6])
    for wy, wx0, wx1 in ((12, 6, 12), (17, 5, 12), (22, 5, 13), (27, 8, 15)):
        c.line(wx0, wy, wx1, wy + 2, CW[3])
    c.line(15, 4, 18, 7, Y[5])

    # Right wing curving symmetrically
    r_pts = [(37, 32), (43, 23), (42, 11), (32, 4), (29, 7), (35, 14), (35, 23), (31, 32)]
    c.poly(r_pts, W[4])
    c.line(32, 4, 41, 12, W[5])
    for wy, wx0, wx1 in ((12, 35, 41), (17, 35, 42), (22, 34, 42), (27, 32, 39)):
        c.line(wx0, wy + 2, wx1, wy, CW[2])
    c.line(32, 4, 29, 7, G[4])

    # Floating glowing teal aether orb suspended cleanly in air between the wings (cx=23.5, cy=19.5)
    c.ellipse(23.5, 19.5, 5.6, 5.6, TL[3])
    c.ellipse(23.2, 19.2, 4.4, 4.4, TL[4])
    c.ellipse(22.8, 18.8, 3.0, 3.0, GL[6])
    c.rect(21, 17, 23, 18, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 46.2, 19.0, 1.3, SHADOW_COL)
    # Floating golden & cyan sparkles AFTER outline
    c.sparkle(23, 11, W[6], TL[5])
    c.px(17, 20, GL[6])
    c.px(30, 19, GL[6])
    c.px(24, 28, TL[5])
    return c


def make_stt_drg() -> Canvas:
    """si-w02-stt-drg (3x4 = 48x64): Slender sky-dragon coiled elegantly around a fluted white-marble obelisk."""
    c = Canvas(3, 4)
    W, CW, CR, G, Y, TL, GL = (
        R["white"], R["coolwhite"], R["cream"], R["orange"], R["yellow"], R["teal"], R["glass"]
    )

    # Stepped 3/4 marble base (y=49..61)
    draw_plinth_34(c, 8, 49, 39, 61, top_h=3, emblem=True)

    # Tapered fluted white-marble obelisk rising from base center (y=4..49)
    for y in range(11, 50):
        t = (y - 11) / 38.0
        half_w = int(round(3.5 + t * 3.0))
        x0 = 23 - half_w
        x1 = 24 + half_w
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            if x == x0 + 1 or x == x0 + 4:
                col = W[6]
            elif u < 0.55:
                col = W[5]
            elif u < 0.82:
                col = CW[3]
            else:
                col = CW[2]
            c.px(x, y, col)

    # Golden pyramidion apex & cyan crystal tip at top of obelisk (y=3..11)
    c.poly([(23.5, 3.0), (28.0, 11.0), (19.0, 11.0)], G[4])
    c.poly([(23.5, 3.0), (23.5, 11.0), (19.0, 11.0)], Y[5])
    c.rect(23, 6, 24, 8, GL[6])

    # Slender sky-dragon S-coiled in front of & around the obelisk (pearlescent cream-marble + gilded dorsal ridge)
    # Lower coil sweeping front-left to front-right (y=36..48)
    c.thick_line(14, 46, 33, 39, 2.6, CR[5])
    c.thick_line(14, 45, 32, 38, 1.5, W[6])
    c.line(15, 43, 32, 36, Y[4])  # golden dorsal spines
    # Tail plume curling left at bottom (x=10..15, y=44..49)
    c.poly([(10, 44), (15, 45), (13, 49), (9, 47)], Y[5])

    # Upper-mid coil sweeping right-to-left across obelisk front (y=21..32)
    c.thick_line(34, 30, 14, 22, 2.6, CR[5])
    c.thick_line(33, 29, 14, 21, 1.5, W[6])
    c.line(33, 27, 15, 19, Y[5])
    # Feathered dragon winglet flaring on right (x=31..42, y=19..28)
    c.poly([(31, 26), (41, 18), (42, 23), (35, 29)], W[5])
    c.line(31, 26, 41, 18, W[6])
    c.px(41, 18, Y[5])

    # Noble dragon neck, head & glowing cyan pearl on upper-left (x=10..21, y=12..21)
    c.poly([(19, 14), (19, 19), (11, 18), (10, 15)], W[6])
    # Golden swept horns & whiskers
    c.line(17, 14, 22, 10, Y[5])
    c.line(18, 15, 23, 12, G[4])
    c.px(14, 15, TL[4])  # eye
    # Glowing cyan orb held beneath dragon's jaw (cx=11, cy=21)
    c.ellipse(11.0, 21.0, 2.2, 2.2, TL[4])
    c.px(10, 20, GL[6])
    c.px(11, 20, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 62)
    c.shadow_ellipse(23.5, 62.2, 17.5, 1.3, SHADOW_COL)
    c.sparkle(23, 2, W[6], Y[5])
    c.sparkle(8, 20, W[6], TL[5])
    return c


def make_stt_bst() -> Canvas:
    """si-w02-stt-bst (2x3 = 32x48): Laurel-crowned sage bust in crisp white marble atop a gold-trimmed column."""
    c = Canvas(2, 3)
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]

    # Gold-trimmed fluted marble pedestal column (y=25..45)
    draw_plinth_34(c, 6, 40, 25, 45, top_h=2, emblem=False)
    draw_fluted_shaft(c, 9, 22, 30, 40)
    draw_plinth_34(c, 6, 25, 25, 30, top_h=3, emblem=False)
    # Turned marble bust socle (y=22..25)
    c.rect(12, 22, 19, 25, CW[3])
    c.hline(11, 20, 22, G[4])

    # Classical draped philosopher shoulders (x=7..24, y=15..22)
    c.chamfer_rect(7, 15, 24, 22, 3, W[5])
    c.chamfer_rect(8, 15, 20, 21, 2, W[6])
    c.vline(22, 16, 21, CW[2])
    c.vline(23, 17, 21, CW[1])
    # Draped toga folds & golden fibula brooch on right shoulder
    c.line(10, 16, 18, 21, CW[3])
    c.line(12, 16, 20, 21, W[6])
    c.rect(19, 16, 20, 17, Y[5])

    # Crisp white-marble sage head & flowing sculpted beard (y=5..19)
    c.ellipse(15.5, 10.5, 4.5, 5.2, W[6])
    c.vline(19, 8, 14, CW[3])
    # Sculpted brow, classical nose & serene eyes
    c.hline(13, 18, 10, CW[3])
    c.vline(15, 10, 13, W[6])
    c.px(16, 12, CW[3])
    # Flowing philosopher beard overlapping chest
    c.poly([(12, 13), (19, 13), (18, 19), (15.5, 20.5), (13, 19)], W[5])
    c.vline(14, 14, 19, W[6])
    c.vline(16, 14, 19, CW[3])

    # Gilded laurel wreath crowning the sage's brow (y=6..9)
    for lx, ly, col in (
        (11, 9, Y[5]), (12, 8, Y[5]), (13, 7, Y[5]), (15, 7, Y[4]),
        (17, 7, G[4]), (19, 8, G[4]), (20, 9, G[3]),
    ):
        c.rect(lx, ly, lx + 1, ly, col)
    c.px(15, 6, R["glass"][6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 46.0, 11.5, 1.3, SHADOW_COL)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-stt-ang", 4, 5, "A", make_stt_ang),
    ("si-w02-stt-grf", 3, 3, "A", make_stt_grf),
    ("si-w02-stt-peg", 3, 4, "A", make_stt_peg),
    ("si-w02-stt-knt", 3, 5, "A", make_stt_knt),
    ("si-w02-stt-owl", 2, 3, "A", make_stt_owl),
    ("si-w02-stt-phx", 3, 4, "A", make_stt_phx),
    ("si-w02-stt-hrp", 2, 4, "A", make_stt_hrp),
    ("si-w02-stt-wng", 3, 3, "A", make_stt_wng),
    ("si-w02-stt-drg", 3, 4, "A", make_stt_drg),
    ("si-w02-stt-bst", 2, 3, "A", make_stt_bst),
]


# ---------------------------------------------------------------------------
# Strict Validation & 4x QA Preview Sheet
# ---------------------------------------------------------------------------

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


def build_preview_4x(batch_title: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 340, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 10), batch_title, fill=(235, 244, 255, 255))

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(62, 82, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 122, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(104, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 216, 255))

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

    verify_against_catalog("si02_b02", generated)
    build_preview_4x(
        "SI02 Celeste Sanctuary Ruins - Batch si02_b02 Winged Seraph, Griffin, Pegasus & Guardian Statues (4x QA)",
        generated,
    )
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
