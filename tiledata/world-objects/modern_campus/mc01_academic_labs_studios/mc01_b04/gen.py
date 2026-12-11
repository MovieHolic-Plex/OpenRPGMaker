#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b04.

Slug: mc01_academic_labs_studios / Batch: mc01_b04
Title: 미술·조소·도예실 이젤·석고상·물레·가마 (10)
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

from objectgen_v2.palette import load_palette  # noqa: E402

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


# ---------------------------------------------------------------------------
# 1. mc-w01-art-esl (2x3 = 32x48, Class B)
# Tall studio wooden A-frame easel holding a half-painted landscape canvas
# and hanging palette.
# ---------------------------------------------------------------------------
def make_art_esl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    kn = R["kinari"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    fl = R["foliage"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Rear third tripod support leg angling back-right (3/4 depth)
    c.line(16, 20, 22, 41, wd[2])
    c.line(17, 20, 23, 41, wd[1])

    # Central Beechwood Vertical Ratchet Mast (x=15..16, y=2..40)
    c.rect(15, 2, 16, 40, cd[4])
    c.vline(15, 2, 40, cd[5])

    # Front Splayed A-Frame Beechwood Legs (y=6..44) + Lower Crossbar (y=36)
    c.line(14, 6, 6, 44, cd[5])
    c.line(15, 6, 7, 44, cd[4])
    c.line(16, 6, 24, 44, cd[3])
    c.line(17, 6, 25, 44, wd[3])
    c.hline(9, 22, 36, cd[3])
    c.hline(9, 22, 35, cd[5])

    # Horizontal Canvas Support Tray Ledge (x=5..26, y=26..28)
    c.rect(5, 26, 26, 28, cd[4])
    c.hline(5, 26, 26, cd[6])
    c.hline(5, 26, 28, wd[2])
    # Paint smudges & resting brush on ledge
    c.px(9, 26, rd[4])
    c.px(12, 26, bl[4])
    c.hline(17, 22, 25, wd[3])
    c.px(23, 25, yl[4])

    # Stretched Studio Canvas on Easel (x=7..24, y=9..25)
    # 3/4 Left stretched linen edge thickness (x=7)
    c.vline(7, 9, 25, wh[6])
    # Primed off-white canvas ground (bottom-right still unpainted charcoal sketch!)
    c.rect(8, 9, 24, 25, kn[5])
    c.hline(8, 24, 9, wh[6])

    # Half-Painted Landscape Artwork (painted across upper & left 70%, raw sketch on bottom-right!):
    # Cerulean sky & sunlit clouds (x=8..21, y=10..15)
    c.rect(8, 10, 21, 15, bl[4])
    c.hline(8, 19, 10, bl[5])
    c.rect(10, 11, 13, 12, wh[6])  # fluffy cloud
    c.rect(17, 11, 19, 12, yl[5])  # warm sun
    # Distant violet-blue mountain peaks (y=14..18)
    c.poly([(8, 18), (13, 13), (18, 18)], nv[3])
    c.poly([(13, 18), (17, 14), (21, 18)], bl[3])
    # Lush green rolling foreground hills & pine tree on left (x=8..18, y=18..24)
    c.rect(8, 18, 17, 24, fl[4])
    c.hline(8, 15, 18, fl[5])
    c.vline(10, 16, 22, fl[2])
    c.hline(9, 11, 18, fl[3])
    # Unfinished pencil underdrawing lines on raw right-bottom canvas (x=18..23, y=17..24)
    c.line(18, 23, 23, 19, kn[2])
    c.hline(19, 22, 22, kn[3])

    # Top Sliding Wooden Canvas Clamp Block (x=13..18, y=7..8)
    c.rect(13, 7, 18, 8, cd[5])
    c.px(15, 8, dw[2])

    # Hanging Oval Wooden Thumb-Hole Artist Palette on Right Leg (x=22..28, y=29..35)
    c.ellipse(25.0, 32.0, 3.0, 3.2, cd[4])
    c.ellipse(24.8, 31.8, 2.2, 2.4, cd[5])
    c.px(26, 33, dw[1])  # thumb hole
    c.px(24, 30, rd[4])  # crimson dab
    c.px(26, 30, yl[4])  # cadmium yellow dab
    c.px(23, 32, bl[4])  # cobalt dab
    c.px(24, 34, og[4])  # orange dab

    c.outline_silhouette(dw[0], 4, 1, 29, 45)
    c.shadow_under(6, 26, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-art-bst (1x2 = 16x32, Class A)
# White plaster classical Greco-Roman bust resting on a square wooden studio
# plinth.
# ---------------------------------------------------------------------------
def make_art_bst() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wh = R["white"]
    cw = R["coolwhite"]
    sn = R["stone"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sh = R["asphalt"][0]

    # Square 3/4 Wooden Studio Plinth Pedestal (x=3..12, y=19..29)
    c.rect(3, 19, 12, 21, cd[5])  # 3/4 plinth top plane
    c.hline(3, 12, 19, cd[6])
    c.rect(3, 22, 12, 28, wd[3])  # plinth front face
    c.vline(3, 22, 28, cd[4])
    c.vline(12, 22, 28, wd[1])
    c.rect(4, 23, 11, 27, wd[2])  # recessed panel
    c.hline(2, 13, 28, wd[4])     # plinth base molding
    c.hline(2, 13, 29, dw[2])

    # Classical Matte-White Plaster Bust of Agrippa (y=3..19)
    # Round turned plaster socle foot (x=5..10, y=17..19)
    c.hline(5, 10, 19, wh[4])
    c.hline(6, 9, 18, wh[5])
    c.px(5, 19, wh[6])

    # Draped Greco-Roman Toga Shoulders & Chest Block (x=3..12, y=13..17)
    c.poly([(4, 13), (11, 13), (12, 16), (9, 17), (6, 17), (3, 16)], wh[5])
    c.poly([(3, 16), (6, 13), (7, 17)], wh[6])   # sunlit left shoulder fold
    c.poly([(9, 13), (12, 16), (9, 17)], cw[2])  # shaded right shoulder
    c.line(5, 14, 9, 16, cw[3])                  # diagonal toga drapery fold

    # Sculpted Neck & Sternocleidomastoid Shadow (x=6..9, y=11..12)
    c.rect(6, 11, 9, 12, wh[5])
    c.px(9, 12, cw[2])

    # Classical Roman Head, Strong Brow, Nose Bridge & Curly Hair Crown (x=5..10, y=3..10)
    c.rect(5, 4, 10, 10, wh[5])
    c.hline(6, 9, 3, wh[6])      # top hair curls
    c.vline(5, 4, 9, wh[6])      # sunlit left temple & cheek
    c.vline(10, 4, 9, cw[2])     # core shadow on right temple/jaw
    # Curly Roman hair texture bumps
    c.px(5, 3, wh[6])
    c.px(8, 3, cw[4])
    c.px(10, 4, cw[3])
    # Sculpted brow ridge, deep plaster eye-socket shadows, nose highlight & chin
    c.hline(6, 9, 6, wh[6])      # brow highlight
    c.px(6, 7, sn[3])            # left eye socket shadow
    c.px(9, 7, sn[3])            # right eye socket shadow
    c.vline(7, 7, 8, wh[6])      # crisp Roman nose bridge
    c.px(8, 8, cw[3])            # nose side shadow
    c.hline(7, 8, 9, cw[3])      # mouth shadow
    c.hline(6, 8, 10, wh[6])     # chin plane

    # Material-matched soft stone/wood contour
    c.outline_silhouette(sn[0], 1, 2, 14, 30)
    c.shadow_under(3, 14, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-art-tbl (4x2 = 64x32, Class B)
# Wide paint-splattered drafting table scattered with sketchpads, brush jars,
# and gouache tubes.
# ---------------------------------------------------------------------------
def make_art_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    wh = R["white"]
    gl = R["glass"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    gn = R["green"]
    pk = R["pink"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # Sturdy Wooden Trestle Legs & Lower Supply Stretcher Shelf (x=5..58, y=17..28)
    c.rect(8, 23, 55, 25, wd[3])
    c.hline(8, 55, 23, cd[4])
    # Rolled white canvas tubes stored on lower shelf
    c.hline(14, 27, 22, wh[5])
    c.hline(15, 28, 21, cr[5])
    for lx in (5, 21, 41, 56):
        c.rect(lx, 17, lx + 2, 28, wd[3])
        c.vline(lx, 17, 28, cd[4])
    c.hline(5, 58, 17, dw[1])  # under-lip shadow

    # Wide 3/4 Pine Studio Drafting Tabletop (x=2..61, y=7..16)
    c.rect(2, 7, 61, 14, cr[5])
    c.hline(2, 61, 7, cr[6])
    c.vline(2, 7, 14, cr[6])
    # Warm wood plank grain + front oak edge apron (y=15..16)
    c.hline(5, 58, 10, cr[4])
    c.hline(10, 52, 13, cr[4])
    c.hline(2, 61, 15, cd[4])
    c.hline(2, 61, 16, wd[3])

    # Vibrant Dried Paint Splatters across Studio Tabletop!
    for sx, sy, scol in (
        (6, 12, rd[4]), (23, 8, yl[4]), (24, 9, yl[4]), (38, 13, tl[4]),
        (39, 12, bl[4]), (57, 9, pk[4]), (33, 8, gn[4]), (19, 15, rd[3]),
    ):
        c.px(sx, sy, scol)

    # Left: Large Spiral Sketchpad with Charcoal Figure Study + Steel T-Square Ruler (x=7..21, y=8..13)
    c.rect(9, 8, 20, 13, wh[6])
    c.hline(9, 20, 8, st[2])   # top spiral binding
    c.line(12, 12, 15, 9, dw[3])
    c.line(15, 9, 17, 12, dw[3])
    # Aluminum T-square ruler lying diagonally on left
    c.vline(6, 8, 13, st[5])
    c.hline(6, 11, 9, st[4])

    # Center: Scattered Gouache Paint Tubes & Tinted Rinse Water Jar (x=25..40, y=7..13)
    c.hline(26, 29, 11, rd[4])
    c.px(30, 11, wh[6])
    c.hline(27, 30, 13, bl[4])
    c.px(26, 13, wh[6])
    c.hline(32, 35, 12, yl[4])
    c.px(36, 12, wh[6])
    # Glass brush-rinse jar with cyan-tinted water (x=37..40, y=7..11)
    c.rect(37, 7, 40, 11, gl[5])
    c.rect(38, 9, 39, 11, tl[4])
    c.px(37, 7, wh[6])

    # Right: Ceramic Jar Bristling with Paintbrushes + Watercolor Pan Box (x=44..57, y=3..13)
    c.rect(45, 7, 48, 12, cd[3])
    c.vline(45, 7, 12, cd[5])
    # Upright wooden brush handles & colorful bristle tips
    c.vline(45, 4, 6, cd[5])
    c.px(45, 3, rd[4])
    c.vline(47, 3, 6, wd[4])
    c.px(47, 2, bl[4])
    c.vline(48, 5, 6, cd[4])
    c.px(48, 4, yl[4])
    # Open 6-color watercolor pan palette box (x=51..58, y=9..13)
    c.rect(51, 9, 58, 13, wh[6])
    c.px(52, 10, rd[4])
    c.px(54, 10, yl[4])
    c.px(56, 10, bl[4])
    c.px(52, 12, gn[4])
    c.px(54, 12, pk[4])
    c.px(56, 12, tl[4])

    c.outline_silhouette(dw[0], 1, 1, 62, 29)
    c.shadow_under(5, 59, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-art-whl (2x2 = 32x32, Class B)
# Electric pottery wheel basin with wet terracotta clay vase spinning on
# wheelhead and splash pan.
# ---------------------------------------------------------------------------
def make_art_whl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kw = R["kawara"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]
    bk = R["brick"]
    sl = R["soil"]
    kn = R["kinari"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Three sturdy tubular steel legs of electric potter's wheel (y=17..28)
    for lx, ly1 in ((6, 28), (14, 28), (22, 26)):
        c.rect(lx, 17, lx + 1, ly1, st[3])
        c.vline(lx, 17, ly1, st[5])
        c.hline(lx, lx + 1, ly1, ku[1])

    # Electric Motor Deck Body in Slate-Blue Enamel (x=5..23, y=13..19)
    c.rect(5, 14, 23, 19, kw[3])
    c.hline(6, 22, 14, kw[5])
    c.hline(6, 22, 19, kw[1])

    # Wired Foot-Pedal Speed Controller on Floor at Right (x=23..28, y=23..28)
    c.line(21, 19, 24, 25, ku[2])  # power cord
    c.poly([(24, 24), (27, 24), (28, 28), (23, 28)], ku[3])
    c.hline(24, 27, 24, st[4])

    # Round 3/4 Removable Plastic Splash-Pan Basin (cx=14.0, cy=12.5, rx=9.5, ry=4.5)
    c.ellipse(14.0, 13.5, 9.5, 4.4, cw[2])  # outer rim depth
    c.ellipse(14.0, 12.2, 9.5, 4.2, cw[4])  # splash pan upper rim
    c.ellipse(14.0, 12.5, 8.0, 3.3, sl[2])  # wet clay slip interior trough
    # Wet yellow throwing sponge sitting inside right of splash pan
    c.rect(19, 12, 20, 13, yl[4])

    # Spinning Brushed-Aluminum Wheelhead Disc in Center (cx=14.0, cy=12.5, rx=5.2, ry=2.1)
    c.ellipse(14.0, 12.5, 5.2, 2.1, st[5])
    c.ellipse_ring(14.0, 12.5, 4.0, 1.5, cw[5], steps=24)

    # Freshly Thrown Wet Terracotta Clay Vase Spinning on Wheelhead (x=11..17, y=5..13)!
    c.ellipse(14.0, 10.2, 3.2, 2.6, bk[3])   # rounded clay belly
    c.ellipse(13.4, 9.8, 2.2, 2.0, bk[4])    # lit left clay curve
    c.rect(12, 6, 16, 8, bk[3])              # flared vase neck
    c.ellipse(14.0, 5.8, 2.4, 1.0, bk[5])    # 3/4 open clay rim
    c.hline(13, 15, 6, bk[1])                # hollow mouth interior
    # Glossy wet slip specular streak down left side of spinning clay!
    c.vline(12, 8, 11, kn[5])

    c.outline_silhouette(ku[0], 3, 3, 29, 29)
    c.shadow_under(6, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-art-kln (2x2 = 32x32, Class B)
# Top-loading cylindrical ceramic studio electric kiln wrapped in stainless
# steel bands with controller box.
# ---------------------------------------------------------------------------
def make_art_kln() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    cw = R["coolwhite"]
    cr = R["cream"]
    bk = R["brick"]
    kw = R["kawara"]
    ku = R["kuro"]
    og = R["orange"]
    rd = R["red"]
    gn = R["green"]
    sh = R["asphalt"][0]

    # Dark steel kiln floor stand legs (y=26..28)
    for lx in (6, 13, 20):
        c.rect(lx, 26, lx + 2, 28, ku[2])

    # Cylindrical Stainless-Wrapped Studio Kiln Body (x=5..22, y=8..26)
    c.rect(5, 9, 22, 25, st[4])
    c.ellipse(13.5, 25.0, 8.8, 2.6, st[3])  # curved cylindrical bottom skirt
    # Sunlit left stainless sheen & shaded right cylinder curve
    c.rect(6, 9, 9, 25, st[5])
    c.vline(7, 9, 25, cw[5])
    c.rect(19, 9, 22, 25, st[2])

    # Refractory Firebrick Rings & Tightening Bands (3 horizontal steel jacket bands!)
    for fy in (14, 20):
        c.hline(5, 22, fy, cr[4])      # cream insulating firebrick seam between bands
        c.px(6, fy, cr[5])
        c.px(21, fy, bk[3])
    # Worm-gear band clamps & black rubber spyhole plugs on front
    for py in (12, 17, 23):
        c.rect(10, py, 11, py, st[6])  # buckle
        c.px(15, py, ku[1])            # peephole plug

    # Thick Hinged Refractory Firebrick Octagonal/Round Top Lid (cx=13.5, cy=8.0, rx=9.0, ry=3.8)
    c.ellipse(13.5, 9.2, 9.0, 3.6, cr[3])   # thick 3/4 firebrick lid side rim
    c.ellipse(13.5, 7.8, 8.8, 3.5, cr[5])   # top refractory brick lid surface
    c.ellipse_ring(13.5, 7.8, 8.6, 3.4, cr[6], steps=36)
    # Brick mortar joint lines across kiln lid + front lift handle
    c.hline(7, 20, 7, cr[4])
    c.hline(8, 19, 9, cr[4])
    c.vline(13, 5, 10, cr[4])
    c.rect(11, 10, 15, 11, ku[2])  # insulated front lid handle

    # Side-Mounted Digital PID Kiln Controller Box on Right (x=22..27, y=12..22)
    c.rect(22, 12, 27, 22, kw[3])
    c.hline(22, 27, 12, kw[5])
    c.rect(23, 14, 26, 16, ku[1])  # digital LED pyrometer window
    # Keypad buttons
    c.px(24, 18, cw[5])
    c.px(26, 18, cw[5])
    c.px(24, 20, cw[4])

    c.outline_silhouette(ku[0], 3, 3, 29, 29)
    c.shadow_ellipse(15.0, 28.2, 10.5, 2.0, sh)

    # Glowing red 1080C pyrometer LED digits & warm orange peephole firing glow AFTER outline!
    c.hline(24, 25, 15, rd[4])
    c.px(26, 20, gn[4])
    c.px(15, 17, og[5])  # glowing orange ceramic firing spyhole!
    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-art-rck (2x3 = 32x48, Class B)
# Multi-tier steel wire art drying rack filled with colorful student
# watercolor sheets.
# ---------------------------------------------------------------------------
def make_art_rck() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    wh = R["white"]
    bl = R["blue"]
    og = R["orange"]
    fl = R["foliage"]
    pk = R["pink"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Rolling Steel Base Frame & 4 Swivel Casters (x=4..27, y=42..45)
    c.rect(4, 42, 27, 43, ku[2])
    c.hline(4, 27, 42, st[4])
    for wx in (5, 25):
        c.rect(wx, 44, wx + 1, 45, ku[1])

    # Rear & Front Vertical Steel Corner Uprights (x=4..5 & x=26..27, y=4..42)
    c.rect(4, 5, 5, 42, st[4])
    c.vline(4, 5, 42, cw[5])
    c.rect(26, 5, 27, 42, st[3])

    # Topmost 3/4 Wire Shelf (x=4..27, y=4..10) displaying a full wet Watercolor Painting!
    c.rect(4, 4, 27, 10, st[4])
    c.hline(4, 27, 4, cw[5])
    # Crisp white watercolor paper sheet lying flat on top shelf (x=6..25, y=5..9)
    c.rect(6, 5, 25, 9, wh[6])
    # Vibrant sunset-over-sea student watercolor wash inside white paper margin
    c.rect(8, 6, 23, 7, og[4])
    c.hline(11, 19, 6, yl[4])
    c.rect(8, 8, 23, 8, bl[4])
    c.hline(14, 21, 8, tl[4])

    # 8 Closely Stacked Wire Drying Trays Loaded with Colorful Student Sheets (y=12..40)
    washes = [
        (12, bl[4], fl[4]),
        (16, pk[4], yl[4]),
        (20, tl[4], bl[3]),
        (24, og[4], rd[4]),
        (28, fl[4], yl[4]),
        (32, bl[4], pk[4]),
        (36, yl[4], og[4]),
        (40, tl[4], fl[4]),
    ]
    for sy, c_left, c_right in washes:
        # Dark gap shadow between wire shelves
        c.hline(6, 25, sy - 1, ku[1])
        # Steel wire shelf front rod
        c.hline(5, 26, sy + 1, st[3])
        # Student paper sheet jutting slightly forward on wire tray
        c.hline(6, 24, sy, wh[6])
        c.hline(8, 15, sy, c_left)
        c.hline(16, 22, sy, c_right)

    c.outline_silhouette(ku[0], 3, 3, 28, 46)
    c.shadow_under(5, 28, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-art-snk (3x2 = 48x32, Class B)
# Deep ceramic utility sink counter stained with colorful paint splatters,
# tall gooseneck faucet, and sponges.
# ---------------------------------------------------------------------------
def make_art_snk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    ib = R["ibushi"]
    st = R["steel"]
    ku = R["kuro"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    sh = R["asphalt"][0]

    # Galvanized Steel Tubular Legs & Under-Sink Supply Rack (x=5..42, y=20..28)
    c.rect(7, 24, 40, 25, st[3])
    # Jugs of white acrylic gesso & blue brush soap under sink
    c.rect(10, 20, 14, 24, wh[5])
    c.hline(11, 13, 20, bl[4])
    c.rect(16, 21, 19, 24, bl[3])
    # Chrome P-trap drain pipe under center of basin
    c.vline(23, 21, 25, st[4])
    c.hline(23, 26, 25, st[3])
    for lx in (5, 30, 41):
        c.rect(lx, 18, lx + 1, 28, st[4])
        c.vline(lx, 18, 28, cw[5])

    # Deep Ceramic Utility Sink Tub + Right Drainboard Counter (x=3..44, y=7..21)
    # Backsplash ledge along rear (y=6..8)
    c.rect(3, 6, 44, 8, wh[6])
    c.hline(3, 44, 8, cw[3])

    # Deep White Ceramic Scrub Basin (x=3..31, y=9..21)
    c.rect(3, 9, 31, 21, cw[4])   # thick front ceramic apron (y=15..21)
    c.hline(3, 31, 15, wh[6])     # front basin rim highlight
    c.vline(3, 9, 21, wh[6])
    # Recessed inner tub cavity (x=5..29, y=9..14)
    c.rect(5, 9, 29, 14, cw[2])
    c.rect(6, 11, 28, 14, cw[3])
    c.px(17, 13, ku[2])           # drain strainer

    # Right Side Grooved Drainboard Counter (x=32..44, y=9..17)
    c.rect(32, 9, 44, 15, cw[5])
    for gy in (10, 12, 14):
        c.hline(33, 42, gy, cw[3])
    c.hline(32, 44, 16, ib[4])
    c.hline(32, 44, 17, ib[2])
    # Yellow & pink cellulose sponges + rinse cup drying on drainboard
    c.rect(34, 9, 37, 11, yl[4])
    c.rect(38, 11, 41, 13, pk[4])
    c.rect(40, 7, 42, 10, bl[4])

    # Tall Commercial Chrome Gooseneck Faucet & Wrist Blades (x=15..21, y=2..8)
    c.vline(17, 3, 8, st[5])
    c.hline(18, 20, 2, wh[6])
    c.vline(20, 3, 5, st[4])
    c.hline(14, 16, 7, st[5])  # cold tap handle
    c.hline(18, 20, 7, st[4])  # hot tap handle

    # Colorful Acrylic Paint Stains Splashed Inside Ceramic Basin & Down Front Rim!
    c.hline(9, 12, 12, tl[4])
    c.px(11, 13, bl[4])
    c.hline(21, 24, 13, rd[4])
    c.px(23, 12, pk[4])
    c.px(13, 16, tl[3])  # cyan drip over front ceramic apron!
    c.px(13, 17, tl[4])
    c.px(22, 16, rd[4])  # crimson smudge on front apron
    c.px(26, 14, yl[4])

    c.outline_silhouette(ku[0], 2, 1, 45, 29)
    c.shadow_under(5, 44, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-art-cab (3x2 = 48x32, Class B)
# Wide flat-file wooden map and drawing chest with shallow brass-pull drawers.
# ---------------------------------------------------------------------------
def make_art_cab() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    wh = R["white"]
    ku = R["kuro"]
    bl = R["blue"]
    sh = R["asphalt"][0]

    # 3/4 Warm Oak Flat-File Top Plane (x=3..44, y=6..13)
    c.rect(3, 6, 44, 12, cd[4])
    c.hline(3, 44, 6, cd[6])
    c.vline(3, 6, 12, cd[5])
    c.hline(6, 39, 9, cd[3])
    c.hline(3, 44, 13, fw[3])

    # Black artist portfolio case & rolled blueprint tube resting on top plane!
    c.rect(8, 7, 20, 11, ku[2])
    c.hline(8, 20, 7, ku[4])
    c.hline(12, 16, 11, ku[1])   # portfolio handle
    c.rect(27, 8, 39, 10, wh[6])  # rolled white Bristol/blueprint scroll
    c.hline(27, 39, 10, bl[4])
    c.px(27, 9, ku[2])            # roll hollow end

    # Main Oak Chest Chassis & Plinth Base (x=4..43, y=14..28)
    c.rect(4, 14, 43, 28, wd[2])
    c.vline(4, 14, 28, cd[4])
    c.vline(43, 14, 28, wd[1])
    c.rect(5, 27, 42, 28, dw[2])

    # 4 Wide Shallow Architectural Flat-File Drawers (y=15..26)
    for idx_d, dy in enumerate((15, 18, 21, 24)):
        c.rect(6, dy, 41, dy + 1, cd[3])
        c.hline(6, 41, dy, cd[5])
        c.hline(6, 41, dy + 2, dw[1])  # crisp drawer shadow gap
        # Second drawer slightly open peeking crisp white A1 drawing paper!
        if idx_d == 1:
            c.hline(8, 39, dy, wh[6])
        # Twin brass D-pulls on left & right + central brass label card holder
        c.hline(11, 13, dy + 1, yl[4])
        c.hline(34, 36, dy + 1, yl[4])
        c.rect(22, dy, 25, dy + 1, yl[3])
        c.hline(23, 24, dy + 1, wh[6])

    c.outline_silhouette(dw[0], 2, 5, 45, 29)
    c.shadow_under(5, 44, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-art-mnq (1x2 = 16x32, Class A)
# Small studio side pedestal holding a jointed wooden artist mannequin and
# terracotta fruit still-life.
# ---------------------------------------------------------------------------
def make_art_mnq() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    rd = R["red"]
    yl = R["yellow"]
    bk = R["brick"]
    sh = R["asphalt"][0]

    # Small Wooden Still-Life Studio Pedestal Table (x=2..13, y=17..29)
    c.rect(3, 20, 12, 29, wd[2])
    c.vline(3, 20, 29, cd[3])
    c.rect(4, 22, 11, 27, dw[2])
    # Pale blue-white draped still-life cloth overhanging 3/4 pedestal top (y=17..21)
    c.rect(2, 17, 13, 19, cw[5])
    c.hline(2, 13, 17, wh[6])
    c.hline(2, 13, 20, cw[3])
    c.px(4, 21, cw[4])
    c.px(11, 21, cw[2])

    # Left: Jointed Wooden Artist Drawing Mannequin on Steel Stand Pin (x=4..8, y=3..18)
    c.hline(4, 7, 18, cd[3])      # round wooden stand disc
    c.vline(6, 11, 17, st[4])     # steel support rod
    # Ovoid wooden head (x=5..7, y=3..5)
    c.rect(5, 3, 7, 5, cd[5])
    c.px(5, 3, cd[6])
    # Articulated wooden chest & pelvis with dark ball joints
    c.rect(5, 7, 7, 9, cd[4])
    c.px(6, 6, wd[2])             # neck ball joint
    c.px(6, 10, wd[2])            # waist ball joint
    c.hline(5, 7, 11, cd[4])      # pelvis
    # Dynamic posed wooden arms (left arm raised!) & legs
    c.line(4, 7, 3, 4, cd[5])     # raised left arm
    c.line(8, 7, 9, 10, cd[3])    # lowered right arm
    c.vline(5, 12, 16, cd[5])     # left leg
    c.line(7, 12, 8, 16, cd[3])   # right leg

    # Right: Terracotta Bowl & Apple / Golden Pear Still-Life (x=9..12, y=15..18)
    c.hline(9, 12, 18, bk[3])
    c.rect(9, 16, 10, 17, rd[4])   # crimson apple
    c.rect(11, 16, 12, 17, yl[4])  # golden pear

    c.outline_silhouette(dw[0], 1, 2, 14, 30)
    c.shadow_under(3, 14, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-art-clr (3x2 = 48x32, Class B, decal=True)
# Flat paint-splattered canvas studio floor drop cloth with vibrant red,
# yellow, and cyan drips.
# ---------------------------------------------------------------------------
def make_art_clr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kn = R["kinari"]
    cr = R["cream"]
    sn = R["stone"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    pk = R["pink"]
    og = R["orange"]

    # Flat Floor Decal (decal=True): zero vertical height, zero cast ground shadow!
    # Natural unbleached cotton canvas dropcloth with slightly organic folded corners
    c.poly([(3, 3), (44, 4), (45, 28), (2, 27)], kn[3])
    c.rect(4, 5, 43, 26, kn[4])

    # Stitched canvas hem & subtle low-contrast crease folds across floor cloth
    c.frame(4, 5, 43, 26, kn[2])
    c.line(8, 6, 18, 25, cr[4])
    c.line(29, 5, 37, 26, kn[3])
    for y in range(6, 26, 3):
        for x in range(6, 42, 4):
            c.px(x, y, cr[5] if ((x + y) % 2 == 0) else kn[3])

    # Corner brass eyelet grommets
    for gx, gy in ((5, 6), (42, 6), (5, 25), (42, 25)):
        c.px(gx, gy, sn[2])

    # Vibrant Studio Paint Puddles, Drips & Brush Wipes (Red, Yellow, Cyan, Magenta)!
    # Crimson red puddle top-left
    c.ellipse(12.0, 10.5, 3.0, 1.8, rd[3])
    c.hline(11, 13, 10, rd[4])
    c.px(16, 12, rd[4])
    c.px(9, 13, pk[3])

    # Bright cyan-blue splash bottom-center-left
    c.ellipse(21.5, 20.5, 3.4, 2.0, tl[3])
    c.hline(20, 22, 20, tl[4])
    c.px(17, 19, bl[4])
    c.px(26, 22, tl[4])

    # Cadmium yellow & orange paint drips top-right
    c.ellipse(34.5, 11.0, 2.8, 1.8, yl[4])
    c.px(34, 11, yl[5])
    c.px(31, 9, og[4])
    c.px(38, 13, yl[4])

    # Magenta & cobalt brush wipe strokes bottom-right
    c.hline(33, 37, 21, pk[3])
    c.hline(34, 38, 22, bl[3])
    c.px(29, 15, rd[4])
    c.px(24, 11, tl[4])
    c.px(13, 22, yl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-art-esl", 2, 3, "Class B", make_art_esl),
    ("mc-w01-art-bst", 1, 2, "Class A", make_art_bst),
    ("mc-w01-art-tbl", 4, 2, "Class B", make_art_tbl),
    ("mc-w01-art-whl", 2, 2, "Class B", make_art_whl),
    ("mc-w01-art-kln", 2, 2, "Class B", make_art_kln),
    ("mc-w01-art-rck", 2, 3, "Class B", make_art_rck),
    ("mc-w01-art-snk", 3, 2, "Class B", make_art_snk),
    ("mc-w01-art-cab", 3, 2, "Class B", make_art_cab),
    ("mc-w01-art-mnq", 1, 2, "Class A", make_art_mnq),
    ("mc-w01-art-clr", 3, 2, "Class B (decal)", make_art_clr),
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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b04 Art, Sculpture & Ceramics Studio (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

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
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("mc01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
