#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b10.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b10
Title: 구름 안개 패치·떨어진 깃털·꽃잎·부유암 그림자 데칼 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: Flat 3/4 RPG ground decals ("decal": true on all 10 items, top-left sunlit lighting)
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

    def soft_bottom_rim(self, col: RGBA) -> None:
        """Add subtle 1px material-matched bottom contact edge on decal silhouettes (no dark box!)."""
        snap = self.buf[:, :, 3].copy()
        for y in range(1, self.h):
            for x in range(self.w):
                if snap[y, x] == 0 and snap[y - 1, x] == 255:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. si-w03-dec-cld (3x2 = 48x32, Class B, decal: true)
# Flat wispy white-and-powder-blue cloud vapor drifting gently over meadow grass.
# ---------------------------------------------------------------------------
def make_dec_cld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]

    # Soft powder-blue lower vapor cushion puffs (flat 3/4 foreshortened ellipses)
    base_puffs = [
        (13, 18, 7, 3.2),
        (22, 19, 9, 4.0),
        (32, 17, 7, 3.2),
        (18, 14, 6, 3.0),
        (27, 13, 7, 3.0),
    ]
    for cx, cy, rx, ry in base_puffs:
        c.ellipse(cx, cy + 1, rx, ry, cw[2])
        c.ellipse(cx, cy, rx, ry, cw[3])

    # Mid-tone airy cloud body puffs
    mid_puffs = [
        (12, 17, 6, 2.6, cw[4]),
        (21, 17, 8, 3.2, cw[5]),
        (31, 16, 6, 2.6, cw[4]),
        (18, 13, 5.5, 2.5, wh[5]),
        (27, 12, 6, 2.5, wh[5]),
    ]
    for cx, cy, rx, ry, col in mid_puffs:
        c.ellipse(cx, cy, rx, ry, col)

    # Sunlit top-left pure white cloud crests
    crests = [
        (11, 16, 4, 1.6),
        (17, 12, 4, 1.6),
        (26, 11, 4.5, 1.6),
        (20, 16, 5, 1.8),
        (30, 15, 3.5, 1.5),
    ]
    for cx, cy, rx, ry in crests:
        c.ellipse(cx, cy, rx, ry, wh[6])

    # Delicate trailing wind-wisps & detached vapor ribbons (left & right tails)
    wisps = [
        (3, 19, 9, cw[4]),
        (5, 20, 10, cw[3]),
        (36, 15, 44, cw[4]),
        (38, 16, 43, cw[3]),
        (34, 11, 41, wh[5]),
        (36, 12, 40, cw[4]),
        (14, 23, 21, cw[3]),
        (16, 22, 20, cw[5]),
    ]
    for x0, y, x1, col in wisps:
        c.hline(x0, x1, y, col)
    # Airy internal vapor window cutout so meadow shows subtly through mist curl
    c.hline(23, 26, 15, cw[3])
    c.px(24, 15, None)
    c.px(25, 15, None)

    return c


# ---------------------------------------------------------------------------
# 2. si-w03-dec-fth (2x2 = 32x32, Class B, decal: true)
# Delicate scatter of gleaming white and golden sky-bird feathers on turf.
# ---------------------------------------------------------------------------
def make_dec_fth() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    ms = R["moss"]

    def draw_small_feather(x0: int, y0: int, x1: int, y1: int, gold_vane: bool) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        dx = (x1 - x0) / steps
        dy = (y1 - y0) / steps
        nx, ny = -dy, dx
        # 1px soft turf contact shadow offset (0, +1)
        for i in range(1, steps):
            t = i / steps
            px_f = x0 + (x1 - x0) * t
            py_f = y0 + (y1 - y0) * t
            c.px(int(round(px_f)), int(round(py_f)) + 1, ms[1])
        # Feather vane & golden quill
        for i in range(steps + 1):
            t = i / steps
            px_f = x0 + (x1 - x0) * t
            py_f = y0 + (y1 - y0) * t
            if t < 0.2:
                c.px(int(round(px_f)), int(round(py_f)), og[4])
                continue
            hw = 1 if (0.25 <= t <= 0.88) else 0
            for w_off in range(-hw, hw + 1):
                bx = int(round(px_f + nx * w_off))
                by = int(round(py_f + ny * w_off))
                if gold_vane and t > 0.65:
                    col = yl[5] if w_off <= 0 else og[4]
                else:
                    col = wh[6] if w_off <= 0 else cw[4]
                c.px(bx, by, col)
            c.px(int(round(px_f)), int(round(py_f)), yl[5] if gold_vane else wh[6])

    # 5 wind-scattered sky-bird feathers lying flat at natural angles
    draw_small_feather(5, 11, 14, 7, True)
    draw_small_feather(17, 9, 26, 13, False)
    draw_small_feather(10, 19, 21, 16, True)
    draw_small_feather(5, 24, 13, 22, False)
    draw_small_feather(19, 25, 27, 21, True)

    # Tiny drifting white down tufts
    for dx, dy in ((15, 12), (8, 16), (24, 18)):
        c.px(dx, dy, wh[6])
        c.px(dx + 1, dy, cw[4])

    return c


