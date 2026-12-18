#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b01.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b01
Title: 야생 마구간·말먹이통·안장거치대·마차바퀴·마구간 간판 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left sunlight)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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
# 1. wf-w01-stb-tgh (3x2 = 48x32, Class B)
# Hewn timber frontier horse-stable watering and hay trough filled with golden straw and clear water.
# ---------------------------------------------------------------------------
def make_stb_tgh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    gl = R["glass"]
    sw = R["straw"]
    yl = R["yellow"]

    # Heavy notched timber skid feet under trough ends
    c.rect(6, 25, 11, 28, wd[2])
    c.vline(6, 25, 28, cd[3])
    c.rect(36, 25, 41, 28, wd[2])
    c.vline(36, 25, 28, cd[3])

    # 3/4 Trough top rim polygon (y=7..16)
    c.poly([(5, 7), (42, 7), (44, 16), (3, 16)], cd[4])
    c.hline(5, 42, 7, cd[5])
    c.hline(3, 44, 16, cd[3])

    # Left compartment: clear frontier spring water (x=6..24, y=9..14)
    c.poly([(7, 9), (24, 9), (24, 14), (5, 14)], gl[3])
    c.hline(7, 24, 9, dw[2])  # North inner trough shadow wall
    c.hline(7, 24, 10, gl[2])
    c.poly([(6, 11), (24, 11), (24, 14), (5, 14)], gl[4])
    # Crisp sunlit water ripples
    c.hline(9, 13, 12, gl[5])
    c.hline(16, 20, 13, gl[5])
    c.px(10, 12, gl[6])
    c.px(18, 11, gl[5])

    # Center timber divider plank (x=25..26, y=8..15)
    c.rect(25, 8, 26, 15, cd[4])
    c.vline(25, 8, 15, cd[5])

    # Right compartment: heaped golden hay mound rising above rim (x=27..42, y=5..15)
    c.poly([(27, 9), (40, 9), (42, 14), (27, 14)], sw[2])
    c.ellipse(34, 10, 7, 4, sw[3])
    c.ellipse(33, 9, 5.5, 3, sw[4])
    c.ellipse(32, 8, 3.5, 2, sw[5])
    # Individual hay straw wisps spilling over front & right edge
    for x0, y0, x1, y1, col in (
        (28, 11, 31, 7, sw[5]),
        (33, 12, 37, 8, yl[4]),
        (36, 14, 39, 18, sw[4]),
        (31, 14, 32, 18, sw[5]),
        (39, 11, 43, 12, sw[4]),
    ):
        c.line(x0, y0, x1, y1, col)

    # Trough front hewn timber elevation (y=17..25)
    c.rect(4, 17, 43, 25, wd[3])
    c.hline(4, 43, 17, dw[2])
    c.hline(4, 43, 21, wd[2])  # Plank seam
    c.hline(4, 43, 22, cd[4])
    c.hline(4, 43, 25, dw[1])
    # Wood grain knots
    c.hline(12, 15, 19, wd[4])
    c.hline(29, 33, 23, wd[4])
    c.px(19, 19, dw[2])

    # Forged iron corner & center reinforcing straps with rivets
    for sx in (5, 25, 41):
        c.rect(sx, 16, sx + 1, 25, st[2])
        c.vline(sx, 16, 25, st[3])
        c.px(sx, 18, st[5])
        c.px(sx, 23, st[4])

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    # Post-outline water & brass/iron glints
    c.px_if_opaque(10, 12, gl[6])
    c.px_if_opaque(17, 13, gl[6])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-stb-sdl (2x2 = 32x32, Class B)
