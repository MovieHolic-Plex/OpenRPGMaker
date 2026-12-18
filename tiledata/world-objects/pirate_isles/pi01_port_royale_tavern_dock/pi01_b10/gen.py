#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b10.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b10
Title: 항구 야경 등불·배럴·표지판·해적 깃발·우물 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects hang=true on pi-w01-prt-lmp, decal=true on pi-w01-prt-cob)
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

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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
# 1. pi-w01-prt-wel (3x3 = 48x48, formClass B)
# Circular pale-coralstone island harbor freshwater well topped with timber winch roof and hanging bucket.
# ---------------------------------------------------------------------------
def make_prt_wel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    kn = R["kinari"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    tl = R["teal"]
    gl = R["glass"]
    rw = R["straw"]
    st = R["steel"]
    ms = R["moss"]

    # Circular pale-coralstone well masonry wall (cx=23.5, y=27..43)
    c.ellipse(23.5, 40, 14.5, 4.2, kn[1])
    for y in range(27, 41):
        for x in range(9, 39):
            dx = (x - 23.5) / 14.5
            if abs(dx) <= 1.0:
                # Coursed coralstone block joints
                course = (y - 27) // 4
                joint = ((x + course * 4) % 7 == 0) or ((y - 27) % 4 == 0)
                if joint:
                    col = cr[2]
                elif dx < -0.25:
                    col = cr[5]
                elif dx < 0.35:
                    col = cr[4]
                else:
                    col = kn[2]
                # Subtle coastal moss near damp bottom courses
                if y >= 37 and (x * 5 + y) % 9 == 0:
                    col = ms[3]
                c.px(x, y, col)

    # 3/4 Wide coralstone coping rim & deep turquoise freshwater shaft interior (cy=27)
    c.ellipse(23.5, 27.5, 15.2, 5.2, cr[3])
    c.ellipse(23.5, 27.0, 14.8, 4.8, cr[5])
    c.ellipse(23.5, 27.2, 11.2, 3.3, gl[1])
    c.ellipse(23.5, 27.6, 9.5, 2.5, tl[3])
    c.hline(19, 26, 27, tl[4])

    # Twin weathered timber uprights rising from well sides (x=10..12 and x=35..37, y=11..28)
    for px0 in (10, 35):
        c.rect(px0, 11, px0 + 2, 28, wd[3])
        c.vline(px0, 11, 28, cd[4])
        c.vline(px0 + 2, 11, 28, dw[2])

    # Horizontal wooden windlass winch axle + coiled hemp rope + iron crank handle (y=17..22)
    c.hline(12, 35, 18, fw[3])
    c.hline(12, 35, 17, cd[4])
    c.rect(20, 16, 26, 19, rw[4])
    for rx in range(20, 27, 2):
        c.vline(rx, 16, 19, rw[3])
    # Iron S-crank handle on right upright
    c.hline(38, 40, 18, st[3])
    c.vline(40, 18, 21, st[4])
    c.hline(40, 42, 21, wd[4])

    # Hanging hooped oak water bucket brimming with fresh turquoise water (x=21..26, y=20..26)
    c.vline(23, 19, 21, rw[4])
    c.rect(21, 22, 26, 26, fw[3])
    c.hline(21, 26, 24, st[2])
    c.hline(22, 25, 22, tl[4])

    # Pitched 3/4 weathered driftwood & terracotta-shingle well canopy roof (y=3..12)
    c.poly([(8, 3), (39, 3), (43, 11), (4, 11)], R["brick"][4])
    for ry in (5, 8):
        c.hline(6, 41, ry, R["brick"][2])
    for sx in range(9, 40, 5):
        c.vline(sx, 4, 10, R["brick"][3])
    c.hline(8, 39, 3, cd[5])
    c.hline(4, 43, 11, dw[2])

    c.shadow_under(9, 39, 44, 45, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(23, 22, R["white"][6])
    c.px_if_opaque(21, 27, gl[6])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-prt-sgn (2x3 = 32x48, formClass B)
# Crooked driftwood harbor signpost nailed with three painted directional planks and a hanging skull charm.
# ---------------------------------------------------------------------------
def make_prt_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    rw = R["straw"]
    br = R["brick"]
    tl = R["teal"]
    yl = R["yellow"]
    st = R["steel"]

    # Coralstone & coiled-rope base anchoring crooked signpost (x=10..21, y=39..44)
    c.ellipse(15.5, 42.5, 5.5, 2.2, cr[3])
    c.ellipse(15, 41.5, 4.5, 1.8, cr[4])
    c.hline(13, 18, 39, rw[4])
    c.hline(13, 18, 40, rw[3])

    # Crooked sun-bleached driftwood center post (slight pirate lean: x=14..17, y=4..40)
    for y in range(4, 41):
        shift = 0 if y > 26 else (1 if y > 14 else 0)
        px0 = 14 + shift
        c.rect(px0, y, px0 + 2, y, wd[3])
        c.px(px0, y, cd[5])
        c.px(px0 + 1, y, cd[4])
    c.hline(14, 16, 4, cd[6])

    # Sign Plank 1 (Top y=8..12, pointing RIGHT -> Tavern / Rum): faded crimson-terracotta board
    c.poly([(8, 8), (24, 8), (28, 10), (24, 12), (8, 12)], br[4])
    c.hline(8, 24, 8, br[5])
    c.hline(10, 22, 10, cr[5])  # Painted lettering & golden mug icon
    c.rect(10, 9, 11, 11, yl[4])
    c.px(15, 10, st[5])  # Iron nail head

    # Tiny ivory pirate skull charm dangling on twine under right side of top sign (x=23..25, y=13..17)
    c.vline(24, 13, 14, rw[4])
    c.rect(23, 15, 25, 16, cr[6])
    c.px(23, 16, dw[0])
    c.px(25, 16, dw[0])
    c.px(24, 17, cr[5])

    # Sign Plank 2 (Middle y=17..21, pointing LEFT <- Harbor Dock): sea-washed turquoise board
    c.poly([(7, 17), (22, 17), (22, 21), (7, 21), (3, 19)], tl[3])
    c.hline(7, 22, 17, tl[4])
    c.hline(8, 19, 19, cr[5])
    c.px(16, 19, st[5])

    # Sign Plank 3 (Lower y=25..29, pointing RIGHT -> Treasure Cove): weathered ochre driftwood plank
    c.poly([(9, 25), (23, 26), (27, 28), (23, 30), (9, 29)], yl[3])
    c.hline(9, 23, 25, yl[4])
    c.hline(11, 20, 27, dw[2])
    c.px(22, 28, R["red"][3])  # Red X treasure mark
    c.px(15, 27, st[5])

    c.shadow_under(10, 22, 45, 45, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-prt-fnt (3x3 = 48x48, formClass B)
# Weathered limestone port square fountain sculpted with twin bronze dolphins spouting turquoise water.
# ---------------------------------------------------------------------------
def make_prt_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    sn = R["stone"]
    tl = R["teal"]
    gl = R["glass"]
    rt = R["rooftile"]
    yl = R["yellow"]
    wh = R["white"]

    # Lower 3/4 Circular Limestone Fountain Basin Wall (cx=23.5, y=28..43)
    c.ellipse(23.5, 40.5, 19.5, 4.8, sn[2])
    for y in range(28, 41):
        for x in range(4, 44):
            dx = (x - 23.5) / 19.5
            if abs(dx) <= 1.0:
                if (x - 4) % 6 == 0 and y >= 31:
                    col = sn[2]
                elif dx < -0.25:
                    col = cr[5]
                elif dx < 0.35:
                    col = cr[4]
                else:
                    col = sn[3]
                c.px(x, y, col)

    # Wide 3/4 Limestone Basin Coping Rim & Sparkling Turquoise Lagoon Water Pool (cy=28.5)
    c.ellipse(23.5, 28.5, 20.0, 6.5, cr[3])
    c.ellipse(23.5, 28.0, 19.5, 6.0, cr[5])
    c.ellipse(23.5, 28.3, 16.5, 4.5, tl[3])
    c.ellipse(23.5, 28.3, 13.0, 3.4, tl[4])
    c.ellipse_ring(23.5, 28.3, 11.0, 2.7, gl[5], 40)

    # Central Fluted Scallop-Shell Limestone Pedestal & Upper Bowl (x=15..32, y=17..28)
    c.rect(21, 20, 26, 28, cr[4])
    c.vline(21, 20, 28, cr[5])
    c.ellipse(23.5, 18.5, 8.5, 3.0, cr[4])
    c.ellipse(23.5, 18.0, 8.0, 2.6, cr[5])
    c.ellipse(23.5, 18.2, 6.2, 1.8, tl[4])

    # Twin Sculpted Patinated-Bronze Dolphins (intertwined tails at y=6..11, heads spouting outward at y=13..16)
    # Central intertwined bronze tail fluke crest
    c.poly([(21, 6), (23, 8), (20, 9)], tl[3])
    c.poly([(26, 6), (24, 8), (27, 9)], rt[4])
    c.rect(22, 8, 25, 15, rt[3])
    # Left bronze dolphin body & snout facing left (x=16..22, y=11..17)
    c.poly([(22, 10), (17, 13), (17, 16), (22, 16)], rt[4])
    c.hline(17, 21, 12, yl[4])
    c.px(19, 14, tl[3])  # Verdigris patina accent
    # Right bronze dolphin body & snout facing right (x=25..31, y=11..17)
    c.poly([(25, 10), (30, 13), (30, 16), (25, 16)], rt[3])
    c.hline(26, 29, 12, rt[5])
    c.px(28, 14, tl[2])

    # Arched Water Jets spouting from dolphin mouths & cascading curtains from upper bowl into main pool
    # Left jet arc (x=10..16, y=14..27)
    for jx, jy in ((15, 14), (13, 15), (12, 17), (11, 20), (11, 23), (11, 26)):
        c.px(jx, jy, gl[5])
        c.px(jx + 1, jy, tl[5])
    # Right jet arc (x=31..37, y=14..27)
    for jx, jy in ((32, 14), (34, 15), (35, 17), (36, 20), (36, 23), (36, 26)):
        c.px(jx, jy, gl[5])
        c.px(jx - 1, jy, tl[5])
    # Upper bowl overflow waterfalls
    for wx in (18, 23, 29):
        c.vline(wx, 20, 27, gl[6])

    c.shadow_under(5, 42, 44, 45, sn[1])
    c.outline_silhouette(R["ink"][0])

    # Post-outline sparkling water spray & sunlit bronze glints
    for sx, sy in ((14, 14), (11, 27), (18, 27), (23, 28), (29, 27), (36, 27), (33, 14), (22, 7)):
        c.px_if_opaque(sx, sy, wh[6])
    c.px_if_opaque(19, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-prt-brz (2x2 = 32x32, formClass B)
# Riveted dark-iron harbor beacon brazier roaring with bright amber flames on three braced legs.
# ---------------------------------------------------------------------------
def make_prt_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    # Three splayed forged-iron tripod legs + lower stretcher ring (y=19..28)
    c.line(10, 19, 6, 28, kr[3])
    c.line(11, 19, 7, 28, st[3])
    c.line(21, 19, 25, 28, kr[2])
    c.line(20, 19, 24, 28, kr[1])
    c.rect(15, 20, 16, 27, kr[2])  # Center-rear third leg
    c.hline(9, 22, 24, kr[3])

    # Riveted dark-iron slatted fire-basket bowl (cx=15.5, y=13..20)
    c.poly([(6, 14), (25, 14), (22, 20), (9, 20)], kr[2])
    c.hline(5, 26, 14, st[4])
    c.hline(8, 23, 19, kr[3])
    # Glowing coal slots between vertical iron cage ribs
    for gx in (10, 13, 16, 19, 21):
        c.vline(gx, 15, 18, og[4] if gx in (13, 16, 19) else rd[3])
    for rx_rib in (8, 12, 15, 18, 22):
        c.vline(rx_rib, 14, 19, kr[3] if rx_rib < 16 else kr[1])
        c.px(rx_rib, 14, st[5])  # Rim rivets

    # Bed of live crimson-amber coals + Roaring Multi-Tongued Beacon Flames (y=3..14)
    c.ellipse(15.5, 13.5, 8.5, 2.0, rd[3])
    # Outer crimson-orange flame tongues
    c.poly([(8, 13), (11, 6), (14, 13)], rd[3])
    c.poly([(11, 13), (15, 3), (20, 13)], og[3])
    c.poly([(17, 13), (21, 6), (23, 13)], rd[3])
    # Mid bright orange flame body
    c.poly([(10, 13), (12, 8), (15, 5), (18, 8), (21, 13)], og[4])

    c.shadow_under(6, 25, 29, 29, R["stone"][1])
    c.outline_silhouette(kr[0])

    # Post-outline blazing golden-white fire heart & rising ember sparks (drawn AFTER outline!)
    c.poly([(12, 13), (15, 7), (18, 13)], yl[5])
    c.rect(14, 10, 16, 13, wh[6])
    c.px_if_opaque(15, 8, wh[6])
    c.px_if_opaque(11, 9, yl[5])
    c.px_if_opaque(19, 9, og[5])
    # Floating hot sparks
    c.px(12, 3, og[5])
    c.px(19, 4, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-prt-wag (4x2 = 64x32, formClass B)
# Spoked wooden harbor cargo dray wagon loaded with rum casks and strapped pirate loot chests.
# ---------------------------------------------------------------------------
def make_prt_wag() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    rw = R["straw"]
    yl = R["yellow"]
    rd = R["red"]

    # Partial rear axle wheels peeking behind dray bed (3/4 depth)
    c.ellipse_ring(19, 19, 4.5, 4.0, wd[2], 32)
    c.ellipse_ring(44, 19, 4.0, 3.6, wd[2], 32)

    # Cargo on wagon bed (drawn before front stake rail & foreground wheels):
    # 1) Twin iron-hooped oak rum hogshead casks on left-center (x=8..31, y=5..16)
    for bx in (13, 25):
        c.ellipse(bx, 11, 5.5, 4.8, fw[3])
        c.ellipse(bx - 0.5, 10, 4.2, 3.5, fw[4])
        c.vline(bx - 3, 7, 15, st[2])
        c.vline(bx + 3, 7, 15, st[2])
        c.px(bx - 3, 8, st[4])
        c.px(bx, 10, rd[3])  # Red rum brand bung

    # 2) Strapped iron-bound mahogany pirate loot chest + burlap spice sack on right (x=32..48, y=7..16)
    c.poly([(32, 10), (42, 10), (44, 7), (34, 7)], fw[4])
    c.rect(32, 11, 42, 16, wd[3])
    c.vline(34, 10, 16, st[3])
    c.vline(40, 10, 16, st[3])
    c.rect(36, 12, 38, 13, yl[4])  # Brass lockplate
    # Plump burlap sack beside chest
    c.ellipse(46, 13, 3.2, 3.2, R["cream"][3])
    c.px(45, 12, R["cream"][5])

    # Hemp cargo lashing ropes tied diagonally over barrels & chest
    c.line(11, 6, 17, 16, rw[4])
    c.line(23, 6, 28, 16, rw[4])
    c.line(35, 7, 39, 16, rw[4])

    # 3/4 Heavy Timber Dray Flatbed + Side Stake Rails (x=5..50, y=14..20)
    c.poly([(5, 16), (49, 16), (51, 14), (7, 14)], cd[4])
    c.rect(5, 17, 50, 20, wd[3])
    c.hline(5, 50, 17, cd[5])
    c.hline(5, 50, 20, dw[2])
    # Side stake rail posts & rail bar
    for sx in range(7, 49, 7):
        c.vline(sx, 12, 19, cd[4])
    c.hline(6, 48, 13, cd[5])

    # Projecting twin wooden draft shafts & iron hitch ring resting toward right (x=50..60, y=17..24)
    c.line(50, 16, 59, 20, wd[3])
    c.line(49, 19, 60, 23, cd[4])
    c.line(49, 20, 60, 24, wd[2])
    c.px(60, 23, st[4])

    # Two Foreground Spoked Iron-Tired Wooden Dray Wheels (rear cx=16 r=5.5, front cx=41 r=5.0)
    for wx, wy, wr in ((16, 23, 5.5), (41, 23, 5.0)):
        c.ellipse(wx, wy, wr, wr, st[2])
        c.ellipse(wx, wy, wr - 1.2, wr - 1.2, wd[4])
        c.ellipse(wx, wy, wr - 2.5, wr - 2.5, dw[1])
        r_i = int(wr - 1)
        c.hline(wx - r_i, wx + r_i, wy, cd[4])
        c.vline(wx, wy - r_i, wy + r_i, cd[4])
        c.line(wx - r_i + 1, wy - r_i + 1, wx + r_i - 1, wy + r_i - 1, cd[3])
        c.line(wx - r_i + 1, wy + r_i - 1, wx + r_i - 1, wy - r_i + 1, cd[3])
        c.rect(wx - 1, wy - 1, wx + 1, wy + 1, yl[4])

    c.shadow_under(8, 52, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(16, 22, yl[5])
    c.px_if_opaque(41, 22, yl[5])
    c.px_if_opaque(37, 12, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-prt-fne (3x2 = 48x32, formClass B)
# Three tarred harbor timber posts linked by heavy sagging black iron anchor chain.
# ---------------------------------------------------------------------------
def make_prt_fne() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["steel"]
    rw = R["straw"]
    ms = R["moss"]

    # Three heavy tar-weathered harbor bollard posts (left x=5..10, center x=21..26, right x=37..42, y=6..28)
    for px0 in (5, 21, 37):
        # Bolted iron wharf base flange
        c.ellipse(px0 + 2.5, 27.5, 4.2, 1.6, kr[2])
        c.hline(px0 - 1, px0 + 6, 27, st[3])
        # Timber post body: sun-bleached top, weathered wood mid, black-tarred & mossy bottom
        for y in range(8, 27):
            for x in range(px0, px0 + 6):
                if y >= 21:
                    # Tar-coated lower base with tiny sea-moss speck
                    col = dw[1] if x > px0 + 1 else dw[2]
                    if y == 24 and x == px0 + 2:
                        col = ms[3]
                else:
                    if x <= px0 + 1:
                        col = cd[4]
                    elif x <= px0 + 3:
                        col = wd[4]
                    else:
                        col = wd[2]
                c.px(x, y, col)
        # Iron hoop collar & chamfered 3/4 post cap
        c.hline(px0, px0 + 5, 11, kr[3])
        c.px(px0 + 1, 11, st[4])
        c.ellipse(px0 + 2.5, 7.5, 3.0, 1.5, cd[5])
        # Rope wrap accent on middle post
        if px0 == 21:
            c.hline(px0, px0 + 5, 17, rw[4])
            c.hline(px0, px0 + 5, 18, rw[3])

    # Two heavy sagging catenary spans of forged dark-iron anchor chain (x=11..20 and x=27..36)
    for x_start, x_end in ((10, 21), (26, 37)):
        c.px(x_start, 13, st[4])  # Iron eye-ring mount
        c.px(x_end, 13, st[3])
        span = x_end - x_start
        for i, x in enumerate(range(x_start + 1, x_end)):
            u = (x - 0.5 * (x_start + x_end)) / (0.5 * span)
            yc = 13 + int(round(6.0 * (1.0 - u * u)))
            # Alternating thick oval chain links
            if i % 2 == 0:
                c.rect(x, yc - 1, x, yc + 1, kr[2])
                c.px(x, yc - 1, st[4])
            else:
                c.px(x, yc, st[3])
                c.px(x, yc + 1, kr[1])

    c.shadow_under(4, 12, 29, 29, R["stone"][1])
    c.shadow_under(20, 28, 29, 29, R["stone"][1])
    c.shadow_under(36, 44, 29, 29, R["stone"][1])
    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-prt-brg (4x2 = 64x32, formClass B)
# Arched timber harbor canal footbridge with rope-lashed side posts and weathered deck planks.
# ---------------------------------------------------------------------------
def make_prt_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    rw = R["straw"]
    sn = R["stone"]

    def arch_rise(x: int) -> int:
        u = (x - 31.5) / 27.5
        u = max(-1.0, min(1.0, u))
        return int(round(5.0 * (1.0 - u * u)))

    # Coral-limestone canal abutment piers at left (x=2..8) and right (x=55..61)
    for ax0 in (2, 55):
        c.rect(ax0, 17, ax0 + 6, 27, sn[3])
        c.hline(ax0, ax0 + 6, 17, sn[5])
        c.hline(ax0, ax0 + 6, 22, sn[2])

    # Rear rope handrail & rear lashed posts (3/4 background plane: y = 4..14)
    rear_posts = (7, 19, 31, 44, 56)
    for i in range(len(rear_posts) - 1):
        xa, xb = rear_posts[i], rear_posts[i + 1]
        for x in range(xa, xb + 1):
            u = (x - 0.5 * (xa + xb)) / (0.5 * (xb - xa))
            yr = 9 - arch_rise(x) + int(round(1.3 * (1.0 - u * u)))
            c.px(x, yr, rw[3])
    for px0 in rear_posts:
        top_y = 7 - arch_rise(px0)
        bot_y = 14 - arch_rise(px0)
        c.rect(px0, top_y, px0 + 1, bot_y, wd[3])
        c.px(px0, top_y, cd[4])
        c.hline(px0, px0 + 1, top_y + 2, rw[4])

    # 3/4 Arched Transverse Timber Deck Planks + Arched Side Stringer Beam & Under-Arch Shadow
    for x in range(5, 59):
        rise = arch_rise(x)
        y_back = 13 - rise
        y_front = 21 - rise
        # Transverse plank seams every 4px
        is_seam = (x - 5) % 4 == 0
        for y in range(y_back, y_front + 1):
            if is_seam:
                col = dw[2]
            elif y == y_back:
                col = cd[5]
            elif y < y_front - 1:
                col = fw[4] if ((x // 4) % 2 == 0) else cd[4]
            else:
                col = fw[3]
            c.px(x, y, col)
        # Heavy arched timber side stringer beam & dark canal arch soffit below deck
        c.px(x, y_front + 1, wd[4])
        c.px(x, y_front + 2, wd[2])
        if 9 <= x <= 54:
            c.px(x, y_front + 3, dw[1])

    # Front Rope-Lashed Handrail Posts & Sagging Manila Rope Handrails (foreground plane)
    front_posts = (6, 18, 31, 44, 56)
    for i in range(len(front_posts) - 1):
        xa, xb = front_posts[i], front_posts[i + 1]
        for x in range(xa, xb + 1):
            u = (x - 0.5 * (xa + xb)) / (0.5 * (xb - xa))
            yf = 16 - arch_rise(x) + int(round(1.5 * (1.0 - u * u)))
            c.px(x, yf, rw[4])
            c.px(x, yf + 1, rw[2])
    for px0 in front_posts:
        top_y = 14 - arch_rise(px0)
        bot_y = 23 - arch_rise(px0)
        c.rect(px0, top_y, px0 + 2, bot_y, wd[3])
        c.vline(px0, top_y, bot_y, cd[5])
        c.hline(px0, px0 + 2, top_y, cd[6])
        # Rope lashing cuff near post top
        c.hline(px0, px0 + 2, top_y + 2, rw[5])
        c.hline(px0, px0 + 2, top_y + 3, rw[3])

    c.shadow_under(2, 9, 28, 28, sn[1])
    c.shadow_under(55, 61, 28, 28, sn[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-prt-tnt (3x3 = 48x48, formClass B)
# Weathered turquoise-and-cream striped canvas seaside market umbrella shade over a wooden stool.
# ---------------------------------------------------------------------------
def make_prt_tnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    tl = R["teal"]
    cr = R["cream"]
    kn = R["kinari"]
    gl = R["glass"]

    # Cast circular shade pool on harbor sand/planks under parasol (y=38..44)
    c.ellipse(23.5, 41.5, 14.5, 3.2, R["stone"][1])

    # Weighted driftwood & coralstone umbrella base collar (x=20..27, y=39..43)
    c.ellipse(23.5, 41.5, 4.2, 1.8, cr[3])
    c.hline(21, 26, 40, cr[4])

    # Central pine umbrella pole rising into canopy (x=23..24, y=18..41)
    c.rect(23, 18, 24, 41, wd[3])
    c.vline(23, 18, 41, cd[4])
    # Underside wooden rib struts radiating from pole runner (y=19..23)
    c.line(23, 23, 16, 18, dw[2])
    c.line(24, 23, 31, 18, dw[2])

    # Chunky 3-legged wooden sailor stool in shade on left (x=12..20, y=33..42)
    c.line(14, 35, 12, 42, wd[3])
    c.line(16, 35, 16, 42, dw[2])
    c.line(18, 35, 20, 42, wd[2])
    c.ellipse(16, 34, 4.2, 1.8, fw[4])
    c.hline(13, 19, 33, cd[5])

    # Sea-green glass rum bottle & wooden mug resting beside pole on right (x=27..32, y=36..42)
    c.rect(28, 38, 30, 42, gl[3])
    c.px(28, 39, gl[5])
    c.px(29, 37, gl[4])
    c.px(29, 36, cd[5])
    c.rect(31, 40, 32, 42, cd[4])

    # 3/4 Domed 8-Gore Turquoise-and-Cream Striped Canvas Parasol Canopy (cx=23.5, y=4..19)
    cx, cy_apex = 23.5, 5.0
    for y in range(4, 19):
        t = (y - 4) / 14.0  # 0 at apex -> 1 at eave rim
        rx = 2.5 + 17.5 * math.sin(t * math.pi * 0.52)
        xl = int(round(cx - rx))
        xr = int(round(cx + rx))
        for x in range(xl, xr + 1):
            norm_x = (x - cx) / max(rx, 1.0)  # -1..1
            # Map onto 6 visible front/top umbrella gores
            gore = int(math.floor((norm_x + 1.0) * 3.0))
            gore = max(0, min(5, gore))
            ramp = tl if (gore % 2 == 0) else cr
            # Sunlit top-left dome shading
            if t < 0.25:
                shade = 5
            elif t < 0.65:
                shade = 4 if norm_x < 0.25 else 3
            else:
                shade = 3 if norm_x < 0.1 else 2
            col = ramp[min(len(ramp) - 1, shade)]
            # Subtle stitched rib seam lines
            if abs(((norm_x + 1.0) * 3.0) - round((norm_x + 1.0) * 3.0)) < 0.07 and 0.15 < abs(norm_x) < 0.92:
                col = tl[1] if (gore % 2 == 0) else kn[2]
            c.px(x, y, col)

    # Scalloped canvas valance flaps & wooden rib tips along front eave (x=4..43, y=19..21)
    for x in range(4, 44):
        gore = max(0, min(5, int(math.floor(((x - cx) / 20.0 + 1.0) * 3.0))))
        ramp = tl if (gore % 2 == 0) else cr
        mod = (x - 4) % 7
        drop = 2 if (1 <= mod <= 5) else 1
        for dy in range(drop):
            c.px(x, 19 + dy, ramp[2 if dy == 0 else 1])
        if mod == 0:
            c.px(x, 20, cd[5])  # Wooden umbrella rib tip

    # Turned wooden spire finial atop umbrella crown (y=2..4)
    c.rect(23, 2, 24, 4, cd[5])
    c.px(23, 2, cr[6])

    # Outline only physical objects (canopy, pole, stool, bottle), keeping soft ground shade un-outlined
    c.outline_silhouette(dw[0], 2, 1, 45, 37)
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-prt-lmp (1x2 = 16x32, formClass A, hang=true)
# Wrought-iron coastal wall bracket suspending a warmly glowing hexagonal glass port lantern.
# ---------------------------------------------------------------------------
def make_prt_lmp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    kr = R["kuro"]
    st = R["steel"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    # hang=true wall-mounted port lantern: ZERO ground shadow!
    # Wrought-iron wall mounting plate bolted on left/back (x=2..4, y=3..16)
    c.rect(2, 3, 3, 16, kr[2])
    c.vline(2, 4, 15, st[3])
    c.px(3, 4, st[5])   # Upper bolt head
    c.px(3, 15, st[5])  # Lower bolt head

    # Projecting horizontal wrought-iron arm + curved S-scroll brace (x=4..12, y=5..12)
    c.hline(4, 12, 5, st[4])
    c.hline(4, 12, 6, kr[2])
    c.px(12, 4, st[4])  # Hook curl tip
    c.line(4, 13, 9, 7, kr[3])
    c.px(6, 11, st[3])
    # Short iron suspension ring at x=9..10, y=7..9
    c.vline(9, 7, 9, st[3])

    # Suspended Hexagonal Port Alley Lantern (x=5..13, y=10..26)
    # Tiered iron pagoda cap
    c.rect(8, 10, 10, 11, kr[3])
    c.poly([(5, 13), (13, 13), (11, 11), (7, 11)], kr[2])
    c.hline(5, 13, 13, st[4])

    # Tapered hexagonal amber-glowing glass body (y=14..23)
    c.poly([(6, 14), (12, 14), (11, 23), (7, 23)], rt[4])
    c.rect(8, 15, 10, 22, og[4])
    # Wrought-iron vertical corner mullions
    c.vline(6, 14, 22, kr[2])
    c.vline(12, 14, 22, kr[1])

    # Lower iron base cup & drop finial (y=24..27)
    c.hline(7, 11, 24, st[3])
    c.rect(8, 25, 10, 26, kr[2])
    c.px(9, 27, st[4])

    c.outline_silhouette(kr[0])

    # Post-outline warm glowing candle flame core (drawn AFTER outline_silhouette!)
    c.vline(9, 16, 20, yl[5])
    c.vline(9, 17, 19, wh[6])
    c.px_if_opaque(8, 18, yl[5])
    c.px_if_opaque(10, 18, rt[6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-prt-cob (3x2 = 48x32, formClass B, decal=true)
# Flat weathered stone harbor paving patch inlaid with a faded anchor motif and sand drifts.
# ---------------------------------------------------------------------------
def make_prt_cob() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sn = R["stone"]
    fg = R["flagstone"]
    pv = R["pavement"]
    tl_r = R["tile"]
    rt = R["rooftile"]
    cr = R["cream"]
    rw = R["straw"]

    # decal=true flat ground paving patch: ZERO vertical wall extrusion, ZERO drop shadow, low-contrast ground tones!
    # Organic weathered flagstone patch footprint (cx=23.5, cy=15.5)
    for y in range(3, 29):
        for x in range(3, 45):
            dx = (x - 23.5) / 19.5
            dy = (y - 15.5) / 11.8
            wobble = 0.08 * math.sin(x * 0.45 + y * 0.3) + 0.06 * math.cos(x * 0.25 - y * 0.5)
            dist = dx * dx + dy * dy + wobble
            if dist <= 1.0:
                # 8px-high / staggered harbor flagstone courses (Beodeul human scale)
                row_idx = (y - 3) // 5
                x_shift = (row_idx % 2) * 5
                is_h_joint = (y - 3) % 5 == 0
                is_v_joint = (x + x_shift) % 9 == 0
                if dist >= 0.88 or is_h_joint or is_v_joint:
                    col = pv[2]
                else:
                    stone_hash = (row_idx * 7 + (x + x_shift) // 9) % 4
                    if stone_hash == 0:
                        col = sn[4]
                    elif stone_hash == 1:
                        col = fg[3]
                    elif stone_hash == 2:
                        col = pv[3]
                    else:
                        col = sn[3]
                c.px(x, y, col)

    # Recessed circular stone inlay ring at center (cx=23.5, cy=15.5, r=8.5)
    c.ellipse_ring(23.5, 15.5, 8.5, 6.8, pv[2], 48)
    c.ellipse(23.5, 15.5, 7.6, 6.0, fg[2])

    # Faded Slate-Blue & Patinated-Bronze Stone Mosaic Anchor Motif flush in center (x=18..29, y=10..21)
    # Anchor top ring
    c.ellipse_ring(23.5, 11.0, 1.5, 1.2, rt[4], 16)
    # Anchor vertical shank & horizontal wooden-style mosaic stock bar
    c.rect(23, 12, 24, 20, tl_r[4])
    c.hline(20, 27, 13, rt[4])
    # Curved anchor crown arms & flukes
    c.hline(20, 27, 20, tl_r[4])
    c.line(18, 17, 20, 20, tl_r[4])
    c.line(29, 17, 27, 20, tl_r[3])
    c.px(18, 18, tl_r[5])
    c.px(29, 18, tl_r[4])

    # Soft coastal coral-sand & golden beach-sand drifts collected in weathered stone crevices
    sand_clusters = [
        (33, 21, 5.0, 2.4),
        (38, 18, 3.2, 1.8),
        (11, 9, 3.8, 1.8),
        (13, 22, 3.0, 1.5),
    ]
    for sx, sy, srx, sry in sand_clusters:
        c.ellipse(sx, sy, srx, sry, rw[4])
        c.ellipse(sx - 0.5, sy - 0.3, srx * 0.6, sry * 0.6, cr[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-prt-wel", 3, 3, "formClass B", make_prt_wel),
    ("pi-w01-prt-sgn", 2, 3, "formClass B", make_prt_sgn),
    ("pi-w01-prt-fnt", 3, 3, "formClass B", make_prt_fnt),
    ("pi-w01-prt-brz", 2, 2, "formClass B", make_prt_brz),
    ("pi-w01-prt-wag", 4, 2, "formClass B", make_prt_wag),
    ("pi-w01-prt-fne", 3, 2, "formClass B", make_prt_fne),
    ("pi-w01-prt-brg", 4, 2, "formClass B", make_prt_brg),
    ("pi-w01-prt-tnt", 3, 3, "formClass B", make_prt_tnt),
    ("pi-w01-prt-lmp", 1, 2, "formClass A (hang)", make_prt_lmp),
    ("pi-w01-prt-cob", 3, 2, "formClass B (decal)", make_prt_cob),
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
    cell_w, cell_h = 336, 424
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (19, 25, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b10 Harbor Well, Fountain, Wagon & Bridge (4x QA | pirate-isles.json)",
        fill=(238, 232, 218, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 37, 50, 255),
            outline=(68, 82, 102, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 65, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 88, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 88, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 118, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 48, 62, 255), outline=(112, 128, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 180, 196, 255))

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
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi01_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
