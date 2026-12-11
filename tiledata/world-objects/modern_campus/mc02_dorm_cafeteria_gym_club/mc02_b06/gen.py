#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b06.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b06
Title: 피트니스·웨이트실 러닝머신·벤치프레스·덤벨랙 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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
# 1. mc-w02-fit-trd (3x2 = 48x32, Class B)
# Modern dark-slate commercial treadmill with running belt, handrails, and lit incline display.
# ---------------------------------------------------------------------------
def make_fit_trd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    as_ = R["asphalt"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    gr = R["green"]
    wh = R["white"]
    sh = as_[0]

    # Rear handrail & upright post (3/4 back-left depth)
    c.line(10, 7, 13, 17, ku[2])
    c.line(11, 7, 14, 17, ku[3])
    c.hline(12, 22, 9, ku[2])
    c.vline(22, 9, 13, ku[2])

    # Running deck 3/4 horizontal top plane (x=10..44, y=15..24)
    c.rect(10, 15, 44, 25, ku[2])
    # Top side foot-rails (back y=15..16, front y=23..24)
    c.hline(11, 43, 15, ku[4])
    c.hline(11, 43, 16, ku[3])
    c.hline(11, 43, 23, ku[4])
    c.hline(11, 43, 24, ku[3])
    # Yellow caution grip dots along foot-rails
    for gx in range(18, 42, 5):
        c.px(gx, 15, yl[3])
        c.px(gx, 23, yl[4])

    # Textured charcoal running belt surface (x=15..42, y=17..22)
    c.rect(15, 17, 42, 22, as_[1])
    c.hline(16, 41, 17, as_[2])
    for bx in range(18, 41, 4):
        c.vline(bx, 18, 21, as_[2])
    # Subtle white belt direction chevron markers
    for cx_m in (23, 33):
        c.px(cx_m, 19, ku[5])
        c.px(cx_m + 1, 18, ku[5])
        c.px(cx_m + 1, 20, ku[5])

    # Front motor hood housing (3/4 rounded slate shroud at left of deck, x=5..16, y=15..25)
    c.rect(5, 16, 16, 25, st[2])
    c.rect(6, 15, 15, 19, st[4])
    c.hline(6, 15, 15, st[5])
    # Louver vents on motor cover
    for vy in (20, 22, 24):
        c.hline(7, 13, vy, ku[1])
    c.hline(14, 15, 21, rd[3])  # brand badge

    # Deck front chassis skirt & rear roller end-cap (y=25..27)
    c.rect(6, 25, 44, 27, ku[1])
    c.hline(7, 43, 25, st[3])
    c.rect(42, 23, 44, 26, ku[2])
    c.px(43, 24, rd[3])  # rear roller tension cap
    # Rubber floor feet
    c.rect(7, 28, 10, 28, ku[2])
    c.rect(39, 28, 42, 28, ku[2])

    # Front upright mast & ergonomic handrail (x=6..21)
    c.line(7, 8, 9, 23, ku[2])
    c.line(8, 8, 10, 23, st[4])
    c.line(9, 8, 11, 23, ku[3])
    # Front horizontal handrail with pulse grip silver pads
    c.hline(9, 20, 13, st[4])
    c.hline(9, 20, 14, ku[2])
    c.hline(14, 17, 13, st[6])  # heart-rate metal sensor
    c.vline(20, 13, 16, ku[2])

    # Angled upper digital console head (x=4..15, y=3..9)
    c.poly([(4, 6), (12, 2), (16, 5), (9, 9)], ku[2])
    c.poly([(5, 6), (12, 3), (15, 5), (9, 8)], ku[1])
    c.line(4, 6, 12, 2, st[5])
    # Water bottle tucked in console tray
    c.rect(13, 7, 14, 9, tl[3])
    c.px(13, 6, wh[5])

    c.outline_silhouette(ku[0], 2, 1, 46, 29)
    c.shadow_under(7, 45, 28, 29, sh)

    # Lit incline/speed LED matrix & red safety stop key drawn AFTER outline
    c.px(7, 6, tl[5])
    c.px(8, 5, tl[4])
    c.px(9, 5, gr[4])
    c.px(10, 4, gr[5])
    c.px(11, 4, tl[5])
    c.px(12, 4, wh[6])
    c.px(9, 7, rd[4])  # glowing red safety stop button

    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-fit-bnc (3x2 = 48x32, Class B)
# Black padded weight-lifting bench with steel upright rack holding a loaded barbell with red plates.
# ---------------------------------------------------------------------------
def make_fit_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Wide rear steel base skid & twin upright posts (x=13..15 and x=32..34, y=3..22)
    c.hline(10, 37, 21, ku[2])
    c.hline(10, 37, 22, ku[1])
    for ux in (13, 32):
        c.rect(ux, 4, ux + 2, 22, ku[2])
        c.vline(ux, 4, 21, st[4])
        # J-cup bar catches
        c.px(ux - 1, 9, ku[3])
        c.px(ux + 3, 9, ku[1])

    # Spare small weight plates stored on lower side pegs
    for sx, dir_x in ((10, -1), (36, 1)):
        c.hline(sx, sx + 2, 16, st[4])
        c.rect(sx, 14, sx + 1, 18, ku[2])
        c.vline(sx if dir_x < 0 else sx + 1, 15, 17, rd[2])

    # Loaded Chrome Olympic Barbell spanning x=3..44 at y=7..8
    c.hline(3, 44, 7, st[6])
    c.hline(3, 44, 8, st[3])
    c.hline(16, 31, 7, wh[5])  # center knurling sheen

    # Left & Right stacked Olympic red + charcoal bumper weight plates
    # Left stack (x=5..11, y=2..13)
    c.rect(9, 2, 11, 13, mp[1])
    c.vline(9, 3, 12, rd[3])
    c.vline(10, 2, 13, rd[4])
    c.rect(6, 3, 8, 12, ku[2])
    c.vline(6, 4, 11, ku[4])
    c.rect(4, 5, 5, 10, rd[2])
    c.px(3, 7, st[6])  # chrome spring collar

    # Right stack (x=36..42, y=2..13)
    c.rect(36, 2, 38, 13, mp[1])
    c.vline(36, 3, 12, rd[4])
    c.vline(37, 2, 13, rd[2])
    c.rect(39, 3, 41, 12, ku[1])
    c.vline(39, 4, 11, ku[3])
    c.rect(42, 5, 43, 10, rd[2])
    c.px(44, 7, st[5])

    # Forward-extending 3/4 Black Padded Bench (x=19..28, y=11..28)
    # Steel spine & front T-stabilizer leg
    c.rect(22, 22, 25, 28, st[3])
    c.hline(18, 29, 28, ku[2])
    c.hline(19, 28, 27, st[4])
    # Rubber end caps on T-foot
    c.rect(17, 27, 18, 29, ku[1])
    c.rect(29, 27, 30, 29, ku[1])

    # 3/4 Top Cushion Plane (head pad y=11..19, gap y=20, seat pad y=21..25)
    c.rect(19, 11, 28, 19, ku[2])
    c.rect(20, 11, 27, 18, ku[3])
    c.hline(20, 26, 11, ku[4])
    c.vline(20, 11, 18, ku[4])
    # Crimson double-stitching trim along pad edges
    c.vline(20, 12, 17, rd[2])
    c.vline(27, 12, 17, mp[2])

    # Front seat pad + 2px front thickness face
    c.rect(18, 20, 29, 24, ku[3])
    c.hline(19, 28, 20, ku[4])
    c.rect(18, 25, 29, 26, ku[1])
    c.hline(19, 28, 24, rd[2])

    c.outline_silhouette(ku[0], 1, 1, 46, 30)
    c.shadow_under(11, 38, 22, 23, sh)
    c.shadow_under(18, 31, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-fit-dmb (3x2 = 48x32, Class B)
# Two-tier heavy steel gym rack neatly lined with graduated pairs of charcoal hex dumbbells.
# ---------------------------------------------------------------------------
def make_fit_dmb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Angled A-frame dark steel side legs (left x=4..7, right x=40..43, y=8..28)
    for lx in (4, 40):
        c.poly([(lx + 1, 8), (lx + 3, 8), (lx + 4, 28), (lx, 28)], ku[2])
        c.vline(lx + 1, 9, 27, st[3])
        c.rect(lx - 1, 27, lx + 4, 28, ku[1])  # rubber floor boot

    # Upper & lower 3/4 angled steel tray shelves
    # Upper shelf: y=9..14, Lower shelf: y=18..23
    for sy in (9, 18):
        c.rect(6, sy, 41, sy + 4, ku[2])
        c.hline(6, sy, 41, st[4])
        c.hline(6, sy + 4, 41, ku[1])
        c.hline(6, sy + 3, 41, st[2])

    # Graduated charcoal hex dumbbells resting in 3/4 orientation (back head + chrome handle + front head)
    # Upper row: 6 dumbbells (3 pairs: light teal, medium yellow, medium-heavy blue)
    upper_specs = [
        (9, 1, tl[3]), (13, 1, tl[3]),
        (19, 2, yl[3]), (24, 2, yl[3]),
        (31, 2, bl[3]), (36, 2, bl[3]),
    ]
    for dx, rad, tag_col in upper_specs:
        # Back hex weight head
        c.rect(dx - rad, 7, dx + rad, 9, ku[3])
        c.hline(dx - rad + 1, dx + rad - 1, 7, ku[5])
        # Knurled chrome grip bar
        c.vline(dx, 9, 11, st[6])
        c.px(dx - 1, 10, st[4])
        # Front hex weight head
        c.rect(dx - rad, 11, dx + rad, 13, ku[1])
        c.hline(dx - rad, dx + rad, 11, ku[4])
        c.px(dx, 12, tag_col)

    # Lower row: 5 larger heavy hex dumbbells
    lower_specs = [
        (10, 2, rd[3]), (16, 2, rd[3]),
        (23, 2, rd[4]), (30, 3, wh[4]), (37, 3, wh[4]),
    ]
    for dx, rad, tag_col in lower_specs:
        c.rect(dx - rad, 16, dx + rad, 18, ku[3])
        c.hline(dx - rad + 1, dx + rad - 1, 16, ku[5])
        c.vline(dx, 18, 20, st[6])
        c.vline(dx + 1, 18, 20, st[4])
        c.rect(dx - rad, 20, dx + rad, 23, ku[1])
        c.hline(dx - rad, dx + rad, 20, ku[4])
        c.px(dx, 21, tag_col)

    c.outline_silhouette(ku[0], 2, 5, 45, 29)
    c.shadow_under(5, 45, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-fit-bik (2x2 = 32x32, Class B)
# Sleek indoor stationary spin exercise bike with weighted silver flywheel and red accents.
# ---------------------------------------------------------------------------
def make_fit_bik() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Front & rear horizontal steel stabilizer feet (3/4 depth bars at y=25..28)
    c.rect(5, 26, 12, 28, ku[2])
    c.hline(6, 11, 26, st[4])
    c.rect(18, 26, 27, 28, ku[2])
    c.hline(19, 26, 26, st[4])
    # Main bottom connecting rail
    c.hline(8, 23, 26, ku[1])

    # Heavy weighted gleaming silver flywheel on front-right (cx=22.5, cy=19.5, r=5.2)
    c.ellipse(22.5, 19.5, 5.2, 5.2, st[3])
    c.ellipse(22.5, 19.5, 4.2, 4.2, st[5])
    c.ellipse_ring(22.5, 19.5, 4.8, 4.8, st[2], steps=32)
    # Specular sheen arc on flywheel
    c.line(20, 16, 22, 16, wh[6])
    c.line(19, 17, 20, 19, wh[5])
    # Red flywheel center hub
    c.rect(22, 19, 23, 20, rd[3])

    # Frame down-tube, seat-post & handlebar stem
    c.line(8, 12, 13, 25, ku[2])
    c.line(9, 12, 14, 25, st[4])
    c.line(14, 21, 20, 10, ku[2])
    c.line(15, 21, 21, 10, rd[3])  # sporty crimson frame stripe
    c.line(10, 16, 19, 15, ku[3])

    # Crimson belt-drive chain guard shroud (x=12..21, y=18..23)
    c.poly([(12, 19), (20, 18), (21, 21), (13, 23)], mp[2])
    c.hline(13, 19, 19, rd[3])
    c.hline(13, 18, 20, rd[4])
    # Crank arm & toe-cage pedal
    c.rect(13, 20, 15, 22, ku[1])
    c.line(14, 21, 14, 25, st[5])
    c.hline(13, 16, 25, ku[3])

    # Red emergency brake / resistance dial knob on top tube (x=16..17, y=13..14)
    c.rect(16, 12, 17, 14, rd[3])
    c.px(16, 12, rd[5])

    # Racing saddle on left (3/4 top cushion plane, x=5..11, y=10..12)
    c.rect(5, 10, 11, 12, ku[2])
    c.hline(6, 10, 10, ku[4])
    c.px(6, 11, rd[3])

    # Multi-grip bullhorn aero handlebars + water bottle on right (x=18..26, y=4..10)
    c.vline(20, 7, 11, st[4])
    c.hline(18, 24, 6, ku[3])
    c.hline(18, 25, 7, ku[2])
    c.vline(25, 4, 7, ku[3])
    c.px(25, 4, ku[5])
    # Small console display & teal sport bottle
    c.rect(21, 4, 23, 5, ku[1])
    c.rect(18, 10, 19, 12, tl[4])

    c.outline_silhouette(ku[0], 3, 2, 29, 29)
    c.shadow_under(6, 28, 28, 29, sh)
    c.px(22, 4, tl[5])  # tiny LCD speed readout after outline
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-fit-sqt (3x3 = 48x48, Class B)
# Heavy dark-steel gym power rack cage with pull-up bar, safety pins, and side weight-plate pegs.
# ---------------------------------------------------------------------------
def make_fit_sqt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Floor base skids connecting front & back uprights in 3/4 depth
    c.line(8, 42, 13, 36, ku[2])
    c.line(9, 42, 14, 36, st[3])
    c.line(38, 42, 33, 36, ku[2])
    c.line(39, 42, 34, 36, st[3])
    c.hline(13, 34, 36, ku[2])  # rear floor crossmember

    # Rear two steel uprights (x=12..14, x=33..35, y=4..36)
    for rx in (12, 33):
        c.rect(rx, 4, rx + 2, 36, ku[1])
        c.vline(rx + 1, 5, 35, ku[2])

    # Top 3/4 cage rectangular header frame (y=4..9)
    c.hline(12, 35, 4, ku[3])
    c.hline(12, 35, 5, ku[1])
    c.line(8, 8, 12, 4, ku[3])
    c.line(9, 8, 13, 4, st[4])
    c.line(39, 8, 35, 4, ku[3])
    c.line(38, 8, 34, 4, st[3])

    # Safety spotter bars inside cage (front-to-back + side view, y=26..29)
    c.line(10, 29, 13, 25, st[4])
    c.line(37, 29, 34, 25, st[4])
    c.hline(14, 33, 25, ku[2])  # rear barbell rack bar

    # Side weight-plate storage horns on lower posts (y=31..39)
    # Left spare blue + charcoal plates
    c.rect(4, 31, 7, 38, bl[2])
    c.vline(4, 32, 37, bl[4])
    c.rect(6, 33, 8, 37, ku[2])
    # Right spare red + charcoal plates
    c.rect(40, 31, 43, 38, mp[2])
    c.vline(42, 32, 37, rd[3])
    c.rect(39, 33, 41, 37, ku[2])

    # Front two heavy uprights with silver Westside pin-hole numbering (x=8..10, x=37..39, y=8..43)
    for fx in (8, 37):
        c.rect(fx, 8, fx + 2, 43, ku[2])
        c.vline(fx, 8, 42, st[3])
        for hy in range(12, 40, 3):
            c.px(fx + 1, hy, st[5])
        # Bolted floor footplate
        c.rect(fx - 1, 42, fx + 3, 43, ku[3])

    # Front multi-grip crimson pull-up bar header (x=10..37, y=8..10)
    c.rect(10, 8, 37, 9, ku[3])
    c.hline(10, 37, 8, st[4])
    c.hline(15, 32, 10, rd[3])
    c.vline(19, 8, 11, rd[4])
    c.vline(28, 8, 11, rd[4])

    # Loaded Olympic Barbell racked across front J-cups at y=19..20 (x=2..45)
    c.rect(7, 20, 10, 21, rd[3])  # red J-cup liners
    c.rect(37, 20, 40, 21, rd[3])
    c.hline(2, 45, 19, st[6])
    c.hline(2, 45, 20, st[3])
    c.hline(18, 29, 19, wh[5])
    # Heavy Olympic plates on barbell ends (x=3..7 and x=40..44, y=14..25)
    c.rect(5, 14, 7, 25, mp[2])
    c.vline(5, 15, 24, rd[4])
    c.rect(3, 15, 4, 24, bl[3])
    c.rect(40, 14, 42, 25, mp[2])
    c.vline(40, 15, 24, rd[3])
    c.rect(43, 15, 44, 24, bl[2])

    c.outline_silhouette(ku[0], 1, 2, 46, 45)
    c.shadow_under(7, 42, 43, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-fit-bag (2x3 = 32x48, Class B)
# Heavy crimson-leather punching bag suspended from a sturdy black steel freestanding frame.
# ---------------------------------------------------------------------------
def make_fit_bag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy V-shaped black steel floor stabilizer legs (y=38..44)
    c.line(6, 41, 24, 38, ku[2])
    c.line(6, 42, 24, 39, st[3])
    c.line(6, 42, 25, 44, ku[2])
    c.line(6, 41, 25, 43, st[4])
    # Sandbag weight counterbalance plates on base
    c.ellipse(10.5, 40.5, 4.2, 2.0, ku[3])
    c.ellipse(10.5, 39.8, 3.8, 1.6, ku[4])
    c.rect(23, 37, 26, 39, ku[1])
    c.rect(24, 43, 27, 45, ku[1])

    # Sturdy vertical steel support mast on left (x=5..8, y=4..42)
    c.rect(5, 4, 7, 42, ku[2])
    c.vline(5, 4, 41, st[4])
    # Diagonal steel gusset brace at top-left
    c.line(7, 11, 14, 5, ku[3])
    c.line(7, 12, 15, 5, ku[1])

    # Overhead cantilever boom extending over center-right (x=5..20, y=3..5)
    c.rect(5, 3, 20, 5, ku[2])
    c.hline(5, 20, 3, st[4])

    # Chrome swivel eye & 4 hanging chains (y=6..12, converging from x=18)
    c.vline(18, 6, 7, st[6])
    c.line(18, 7, 14, 12, st[5])
    c.line(18, 7, 16, 12, st[6])
    c.line(18, 7, 20, 12, st[4])
    c.line(18, 7, 22, 12, st[3])

    # Cylindrical Heavy Crimson Leather Punching Bag (x=13..23, y=12..37)
    # Main cylinder body with 3/4 radial lighting (top-left bright red -> right deep burgundy)
    c.rect(13, 13, 23, 36, mp[2])
    c.rect(14, 13, 18, 36, rd[2])
    c.vline(15, 14, 35, rd[3])
    c.vline(16, 14, 35, rd[4])
    c.vline(22, 14, 35, mp[1])
    c.vline(23, 14, 35, mp[0])
    # Rounded bottom cap
    c.ellipse(18.0, 36.0, 5.2, 2.0, mp[1])
    c.ellipse(17.5, 35.5, 4.5, 1.5, rd[2])

    # 3/4 Elliptical top leather cap of bag (cx=18.0, cy=13.0, rx=5.2, ry=2.0)
    c.ellipse(18.0, 13.0, 5.2, 2.0, rd[2])
    c.ellipse(17.6, 12.8, 4.0, 1.3, rd[4])

    # Black nylon reinforcement webbing bands & white gym logo badge
    for by in (15, 26, 33):
        c.hline(13, 23, by, ku[1])
        c.hline(14, 18, by, ku[3])
    # Crisp white pro-boxing label patch on upper front
    c.rect(16, 18, 20, 21, ku[1])
    c.rect(17, 19, 19, 20, wh[5])

    c.outline_silhouette(ku[0], 3, 1, 29, 46)
    c.shadow_under(6, 28, 44, 46, sh)
    c.shadow_ellipse(18.5, 41.5, 5.0, 1.8, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-fit-yog (2x2 = 32x32, Class B)
# Gym fitness accessory rack holding rolled teal yoga mats, an inflatable blue balance ball, and kettlebells.
# ---------------------------------------------------------------------------
def make_fit_yog() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Steel organizer rack frame (x=4..27, y=10..28)
    c.rect(4, 12, 5, 28, ku[2])
    c.vline(4, 12, 27, st[4])
    c.rect(26, 10, 27, 28, ku[2])
    c.vline(26, 10, 27, st[3])
    c.vline(17, 11, 27, ku[2])  # center divider upright

    # Lower kettlebell shelf (3/4 plane at y=22..26)
    c.rect(5, 23, 26, 26, ku[2])
    c.hline(5, 26, 23, st[4])
    c.hline(5, 26, 26, ku[1])

    # Upper hoop ring on left holding large inflatable royal-blue Swiss balance ball (cx=10.8, cy=11.0, r=5.6)
    c.hline(5, 17, 14, st[4])
    c.ellipse(10.8, 10.5, 5.6, 5.5, bl[2])
    c.ellipse(10.2, 9.8, 4.4, 4.3, bl[3])
    c.ellipse(9.4, 8.8, 2.8, 2.6, bl[4])
    # Concentric anti-burst rib arcs & specular highlight
    c.ellipse_ring(10.8, 10.5, 4.5, 2.4, bl[4], steps=28)
    c.px(8, 7, wh[6])
    c.px(9, 7, bl[5])

    # Right vertical wire bin holding 3 rolled yoga mats (teal, mint, coral-pink) showing 3/4 spiral ends
    mats = [
        (19, 6, tl, 18),
        (22, 5, pk, 18),
        (24, 7, tl, 18),
    ]
    for mx, top_y, ramp, bot_y in mats:
        c.rect(mx, top_y + 1, mx + 2, bot_y, ramp[2])
        c.vline(mx, top_y + 1, bot_y, ramp[4])
        # Spiral rolled top face
        c.hline(mx, mx + 2, top_y, ramp[5])
        c.px(mx + 1, top_y + 1, ramp[1])
    # Wire basket retaining bars across yoga mats
    c.hline(17, 26, 12, st[5])
    c.hline(17, 26, 17, st[4])

    # Three competition kettlebells + foam roller on bottom shelf (y=18..25)
    kbs = [
        (8, yl[3]),
        (13, tl[4]),
        (21, rd[3]),
    ]
    for kx, band_col in kbs:
        # Handle loop
        c.hline(kx - 1, kx + 1, 19, ku[4])
        c.px(kx - 1, 20, ku[3])
        c.px(kx + 1, 20, ku[2])
        # Spherical iron body + color weight band
        c.rect(kx - 1, 21, kx + 1, 24, ku[2])
        c.hline(kx - 1, kx + 1, 22, band_col)
        c.px(kx - 1, 21, st[5])

    c.outline_silhouette(ku[0], 2, 3, 29, 29)
    c.shadow_under(5, 28, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-fit-row (3x2 = 48x32, Class B)
# Long low-profile indoor rowing ergometer machine with spoked flywheel housing and sliding seat.
# ---------------------------------------------------------------------------
def make_fit_row() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Front & rear floor support legs (left caster leg x=6..15, rear A-leg x=39..44)
    c.poly([(11, 20), (14, 20), (10, 27), (6, 27)], ku[2])
    c.hline(5, 13, 27, ku[3])
    c.px(5, 27, ku[4])  # front caster wheel
    c.poly([(39, 19), (42, 19), (44, 27), (40, 27)], ku[2])
    c.hline(39, 44, 27, ku[1])

    # Sleek angled/horizontal aluminum monorail slide beam (x=15..43, y=18..21)
    c.rect(15, 18, 43, 21, st[4])
    c.hline(15, 43, 18, st[6])
    c.hline(15, 43, 19, ku[2])  # stainless slide track groove
    c.hline(15, 43, 21, ku[2])

    # Angled footrest pedals & blue heel straps at x=18..21, y=16..23
    c.poly([(18, 16), (21, 16), (20, 23), (17, 23)], ku[2])
    c.hline(18, 20, 18, tl[3])
    c.hline(17, 20, 21, tl[3])
    # Docked rower handle + nickel chain leading to flywheel
    c.hline(14, 21, 14, st[5])
    c.vline(21, 12, 16, ku[4])
    c.px(21, 12, tl[4])

    # Contoured black ergonomic sliding seat carriage (x=28..34, y=15..18)
    c.rect(28, 15, 34, 17, ku[2])
    c.hline(29, 33, 15, ku[4])
    c.rect(29, 18, 33, 20, ku[1])

    # Iconic round flywheel fan cage on left (cx=10.5, cy=14.5, r=6.0)
    c.ellipse(10.5, 14.5, 6.0, 6.0, ku[2])
    c.ellipse_ring(10.5, 14.5, 5.8, 5.8, tl[3], steps=36)  # Concept-style teal rim accent
    c.ellipse(10.5, 14.5, 4.6, 4.6, ku[1])
    # Radial silver fan spokes & center hub
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)):
        c.line(10, 14, 10 + dx, 14 + dy, st[4])
    c.rect(10, 14, 11, 15, st[6])

    # Pivoting PM5 digital monitor arm rising at x=15..19, y=4..11
    c.line(14, 12, 16, 7, ku[3])
    c.rect(15, 3, 20, 8, ku[2])
    c.rect(16, 4, 19, 7, ku[1])

    c.outline_silhouette(ku[0], 3, 2, 46, 29)
    c.shadow_under(6, 15, 28, 29, sh)
    c.shadow_under(16, 43, 23, 24, sh)
    c.shadow_under(39, 45, 28, 29, sh)

    # Lit PM5 backlit pace screen drawn AFTER outline
    c.rect(16, 4, 19, 6, tl[5])
    c.px(17, 4, wh[6])
    c.px(18, 5, tl[3])
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-fit-mir (3x3 = 48x48, Class B, hang=True)
# Tall frameless beveled gymnasium wall mirror reflecting crisp light highlights.
# ---------------------------------------------------------------------------
def make_fit_mir() -> Canvas:
    c = Canvas(3, 3)  # 48x48, wall-hung (NO ground shadow)
    st = R["steel"]
    gl = R["glass"]
    tl = R["tile"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]

    # Brushed-aluminum J-channel top & bottom wall mounting rails (x=3..44, y=4..5 and y=42..43)
    c.rect(3, 4, 44, 5, st[4])
    c.hline(3, 44, 4, st[6])
    c.rect(3, 42, 44, 43, st[3])
    c.hline(3, 44, 43, st[2])

    # Three tall seamless beveled gym mirror panels (x=3..16, x=17..30, x=31..44, y=6..41)
    panels = [(3, 16), (17, 30), (31, 44)]
    for px0, px1 in panels:
        # Base reflective cool glass field with subtle vertical studio gradient
        c.rect(px0, 6, px1, 27, gl[4])
        c.rect(px0, 6, px1, 13, gl[5])
        c.rect(px0, 28, px1, 41, tl[4])  # reflected gym wainscot/mat horizon
        c.hline(px0, px1, 28, tl[5])

        # Reflected ceiling LED light fixture strips near top of mirror
        c.hline(px0 + 3, px1 - 3, 9, cw[5])
        c.hline(px0 + 4, px1 - 4, 10, wh[6])

        # Beveled glass perimeter edge highlights (frameless polished bevel)
        c.hline(px0, px1, 6, gl[6])
        c.vline(px0, 6, 41, cw[4])
        c.vline(px1, 6, 41, gl[2])
        c.hline(px0, px1, 41, tl[2])

    # Crisp diagonal specular glass reflection bands sweeping across panels
    for sx, sy, length in ((6, 22, 8), (8, 23, 8), (19, 26, 10), (21, 27, 10), (34, 19, 8)):
        for i in range(length):
            c.px(sx + i, sy - i, gl[6])
            if i % 2 == 0:
                c.px(sx + i, sy - i - 1, wh[6])

    # Chrome safety mirror clips on top & bottom rails
    for cx_clip in (9, 23, 38):
        c.rect(cx_clip, 4, cx_clip + 1, 6, wh[5])
        c.rect(cx_clip, 41, cx_clip + 1, 43, st[5])

    # Soft cool steel/glass contour (wall-mounted, zero floor cast shadow)
    c.outline_silhouette(tl[1], 2, 3, 45, 44)
    # Subtle 1px right wall contact shadow
    c.vline(45, 5, 44, ku[1])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-fit-mat (3x2 = 48x32, Class B, decal=True)
# Flat interlocking speckled charcoal rubber shock-absorbing weight-room floor mat.
# ---------------------------------------------------------------------------
def make_fit_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32, flat walkable floor decal (NO cast shadow, low-contrast interior)
    tm = R["tarmac"]
    as_ = R["asphalt"]
    ku = R["kuro"]
    bl = R["blue"]
    st = R["steel"]
    yl = R["yellow"]

    # Flat beveled rubber transition ramp border (x=2..45, y=2..29)
    c.rect(2, 2, 45, 29, as_[1])
    c.rect(3, 3, 44, 28, tm[1])
    c.hline(3, 44, 3, tm[3])
    c.vline(3, 3, 28, tm[2])

    # Subtle corner safety bevel markers (muted yellow so never jarring)
    for cx0, cy0 in ((3, 3), (42, 3), (3, 27), (42, 27)):
        c.hline(cx0, cx0 + 2, cy0, yl[2])

    # Interior charcoal rubber mat field (x=4..43, y=4..27)
    c.rect(4, 4, 43, 27, tm[1])

    # Low-contrast 2px-clustered rubber texture + sparse blue/grey EPDM gym rubber flecks
    for y in range(4, 28):
        for x in range(4, 44):
            h = (x * 17 + y * 31 + (x // 2) * 7) % 29
            if h in (0, 1):
                c.px(x, y, tm[2])
            elif h == 7:
                c.px(x, y, bl[2])  # subtle recycled blue EPDM fleck
            elif h == 13:
                c.px(x, y, st[2])  # subtle grey EPDM fleck

    # Interlocking puzzle-tooth seams dividing 3x2 rubber tiles (x=17, x=30, y=15)
    for sx in (17, 30):
        for y in range(4, 28):
            off = 1 if ((y // 3) % 2 == 0) else -1
            c.px(sx + off, y, as_[1])
            if y % 3 == 0:
                c.hline(sx - 1, sx + 1, y, as_[1])
    for x in range(4, 44):
        off = 1 if ((x // 3) % 2 == 0) else -1
        c.px(x, 15 + off, as_[1])
        if x % 3 == 0:
            c.vline(x, 14, 16, as_[1])

    # Crisp outer hem line (asphalt[0], flat on floor)
    c.frame(2, 2, 45, 29, ku[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-fit-trd", 3, 2, "Class B", make_fit_trd),
    ("mc-w02-fit-bnc", 3, 2, "Class B", make_fit_bnc),
    ("mc-w02-fit-dmb", 3, 2, "Class B", make_fit_dmb),
    ("mc-w02-fit-bik", 2, 2, "Class B", make_fit_bik),
    ("mc-w02-fit-sqt", 3, 3, "Class B", make_fit_sqt),
    ("mc-w02-fit-bag", 2, 3, "Class B", make_fit_bag),
    ("mc-w02-fit-yog", 2, 2, "Class B", make_fit_yog),
    ("mc-w02-fit-row", 3, 2, "Class B", make_fit_row),
    ("mc-w02-fit-mir", 3, 3, "Class B (hang)", make_fit_mir),
    ("mc-w02-fit-mat", 3, 2, "Class B (decal)", make_fit_mat),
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
    cell_w, cell_h = 360, 390
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b06 Fitness & Weight Room (4x QA | fable-city.json)",
        fill=(235, 238, 245, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 31, 42, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 272
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 59, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 42, 56, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 176, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc02_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
