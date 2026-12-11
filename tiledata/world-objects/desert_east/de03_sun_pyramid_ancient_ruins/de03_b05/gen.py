#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b05.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b05
Title: 태양광 반사 거울 장치·스카라브 봉인판·고대 함정·레버 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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


def draw_sandstone_plinth(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 5) -> None:
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    c.rect(x0, y0, x1, y0 + top_h - 1, cr[4])
    c.hline(x0, x1 - 1, y0, cr[5])
    c.vline(x0, y0, y0 + top_h - 1, cr[5])
    c.hline(x0, x1, y0 + top_h - 1, cr[6])
    fy0 = y0 + top_h
    if fy0 <= y1:
        c.hline(x0, x1, fy0, cd[2])
    if fy0 + 1 <= y1:
        for y in range(fy0 + 1, y1 + 1):
            for x in range(x0, x1 + 1):
                if x <= x0 + 1:
                    col = cr[4]
                elif x >= x1 - 1:
                    col = cd[2]
                else:
                    col = cr[3] if y < y1 - 1 else cd[3]
                c.px(x, y, col)
        c.hline(x0, x1, y1, ch[2])


# ---------------------------------------------------------------------------
# 1. de-w03-pzl-mir (2x3 = 32x48, Class A)
# Pivoting antique bronze solar mirror disc mounted on a geared sandstone pedestal.
# ---------------------------------------------------------------------------
def make_pzl_mir() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Carved sandstone turntable base block (x=5..26, y=34..44, 5px 3/4 top plane)
    draw_sandstone_plinth(c, 5, 34, 26, 44, top_h=5)
    # Toothed antique-bronze azimuth rotation gear ring resting on pedestal top (y=32..36)
    c.ellipse(15.5, 34.8, 7.6, 2.5, ch[3])
    c.ellipse(15.5, 34.0, 7.2, 2.2, yl[3])
    for gx in range(9, 23, 2):
        c.px(gx, 35, yl[5] if gx < 17 else og[3])
    # Side bronze worm-gear handwheel on right of pedestal (x=25..28, y=30..35)
    c.rect(24, 32, 26, 33, ch[3])
    c.vline(27, 30, 35, yl[4])
    c.px(27, 30, yl[5])

    # Heavy U-shaped bronze trunnion yoke arms rising from gear turntable (y=14..33)
    c.rect(14, 28, 17, 34, yl[3])
    c.vline(15, 28, 33, yl[4])
    # Curved yoke cradle arms embracing mirror left & right pivots (x=5..26, y=14..29)
    c.thick_line(14, 28, 6, 23, 1, yl[4])
    c.vline(5, 14, 23, yl[5])
    c.vline(6, 14, 23, yl[3])
    c.thick_line(17, 28, 25, 23, 1, og[3])
    c.vline(25, 14, 23, yl[4])
    c.vline(26, 14, 23, ch[3])

    # Pivoting Ornate Bronze-and-Gold Solar Mirror Disc tilted slightly upward in 3/4 view (cx=15.5, cy=14.5)
    # Sun-ray points around golden mirror bezel
    for ray_x, ray_y in ((15, 2), (16, 2), (8, 5), (23, 5), (7, 22), (24, 22)):
        c.px(ray_x, ray_y, yl[5] if ray_x <= 16 else yl[4])
    # Thick 3D golden mirror rim (back bronze thickness offset +1px right/down)
    c.ellipse(16.2, 15.0, 8.8, 10.2, og[3])
    c.ellipse(15.5, 14.5, 8.6, 10.0, yl[4])
    c.ellipse_ring(15.5, 14.5, 8.2, 9.5, yl[5])

    # Polished Reflective Solar-Gold & Cyan-Sheen Mirror Face (rx=6.8, ry=8.0)
    for y in range(6, 23):
        for x in range(8, 24):
            dx = (x - 15.5) / 6.8
            dy = (y - 14.5) / 8.0
            if dx * dx + dy * dy <= 1.0:
                diag = (x - 15.5) + (y - 14.5) * 0.85
                if -2.2 <= diag <= 0.6:
                    col = cr[6]  # brilliant diagonal reflected sunbeam!
                elif -4.5 <= diag <= 2.6:
                    col = yl[5]
                elif diag < -4.5:
                    col = gl[6]  # bright sky reflection in upper-left
                elif diag < 5.5:
                    col = yl[4]
                else:
                    col = og[4]
                c.px(x, y, col)

    # Pivot trunnion pins locking mirror into yoke arms
    c.rect(4, 14, 7, 16, yl[5])
    c.rect(24, 14, 27, 16, yl[4])

    c.outline_silhouette(ch[1], 2, 1, 29, 45)
    c.shadow_under(6, 27, 45, 46, ink[0])

    # Glowing turquoise scarab crest at top of mirror bezel & pedestal glyph AFTER outlining
    c.rect(15, 4, 16, 5, tl[5])
    c.px(15, 4, gl[6])
    c.rect(15, 40, 16, 41, tl[4])
    c.px(14, 41, yl[5])
    c.px(17, 41, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-pzl-lvr (2x2 = 32x32, Class B)
# Heavy carved sandstone floor mechanism housing a gilded bronze pull-lever.
# ---------------------------------------------------------------------------
def make_pzl_lvr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    ink = R["ink"]

    # Heavy carved sandstone floor mechanism housing (x=4..27, y=13..28, 6px 3/4 top deck y=13..18)
    draw_sandstone_plinth(c, 4, 13, 27, 28, top_h=6)
    # Bronze corner reinforcement brackets on 3/4 top deck
    for bx in (5, 25):
        c.rect(bx, 14, bx + 1, 17, yl[3])

    # Recessed dark mechanical lever track slot on 3/4 top deck (x=9..22, y=15..17)
    c.frame(8, 14, 23, 18, yl[3])
    c.rect(9, 15, 22, 17, ink[0])
    # Bronze ratchet gear wheel peeking partway out of the dark slot!
    c.ellipse(15.5, 16.0, 3.8, 1.8, og[3])
    c.hline(13, 18, 15, yl[4])

    # Angled Gilded-Bronze Pull-Lever Shaft thrown rightward (from (15,16) up to (23,4))
    c.line(14, 16, 22, 5, yl[5])
    c.line(15, 16, 23, 5, yl[4])
    c.line(16, 16, 24, 5, og[3])
    # Ornate Golden & Turquoise Scarab T-Handle at lever tip (x=20..26, y=3..7)
    c.chamfer_rect(20, 3, 26, 7, 1, yl[4])
    c.hline(21, 25, 3, yl[5])

    c.outline_silhouette(ch[1], 2, 1, 29, 29)
    c.shadow_under(5, 28, 29, 30, ink[0])

    # Glowing turquoise scarab gem in lever handle & front housing indicator glyphs AFTER outlining
    c.rect(22, 4, 24, 5, tl[5])
    c.px(22, 4, cr[6])
    # Front housing indicator: unlit left glyph vs glowing active right turquoise-gold scarab!
    c.rect(9, 22, 10, 23, cd[2])
    c.rect(15, 22, 16, 24, yl[5])
    c.px(14, 23, tl[4])
    c.px(17, 23, tl[4])
    c.rect(21, 22, 22, 23, tl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-pzl-pad (2x2 = 32x32, Class B, decal: true)
# Slightly raised square carved sandstone pressure switch plate inlaid with gold sun.
# ---------------------------------------------------------------------------
def make_pzl_pad() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]

    # Walkable floor socket rim (`decal: true` -> flush sandstone border x=2..29, y=2..29)
    c.chamfer_rect(2, 2, 29, 29, 1, cd[3])
    c.rect(3, 3, 28, 28, cr[3])
    c.hline(3, 27, 3, cr[4])
    # Stone mortar joints on outer floor collar
    for m in (10, 21):
        c.vline(m, 3, 5, cd[4])
        c.vline(m, 26, 28, cd[4])
        c.hline(3, 5, m, cd[4])
        c.hline(26, 28, m, cd[4])

    # 1-2px recessed dark mechanical switch gap surrounding depressible central plate! (x=5..26, y=5..26)
    c.rect(5, 5, 26, 26, ch[1])

    # Slightly raised square Sandstone Pressure Plate (x=6..25, y=4..24; 1px front step thickness at y=24..25!)
    c.rect(6, 4, 25, 23, cr[4])
    c.hline(6, 24, 4, cr[5])
    c.vline(6, 4, 23, cr[5])
    c.hline(6, 25, 23, cr[5])  # crisp front bevel lip
    c.hline(6, 25, 24, cd[3])  # 1px vertical switch plate edge above dark gap y=25-26

    # Four corner bronze pressure rivets
    for rx, ry in ((8, 6), (23, 6), (8, 21), (23, 21)):
        c.rect(rx, ry, rx + 1, ry + 1, yl[3])
        c.px(rx, ry, yl[4])

    # Inlaid Sacred Sun-and-Crescent-Moon Emblem in center of plate (cx=15.5, cy=13.5, r=6)
    c.ellipse_ring(15.5, 13.5, 6.2, 6.0, cd[3])
    # Left/Center Radiant Gold Sun Disk + Rays
    c.ellipse(14.5, 13.5, 3.2, 3.0, og[4])
    c.ellipse(14.3, 13.3, 2.2, 2.0, yl[5])
    for ray_dx, ray_dy in ((-5, 0), (-4, -3), (-4, 3), (0, -5), (0, 5)):
        c.px(15 + ray_dx, 13 + ray_dy, yl[4])
    # Right Crescent Turquoise-Silver Moon embracing the solar orb (x=17..21, y=9..18)
    for ang_deg in range(-75, 76, 12):
        rad = math.radians(ang_deg)
        mx = int(round(16.2 + 4.5 * math.cos(rad)))
        my = int(round(13.5 + 4.5 * math.sin(rad)))
        c.px(mx, my, tl[5])
        c.px(mx - 1, my, gl[5])
    c.px(14, 13, cr[6])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-pzl-spk (2x2 = 32x32, Class B, decal: true)
# Slotted desert temple floor tile bristling with sharp bronze-tipped mechanical spikes.
# ---------------------------------------------------------------------------
def make_pzl_spk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    ink = R["ink"]

    # Slotted desert temple sandstone floor slab (`decal: true`, x=2..29, y=2..29)
    c.chamfer_rect(2, 2, 29, 29, 1, cd[2])
    for y in range(3, 29):
        for x in range(3, 29):
            col = cr[4] if ((x // 8 + y // 8) % 2 == 0) else sw[4]
            c.px(x, y, col)
    c.frame(3, 3, 28, 28, cd[4])
    c.hline(4, 27, 4, cr[5])
    # Mitred stone tile grooves & drifted sand dust at bottom-right corner
    c.hline(4, 27, 15, cd[4])
    c.vline(15, 4, 27, cd[4])
    c.poly([(22, 28), (28, 23), (28, 28)], cd[5])

    # 3x3 Grid of 9 Dark Slotted Mechanical Apertures bristling with Sharp Bronze Spikes!
    # Note: top row spikes rise slightly above slab edge in 3/4 view (y=3..27)
    for sy in (10, 18, 26):
        for sx in (8, 16, 24):
            # Dark bronze-collared floor slot around spike base
            c.hline(sx - 2, sx + 2, sy, ch[2])
            c.hline(sx - 1, sx + 1, sy, ink[0])
            c.hline(sx - 1, sx + 1, sy - 1, ink[0])
            # Conical razor-sharp 3/4 bronze-tipped spike jutting 6px upward (sy - 6 .. sy - 1)
            c.vline(sx - 1, sy - 3, sy - 1, yl[4])
            c.vline(sx, sy - 5, sy - 1, yl[5])
            c.vline(sx + 1, sy - 3, sy - 1, og[3])
            c.px(sx, sy - 6, cr[6])  # glinting needle tip!
            # Tiny cast spike shadow to bottom-right on stone tile
            if sx + 2 <= 27 and sy <= 27:
                c.px(sx + 2, sy - 1, cd[3])
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-pzl-sel (3x3 = 48x48, Class B, decal: true)
# Concentric rotating sandstone puzzle rings engraved with glowing turquoise glyphs.
# ---------------------------------------------------------------------------
def make_pzl_sel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]

    # Flush square sandstone housing slab (`decal: true`, x=2..45, y=2..45)
    c.chamfer_rect(2, 2, 45, 45, 2, cd[2])
    c.chamfer_rect(3, 3, 44, 44, 2, cr[3])
    c.frame(4, 4, 43, 43, cd[4])
    # Corner sandstone spandrel carvings
    for cx_c, cy_c in ((7, 7), (40, 7), (7, 40), (40, 40)):
        c.rect(cx_c - 1, cy_c - 1, cx_c + 1, cy_c + 1, yl[3])
        c.px(cx_c, cy_c, tl[4])

    # Concentric Rotating Sandstone & Bronze Puzzle Dial Rings centered at (23.5, 23.5)
    cx, cy = 23.5, 23.5
    for y in range(4, 44):
        for x in range(4, 44):
            r = math.hypot(x - cx, y - cy)
            ang = math.atan2(y - cy, x - cx)
            if r <= 20.2:
                if 19.3 < r <= 20.2:
                    col = ch[1]  # outer dark rotation groove
                elif 14.6 < r <= 19.3:
                    # Ring 1 (Outer rotating sandstone ring, 12 radial segments)
                    seg = int(((ang + math.pi) / (2 * math.pi)) * 12)
                    seg_edge = abs((((ang + math.pi) / (2 * math.pi)) * 12) - round(((ang + math.pi) / (2 * math.pi)) * 12)) < 0.06
                    if seg_edge:
                        col = cd[3]
                    else:
                        col = cr[4] if (seg % 2 == 0) else sw[4]
                elif 13.6 < r <= 14.6:
                    col = ch[1]  # middle dark rotation groove
                elif 8.8 < r <= 13.6:
                    # Ring 2 (Middle antique bronze & lapis ring, 8 radial segments)
                    seg = int(((ang + math.pi + 0.35) / (2 * math.pi)) * 8)
                    seg_edge = abs((((ang + math.pi + 0.35) / (2 * math.pi)) * 8) - round(((ang + math.pi + 0.35) / (2 * math.pi)) * 8)) < 0.07
                    if seg_edge:
                        col = ch[2]
                    else:
                        col = yl[3] if (seg % 2 == 0) else cd[4]
                elif 7.8 < r <= 8.8:
                    col = ch[1]  # inner lock groove
                else:
                    # Central Scarab/Solar Hub Medallion (r <= 7.8)
                    col = bl[2] if r > 5.8 else yl[4]
                c.px(x, y, col)

    # Four Golden Cardinal Alignment Pointers on outer frame pointing inward (N, S, W, E)
    c.poly([(22, 3), (25, 3), (24, 6), (23, 6)], yl[5])
    c.poly([(22, 44), (25, 44), (24, 41), (23, 41)], yl[4])
    c.poly([(3, 22), (3, 25), (6, 24), (6, 23)], yl[5])
    c.poly([(44, 22), (44, 25), (41, 24), (41, 23)], yl[4])

    # Glowing Turquoise & Gold Engraved Glyphs around Outer & Middle Rings + Central Scarab Seal
    for i in range(12):
        ang = (2.0 * math.pi * (i + 0.5)) / 12.0
        gx = int(round(cx + 16.9 * math.cos(ang)))
        gy = int(round(cy + 16.9 * math.sin(ang)))
        gcol = gl[6] if (i % 3 == 0) else tl[5]
        c.px(gx, gy, gcol)
        c.px(gx + (1 if gx < 24 else -1), gy, tl[4])

    for i in range(8):
        ang = (2.0 * math.pi * (i + 0.5)) / 8.0 - 0.35
        gx = int(round(cx + 11.2 * math.cos(ang)))
        gy = int(round(cy + 11.2 * math.sin(ang)))
        c.px(gx, gy, yl[5] if (i % 2 == 0) else tl[5])

    # Central glowing turquoise Scarab inside golden hub (cx=23.5, cy=23.5)
    c.rect(22, 21, 25, 26, tl[4])
    c.rect(23, 22, 24, 25, gl[6])
    c.vline(23, 21, 26, yl[5])
    c.px(23, 20, cr[6])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-pzl-prs (2x3 = 32x48, Class A)
# Carved stone altar elevating a translucent radiant cyan-gold crystal pyramid.
# ---------------------------------------------------------------------------
def make_pzl_prs() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    ink = R["ink"]

    # Carved sandstone & gold optical emitter altar (x=5..26, y=24..44)
    draw_sandstone_plinth(c, 5, 38, 26, 44, top_h=3)
    # Fluted sandstone altar shaft with vertical glowing cyan light conduit (x=8..23, y=28..39)
    c.rect(8, 28, 23, 39, cr[3])
    c.vline(8, 28, 39, cr[5])
    c.vline(10, 28, 39, cr[4])
    c.vline(21, 28, 39, cd[4])
    c.vline(23, 28, 39, cd[2])
    c.rect(14, 30, 17, 37, bl[2])
    # 5px 3/4 Golden-Rimmed Emitter Capital Platform (x=6..25, y=23..28)
    draw_sandstone_plinth(c, 6, 23, 25, 28, top_h=4)
    c.ellipse(15.5, 24.5, 7.2, 2.0, yl[4])
    c.ellipse(15.5, 24.5, 5.0, 1.3, tl[5])
    # Golden corner suspension prongs reaching upward toward floating crystal base
    c.poly([(7, 24), (7, 19), (9, 23)], yl[5])
    c.poly([(24, 24), (24, 19), (22, 23)], og[4])

    # Translucent Radiant Cyan-Gold Crystal Pyramid hovering/cradled at y=3..22 (x=7..24)
    # 3D 2-facet pyramid: sunlit front-left facet (x=7..15) + refracted right facet (x=16..24)
    # Slight downward V-chevron base edge at y=20..22 to emphasize true 3/4 3D crystal volume!
    for y in range(3, 23):
        if y <= 20:
            t = (y - 3) / 17.0
            hw = int(round(0.5 + t * 8.0))
            lx, rx = 15 - hw, 16 + hw
        else:
            # 3/4 V-shaped lower pyramid base edge tapering to central front corner (15..16, 22)
            rem = 22 - y
            lx, rx = 15 - rem * 4, 16 + rem * 4
        for x in range(lx, rx + 1):
            # Inner radiant golden solar core glowing inside translucent cyan crystal (cx=15.5, cy=15)
            dist_core = math.hypot((x - 15.5) / 3.4, (y - 15.5) / 4.2)
            if x in (lx, rx) or (y >= 20 and x in (lx + 1, rx - 1)):
                col = yl[5] if x <= 15 else yl[4]  # golden filigree crystal edges!
            elif dist_core <= 0.55:
                col = cr[6]
            elif dist_core <= 1.0:
                col = yl[5] if x <= 15 else yl[4]
            elif x <= 15:
                col = gl[6] if (x + y < 25) else (tl[5] if y < 16 else gl[5])
            else:
                col = gl[4] if y < 14 else (tl[3] if x < rx - 1 else gl[3])
            c.px(x, y, col)
    # Central vertical crystal ridge highlight
    c.vline(15, 4, 12, cr[6])
    c.vline(16, 4, 12, gl[5])

    c.outline_silhouette(ch[1], 3, 1, 28, 45)
    c.shadow_under(6, 27, 45, 46, ink[0])

    # Sparkling solar/cyan prism motes & active altar conduit AFTER outlining
    c.vline(15, 31, 36, tl[5])
    c.vline(16, 31, 36, gl[6])
    for sx, sy, scol in ((5, 9, gl[6]), (26, 8, yl[5]), (4, 16, yl[5]), (27, 15, gl[6]), (15, 1, cr[6])):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-pzl-dor (4x4 = 64x64, Class A)
# Massive sliding sandstone vault door inset with three glowing turquoise scarab locks.
# ---------------------------------------------------------------------------
def make_pzl_dor() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    ib = R["ibushi"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    ink = R["ink"]

    # Grand Vault Lintel Entablature (x=4..59, y=5..20) with 6px 3/4 Flat Roof Slab Top Plane (y=5..10)
    c.rect(4, 5, 59, 10, cr[4])
    c.hline(4, 58, 5, cr[5])
    c.vline(4, 5, 10, cr[5])
    for jx in (17, 31, 46):
        c.vline(jx, 5, 10, cd[4])
    c.hline(4, 59, 10, cr[6])
    c.hline(4, 59, 11, cd[2])
    c.hline(5, 58, 12, yl[4])
    c.rect(5, 13, 58, 19, cr[3])
    c.hline(5, 58, 19, ch[2])

    # Flanking Heavy Sandstone Jamb Piers (left x=5..15, right x=48..58, y=20..60)
    draw_sandstone_plinth(c, 4, 53, 16, 60, top_h=3)
    draw_sandstone_plinth(c, 47, 53, 59, 60, top_h=3)
    for px0, px1 in ((6, 15), (48, 57)):
        for y in range(20, 54):
            for x in range(px0, px1 + 1):
                col = cr[5] if x == px0 else (cr[3] if x < px1 - 1 else cd[3])
                c.px(x, y, col)
        for jy in (28, 37, 45):
            c.hline(px0 + 1, px1 - 1, jy, cd[3])

    # Deeply Recessed Massive Sliding Sandstone-and-Granite Vault Door (x=16..47, y=20..59)
    c.rect(16, 20, 47, 59, ib[3])
    # Deep 2px lintel overhang shadow & left jamb recess shadow proving 3/4 doorway depth!
    c.rect(16, 20, 47, 21, kr[1])
    c.rect(16, 20, 17, 59, kr[2])
    # Carved block panels & central interlocking vertical sliding-vault seam (x=31..32)
    c.frame(18, 23, 29, 56, ib[4])
    c.frame(34, 23, 45, 56, ib[4])
    for y in range(22, 59):
        zig = 31 if ((y // 5) % 2 == 0) else 32
        c.px(zig, y, kr[1])
        c.px(zig + 1 if zig == 31 else zig - 1, y, ib[5])
    # Sandstone threshold sill across bottom of vault door (x=16..47, y=57..60, 2px step)
    c.hline(16, 47, 57, cr[4])
    c.rect(16, 58, 47, 60, cd[3])

    # Carved golden solar winged emblem across upper lintel frieze (y=14..18)
    c.ellipse(31.5, 16.0, 2.8, 2.2, yl[5])
    for wx in range(13, 28):
        c.px(wx, 15, yl[4])
        c.px(wx, 16, tl[4])
    for wx in range(36, 51):
        c.px(wx, 15, yl[4])
        c.px(wx, 16, tl[3])

    c.outline_silhouette(ch[1], 2, 3, 61, 61)
    c.shadow_under(5, 60, 61, 62, ink[0])

    # THREE Glowing Turquoise-and-Gold Scarab Vault Locks + Connecting Energy Conduits AFTER outlining!
    locks = [(23, 31), (40, 31), (31, 45)]
    # Engraved glowing turquoise conduit channels linking the 3 scarab locks
    c.hline(27, 36, 31, tl[4])
    c.line(23, 35, 29, 43, tl[4])
    c.line(40, 35, 34, 43, tl[4])

    for lx, ly in locks:
        # Recessed golden circular lock bezel
        c.ellipse(lx + 0.5, ly + 0.5, 4.4, 4.4, og[3])
        c.ellipse(lx + 0.5, ly + 0.5, 3.6, 3.6, yl[5])
        c.ellipse(lx + 0.5, ly + 0.5, 2.6, 2.8, bl[2])
        # Radiant glowing turquoise Scarab beetle inside lock socket
        c.rect(lx, ly - 1, lx + 1, ly + 2, tl[5])
        c.px(lx, ly, gl[6])
        c.px(lx - 1, ly, yl[5])
        c.px(lx + 2, ly, yl[5])

    # Jamb hieroglyphs
    for jx in (10, 52):
        for gy in (25, 32, 40, 48):
            c.px(jx, gy, yl[4])
            c.px(jx, gy + 1, tl[4])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-pzl-dart (2x2 = 32x32, Class B, hang: true)
# Carved sandstone wall lion mask concealing dark dart-firing apertures.
# ---------------------------------------------------------------------------
def make_pzl_dart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    rd = R["red"]
    gr = R["green"]
    ink = R["ink"]

    # Wall-mounted sandstone trap plaque (`hang: true` -> no horizontal floor puddle shadow!)
    # 3px 3/4 top slab ledge projecting from temple wall (x=4..27, y=3..5)
    c.rect(4, 3, 27, 5, cr[5])
    c.hline(4, 27, 5, cr[6])
    # Front square plaque frame (x=4..27, y=6..28) with bronze corner bolts & chevron warning border
    c.rect(4, 6, 27, 28, cr[3])
    c.hline(4, 27, 6, cd[2])
    c.frame(5, 7, 26, 27, cd[4])
    for bx, by in ((6, 8), (25, 8), (6, 26), (25, 26)):
        c.px(bx, by, yl[4])
        # Auxiliary hidden corner dart pinholes in top corners
    c.px(8, 9, ink[0])
    c.px(23, 9, ink[0])

    # High-Relief Carved Solar Lion / Sekhmet Mask (cx=15.5, cy=17.0, rx=8.2, ry=8.8)
    # Sculpted radial sandstone & gold lion mane
    c.ellipse(15.5, 17.0, 8.2, 8.5, cd[4])
    c.ellipse(15.2, 16.5, 7.6, 7.8, yl[3])
    for ang_i in range(12):
        ang = 2.0 * math.pi * ang_i / 12.0
        mx = int(round(15.5 + 7.5 * math.cos(ang)))
        my = int(round(17.0 + 7.5 * math.sin(ang)))
        c.px(mx, my, yl[4] if mx < 16 else cd[3])
    # Rounded lion ears at upper corners of mane (x=9..11 and x=20..22, y=9..11)
    c.rect(9, 9, 11, 11, cr[5])
    c.rect(20, 9, 22, 11, cr[4])

    # Fierce Carved Lion Face (x=10..21, y=11..24)
    c.chamfer_rect(10, 11, 21, 23, 2, cr[4])
    c.hline(11, 19, 11, cr[5])  # 3/4 brow top plane
    # Furrowed V-brow & broad feline nose bridge (x=14..17, y=14..17)
    c.line(11, 12, 14, 14, cd[3])
    c.line(20, 12, 17, 14, cd[3])
    c.rect(14, 14, 17, 17, cr[5])
    c.hline(14, 17, 17, cd[3])

    # Wide Gaping Dark Dart-Firing Maw Aperture (x=12..19, y=19..23) framed by stone fangs!
    c.rect(11, 18, 20, 24, cd[2])
    c.rect(12, 19, 19, 23, ink[0])
    # Sharp upper & lower carved stone lion fangs flanking the dark firing tube
    c.px(12, 19, cr[6])
    c.px(19, 19, cr[5])
    c.px(12, 23, cr[5])
    c.px(19, 23, cr[4])

    c.outline_silhouette(ch[1], 3, 2, 28, 29)

    # Fierce glowing crimson-gold eyes & glinting venom-green bronze dart tip inside dark maw AFTER outlining!
    c.hline(11, 12, 14, rd[4])
    c.px(12, 14, yl[5])
    c.hline(19, 20, 14, rd[4])
    c.px(19, 14, yl[5])
    # Poisoned bronze dart tip gleaming inside dark mouth barrel (x=15..16, y=20..21)
    c.px(15, 21, yl[5])
    c.px(16, 21, gr[5])  # toxic emerald-green venom glint!
    return c


# ---------------------------------------------------------------------------
# 9. de-w03-pzl-key (2x3 = 32x48, Class A)
# Fluted sandstone receptacle pillar crowned with a hollow glowing gold socket.
# ---------------------------------------------------------------------------
def make_pzl_key() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    ink = R["ink"]

    # Stepped sandstone base plinth (x=5..26, y=36..44, 4px 3/4 top)
    draw_sandstone_plinth(c, 5, 36, 26, 44, top_h=4)

    # Fluted sandstone receptacle pillar shaft (x=8..23, y=16..38)
    for y in range(16, 39):
        for x in range(8, 24):
            # Crisp vertical architectural fluting grooves every 3px
            flute = (x - 8) % 3
            if x <= 9:
                col = cr[5]
            elif x >= 22:
                col = cd[2]
            elif flute == 0:
                col = cd[4] if x < 17 else cd[3]
            elif flute == 1:
                col = cr[5] if x < 16 else cr[4]
            else:
                col = cr[3]
            c.px(x, y, col)
    # Recessed vertical key-power conduit groove down center of shaft (x=15..16, y=18..36)
    c.rect(14, 18, 17, 36, cd[3])
    c.rect(15, 18, 16, 36, ch[2])

    # Flared 3/4 Lotus & Gold Receptacle Capital Crown (x=6..25, y=7..17)
    # Front lotus cornice elevation (y=13..17)
    c.rect(6, 13, 25, 16, cr[3])
    c.hline(6, 25, 13, cd[2])
    c.hline(7, 24, 15, tl[3])
    c.hline(8, 23, 17, yl[4])

    # Broad 6px 3/4 Top Socket Table (x=6..25, y=7..12)
    c.chamfer_rect(6, 7, 25, 12, 1, cr[5])
    c.hline(7, 24, 12, cr[6])

    # Hollow Glowing Golden Sunstone Socket Basin inset on top plane (cx=15.5, cy=9.5)
    c.ellipse(15.5, 9.8, 6.8, 2.8, og[4])
    c.ellipse(15.5, 9.5, 6.2, 2.5, yl[5])
    # Deep hollow receptacle cavity waiting for Sunstone!
    c.ellipse(15.5, 9.6, 4.2, 1.6, ch[1])
    c.ellipse(15.5, 9.7, 2.8, 1.1, ink[0])

    c.outline_silhouette(ch[1], 3, 5, 28, 45)
    c.shadow_under(6, 27, 45, 46, ink[0])

    # Glowing inner golden socket rim, 4 turquoise alignment prongs & conduit ticks AFTER outlining
    c.hline(13, 18, 8, yl[5])
    c.px(11, 9, cr[6])
    c.px(20, 9, yl[5])
    # 4 cardinal turquoise alignment gems around socket
    c.px(15, 7, tl[5])
    c.px(15, 12, tl[5])
    c.px(8, 9, tl[5])
    c.px(23, 9, tl[4])
    # Dormant/waiting pulsing gold-teal ticks in central shaft conduit
    for gy in (20, 25, 30, 34):
        c.px(15, gy, yl[4])
        c.px(16, gy, tl[4])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-pzl-flm (2x2 = 32x32, Class B)
# Scorched carved stone temple vent flickering with ready orange pilot embers.
# ---------------------------------------------------------------------------
def make_pzl_flm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    ink = R["ink"]

    # Heavy chamfered sandstone floor nozzle block (x=4..27, y=11..28)
    # 7px 3/4 beveled stone & soot-scorched top deck (y=11..17)
    c.chamfer_rect(4, 11, 27, 18, 3, cr[4])
    c.hline(7, 23, 11, cr[5])
    c.hline(5, 26, 18, cr[5])
    # Front carved sandstone base elevation (y=19..27) with scorched soot streaks
    c.rect(4, 19, 27, 27, cr[3])
    c.vline(4, 18, 26, cr[4])
    c.vline(27, 18, 26, cd[2])
    c.hline(5, 26, 27, ch[2])
    # Carved flame-warning reliefs on front stone face
    c.frame(8, 21, 23, 25, cd[3])

    # Soot-blackened basalt & bronze volcano-cone nozzle collar on 3/4 top plane (cx=15.5, cy=14.2)
    c.ellipse(15.5, 14.5, 8.8, 3.8, kr[3])
    c.ellipse(15.5, 14.2, 7.6, 3.2, kr[2])
    c.ellipse_ring(15.5, 14.0, 6.5, 2.7, og[3])
    # Dark scorched bronze fire grate aperture (rx=5.5, ry=2.2)
    c.ellipse(15.5, 14.0, 5.4, 2.1, kr[1])
    # Glowing red-hot iron grate bars inside nozzle mouth
    for gx in (12, 15, 18):
        c.vline(gx, 13, 15, rd[3])

    # Flickering Ready Orange-Gold Pilot Flame Tongues & Glowing Coals (y=5..15)
    c.ellipse(15.5, 14.2, 3.8, 1.3, rd[4])
    # Two lively pilot flame tongues licking upward out of the nozzle grate!
    c.poly([(12, 14), (14, 7), (16, 14)], og[4])
    c.poly([(15, 14), (18, 9), (19, 14)], rd[4])
    c.vline(14, 9, 14, yl[4])
    c.vline(17, 11, 14, og[4])

    c.outline_silhouette(ch[1], 2, 4, 29, 29)
    c.shadow_under(5, 28, 29, 30, ink[0])

    # White-hot pilot ember core, rising sparks & front warning flame glyphs AFTER outlining
    c.vline(14, 11, 13, yl[5])
    c.px(14, 13, cr[6])
    c.px(17, 13, yl[5])
    # Tiny glowing pilot sparks floating above vent
    c.px(13, 5, og[5])
    c.px(18, 6, yl[5])
    # Carved front flame glyphs
    for fx in (11, 15, 20):
        c.px(fx, 23, og[4])
        c.px(fx, 22, yl[4])
    return c


# ---------------------------------------------------------------------------
# Batch registry, strict validation, and 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-pzl-mir", 2, 3, "Class A", make_pzl_mir),
    ("de-w03-pzl-lvr", 2, 2, "Class B", make_pzl_lvr),
    ("de-w03-pzl-pad", 2, 2, "Class B (decal)", make_pzl_pad),
    ("de-w03-pzl-spk", 2, 2, "Class B (decal)", make_pzl_spk),
    ("de-w03-pzl-sel", 3, 3, "Class B (decal)", make_pzl_sel),
    ("de-w03-pzl-prs", 2, 3, "Class A", make_pzl_prs),
    ("de-w03-pzl-dor", 4, 4, "Class A", make_pzl_dor),
    ("de-w03-pzl-dart", 2, 2, "Class B (hang)", make_pzl_dart),
    ("de-w03-pzl-key", 2, 3, "Class A", make_pzl_key),
    ("de-w03-pzl-flm", 2, 2, "Class B", make_pzl_flm),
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
    cols, rows = 5, 2
    cell_w, cell_h = 360, 436
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b05 Solar Mirrors, Scarab Seals & Traps (4x QA | fable-city.json)",
        fill=(246, 236, 212, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 30, 38, 255),
            outline=(86, 72, 76, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 55, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 104, 108, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 41, 50, 255), outline=(128, 110, 114, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 238, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(188, 172, 164, 255))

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

    verify_against_catalog("de03_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
