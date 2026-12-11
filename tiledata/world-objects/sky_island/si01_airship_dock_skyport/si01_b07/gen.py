#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b07.

Slug: si01_airship_dock_skyport / Batch: si01_b07
Title: 하늘 장터·날개깃·에테르 광석·구름 차양 노점 (10)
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
# 1. si-w01-mkt-blu (4x3 = 64x48, Class A)
# Breezy sky-blue-and-white awning market stall stocked with compasses, potions, and fabrics.
# ---------------------------------------------------------------------------
def make_mkt_blu() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    fw = R["floorwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    pk = R["pink"]

    # Back shelf & dark interior backdrop behind counter (x=8..55, y=16..28)
    c.rect(8, 16, 55, 28, wd[1])
    c.hline(9, 54, 21, fw[3])
    # Rolled fabric bolts & bottles on back shelf
    for fx, col_f in ((12, bl[4]), (17, wh[5]), (22, pk[4]), (42, tl[4]), (48, yl[4])):
        c.rect(fx, 18, fx + 3, 20, col_f)

    # Cedar timber support posts (left x=6..8, right x=55..57, y=14..43)
    for px0 in (6, 55):
        c.rect(px0, 14, px0 + 2, 43, fw[2])
        c.vline(px0, 14, 43, fw[4])
        c.hline(px0, px0 + 2, 24, ch[5])

    # Market stall counter front elevation (y=29..43, x=6..57)
    c.rect(6, 29, 57, 43, fw[2])
    c.rect(8, 30, 55, 41, fw[3])
    # Sky-blue draped front cloth banner with gold wing crest
    c.rect(18, 30, 45, 40, bl[3])
    c.rect(19, 30, 44, 38, bl[4])
    c.frame(18, 30, 45, 40, yl[4])
    c.hline(26, 37, 34, yl[5])
    c.rect(30, 33, 33, 36, og[4])

    # Counter tabletop (3/4 visible top plane y=24..30, x=5..58)
    c.chamfer_rect(5, 24, 58, 29, 1, cd[5])
    c.rect(6, 24, 57, 27, cd[6])
    c.hline(6, 57, 29, fw[3])

    # Wares on counter: brass compasses (left), glowing potion vials (center), folded fabrics (right)
    # Compasses
    for cx in (11, 17):
        c.rect(cx, 25, cx + 3, 27, ch[5])
        c.px(cx + 1, 26, wh[6])
        c.px(cx + 2, 25, yl[5])
    # Potion bottles
    for vx, vcol in ((26, tl[4]), (31, pk[4]), (35, bl[5])):
        c.rect(vx, 24, vx + 2, 27, vcol)
        c.px(vx + 1, 23, yl[4])
    # Stacked azure & cream silk bolts
    c.rect(43, 24, 52, 27, bl[4])
    c.hline(43, 52, 24, bl[5])
    c.rect(45, 22, 53, 24, wh[6])
    c.hline(45, 53, 24, yl[4])

    # Sloped sky-blue & white striped canvas awning roof (3/4 pitched plane y=4..18, x=3..60)
    for y in range(4, 17):
        t = (y - 4) / 12.0
        inset = int(round((1.0 - t) * 4))
        for x in range(3 + inset, 61 - inset):
            stripe = ((x - 3) // 6) % 2
            top_hi = y <= 7
            if stripe == 0:
                col = bl[5] if top_hi else (bl[4] if y < 14 else bl[3])
            else:
                col = wh[6] if top_hi else (wh[5] if y < 14 else cw[3])
            c.px(x, y, col)

    # Scalloped awning front valance with gold tassels (y=17..20, x=3..60)
    for x in range(3, 61):
        stripe = ((x - 3) // 6) % 2
        dip = 1 if ((x - 3) % 6 in (1, 2, 3, 4)) else 0
        for vy in range(17, 19 + dip):
            c.px(x, vy, bl[3] if stripe == 0 else cw[3])
        if (x - 3) % 6 in (2, 3):
            c.px(x, 19 + dip, yl[5])

    # Ridge beam & brass finials at awning peak (y=3..4)
    c.hline(7, 56, 4, ch[5])
    c.rect(7, 2, 8, 4, yl[5])
    c.rect(55, 2, 56, 4, yl[5])

    c.outline_silhouette(ink[0], 1, 1, 62, 45)
    c.px(27, 25, tl[5])
    c.shadow_under(6, 57, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-mkt-gld (4x3 = 64x48, Class A)
# Gold-and-cream canopy bazaar booth displaying glowing cyan crystals and brass trinkets.
# ---------------------------------------------------------------------------
def make_mkt_gld() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    fw = R["floorwood"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]

    # Back display velvet alcove (x=9..54, y=16..28)
    c.rect(9, 16, 54, 28, nv[1])
    c.hline(10, 53, 21, ch[5])
    for cx in (15, 25, 38, 47):
        c.vline(cx, 18, 20, tl[4])
        c.px(cx + 1, 19, gl[6])

    # Carved white-marble & brass corner pillars (x=6..8, 55..57, y=14..43)
    for px0 in (6, 55):
        c.rect(px0, 14, px0 + 2, 43, wh[4])
        c.vline(px0, 14, 43, wh[6])
        c.hline(px0, px0 + 2, 22, ch[5])
        c.hline(px0, px0 + 2, 41, ch[5])

    # White-marble & brass bazaar counter front (y=29..43, x=6..57)
    c.rect(6, 29, 57, 43, wh[3])
    c.rect(8, 30, 55, 41, wh[4])
    # Royal navy & gold central tapestry apron
    c.chamfer_rect(17, 30, 46, 41, 2, yl[4])
    c.chamfer_rect(18, 31, 45, 40, 2, nv[2])
    # Cyan diamond emblem in center of tapestry
    c.rect(30, 33, 33, 37, yl[5])
    c.rect(31, 34, 32, 36, tl[4])

    # Navy velvet display countertop framed in brass (3/4 top plane y=24..29, x=5..58)
    c.chamfer_rect(5, 24, 58, 29, 1, ch[5])
    c.rect(7, 24, 56, 28, nv[2])
    c.hline(6, 57, 24, yl[5])

    # Glowing cyan aether crystals & golden astrolabe/trinkets on counter
    # Left crystal cluster
    c.rect(12, 21, 16, 27, tl[3])
    c.vline(13, 19, 26, tl[4])
    c.vline(15, 20, 26, gl[5])
    # Center large radiant crystal shard on gold pedestal
    c.rect(28, 25, 35, 27, ch[5])
    c.rect(30, 18, 33, 25, tl[3])
    c.vline(31, 17, 25, tl[5])
    c.vline(32, 18, 25, gl[6])
    # Right brass astrolabes & golden rings
    for tx in (42, 49):
        c.ellipse(tx + 1.5, 24.5, 2.5, 2.5, og[4])
        c.px(tx + 1, 23, yl[5])
        c.hline(tx, tx + 3, 27, ch[5])

    # Arched gold-and-cream striped bazaar canopy (y=4..17, x=3..60)
    for y in range(4, 17):
        t = (y - 4) / 12.0
        inset = int(round((1.0 - t) * 5))
        for x in range(3 + inset, 61 - inset):
            stripe = ((x - 3) // 6) % 2
            top_hi = y <= 7
            if stripe == 0:
                col = yl[5] if top_hi else (og[5] if y < 11 else og[4])
            else:
                col = wh[6] if top_hi else (wh[5] if y < 13 else yl[4])
            c.px(x, y, col)

    # Ornate pointed gold & cream lambrequin valance (y=17..20)
    for x in range(4, 60):
        mod = (x - 4) % 8
        drop = 2 if mod in (3, 4) else (1 if mod in (2, 5) else 0)
        for vy in range(17, 18 + drop):
            c.px(x, vy, og[4] if ((x - 4) // 8) % 2 == 0 else wh[5])
        c.px(x, 18 + drop, yl[5])

    # Golden crest spire on roof ridge
    c.hline(8, 55, 4, yl[5])
    c.rect(30, 2, 33, 4, og[5])
    c.px(31, 1, wh[6])

    c.outline_silhouette(ink[0], 1, 0, 62, 45)
    # Bright crystal glow cores AFTER outline
    c.px(13, 21, wh[6])
    c.px(14, 22, tl[5])
    c.px(31, 19, wh[6])
    c.px(31, 21, tl[5])
    c.px(31, 35, tl[5])
    c.shadow_under(6, 57, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-mkt-frt (3x3 = 48x48, Class A)
# Wooden sky-market stand piled with golden cloud-peaches, berries, and flower bouquets.
# ---------------------------------------------------------------------------
def make_mkt_frt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    fw = R["floorwood"]
    wd = R["wood"]
    cd = R["cedar"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]
    rd = R["red"]
    gn = R["green"]
    fl = R["foliage"]
    bl = R["blue"]

    # Cedar market stand legs & lower crate storage (y=28..43, x=6..41)
    c.rect(6, 28, 41, 43, fw[2])
    c.rect(8, 31, 39, 41, wd[2])
    # Two wicker fruit baskets tucked underneath stand
    for bx0 in (10, 26):
        c.chamfer_rect(bx0, 33, bx0 + 10, 41, 1, yl[2])
        c.rect(bx0 + 1, 34, bx0 + 9, 40, yl[3])
        c.hline(bx0 + 1, bx0 + 9, 33, yl[4])
        # Extra peaches & flowers peeking from under-baskets
        c.hline(bx0 + 2, bx0 + 8, 32, og[4] if bx0 == 10 else pk[4])

    # Slanted two-tier wooden produce bins (3/4 stepped display y=18..30, x=5..42)
    c.chamfer_rect(5, 18, 42, 30, 1, fw[3])
    c.hline(6, 41, 18, cd[5])
    c.hline(6, 41, 24, cd[5])
    c.vline(17, 19, 29, fw[4])
    c.vline(30, 19, 29, fw[4])

    # Bin 1 (left x=7..16): golden cloud-peaches with green leaves
    for py, px_list in ((20, (8, 11, 14)), (22, (7, 10, 13, 15)), (26, (8, 11, 14)), (28, (9, 12, 15))):
        for px0 in px_list:
            c.rect(px0, py, px0 + 1, py + 1, og[4])
            c.px(px0, py, og[5])
    c.px(10, 19, gn[4])
    c.px(14, 25, gn[4])

    # Bin 2 (center x=18..29): ruby & azure sky-berries
    for by in range(20, 29, 2):
        for bx in range(19, 29, 2):
            col = pk[3] if (bx + by) % 4 == 0 else (bl[4] if by < 24 else rd[4])
            c.rect(bx, by, bx + 1, by + 1, col)
            c.px(bx, by, pk[5] if col == pk[3] else bl[5])

    # Bin 3 (right x=31..40): fresh sky-lily & rose flower bouquets in cream cones
    for fx, fcol in ((32, pk[4]), (36, wh[6]), (34, bl[5])):
        c.rect(fx, 24, fx + 3, 28, gn[3])
        c.rect(fx, 20, fx + 3, 24, fcol)
        c.px(fx + 1, 21, yl[5])

    # Side posts & breezy cream-and-peach mini awning overhead (y=5..17)
    for sx in (6, 39):
        c.rect(sx, 12, sx + 2, 20, fw[3])
    for y in range(5, 14):
        inset = max(0, (13 - y) // 3)
        for x in range(4 + inset, 44 - inset):
            stripe = ((x - 4) // 5) % 2
            if stripe == 0:
                c.px(x, y, og[5] if y < 8 else og[4])
            else:
                c.px(x, y, wh[6] if y < 8 else yl[5])
    for x in range(4, 44):
        if (x % 5) in (1, 2, 3):
            c.px(x, 14, og[4] if ((x - 4) // 5) % 2 == 0 else wh[5])

    c.outline_silhouette(ink[0], 2, 3, 45, 45)
    c.shadow_under(6, 41, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-mkt-fth (3x2 = 48x32, Class B)
# Ornate wooden display rack draped with iridescent wing-feathers and azure silk scarves.
# ---------------------------------------------------------------------------
def make_mkt_fth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]

    # Trestle wooden base feet & lower display shelf (y=23..28, x=5..42)
    c.chamfer_rect(6, 24, 41, 28, 1, fw[2])
    c.rect(8, 24, 39, 26, fw[4])
    # Folded silk scarves on bottom shelf
    c.rect(12, 22, 20, 25, bl[4])
    c.hline(12, 20, 22, bl[5])
    c.rect(26, 22, 35, 25, pk[4])
    c.hline(26, 35, 22, pk[5])

    # Twin carved cedar vertical uprights (x=8..10 and x=37..39, y=5..26)
    for ux in (8, 37):
        c.rect(ux, 6, ux + 2, 26, fw[3])
        c.vline(ux, 6, 26, cd[5])
        c.rect(ux, 4, ux + 2, 5, yl[5])  # brass finial

    # Upper & mid brass display crossbar rods (y=7..8 and y=15..16)
    c.hline(8, 39, 7, yl[5])
    c.hline(8, 39, 8, ch[5])
    c.hline(10, 37, 15, ch[5])

    # Flowing azure & sky-white silk scarves draped on left half (x=11..23, y=7..22)
    c.rect(11, 7, 15, 21, bl[4])
    c.vline(12, 7, 20, bl[5])
    c.vline(14, 9, 21, bl[3])
    c.hline(11, 15, 21, yl[5])  # gold hem
    c.rect(17, 7, 21, 19, wh[5])
    c.vline(18, 7, 19, wh[6])
    c.vline(20, 8, 19, cw[3])
    c.hline(17, 21, 19, tl[4])

    # Bundle of tall iridescent sky-bird wing feathers on right half (x=24..36, y=5..22)
    feathers = [
        (25, 6, wh[6], tl[4]),
        (28, 5, tl[5], bl[4]),
        (31, 6, wh[6], pk[4]),
        (34, 7, yl[5], tl[4]),
    ]
    for fx, fy, tip_c, mid_c in feathers:
        c.rect(fx, fy, fx + 2, fy + 13, mid_c)
        c.rect(fx, fy, fx + 1, fy + 5, tip_c)
        c.vline(fx + 1, fy + 2, fy + 15, yl[5])  # golden quill rachis

    c.outline_silhouette(ink[0], 4, 2, 43, 29)
    c.shadow_under(6, 41, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-mkt-pot (3x2 = 48x32, Class B)
# Canopied apothecary barrow glittering with cyan, gold, and pink glass potion vials.
# ---------------------------------------------------------------------------
def make_mkt_pot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    fw = R["floorwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    pk = R["pink"]
    bl = R["blue"]
    wh = R["white"]
    nv = R["navy"]

    # Barrow push handles on left (x=3..9, y=17..19) & support leg (x=10..12, y=22..28)
    c.hline(3, 10, 17, fw[4])
    c.hline(3, 10, 18, fw[2])
    c.rect(10, 22, 12, 28, fw[2])

    # Large brass-rimmed spoked wooden wheel on right-front (center x=33, y=24)
    c.ellipse(33.0, 24.0, 4.5, 4.5, fw[2])
    c.ellipse_ring(33.0, 24.0, 4.5, 4.5, ch[5], 32)
    c.px(33, 24, yl[5])
    c.hline(30, 36, 24, fw[4])
    c.vline(33, 21, 27, fw[4])

    # Wooden barrow body & stepped apothecary tray (x=9..41, y=14..23)
    c.chamfer_rect(9, 15, 41, 23, 1, fw[3])
    c.hline(10, 40, 15, cd[5])
    c.rect(11, 17, 39, 21, wd[2])
    c.hline(11, 39, 19, ch[5])  # brass trim strip

    # Small navy-and-gold sun hood over top of barrow (x=11..39, y=3..9)
    for y in range(3, 9):
        inset = max(0, (8 - y) // 2)
        for x in range(11 + inset, 40 - inset):
            stripe = ((x - 11) // 4) % 2
            c.px(x, y, nv[3] if stripe == 0 else yl[4])
    c.hline(14, 36, 3, yl[5])
    # Slender brass canopy rods
    c.vline(12, 8, 15, ch[5])
    c.vline(38, 8, 15, ch[5])

    # Glittering rows of cyan, gold, and pink glass potion flasks (y=9..15, x=14..36)
    vials = [
        (14, tl[4], tl[5]),
        (18, pk[3], pk[5]),
        (22, og[4], yl[5]),
        (26, tl[4], wh[6]),
        (30, bl[4], gl[6]),
        (34, pk[4], wh[6]),
    ]
    for vx, body_c, hi_c in vials:
        c.rect(vx, 11, vx + 2, 15, body_c)
        c.px(vx, 12, hi_c)
        c.px(vx + 1, 10, gl[6])
        c.px(vx + 1, 9, ch[5])  # cork stopper

    c.outline_silhouette(ink[0], 1, 1, 43, 29)
    # Bright potion glow accents AFTER outline
    c.px(15, 13, tl[5])
    c.px(27, 13, tl[5])
    c.px(23, 13, yl[5])
    c.shadow_under(9, 40, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-mkt-bak (3x2 = 48x32, Class B)
# Cream-clothed bakery counter stacked with golden braided loaves and berry pies.
# ---------------------------------------------------------------------------
def make_mkt_bak() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    fw = R["floorwood"]
    cd = R["cedar"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    rd = R["red"]

    # Bakery wooden counter front elevation (y=15..28, x=5..42)
    c.rect(5, 15, 42, 28, fw[2])
    c.rect(7, 17, 40, 26, fw[3])
    c.vline(23, 17, 26, fw[2])

    # Crisp cream & powder-blue scalloped linen tablecloth over top plane (y=9..18, x=4..43)
    c.chamfer_rect(4, 9, 43, 16, 1, wh[5])
    c.rect(5, 9, 42, 14, wh[6])
    c.hline(5, 42, 15, bl[4])
    # Scalloped front linen overhang (y=16..19)
    for x in range(5, 43):
        drop = 2 if (x % 5 in (1, 2, 3)) else 1
        for dy in range(16, 16 + drop):
            c.px(x, dy, cw[4])
        c.px(x, 16 + drop, bl[4])

    # Left: wicker bread basket piled with golden braided cloud-loaves (x=7..19, y=5..13)
    c.rect(7, 10, 19, 13, ch[4])
    c.hline(7, 19, 10, yl[4])
    for lx, ly in ((8, 7), (13, 6), (10, 9)):
        c.chamfer_rect(lx, ly, lx + 5, ly + 3, 1, og[3])
        c.hline(lx + 1, lx + 4, ly, og[5])
        c.px(lx + 2, ly + 1, yl[5])  # braided score mark

    # Center: two lattice sky-berry pies on white ceramic platters (x=21..31, y=7..14)
    for px0, py0, fill_c in ((21, 9, pk[3]), (26, 6, rd[3])):
        c.chamfer_rect(px0, py0, px0 + 5, py0 + 4, 1, wh[6])
        c.rect(px0 + 1, py0 + 1, px0 + 4, py0 + 3, og[4])
        c.px(px0 + 1, py0 + 1, fill_c)
        c.px(px0 + 3, py0 + 2, fill_c)
        c.px(px0 + 2, py0 + 1, yl[5])

    # Right: tiered brass pastry stand with cream puffs (x=33..40, y=4..13)
    c.hline(33, 40, 12, ch[5])
    c.vline(36, 5, 12, ch[5])
    c.hline(34, 39, 8, yl[5])
    for cx in (34, 37):
        c.rect(cx, 6, cx + 1, 7, og[4])
        c.px(cx, 6, wh[6])
        c.rect(cx, 10, cx + 1, 11, og[4])
        c.px(cx, 10, wh[6])

    c.outline_silhouette(ink[0], 2, 3, 45, 29)
    c.shadow_under(6, 41, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-mkt-crt (2x2 = 32x32, Class B)
# Woven willow baskets overflowing with fluffy white cloud-cotton and azure silk bolts.
# ---------------------------------------------------------------------------
def make_mkt_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    ch = R["cha"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    tl = R["teal"]

    # Back-left tall willow basket filled with upright rolled azure & gold silk bolts (x=4..16, y=5..25)
    c.chamfer_rect(4, 12, 16, 25, 2, ch[4])
    for wy in range(13, 25):
        for wx in range(5, 16):
            c.px(wx, wy, yl[3] if (wx + wy) % 2 == 0 else ch[4])
    c.hline(5, 15, 12, yl[4])
    # Rolled silk bolts standing out of top (y=5..13)
    bolts = [(6, 6, bl[4], bl[5]), (10, 5, tl[4], wh[6]), (13, 7, bl[3], yl[5])]
    for bx, by, bc, hc in bolts:
        c.rect(bx, by, bx + 2, 12, bc)
        c.vline(bx, by, 12, hc)
        c.hline(bx, bx + 2, by + 3, yl[5])  # gold ribbon band

    # Front-right round wicker basket overflowing with fluffy white cloud-cotton puffs (x=13..27, y=13..28)
    c.chamfer_rect(13, 17, 27, 28, 2, ch[4])
    for wy in range(18, 28):
        for wx in range(14, 27):
            c.px(wx, wy, yl[4] if (wx + wy) % 2 == 0 else ch[5])
    c.hline(14, 26, 17, yl[5])

    # Billowing white cloud-cotton puffs mounded on top (y=11..18, x=14..26)
    puffs = [(16.5, 15.0, 3.2, 2.5), (20.5, 13.8, 3.8, 3.0), (24.0, 15.2, 2.8, 2.3)]
    for pcx, pcy, prx, pry in puffs:
        c.ellipse(pcx, pcy, prx, pry, cw[4])
        c.ellipse(pcx - 0.4, pcy - 0.5, prx - 0.6, pry - 0.5, wh[6])

    c.outline_silhouette(ink[0], 2, 3, 29, 29)
    c.shadow_under(5, 27, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-mkt-chm (2x3 = 32x48, Class A)
# Tall wooden market frame hung with shimmering crystal prisms and brass wind chimes.
# ---------------------------------------------------------------------------
def make_mkt_chm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    bl = R["blue"]

    # Crossed timber pedestal base at bottom (y=39..44, x=4..27)
    c.chamfer_rect(4, 40, 27, 44, 1, fw[2])
    c.rect(5, 40, 26, 42, fw[4])
    c.hline(6, 25, 40, cd[5])

    # Twin slender cedar uprights (x=6..8 and x=23..25, y=6..41)
    for ux in (6, 23):
        c.rect(ux, 6, ux + 2, 41, fw[3])
        c.vline(ux, 6, 41, cd[5])
        c.rect(ux, 4, ux + 2, 5, yl[5])

    # Arched sky-temple wooden top beam + lower chime bar (y=6..8 and y=22..23)
    c.rect(4, 6, 27, 8, fw[3])
    c.hline(5, 26, 6, cd[5])
    c.hline(8, 23, 23, fw[3])
    c.hline(8, 23, 22, ch[5])

    # Upper row (y=9..21): 3 dangling brass & crystal wind-bells
    for cx, bell_c, drop_c in ((11, og[4], tl[4]), (16, yl[5], gl[6]), (20, og[4], bl[5])):
        c.vline(cx, 9, 11, yl[4])
        c.rect(cx - 1, 11, cx + 1, 14, bell_c)
        c.px(cx, 11, wh[6])
        c.vline(cx, 15, 19, drop_c)
        c.px(cx, 20, tl[5])  # wind-catcher prism tag

    # Lower row (y=24..37): shimmering cyan crystal prisms & brass chime tubes
    for lx, lcol, hlen in ((10, ch[5], 34), (13, gl[6], 36), (16, tl[4], 37), (19, yl[5], 35), (21, gl[5], 33)):
        c.vline(lx, 24, hlen, lcol)
        c.px(lx, 25, wh[6])

    c.outline_silhouette(ink[0], 2, 2, 29, 45)
    # Shimmering crystal prism highlights AFTER outline
    for px_x, px_y in ((11, 20), (16, 17), (16, 30), (13, 29)):
        c.px(px_x, px_y, tl[5])
    c.px(16, 12, wh[6])
    c.shadow_under(5, 26, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-mkt-bnc (3x2 = 48x32, Class B)
# Stepped wooden florist stand holding potted sky-lilies and mini cloud-trees.
# ---------------------------------------------------------------------------
def make_mkt_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    fw = R["floorwood"]
    wd = R["wood"]
    cd = R["cedar"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    yl = R["yellow"]
    fl = R["foliage"]
    gn = R["green"]
    ch = R["cha"]

    # Two-tier stepped cedar florist bench (back shelf y=13..28, front lower step y=20..28, x=5..42)
    c.rect(5, 14, 42, 28, wd[2])
    # Upper step top plane (y=13..17)
    c.rect(5, 13, 42, 16, fw[4])
    c.hline(5, 42, 13, cd[5])
    # Lower front step top plane (y=20..24) & front apron (y=25..28)
    c.rect(4, 20, 43, 24, fw[4])
    c.hline(4, 43, 20, cd[6])
    c.rect(4, 25, 43, 28, fw[2])

    # Upper tier plants (3 pots: mini cloud-bonsai left, azure sky-lilies center, pink roses right)
    # 1) Mini cloud-pine bonsai (x=8..16, y=4..14)
    c.rect(10, 11, 15, 14, wh[5])
    c.hline(10, 15, 11, bl[4])
    c.vline(12, 8, 11, fw[3])
    c.ellipse(12.5, 6.5, 4.2, 2.5, fl[5])
    c.ellipse(12.0, 6.0, 3.0, 1.8, fl[6])
    # 2) Azure & white sky-lilies (x=20..27, y=4..14)
    c.rect(21, 11, 26, 14, ch[5])
    c.rect(21, 7, 26, 11, gn[3])
    for lx, ly, lcol in ((21, 5, wh[6]), (24, 4, bl[5]), (26, 6, tl[5])):
        c.rect(lx, ly, lx + 1, ly + 1, lcol)
    # 3) Potted sky-rose bush (x=31..39, y=5..14)
    c.rect(32, 11, 37, 14, wh[5])
    c.ellipse(34.5, 8.0, 3.8, 3.0, gn[3])
    c.px(33, 7, pk[4])
    c.px(36, 8, pk[5])
    c.px(34, 6, wh[6])

    # Lower front step pots (4 smaller ceramic pots y=16..23)
    front_pots = [
        (8, wh[5], bl[5]),
        (17, ch[5], fl[5]),
        (26, wh[5], pk[4]),
        (35, bl[4], yl[5]),
    ]
    for px0, pot_c, blm_c in front_pots:
        c.rect(px0, 20, px0 + 4, 23, pot_c)
        c.rect(px0, 17, px0 + 4, 19, gn[4])
        c.px(px0 + 1, 16, blm_c)
        c.px(px0 + 3, 17, wh[6])

    c.outline_silhouette(ink[0], 2, 2, 45, 29)
    c.shadow_under(5, 42, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-mkt-mat (3x2 = 48x32, Class B, decal=True)
# Flat patterned azure market carpet with low floor cushions.
# ---------------------------------------------------------------------------
def make_mkt_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]

    # Flat woven azure market carpet (x=4..43, y=4..27) — decal=True, NO drop shadow
    c.rect(4, 4, 43, 27, ink[1])
    c.rect(5, 5, 42, 26, nv[2])
    c.frame(6, 6, 41, 25, yl[4])
    c.rect(7, 7, 40, 24, bl[3])

    # Geometric sky-diamond & lozenge weave across carpet field
    for ry in range(8, 24):
        for rx in range(8, 40):
            d = abs((rx - 24) % 8 - 4) + abs((ry - 16) % 8 - 4)
            if d == 2:
                c.px(rx, ry, bl[5])
            elif d == 0:
                c.px(rx, ry, yl[4])
            elif (rx + ry) % 2 == 0:
                c.px(rx, ry, bl[4])

    # Fringe along top & bottom short edges or left/right edges (left & right tassels x=2..3, 44..45)
    for fy in range(6, 26, 2):
        c.hline(2, 3, fy, cw[4])
        c.hline(44, 45, fy, cw[4])

    # Three low plump floor cushions arranged cleanly inside carpet corners (still flat ground decal)
    # Top-left cream-gold cushion
    c.chamfer_rect(9, 8, 16, 13, 1, ink[0])
    c.chamfer_rect(10, 9, 15, 12, 1, wh[5])
    c.hline(11, 14, 9, wh[6])
    c.px(12, 10, yl[5])
    # Top-right coral-pink cushion
    c.chamfer_rect(31, 8, 38, 13, 1, ink[0])
    c.chamfer_rect(32, 9, 37, 12, 1, pk[4])
    c.hline(33, 36, 9, pk[5])
    c.px(34, 10, yl[5])
    # Bottom-left teal-sky bolster cushion
    c.chamfer_rect(10, 18, 18, 23, 1, ink[0])
    c.chamfer_rect(11, 19, 17, 22, 1, tl[4])
    c.hline(12, 16, 19, tl[5])
    c.px(14, 20, yl[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-mkt-blu", 4, 3, "A", make_mkt_blu),
    ("si-w01-mkt-gld", 4, 3, "A", make_mkt_gld),
    ("si-w01-mkt-frt", 3, 3, "A", make_mkt_frt),
    ("si-w01-mkt-fth", 3, 2, "B", make_mkt_fth),
    ("si-w01-mkt-pot", 3, 2, "B", make_mkt_pot),
    ("si-w01-mkt-bak", 3, 2, "B", make_mkt_bak),
    ("si-w01-mkt-crt", 2, 2, "B", make_mkt_crt),
    ("si-w01-mkt-chm", 2, 3, "A", make_mkt_chm),
    ("si-w01-mkt-bnc", 3, 2, "B", make_mkt_bnc),
    ("si-w01-mkt-mat", 3, 2, "B", make_mkt_mat),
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
    cell_w, cell_h = 336, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Airship Dock Skyport - Batch si01_b07 Sky Bazaar & Cloud Awning Stalls (4x QA | sky-island.json)",
        fill=(236, 244, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 38, 54, 255),
            outline=(70, 90, 116, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 68, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 94, 118, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 94, 118, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(110, 134, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 66, 255), outline=(116, 140, 170, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 212, 255))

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

    verify_against_catalog("si01_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
