#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI04 batch si04_b03.

Slug: si04_sky_citadel_alchemy / Batch: si04_b03
Title: 천공 비행기사단 무기고·날개 갑주·창 기수대·훈련 허수아비 (10)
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
# 1. si-w04-knt-arm (2x3 = 32x48, Class A)
# Marble stand displaying gleaming silver-white plate armor with gilded wing pauldrons and azure cape.
# ---------------------------------------------------------------------------
def make_knt_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    sl = R["steel"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    cd = R["cedar"]
    st = R["stone"]

    # Octagonal white-marble & gilded-brass display pedestal (x=6..25, y=36..44)
    c.chamfer_rect(6, 38, 25, 44, 2, cw[2])
    c.chamfer_rect(7, 36, 24, 42, 2, wh[5])
    c.hline(9, 22, 36, wh[6])
    c.hline(8, 23, 42, ch[6])
    # Central cedar & brass stand post
    c.rect(15, 29, 16, 37, cd[3])
    c.hline(14, 17, 36, ch[6])

    # Flowing royal-azure knight cape draped behind armor (x=7..24, y=16..35)
    for y in range(16, 36):
        spread = (y - 16) // 4
        x0 = max(7, 9 - spread)
        x1 = min(24, 22 + spread)
        for x in range(x0, x1 + 1):
            col = bl[4] if x < 13 else (bl[3] if x < 19 else nv[2])
            c.px(x, y, col)
    c.hline(7, 24, 35, ch[6])  # gold-embroidered cape hem

    # Silver-white greaves / tassets hanging over stand (y=25..34)
    for lx in (11, 17):
        c.rect(lx, 25, lx + 3, 33, cw[4])
        c.vline(lx, 25, 33, wh[6])
        c.vline(lx + 3, 25, 33, sl[4])
        c.hline(lx, lx + 3, 28, ch[6])

    # Gleaming fluted silver-white cuirass breastplate (x=11..20, y=15..25)
    c.chamfer_rect(11, 15, 20, 25, 1, cw[4])
    c.rect(12, 15, 16, 24, wh[6])
    c.vline(19, 16, 24, sl[4])
    # Golden belt & winged cyan aether-gem chest emblem
    c.hline(11, 20, 24, ch[6])
    c.hline(13, 18, 18, ch[6])
    c.px(15, 18, tl[5]); c.px(16, 18, tl[4])
    c.px(12, 17, yl[5]); c.px(19, 17, yl[5])

    # Sculpted gilded-wing pauldrons sweeping outward & upward (left x=4..10, right x=21..27, y=11..19)
    # Left wing pauldron
    c.rect(7, 14, 10, 18, ch[6])
    c.line(10, 15, 4, 11, yl[5])
    c.line(10, 16, 5, 13, ch[6])
    c.line(10, 18, 6, 16, ch[5])
    c.px(4, 11, wh[6]); c.px(5, 12, wh[6])
    # Right wing pauldron
    c.rect(21, 14, 24, 18, ch[5])
    c.line(21, 15, 27, 11, yl[5])
    c.line(21, 16, 26, 13, ch[6])
    c.line(21, 18, 25, 16, ch[4])
    c.px(27, 11, wh[6]); c.px(26, 12, wh[5])

    # Visored silver-white knight helm with golden crest & ear-wings (x=10..21, y=4..14)
    c.chamfer_rect(12, 5, 19, 13, 2, cw[4])
    c.rect(13, 6, 15, 12, wh[6])
    c.vline(15, 4, 13, ch[6])
    c.px(15, 3, yl[5])
    # Dark T-visor slit
    c.hline(13, 18, 9, ink[1])
    c.vline(15, 9, 12, ink[1])
    # Miniature crisp white & gold helm wings
    c.vline(10, 5, 9, wh[6]); c.vline(11, 6, 10, ch[6])
    c.vline(21, 5, 9, wh[5]); c.vline(20, 6, 10, ch[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 45.0, 11.0, 1.8, st[1])

    # Post-outline gem & armor speculars
    c.px(15, 18, wh[6])
    c.px(13, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. si-w04-knt-lnc (3x3 = 48x48, Class A)
# Ornate blue-and-gold timber rack holding spiraling jousting sky-lances and feathered pennons.
# ---------------------------------------------------------------------------
def make_knt_lnc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["stone"]

    # Ornate blue-and-gold timber weapon rack base & upright side posts (x=6..41, y=22..44)
    # 3/4 Rack base trough (y=36..44)
    c.chamfer_rect(6, 37, 41, 44, 1, nv[2])
    c.rect(7, 36, 40, 39, cd[4])  # wooden socket bed top plane
    c.hline(7, 40, 36, cd[6])
    c.rect(7, 40, 40, 43, bl[3])
    c.hline(6, 41, 39, ch[6])
    c.hline(6, 41, 44, ch[5])
    # Golden winged medallion at front center of rack
    c.rect(22, 41, 25, 42, yl[5])
    c.hline(20, 27, 41, ch[6])

    # Side upright timber posts (x=7..9 and x=38..40, y=21..39)
    for px0 in (7, 38):
        c.rect(px0, 21, px0 + 2, 39, cd[3])
        c.vline(px0, 21, 39, cd[5])
        c.rect(px0, 20, px0 + 2, 21, ch[6])
        c.px(px0 + 1, 19, yl[5])

    # Rear notched upper rack bar (y=24..26)
    c.rect(10, 24, 37, 26, cd[3])
    c.hline(10, 37, 24, cd[5])
    c.hline(10, 37, 26, ch[5])

    # 6 Tall spiraling jousting sky-lances with vamplates & fluttering pennons
    lance_xs = [12, 17, 21, 26, 30, 35]
    for idx, lx in enumerate(lance_xs):
        # Butt & grip below vamplate (y=31..38)
        c.vline(lx, 31, 38, wd[3])
        c.vline(lx + 1, 31, 38, cd[5])
        # Conical gleaming brass/silver vamplate hand-guard (y=28..30)
        v_col = ch[6] if idx % 2 == 0 else wh[5]
        v_shd = ch[4] if idx % 2 == 0 else cw[3]
        c.hline(lx - 1, lx + 2, 30, v_shd)
        c.hline(lx - 1, lx + 2, 29, v_col)
        c.hline(lx, lx + 1, 28, yl[5] if idx % 2 == 0 else wh[6])
        # Spiraling blue-and-white / gold-and-white jousting lance shaft (y=8..27)
        for sy in range(8, 28):
            stripe = ((sy + idx * 2) // 3) % 2 == 0
            if idx % 2 == 0:
                c_l = wh[6] if stripe else bl[4]
                c_r = cw[3] if stripe else bl[2]
            else:
                c_l = yl[5] if stripe else wh[6]
                c_r = ch[5] if stripe else cw[3]
            c.px(lx, sy, c_l)
            c.px(lx + 1, sy, c_r)
        # Sharp silver-aether lance tip (y=3..7)
        c.vline(lx, 3, 7, wh[6])
        c.vline(lx + 1, 4, 7, tl[4])
        # Fluttering feathered pennon flag right below tip (y=8..12)
        p_col = bl[4] if idx % 2 == 0 else ch[6]
        p_hi = tl[5] if idx % 2 == 0 else yl[5]
        c.hline(lx + 2, lx + 4, 8, p_hi)
        c.hline(lx + 2, lx + 4, 9, p_col)
        c.hline(lx + 2, lx + 3, 10, p_col)

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 45.2, 18.5, 2.0, st[1])

    for lx in lance_xs[::2]:
        c.px(lx, 4, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. si-w04-knt-dum (2x3 = 32x48, Class A)
# Padded wooden quintain training dummy painted with azure crest and swinging shield arm.
# ---------------------------------------------------------------------------
def make_knt_dum() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    sl = R["steel"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    sw = R["straw"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    ak = R["aka"]
    st = R["stone"]

    # Cross-timber weighted quintain stand base (x=6..25, y=36..44)
    c.chamfer_rect(6, 38, 25, 44, 2, wd[2])
    c.chamfer_rect(7, 37, 24, 42, 2, cd[4])
    c.hline(9, 22, 37, cd[6])
    # Angled timber knee braces & brass swivel collar around central post
    c.rect(14, 29, 17, 40, wd[3])
    c.vline(14, 29, 40, cd[5])
    c.line(13, 34, 9, 40, cd[4])
    c.line(18, 34, 22, 40, wd[2])
    c.rect(13, 31, 18, 33, ch[5])
    c.hline(13, 18, 31, ch[7])

    # Horizontal rotating wooden cross-arm behind/through dummy shoulders (x=3..28, y=15..17)
    c.rect(3, 15, 28, 17, cd[4])
    c.hline(3, 28, 15, cd[6])
    c.hline(3, 28, 17, wd[2])

    # LEFT ARM: Swinging azure-and-gold practice kite shield (x=3..9, y=13..24)
    c.chamfer_rect(3, 13, 9, 23, 1, ch[6])
    c.rect(4, 14, 8, 22, bl[4])
    c.vline(4, 14, 21, bl[5])
    c.px(6, 24, ch[5])
    c.rect(5, 17, 7, 19, yl[5])  # central shield boss

    # RIGHT ARM: Hanging rope & leather counterweight sandbag (x=25..29, y=18..26)
    c.vline(27, 18, 20, ch[5])
    c.chamfer_rect(25, 21, 29, 26, 1, ak[4])
    c.vline(25, 22, 25, ak[6])
    c.hline(26, 28, 21, ch[6])

    # Quilted straw-and-canvas padded torso painted with azure winged target crest (x=11..20, y=13..29)
    c.chamfer_rect(11, 13, 20, 29, 1, sw[4])
    c.rect(11, 14, 14, 28, cr[5])
    c.vline(20, 14, 28, sw[2])
    # Rope bindings at waist & neck
    c.hline(11, 20, 13, ak[5])
    c.hline(11, 20, 28, ak[4])
    # Painted azure target ring & golden wing mark on dummy chest
    c.ellipse(15.5, 20.5, 3.4, 3.4, bl[4])
    c.ellipse(15.5, 20.5, 1.8, 1.8, wh[6])
    c.px(15, 20, yl[5])

    # Padded burlap dummy head & dented steel practice helm (x=12..19, y=4..12)
    c.rect(13, 8, 18, 12, sw[4])
    c.vline(13, 8, 12, sw[5])
    # Practice steel cap
    c.ellipse(15.5, 6.8, 3.8, 2.5, sl[4])
    c.hline(13, 17, 5, sl[6])
    c.hline(12, 19, 8, sl[3])
    c.px(14, 5, wh[6])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 45.0, 11.0, 1.8, st[1])
    return c


# ---------------------------------------------------------------------------
# 4. si-w04-knt-tgt (2x3 = 32x48, Class A)
# Woven straw archery target painted in blue-and-gold concentric rings on tripod.
# ---------------------------------------------------------------------------
def make_knt_tgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    tl = R["teal"]
    sw = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["stone"]

    # Cedar timber tripod easel legs & top apex (y=3..44)
    # Rear middle support leg
    c.vline(16, 30, 42, wd[2])
    c.vline(17, 30, 42, wd[3])
    # Front splayed left & right legs
    c.line(11, 28, 6, 44, cd[5])
    c.line(12, 28, 7, 44, cd[3])
    c.line(20, 28, 25, 44, cd[4])
    c.line(21, 28, 26, 44, wd[2])
    c.hline(8, 23, 37, cd[4])
    # Top tripod apex above straw boss
    c.rect(14, 3, 17, 8, cd[4])
    c.vline(14, 3, 8, cd[6])
    c.hline(14, 17, 5, ch[6])

    # Thick 3/4 woven straw target boss (cx=15.5, cy=19.5)
    # Visible 3/4 straw rim thickness on right & bottom
    c.ellipse(17.0, 20.2, 10.2, 10.2, sw[3])
    c.ellipse(16.2, 19.6, 10.2, 10.2, sw[4])
    # Concentric celestial archery target rings on front face (cx=15.0, cy=19.0)
    c.ellipse(15.0, 19.0, 9.6, 9.6, wh[5])
    c.ellipse(15.0, 19.0, 7.6, 7.6, nv[2])
    c.ellipse(15.0, 19.0, 5.6, 5.6, bl[4])
    c.ellipse(15.0, 19.0, 3.6, 3.6, rd[3])
    c.ellipse(15.0, 19.0, 1.8, 1.8, yl[5])
    c.px(15, 19, ch[6])

    # Horizontal timber support pegs holding target boss at y=30
    c.rect(8, 29, 10, 31, ch[6])
    c.rect(21, 29, 23, 31, ch[5])

    # Two feathered practice arrows embedded cleanly in the bullseye / inner ring
    # Arrow 1 (angled from top-left into bullseye at 15, 19)
    c.line(7, 14, 14, 18, cd[6])
    c.px(6, 13, wh[6]); c.px(7, 13, tl[5]); c.px(6, 14, tl[5])
    # Arrow 2 (angled into red/gold ring at 16, 21)
    c.line(8, 18, 15, 21, cd[5])
    c.px(7, 17, wh[6]); c.px(8, 17, bl[5]); c.px(7, 18, wh[6])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(16.0, 45.0, 11.5, 1.8, st[1])

    c.px(15, 18, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. si-w04-knt-sad (3x2 = 48x32, Class B)
# Padded cedar saddle horse draped with an ornate azure-and-gold winged-mount riding saddle.
# ---------------------------------------------------------------------------
def make_knt_sad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    cd = R["cedar"]
    wd = R["wood"]
    ak = R["aka"]
    st = R["stone"]

    # Cedar timber A-frame saddle horse stand (x=7..40, y=11..28)
    # Lower slatted gear shelf between A-frames (y=23..25)
    c.rect(11, 23, 36, 25, wd[3])
    c.hline(11, 36, 23, cd[4])
    # Coiled leather strap sitting on lower shelf
    c.ellipse(23.5, 23.0, 4.0, 1.4, ak[4])
    c.px(24, 23, ch[6])

    # Left & right A-frame cedar trestle legs
    for lx0, lx1 in ((8, 12), (35, 39)):
        c.line(lx0 + 2, 11, lx0, 28, cd[5])
        c.line(lx0 + 3, 11, lx0 + 1, 28, cd[3])
        c.line(lx0 + 2, 11, lx1, 28, wd[3])
        c.hline(lx0, lx1, 21, cd[4])
    # Exposed ends of horizontal padded ridge beam (x=6..41, y=11..13)
    c.rect(7, 11, 40, 13, cd[5])
    c.hline(7, 40, 11, cd[6])
    c.rect(6, 11, 8, 13, ch[6])
    c.rect(39, 11, 41, 13, ch[5])

    # Ornate quilted royal-azure & white-fleece saddle blanket draped over beam (x=13..34, y=9..21)
    c.chamfer_rect(13, 9, 34, 21, 1, wh[5])  # white fleece lining border
    c.rect(14, 9, 33, 19, bl[4])
    c.hline(14, 33, 9, bl[5])
    # Diamond quilting & golden hem with winged corner emblem
    for qx in range(16, 32, 4):
        c.px(qx, 15, nv[2])
        c.px(qx + 2, 17, nv[2])
    c.hline(14, 33, 19, ch[6])
    for tx in range(14, 34, 3):
        c.px(tx, 20, yl[5])

    # Winged-mount (griffin / pegasus) leather & gilded-brass aerial saddle (x=16..31, y=4..15)
    # Contoured leather seat with wing-harness shoulder cutouts
    c.chamfer_rect(17, 7, 30, 14, 1, ak[3])
    c.chamfer_rect(18, 7, 29, 12, 1, ak[5])
    # Soaring gilded wing-shaped high pommel on left (x=15..19, y=4..10)
    c.line(18, 9, 15, 4, yl[5])
    c.line(19, 9, 16, 4, ch[6])
    c.rect(17, 6, 19, 10, ch[6])
    c.px(18, 7, tl[5])  # cyan sky-gem in pommel
    # Gilded cantle crest on right (x=28..32, y=5..10)
    c.line(29, 9, 31, 5, yl[5])
    c.rect(28, 6, 30, 10, ch[6])

    # Leather stirrup strap & gleaming golden stirrup iron hanging down center (x=22..25, y=13..23)
    c.vline(23, 13, 20, ak[2])
    c.vline(24, 13, 20, ak[4])
    c.frame(22, 20, 25, 23, ch[6])
    c.hline(22, 25, 23, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 29.2, 17.5, 1.8, st[1])

    c.px(15, 4, wh[6])
    c.px(18, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. si-w04-knt-shd (3x2 = 48x32, Class B)
# Marble-and-brass shield rack displaying three gleaming white-and-gold heraldic kite shields.
# ---------------------------------------------------------------------------
def make_knt_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    st = R["stone"]

    # Stepped white-marble & gilded-brass display plinth (x=4..43, y=22..28)
    c.chamfer_rect(4, 23, 43, 28, 1, cw[3])
    c.chamfer_rect(5, 22, 42, 26, 1, wh[5])
    c.hline(6, 41, 22, wh[6])
    c.hline(5, 42, 27, ch[6])

    # Gleaming brass rear support posts & horizontal rack bar (x=6..41, y=8..23)
    for px_post in (6, 41):
        c.vline(px_post, 8, 23, ch[6])
        c.px(px_post, 7, yl[5])
    c.hline(6, 41, 10, ch[6])
    c.hline(6, 41, 11, ch[4])

    # Three gleaming white-and-gold heraldic sky-knight kite shields (x=9..16, 20..27, 31..38)
    shield_xs = [9, 20, 31]
    for idx, sx in enumerate(shield_xs):
        # Tapered kite shield silhouette (width 8 at top y=6..16, tapering to tip at y=24)
        for y in range(6, 25):
            if y <= 15:
                in_w = 0
            else:
                in_w = (y - 15) // 2
            x0 = sx + in_w
            x1 = sx + 7 - in_w
            if x0 <= x1:
                # Gold border + alabaster/azure field
                c.hline(x0, x1, y, ch[6])
                if x1 - x0 >= 2 and 6 < y < 23:
                    for fx in range(x0 + 1, x1):
                        if idx == 1:
                            # Center commander shield: royal azure & white halved field
                            fcol = wh[6] if fx < sx + 4 else bl[4]
                        elif idx == 0:
                            fcol = wh[6] if fx < sx + 4 else cw[4]
                        else:
                            fcol = bl[4] if (y < 14) else wh[5]
                        c.px(fx, y, fcol)
        c.hline(sx + 1, sx + 6, 6, yl[5])

        # Distinct winged knighthood heraldry on each shield
        cx_s = sx + 3
        if idx == 0:
            # Left: Golden winged cross & azure chief
            c.vline(cx_s, 9, 18, ch[6])
            c.vline(cx_s + 1, 9, 18, yl[5])
            c.hline(sx + 2, sx + 5, 12, bl[4])
            c.px(cx_s, 12, yl[5])
        elif idx == 1:
            # Center: Grand golden wings & luminous cyan sky-gem boss
            c.line(cx_s, 13, sx + 1, 9, yl[5])
            c.line(cx_s + 1, 13, sx + 6, 9, yl[5])
            c.rect(cx_s, 12, cx_s + 1, 14, tl[5])
        else:
            # Right: Golden chevron & white wing-star
            c.line(sx + 2, 15, cx_s, 13, yl[5])
            c.line(cx_s + 1, 13, sx + 5, 15, yl[5])
            c.rect(cx_s, 9, cx_s + 1, 10, wh[6])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 29.2, 20.0, 1.8, st[1])

    c.px(23, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w04-knt-trp (2x2 = 32x32, Class B)
# Velvet-draped marble stand showcasing a winged golden tournament chalice.
# ---------------------------------------------------------------------------
def make_knt_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    st = R["stone"]

    # White-marble display pedestal (x=7..24, y=16..28)
    c.chamfer_rect(7, 25, 24, 28, 1, cw[3])
    c.hline(8, 23, 25, wh[6])
    c.rect(9, 17, 22, 24, wh[5])
    c.vline(9, 17, 24, wh[6])
    c.vline(21, 17, 24, cw[3])
    c.vline(22, 17, 24, cw[2])

    # Royal crimson velvet runner draped over top & hanging down front with gold tassels (x=8..23, y=15..24)
    c.chamfer_rect(8, 15, 23, 18, 1, rd[3])
    c.hline(9, 22, 15, rd[4])
    # Hanging front velvet tabard
    c.rect(12, 17, 19, 23, rd[2])
    c.rect(13, 17, 17, 22, rd[3])
    c.hline(12, 19, 23, ch[6])
    for tx in (12, 15, 18):
        c.px(tx, 24, yl[5])

    # Winged golden tournament chalice on top (x=6..25, y=3..16)
    # Stepped golden base & stem
    c.hline(12, 19, 16, ch[5])
    c.hline(13, 18, 15, yl[5])
    c.rect(15, 11, 16, 14, ch[6])
    c.hline(14, 17, 13, yl[5])

    # Deep gleaming golden chalice bowl (x=11..20, y=5..11)
    c.chamfer_rect(11, 5, 20, 11, 2, ch[6])
    c.rect(12, 5, 15, 10, yl[4])
    c.vline(12, 6, 9, yl[5])
    c.vline(19, 6, 10, og[3])
    # 3/4 Elliptical chalice rim
    c.ellipse(15.5, 5.0, 4.8, 1.5, yl[5])
    c.hline(13, 18, 5, ch[4])
    # Inset cyan sky-crystal gem in front of chalice
    c.rect(15, 8, 16, 9, tl[5])

    # Sweeping golden feather-wing handles unfurling left & right (x=6..10 and x=21..25, y=3..10)
    c.line(10, 9, 6, 4, yl[5])
    c.line(10, 10, 7, 6, ch[6])
    c.line(10, 8, 8, 4, yl[5])
    c.line(21, 9, 25, 4, yl[5])
    c.line(21, 10, 24, 6, ch[6])
    c.line(21, 8, 23, 4, ch[7])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 29.2, 9.8, 1.6, st[1])

    # Post-outline trophy gleam & gem sparkle
    c.px(13, 7, wh[6])
    c.px(15, 8, wh[6])
    c.px(6, 4, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. si-w04-knt-bnr (3x4 = 48x64, Class A)
# Matched gilded lance poles flying crisp white-and-azure winged knighthood standards.
# ---------------------------------------------------------------------------
def make_knt_bnr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    st = R["stone"]

    # Twin sculpted white-marble & gilded-brass standard bases (left cx=13.5, right cx=33.5, y=50..60)
    for bx in (8, 28):
        c.chamfer_rect(bx, 54, bx + 11, 60, 2, cw[2])
        c.chamfer_rect(bx + 1, 51, bx + 10, 58, 2, wh[5])
        c.hline(bx + 2, bx + 9, 51, wh[6])
        c.hline(bx + 1, bx + 10, 58, ch[6])
        c.rect(bx + 4, 49, bx + 7, 52, ch[6])
        c.hline(bx + 4, bx + 7, 49, yl[5])

    # Matched tall gilded lance poles, crossbars, and winged spearhead finials
    for idx, px_pole in enumerate((13, 33)):
        # Lower pole visible beneath banner tails (y=42..49) & upper pole (y=4..12)
        c.vline(px_pole, 4, 50, ch[6])
        c.vline(px_pole + 1, 4, 50, ch[4])
        # Winged golden spearhead finial (y=2..8)
        c.vline(px_pole, 2, 6, yl[5])
        c.vline(px_pole + 1, 3, 6, ch[6])
        c.line(px_pole - 1, 7, px_pole - 3, 5, yl[5])
        c.line(px_pole + 2, 7, px_pole + 4, 5, ch[6])
        c.px(px_pole, 6, tl[5])
        # Horizontal gilded banner crossbar & end knobs (y=10..11)
        c.hline(px_pole - 7, px_pole + 8, 10, yl[5])
        c.hline(px_pole - 7, px_pole + 8, 11, ch[5])
        # Golden hanging tassel cords on outer edges
        c.vline(px_pole - 7, 12, 16, ch[6]); c.px(px_pole - 7, 17, yl[5])
        c.vline(px_pole + 8, 12, 16, ch[5]); c.px(px_pole + 8, 17, yl[5])

        # Long swallowtail knighthood banner cloth (x = px_pole-5 .. px_pole+6, y=12..45)
        bx0 = px_pole - 5
        bx1 = px_pole + 6
        for y in range(12, 46):
            # Swallowtail V-notch cutout at bottom (y=39..45)
            notch = max(0, (y - 38))
            for x in range(bx0, bx1 + 1):
                dist_mid = min(abs(x - px_pole), abs(x - (px_pole + 1)))
                if y >= 39 and dist_mid < notch:
                    continue
                # Gold border along sides & swallowtail hem
                is_edge = (x == bx0 or x == bx1 or (y >= 39 and dist_mid == notch))
                if is_edge:
                    col = ch[6] if x <= px_pole else ch[5]
                else:
                    # Gentle vertical cloth wave shading
                    wave = (x - bx0) % 5
                    if idx == 0:
                        # Left standard: Crisp alabaster-white field
                        col = wh[6] if wave in (0, 1) else (wh[5] if wave in (2, 3) else cw[3])
                    else:
                        # Right standard: Royal sky-azure field
                        col = bl[5] if wave == 0 else (bl[4] if wave in (1, 2) else (bl[3] if wave == 3 else nv[2]))
                c.px(x, y, col)

        # Embroidered Winged Knighthood Crest in center of each standard (y=18..31)
        if idx == 0:
            # Azure & gold soaring winged sword crest on white banner
            c.vline(px_pole, 18, 31, bl[4])
            c.vline(px_pole + 1, 18, 31, bl[3])
            c.hline(px_pole - 2, px_pole + 3, 21, ch[6])
            c.line(px_pole - 1, 25, px_pole - 3, 21, bl[4])
            c.line(px_pole + 2, 25, px_pole + 4, 21, bl[4])
            c.line(px_pole - 1, 27, px_pole - 3, 24, tl[4])
            c.line(px_pole + 2, 27, px_pole + 4, 24, tl[4])
            c.rect(px_pole, 24, px_pole + 1, 25, yl[5])
        else:
            # Crisp white & gold winged sun-star crest on azure banner
            c.vline(px_pole, 19, 30, yl[5])
            c.vline(px_pole + 1, 19, 30, ch[6])
            c.line(px_pole - 1, 25, px_pole - 3, 20, wh[6])
            c.line(px_pole + 2, 25, px_pole + 4, 20, wh[5])
            c.line(px_pole - 1, 27, px_pole - 3, 23, wh[5])
            c.line(px_pole + 2, 27, px_pole + 4, 23, cw[4])
            c.rect(px_pole, 23, px_pole + 1, 25, tl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(13.5, 61.0, 7.2, 1.6, st[1])
    c.shadow_ellipse(33.5, 61.0, 7.2, 1.6, st[1])

    c.px(13, 2, wh[6])
    c.px(33, 2, wh[6])
    c.px(33, 24, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. si-w04-knt-chs (3x2 = 48x32, Class B)
# Heavy azure-lacquered and brass-bound armory chest stacked with folded cloaks and reins.
# ---------------------------------------------------------------------------
def make_knt_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    rd = R["red"]
    ak = R["aka"]
    st = R["stone"]

    # Heavy 3/4 azure-lacquered & brass-bound armory chest (x=5..42, y=9..28)
    # 3/4 Lid top plane (y=9..17)
    c.chamfer_rect(5, 9, 42, 17, 1, bl[4])
    c.hline(6, 41, 9, bl[5])
    # Brass binding straps running across lid top
    for sx in (5, 14, 32, 41):
        c.vline(sx, 9, 17, ch[6])
        c.vline(min(42, sx + 1), 9, 17, ch[5])

    # Front elevation of armory chest (y=17..28)
    c.rect(5, 17, 42, 27, nv[2])
    c.rect(6, 18, 40, 26, bl[2])
    c.hline(5, 42, 17, ch[6])  # brass lid seam rim
    c.hline(5, 42, 27, ch[5])  # brass bottom rail
    # Vertical brass straps & corner feet
    for sx in (5, 14, 32, 41):
        c.vline(sx, 17, 28, ch[6])
        c.vline(min(42, sx + 1), 17, 28, ch[4])
    # Ornate winged golden lock escutcheon at front center (x=21..26, y=18..23)
    c.rect(22, 18, 25, 23, ch[6])
    c.hline(19, 28, 19, yl[5])
    c.hline(20, 27, 20, ch[6])
    c.px(23, 20, tl[5]); c.px(24, 21, ink[1])

    # LEFT OF LID: Neatly stacked folded knight cloaks (white parade cloak over crimson captain cloak)
    # Lower crimson cloak (x=8..22, y=10..14)
    c.chamfer_rect(8, 10, 22, 14, 1, rd[3])
    c.hline(9, 21, 10, rd[4])
    c.hline(8, 22, 13, ch[6])
    # Upper folded alabaster-white cloak (x=9..21, y=6..10)
    c.chamfer_rect(9, 6, 21, 10, 1, wh[5])
    c.hline(10, 20, 6, wh[6])
    c.hline(9, 21, 9, cw[3])
    c.rect(14, 8, 16, 9, yl[5])  # golden cloak clasp

    # RIGHT OF LID: Coiled leather griffin reins & golden buckles (x=26..39, y=8..15)
    c.ellipse_ring(32.5, 11.5, 5.5, 2.5, ak[4], steps=64)
    c.ellipse_ring(32.5, 11.0, 4.5, 1.9, ak[6], steps=48)
    # Trailing leather strap tail & golden bit rings hanging slightly over front edge
    c.vline(29, 13, 19, ak[4])
    c.vline(30, 13, 18, ak[3])
    c.px(29, 19, yl[5])
    c.rect(35, 11, 36, 12, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 29.2, 20.0, 1.8, st[1])
    return c


# ---------------------------------------------------------------------------
# 10. si-w04-knt-map (4x2 = 64x32, Class B)
# Broad white-marble war-room table bearing floating-island tactical models and golden markers.
# ---------------------------------------------------------------------------
def make_knt_map() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    fl = R["foliage"]
    rd = R["red"]
    st = R["stone"]

    # Sculpted white-marble & gilded-brass war-room table base + 3 heavy pillar legs (y=18..29)
    c.rect(7, 19, 56, 24, cw[2])
    c.hline(8, 55, 23, ch[5])
    for lx in (6, 29, 52):
        c.rect(lx, 19, lx + 5, 29, cw[3])
        c.rect(lx + 1, 19, lx + 3, 28, wh[5])
        c.vline(lx + 1, 19, 27, wh[6])
        c.rect(lx, 28, lx + 5, 29, ch[6])
        c.px(lx + 1, 28, yl[5])

    # Broad 3/4 white-marble tabletop frame & gilded edge moulding (x=3..60, y=8..19)
    c.chamfer_rect(3, 8, 60, 19, 2, wh[5])
    c.hline(5, 58, 8, wh[6])
    c.hline(4, 59, 17, cw[3])
    c.hline(4, 59, 18, ch[6])
    c.hline(5, 58, 19, ch[4])
    # Brass corner compass studs
    for cx_s, cy_s in ((5, 9), (58, 9), (5, 16), (58, 16)):
        c.rect(cx_s, cy_s, cx_s + 1, cy_s + 1, ch[6])

    # Recessed celestial sea-of-clouds tactical chart basin (x=8..55, y=10..15)
    c.rect(8, 10, 55, 15, nv[1])
    c.rect(9, 11, 54, 15, bl[2])
    # Luminous cyan tactical sector grid lines & compass ring on map
    for gx in range(15, 52, 9):
        c.vline(gx, 10, 15, bl[3])
    c.hline(9, 54, 13, bl[3])
    c.ellipse_ring(31.5, 13.0, 8.5, 2.2, gl[5], steps=48)

    # CENTER FLOATING-ISLAND TACTICAL MODEL: Main Sky Citadel (x=27..35, y=3..13)
    # Glowing brass levitation pin & cyan holo-ring on map surface
    c.ellipse(31.0, 13.0, 4.0, 1.2, tl[5])
    c.vline(31, 10, 12, ch[6])
    # Floating miniature sky-island crag + emerald terrace + white citadel spire (y=3..10)
    c.poly_crag = [(27, 7), (35, 7), (33, 9), (31, 10), (29, 9)]
    c.hline(27, 35, 7, fl[5])
    c.hline(28, 34, 6, fl[6])
    c.hline(28, 34, 8, st[4])
    c.hline(29, 33, 9, st[2])
    c.px(31, 10, st[1])
    # Tiny alabaster citadel tower & gold spire on miniature island
    c.rect(30, 4, 32, 6, wh[6])
    c.px(31, 3, yl[5])

    # LEFT OUTPOST FLOATING ISLAND MODEL (x=14..19, y=6..12)
    c.px(16, 12, tl[5])
    c.vline(16, 10, 11, ch[5])
    c.hline(14, 19, 8, fl[5])
    c.hline(15, 18, 9, st[3])
    c.rect(16, 6, 17, 7, wh[6])

    # RIGHT OUTPOST FLOATING ISLAND MODEL (x=42..47, y=7..13)
    c.px(44, 13, tl[5])
    c.vline(44, 11, 12, ch[5])
    c.hline(42, 47, 9, fl[5])
    c.hline(43, 46, 10, st[3])
    c.px(44, 8, wh[6])

    # Golden squadron markers & crimson threat pawn + rolled parchment map scroll
    # Golden friendly wing-markers
    for mx, my in ((22, 11), (24, 13), (38, 11)):
        c.px(mx, my, yl[5])
        c.px(mx, my + 1, ch[6])
    # Crimson enemy airship marker
    c.px(48, 11, rd[4])
    c.px(48, 12, rd[2])
    # Rolled parchment scroll resting on right marble rim (x=51..56, y=12..15)
    c.rect(51, 13, 56, 14, cr[6])
    c.px(53, 13, rd[3])  # wax seal

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(31.5, 29.5, 27.5, 2.0, st[1])

    # Post-outline glowing tactical holo highlights
    c.px(31, 13, wh[6])
    c.px(16, 12, wh[6])
    c.px(44, 13, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w04-knt-arm", 2, 3, "A", make_knt_arm),
    ("si-w04-knt-lnc", 3, 3, "A", make_knt_lnc),
    ("si-w04-knt-dum", 2, 3, "A", make_knt_dum),
    ("si-w04-knt-tgt", 2, 3, "A", make_knt_tgt),
    ("si-w04-knt-sad", 3, 2, "B", make_knt_sad),
    ("si-w04-knt-shd", 3, 2, "B", make_knt_shd),
    ("si-w04-knt-trp", 2, 2, "B", make_knt_trp),
    ("si-w04-knt-bnr", 3, 4, "A", make_knt_bnr),
    ("si-w04-knt-chs", 3, 2, "B", make_knt_chs),
    ("si-w04-knt-map", 4, 2, "B", make_knt_map),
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
    cell_w, cell_h = 336, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI04 Sky Citadel Alchemy - Batch si04_b03 Sky Knighthood Armory & Lances (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(68, 90, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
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
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 84, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 84, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(108, 136, 170, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 184, 212, 255))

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

    verify_against_catalog("si04_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