# Sturdy oak saddle-horse rack draped with a stitched brown leather frontier riding saddle and bridle.
# ---------------------------------------------------------------------------
def make_stb_sdl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    cr = R["cream"]
    st = R["steel"]
    yl = R["yellow"]

    # Lower wooden tack shelf between A-frame legs (y=22..25)
    c.poly([(7, 22), (24, 22), (26, 25), (5, 25)], wd[3])
    c.hline(7, 24, 22, cd[4])
    # Brushes / grooming tin on lower shelf
    c.rect(11, 21, 14, 23, R["red"][3])
    c.hline(11, 14, 21, yl[4])
    c.rect(17, 22, 20, 23, R["straw"][4])

    # Sturdy A-frame oak legs (left & right)
    c.line(8, 10, 4, 28, wd[4])
    c.line(9, 10, 5, 28, cd[4])
    c.line(9, 11, 12, 27, wd[2])
    c.line(22, 10, 26, 28, wd[3])
    c.line(23, 10, 27, 28, wd[2])
    c.line(21, 11, 19, 27, wd[1])

    # Horizontal oak ridge beam protruding at both ends
    c.rect(4, 10, 27, 13, cd[4])
    c.hline(4, 27, 10, cd[5])

    # Cream wool fleece saddle blanket draped over ridge (x=8..23, y=9..20)
    c.poly([(8, 9), (23, 9), (24, 19), (7, 19)], cr[4])
    c.hline(8, 23, 9, cr[6])
    c.hline(7, 24, 19, R["red"][3])  # Crimson blanket border stripe
    c.hline(7, 24, 18, cr[5])

    # Stitched brown leather frontier riding saddle (x=9..22, y=6..18)
    # Saddle seat & side fender skirt
    c.poly([(9, 8), (22, 8), (22, 17), (10, 17)], ch[3])
    c.poly([(10, 8), (21, 8), (20, 13), (11, 13)], ch[4])
    # Raised front saddle horn/pommel (left) & curved cantle (right)
    c.rect(9, 5, 11, 9, ch[4])
    c.px(9, 4, ch[5])
    c.px(10, 4, ch[6])
    c.poly([(20, 6), (23, 6), (22, 10), (19, 10)], ch[5])
    # Gold/cream leather border stitching dots on saddle skirt
    for sx in range(11, 21, 2):
        c.px(sx, 16, cr[5])
    c.px(15, 11, ch[5])

    # Leather stirrup strap & gleaming steel stirrup iron hanging down center-front
    c.vline(15, 13, 21, ch[2])
    c.vline(16, 13, 21, ch[4])
    c.frame(14, 21, 17, 24, st[4])
    c.px(14, 21, st[5])

    # Coiled leather bridle & brass bit hanging from front-left beam peg
    c.rect(3, 11, 5, 12, cd[5])
    c.ellipse_ring(5, 16, 2, 3, ch[3], 24)
    c.px(5, 19, yl[4])

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(5, 19, yl[5])
    c.px_if_opaque(15, 14, yl[4])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-stb-sgn (2x3 = 32x48, Class B)
