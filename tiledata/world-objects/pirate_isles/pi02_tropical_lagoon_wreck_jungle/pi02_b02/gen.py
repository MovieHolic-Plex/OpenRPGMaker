#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b02.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b02
Title: 백사장·라군 산호초·조개·불가사리·해변 바위 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left tropical sunlight)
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

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "pirate-isles.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "pi02_b02"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to pirate-isles.json RGBA tuples."""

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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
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


def draw_starfish(c: Canvas, cx: int, cy: int, arm_len: int, ramp: list[RGBA], hi_col: RGBA) -> None:
    """Crisp 5-armed tropical sea star with dorsal tubercle highlights."""
    angles = [-90, -18, 54, 126, 198]
    for ang in angles:
        rad = math.radians(ang)
        for s in range(1, arm_len + 1):
            px = int(round(cx + math.cos(rad) * s))
            py = int(round(cy + math.sin(rad) * s * 0.82))
            c.px(px, py, ramp[4 if s < arm_len else 2])
            if s <= arm_len - 1:
                c.px(px + (1 if ang < 60 else 0), py + 1, ramp[2])
    c.rect(cx - 1, cy - 1, cx + 1, cy, ramp[4])
    c.px(cx, cy, hi_col)


# ---------------------------------------------------------------------------
# 1. pi-w02-bch-crl (3x2 = 48x32, Class B)
# Vibrant shallow-water reef cluster of branching pink staghorn coral, orange brain coral, and turquoise sea anemones.
# ---------------------------------------------------------------------------
def make_bch_crl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pk = R["pink"]
    rd = R["red"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    cr = R["cream"]
    st = R["stone"]
    ink = R["ink"][0]

    # Shallow lagoon reef limestone shelf & turquoise water ripples at base (x=5..42, y=20..28)
    c.poly([(6, 23), (15, 19), (33, 19), (42, 23), (39, 27), (9, 27)], st[3])
    c.poly([(8, 22), (16, 19), (31, 19), (38, 22), (34, 25), (12, 25)], cr[3])
    # Turquoise shallow water caustics around reef base
    for wx, wy, wl in ((4, 26, 10), (17, 28, 13), (33, 26, 10)):
        c.hline(wx, wx + wl, wy, gl[4])
        c.hline(wx + 2, wx + wl - 2, wy, gl[6])

    # Left: Branching Pink Staghorn Coral (x=8..23, y=5..22)
    stag_branches = [
        (16, 21, 14, 12), (14, 14, 9, 8), (14, 12, 13, 5), (14, 15, 19, 8),
        (17, 21, 21, 13), (21, 13, 23, 7), (10, 10, 7, 11), (19, 10, 17, 6),
    ]
    for x0, y0, x1, y1 in stag_branches:
        c.line(x0 + 1, y0, x1 + 1, y1, rd[2])
        c.line(x0, y0, x1, y1, pk[3])
        c.line(x0 - 1, y0, x1 - 1, y1, pk[4])
        c.px(x1, y1, pk[5])

    # Center-Right: Domed Orange Brain Coral with winding meandrine grooves (cx=28, cy=19)
    c.ellipse(28, 19, 7.2, 5.5, og[2])
    c.ellipse(27.5, 18.2, 6.2, 4.6, og[4])
    c.ellipse(26.5, 17.2, 4.2, 3.0, og[5])
    # Labyrinth brain ridges & dark crevices
    for gx, gy in ((24, 17), (25, 17), (26, 18), (28, 16), (29, 17), (31, 18), (25, 20), (27, 20), (29, 20), (31, 20)):
        c.px(gx, gy, og[1])
        c.px(gx, gy - 1, R["yellow"][5] if gx < 29 else og[4])

    # Far-Right & Front-Left: Turquoise Sea Anemones & Purple Tube Sponges
    # Purple-crimson tube corals behind brain coral (x=23..27, y=8..14)
    for tx, ty_top in ((23, 9), (26, 7), (29, 10)):
        c.rect(tx, ty_top, tx + 2, 14, rd[1])
        c.vline(tx, ty_top, 14, pk[2])
        c.hline(tx, tx + 2, ty_top, pk[4])
        c.px(tx + 1, ty_top, ink)  # Tube mouth

    # Glowing turquoise sea anemone cluster on right (x=35..42, y=13..22)
    c.ellipse(38, 20, 3.5, 2.2, tl[2])
    for ax, ay in ((35, 15), (37, 13), (39, 14), (41, 15), (36, 17), (40, 17)):
        c.line(38, 19, ax, ay, tl[3])
        c.px(ax, ay, tl[5])

    # Small emerald anemone on front-left rock (x=10..14, y=20..24)
    for ax, ay in ((9, 20), (11, 19), (13, 20)):
        c.line(11, 23, ax, ay, tl[4])
        c.px(ax, ay, tl[5])

    c.outline_silhouette(ink)
    # Post-outline coral tip & water gleams
    c.px_if_opaque(13, 5, R["white"][6])
    c.px_if_opaque(37, 13, gl[6])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-bch-rck (3x2 = 48x32, Class B)
# Weathered volcanic coastal outcrop boulder encrusted with pale barnacles and wet sea moss.
# ---------------------------------------------------------------------------
def make_bch_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    cr = R["cream"]
    ink = R["ink"][0]

    # Main craggy 3/4 basalt boulder + smaller companion rock on right
    # Wet dark tidal base skirt (y=22..27)
    c.poly([(5, 24), (10, 19), (35, 19), (43, 24), (40, 27), (8, 27)], kr[1])
    # Main boulder mid/front faceted mass (x=7..33, y=7..25)
    c.poly([(7, 23), (9, 12), (16, 6), (26, 7), (32, 13), (34, 23), (26, 26), (11, 26)], kr[2])
    # Sunlit upper-left 3/4 flat-ish plateau & left bevel
    c.poly([(10, 12), (16, 6), (25, 7), (27, 12), (20, 15), (12, 14)], kr[4])
    c.poly([(12, 10), (16, 6), (22, 7), (21, 11), (14, 12)], kr[5])
    # Mid-left sunlit vertical facet
    c.poly([(9, 13), (13, 14), (20, 15), (18, 23), (10, 23)], kr[3])
    # Right shaded fractured facet + crack lines
    c.poly([(20, 15), (27, 12), (32, 14), (32, 23), (19, 24)], kr[1])
    c.line(19, 14, 21, 24, kr[0])
    c.line(14, 12, 25, 12, st[4])

    # Secondary smaller jagged basalt rock on right (x=31..43, y=14..26)
    c.poly([(31, 23), (33, 16), (38, 14), (42, 18), (42, 24), (35, 26)], kr[2])
    c.poly([(33, 16), (38, 14), (40, 17), (35, 18)], kr[4])

    # Wet emerald sea moss & jagged algae draping lower cracks & saddle (x=17..35)
    moss_patches = [
        (16, 13, 4), (18, 14, 5), (27, 13, 4), (29, 15, 5),
        (10, 22, 6), (15, 23, 7), (24, 23, 6), (33, 22, 5),
    ]
    for mx, my, mw in moss_patches:
        c.hline(mx, mx + mw - 1, my, fl[2])
        c.hline(mx, mx + mw - 2, my - 1, ms[3] if mx < 28 else fl[3])
        c.px(mx + 1, my - 2, fl[4])

    # Encrusted pale conical barnacle clusters along wave-splash zone
    for bx, by in ((11, 20), (13, 21), (14, 19), (22, 21), (24, 20), (35, 20), (37, 21), (39, 20)):
        c.rect(bx, by, bx + 1, by + 1, cr[4])
        c.px(bx, by, cr[6])
        c.px(bx + 1, by + 1, st[2])

    c.shadow_under(7, 41, 27, 28, kr[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-bch-arc (4x3 = 64x48, Class C)
# Wave-carved natural sandstone coastal sea-arch rock formation draped with emerald sea vines.
# ---------------------------------------------------------------------------
def make_bch_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ch = R["cha"]
    yl = R["yellow"]
    st = R["straw"]
    wd = R["wood"]
    fl = R["foliage"]
    gn = R["green"]
    gl = R["glass"]
    cr = R["cream"]
    ink = R["ink"][0]

    # Left massive sandstone pillar (x=5..24, y=10..42)
    c.poly([(5, 40), (7, 16), (14, 9), (24, 10), (24, 39), (19, 42), (8, 42)], ch[3])
    # Right massive sandstone pillar (x=40..59, y=11..42)
    c.poly([(40, 39), (40, 11), (50, 10), (57, 17), (59, 40), (55, 42), (43, 42)], ch[2])

    # Spanning natural stone arch bridge across top (x=12..52, y=6..23)
    c.poly([(11, 14), (17, 6), (46, 6), (53, 14), (50, 23), (41, 21), (32, 18), (23, 21), (13, 23)], ch[3])

    # Carve clean transparent archway opening underneath bridge (x=22..41, y=20..42)
    for y in range(19, 44):
        for x in range(21, 43):
            # Rounded natural wave-carved vault ceiling
            arch_top = 19 + int(((x - 31.5) / 10.5) ** 2 * 9.0)
            if y >= arch_top:
                c.px(x, y, None)

    # 3/4 Top sunlit sandstone deck plateau across bridge & pillar shoulders (y=6..14)
    c.poly([(14, 11), (18, 6), (45, 6), (50, 11), (44, 14), (19, 14)], yl[3])
    c.poly([(16, 10), (19, 6), (41, 6), (43, 10), (22, 12)], yl[4])
    c.hline(20, 38, 7, yl[5])

    # Sedimentary horizontal sandstone strata bands & sunlit left rock faces
    for y in range(14, 41):
        strata = y % 5 == 0
        for x in range(6, 59):
            if c.buf[y, x, 3] == 0:
                continue
            # Dark wet tidal wave-undercut base (y >= 36)
            if y >= 37:
                c.px(x, y, wd[1] if (x + y) % 3 == 0 else ch[1])
            elif strata:
                c.px(x, y, ch[2] if x < 32 else ch[1])
            elif (8 <= x <= 17 and y < 36) or (41 <= x <= 47 and 15 <= y <= 35):
                if (x + y * 2) % 7 != 0:
                    c.px(x, y, ch[5] if x < 16 else ch[4])
            # Underside of arch vault in deep cool shadow
            arch_top = 19 + int(((x - 31.5) / 10.5) ** 2 * 9.0)
            if 20 <= x <= 43 and arch_top - 3 <= y < arch_top:
                c.px(x, y, ch[1])

    # Turquoise foam & wet barnacles around pillar footings (y=38..43)
    for px0, px1 in ((6, 20), (42, 57)):
        c.hline(px0, px1, 42, gl[4])
        c.hline(px0 + 3, px1 - 3, 43, gl[6])
        for bx in range(px0 + 2, px1 - 1, 4):
            c.px(bx, 39, cr[5])
            c.px(bx + 1, 40, cr[4])

    # Jagged coastal shrubs & dangling emerald sea vines draped over top arch!
    vine_clusters = [(17, 9, 4), (27, 8, 5), (34, 9, 4), (45, 10, 4)]
    for vx, vy, vw in vine_clusters:
        for dx in range(-vw, vw + 1):
            jag = (abs(dx * 3 + vx) % 3)
            for dy in range(-1, 2 + jag):
                col = gn[4] if dy <= 0 else (gn[3] if dy == 1 else fl[2])
                c.px(vx + dx, vy + dy, col)
        # Hanging trailing vine strands down arch face
        for strand_off, slen in ((-1, 7), (2, 10)):
            sx = vx + strand_off
            for sy in range(vy + 2, vy + 2 + slen):
                c.px(sx + (sy % 2), sy, fl[3] if sy < vy + slen - 1 else gn[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-bch-clm (2x2 = 32x32, Class B)
# Oversized fluted giant reef clam resting open to reveal turquoise mantle and a gleaming white pearl.
# ---------------------------------------------------------------------------
def make_bch_clm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    kn = R["kinari"]
    tl = R["teal"]
    fl = R["foliage"]
    pk = R["pink"]
    wh = R["white"]
    yl = R["yellow"]
    ink = R["ink"][0]

    # Sandy coral rubble cushion under clam (x=5..26, y=22..28)
    c.ellipse(16, 25, 10.5, 3.2, yl[2])
    c.ellipse(15, 24.5, 8.5, 2.4, yl[3])

    # Hinged open UPPER fluted shell valve standing upright at rear (x=5..26, y=4..17)
    c.ellipse(16, 12, 10.5, 7.5, cr[3])
    # Scalloped wavy upper rim & radial ribs fanning from hinge (16, 17)
    for dx in range(-9, 10, 3):
        c.px(16 + dx, 4 + (abs(dx) // 3), cr[5])
        c.line(16, 17, 16 + dx, 5 + (abs(dx) // 3), cr[4] if dx <= 0 else cr[2])
        c.line(17, 17, 17 + dx, 6 + (abs(dx) // 3), kn[2])
    # Pearlescent pink-cream inner bowl of upper valve
    c.ellipse(16, 13.5, 8.2, 4.8, kn[4])
    c.ellipse(15.5, 13.0, 6.5, 3.5, pk[5])

    # Dark fleshy interior cavity + undulating turquoise/emerald giant clam mantle (x=6..25, y=15..23)
    c.ellipse(16, 18.5, 9.5, 4.5, fl[1])
    c.ellipse(16, 18.5, 8.8, 3.8, tl[3])
    # Wavy iridescent turquoise mantle lobes around rim
    for mx in range(8, 25, 2):
        wy = 16 + (mx % 3 == 0)
        c.px(mx, wy, tl[5])
        c.px(mx, wy + 4, tl[4])
        c.px(mx + 1, wy + 2, fl[2])

    # Gleaming oversized Pearl nestled in center cushion (cx=16, cy=17)
    c.ellipse(16, 17, 3.4, 3.2, kn[4])
    c.ellipse(15.6, 16.6, 2.5, 2.3, wh[5])

    # Fluted LOWER foreground shell valve lip with dramatic scalloped flutes (x=5..26, y=19..26)
    for x in range(6, 26):
        wave = int(round(1.3 * math.sin((x - 6) * 0.95)))
        y_top = 20 + wave
        y_bot = 25 + int(abs(x - 16) < 6)
        for y in range(y_top, y_bot + 1):
            rib = ((x - 6) % 3 == 0)
            if y == y_top:
                col = cr[6] if x < 18 else cr[4]
            elif rib:
                col = cr[4] if x < 17 else cr[2]
            else:
                col = cr[3] if x < 17 else cr[1]
            c.px(x, y, col)

    c.shadow_under(6, 25, 27, 28, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing iridescent pearl sheen & turquoise mantle sparkles!
    c.px(15, 15, wh[6])
    c.px(14, 16, wh[6])
    c.px(15, 16, wh[6])
    c.px(17, 18, pk[5])
    c.px(10, 18, tl[5])
    c.px(22, 18, tl[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-bch-drf (3x2 = 48x32, Class B)
# Sun-bleached gnarled coastal driftwood log half-buried in warm golden sand with perched crab.
# ---------------------------------------------------------------------------
def make_bch_drf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    ch = R["cha"]
    rd = R["red"]
    og = R["orange"]
    ink = R["ink"][0]

    # Warm golden beach sand drift mound half-burying the lower log (x=5..43, y=19..27)
    c.poly([(5, 24), (14, 20), (35, 19), (43, 23), (40, 27), (8, 27)], yl[3])
    c.poly([(8, 23), (15, 20), (32, 20), (36, 23), (12, 25)], yl[4])
    c.hline(14, 28, 21, yl[5])
    for sx, sy in ((11, 25), (22, 26), (34, 25), (38, 24)):
        c.px(sx, sy, ch[4])

    # Gnarled sun-bleached driftwood trunk angled diagonally (left root fork -> right hollow end)
    # Forked bleached root stubs on left (x=4..14, y=9..22)
    c.poly([(5, 10), (8, 9), (14, 15), (12, 18)], cd[5])
    c.poly([(3, 19), (7, 17), (13, 18), (12, 21)], cd[3])

    # Main weathered log cylinder (x=10..41, y=12..23)
    for x in range(10, 41):
        t = (x - 10) / 30.0
        yc = 17.0 + 1.2 * math.sin(t * 3.5) + t * 1.5
        hw = 4.2 - 0.6 * t
        y0, y1 = int(round(yc - hw)), int(round(yc + hw))
        for y in range(y0, y1 + 1):
            v = (y - y0) / max(1, y1 - y0)
            grain = ((x + y * 2) % 6 == 0)
            if v < 0.28:
                col = cr[5] if not grain else cd[5]
            elif v < 0.58:
                col = cd[5] if not grain else cd[3]
            elif v < 0.82:
                col = cd[3]
            else:
                col = wd[2]
            c.px(x, y, col)

    # Dark hollow end-grain opening on right (cx=40, cy=19) + knot hole at (22, 17)
    c.ellipse(40, 19, 2.4, 3.4, cd[3])
    c.ellipse(40, 19, 1.5, 2.2, dw[1])
    c.rect(21, 16, 23, 18, wd[2])
    c.px(22, 17, dw[0])
    # Snapped upper branch stub at x=27..30, y=10..14
    c.poly([(26, 14), (28, 10), (30, 11), (29, 15)], cd[4])
    c.px(28, 10, cr[5])

    # Perched bright crimson-orange beach crab on top of log! (cx=18, cy=11)
    c.rect(16, 10, 20, 12, rd[3])
    c.hline(17, 19, 10, og[4])
    # Raised pincer claws & little walking legs
    c.px(14, 9, rd[4])
    c.px(15, 10, rd[3])
    c.px(22, 9, rd[4])
    c.px(21, 10, rd[3])
    for lx in (15, 21):
        c.px(lx, 12, rd[2])
        c.px(lx, 13, rd[1])
    # Tiny dark eye stalks
    c.px(17, 9, ink)
    c.px(19, 9, ink)

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-bch-tid (3x2 = 48x32, Class B, decal=True)
# Flat rocky coastal tidepool basin holding clear turquoise seawater, red starfish, and hermit crab.
# ---------------------------------------------------------------------------
def make_bch_tid() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    pv = R["pavement"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    cr = R["cream"]
    ink = R["ink"][0]

    # Flat irregular wave-worn rock rim encircling tidepool (x=4..43, y=5..26, decal=True)
    for y in range(4, 28):
        for x in range(3, 45):
            dx = (x - 24.0) / 19.5
            dy = (y - 16.0) / 10.5
            ang = math.atan2(dy, dx)
            jag_out = 0.11 * math.sin(ang * 7.0 + 1.0) + 0.07 * math.cos(ang * 11.0)
            jag_in = 0.08 * math.sin(ang * 6.0 + 2.0)
            d = math.hypot(dx, dy)
            if d <= 0.72 + jag_in:
                # Clear turquoise seawater pool (3/4 north rock inner wall visible along top edge!)
                if dy < -0.44 + jag_in:
                    c.px(x, y, pv[1])  # Submerged north rock shelf wall
                elif d > 0.56 + jag_in:
                    c.px(x, y, tl[4])  # Shallow turquoise rim water
                elif d > 0.34:
                    c.px(x, y, gl[4])
                else:
                    c.px(x, y, gl[3])  # Deeper center water
            elif d <= 1.0 + jag_out:
                if d > 0.92 + jag_out:
                    c.px(x, y, ink if dy > 0 else pv[1])
                elif dx + dy < -0.3:
                    c.px(x, y, st[4] if (x + y) % 4 != 0 else st[5])
                elif (x * 5 + y * 7) % 11 == 0:
                    c.px(x, y, fl[2])  # Wet green sea-moss fleck on rock rim
                else:
                    c.px(x, y, st[2] if dy > 0.2 else st[3])

    # Submerged green sea-lettuce/kelp fronds inside left edge of pool
    for kx, ky in ((12, 14), (13, 15), (11, 16), (14, 16), (34, 18), (35, 17)):
        c.px(kx, ky, fl[3])
        c.px(kx, ky - 1, tl[5])

    # Vivid crimson-red 5-arm starfish resting on tidepool floor (cx=20, cy=17)
    draw_starfish(c, 20, 17, 3, rd, og[5])

    # Little spiral-shell hermit crab crawling on shallow right ledge (x=29..33, y=13..16)
    c.rect(30, 13, 32, 15, ch[5])
    c.px(31, 13, cr[5])
    c.px(32, 14, ch[3])
    c.px(29, 15, rd[3])  # Tiny crab legs peeking from shell
    c.px(29, 13, rd[3])

    # Specular water surface ripples
    c.hline(15, 19, 12, gl[6])
    c.hline(25, 28, 19, gl[6])
    c.px(16, 12, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-bch-tlt (2x2 = 32x32, Class B, decal=True)
# Shallow scooped beach sand nest holding white sea-turtle eggs beside flipper tracks.
# ---------------------------------------------------------------------------
def make_bch_tlt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yl = R["yellow"]
    ch = R["cha"]
    st = R["straw"]
    cr = R["cream"]
    wh = R["white"]

    # Scooped circular sand nest crater on upper-right (cx=18, cy=13, rx=10, ry=8)
    for y in range(4, 23):
        for x in range(7, 29):
            dx = (x - 18.0) / 10.2
            dy = (y - 13.0) / 7.8
            ang = math.atan2(dy, dx)
            jag = 0.08 * math.sin(ang * 9.0 + 1.2)
            d = math.hypot(dx, dy)
            if d <= 0.56:
                # Shaded inner nest bowl (darker on top-left inner wall in 3/4 view!)
                c.px(x, y, ch[3] if (dx + dy < 0.0) else ch[4])
            elif d <= 1.0 + jag:
                # Raised pushed-up warm sand berm around nest
                if d > 0.90 + jag:
                    c.px(x, y, ch[3] if dy > 0 else st[3])
                elif dx + dy < -0.15:
                    c.px(x, y, yl[5] if d < 0.78 else yl[4])
                else:
                    c.px(x, y, yl[3] if (x + y) % 3 != 0 else ch[5])

    # Cluster of 7 round creamy-white sea-turtle eggs nestled inside hollow!
    eggs = [(16, 12), (19, 11), (21, 13), (15, 14), (18, 14), (20, 15), (17, 16)]
    for ex, ey in eggs:
        c.rect(ex - 1, ey - 1, ex + 1, ey + 1, cr[4])
        c.px(ex - 1, ey - 1, wh[6])
        c.px(ex, ey - 1, cr[6])
        c.px(ex + 1, ey + 1, st[2])

    # Sea-turtle flipper tracks sweeping away toward bottom-left lagoon edge (x=3..16, y=19..29)
    flipper_marks = [
        (13, 21), (10, 23), (7, 25), (4, 27),  # Left flipper chevrons
        (18, 23), (15, 25), (12, 27), (9, 29),  # Right flipper chevrons
    ]
    for fx, fy in flipper_marks:
        c.hline(fx, fx + 2, fy, ch[3])
        c.hline(fx, fx + 2, fy + 1, yl[4])
        c.px(fx + 1, fy - 1, ch[4])

    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-bch-str (2x2 = 32x32, Class B, decal=True)
# Flat beach scatter of orange starfish, pink conch shells, and spiral sand dollars.
# ---------------------------------------------------------------------------
def make_bch_str() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    og = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    rd = R["red"]
    cr = R["cream"]
    kn = R["kinari"]
    tl = R["teal"]
    ch = R["cha"]
    ink = R["ink"][0]

    # Subtle wet-sand contact rings beneath each shell (flat beach decal)
    c.ellipse(10, 12, 5.5, 4.5, ch[4])
    c.ellipse(22, 14, 5.5, 4.0, ch[4])
    c.ellipse(14, 24, 4.5, 3.2, ch[4])

    # 1) Vivid 5-arm Orange Starfish at upper-left (cx=10, cy=11)
    draw_starfish(c, 10, 11, 5, og, yl[5])
    c.px(10, 9, yl[4])
    c.px(8, 11, yl[4])
    c.px(12, 11, yl[4])

    # 2) Spiraled Pink Queen Conch Shell at middle-right (x=17..27, y=9..17)
    c.poly([(17, 13), (21, 9), (26, 11), (28, 14), (24, 17), (19, 16)], pk[3])
    c.poly([(19, 12), (22, 10), (25, 11), (24, 14), (20, 14)], pk[4])
    # Flared rosy-crimson inner aperture lip + spiral spire ridges
    c.hline(19, 24, 16, rd[3])
    c.hline(20, 23, 15, pk[5])
    c.px(26, 12, cr[5])
    c.px(24, 11, rd[2])
    c.px(22, 11, cr[5])
    c.hline(19, 25, 17, ink)

    # 3) Pale bleached Sand Dollar with 5-petal star pattern at bottom-center (cx=14, cy=23)
    c.ellipse(14, 23, 4.2, 3.2, cr[5])
    c.ellipse(13.6, 22.6, 3.2, 2.2, cr[6])
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)):
        c.px(14 + dx, 23 + dy, kn[2])
    c.px(14, 23, cr[6])

    # 4) Small Turquoise Fan Scallop Shell at bottom-right (x=22..26, y=21..25)
    c.poly([(22, 23), (24, 21), (26, 22), (26, 25), (23, 25)], tl[3])
    c.px(23, 22, tl[5])
    c.px(25, 22, tl[4])
    c.px(24, 25, tl[1])

    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-bch-snd (2x2 = 32x32, Class B)
# Playful turreted beach sandcastle decorated with tiny scallop shells and a paper skull flag.
# ---------------------------------------------------------------------------
def make_bch_snd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yl = R["yellow"]
    ch = R["cha"]
    st = R["straw"]
    wd = R["wood"]
    pk = R["pink"]
    tl = R["teal"]
    cr = R["cream"]
    ink = R["ink"][0]

    # Outer sculpted sandy moat berm & base apron (x=3..28, y=21..28)
    c.ellipse(16, 25, 12.5, 3.8, ch[4])
    c.ellipse(16, 24.5, 11.2, 3.0, yl[3])
    c.hline(8, 23, 27, yl[4])

    # Curtain wall connecting corner bucket towers (x=7..24, y=16..24)
    c.rect(8, 16, 23, 24, yl[3])
    c.rect(8, 16, 15, 24, yl[4])
    # Crenellations along front curtain wall
    for mx in range(9, 23, 3):
        c.rect(mx, 14, mx + 1, 15, yl[4] if mx < 16 else yl[3])
        c.px(mx, 14, yl[5])

    # Tall central bucket-molded Keep Tower (x=12..19, y=9..21)
    c.rect(12, 10, 19, 21, yl[3])
    c.rect(12, 10, 15, 21, yl[4])
    c.vline(19, 10, 21, ch[4])
    for mx in (12, 15, 18):
        c.rect(mx, 8, mx + 1, 9, yl[5] if mx < 18 else yl[3])
    # Tiny dark slit window in upper keep
    c.vline(16, 12, 13, ch[1])

    # Left & Right foreground round bucket towers (x=5..10 and x=21..26, y=14..25)
    for tx, lit_side in ((5, True), (21, False)):
        c.rect(tx, 15, tx + 5, 25, yl[3] if lit_side else ch[5])
        c.rect(tx, 15, tx + 2, 25, yl[4] if lit_side else yl[3])
        c.vline(tx + 5, 15, 25, ch[4] if lit_side else ch[3])
        for mx in (tx, tx + 2, tx + 4):
            c.px(mx, 14, yl[5] if lit_side else yl[4])

    # Arched dark sand-cave doorway in center front (x=14..17, y=20..25)
    c.rect(14, 21, 17, 25, ch[1])
    c.hline(15, 16, 20, ch[1])
    c.vline(15, 21, 25, wd[1])

    # Tiny pink & turquoise scallop shell ornaments pressed into sand walls!
    c.rect(7, 20, 8, 21, pk[4])
    c.px(7, 20, pk[5])
    c.rect(23, 20, 24, 21, tl[4])
    c.px(23, 20, tl[5])
    c.px(15, 18, pk[4])

    # Miniature twig flagpole atop central keep flying a tiny black pirate skull flag! (y=2..8)
    c.vline(15, 2, 8, wd[4])
    c.rect(16, 2, 22, 6, R["kuro"][1])
    # Tiny white skull pixels on mini flag
    c.rect(18, 3, 19, 4, cr[6])
    c.px(17, 5, cr[5])
    c.px(20, 5, cr[5])

    c.shadow_under(5, 26, 28, 29, st[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-bch-fpt (3x2 = 48x32, Class B, decal=True)
# Flat sandy footprints leading directly to a bold red driftwood-marked treasure X on beach.
# ---------------------------------------------------------------------------
def make_bch_fpt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    ch = R["cha"]
    rd = R["red"]
    br = R["brick"]
    st = R["straw"]
    ink = R["ink"][0]

    # Trail of alternating pirate boot footprints marching from bottom-left (5, 25) to X (34, 15)
    steps = [
        (5, 25), (10, 21), (15, 24), (19, 19), (24, 21),
    ]
    for idx, (fx, fy) in enumerate(steps):
        # Raised sunlit sand rim around sunken boot print
        c.rect(fx - 1, fy - 1, fx + 4, fy + 3, yl[4])
        # Sunken shaded boot sole + heel impression
        c.rect(fx, fy, fx + 1, fy + 1, ch[2])   # Boot heel
        c.rect(fx + 2, fy, fx + 3, fy + 1, ch[3])  # Boot toe
        c.px(fx + 1, fy + 2, yl[5])

    # Disturbed golden sand patch under the Treasure X (cx=35, cy=15)
    for y in range(8, 24):
        for x in range(26, 44):
            dx = (x - 35.0) / 8.5
            dy = (y - 15.5) / 6.8
            if dx * dx + dy * dy <= 1.0 + 0.12 * math.sin(x + y):
                c.px(x, y, yl[3] if (x + y) % 3 != 0 else ch[5])

    # Bold crimson-painted / red-bandana-wrapped driftwood Treasure 'X' (x=28..42, y=9..22)
    for d in range(-6, 7):
        # Arm 1: top-left to bottom-right
        x1, y1 = 35 + d, 15 + int(round(d * 0.85))
        c.rect(x1 - 1, y1 - 1, x1 + 1, y1 + 1, rd[2])
        c.px(x1 - 1, y1 - 1, rd[4])
        c.px(x1, y1, rd[3])
        c.px(x1 + 1, y1 + 1, ink)
        # Arm 2: bottom-left to top-right
        x2, y2 = 35 + d, 15 - int(round(d * 0.85))
        c.rect(x2 - 1, y2 - 1, x2 + 1, y2 + 1, rd[2])
        c.px(x2 - 1, y2 - 1, rd[4])
        c.px(x2, y2, br[4])
        c.px(x2 + 1, y2 + 1, ink)

    # Hemp rope lashing knot at exact center of the X (35, 15)
    c.rect(34, 14, 36, 16, st[4])
    c.px(34, 14, yl[5])
    c.px(36, 16, ch[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-bch-crl", 3, 2, "Class B", make_bch_crl),
    ("pi-w02-bch-rck", 3, 2, "Class B", make_bch_rck),
    ("pi-w02-bch-arc", 4, 3, "Class C", make_bch_arc),
    ("pi-w02-bch-clm", 2, 2, "Class B", make_bch_clm),
    ("pi-w02-bch-drf", 3, 2, "Class B", make_bch_drf),
    ("pi-w02-bch-tid", 3, 2, "Class B (decal)", make_bch_tid),
    ("pi-w02-bch-tlt", 2, 2, "Class B (decal)", make_bch_tlt),
    ("pi-w02-bch-str", 2, 2, "Class B (decal)", make_bch_str),
    ("pi-w02-bch-snd", 2, 2, "Class B", make_bch_snd),
    ("pi-w02-bch-fpt", 3, 2, "Class B (decal)", make_bch_fpt),
]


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
    cell_w, cell_h = 360, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Tropical Lagoon, Wreck & Jungle - Batch pi02_b02 Lagoon Coral, Rocks & Beach Decals (4x QA | pirate-isles.json)",
        fill=(235, 244, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 48, 255),
            outline=(64, 92, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 288
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 66, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 96, 114, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 96, 114, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 134, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 46, 58, 255), outline=(104, 144, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 245, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 192, 206, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
