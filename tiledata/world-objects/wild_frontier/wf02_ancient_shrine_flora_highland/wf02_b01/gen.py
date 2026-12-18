#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF02 batch wf02_b01.

Slug: wf02_ancient_shrine_flora_highland / Batch: wf02_b01
Title: 고대 석조 신전 제단·청록 룬 기둥·워프 대좌·석비 (10)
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
# 1. wf-w02-shr-alt (3x3 = 48x48, formClass B)
# Moss-kissed carved basalt ancient frontier shrine altar inlaid with luminous cyan rune channels.
# ---------------------------------------------------------------------------
def make_shr_alt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    ib = R["ibushi"]
    sr = R["straw"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Two-tier stepped basalt altar dais (y=33..44)
    c.poly([(6, 37), (41, 37), (44, 41), (3, 41)], ib[3])
    c.hline(6, 41, 37, ib[5])
    c.rect(3, 42, 44, 44, kr[2])
    for sx in (11, 19, 28, 36):
        c.vline(sx, 42, 44, kr[1])

    c.poly([(8, 33), (39, 33), (41, 37), (6, 37)], ib[4])
    c.hline(8, 39, 33, ib[5])
    c.rect(6, 38, 41, 39, kr[3])

    # Main carved basalt altar block (3/4 top table plane y=16..23, front carved facade y=24..34)
    c.poly([(10, 16), (37, 16), (39, 23), (8, 23)], kr[4])
    c.hline(10, 37, 16, ib[5])
    c.rect(8, 24, 39, 34, kr[2])
    c.hline(8, 39, 24, ib[4])
    # Tarnished bronze corner pilasters & recessed center rune panel on front
    c.rect(8, 24, 10, 34, sr[2])
    c.vline(8, 24, 34, sr[4])
    c.rect(37, 24, 39, 34, sr[2])
    c.vline(37, 24, 34, sr[3])
    c.rect(13, 26, 34, 32, kr[1])
    c.frame(13, 26, 34, 32, ib[3])

    # Sculpted horned goddess crest pediment rising behind altar tabletop (x=14..33, y=4..16)
    c.poly([(15, 7), (18, 4), (20, 10), (27, 10), (29, 4), (32, 7), (33, 16), (14, 16)], kr[3])
    c.line(15, 7, 18, 4, ib[5])
    c.line(29, 4, 32, 7, ib[4])
    # Floating/cradled diamond cyan shrine core between pediment horns (cx=23.5, cy=9)
    c.poly([(23, 6), (26, 9), (24, 12), (21, 9)], tl[3])

    # Lush emerald moss cushions draped over left altar corner & right step
    for mx, my in ((9, 17), (10, 17), (11, 18), (9, 24), (10, 25), (36, 37), (37, 37), (38, 38), (6, 41), (7, 41)):
        c.px(mx, my, ms[3])
        c.px(mx, my - 1, ms[4])

    c.shadow_under(3, 44, 45, 45, kr[1])
    c.outline_silhouette(kr[0])

    # Post-outline luminous turquoise rune channels on altar top, front crest & dais steps
    # Pediment crystal core
    c.rect(23, 8, 24, 10, gl[6])
    c.px(23, 9, cw[5])
    # Altar tabletop glowing rune circuit & center diamond
    c.hline(13, 34, 19, tl[4])
    c.hline(18, 29, 21, tl[3])
    c.rect(22, 18, 25, 20, gl[5])
    c.px(23, 19, gl[6])
    # Front relief winged goddess rune & glowing step conduit
    c.hline(16, 31, 29, tl[4])
    c.hline(19, 28, 28, gl[5])
    c.rect(22, 28, 25, 30, gl[6])
    c.px(23, 29, cw[5])
    c.vline(23, 31, 43, tl[4])
    c.vline(24, 31, 43, tl[3])
    c.px(23, 35, gl[5])
    c.px(23, 40, gl[5])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w02-shr-pad (3x2 = 48x32, formClass B)
# Circular carved stone ancient travel medallion pedestal glowing intricate concentric cyan rings.
# ---------------------------------------------------------------------------
def make_shr_pad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    ib = R["ibushi"]
    sr = R["straw"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Lower 3/4 cylindrical/octagonal carved basalt pedestal skirt (cx=23.5, cy=18, rx=19.5, ry=9.5)
    c.ellipse(23.5, 19.0, 19.5, 9.0, kr[2])
    c.ellipse(23.5, 17.5, 19.5, 9.0, kr[3])
    # Tarnished bronze vertical ribs & moss flecks around front pedestal rim
    for rx_rib in (9, 16, 23, 31, 38):
        c.vline(rx_rib, 21, 26, sr[3])
    for mx, my in ((7, 21), (8, 22), (39, 21), (40, 20)):
        c.px(mx, my, ms[3])

    # Flat 3/4 circular stone travel platform top plane (cx=23.5, cy=14.5, rx=18.5, ry=8.2)
    c.ellipse(23.5, 14.5, 18.5, 8.2, ib[4])
    c.ellipse(23.5, 14.8, 17.2, 7.4, kr[3])
    c.ellipse(23.5, 14.8, 15.5, 6.6, kr[2])

    c.outline_silhouette(kr[0])

    # Post-outline glowing concentric cyan travel medallion rings, radial conduits & center core
    c.ellipse_ring(23.5, 14.8, 14.5, 6.2, tl[3], 72)
    c.ellipse_ring(23.5, 14.8, 10.0, 4.3, tl[4], 56)
    c.ellipse_ring(23.5, 14.8, 5.5, 2.4, gl[5], 36)
    # Four cardinal glowing rune nodes
    c.hline(9, 13, 15, gl[5])
    c.hline(34, 38, 15, gl[5])
    c.vline(23, 9, 11, gl[5])
    c.vline(23, 18, 21, gl[5])
    # Luminous center warp eye + front skirt glowing slot
    c.ellipse(23.5, 14.8, 2.8, 1.3, gl[6])
    c.px(23, 15, cw[5])
    c.px(24, 15, cw[5])
    c.rect(22, 24, 25, 25, tl[4])
    c.hline(23, 24, 24, gl[6])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w02-shr-obl (2x4 = 32x64, formClass C)
# Tapered weathered dark-stone frontier obelisk monument etched with glowing turquoise runes.
# ---------------------------------------------------------------------------
def make_shr_obl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    ib = R["ibushi"]
    sr = R["straw"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Stepped 3/4 basalt plinth base (x=5..26, y=47..60)
    c.poly([(7, 47), (24, 47), (26, 51), (5, 51)], ib[4])
    c.hline(7, 24, 47, ib[5])
    c.rect(5, 52, 26, 60, kr[2])
    c.hline(5, 26, 52, ib[3])
    c.rect(8, 54, 23, 58, kr[1])
    c.frame(8, 54, 23, 58, sr[2])

    # Tapered 3/4 four-sided dark-basalt obelisk shaft (y=13..49)
    # Left/front lit facet (x_l..18) + right shaded side facet (19..x_r)
    for y in range(13, 50):
        t = (y - 13) / 36.0
        xl = int(round(11 - 2.0 * t))
        xm = 18
        xr = int(round(20 + 2.0 * t))
        c.hline(xl, xm, y, kr[3] if y > 26 else kr[4])
        c.px(xl, y, ib[4])  # Crisp sunlit left arris
        c.hline(xm + 1, xr, y, kr[2])

    # Bronze collar molding at base of pyramidion (y=13..14)
    c.hline(11, 20, 13, sr[4])
    c.hline(11, 20, 14, sr[2])

    # Sharp pyramidal pyramidion cap (y=3..12)
    c.poly([(15, 3), (16, 3), (18, 12), (11, 12)], ib[4])
    c.poly([(16, 3), (20, 12), (18, 12)], kr[3])
    c.line(15, 3, 11, 12, ib[6])

    # Weathered moss tufts clinging to plinth & mid-shaft crack
    for mx, my in ((6, 51), (7, 51), (8, 52), (23, 50), (24, 51), (10, 35), (11, 35)):
        c.px(mx, my, ms[3])
        c.px(mx, my - 1, ms[4])

    c.shadow_under(5, 26, 61, 61, kr[1])
    c.outline_silhouette(kr[0])

    # Post-outline glowing turquoise rune glyphs & circuit spine down obelisk face
    # Pyramidion rune eye
    c.px(14, 9, gl[5])
    c.px(15, 9, cw[5])
    c.px(15, 10, tl[4])
    # Vertical etched turquoise rune column (x=13..16, y=17..46)
    rune_rows = [
        (17, [13, 14, 15, 16]),
        (18, [14]),
        (19, [13, 15, 16]),
        (22, [13, 14, 15]),
        (23, [13, 16]),
        (24, [13, 14, 15, 16]),
        (27, [14, 15]),
        (28, [13, 16]),
        (29, [14, 15]),
        (32, [13, 14, 15, 16]),
        (33, [15]),
        (34, [13, 14, 15]),
        (38, [13, 16]),
        (39, [13, 14, 15, 16]),
        (40, [14, 15]),
        (43, [14, 15]),
        (44, [13, 14, 15, 16]),
    ]
    for ry, rxs in rune_rows:
        for rx0 in rxs:
            c.px(rx0, ry, gl[6] if (rx0 == 14 and ry % 5 == 2) else (gl[5] if rx0 <= 14 else tl[4]))
    # Plinth glowing horizontal seal bar
    c.hline(11, 20, 56, tl[4])
    c.hline(14, 17, 56, gl[6])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w02-shr-st (2x3 = 32x48, formClass B)
# Serene moss-draped limestone frontier goddess statue holding hands in prayer on a stepped plinth.
# ---------------------------------------------------------------------------
def make_shr_st() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    pv = R["pavement"]
    cr = R["cream"]
    ms = R["moss"]
    fl = R["foliage"]

    # Stepped mossy limestone shrine plinth (x=5..26, y=35..44)
    c.poly([(7, 35), (24, 35), (26, 38), (5, 38)], st[5])
    c.hline(7, 24, 35, st[6])
    c.rect(5, 39, 26, 44, pv[3])
    c.hline(5, 26, 39, st[4])
    c.rect(8, 41, 23, 43, pv[2])

    # Carved stone angel/goddess wings framing her shoulders (x=5..26, y=12..27)
    # Left sunlit limestone wing
    c.poly([(12, 15), (7, 11), (5, 15), (6, 22), (9, 26), (12, 23)], st[5])
    c.line(7, 12, 6, 20, st[6])
    c.line(9, 15, 8, 23, pv[3])
    # Right shaded limestone wing
    c.poly([(19, 15), (24, 11), (26, 15), (25, 22), (22, 26), (19, 23)], st[4])
    c.line(24, 13, 24, 21, pv[3])
    c.line(21, 15, 21, 23, pv[2])

    # Flowing pleated limestone gown skirt (x=10..21, y=20..36)
    c.poly([(12, 20), (19, 20), (21, 36), (10, 36)], st[5])
    c.vline(11, 22, 36, st[6])
    c.vline(14, 22, 36, pv[3])  # Robe pleat shadow folds
    c.vline(17, 22, 36, pv[3])
    c.vline(20, 22, 36, pv[2])

    # Torso, draped cowl shoulders & clasped praying hands at chest (y=13..21)
    c.rect(12, 14, 19, 20, st[5])
    # Clasped praying hands in center of chest
    c.rect(14, 16, 17, 19, cr[5])
    c.vline(15, 16, 18, st[6])
    c.px(16, 19, pv[3])

    # Carved halo crest & serene hooded head (cx=15.5, y=4..13)
    c.ellipse_ring(15.5, 8.5, 4.8, 4.2, st[4], 32)
    c.ellipse(15.5, 9.0, 3.4, 3.6, st[5])
    c.hline(13, 18, 6, st[6])  # Hood crown highlight
    c.rect(14, 9, 17, 12, cr[5])  # Serene limestone face
    c.px(14, 10, pv[3])  # Gentle closed eyes
    c.px(17, 10, pv[3])

    # Lush emerald moss draping left wing, shoulder, and plinth base
    moss_pts = [
        (6, 13), (7, 12), (8, 13), (12, 14), (13, 14),
        (6, 38), (7, 38), (8, 39), (9, 38), (22, 38), (23, 39), (24, 38),
    ]
    for mx, my in moss_pts:
        c.px(mx, my, ms[4])
        c.px(mx, my + 1, ms[2])
    c.px(7, 37, fl[4])

    # Tiny red wild-apple offering & glowing turquoise votive light on front step (y=36..38)
    c.rect(12, 36, 13, 37, R["red"][4])
    c.rect(18, 36, 19, 37, R["teal"][4])

    c.shadow_under(5, 26, 45, 45, pv[1])
    c.outline_silhouette(pv[0])

    # Post-outline soft votive shrine spark at goddess feet
    c.px(18, 36, R["glass"][6])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w02-shr-arc (4x4 = 64x64, formClass C)
# Monumental weathered ancient stone shrine archway carved with spiral motifs and hanging emerald vines.
# ---------------------------------------------------------------------------
def make_shr_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ib = R["ibushi"]
    kr = R["kuro"]
    st = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]

    # Twin stepped pillar plinth bases (leaving central archway x=20..43 open & walkable!)
    for px0, px1 in ((5, 19), (44, 58)):
        c.poly([(px0 + 2, 49), (px1 - 2, 49), (px1, 53), (px0, 53)], ib[5])
        c.hline(px0 + 2, px1 - 2, 49, ib[6])
        c.rect(px0, 54, px1, 59, ib[3])
        c.hline(px0, px1, 54, ib[4])
        c.rect(px0 + 2, 56, px1 - 2, 58, kr[2])

    # Left & right carved ancient stone pillars (x=7..17 and x=46..56, y=18..51)
    for px0, px1 in ((7, 17), (46, 56)):
        c.rect(px0, 18, px1, 51, ib[4])
        c.vline(px0, 18, 51, ib[6])
        c.vline(px0 + 1, 18, 51, ib[5])
        c.vline(px1, 18, 51, kr[2])
        # Horizontal ashlar stone block joints & recessed spiral rune panels
        for jy in (25, 34, 43):
            c.hline(px0, px1, jy, kr[3])
        c.frame(px0 + 3, 28, px1 - 3, 32, kr[2])
        c.frame(px0 + 3, 37, px1 - 3, 41, kr[2])

    # Monumental 3/4 entablature lintel & curved stone arch spanning top (x=3..60, y=4..25)
    # 3/4 Visible flat stone roof slab (y=4..9)
    c.poly([(7, 4), (56, 4), (60, 9), (3, 9)], ib[5])
    c.hline(7, 56, 4, ib[6])
    # Projecting cornice & frieze band (y=10..17)
    c.rect(3, 10, 60, 12, ib[4])
    c.hline(3, 60, 10, st[6])
    c.hline(3, 60, 12, kr[2])
    c.rect(6, 13, 57, 18, ib[3])

    # Curved stone arch spandrels bridging into pillars (y=18..27)
    for y in range(18, 28):
        dy = y - 27
        # Semicircular arch opening centered at (31.5, 28) with rx=14, ry=10
        val = max(0.0, 1.0 - (dy / 10.0) ** 2)
        arch_half = int(round(14.0 * math.sqrt(val)))
        left_end = max(17, 31 - arch_half)
        right_start = min(46, 32 + arch_half)
        if left_end >= 17:
            c.hline(7, left_end, y, ib[3])
            c.px(left_end, y, ib[5])  # Carved arch voussoir rim
        if right_start <= 46:
            c.hline(right_start, 56, y, ib[3])
            c.px(right_start, y, kr[2])

    # Central keystone tablet above arch apex (x=27..36, y=10..19)
    c.poly([(27, 10), (36, 10), (35, 19), (28, 19)], ib[5])
    c.frame(28, 11, 35, 18, kr[3])

    # Carved spiral motifs on frieze left & right of keystone
    for sx in (15, 21, 41, 47):
        c.rect(sx, 14, sx + 2, 16, kr[2])
        c.px(sx + 1, 15, ib[5])

    # Cascading emerald shrine vines, ivy & moss cushions draped over lintel and dangling in archway
    moss_patches = [
        (9, 5, 6), (18, 7, 5), (39, 5, 8), (50, 8, 6),
        (6, 53, 5), (46, 53, 5),
    ]
    for mx, my, mw in moss_patches:
        c.hline(mx, mx + mw, my, ms[4])
        c.hline(mx + 1, mx + mw - 1, my + 1, ms[3])
    # Hanging emerald vines descending along left pillar & inside upper arch opening
    vine_strands = [
        (11, 10, 29), (13, 10, 23), (21, 19, 28), (42, 19, 31), (44, 12, 26), (52, 10, 24),
    ]
    for vx, vy0, vy1 in vine_strands:
        for vy in range(vy0, vy1 + 1):
            sway = (vy // 3) % 2
            c.px(vx + sway, vy, fl[3] if vy % 2 == 0 else fl[4])
            if vy % 4 == 1:
                c.px(vx + sway - 1, vy, ms[4])

    c.shadow_under(5, 19, 60, 61, kr[1])
    c.shadow_under(44, 58, 60, 61, kr[1])
    c.outline_silhouette(kr[0])

    # Post-outline glowing cyan spiral keystone sigil & pillar rune nodes
    c.rect(30, 13, 33, 16, tl[4])
    c.px(31, 14, gl[6])
    c.px(32, 15, gl[5])
    for px_node in (12, 51):
        c.px(px_node, 30, gl[5])
        c.px(px_node, 39, tl[4])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w02-shr-brz (2x2 = 32x32, formClass B)
# Carved octagonal ancient stone brazier burning vivid mystical turquoise shrine flame.
# ---------------------------------------------------------------------------
def make_shr_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    ib = R["ibushi"]
    sr = R["straw"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Stepped octagonal basalt base & pedestal stem (x=7..24, y=21..28)
    c.poly([(8, 25), (23, 25), (25, 28), (6, 28)], ib[3])
    c.hline(8, 23, 25, ib[5])
    c.rect(10, 21, 21, 25, kr[2])
    c.vline(11, 21, 25, kr[4])

    # Wide 3/4 octagonal carved fire-bowl with bronze corner brackets (x=5..26, y=13..21)
    c.poly([(7, 13), (24, 13), (26, 17), (5, 17)], ib[4])  # 3/4 rim top
    c.poly([(9, 14), (22, 14), (23, 16), (8, 16)], kr[1])  # Bowl fire-bed
    c.poly([(5, 17), (26, 17), (23, 21), (8, 21)], kr[3])  # Sloped front facets
    c.vline(11, 17, 21, sr[3])
    c.vline(20, 17, 21, sr[3])
    c.px(7, 27, ms[3])
    c.px(8, 27, ms[4])

    # Mystical turquoise shrine flame silhouette rising from bowl (x=10..21, y=3..16)
    c.poly([(10, 15), (12, 8), (15, 3), (18, 7), (21, 15)], tl[2])
    c.poly([(11, 15), (14, 6), (16, 4), (19, 10), (20, 15)], tl[3])
    c.poly([(13, 10), (11, 6), (12, 12)], tl[3])  # Left secondary lick
    c.poly([(18, 11), (20, 7), (19, 13)], tl[3])  # Right secondary lick

    c.shadow_under(6, 25, 29, 29, kr[1])
    c.outline_silhouette(kr[0])

    # Post-outline vivid luminous turquoise/cyan fire core, floating sparks & front rune vents
    c.poly([(12, 15), (14, 8), (16, 6), (18, 11), (19, 15)], tl[4])
    c.poly([(13, 15), (15, 9), (17, 12), (17, 15)], tl[5])
    c.rect(14, 12, 16, 15, gl[6])
    c.px(15, 13, cw[5])
    c.px(15, 14, cw[5])
    c.px(15, 10, gl[5])
    # Floating turquoise embers above flame
    c.px(13, 3, gl[5])
    c.px(18, 4, tl[5])
    # Glowing rune vents on front facet of brazier bowl
    c.px(14, 19, tl[5])
    c.px(17, 19, tl[5])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w02-shr-orb (2x2 = 32x32, formClass B)
# Ancient interlocking stone socket pedestal cradling a luminous faceted cyan energy orb.
# ---------------------------------------------------------------------------
def make_shr_orb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    ib = R["ibushi"]
    sr = R["straw"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # 3/4 Interlocking circular stone socket pedestal at base (cx=15.5, cy=22, rx=11.5, ry=5.5)
    c.ellipse(15.5, 23.0, 11.5, 5.2, kr[2])
    c.ellipse(15.5, 21.0, 11.5, 5.0, ib[4])
    c.ellipse(15.5, 21.2, 9.2, 3.8, sr[3])  # Bronze inner circuit ring
    c.ellipse(15.5, 21.4, 7.8, 3.0, kr[1])  # Concave dark socket well

    # Four curved basalt locking prongs gripping the orb around equator
    c.poly([(5, 21), (7, 14), (9, 16), (8, 22)], ib[4])
    c.poly([(26, 21), (24, 14), (22, 16), (23, 22)], kr[3])
    c.rect(11, 21, 13, 26, ib[3])
    c.rect(18, 21, 20, 26, kr[3])
    c.px(6, 25, ms[3])
    c.px(7, 26, ms[4])

    # Faceted cyan energy sphere resting in socket (cx=15.5, cy=14, r=6.6)
    c.ellipse(15.5, 14.0, 6.6, 6.6, gl[3])

    c.shadow_under(5, 26, 28, 29, kr[1])
    c.outline_silhouette(kr[0])

    # Post-outline luminous crystalline turquoise/cyan orb facets & socket glow ring
    c.ellipse(15.5, 14.0, 5.8, 5.8, tl[3])
    c.ellipse(14.8, 13.3, 4.6, 4.6, tl[4])
    c.ellipse(14.2, 12.6, 3.2, 3.2, gl[5])
    c.rect(12, 10, 14, 12, gl[6])
    c.px(13, 11, cw[5])
    # Internal runic swirl & illuminated bottom socket reflection
    c.line(13, 16, 18, 13, tl[5])
    c.hline(12, 19, 20, gl[5])
    c.hline(14, 17, 25, tl[4])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w02-shr-pil (2x3 = 32x48, formClass B)
# Broken carved basalt ancient frontier temple column glowing faint turquoise circuit bands.
# ---------------------------------------------------------------------------
def make_shr_pil() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    ib = R["ibushi"]
    sr = R["straw"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]

    # Square 3/4 stepped temple column plinth (x=4..24, y=35..44)
    c.poly([(6, 35), (22, 35), (24, 38), (4, 38)], ib[4])
    c.hline(6, 22, 35, ib[5])
    c.rect(4, 39, 24, 44, kr[2])
    c.hline(4, 24, 39, ib[3])
    # Molded torus ring collar at column foot
    c.ellipse(14, 35.5, 7.2, 2.5, kr[3])
    c.hline(8, 19, 34, ib[4])

    # Fluted dark-basalt column drum shaft fractured obliquely near y=10..17
    for x in range(8, 21):
        # Diagonal fracture line sloping down from left (y=10) to right (y=16)
        y_top = 10 + int(round((x - 8) * 6.0 / 12.0)) + (x % 2)
        if x <= 10:
            col_c = ib[4]
        elif x <= 14:
            col_c = kr[4] if x % 2 == 0 else kr[3]
        elif x <= 18:
            col_c = kr[3] if x % 2 == 0 else kr[2]
        else:
            col_c = kr[1]
        c.vline(x, y_top, 35, col_c)

    # Jagged 3/4 broken stone cross-section plane exposed at fracture top
    c.poly([(8, 10), (14, 9), (20, 15), (15, 17), (9, 13)], ib[5])
    c.poly([(11, 11), (15, 11), (18, 14), (14, 15)], ib[3])
    # Bronze trim rings framing circuit channels
    c.hline(8, 20, 21, sr[3])
    c.hline(8, 20, 30, sr[2])

    # Fallen broken drum chunk resting at front-right ground (x=21..28, y=38..44)
    c.poly([(21, 40), (26, 38), (28, 41), (27, 44), (21, 44)], kr[3])
    c.line(21, 40, 26, 38, ib[5])

    # Moss cushions growing on broken top ledge & plinth base
    for mx, my in ((9, 10), (10, 10), (11, 11), (5, 38), (6, 39), (7, 38), (23, 39), (24, 39)):
        c.px(mx, my, ms[4])
        c.px(mx, my + 1, ms[2])

    c.shadow_under(4, 28, 45, 45, kr[1])
    c.outline_silhouette(kr[0])

    # Post-outline glowing faint turquoise circuit bands & vertical trace
    c.hline(9, 19, 22, tl[4])
    c.hline(10, 15, 22, gl[5])
    c.hline(9, 19, 31, tl[3])
    c.hline(11, 15, 31, tl[5])
    c.vline(13, 22, 31, tl[4])
    c.px(13, 26, gl[6])
    # Faint dying spark on fallen rubble piece
    c.px(25, 41, tl[4])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w02-shr-stl (2x3 = 32x48, formClass B)
# Tall rounded ancient granite lore stele tablet engraved with glowing cyan script and moss.
# ---------------------------------------------------------------------------
def make_shr_stl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ib = R["ibushi"]
    kr = R["kuro"]
    st = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Weathered granite stepped pedestal base (x=4..27, y=36..44)
    c.poly([(6, 36), (25, 36), (27, 39), (4, 39)], ib[4])
    c.hline(6, 25, 36, ib[6])
    c.rect(4, 40, 27, 44, ib[2])
    c.hline(4, 27, 40, ib[3])

    # Thick 3/4 rounded-top granite stele slab (3px sunlit top/left thickness + dark front face)
    # Rear/top thickness offset (-1, -1)
    c.ellipse(15.5, 11.0, 8.5, 7.0, ib[5])
    c.rect(7, 11, 24, 37, ib[4])
    c.vline(7, 11, 37, ib[6])
    c.vline(8, 11, 37, ib[5])
    c.vline(24, 11, 37, kr[2])

    # Recessed dark-granite front inscription tablet (x=10..22, y=8..36)
    c.ellipse(16.0, 12.0, 6.2, 5.2, kr[2])
    c.rect(10, 12, 22, 36, kr[2])
    c.vline(22, 12, 36, ib[4])

    # Moss & tiny highland tuft draping upper-right crown and lower-left base
    for mx, my in ((18, 5), (19, 5), (20, 6), (21, 7), (22, 8), (5, 39), (6, 39), (7, 40), (8, 39)):
        c.px(mx, my, ms[4])
        c.px(mx, my + 1, ms[2])
    c.px(6, 38, fl[4])

    c.shadow_under(4, 27, 45, 45, kr[1])
    c.outline_silhouette(kr[0])

    # Post-outline glowing cyan header crest & 5 rows of ancient lore script
    c.ellipse_ring(16, 12, 3.2, 2.6, tl[4], 20)
    c.px(16, 12, cw[5])
    c.px(15, 12, gl[6])

    script_lines = [
        (18, [12, 13, 15, 16, 17, 19, 20]),
        (21, [12, 14, 15, 17, 18, 20]),
        (24, [12, 13, 14, 16, 18, 19, 20]),
        (27, [12, 14, 15, 16, 18, 20]),
        (30, [12, 13, 15, 17, 18, 19]),
        (33, [14, 15, 16, 17]),
    ]
    for sy, sxs in script_lines:
        for sx in sxs:
            c.px(sx, sy, gl[5] if (sx + sy) % 3 == 0 else tl[4])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w02-shr-sig (3x3 = 48x48, formClass B, decal=True)
# Flat carved ancient stone floor seal glowing crisp geometric turquoise rune lines.
# ---------------------------------------------------------------------------
def make_shr_sig() -> Canvas:
    c = Canvas(3, 3)  # 48x48, decal: True (flat inlaid ancient stone floor seal)
    ib = R["ibushi"]
    pv = R["pavement"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    cx, cy = 23.5, 23.5
    # Flat low-contrast weathered basalt circular floor disk (r=20.2)
    c.ellipse(cx, cy, 20.2, 20.2, pv[1])
    c.ellipse(cx, cy, 19.2, 19.2, ib[2])
    c.ellipse(cx, cy, 15.0, 15.0, pv[2])
    c.ellipse(cx, cy, 10.5, 10.5, ib[1])

    # Radial stone slab expansion joints across disk
    c.hline(4, 43, 23, ib[1])
    c.vline(23, 4, 43, ib[1])

    # Tiny weathered moss flecks along outer stone crevices
    for mx, my in ((9, 10), (10, 9), (38, 11), (37, 38), (11, 37)):
        c.px(mx, my, ms[3])

    # Flush dark-stone contour around outer floor seal edge
    c.outline_silhouette(ib[0])

    # Post-outline crisp geometric glowing turquoise rune rings, octagram & shrine eye sigil
    c.ellipse_ring(cx, cy, 17.0, 17.0, tl[3], 96)
    c.ellipse_ring(cx, cy, 11.5, 11.5, tl[4], 72)
    c.ellipse_ring(cx, cy, 5.5, 5.5, gl[5], 40)

    # Inscribed diamond + axis-aligned square forming ancient 8-point rune seal
    c.line(23, 7, 40, 23, tl[4])
    c.line(40, 23, 24, 40, tl[4])
    c.line(24, 40, 7, 24, tl[4])
    c.line(7, 24, 23, 7, tl[4])
    c.frame(12, 12, 35, 35, tl[3])

    # Four cardinal glowing diamond nodes & central eye core
    for nx, ny in ((23, 7), (40, 23), (24, 40), (7, 24)):
        c.rect(nx, ny, nx + 1, ny + 1, gl[6])
    c.ellipse(cx, cy, 2.2, 2.2, gl[6])
    c.rect(23, 23, 24, 24, cw[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w02-shr-alt", 3, 3, "formClass B", make_shr_alt),
    ("wf-w02-shr-pad", 3, 2, "formClass B", make_shr_pad),
    ("wf-w02-shr-obl", 2, 4, "formClass C", make_shr_obl),
    ("wf-w02-shr-st", 2, 3, "formClass B", make_shr_st),
    ("wf-w02-shr-arc", 4, 4, "formClass C", make_shr_arc),
    ("wf-w02-shr-brz", 2, 2, "formClass B", make_shr_brz),
    ("wf-w02-shr-orb", 2, 2, "formClass B", make_shr_orb),
    ("wf-w02-shr-pil", 2, 3, "formClass B", make_shr_pil),
    ("wf-w02-shr-stl", 2, 3, "formClass B", make_shr_stl),
    ("wf-w02-shr-sig", 3, 3, "formClass B | decal", make_shr_sig),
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
        "WF02 Ancient Shrine & Highland - Batch wf02_b01 Cyan-Rune Altar, Obelisk & Arch (4x QA | fable-city.json)",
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

    verify_against_catalog("wf02_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