# Carved wooden wild-frontier stable welcome signpost topped with a painted horse crest and hanging lantern.
# ---------------------------------------------------------------------------
def make_stb_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    cr = R["cream"]
    st = R["steel"]
    sn = R["stone"]
    ms = R["moss"]
    yl = R["yellow"]
    og = R["orange"]

    # Mossy fieldstone plinth base around main post (x=4..16, y=38..44)
    c.ellipse(10, 42, 6, 3, sn[2])
    c.ellipse(9, 41, 5, 2.5, sn[4])
    c.px(6, 42, ms[3])
    c.px(7, 41, ms[4])
    c.px(13, 42, sn[5])

    # Sturdy vertical peeled-cedar post (x=8..11, y=7..41)
    c.rect(8, 7, 11, 41, wd[3])
    c.vline(8, 7, 41, cd[5])
    c.vline(9, 7, 41, cd[4])
    c.vline(11, 7, 41, wd[1])

    # Diagonal timber brace & horizontal crossarm extending right (x=6..28, y=12..14)
    c.line(12, 19, 18, 14, wd[3])
    c.line(12, 18, 17, 14, cd[4])
    c.rect(5, 12, 27, 14, wd[3])
    c.hline(5, 27, 12, cd[5])
    # Iron collar bands
    c.vline(12, 12, 14, st[3])
    c.vline(25, 12, 14, st[3])

    # Carved wooden Horse-Head Crest perched atop post/crossarm (x=7..16, y=3..11)
    c.poly([(8, 11), (14, 11), (13, 5), (9, 4)], ch[4])
    c.poly([(11, 4), (16, 6), (16, 8), (12, 8)], ch[5])  # Horse muzzle facing right
    c.vline(8, 5, 10, ch[6])  # Flowing carved mane highlight
    c.px(10, 3, ch[5])  # Pointed ear
    c.px(13, 6, dw[0])  # Carved eye

    # Hanging wooden welcome signboard suspended by iron chains (x=13..24, y=17..28)
    c.vline(15, 15, 17, st[4])
    c.vline(22, 15, 17, st[4])
    c.rect(13, 17, 24, 28, cd[3])
    c.frame(13, 17, 24, 28, wd[2])
    c.hline(14, 23, 18, cd[5])
    # Painted iron horseshoe icon & welcome bars on signboard
    c.vline(16, 20, 24, st[5])
    c.vline(21, 20, 24, st[4])
    c.hline(17, 20, 25, st[5])
    c.hline(16, 21, 27, cr[5])

    # Hanging brass trail lantern on outer hook (x=25..29, y=15..23)
    c.vline(27, 15, 16, st[3])
    c.hline(26, 28, 17, yl[3])
    c.rect(26, 18, 28, 21, og[4])
    c.hline(25, 29, 22, yl[2])

    c.shadow_under(4, 16, 44, 45, sn[1])
    c.outline_silhouette(dw[0])

    # Post-outline warm lantern flame & brass highlights
    c.px_if_opaque(27, 19, yl[5])
    c.px_if_opaque(27, 20, og[5])
    c.px_if_opaque(26, 17, yl[4])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-stb-crt (3x2 = 48x32, Class B)