# ---------------------------------------------------------------------------
# 3. si-w03-dec-ptl (3x2 = 48x32, Class B, decal: true)
# Airy scatter of pastel pink and cream blossom petals across grass.
# ---------------------------------------------------------------------------
def make_dec_ptl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pk = R["pink"]
    wh = R["white"]

    def draw_petal(px_c: int, py_c: int, orient: int, is_cream: bool) -> None:
        hi = wh[6] if is_cream else pk[5]
        mid = pk[5] if is_cream else pk[4]
        shd = pk[3] if is_cream else pk[2]
        if orient == 0:
            # Horizontal 3x2 notched blossom petal
            c.px(px_c - 1, py_c, hi)
            c.px(px_c, py_c, mid)
            c.px(px_c + 1, py_c - 1, hi)
            c.px(px_c, py_c + 1, shd)
        elif orient == 1:
            # Diagonal petal tilting right
            c.px(px_c, py_c - 1, hi)
            c.px(px_c + 1, py_c - 1, pk[5])
            c.px(px_c - 1, py_c, mid)
            c.px(px_c, py_c, shd)
        else:
            # Tiny single distant petal fleck
            c.px(px_c, py_c, hi)
            c.px(px_c + 1, py_c, mid)

    # Graceful wind-swept S-curve petal carpet from top-left toward bottom-right
    petals = [
        # Upper-left drift cluster
        (8, 9, 0, False), (12, 7, 1, True), (15, 10, 0, False), (11, 12, 1, False),
        (18, 9, 2, True), (6, 12, 2, False), (15, 14, 0, True),
        # Dense central swirl
        (21, 13, 1, False), (24, 12, 0, False), (27, 14, 1, True), (22, 16, 0, False),
        (26, 17, 0, False), (30, 15, 1, False), (19, 18, 2, True), (29, 19, 0, True),
        # Lower-right trailing drift
        (33, 18, 1, False), (36, 17, 0, False), (39, 20, 1, True), (34, 22, 0, False),
        (38, 23, 2, False), (42, 21, 2, True), (31, 24, 2, False),
        # Stray outer wind-blown petals
        (9, 20, 2, False), (14, 23, 1, True), (37, 10, 2, False), (41, 13, 2, True),
    ]
    for x, y, ori, crm in petals:
        draw_petal(x, y, ori, crm)

    return c


# ---------------------------------------------------------------------------
# 4. si-w03-dec-clv (2x2 = 32x32, Class B, decal: true)
# Flat emerald clover patch speckled with tiny sky-blue and white meadow daisies.
# ---------------------------------------------------------------------------
def make_dec_clv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    lw = R["lawn"]
    fl = R["foliage"]
    gn = R["green"]
    bl = R["blue"]
    gl = R["glass"]
    wh = R["white"]
    yl = R["yellow"]

    # Flat scalloped multi-lobed clover carpet (low-contrast ground turf tones!)
    lobes = [
        (11, 14, 6, 4), (19, 13, 6, 4), (15, 18, 8, 5),
        (10, 19, 5, 3.5), (21, 19, 5.5, 3.5), (16, 11, 5, 3),
    ]
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, lw[2])
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy - 0.5, rx - 1, ry - 0.8, lw[4])

    # Individual 3-leaf clover clusters textured across the mat
    clover_spots = [
        (8, 14), (12, 11), (17, 10), (22, 12), (24, 17),
        (9, 20), (14, 16), (19, 16), (15, 21), (20, 21),
    ]
    for tx, ty in clover_spots:
        c.px(tx - 1, ty, gn[3])
        c.px(tx + 1, ty, lw[5])
        c.px(tx, ty - 1, gn[4])
        c.px(tx, ty + 1, fl[2])

    # 6 tiny sky-blue & white meadow daisies blooming flat across clover
    daisies = [
        (11, 14, wh[6], yl[5]),
        (20, 13, bl[5], yl[5]),
        (16, 18, wh[6], yl[5]),
        (9, 18, gl[6], yl[4]),
        (22, 19, wh[6], yl[5]),
        (15, 12, bl[5], wh[6]),
    ]
    for dx, dy, petal_c, ctr_c in daisies:
        c.px(dx - 1, dy, petal_c)
        c.px(dx + 1, dy, petal_c)
        c.px(dx, dy - 1, petal_c)
        c.px(dx, dy + 1, petal_c)
        c.px(dx, dy, ctr_c)

    c.soft_bottom_rim(fl[1])
    return c


