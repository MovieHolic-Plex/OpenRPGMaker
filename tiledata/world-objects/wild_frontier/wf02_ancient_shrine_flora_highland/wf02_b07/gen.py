#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for WF02 batch wf02_b07.

World: wild_frontier (Phase 3K)
Pack: wf02_ancient_shrine_flora_highland / Batch: wf02_b07
Title: 야생 탐험 기구 열기구·행글라이더·관측대·보물함 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha 0/255, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (post-outline cyan chest/relic/burner glow, decal:true compass)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples and binary alpha."""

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
# 1. wf-w02-exp-bln (3x4 = 48x64, formClass C)
# Woven wicker frontier explorer hot-air balloon gondola rigged with brass burner and folded striped envelope
# ---------------------------------------------------------------------------
def make_exp_bln() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st_straw = R["straw"]
    cr = R["cream"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    soi = R["soil"]

    c.shadow_ellipse(24, 59, 14.0, 3.4, soi[0])

    # Billowed / partially inflated striped cloth balloon envelope swelling above burner (cx=24, y=3..31)
    gores = [rd, cr, tl, cr, rd]
    for y in range(4, 31):
        t = (y - 4) / 26.0
        # Pear-shaped balloon lower skirt + billowed upper dome
        if t < 0.55:
            hw = int(round(8 + 11.5 * math.sin((t / 0.55) * math.pi * 0.5)))
        else:
            hw = int(round(19.5 - 9.5 * ((t - 0.55) / 0.45) ** 1.25))
        x0, x1 = 24 - hw, 24 + hw
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            norm = (x - x0) / span  # 0..1 across gore width
            g_idx = min(len(gores) - 1, int(norm * len(gores)))
            ramp = yl if 14 <= y <= 16 else gores[g_idx]
            # 3D spherical top-left sun shading + vertical gore seams
            is_seam = abs(norm * len(gores) - round(norm * len(gores))) < 0.06 and 0.08 < norm < 0.92
            if is_seam:
                shade = 2
            elif norm < 0.30 and t < 0.60:
                shade = min(len(ramp) - 1, 5)
            elif norm < 0.65:
                shade = 4 if t < 0.72 else 3
            else:
                shade = 2
            c.px(x, y, ramp[shade])
    # Scalloped envelope mouth collar at y=30
    c.hline(14, 34, 30, yl[3])

    # Rigging cables & 4 brass-and-wood gondola uprights connecting basket to brass burner ring (y=31..43)
    c.line(14, 30, 17, 36, st_straw[3])
    c.line(34, 30, 30, 36, st_straw[2])
    for sx in (15, 32):
        c.vline(sx, 36, 44, cd[4] if sx < 24 else wd[3])
    c.vline(18, 35, 42, wd[2])
    c.vline(29, 35, 42, wd[2])

    # Overhead Brass Burner Frame & Coil (x=16..31, y=34..39)
    c.hline(15, 32, 36, yl[3])
    c.rect(21, 35, 26, 39, yl[3])
    c.vline(21, 35, 39, yl[4])
    # Pilot flame aura inside burner before outline
    c.poly([(22, 35), (25, 35), (24, 31)], og[4])

    # 3/4 Woven Wicker Explorer Gondola Basket (x=13..34, y=42..58)
    # Dark interior & explorer gear (brass spyglass + rolled map peeking over rim)
    c.ellipse(23.5, 43.5, 10.5, 3.0, dw[1])
    c.rect(18, 40, 20, 43, cr[5])  # rolled chart peeking out
    c.line(27, 40, 29, 43, yl[4])  # brass spyglass peeking out

    # Basket front woven wicker body (y=44..58)
    for y in range(44, 59):
        for x in range(14, 34):
            rel = (x - 14) / 19.0
            weave = (x + y) % 2 == 0
            if y in (44, 45, 57, 58):
                # Braided leather/cedar padded rim & skid base
                col = cd[5] if rel < 0.4 else (cd[3] if rel < 0.78 else wd[2])
            elif rel < 0.28:
                col = st_straw[4] if weave else cd[4]
            elif rel < 0.70:
                col = st_straw[3] if weave else cd[3]
            else:
                col = cd[2] if weave else wd[2]
            c.px(x, y, col)
    # Front wicker rim highlight
    c.hline(15, 32, 44, st_straw[5])

    # Two canvas ballast sandbags & coiled hemp anchor rope hanging off basket exterior
    for bx in (13, 33):
        c.vline(bx, 45, 48, st_straw[3])
        c.ellipse(bx, 50, 2.0, 2.5, cr[3] if bx < 24 else cr[2])
        c.px(bx - 1, 49, cr[5] if bx < 24 else cr[4])
    # Coiled rope on front of basket (cx=24, cy=50)
    c.ellipse_ring(24, 50, 2.5, 2.5, st_straw[4], 20)

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: bright roaring burner flame core & polished brass highlights
    for gx, gy, gc in (
        (23, 33, yl[5]), (24, 33, wh[6]), (23, 34, wh[6]), (24, 34, yl[5]), (24, 32, og[5]),
        (21, 36, yl[5]), (16, 36, yl[5]),
    ):
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 2. wf-w02-exp-gld (3x2 = 48x32, formClass B)
# Wooden cliffside launch stand cradling a spread cream-and-teal frontier cloth hang-glider
# ---------------------------------------------------------------------------
def make_exp_gld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    st_straw = R["straw"]
    soi = R["soil"]

    c.shadow_under(8, 39, 27, 28, soi[0])

    # Timber cliffside launch cradle trestle stand (x=9..38, y=18..27)
    for lx in (11, 35):
        c.line(lx, 18, lx - 2, 27, cd[4])
        c.line(lx + 1, 18, lx + 3, 27, wd[3])
    c.hline(10, 37, 23, wd[3])
    c.hline(9, 38, 19, cd[5])

    # Hanging wooden trapeze pilot hand-grip bar beneath glider keel (x=20..27, y=19..25)
    c.line(23, 14, 20, 24, st_straw[3])
    c.line(24, 14, 27, 24, st_straw[3])
    c.hline(20, 27, 24, cd[5])

    # Spread 3/4 Frontier Cloth Hang-Glider / Paraglider Canopy (x=3..44, y=5..20)
    # Swept bird-wing silhouette: nose apex at (23.5, 5), wingtips at (3, 16) and (44, 16), scalloped trailing edge
    c.poly([(23, 5), (4, 14), (3, 18), (15, 16), (23, 19), (32, 16), (44, 18), (43, 14)], cr[4])
    # Sunlit left wing upper canvas plane
    c.poly([(23, 5), (5, 14), (15, 15), (23, 18)], cr[5])
    # Teal frontier wind-crest bands & crimson/gold wingtip chevrons
    c.poly([(23, 7), (10, 14), (14, 15), (23, 11)], tl[4])
    c.poly([(24, 7), (37, 14), (33, 15), (24, 11)], tl[3])
    # Crimson & gold Rito-inspired wingtip triangles
    c.poly([(4, 14), (9, 12), (8, 16), (3, 17)], rd[4])
    c.poly([(43, 14), (38, 12), (39, 16), (44, 17)], rd[3])
    c.px(7, 14, yl[5])
    c.px(40, 14, yl[4])

    # Exposed cedar leading-edge wing spars, central keel pole & battens
    c.line(23, 5, 4, 14, cd[5])
    c.line(24, 5, 43, 14, cd[4])
    c.vline(23, 5, 19, cd[5])
    c.vline(24, 5, 19, wd[3])
    c.line(15, 10, 14, 15, cd[3])
    c.line(32, 10, 33, 15, cd[3])
    # Brass nose cap fitting
    c.rect(23, 4, 24, 5, yl[4])

    c.outline_silhouette(dw[0])
    c.px_if_opaque(23, 4, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w02-exp-tel (2x3 = 32x48, formClass B)
# Brass frontier survey telescope mounted on a sturdy wooden highland overlook tripod
# ---------------------------------------------------------------------------
def make_exp_tel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    wh = R["white"]
    sl = R["steel"]
    soi = R["soil"]

    c.shadow_ellipse(16, 44, 11.0, 2.8, soi[0])

    # Sturdy 3-legged splayed wooden highland tripod (hub at cx=15, cy=21 -> feet at y=43..44)
    # Rear middle leg
    c.line(15, 22, 17, 41, wd[2])
    c.px(17, 42, yl[3])
    # Front-left sunlit cedar leg
    c.line(14, 22, 6, 43, cd[5])
    c.line(15, 22, 7, 43, wd[3])
    c.rect(5, 43, 6, 44, yl[4])  # brass spike ferrule
    # Front-right cedar leg
    c.line(16, 22, 24, 43, cd[4])
    c.line(17, 22, 25, 43, dw[1])
    c.rect(24, 43, 25, 44, yl[3])
    # Brass tripod spreader chain at y=33
    c.hline(10, 20, 33, sl[4])

    # Brass azimuth/elevation yoke mount & vernier altitude gear wheel (x=13..18, y=15..22)
    c.rect(13, 19, 18, 22, yl[3])
    c.hline(13, 18, 19, yl[4])
    c.vline(15, 15, 19, yl[4])
    c.ellipse_ring(18, 17, 2.0, 2.0, og[4], 16)

    # Stepped 3-Draw Polished Brass Survey Telescope Tube angled up-right (x=5..27, y=6..19)
    # Eyepiece on lower-left (x=5..9, y=16..18) -> main barrel -> wide sunshade objective hood (x=23..27, y=6..10)
    c.poly([(5, 17), (7, 19), (27, 9), (24, 5)], yl[3])
    # Top-left sunlit brass highlight ridge along tube
    c.line(5, 17, 24, 6, yl[4])
    c.line(6, 17, 24, 7, yl[5])
    # Leather hand-grip wrap around mid-barrel (x=12..17, y=11..15)
    c.poly([(12, 13), (14, 15), (18, 13), (16, 11)], wd[3])
    c.line(12, 13, 16, 11, cd[4])
    # Tiny parallel brass finder-scope mounted above main barrel
    c.line(13, 10, 20, 6, yl[4])
    # Objective lens glass aperture facing upper-right sky (x=25..27, y=6..9)
    c.poly([(24, 6), (27, 7), (27, 9), (25, 9)], gl[4])

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: gleaming sky-glass lens reflection & polished brass specular glints
    c.px(25, 7, wh[6])
    c.px(26, 7, gl[6])
    c.px(26, 8, gl[5])
    c.px_if_opaque(20, 8, wh[6])
    c.px_if_opaque(15, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w02-exp-dsk (3x2 = 48x32, formClass B)
# Folding field-researcher camp desk loaded with rolled ruin rubbings, magnifying lens, and amber specimen
# ---------------------------------------------------------------------------
def make_exp_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    st = R["stone"]
    wh = R["white"]
    soi = R["soil"]

    c.shadow_under(5, 42, 27, 28, soi[0])

    # Folding X-legged expedition camp desk legs (y=20..27) + hanging leather map satchel on left
    for lx0 in (7, 35):
        c.line(lx0, 20, lx0 + 5, 27, cd[4])
        c.line(lx0 + 5, 20, lx0, 27, wd[3])
    c.hline(9, 38, 24, wd[2])
    # Leather researcher satchel buckled to left desk side (x=4..9, y=18..25)
    c.rect(4, 18, 8, 24, wd[4])
    c.hline(4, 8, 18, cd[5])
    c.px(6, 21, yl[4])

    # 3/4 Cedar camp desktop plane (y=10..19) + front beveled rail (y=20..21)
    c.poly([(7, 10), (40, 10), (43, 19), (4, 19)], cd[4])
    c.hline(7, 40, 10, cd[5])
    c.rect(4, 20, 43, 21, wd[3])
    c.hline(4, 43, 20, dw[1])

    # 1) Unrolled parchment ruin rubbing / topographic chart (x=11..26, y=11..18) + rolled scroll on left
    c.rect(8, 11, 10, 18, cr[3])
    c.vline(8, 11, 18, cr[5])
    c.poly([(11, 11), (25, 11), (26, 18), (10, 18)], cr[5])
    c.hline(12, 24, 12, cr[6])
    # Ancient turquoise shrine diagram & contour markings sketched on parchment
    c.ellipse_ring(18, 15, 3.0, 2.0, tl[3], 16)
    c.px(18, 15, tl[4])
    c.line(13, 13, 15, 17, cd[3])

    # 2) Brass-rimmed magnifying lens resting beside map (x=26..31, y=14..18)
    c.line(29, 17, 32, 19, wd[2])  # wooden handle
    c.ellipse(28, 15, 2.4, 1.8, yl[4])
    c.ellipse(28, 15, 1.5, 1.1, gl[5])

    # 3) Glowing Golden Amber specimen & carved spiral ammonite fossil on right (x=33..40, y=9..17)
    # Spiral grey-limestone ammonite fossil
    c.ellipse(34, 13, 2.5, 2.2, st[4])
    c.px(34, 13, st[2])
    c.px(33, 12, st[5])
    # Translucent golden amber crystal chunk on specimen stand
    c.poly([(37, 16), (36, 11), (39, 9), (41, 13), (40, 16)], og[4])
    c.poly([(37, 15), (36, 11), (39, 9), (38, 14)], yl[4])

    # Tiny inkwell & white feather quill at rear-right (x=29..32, y=7..12)
    c.rect(29, 10, 31, 12, R["kuro"][2])
    c.line(30, 10, 32, 6, wh[6])
    c.line(31, 9, 33, 7, wh[5])

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: amber crystal core gleam & magnifying glass glint
    c.px(38, 11, wh[6])
    c.px(38, 12, yl[5])
    c.px(28, 15, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w02-exp-crn (3x4 = 48x64, formClass C)
# Archaeological frontier timber tripod hoist lifting an ancient carved stone relic slab in rope sling
# ---------------------------------------------------------------------------
def make_exp_crn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st_straw = R["straw"]
    sl = R["steel"]
    ku = R["kuro"]
    st = R["stone"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    er = R["earth"]
    soi = R["soil"]

    # Shallow excavated archaeological trench pit directly beneath suspended relic (cx=24, cy=55)
    c.ellipse(24, 56, 15.0, 4.5, er[2])
    c.ellipse(24, 56, 11.5, 3.2, soi[0])
    c.ellipse(24, 56.5, 9.5, 2.4, soi[1])

    # Rear timber tripod leg descending from apex (24, 6) to rear ground (26, 51)
    c.line(24, 7, 26, 51, wd[2])
    c.line(25, 7, 27, 51, dw[1])

    # Hand-crank wooden windlass winch drum mounted between left & rear legs (x=11..24, y=38..42)
    c.hline(12, 25, 40, wd[3])
    c.rect(14, 38, 20, 42, st_straw[3])  # coiled hoist rope wound around drum
    c.hline(14, 20, 39, st_straw[5])

    # Iron block-and-tackle pulley wheel hanging from tripod apex + taut hoist ropes (y=9..26)
    c.vline(24, 9, 13, sl[3])
    c.ellipse(24, 15, 2.6, 2.6, sl[4])
    c.px(24, 15, sl[6])
    c.vline(23, 17, 25, st_straw[4])
    c.vline(25, 17, 25, st_straw[3])
    c.line(22, 15, 16, 38, st_straw[3])  # tensioned haul line down to windlass drum

    # Suspended Carved Ancient Basalt Relic Tablet wrapped in Hemp Rope Sling (x=17..31, y=25..44)
    c.poly([(19, 25), (29, 25), (31, 27), (17, 27)], st[4])  # 3/4 top edge of stone slab
    c.rect(17, 28, 31, 43, ku[2])
    c.rect(18, 28, 28, 42, ku[3])
    c.vline(17, 28, 43, st[4])
    c.vline(31, 28, 43, ku[1])
    # Chipped ancient corner & moss flecks on excavated relic
    c.px(29, 28, R["moss"][3])
    c.px(30, 29, R["moss"][2])
    # Crossed hemp rope lifting harness cradling the stone relic
    c.hline(17, 31, 31, st_straw[4])
    c.hline(17, 31, 40, st_straw[4])
    c.vline(20, 25, 43, st_straw[5])
    c.vline(28, 25, 43, st_straw[3])
    c.line(20, 25, 24, 23, st_straw[4])
    c.line(28, 25, 24, 23, st_straw[3])

    # Foreground Left & Right Heavy Timber Tripod Shear-Legs (converging at cx=24, y=4..9 -> feet y=58)
    # Left sunlit cedar pole (23,5 -> 6,58)
    for step in range(54):
        t = step / 53.0
        lx = int(round(23 - 17 * t))
        ly = 5 + step
        c.hline(lx, lx + 2, ly, wd[3])
        c.px(lx, ly, cd[5])
        rx = int(round(24 + 17 * t))
        c.hline(rx, rx + 2, ly, wd[3])
        c.px(rx, ly, cd[4])
        c.px(rx + 2, ly, dw[1])

    # Heavy braided hemp apex lashing & iron clevis ring at tripod crown (x=21..27, y=5..10)
    c.rect(21, 6, 27, 9, st_straw[4])
    c.hline(21, 27, 6, st_straw[5])
    c.hline(21, 27, 9, st_straw[2])
    # Iron crank handle on left leg at (x=9..12, y=39..42)
    c.line(11, 40, 8, 40, sl[5])
    c.vline(8, 40, 43, cd[5])

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: glowing ancient cyan rune spiral engraved in suspended basalt slab
    rune_pts = [
        (23, 33, tl[5]), (24, 33, wh[6]), (25, 33, tl[5]),
        (22, 34, tl[4]), (26, 34, gl[6]),
        (22, 35, gl[6]), (24, 35, wh[6]), (26, 35, tl[5]),
        (22, 36, tl[4]), (23, 37, tl[5]), (24, 37, gl[6]), (25, 37, tl[4]),
    ]
    for gx, gy, gc in rune_pts:
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 6. wf-w02-exp-chs (2x2 = 32x32, formClass B)
# Ornate dark-slate and gilded-bronze ancient frontier shrine treasure chest glowing faint cyan
# ---------------------------------------------------------------------------
def make_exp_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    ib = R["ibushi"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    soi = R["soil"]

    c.shadow_ellipse(16, 28, 13.0, 3.2, soi[0])

    # 3/4 Domed Ancient Shrine Treasure Chest (x=4..27, y=7..27)
    # Vaulted dark-basalt lid (y=7..15)
    c.poly([(7, 7), (24, 7), (27, 13), (4, 13)], ku[3])
    c.hline(8, 23, 7, ib[4])
    c.rect(4, 13, 27, 15, ku[2])
    # Lower chest coffer body (y=16..27)
    c.rect(4, 16, 27, 27, ku[2])
    c.rect(5, 16, 20, 26, ku[3])

    # Ornate Gilded-Bronze / Gold structural ribs, corner brackets & central lock plate
    # Perimeter & vertical gold bands
    c.hline(7, 24, 7, yl[4])
    c.hline(4, 27, 15, yl[4])
    c.hline(4, 27, 16, og[3])
    c.hline(4, 27, 27, og[3])
    for vx in (4, 10, 21, 27):
        c.vline(vx, 13, 27, yl[4] if vx < 21 else yl[3])
    c.line(7, 7, 4, 13, yl[4])
    c.line(11, 7, 10, 13, yl[4])
    c.line(20, 7, 21, 13, yl[3])
    c.line(24, 7, 27, 13, og[3])

    # Central ornate gold clasp shield (x=13..18, y=14..20)
    c.rect(13, 14, 18, 19, yl[4])
    c.hline(14, 17, 20, og[3])

    c.outline_silhouette(ku[0])

    # AFTER outline_silhouette: luminous ancient cyan circuit runes & central shrine jewel + gold glints!
    cyan_glow = [
        # Central lock cyan energy core
        (15, 16, wh[6]), (16, 16, gl[6]), (15, 17, gl[6]), (16, 17, tl[5]),
        # Glowing cyan rune channels across lid top & front coffer panels
        (13, 10, tl[5]), (14, 10, gl[6]), (15, 10, wh[6]), (16, 10, wh[6]), (17, 10, gl[6]), (18, 10, tl[5]),
        (7, 11, tl[4]), (8, 11, tl[5]), (23, 11, tl[5]), (24, 11, tl[4]),
        (7, 20, tl[5]), (7, 21, gl[6]), (8, 21, tl[4]), (7, 22, tl[5]),
        (24, 20, tl[5]), (24, 21, gl[6]), (23, 21, tl[4]), (24, 22, tl[5]),
        (13, 23, tl[4]), (14, 23, tl[5]), (15, 23, gl[6]), (16, 23, gl[6]), (17, 23, tl[5]), (18, 23, tl[4]),
        # Hammered gold specular glints
        (8, 7, wh[6]), (13, 14, yl[5]), (10, 15, yl[5]),
    ]
    for gx, gy, gc in cyan_glow:
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 7. wf-w02-exp-flg (2x3 = 32x48, formClass B)
# Summit cairn of highland rocks planted with a fluttering crimson-and-gold expedition summit flag
# ---------------------------------------------------------------------------
def make_exp_flg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    ib = R["ibushi"]
    cw = R["coolwhite"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    st_straw = R["straw"]
    soi = R["soil"]

    c.shadow_ellipse(14, 44, 11.5, 3.0, soi[0])

    # Pyramid summit cairn of rugged highland granite rocks & snow-dusted slate at base (x=4..24, y=31..44)
    rocks = [
        (9, 41, 5.2, 3.0, ib), (18, 41, 5.5, 3.0, st), (13, 42, 5.0, 2.8, st),
        (11, 37, 4.5, 2.8, st), (16, 37, 4.5, 2.8, ib), (13, 33, 3.8, 2.5, st),
    ]
    for rx, ry, rrx, rry, rr in rocks:
        c.ellipse(rx, ry + 1, rrx, rry, rr[1])
        c.ellipse(rx, ry, rrx * 0.9, rry * 0.85, rr[3])
        c.ellipse(rx - 0.8, ry - 0.6, rrx * 0.6, rry * 0.55, rr[5])
        c.px(int(rx - 1), int(ry - 1), cw[5])  # Alpine frost/lichen fleck

    # Coiled mountaineering rope resting against right side of cairn (x=18..23, y=39..43)
    c.ellipse_ring(20, 41, 2.4, 1.8, st_straw[4], 18)

    # Tall braced cedar-and-brass summit flagpole (x=11..12, y=5..34) + golden spear finial (y=2..5)
    c.rect(11, 5, 12, 34, wd[3])
    c.vline(11, 5, 34, cd[5])
    c.poly([(10, 5), (13, 5), (11, 2)], yl[4])

    # Fluttering Swallowtail Crimson-and-Gold Expedition Summit Pennant (x=13..29, y=6..19)
    for x in range(13, 30):
        t = (x - 13) / 16.0
        wave = int(round(1.3 * math.sin(t * math.pi * 2.0)))
        half_h = int(round(6.0 - 1.8 * t))
        yc = 12 + wave
        y0, y1 = yc - half_h, yc + half_h
        # Swallowtail V-notch cutout at trailing right fly edge (x >= 26)
        for y in range(y0, y1 + 1):
            if x >= 26 and abs(y - yc) <= (x - 25):
                continue
            is_border = (y == y0) or (y == y1) or (x == 13)
            if is_border:
                col = yl[4] if wave <= 0 else og[4]
            else:
                col = rd[4] if wave < 0 else (rd[3] if wave == 0 else rd[2])
            c.px(x, y, col)

    # Golden summit mountain-peak & star emblem embroidered on crimson flag (x=16..22, y=10..15)
    c.poly([(16, 15), (19, 10), (22, 15)], yl[4])
    c.poly([(16, 15), (19, 10), (19, 15)], yl[5])
    c.px(19, 8, yl[5])

    c.outline_silhouette(dw[0])
    c.px_if_opaque(11, 3, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w02-exp-snd (2x3 = 32x48, formClass B)
# Tall timber frontier weather vane post topped with spinning brass cups and striped windsock
# ---------------------------------------------------------------------------
def make_exp_snd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    sl = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]
    gl = R["glass"]
    soi = R["soil"]

    c.shadow_ellipse(11, 44, 8.5, 2.4, soi[0])

    # Stone anchor collar & knee-braced cedar weather-station mast (x=9..12, y=9..44)
    c.rect(6, 40, 15, 44, st[3])
    c.hline(6, 15, 40, st[5])
    c.rect(9, 9, 12, 39, wd[3])
    c.vline(9, 9, 39, cd[5])
    c.vline(12, 9, 39, dw[1])

    # Small louvered wooden barometer instrument box mounted mid-post (x=7..14, y=28..34)
    c.rect(7, 28, 14, 34, cd[4])
    c.hline(7, 14, 28, cd[5])
    c.rect(9, 30, 12, 32, gl[5])  # glass barometer dial
    c.px(10, 31, wh[6])

    # Spinning Brass 3-Cup Anemometer & Directional Weather Vane Arrow at Mast Top (y=3..11)
    c.vline(10, 3, 9, sl[5])
    # Directional brass weather-vane arrow (x=5..16, y=8)
    c.hline(5, 16, 8, yl[4])
    c.poly([(4, 8), (6, 6), (6, 10)], yl[5])   # Arrowhead pointing left-windward
    c.rect(15, 7, 17, 9, og[4])                # Tail fin
    # Spinning cross-arms & 3 hemispherical gleaming brass wind cups at y=4..5
    c.hline(5, 16, 5, sl[4])
    for cx_cup, col_cup in ((5, yl[5]), (10, yl[4]), (16, og[4])):
        c.ellipse(cx_cup, 4.5, 1.8, 1.5, col_cup)
        c.px(cx_cup - 1, 4, wh[6])

    # Side iron yardarm + Inflated Orange-and-White Striped Expedition Windsock streaming right (x=12..29, y=13..22)
    c.hline(12, 16, 14, sl[4])
    c.ellipse_ring(16, 17, 1.5, 3.0, sl[5], 20)  # Metal hoop mouth
    # Tapered billowing windsock tube (5 alternating orange & white stripes, x=17..29)
    for x in range(17, 30):
        t = (x - 17) / 12.0
        yc = 17 + int(round(1.6 * (t ** 1.4)))
        hh = max(1, int(round(3.0 - 1.8 * t)))
        stripe_is_orange = ((x - 17) // 3) % 2 == 0
        ramp = og if stripe_is_orange else cr
        for y in range(yc - hh, yc + hh + 1):
            if y == yc - hh:
                shade = 5 if stripe_is_orange else 6
            elif y == yc + hh:
                shade = 2 if stripe_is_orange else 3
            else:
                shade = 4 if stripe_is_orange else 5
            c.px(x, y, ramp[shade])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w02-exp-bnc (3x2 = 48x32, formClass B)
# Simple weathered cedar highland scenic-overlook bench with a pair of binoculars resting on seat
# ---------------------------------------------------------------------------
def make_exp_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    ku = R["kuro"]
    yl = R["yellow"]
    gl = R["glass"]
    cr = R["cream"]
    fol = R["foliage"]
    soi = R["soil"]

    c.shadow_under(5, 42, 27, 28, soi[0])

    # Stone-and-log overlook bench support legs (left x=7..11, right x=36..40, y=21..27)
    for lx0 in (7, 36):
        c.rect(lx0, 22, lx0 + 4, 27, st[3])
        c.vline(lx0, 22, 27, st[5])
        c.vline(lx0 + 4, 22, 27, st[1])
    # Tiny highland grass sprigs beside legs
    c.px(5, 26, fol[4])
    c.px(6, 25, fol[5])
    c.px(42, 26, fol[3])

    # Rear backrest uprights & two weathered split-cedar backrest rails (x=7..40, y=7..17)
    for ux in (8, 23, 38):
        c.rect(ux, 7, ux + 1, 18, wd[3])
        c.vline(ux, 7, 18, cd[4])
    for ry in (8, 12):
        c.rect(7, ry, 40, ry + 2, cd[4])
        c.hline(7, 40, ry, cd[5])
        c.hline(7, 40, ry + 2, wd[2])

    # 3/4 Weathered cedar seat planks (x=5..42, y=17..21) + front edge bevel + log armrests
    c.poly([(7, 17), (40, 17), (42, 21), (5, 21)], cd[4])
    c.hline(7, 40, 17, cd[5])
    c.hline(6, 41, 19, wd[3])  # gap between front & rear seat plank
    c.hline(5, 42, 22, wd[2])
    # Rustic log armrests on left & right ends
    c.poly([(5, 14), (8, 14), (7, 20), (4, 20)], cd[5])
    c.poly([(39, 14), (42, 14), (43, 20), (40, 20)], cd[4])

    # Folded trail map & Black-and-Brass Explorer Binoculars resting on right side of seat (x=25..36, y=15..20)
    c.poly([(24, 18), (29, 17), (30, 20), (25, 20)], cr[5])  # folded parchment map corner
    # Twin binocular barrels angled toward front-left overlook
    c.rect(29, 16, 34, 19, ku[2])
    c.hline(29, 34, 16, ku[4])
    c.px(31, 17, yl[4])  # brass center focus wheel
    c.px(29, 17, gl[6])  # left objective lens glint
    c.px(29, 19, gl[5])  # right objective lens glint

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w02-exp-cmp (3x3 = 48x48, formClass B, decal: true)
# Flat inlaid stone-and-brass frontier overlook compass rose medallion marking N/S/E/W
# ---------------------------------------------------------------------------
def make_exp_cmp() -> Canvas:
    c = Canvas(3, 3)  # 48x48 (decal:true -> flat walkable stone-and-brass pavement medallion!)
    fl = R["flagstone"]
    ln = R["lane"]
    st = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    cd = R["cedar"]
    tl = R["teal"]
    rd = R["red"]
    lw = R["lawn"]

    cx, cy = 23.5, 23.5
    rx_out, ry_out = 19.5, 18.5

    # Low-contrast carved granite & flagstone circular floor medallion (walkable ground contrast)
    for y in range(4, 44):
        for x in range(3, 45):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                r_norm = math.sqrt(d2)
                ang = math.atan2(dy, dx)
                # Subtle radial stone wedge joints
                joint = any(abs(ang - k * math.pi / 4.0) < 0.035 for k in range(-4, 5)) and 0.42 < r_norm < 0.86
                if r_norm > 0.93:
                    col = fl[1] if (dx + dy) > 0 else fl[4]
                elif 0.83 <= r_norm <= 0.90:
                    # Inlaid tarnished-bronze outer degree bezel ring
                    col = yl[3] if (x + y) % 3 != 0 else cd[4]
                elif joint:
                    col = fl[2]
                elif r_norm < 0.40:
                    col = ln[1]
                else:
                    col = fl[3] if (dx + dy) > 0.15 else fl[4]
                c.px(x, y, col)

    # Small meadow grass tufts hugging 4 outer stone corners so medallion blends on grass or stone
    for gx, gy in ((8, 10), (39, 10), (8, 37), (39, 37)):
        c.px(gx, gy, lw[3])
        c.px(gx + (1 if gx < 24 else -1), gy, lw[2])

    # 4 Ordinal Bronze Compass Points (NW, NE, SE, SW)
    for dx_s, dy_s in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        c.poly(
            [
                (23.5, 23.5),
                (23.5 + dx_s * 10, 23.5 + dy_s * 9.5),
                (23.5 + dx_s * 3, 23.5),
            ],
            cd[4] if dy_s < 0 else cd[3],
        )
        c.poly(
            [
                (23.5, 23.5),
                (23.5 + dx_s * 10, 23.5 + dy_s * 9.5),
                (23.5, 23.5 + dy_s * 3),
            ],
            cd[3] if dx_s < 0 else cd[2],
        )

    # 4 Principal Gilded-Brass Cardinal Star Points (N, S, E, W — split-faceted 3D brass inlay)
    # North point (y=7..23, tipped with crimson explorer north marker!)
    c.poly([(23.5, 7), (20.5, 23.5), (23.5, 23.5)], yl[4])
    c.poly([(23.5, 7), (26.5, 23.5), (23.5, 23.5)], og[3])
    c.poly([(23.5, 7), (22.0, 12), (25.0, 12)], rd[4])  # Crimson North needle tip
    # South point (y=24..40)
    c.poly([(23.5, 40), (20.5, 23.5), (23.5, 23.5)], yl[3])
    c.poly([(23.5, 40), (26.5, 23.5), (23.5, 23.5)], og[2])
    # West point (x=6..23)
    c.poly([(6, 23.5), (23.5, 20.5), (23.5, 23.5)], yl[4])
    c.poly([(6, 23.5), (23.5, 26.5), (23.5, 23.5)], og[3])
    # East point (x=24..41)
    c.poly([(41, 23.5), (23.5, 20.5), (23.5, 23.5)], yl[3])
    c.poly([(41, 23.5), (23.5, 26.5), (23.5, 23.5)], og[2])

    # Central inlaid turquoise & brass compass rose boss (cx=23.5, cy=23.5)
    c.ellipse(23.5, 23.5, 3.2, 3.0, yl[4])
    c.ellipse(23.5, 23.5, 2.0, 1.9, tl[3])
    c.px(23, 23, tl[5])

    # Tiny inlaid brass N / S / E / W cardinal tick marks on stone bezel
    c.vline(23, 5, 6, yl[5])
    c.vline(24, 5, 6, yl[4])
    c.vline(23, 41, 42, yl[3])
    c.hline(5, 6, 23, yl[4])
    c.hline(41, 42, 23, yl[3])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w02-exp-bln", 3, 4, "Class C", make_exp_bln),
    ("wf-w02-exp-gld", 3, 2, "Class B", make_exp_gld),
    ("wf-w02-exp-tel", 2, 3, "Class B", make_exp_tel),
    ("wf-w02-exp-dsk", 3, 2, "Class B", make_exp_dsk),
    ("wf-w02-exp-crn", 3, 4, "Class C", make_exp_crn),
    ("wf-w02-exp-chs", 2, 2, "Class B", make_exp_chs),
    ("wf-w02-exp-flg", 2, 3, "Class B", make_exp_flg),
    ("wf-w02-exp-snd", 2, 3, "Class B", make_exp_snd),
    ("wf-w02-exp-bnc", 3, 2, "Class B", make_exp_bnc),
    ("wf-w02-exp-cmp", 3, 3, "Class B (decal)", make_exp_cmp),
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
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 400
    hdr_h = 38
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "WF02 Ancient Shrine, Flora & Highland - Batch wf02_b07 Frontier Expedition Gear (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 31, 42, 255),
            outline=(86, 74, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 284
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 54, 255), outline=(122, 106, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 178, 255))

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
        if not rep.ok:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf02_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