# Weathered timber two-wheel frontier stable cart heaped with golden hay bales and red apples.
# ---------------------------------------------------------------------------
def make_stb_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    rd = R["red"]
    fl = R["foliage"]
    st = R["steel"]
    yl = R["yellow"]

    # Partial rear spoked wheel peeking above/behind cart axle
    c.ellipse_ring(21, 15, 5, 4, wd[2], 32)

    # Heaped golden hay bale & loose straw on left side of cart bed (x=6..24, y=5..16)
    c.poly([(7, 7), (21, 7), (23, 12), (5, 12)], sw[4])
    c.hline(8, 20, 7, sw[5])
    c.rect(6, 12, 22, 16, sw[3])
    # Twine bindings around hay bale
    c.vline(11, 7, 16, R["cha"][3])
    c.vline(18, 7, 16, R["cha"][3])
    # Loose straw wisps
    c.line(8, 6, 11, 4, sw[5])
    c.line(15, 6, 19, 5, yl[4])
    c.line(5, 11, 3, 13, sw[4])

    # Open cedar apple crate on right half of cart bed (x=22..34, y=8..16)
    c.poly([(22, 9), (33, 9), (34, 12), (23, 12)], cd[4])
    c.rect(23, 12, 34, 16, cd[3])
    # Glossy crimson & green frontier apples heaped in crate
    for ax, ay, acol, hcol in (
        (25, 9, rd[3], rd[5]),
        (28, 8, rd[3], yl[4]),
        (31, 9, fl[4], fl[6]),
        (24, 11, rd[2], rd[4]),
        (27, 11, rd[3], rd[5]),
        (30, 11, rd[2], rd[4]),
        (32, 11, rd[3], yl[4]),
    ):
        c.ellipse(ax, ay, 1.8, 1.6, acol)
        c.px(ax - 1, ay - 1, hcol)

    # 3/4 Slatted weathered timber cart bed & side rails (x=5..36, y=13..20)
    c.hline(5, 35, 13, cd[5])
    c.rect(5, 16, 35, 20, wd[3])
    c.hline(5, 35, 17, cd[4])
    for px0 in range(6, 35, 5):
        c.vline(px0, 13, 20, cd[4])
        c.px(px0, 16, st[4])

    # Twin timber pull shafts extending right + prop leg under front shaft
    c.line(35, 15, 44, 17, wd[3])
    c.line(35, 18, 45, 20, cd[4])
    c.line(35, 19, 45, 21, wd[2])
    c.rect(38, 20, 39, 27, wd[3])

    # Foreground spoked wooden cart wheel with iron tire (cx=19, cy=22, r=6)
    c.ellipse(19, 22, 6, 6, st[2])
    c.ellipse(19, 22, 4.8, 4.8, cd[4])
    c.ellipse(19, 22, 3.3, 3.3, dw[1])
    c.hline(15, 23, 22, cd[4])
    c.vline(19, 18, 26, cd[4])
    c.line(16, 19, 22, 25, wd[4])
    c.line(16, 25, 22, 19, wd[4])
    c.rect(18, 21, 20, 23, yl[3])

    c.shadow_under(8, 40, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(19, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-stb-hit (3x2 = 48x32, Class B)
# Rustic peeled-log frontier horse hitching rail post with coiled lead rope and wooden bucket.
# ---------------------------------------------------------------------------
def make_stb_hit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    st = R["steel"]
    gl = R["glass"]
    sn = R["stone"]

    # Tamped stone/earth post collars at base of both hitching posts
    for bx in (9, 37):
        c.ellipse(bx, 26, 4.5, 2, sn[3])
        c.ellipse(bx, 25.5, 3.5, 1.5, sn[4])

    # Left & Right notched cedar hitching posts (y=7..26)
    for px0 in (8, 36):
        c.rect(px0, 7, px0 + 3, 26, wd[3])
        c.vline(px0, 7, 26, cd[5])
        c.vline(px0 + 1, 7, 26, cd[4])
        # Cut log top end-grain
        c.hline(px0, px0 + 3, 7, cd[6])
        c.hline(px0 + 1, px0 + 2, 8, cd[4])

    # Horizontal peeled-bark hitching rail cross-log (x=4..43, y=11..14)
    c.rect(4, 11, 43, 14, cd[4])
    c.hline(4, 43, 11, cd[6])
    c.hline(4, 43, 12, cd[5])
    c.hline(4, 43, 14, wd[2])
    # Rope lashing wraps at post joints
    for lx in (8, 9, 10, 36, 37, 38):
        c.vline(lx, 10, 15, sw[3] if lx % 2 == 0 else sw[4])

    # Iron hitching rings & coiled hemp lead ropes dangling from rail
    for rx in (17, 27):
        c.rect(rx, 14, rx + 1, 16, st[4])
    # Left coiled lead rope loop + dangling tail
    c.ellipse_ring(17, 18, 2.5, 3, sw[4], 24)
    c.vline(16, 17, 22, sw[5])
    c.vline(19, 18, 24, sw[3])
    # Right shorter tied rope knot
    c.rect(27, 15, 28, 19, sw[4])
    c.px(27, 16, sw[5])

    # Banded oak watering bucket sitting beside right post (x=28..35, y=19..27)
    c.poly([(28, 20), (35, 20), (34, 27), (29, 27)], wd[3])
    c.vline(29, 20, 27, cd[4])
    c.hline(28, 35, 22, st[3])
    c.hline(29, 34, 26, st[2])
    # Clear water surface inside bucket top
    c.ellipse(31.5, 20, 3.2, 1.3, cd[5])
    c.hline(29, 34, 20, gl[4])
    c.px(30, 20, gl[6])
    # Curved iron bucket bail handle
    c.hline(29, 34, 18, st[4])
    c.px(28, 19, st[3])
    c.px(35, 19, st[3])

    c.shadow_under(6, 41, 27, 28, sn[1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(30, 20, gl[6])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-stb-hay (3x2 = 48x32, Class B)
# Stacked twine-bound golden hay bales with a leaning iron-pronged pitchfork.
# ---------------------------------------------------------------------------
def make_stb_hay() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cd = R["cedar"]
    sw = R["straw"]
    yl = R["yellow"]
    br = R["brick"]
    st = R["steel"]

    def draw_bale(x0: int, y0: int, w_b: int, top_h: int, front_h: int) -> None:
        # 3/4 Top plane of bale
        c.poly(
            [(x0 + 2, y0), (x0 + w_b, y0), (x0 + w_b - 2, y0 + top_h), (x0, y0 + top_h)],
            sw[4],
        )
        c.hline(x0 + 2, x0 + w_b, y0, sw[5])
        # Front vertical face of bale
        c.rect(x0, y0 + top_h + 1, x0 + w_b - 2, y0 + top_h + front_h, sw[3])
        c.hline(x0, x0 + w_b - 2, y0 + top_h + 1, sw[4])
        c.hline(x0, x0 + w_b - 2, y0 + top_h + front_h, sw[1])
        # Right shaded end face
        c.poly(
            [
                (x0 + w_b - 1, y0 + top_h),
                (x0 + w_b, y0),
                (x0 + w_b, y0 + front_h),
                (x0 + w_b - 1, y0 + top_h + front_h),
            ],
            sw[2],
        )
        # Straw texture dashes
        for ty in range(y0 + top_h + 2, y0 + top_h + front_h, 2):
            for tx in range(x0 + 1, x0 + w_b - 3, 4):
                c.hline(tx, tx + 1, ty, sw[5] if (tx + ty) % 3 == 0 else sw[2])
        # Twin red-hemp twine bindings wrapping top + front
        for off in (w_b // 3, (2 * w_b) // 3):
            c.line(x0 + off + 1, y0, x0 + off - 1, y0 + top_h, br[3])
            c.vline(x0 + off - 1, y0 + top_h + 1, y0 + top_h + front_h, br[2])

    # Bottom-left bale (x=4..22, y=14..26)
    draw_bale(4, 14, 18, 5, 7)
    # Bottom-right bale (x=22..40, y=15..27)
    draw_bale(22, 15, 18, 5, 7)
    # Upper stacked bale centered atop both (x=12..31, y=5..17)
    draw_bale(12, 5, 19, 5, 7)

    # Loose golden straw wisps scattered at base
    for lx0, ly0, lx1, ly1 in ((3, 26, 6, 28), (19, 27, 23, 28), (38, 26, 42, 27)):
        c.line(lx0, ly0, lx1, ly1, yl[4])

    # Leaning 3-prong iron pitchfork with ash wood handle on right (x=33..43, y=3..28)
    c.line(41, 4, 34, 21, cd[5])
    c.line(42, 4, 35, 21, cd[3])
    # Steel fork shoulder bar & 3 sharp tines resting at bottom-left of handle
    c.line(32, 20, 37, 22, st[4])
    c.line(32, 20, 30, 27, st[5])
    c.line(34, 21, 32, 28, st[4])
    c.line(37, 22, 35, 28, st[3])

    c.shadow_under(4, 41, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(30, 26, st[6])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-stb-shw (2x2 = 32x32, Class B)
# Compact frontier farrier stump workbench holding curved iron horseshoes, rasp, and glowing shoeing tongs.
# ---------------------------------------------------------------------------
def make_stb_shw() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]

    # Heavy oak tree-stump body with flared root claws (x=5..24, y=9..28)
    c.rect(6, 13, 23, 26, wd[3])
    # Root flares at base
    c.poly([(6, 23), (3, 28), (8, 28)], wd[3])
    c.poly([(23, 23), (26, 28), (21, 28)], wd[2])
    c.rect(12, 25, 17, 28, wd[2])
    # Furrowed vertical bark ridges
    for bx, bcol in ((7, cd[4]), (9, wd[2]), (12, wd[4]), (15, dw[2]), (18, wd[2]), (21, dw[1])):
        c.vline(bx, 14, 26, bcol)

    # Cut oak stump 3/4 top plane with concentric growth rings (cx=14.5, cy=11, rx=9, ry=4.5)
    c.ellipse(14.5, 11.5, 9, 4.5, wd[2])
    c.ellipse(14.5, 11, 8.2, 4, cd[5])
    c.ellipse_ring(14.5, 11, 5.5, 2.5, cd[4], 32)
    c.ellipse_ring(14.5, 11, 2.8, 1.3, cd[4], 20)
    c.px(14, 11, cd[3])

    # Side wooden nail box nailed to right of stump (x=23..28, y=16..22)
    c.rect(23, 17, 28, 22, cd[3])
    c.hline(23, 28, 17, cd[5])
    c.px(25, 16, st[4])
    c.px(27, 16, st[5])

    # Cool forged steel horseshoe on left of stump top
    c.ellipse_ring(9, 11, 2.2, 1.5, st[4], 18)
    c.px(11, 11, cd[5])  # Open heel of U-shoe

    # Steel farrier rasp file diagonally on rear top
    c.line(12, 8, 17, 9, st[3])
    c.hline(18, 19, 9, R["red"][3])  # Wooden rasp handle

    # Iron farrier tongs gripping a glowing red-hot horseshoe on front-right of stump
    c.line(21, 15, 16, 12, st[2])
    c.line(22, 14, 17, 11, st[3])
    # Hot horseshoe (base tone before outline, bright glow reinforced post-outline)
    c.hline(14, 17, 12, og[3])
    c.hline(14, 16, 10, og[4])
    c.px(13, 11, og[4])

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline glowing hot-iron highlights
    c.px_if_opaque(14, 10, yl[5])
    c.px_if_opaque(15, 10, og[5])
    c.px_if_opaque(13, 11, yl[4])
    c.px_if_opaque(15, 12, og[4])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-stb-dsk (3x2 = 48x32, Class B)
# Canopy-shaded timber stable registration counter with horse ledger, brass bell, and carrot basket.
# ---------------------------------------------------------------------------
def make_stb_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    md = R["midori"]
    yl = R["yellow"]
    og = R["orange"]
    fl = R["foliage"]

    # Rear shaded interior backdrop & corner canopy posts
    c.rect(7, 8, 40, 16, dw[1])
    for px0 in (6, 40):
        c.rect(px0, 7, px0 + 1, 27, wd[3])
        c.vline(px0, 7, 27, cd[4])

    # 3/4 Registration counter top plane (y=15..20) & panelled cedar front (y=21..28)
    c.poly([(5, 15), (42, 15), (43, 20), (4, 20)], cd[4])
    c.hline(5, 42, 15, cd[5])
    c.rect(5, 21, 42, 28, wd[3])
    c.hline(5, 42, 21, dw[2])
    for bx in (8, 20, 31):
        c.rect(bx, 23, bx + 8, 26, cd[3])
        c.hline(bx, bx + 8, 23, cd[4])

    # Open cream horse-registration ledger book & feather quill (x=14..24, y=15..19)
    c.rect(14, 16, 18, 19, cr[5])
    c.rect(19, 16, 23, 19, cr[6])
    c.vline(18, 16, 19, cd[2])
    c.hline(15, 17, 17, dw[2])
    c.hline(20, 22, 17, dw[2])
    c.hline(20, 22, 18, R["red"][3])
    # White feather quill standing in brass inkwell
    c.px(25, 18, yl[3])
    c.line(25, 17, 27, 14, R["white"][6])

    # Polished brass service bell on left of counter (x=9..11, y=16..18)
    c.hline(9, 11, 18, yl[3])
    c.hline(9, 11, 17, yl[4])
    c.px(10, 16, yl[5])

    # Woven wicker carrot basket on right side of counter/floor (x=32..41, y=15..20)
    c.ellipse(36, 18, 4, 2, R["straw"][3])
    for cx_car, cy_car in ((34, 16), (36, 16), (38, 17)):
        c.line(cx_car, cy_car + 1, cx_car + 1, cy_car, og[4])
        c.px(cx_car + 1, cy_car - 1, fl[5])

    # Sloped forest-green & cream striped canvas canopy roof (y=2..8)
    for y in range(2, 9):
        t = (y - 2) / 6.0
        xl = int(round(6 - 2 * t))
        xr = int(round(41 + 2 * t))
        for x in range(xl, xr + 1):
            stripe = ((x - xl) // 4) % 2
            ramp = md if stripe == 0 else cr
            shade = 5 if y <= 3 else (4 if y <= 6 else 3)
            c.px(x, y, ramp[min(len(ramp) - 1, shade)])
    # Scalloped valance fringe
    for x in range(4, 44):
        stripe = ((x - 4) // 4) % 2
        ramp = md if stripe == 0 else cr
        c.px(x, 9, ramp[2])
        if x % 2 == 0:
            c.px(x, 10, ramp[2])

    # Tiny hanging brass lantern under left canopy eave
    c.rect(8, 11, 9, 13, og[4])

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(10, 16, R["white"][6])
    c.px_if_opaque(8, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-stb-bed (2x3 = 32x48, Class B)
# Cozy pine frontier inn bunk dressed with emerald-and-tan patchwork wool quilt and traveler pack.
# ---------------------------------------------------------------------------
def make_stb_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    md = R["midori"]
    fl = R["foliage"]
    ch = R["cha"]
    yl = R["yellow"]

    # Arched pine headboard & rear posts (x=4..25, y=4..16)
    c.rect(4, 5, 6, 36, wd[3])
    c.vline(4, 5, 36, cd[5])
    c.rect(23, 5, 25, 36, wd[3])
    c.vline(23, 5, 36, cd[4])
    c.rect(6, 7, 23, 15, cd[4])
    c.hline(7, 22, 6, cd[5])
    for vx in (10, 14, 18):
        c.vline(vx, 7, 15, wd[3])

    # Plump cream linen pillow & turned-down sheet cuff (y=11..19)
    c.rect(8, 11, 21, 16, cr[5])
    c.hline(9, 20, 11, cr[6])
    c.hline(8, 21, 16, cr[3])
    # Folded cream sheet collar
    c.rect(6, 17, 23, 19, cr[5])
    c.hline(6, 23, 17, cr[6])

    # Emerald-and-tan patchwork wool quilt over mattress (x=6..23, y=20..35)
    for py_idx, y0 in enumerate((20, 25, 30)):
        for px_idx, x0 in enumerate((6, 12, 18)):
            is_green = (px_idx + py_idx) % 2 == 0
            ramp = md if is_green else ch
            base_s = 4 if px_idx < 2 else 3
            c.rect(x0, y0, min(23, x0 + 5), y0 + 4, ramp[base_s])
            c.hline(x0, min(23, x0 + 5), y0, ramp[min(len(ramp) - 1, base_s + 1)])
            # Patchwork cross-stitch corner knot
            c.px(x0, y0, fl[5] if is_green else cr[5])

    # Quilt front overhang & pine footboard + front legs (y=34..43)
    c.rect(4, 33, 6, 43, wd[3])
    c.vline(4, 33, 43, cd[5])
    c.rect(23, 33, 25, 43, wd[2])
    c.vline(23, 33, 43, cd[4])
    c.rect(6, 35, 23, 40, fw[4])
    c.hline(6, 23, 35, cd[5])
    c.hline(6, 23, 40, wd[2])

    # Buckled leather traveler pack resting against front-right footpost (x=18..28, y=34..44)
    c.ellipse(23, 40, 4.5, 4, ch[3])
    c.ellipse(22, 39, 3.2, 2.8, ch[4])
    c.rect(20, 36, 26, 38, ch[5])  # Top flap
    c.vline(21, 36, 42, ch[2])
    c.vline(25, 36, 42, ch[2])
    c.px(21, 39, yl[4])
    c.px(25, 39, yl[4])

    c.shadow_under(4, 28, 43, 45, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(21, 39, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-stb-mat (3x2 = 48x32, Class B, decal=True)
# Flat scatter of golden hay straws and pressed hoofprints on packed stable dirt.
# ---------------------------------------------------------------------------
def make_stb_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ea = R["earth"]
    sl = R["soil"]
    sw = R["straw"]

    # Flat ground decal: organic tamped stable dirt patches (NO vertical wall, NO black outline, NO shadow)
    patches = [
        (15, 16, 11, 7, ea[1]),
        (31, 15, 12, 8, ea[1]),
        (23, 18, 14, 8, ea[2]),
        (14, 15, 8, 5, ea[3]),
        (32, 16, 8, 5, ea[3]),
        (24, 14, 7, 4, ea[4]),
    ]
    for cx, cy, rx, ry, col in patches:
        c.ellipse(cx, cy, rx, ry, col)

    # Soft irregular dirt pebble speckles around perimeter
    for px0, py0, pcol in (
        (5, 19, ea[1]), (7, 10, ea[2]), (12, 24, ea[1]), (39, 10, ea[1]),
        (42, 18, ea[2]), (36, 24, ea[1]), (22, 8, ea[2]), (27, 25, ea[1]),
    ):
        c.rect(px0, py0, px0 + 1, py0, pcol)

    # Four pressed U-shaped horse hoofprints stamped into stable dirt
    def draw_hoofprint(hx: int, hy: int, facing_right: bool = True) -> None:
        if facing_right:
            pts_dark = [(hx, hy - 1), (hx + 1, hy - 2), (hx + 2, hy - 2), (hx, hy + 1), (hx + 1, hy + 2), (hx + 2, hy + 2), (hx - 1, hy)]
        else:
            pts_dark = [(hx, hy - 1), (hx - 1, hy - 2), (hx - 2, hy - 2), (hx, hy + 1), (hx - 1, hy + 2), (hx - 2, hy + 2), (hx + 1, hy)]
        for x, y in pts_dark:
            c.px(x, y, sl[1])
            c.px(x, y + 1, ea[4])  # Sunlit bottom lip of pressed print
        for x, y in pts_dark:
            c.px(x, y, sl[1])

    draw_hoofprint(12, 15, True)
    draw_hoofprint(20, 20, True)
    draw_hoofprint(28, 13, True)
    draw_hoofprint(36, 18, False)

    # Crisp scattered golden hay straws lying flat across dirt
    straws = [
        (8, 13, 13, 11, sw[4]),
        (9, 18, 14, 19, sw[3]),
        (16, 11, 21, 13, sw[5]),
        (18, 16, 24, 15, sw[4]),
        (23, 22, 28, 20, sw[4]),
        (25, 10, 30, 11, sw[3]),
        (31, 17, 35, 14, sw[5]),
        (33, 21, 39, 22, sw[4]),
        (14, 21, 17, 23, sw[3]),
        (38, 13, 42, 15, sw[4]),
    ]
    for x0, y0, x1, y1, scol in straws:
        c.line(x0, y0, x1, y1, scol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-stb-tgh", 3, 2, "Class B", make_stb_tgh),
    ("wf-w01-stb-sdl", 2, 2, "Class B", make_stb_sdl),
    ("wf-w01-stb-sgn", 2, 3, "Class B", make_stb_sgn),
    ("wf-w01-stb-crt", 3, 2, "Class B", make_stb_crt),
    ("wf-w01-stb-hit", 3, 2, "Class B", make_stb_hit),
    ("wf-w01-stb-hay", 3, 2, "Class B", make_stb_hay),
    ("wf-w01-stb-shw", 2, 2, "Class B", make_stb_shw),
    ("wf-w01-stb-dsk", 3, 2, "Class B", make_stb_dsk),
    ("wf-w01-stb-bed", 2, 3, "Class B", make_stb_bed),
    ("wf-w01-stb-mat", 3, 2, "Class B (decal)", make_stb_mat),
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
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 21, 18, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WF01 Wild Frontier - Batch wf01_b01 Frontier Stables, Tack & Carts (4x QA | fable-city.json)",
        fill=(244, 236, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 32, 28, 255),
            outline=(86, 76, 66, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 326
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 48, 44, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 58, 52, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 78, 70, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 78, 70, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 106, 92, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 36, 255), outline=(126, 112, 96, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(190, 176, 158, 255))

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
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
