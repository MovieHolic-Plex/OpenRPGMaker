#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b01.

Slug: si01_airship_dock_skyport / Batch: si01_b01
Title: 비공정 계류 탑·에테르 연료 펌프·선착장 현문·풍향계 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left sunlit light)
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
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
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. si-w01-dck-mst (3x5 = 48x80, Class A)
# Tall riveted brass-and-cedar airship mooring mast with glowing cyan docking beacon and wind vane.
# ---------------------------------------------------------------------------
def make_dck_mst() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    wh = R["white"]
    st = R["stone"]
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    sl = R["steel"]
    kr = R["kuro"]

    # Heavy octagonal marble-and-stone anchor plinth (x=6..41, y=58..75)
    # 3/4 top deck (y=58..64, 7px deep) + front masonry face (y=65..75)
    c.chamfer_rect(7, 58, 40, 65, 3, wh[4])
    c.chamfer_rect(8, 59, 39, 63, 2, wh[5])
    c.hline(10, 37, 58, wh[6])
    c.hline(8, 39, 64, wh[6])  # bright front edge highlight
    # Front elevation of plinth
    c.rect(7, 65, 40, 74, st[2])
    c.hline(7, 40, 65, st[1])  # 1px overhang shadow
    c.rect(8, 66, 23, 73, wh[2])
    c.rect(24, 66, 39, 73, wh[1])
    for gx in (15, 24, 32):
        c.vline(gx, 66, 74, st[1])
    # Brass corner anchor plates on plinth
    for bx in (8, 36):
        c.rect(bx, 61, bx + 3, 63, og[3])
        c.px(bx + 1, 61, yl[5])
        c.rect(bx, 66, bx + 3, 73, og[2])
        c.vline(bx + 1, 67, 72, og[4])

    # Diagonal riveted brass buttress struts anchoring mast to plinth
    c.thick_line(11, 61, 18, 38, 1, ch[3])
    c.line(10, 61, 17, 38, og[4])
    c.thick_line(36, 61, 29, 38, 1, ch[2])
    c.line(35, 61, 28, 38, og[3])
    # Cross truss bracing bars between struts
    c.hline(15, 32, 47, sl[3])
    c.hline(15, 32, 48, sl[1])
    c.hline(13, 34, 54, sl[3])
    c.hline(13, 34, 55, sl[1])

    # Central cedar-and-brass tapered mast column (y=19..62)
    c.rect(18, 36, 29, 62, wd[2])
    c.rect(19, 36, 25, 61, cd[4])
    c.rect(26, 36, 28, 61, cd[2])
    c.vline(20, 36, 61, cd[5])
    # Upper narrower cedar mast shaft (y=19..36)
    c.rect(19, 19, 28, 36, wd[2])
    c.rect(20, 19, 25, 35, cd[4])
    c.rect(26, 19, 27, 35, cd[2])
    c.vline(21, 19, 35, cd[5])

    # Service iron ladder climbing left flank of mast
    c.vline(16, 22, 60, sl[2])
    c.vline(18, 22, 60, sl[3])
    for ry in range(25, 60, 4):
        c.hline(16, 18, ry, sl[5])

    # Riveted brass structural bands & central 3/4 elliptical mooring lock-collar (y=32..37)
    for by in (25, 43, 51, 59):
        c.rect(18, by, 29, by + 2, og[2])
        c.hline(18, 26, by, og[4])
        c.px(20, by + 1, yl[5])
        c.px(27, by + 1, og[1])

    # Mid-mast 3/4 elliptical airship bow-mooring ring collar (y=32..37)
    c.ellipse(23.5, 34.5, 8.5, 3.2, og[2])
    c.ellipse(23.5, 34.0, 7.5, 2.4, og[4])
    c.ellipse(23.5, 34.0, 4.5, 1.4, cd[3])
    c.hline(18, 28, 32, yl[4])
    # Side mooring shackles
    c.ellipse_ring(14, 35, 2.0, 2.0, sl[5], 24)
    c.ellipse_ring(33, 35, 2.0, 2.0, sl[4], 24)

    # Upper 3/4 crow's-nest docking gallery platform (x=12..35, y=15..22)
    c.ellipse(23.5, 19.5, 11.5, 3.8, og[1])
    c.ellipse(23.5, 18.5, 11.5, 3.5, og[3])
    c.ellipse(23.5, 18.2, 9.8, 2.6, cd[4])  # visible 3/4 wooden gallery floor
    # Brass gallery guardrail posts & top ring
    for px_x in (13, 17, 23, 29, 34):
        c.vline(px_x, 14, 18, og[3])
    c.ellipse_ring(23.5, 14.5, 11.5, 3.2, og[4], 64)

    # Crown cyan aether docking beacon lantern (x=19..28, y=7..16)
    c.rect(20, 9, 27, 16, gl[2])
    c.rect(21, 9, 26, 15, tl[3])
    # Brass beacon base & domed 3/4 lantern cap
    c.ellipse(23.5, 16.5, 4.8, 1.8, og[3])
    c.ellipse(23.5, 8.5, 5.2, 2.2, og[3])
    c.ellipse(23.5, 8.0, 4.0, 1.5, og[4])
    # Vertical brass lantern cage ribs
    c.vline(20, 9, 16, og[2])
    c.vline(27, 9, 16, og[1])

    # Top wind-vane mast & directional arrow + azure tailfin (y=2..7)
    c.vline(23, 2, 7, og[3])
    c.vline(24, 3, 7, og[2])

    c.outline_silhouette(kr[0], 4, 1, 43, 76)
    c.shadow_under(9, 42, 75, 77, R["asphalt"][1])

    # Post-outline gleaming highlights: wind-vane gold arrow & glowing cyan beacon heart
    c.hline(17, 30, 4, og[4])
    c.px(16, 4, yl[5])
    c.px(17, 3, yl[5])
    c.px(17, 5, og[3])
    # Azure feathered wind-vane tailfin on right
    c.rect(27, 2, 31, 5, bl[4])
    c.hline(28, 31, 2, bl[5])
    c.hline(28, 31, 5, bl[2])
    c.px(23, 1, yl[5])

    # Brilliant cyan-white beacon glow core
    c.rect(21, 10, 26, 15, tl[4])
    c.rect(22, 10, 25, 14, tl[5])
    c.rect(22, 11, 24, 13, gl[6])
    c.px(22, 11, wh[6])
    c.px(23, 11, wh[6])
    c.px(22, 12, wh[6])
    # Gold specular glints on gallery & collar
    c.hline(17, 28, 13, yl[5])
    c.px(19, 32, yl[5])
    c.px(20, 32, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-dck-pmp (2x3 = 32x48, Class A)
# Brass pressurized aether fuel dispenser cradling a glowing teal crystal cylinder and flexible hose.
# ---------------------------------------------------------------------------
def make_dck_pmp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    sl = R["steel"]
    rd = R["red"]
    kr = R["kuro"]

    # Heavy bolted stone & steel dock pedestal (x=4..24, y=35..44)
    # 5px 3/4 top deck (y=35..39) + front elevation (y=40..44)
    c.chamfer_rect(4, 35, 24, 39, 1, st[4])
    c.hline(5, 23, 35, st[5])
    c.hline(5, 23, 39, wh[5])  # front edge highlight
    c.rect(4, 40, 24, 44, st[2])
    c.hline(4, 24, 40, st[1])
    c.rect(5, 41, 14, 43, st[3])
    c.px(6, 37, sl[5])
    c.px(22, 37, sl[5])

    # Lower brass manifold pump cabinet (x=6..22, y=27..37)
    # Visible rim shoulder + paneled brass front
    c.rect(6, 27, 22, 37, ch[2])
    c.rect(7, 27, 21, 29, og[4])  # 3/4 shoulder ledge
    c.rect(7, 30, 15, 36, og[3])
    c.rect(16, 30, 21, 36, ch[4])
    # Red emergency shutoff handwheel on front panel
    c.ellipse(12, 33, 2.5, 2.5, rd[2])
    c.ellipse(12, 33, 1.6, 1.6, rd[4])

    # Central glowing teal aether crystal cylinder (x=8..20, y=13..27)
    c.rect(8, 13, 20, 27, gl[2])
    c.rect(9, 13, 19, 26, tl[3])
    c.rect(10, 14, 16, 26, tl[4])
    # Brass corner guard pillars flanking the crystal tank
    c.vline(8, 13, 27, og[3])
    c.vline(9, 13, 27, og[4])
    c.vline(19, 13, 27, ch[3])
    c.vline(20, 13, 27, ch[2])
    # Mid brass clamp ring
    c.hline(8, 20, 20, og[3])
    c.hline(9, 17, 20, og[4])

    # Upper brass pressure dome & 3/4 cap (x=6..22, y=5..14)
    # 5px 3/4 elliptical brass top dome (y=5..9) + dial housing (y=10..13)
    c.rect(7, 8, 21, 13, og[2])
    c.rect(8, 9, 17, 13, og[3])
    c.ellipse(14.0, 7.5, 7.2, 2.8, og[3])
    c.ellipse(13.5, 7.0, 5.8, 2.0, og[4])
    # Circular pressure dial gauge on upper front
    c.ellipse(14.0, 11.0, 2.6, 2.2, wh[5])
    c.px(14, 11, rd[3])
    c.px(15, 10, rd[4])

    # Flexible braided pressure hose looped on right hook (x=22..28, y=18..38)
    c.rect(22, 19, 24, 21, og[3])  # brass hose hook
    c.vline(25, 20, 35, kr[2])
    c.vline(26, 21, 36, sl[3])
    c.vline(23, 30, 36, kr[2])
    c.hline(23, 26, 36, kr[2])
    c.hline(24, 25, 37, sl[2])
    # Gleaming brass fueling nozzle holstered at x=23..25, y=22..28
    c.rect(23, 23, 25, 27, og[4])
    c.vline(24, 18, 22, sl[5])  # nozzle spout tip

    c.outline_silhouette(kr[0], 2, 3, 29, 45)
    c.shadow_under(5, 27, 45, 46, R["asphalt"][1])

    # Post-outline glowing teal-cyan crystal core & gold speculars
    c.rect(11, 15, 15, 19, tl[5])
    c.rect(11, 21, 15, 25, tl[5])
    c.vline(12, 15, 18, gl[6])
    c.vline(12, 21, 24, gl[6])
    c.px(12, 15, wh[6])
    c.px(13, 17, wh[6])
    c.px(12, 22, wh[6])
    c.px(14, 24, wh[6])
    # Brass dome & red wheel highlights
    c.hline(11, 16, 6, yl[5])
    c.px(12, 32, rd[5])
    c.px(24, 24, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-dck-gnk (4x2 = 64x32, Class B)
# Railed cedar airship boarding gangplank edged with brass hinges and safety lanterns.
# ---------------------------------------------------------------------------
def make_dck_gnk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    st = R["straw"]
    kr = R["kuro"]

    # Back handrail stanchions & top rail (y=4..12)
    c.hline(6, 57, 4, fw[4])
    c.hline(6, 57, 5, wd[3])
    for px_x in (7, 19, 31, 43, 56):
        c.rect(px_x, 4, px_x + 1, 12, ch[3])
        c.px(px_x, 3, og[4])  # brass finial ball
    # Back rope safety line between stanchions
    for seg_x in (9, 21, 33, 45):
        c.hline(seg_x, seg_x + 9, 8, st[3])
        c.hline(seg_x + 2, seg_x + 7, 9, st[4])

    # Wide 3/4 cedar boarding plank deck (x=4..59, y=11..21 -> 11px deep top plane!)
    c.rect(4, 11, 59, 21, fw[3])
    c.hline(5, 58, 11, cd[5])
    c.hline(5, 58, 12, fw[4])
    # Horizontal plank seams
    c.hline(6, 57, 15, wd[3])
    c.hline(6, 57, 18, wd[3])
    c.hline(5, 58, 21, cd[6])  # bright front edge highlight of deck
    # Anti-slip transverse cedar cleats across deck
    for cx in range(11, 55, 6):
        c.vline(cx, 12, 20, fw[5])
        c.vline(cx + 1, 12, 20, wd[2])

    # Heavy brass hinge & grappling plates at left (x=2..6) and right (x=57..61) ramps
    for hx in (2, 57):
        c.rect(hx, 12, hx + 4, 21, og[2])
        c.rect(hx + 1, 13, hx + 3, 20, og[4])
        c.px(hx + 2, 14, yl[5])
        c.px(hx + 2, 18, yl[5])
        # Iron mooring hook tabs
        c.px(hx, 15, sl[4])
        c.px(hx, 19, sl[4])

    # Front elevation side beam of gangplank (x=4..59, y=22..25)
    c.rect(4, 22, 59, 25, wd[2])
    c.hline(4, 59, 22, wd[1])  # eave shadow under deck lip
    c.hline(6, 57, 23, ch[4])
    # Riveted brass reinforcement binding along front girder
    for rx in range(9, 57, 6):
        c.px(rx, 24, og[4])

    # Foreground 3/4 handrail (offset downward y=10..22 to show true 3/4 depth!)
    for px_x in (7, 19, 31, 43, 56):
        c.rect(px_x, 11, px_x + 1, 22, og[2])
        c.vline(px_x, 11, 21, og[4])
    c.hline(6, 57, 11, fw[5])
    c.hline(6, 57, 12, wd[2])
    for seg_x in (9, 21, 33, 45):
        c.hline(seg_x, seg_x + 9, 16, st[4])
        c.hline(seg_x + 2, seg_x + 7, 17, st[5])

    # Twin glowing cyan safety lanterns mounted on outer front corner posts (x=6, 55)
    for lx in (5, 55):
        c.rect(lx, 7, lx + 3, 11, og[2])
        c.rect(lx + 1, 8, lx + 2, 10, tl[4])

    c.outline_silhouette(kr[0], 1, 2, 62, 26)
    c.shadow_under(4, 60, 27, 29, R["asphalt"][1])

    # Post-outline bright cyan lantern pips & gold brass finial highlights
    for lx in (5, 55):
        c.px(lx + 1, 8, wh[6])
        c.px(lx + 2, 9, tl[5])
        c.px(lx + 1, 7, yl[5])
    for px_x in (7, 19, 31, 43, 56):
        c.px(px_x, 10, yl[5])
        c.px(px_x, 3, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-dck-bol (2x2 = 32x32, Class B)
# Heavy marble-and-brass skyport mooring bollards wrapped with thick cream docking cables.
# ---------------------------------------------------------------------------
def make_dck_bol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sw = R["straw"]
    cr = R["cream"]
    sl = R["steel"]
    kr = R["kuro"]

    # Heavy carved white-marble kerb slab (x=3..28, y=17..27)
    # 6px 3/4 top surface (y=17..22) + 5px front fascia (y=23..27)
    c.chamfer_rect(3, 17, 28, 22, 1, wh[4])
    c.hline(4, 27, 17, wh[5])
    c.hline(4, 27, 22, wh[6])  # front edge highlight
    c.rect(3, 23, 28, 27, st[2])
    c.hline(3, 28, 23, st[1])
    c.rect(4, 24, 15, 26, wh[2])
    c.rect(16, 24, 27, 26, wh[1])
    c.vline(15, 24, 27, st[1])
    # Brass anchor bolts on marble top
    for bx in (5, 26):
        c.px(bx, 19, sl[5])
        c.px(bx, 20, sl[2])

    # Twin cylindrical brass-and-iron mooring bollards at cx=10 and cx=21
    for cx in (10, 21):
        # Flared iron base flange on marble top
        c.ellipse(cx, 19.5, 4.2, 1.8, sl[2])
        c.ellipse(cx, 19.0, 3.6, 1.4, sl[4])
        # Cylindrical bollard shaft (y=9..19)
        c.rect(cx - 3, 9, cx + 3, 19, ch[2])
        c.rect(cx - 2, 9, cx + 1, 19, og[3])
        c.vline(cx - 1, 9, 18, og[4])
        # Horizontal brass wing-horns projecting left & right at y=11..12
        c.rect(cx - 5, 11, cx + 5, 12, og[3])
        c.hline(cx - 5, cx + 4, 11, og[4])
        # 5px 3/4 elliptical domed brass cap (y=6..10)
        c.ellipse(cx, 8.2, 3.8, 2.3, og[3])
        c.ellipse(cx - 0.4, 7.8, 2.8, 1.6, og[4])

    # Thick braided cream docking cable figure-eight wrapped across both bollards
    c.thick_line(8, 15, 23, 13, 1, sw[3])
    c.line(8, 14, 23, 12, cr[5])
    c.thick_line(8, 13, 23, 16, 1, sw[4])
    c.line(9, 13, 22, 15, cr[6])
    # Rope wraps hugging each bollard waist
    for cx in (10, 21):
        c.hline(cx - 3, cx + 3, 14, cr[5])
        c.hline(cx - 3, cx + 3, 15, sw[3])
        c.hline(cx - 3, cx + 3, 16, cr[4])
    # Coiled hawser tail resting on foreground right deck & trailing off left
    c.line(4, 20, 8, 16, sw[4])
    c.line(4, 21, 8, 17, sw[2])
    c.ellipse(24.5, 20.5, 2.8, 1.4, sw[3])
    c.ellipse_ring(24.5, 20.2, 2.0, 1.0, cr[5], 20)

    c.outline_silhouette(kr[0], 1, 4, 30, 28)
    c.shadow_under(4, 29, 28, 29, R["asphalt"][1])

    # Post-outline gold speculars on domed bollard caps & horn tips
    for cx in (10, 21):
        c.hline(cx - 2, cx, 7, yl[5])
        c.px(cx - 5, 11, yl[5])
        c.px(cx + 4, 11, og[4])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-dck-wnd (2x4 = 32x64, Class A)
# Tall timber dock post flying a billowing sky-blue-and-white striped windsock and brass anemometer.
# ---------------------------------------------------------------------------
def make_dck_wnd() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    wh = R["white"]
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    bl = R["blue"]
    sl = R["steel"]
    kr = R["kuro"]

    # Sturdy stone-and-brass dock socket plinth at bottom-left (x=4..16, y=49..60)
    # 5px 3/4 stone cap (y=49..53) + front stone block (y=54..60)
    c.chamfer_rect(4, 49, 16, 53, 1, st[4])
    c.hline(5, 15, 49, st[5])
    c.hline(5, 15, 53, wh[5])
    c.rect(4, 54, 16, 60, st[2])
    c.hline(4, 16, 54, st[1])
    c.rect(5, 55, 10, 59, st[3])
    # Diagonal iron brace supporting timber post
    c.line(6, 51, 8, 43, sl[3])
    c.line(14, 51, 12, 43, sl[2])

    # Tall cedar timber mast post (x=8..12, y=8..51)
    c.rect(8, 8, 12, 51, wd[2])
    c.rect(9, 8, 11, 50, cd[4])
    c.vline(9, 8, 50, cd[5])
    # Brass reinforcement bands & small gauge box on post
    for by in (14, 24, 34, 45):
        c.hline(8, 12, by, og[3])
        c.px(9, by, yl[5])
    c.rect(7, 37, 13, 42, ch[3])
    c.rect(8, 38, 12, 41, og[4])
    c.px(10, 39, wh[6])  # tiny barometer dial

    # Top spinning 3-cup brass anemometer (x=5..15, y=3..8)
    c.vline(10, 3, 8, sl[4])
    c.hline(6, 14, 5, sl[4])
    c.ellipse(5.5, 5.0, 1.6, 1.4, og[4])
    c.ellipse(14.5, 5.0, 1.6, 1.4, og[3])
    c.ellipse(10.0, 3.5, 1.5, 1.2, og[4])

    # Brass swivel bracket & intake hoop at y=12..21
    c.hline(12, 15, 16, sl[4])
    c.line(14, 12, 15, 16, sl[3])
    c.line(14, 20, 15, 16, sl[3])
    c.ellipse_ring(15, 16.5, 1.4, 4.2, og[4], 32)

    # Billowing sky-blue and pearl-white striped windsock (x=15..29, y=12..24)
    # Tapered conical cloth body curving gently downward in breeze
    for dx in range(0, 15):
        x = 15 + dx
        sag = int(round(0.22 * dx + 0.4 * math.sin(dx * 0.55)))
        half_h = max(1.6, 4.2 - dx * 0.17)
        yc = 16.5 + sag
        y_top = int(round(yc - half_h))
        y_bot = int(round(yc + half_h))
        stripe_blue = ((dx // 3) % 2 == 0)
        for y in range(y_top, y_bot + 1):
            rel = (y - y_top) / max(1, (y_bot - y_top))
            if stripe_blue:
                col = bl[5] if rel < 0.28 else (bl[4] if rel < 0.72 else bl[2])
            else:
                col = wh[6] if rel < 0.28 else (wh[4] if rel < 0.72 else wh[2])
            c.px(x, y, col)

    # Fluttering twin tail ribbons at windsock tip (x=28..30)
    c.px(29, 18, bl[4])
    c.px(30, 18, bl[5])
    c.px(29, 21, wh[5])
    c.px(30, 22, wh[4])

    c.outline_silhouette(kr[0], 2, 1, 31, 61)
    c.shadow_under(5, 18, 61, 62, R["asphalt"][1])

    # Post-outline gleaming gold anemometer glints & crisp windsock top highlight
    c.px(5, 4, yl[5])
    c.px(10, 3, yl[5])
    c.px(14, 4, yl[5])
    c.px(15, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-dck-tkt (3x3 = 48x48, Class A)
# Ornate cream-and-blue wooden skyport ticket kiosk with arched window and schedule board.
# ---------------------------------------------------------------------------
def make_dck_tkt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cr = R["cream"]
    bl = R["blue"]
    nv = R["navy"]
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    gl = R["glass"]
    tl = R["teal"]
    st = R["stone"]
    kr = R["kuro"]

    # Stone foundation curb (x=6..41, y=40..44)
    c.rect(6, 40, 41, 44, st[2])
    c.hline(7, 40, 40, st[4])
    c.hline(6, 41, 44, st[1])

    # Main cream-and-azure wooden kiosk body (x=8..39, y=16..41)
    c.rect(8, 16, 39, 41, cr[4])
    c.rect(9, 17, 35, 40, wh[5])
    # Azure corner pilasters with gold trim
    for px_x in (8, 37):
        c.rect(px_x, 16, px_x + 2, 41, bl[3])
        c.vline(px_x + 1, 17, 40, bl[4])
    # Lower paneled sky-blue wainscot (y=33..40)
    c.rect(11, 34, 36, 40, bl[2])
    c.rect(12, 35, 23, 39, bl[3])
    c.rect(25, 35, 35, 39, bl[3])
    c.hline(12, 23, 35, bl[4])
    c.hline(25, 35, 35, bl[4])

    # Left-center arched brass-framed ticket teller window (x=12..24, y=19..31)
    c.rect(12, 21, 24, 31, og[3])
    c.ellipse(18.0, 21.5, 6.0, 3.2, og[3])
    c.rect(13, 22, 23, 30, gl[1])
    c.ellipse(18.0, 22.0, 5.0, 2.4, gl[2])
    # Warm lit interior clerk silhouette & glowing cyan desk lamp inside window
    c.rect(14, 23, 22, 29, gl[3])
    c.vline(15, 22, 26, gl[5])  # glass reflection streak
    c.rect(17, 27, 19, 30, og[4])  # brass ticket slot grille
    c.px(21, 26, tl[5])

    # Projecting 3/4 cedar ticket counter shelf under teller window (x=10..26, y=30..34)
    c.rect(10, 30, 26, 32, cd[5])  # 3px 3/4 top shelf
    c.hline(10, 26, 32, wh[6])
    c.hline(10, 26, 33, wd[2])  # shelf front edge
    c.px(13, 30, og[4])  # small brass service bell
    c.px(22, 30, yl[5])  # ticket stub stack

    # Right mounted navy-and-brass departure schedule board (x=27..36, y=20..31)
    c.rect(27, 20, 36, 31, og[2])
    c.rect(28, 21, 35, 30, nv[1])
    for sy in (23, 25, 27, 29):
        c.hline(29, 32, sy, yl[4])
        c.px(34, sy, tl[5])

    # True 3/4 pitched azure-and-gold roof canopy (x=5..42, y=5..17)
    # 9px deep 3/4 rectangular sloped roof top plane (y=6..14) + scalloped front awning valence (y=15..17)
    c.chamfer_rect(6, 6, 41, 14, 2, bl[3])
    c.chamfer_rect(7, 7, 40, 13, 1, bl[4])
    c.hline(9, 38, 6, bl[5])
    # Vertical roof seam ribs on 3/4 roof deck
    for rx in range(10, 40, 5):
        c.vline(rx, 7, 13, bl[2])
        c.vline(rx + 1, 7, 13, bl[5])
    # Gold cornice band & front scalloped blue-and-white valence
    c.hline(5, 42, 14, og[4])
    c.hline(5, 42, 15, og[2])
    for vx in range(6, 41, 4):
        col_v = wh[5] if ((vx // 4) % 2 == 0) else bl[4]
        c.rect(vx, 16, vx + 3, 17, col_v)
    c.hline(8, 39, 18, wd[1])  # eave shadow on kiosk wall

    # Brass winged ticket crest & finial crowning roof ridge (cx=23.5, y=3..7)
    c.rect(20, 4, 27, 6, og[3])
    c.hline(18, 29, 5, og[4])

    c.outline_silhouette(kr[0], 3, 2, 44, 45)
    c.shadow_under(7, 43, 45, 46, R["asphalt"][1])

    # Post-outline gold crest & cyan schedule highlights
    c.px(23, 3, yl[5])
    c.px(24, 3, yl[5])
    c.hline(19, 28, 5, yl[5])
    c.px(21, 26, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-dck-bcn (2x3 = 32x48, Class A)
# Brass harbour beacon stanchion pulsing with bright cyan aether guide light.
# ---------------------------------------------------------------------------
def make_dck_bcn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    sl = R["steel"]
    kr = R["kuro"]

    # Octagonal white-marble & iron dock base (x=6..25, y=34..44)
    # 5px 3/4 top deck (y=34..38) + front stone face (y=39..44)
    c.chamfer_rect(6, 34, 25, 38, 2, wh[4])
    c.hline(8, 23, 34, wh[5])
    c.hline(7, 24, 38, wh[6])
    c.rect(6, 39, 25, 44, st[2])
    c.hline(6, 25, 39, st[1])
    c.rect(7, 40, 15, 43, wh[2])
    c.rect(16, 40, 24, 43, wh[1])
    c.px(8, 36, og[4])
    c.px(23, 36, og[3])

    # Fluted brass stanchion column (x=11..20, y=20..36)
    c.ellipse(15.5, 35.5, 5.2, 2.0, ch[2])
    c.ellipse(15.5, 35.0, 4.6, 1.6, og[3])
    c.rect(12, 20, 19, 35, ch[2])
    c.rect(13, 20, 17, 35, og[3])
    c.vline(14, 20, 35, og[4])
    # Mid shaft brass collar & small glowing cyan power indicator
    c.rect(11, 27, 20, 29, og[2])
    c.hline(11, 18, 27, og[4])
    c.px(15, 31, tl[5])

    # Upper 3/4 brass lantern gallery deck (x=7..24, y=18..21)
    c.ellipse(15.5, 19.5, 8.2, 2.6, ch[2])
    c.ellipse(15.5, 18.8, 7.8, 2.2, og[4])

    # Fresnel crystal beacon drum (x=9..22, y=8..19)
    c.rect(9, 9, 22, 18, gl[2])
    c.rect(10, 9, 21, 18, tl[3])
    c.rect(11, 10, 19, 17, tl[4])
    # Brass protective cage bars around Fresnel lens
    c.vline(9, 9, 18, og[3])
    c.vline(22, 9, 18, ch[2])
    c.hline(9, 22, 13, og[3])

    # Domed 3/4 brass ventilator cap & finial (x=8..23, y=4..9)
    c.ellipse(15.5, 8.2, 7.5, 2.5, og[2])
    c.ellipse(15.5, 7.2, 6.2, 2.2, og[4])
    c.ellipse(15.0, 6.5, 4.0, 1.4, yl[4])
    c.vline(15, 3, 5, og[4])
    c.vline(16, 4, 5, ch[3])

    c.outline_silhouette(kr[0], 4, 2, 27, 45)
    c.shadow_under(7, 27, 45, 46, R["asphalt"][1])

    # Post-outline dazzling cyan Fresnel core & gold dome speculars
    c.rect(12, 10, 18, 12, tl[5])
    c.rect(12, 14, 18, 17, tl[5])
    c.rect(13, 11, 16, 12, gl[6])
    c.rect(13, 15, 16, 16, gl[6])
    c.px(14, 11, wh[6])
    c.px(15, 11, wh[6])
    c.px(14, 15, wh[6])
    c.px(15, 31, wh[6])
    c.px(15, 2, yl[5])
    c.hline(12, 16, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-dck-lgg (3x2 = 48x32, Class B)
# Brass-railed skyport luggage trolley loaded with leather suitcases and labeled parcels.
# ---------------------------------------------------------------------------
def make_dck_lgg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    br = R["brick"]
    bl = R["blue"]
    wh = R["white"]
    pk = R["pink"]
    sl = R["steel"]
    kr = R["kuro"]

    # Back recessed caster wheels (y=22..26)
    for wx in (13, 37):
        c.ellipse(wx, 24.0, 2.4, 2.2, kr[1])
        c.px(wx, 24, og[2])

    # 3/4 slatted cedar trolley bed (x=7..41, y=18..23 -> 6px top plane + 2px brass bumper)
    c.chamfer_rect(7, 18, 41, 22, 1, cd[4])
    c.hline(8, 40, 18, cd[5])
    c.hline(7, 41, 22, yl[4])  # gleaming brass bumper edge
    c.rect(7, 23, 41, 24, og[2])

    # Left tall arched brass push-handle bar (x=5..10, y=5..22)
    c.vline(6, 7, 22, og[3])
    c.vline(7, 7, 22, og[4])
    c.vline(10, 6, 18, ch[3])
    c.hline(7, 10, 5, og[4])
    c.hline(7, 10, 11, og[3])

    # Right low brass retaining end-rail (x=39..42, y=11..22)
    c.vline(40, 12, 22, og[3])
    c.vline(41, 12, 22, ch[2])
    c.hline(38, 41, 11, og[4])

    # Luggage 1: Upright russet-mahogany leather steamer trunk (x=10..22, y=8..21)
    # 4px 3/4 top lid (y=8..11) + front face (y=12..21)
    c.rect(10, 8, 22, 11, br[5])
    c.hline(11, 21, 8, br[6])
    c.hline(10, 22, 11, ak[6])
    c.rect(10, 12, 22, 21, br[3])
    c.rect(11, 13, 18, 20, br[4])
    # Leather belts & brass corner brackets on trunk
    for sx in (13, 19):
        c.vline(sx, 8, 21, wd[1])
        c.px(sx, 15, yl[5])  # brass buckle
    c.px(10, 12, og[4])
    c.px(22, 12, og[4])
    # Sky-blue skyport destination label pasted on trunk
    c.rect(15, 14, 17, 16, bl[4])
    c.px(15, 14, wh[6])

    # Luggage 2: Wide honey-leather suitcase on right (x=23..38, y=14..21)
    c.rect(23, 14, 38, 17, ch[6])  # 4px 3/4 top
    c.hline(24, 37, 14, ch[7])
    c.rect(23, 18, 38, 21, ch[4])
    c.hline(23, 38, 18, ch[3])
    c.px(27, 19, yl[5])
    c.px(34, 19, yl[5])

    # Luggage 3: Striped sky-blue & cream round hatbox perched atop suitcase (cx=30, y=7..15)
    c.ellipse(30.0, 12.0, 5.2, 3.0, wh[3])
    c.rect(25, 9, 35, 13, wh[4])
    for hx in (26, 29, 32, 34):
        c.vline(hx, 9, 13, bl[4])
    # 4px 3/4 elliptical hatbox lid (y=7..10) tied with pink parcel ribbon
    c.ellipse(30.0, 8.8, 5.5, 2.2, wh[5])
    c.ellipse(29.8, 8.5, 4.5, 1.6, wh[6])
    c.hline(25, 35, 9, pk[3])
    c.vline(30, 7, 14, pk[3])

    # Foreground spoked brass caster wheels (cx=11, 35, y=24..28)
    for wx in (11, 35):
        c.ellipse(wx, 26.0, 2.8, 2.6, kr[2])
        c.ellipse(wx, 26.0, 1.6, 1.5, og[4])

    c.outline_silhouette(kr[0], 4, 3, 43, 29)
    c.shadow_under(7, 42, 28, 30, R["asphalt"][1])

    # Post-outline highlights on brass handle, ribbon bow & buckles
    c.hline(7, 9, 5, yl[5])
    c.px(29, 7, pk[5])
    c.px(31, 7, pk[5])
    c.px(11, 26, yl[5])
    c.px(35, 26, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-dck-anc (2x2 = 32x32, Class B)
# Heavy forged iron-and-brass sky-anchor coiled beside thick anchor chain on deck.
# ---------------------------------------------------------------------------
def make_dck_anc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]

    # Low 3/4 timber-and-iron anchor deck cradle pad (x=4..27, y=17..26)
    # 6px 3/4 top deck (y=17..22) + 4px front timber beam (y=23..26)
    c.chamfer_rect(4, 17, 27, 22, 1, cd[4])
    c.hline(5, 26, 17, cd[5])
    c.hline(8, 23, 19, wd[3])
    c.hline(5, 26, 22, cd[6])
    c.rect(4, 23, 27, 26, wd[2])
    c.hline(4, 27, 23, wd[1])
    c.rect(5, 24, 8, 25, og[3])
    c.rect(23, 24, 26, 25, og[3])

    # Heavy forged steel-and-brass winged sky-anchor resting across cradle
    # Top brass shackle ring (cx=18, cy=6)
    c.ellipse_ring(18.0, 6.0, 2.6, 2.2, og[4], 32)
    c.ellipse_ring(18.0, 6.5, 2.6, 2.2, ch[3], 32)
    # Brass crossbar stock (x=10..26, y=9..11) with ball caps
    c.rect(11, 9, 25, 11, ch[3])
    c.hline(11, 25, 9, og[4])
    c.ellipse(10.5, 10.0, 1.6, 1.6, og[4])
    c.ellipse(25.5, 10.0, 1.6, 1.6, og[3])

    # Thick forged steel anchor shank tilting slightly forward-left (18,8 -> 15,21)
    c.thick_line(18, 8, 15, 21, 1, sl[3])
    c.line(17, 8, 14, 21, sl[5])
    c.line(19, 8, 16, 21, sl[1])

    # Sweeping twin curved anchor flukes & crown (x=7..25, y=16..23)
    c.thick_line(8, 17, 15, 22, 1, sl[3])
    c.thick_line(15, 22, 24, 18, 1, sl[3])
    c.line(8, 16, 15, 21, sl[5])
    c.line(15, 21, 24, 17, sl[4])
    # Gleaming brass winged fluke tips
    c.poly([(6, 15), (10, 15), (8, 19)], og[4])
    c.poly([(22, 16), (26, 16), (24, 20)], og[3])

    # Coiled heavy forged anchor chain links heaped at front-left (x=4..16, y=19..28)
    chain_centers = [(6, 22), (9, 23), (12, 24), (8, 26), (11, 27), (14, 26)]
    for lx, ly in chain_centers:
        c.ellipse(lx, ly, 2.2, 1.5, sl[1])
        c.ellipse_ring(lx, ly - 0.3, 1.8, 1.1, sl[4], 16)

    c.outline_silhouette(kr[0], 2, 2, 29, 29)
    c.shadow_under(5, 28, 28, 30, R["asphalt"][1])

    # Post-outline metallic highlights on shackle, stock balls, fluke wings & chain
    c.px(17, 4, yl[5])
    c.px(10, 9, yl[5])
    c.px(25, 9, yl[4])
    c.px(7, 15, yl[5])
    c.px(24, 16, yl[4])
    c.px(9, 22, sl[6])
    c.px(11, 26, sl[6])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-dck-sgn (3x3 = 48x48, Class A)
# Arched skyport flight-departure noticeboard framed in blue-and-gold trim.
# ---------------------------------------------------------------------------
def make_dck_sgn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    st = R["stone"]
    cd = R["cedar"]
    wd = R["wood"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    gr = R["green"]
    kr = R["kuro"]

    # Twin carved white-marble post plinths + connecting stone display step (y=35..44)
    # Central kerb step (x=12..35, y=37..43) with 4px 3/4 top surface
    c.rect(12, 37, 35, 40, wh[3])
    c.hline(12, 35, 40, wh[5])
    c.rect(12, 41, 35, 43, st[2])
    # Left & right tall 3/4 marble post bases (x=6..13 and x=34..41, y=35..44)
    for bx in (6, 34):
        c.chamfer_rect(bx, 35, bx + 7, 39, 1, wh[4])
        c.hline(bx + 1, bx + 6, 35, wh[5])
        c.hline(bx + 1, bx + 6, 39, wh[6])
        c.rect(bx, 40, bx + 7, 44, st[2])
        c.hline(bx, bx + 7, 40, st[1])
        c.rect(bx + 1, 41, bx + 4, 43, wh[2])

    # Twin cedar-and-brass upright support pillars (x=8..11 and x=36..39, y=11..36)
    for px_x in (8, 36):
        c.rect(px_x, 11, px_x + 3, 36, wd[2])
        c.rect(px_x + 1, 11, px_x + 2, 35, cd[4])
        c.hline(px_x, px_x + 3, 22, og[3])
        c.hline(px_x, px_x + 3, 33, og[3])

    # Ornate brass-framed flight departure board (x=11..36, y=12..34)
    c.rect(11, 12, 36, 34, og[2])
    c.frame(12, 13, 35, 33, og[4])
    c.rect(13, 14, 34, 32, nv[0])
    # Azure header banner bar inside board
    c.rect(13, 14, 34, 17, bl[3])
    c.hline(14, 33, 15, wh[5])
    # Four crisp horizontal flight-departure split-flap rows
    row_specs = [
        (19, yl[4], tl[5]),
        (22, wh[5], gr[4]),
        (25, wh[4], tl[5]),
        (28, yl[3], og[4]),
    ]
    for ry, txt_col, status_col in row_specs:
        c.rect(14, ry, 23, ry + 1, nv[2])
        c.hline(15, 21, ry, txt_col)      # destination name flaps
        c.hline(25, 29, ry, wh[5])        # departure time digits
        c.rect(31, ry, 32, ry + 1, status_col)  # glowing status indicator

    # Overhanging 3/4 arched azure-and-gold canopy hood (x=5..42, y=4..13)
    # 7px 3/4 top sloped roof plane (y=5..11) + gold front arch cornice (y=11..13)
    c.chamfer_rect(5, 5, 42, 11, 2, bl[3])
    c.chamfer_rect(7, 6, 40, 10, 2, bl[4])
    c.hline(10, 37, 5, bl[5])
    for rx in range(11, 39, 6):
        c.vline(rx, 6, 10, bl[2])
        c.vline(rx + 1, 6, 10, bl[5])
    c.hline(5, 42, 11, og[4])
    c.hline(6, 41, 12, ch[3])

    # Central brass winged clock medallion on arch brow (cx=23.5, cy=10)
    c.hline(17, 30, 10, og[4])
    c.ellipse(23.5, 10.0, 3.2, 2.8, og[3])
    c.ellipse(23.5, 10.0, 2.0, 1.8, wh[5])
    c.px(23, 9, bl[2])
    c.px(24, 10, bl[2])
    # Gilded post finials at left & right roof corners
    for fx in (8, 38):
        c.vline(fx, 3, 5, og[4])

    # Twin small brass uplight lanterns on lower stone shelf
    for lx in (17, 29):
        c.rect(lx, 35, lx + 2, 37, og[3])
        c.px(lx + 1, 36, tl[5])

    c.outline_silhouette(kr[0], 3, 1, 44, 45)
    c.shadow_under(6, 43, 45, 46, R["asphalt"][1])

    # Post-outline bright gold finials & cyan status pips
    c.px(8, 3, yl[5])
    c.px(38, 3, yl[5])
    c.hline(18, 20, 9, yl[5])
    c.hline(27, 29, 9, yl[5])
    c.px(31, 19, wh[6])
    c.px(31, 25, wh[6])
    c.px(18, 36, wh[6])
    c.px(30, 36, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-dck-mst", 3, 5, "Class A", make_dck_mst),
    ("si-w01-dck-pmp", 2, 3, "Class A", make_dck_pmp),
    ("si-w01-dck-gnk", 4, 2, "Class B", make_dck_gnk),
    ("si-w01-dck-bol", 2, 2, "Class B", make_dck_bol),
    ("si-w01-dck-wnd", 2, 4, "Class A", make_dck_wnd),
    ("si-w01-dck-tkt", 3, 3, "Class A", make_dck_tkt),
    ("si-w01-dck-bcn", 2, 3, "Class A", make_dck_bcn),
    ("si-w01-dck-lgg", 3, 2, "Class B", make_dck_lgg),
    ("si-w01-dck-anc", 2, 2, "Class B", make_dck_anc),
    ("si-w01-dck-sgn", 3, 3, "Class A", make_dck_sgn),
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
    cell_w, cell_h = 340, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Sky Island Airship Dock - Batch si01_b01 Mooring Mast & Dockside Gear (4x QA | sky-island.json)",
        fill=(235, 244, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 36, 54, 255),
            outline=(66, 88, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 74, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 94, 122, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 94, 122, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 68, 255), outline=(112, 140, 176, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(238, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 216, 255))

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

    verify_against_catalog("si01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