# ---------------------------------------------------------------------------
# 5. si-w03-dec-pdl (3x2 = 48x32, Class B, decal: true)
# Crystal-clear reflective rainwater puddle mirroring bright sky-blue and white clouds.
# ---------------------------------------------------------------------------
def make_dec_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sn = R["stone"]
    ms = R["moss"]
    bl = R["blue"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Flat organic two-lobed rainwater puddle + tiny satellite droplet puddle
    puddle_lobes = [
        (17, 16, 11, 6.0),
        (29, 17, 10, 5.5),
        (23, 14, 8, 5.0),
        (40, 22, 3.0, 1.8),
    ]
    # 1px flush damp-stone & moss ground rim
    for cx, cy, rx, ry in puddle_lobes:
        c.ellipse(cx, cy, rx + 1, ry + 1, ms[2])
    # Deep sky-blue reflective water fill
    for cx, cy, rx, ry in puddle_lobes:
        c.ellipse(cx, cy, rx, ry, bl[3])
    # Upper-inner shallow rim shading (1px recessed water meniscus)
    for cx, cy, rx, ry in puddle_lobes[:3]:
        c.ellipse(cx, cy + 0.6, rx - 1, ry - 0.8, bl[4])
        c.ellipse(cx, cy + 1.0, rx - 2.5, ry - 1.6, gl[5])

    # Mirror-reflected bright white & powder-blue cumulus cloud drifting inside puddle!
    c.ellipse(20, 16, 5.5, 2.2, cw[4])
    c.ellipse(25, 17, 5.0, 2.0, cw[5])
    c.ellipse(19, 15.5, 3.8, 1.4, wh[5])
    c.hline(17, 22, 15, wh[6])
    c.hline(23, 27, 16, wh[6])

    # Crisp horizontal water-surface sheen & shoreline sparkles
    c.hline(10, 14, 14, gl[6])
    c.hline(31, 35, 18, gl[6])
    c.px(39, 22, gl[6])
    c.px(40, 21, wh[6])
    c.px(12, 13, sn[4])

    return c


# ---------------------------------------------------------------------------
# 6. si-w03-dec-pbl (3x2 = 48x32, Class B, decal: true)
# Flat stepping scatter of smooth white limestone pebbles and tiny cyan chips.
# ---------------------------------------------------------------------------
def make_dec_pbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    wh = R["white"]
    sn = R["stone"]
    gl = R["glass"]
    tl = R["teal"]

    # 6 smooth flat white-limestone stepping stones meandering diagonally left-to-right
    stepping_stones = [
        (9, 18, 4.2, 2.4),
        (16, 13, 4.8, 2.6),
        (23, 19, 5.0, 2.8),
        (30, 14, 4.5, 2.5),
        (37, 19, 4.6, 2.5),
        (42, 14, 3.2, 1.9),
    ]
    for sx, sy, rx, ry in stepping_stones:
        c.ellipse(sx, sy + 1, rx, ry, sn[2])   # 1px ground contact shadow
        c.ellipse(sx, sy, rx, ry, cr[4])       # smooth limestone body
        c.ellipse(sx - 0.6, sy - 0.4, rx - 1.2, ry - 0.8, cr[6])
        c.px(int(sx - 1), int(sy - 1), wh[6])  # sun-bleached top sheen

    # Smaller scattered white pebbles
    small_pebbles = [
        (5, 15), (12, 22), (13, 9), (20, 16), (26, 11),
        (28, 23), (34, 18), (35, 10), (41, 22),
    ]
    for px_s, py_s in small_pebbles:
        c.rect(px_s, py_s, px_s + 1, py_s + 1, cr[5])
        c.px(px_s, py_s, wh[6])
        c.px(px_s + 1, py_s + 1, sn[3])

    # Glinting tiny cyan & turquoise floatstone crystal chips scattered among pebbles
    cyan_chips = [
        (11, 15, gl[6]), (19, 21, tl[5]), (21, 11, gl[5]),
        (27, 16, gl[6]), (33, 21, tl[5]), (39, 15, gl[6]),
    ]
    for cx_c, cy_c, ccol in cyan_chips:
        c.px(cx_c, cy_c, ccol)
        c.px(cx_c + 1, cy_c, gl[4])
        c.px(cx_c, cy_c - 1, wh[6])

    return c


# ---------------------------------------------------------------------------
# 7. si-w03-dec-pol (2x2 = 32x32, Class B, decal: true)
# Subtle shimmering golden-and-cyan fairy pollen motes resting on meadow turf.
# ---------------------------------------------------------------------------
def make_dec_pol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    lw = R["lawn"]
    ms = R["moss"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    # Three subtle flat meadow turf pads dusted with pollen
    for tx, ty, rx, ry in ((11, 17, 5.5, 3.0), (20, 15, 6.0, 3.2), (16, 21, 5.0, 2.5)):
        c.ellipse(tx, ty, rx, ry, lw[2])
        c.ellipse(tx, ty - 0.4, rx - 1.2, ry - 0.8, ms[3])

    # 3 crisp 4-point star sparkles (golden & cyan fairy motes)
    stars = [
        (11, 13, yl[5]),
        (21, 12, gl[6]),
        (16, 19, yl[5]),
    ]
    for sx, sy, arm_c in stars:
        c.px(sx - 1, sy, arm_c)
        c.px(sx + 1, sy, arm_c)
        c.px(sx, sy - 1, arm_c)
        c.px(sx, sy + 1, arm_c)
        c.px(sx, sy, wh[6])

    # Fine scatter of golden & cyan pollen dust motes drifting across turf
    motes = [
        (6, 16, yl[5]), (8, 12, og[5]), (9, 20, tl[5]), (13, 17, yl[4]),
        (15, 10, gl[6]), (15, 15, og[5]), (18, 14, yl[5]), (19, 22, yl[5]),
        (23, 17, tl[5]), (25, 14, yl[4]), (26, 20, gl[5]), (12, 23, og[4]),
    ]
    for mx, my, mcol in motes:
        c.px(mx, my, mcol)

    return c


# ---------------------------------------------------------------------------
# 8. si-w03-dec-shd (3x2 = 48x32, Class B, decal: true)
# Soft cool slate-blue circular ground shadow cast beneath a hovering rock.
# ---------------------------------------------------------------------------
def make_dec_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kw = R["kawara"]
    rt = R["rooftile"]

    # Outer feathered slate-blue penumbra matching an irregular hovering sky-boulder silhouette
    rock_lobes = [
        (23, 16, 15.5, 7.5),
        (15, 17, 9.0, 5.0),
        (31, 15, 9.5, 5.2),
        (24, 13, 10.0, 5.0),
    ]
    for cx, cy, rx, ry in rock_lobes:
        c.ellipse(cx, cy, rx, ry, kw[4])

    # Checkerboard pixel-feathered rim erosion so shadow edge looks soft with binary alpha!
    snap = c.buf[:, :, 3].copy()
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if snap[y, x] == 255:
                is_edge = any(
                    snap[ny, nx] == 0 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if is_edge and ((x + y) % 2 == 1):
                    c.px(x, y, None)

    # Mid cool-slate shadow zone
    for cx, cy, rx, ry in rock_lobes:
        c.ellipse(cx, cy, rx - 2.2, ry - 1.2, rt[3])

    # Deeper cool slate-blue core umbra directly beneath hovering floatstone mass
    c.ellipse(23, 16, 10.5, 4.8, kw[2])
    c.ellipse(18, 16.5, 6.0, 3.0, kw[2])
    c.ellipse(29, 15.5, 6.0, 3.0, kw[2])

    # Tiny detached secondary shadow cast by a small orbiting satellite pebble!
    c.ellipse(40, 21, 2.6, 1.4, rt[3])
    c.px(40, 21, kw[2])

    return c


# ---------------------------------------------------------------------------
# 9. si-w03-dec-grs (2x2 = 32x32, Class B, decal: true)
# Flat sunlit windswept emerald grass tuft decal.
# ---------------------------------------------------------------------------
def make_dec_grs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    lw = R["lawn"]
    fl = R["foliage"]
    gn = R["green"]
    yl = R["yellow"]

    # Four staggered flat turf root cushions
    tufts = [
        (10, 14),
        (20, 12),
        (13, 21),
        (22, 20),
    ]
    for tx, ty in tufts:
        c.ellipse(tx, ty + 1, 4.5, 1.8, fl[1])
        c.ellipse(tx, ty, 4.0, 1.5, lw[3])
        # Windswept emerald grass blades combing diagonally right in sky breeze
        blades = [
            (-3, 0, 0, -4, fl[4], gn[4]),
            (-1, 0, 3, -5, lw[5], gn[5]),
            (1, 0, 5, -4, fl[5], yl[4]),
            (2, 1, 6, -2, lw[4], gn[4]),
            (-2, 1, 2, -2, gn[3], gn[5]),
        ]
        for bx0, by0, bx1, by1, mid_c, tip_c in blades:
            c.line(tx + bx0, ty + by0, tx + bx1, ty + by1, mid_c)
            c.px(tx + bx1, ty + by1, tip_c)

    return c


# ---------------------------------------------------------------------------
# 10. si-w03-dec-rnb (2x2 = 32x32, Class B, decal: true)
# Glistening pastel-tinted morning dew sheen across bright sky-meadow.
# ---------------------------------------------------------------------------
def make_dec_rnb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    lw = R["lawn"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    pk = R["pink"]
    yl = R["yellow"]
    wh = R["white"]

    # Scalloped morning-meadow turf decal patch (x=4..27, y=7..25)
    lobes = [
        (12, 15, 6.5, 4.2),
        (20, 14, 6.5, 4.0),
        (16, 19, 8.0, 4.8),
        (10, 20, 5.0, 3.2),
        (22, 19, 5.2, 3.2),
    ]
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, lw[3])

    # Subtle diagonal pastel rainbow morning-dew sheen washed across meadow clusters
    for y in range(9, 25):
        for x in range(5, 28):
            if c.get_alpha(x, y) == 255:
                band = (x + y * 2) // 4
                if (x + y) % 2 == 0:
                    if band == 6:
                        c.px(x, y, pk[4])
                    elif band == 7:
                        c.px(x, y, yl[4])
                    elif band == 8:
                        c.px(x, y, tl[5])
                    elif band == 9:
                        c.px(x, y, gl[5])
                    elif band == 10:
                        c.px(x, y, bl[5])
                    else:
                        c.px(x, y, ms[4])

    # Glistening morning dewdrops catching pastel prism highlights
    dewdrops = [
        (9, 14, pk[5]),
        (13, 12, yl[5]),
        (16, 15, tl[5]),
        (19, 13, gl[6]),
        (22, 16, bl[5]),
        (12, 19, yl[5]),
        (17, 20, gl[6]),
        (21, 20, pk[5]),
    ]
    for dx, dy, dcol in dewdrops:
        c.px(dx, dy, wh[6])
        c.px(dx + 1, dy, dcol)

    c.soft_bottom_rim(lw[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-dec-cld", 3, 2, "B", make_dec_cld),
    ("si-w03-dec-fth", 2, 2, "B", make_dec_fth),
    ("si-w03-dec-ptl", 3, 2, "B", make_dec_ptl),
    ("si-w03-dec-clv", 2, 2, "B", make_dec_clv),
    ("si-w03-dec-pdl", 3, 2, "B", make_dec_pdl),
    ("si-w03-dec-pbl", 3, 2, "B", make_dec_pbl),
    ("si-w03-dec-pol", 2, 2, "B", make_dec_pol),
    ("si-w03-dec-shd", 3, 2, "B", make_dec_shd),
    ("si-w03-dec-grs", 2, 2, "B", make_dec_grs),
    ("si-w03-dec-rnb", 2, 2, "B", make_dec_rnb),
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
        if not citem.get("decal", False):
            raise ValueError(f"{item_id}: expected decal=true in catalog")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Sky Island Aether Flora & Wild - Batch si03_b10 Cloud Mist, Petals & Shadow Decals (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 35, 48, 255),
            outline=(64, 82, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 90, 112, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 90, 112, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 128, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 62, 255), outline=(110, 136, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id} [decal]", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 206, 255))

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

    verify_against_catalog("si03_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
