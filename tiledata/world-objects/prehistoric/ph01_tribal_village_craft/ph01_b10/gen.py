#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b10.

Slug: ph01_tribal_village_craft / Batch: ph01_b10
Title: 부족 교역 장터·조개화폐·호박 장신구·가죽 천막 소품 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "ph01_b10"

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
    """Crisp pixel-art canvas strictly locked to prehistoric.json RGBA tuples."""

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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w01-trd-stl (4x3 = 64x48, Class A)
# Lean-to tanned-hide market canopy shading a log counter of flint blades and pottery.
# ---------------------------------------------------------------------------
def make_trd_stl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    flw = R["floorwood"]
    strw = R["straw"]
    red = R["red"]
    aka = R["aka"]
    rof = R["rooftile"]
    kur = R["kuro"]
    stn = R["stone"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(32.5, 43.5, 28.5, 3.8, asp[0])

    # Back Vertical Cedar Canopy Poles (x=8..10, x=53..55, y=3..38)
    for bx in (8, 53):
        c.rect(bx, 3, bx + 2, 38, dw[0])
        c.vline(bx + 1, 4, 37, wod[3])

    # Shaded Rear Storage Backdrop under canopy (y=19..28)
    c.rect(10, 19, 53, 27, dw[1])

    # --- Sturdy 3/4 Lashed-Log Trade Counter (x=7..56, y=25..43) ---
    c.chamfer_rect(7, 25, 56, 43, 2, dw[0])
    # 7px deep 3/4 Split-Timber Counter Top Plane (y=26..32)
    c.rect(8, 26, 55, 32, ced[3])
    c.hline(8, 55, 26, ced[4])
    c.hline(8, 55, 29, wod[4])  # plank joint seam
    c.hline(8, 55, 32, ced[5])  # crisp sunlit front counter lip
    c.hline(8, 55, 33, dw[1])   # overhang shadow

    # Vertical Log-Skirt Front Elevation of Counter (y=34..42)
    for lx in range(8, 54, 4):
        c.rect(lx, 34, lx + 2, 42, wod[4] if (lx // 4) % 2 == 0 else ced[2])
        c.vline(lx + 1, 34, 42, ced[3] if (lx // 4) % 2 == 0 else wod[3])
        c.vline(lx + 3, 34, 42, dw[0])
    # Braided vine binder across front counter skirt
    c.hline(8, 55, 38, dw[1])
    for vx in range(8, 56):
        c.px(vx, 39, strw[4] if vx % 2 == 0 else strw[2])

    # --- Trade Wares Displayed on Counter Top (y=23..31) ---
    # 1) Pale buckskin cloth laid with 4 glossy obsidian & flint blades (x=11..25, y=26..31)
    c.rect(11, 27, 25, 31, crm[4])
    for fx, bcol, hcol in ((13, kur[0], stn[5]), (16, kur[1], R["tile"][5]), (19, stn[2], crm[6]), (22, kur[0], R["white"][5])):
        c.vline(fx, 27, 30, bcol)
        c.px(fx, 28, hcol)
        c.px(fx, 30, wod[3])  # tiny wrapped handle
    # 2) Pair of painted comb-pattern terracotta trade pots in center (x=28..39)
    for px_p, py_p, pcol in ((30.5, 28.5, aka[4]), (36.5, 29.0, rof[4])):
        c.ellipse(px_p, py_p, 3.0, 2.6, dw[0])
        c.ellipse(px_p, py_p, 2.2, 1.9, pcol)
        c.hline(int(px_p - 1), int(px_p + 1), int(py_p - 2), rof[5])
        c.px(int(px_p), int(py_p), red[2])
    # 3) Coiled reed basket of amber & shells on right (x=42..51)
    c.ellipse(46.5, 29.0, 4.2, 2.2, dw[0])
    c.ellipse(46.5, 28.8, 3.3, 1.5, strw[3])
    c.px(45, 28, R["orange"][5])
    c.px(47, 28, crm[6])
    c.px(48, 29, R["orange"][4])

    # Front Corner Cedar Canopy Support Posts (x=5..7, x=56..58, y=15..44)
    for fx in (5, 56):
        c.rect(fx, 15, fx + 2, 44, dw[0])
        c.vline(fx + 1, 16, 43, ced[4])

    # Hanging Bone & Shell Trade Charms under Canopy Front Eave (y=19..23)
    for hx in (14, 24, 39, 49):
        c.vline(hx, 19, 22, strw[3])
        c.px(hx, 22, crm[6] if hx % 2 == 0 else R["orange"][5])

    # --- Pitched 3/4 Tanned-Hide Lean-To Market Canopy Roof (x=3..60, y=3..19) ---
    # Parallel rectangular 3/4 orthographic canopy (NO 1-point trapezoid! Clean vertical sides!)
    c.chamfer_rect(3, 3, 60, 19, 2, dw[0])
    # 12px deep 3/4 Stitched Patchwork Tanned-Hide Roof Plane (y=4..15)
    c.rect(4, 4, 59, 15, cha[5])
    # Patchwork hide panels & rawhide cross-stitching seams
    c.rect(5, 4, 22, 10, cha[6])
    c.rect(24, 4, 41, 9, flw[4])
    c.rect(43, 5, 58, 14, cha[4])
    c.hline(5, 58, 4, cha[7])  # sunlit rear ridge pole under hide
    for sx_seam in (23, 42):
        c.vline(sx_seam, 4, 15, dw[1])
        for sy_st in range(5, 15, 2):
            c.hline(sx_seam - 1, sx_seam + 1, sy_st, strw[5])
    c.hline(5, 41, 10, dw[1])
    for sx_st in range(7, 40, 3):
        c.vline(sx_st, 9, 11, strw[4])

    # Crisp 1px Sunlit Front Eave Pole Lip (y=15) + Scalloped Painted Hide Valance Fringe (y=16..19)
    c.hline(4, 59, 15, cha[7])
    c.rect(4, 16, 59, 18, cha[3])
    # Red-ochre clan chevron triangles painted along front valance + scalloped fringe teeth at y=19
    for vx in range(6, 58, 4):
        c.px(vx + 1, 16, red[3])
        c.hline(vx, vx + 2, 17, red[4])
        c.hline(vx, vx + 1, 19, dw[0])
        c.px(vx + 1, 18, cha[5])

    # Protruding Lashings & Pole Tips at Canopy Corners
    for px_c in (5, 56):
        c.rect(px_c, 14, px_c + 2, 16, strw[4])
        c.px(px_c + 1, 15, strw[5])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-trd-amb (2x2 = 32x32, Class B)
# Bark tray laid with glowing amber beads, pierced bear claws, and polished shell disks.
# ---------------------------------------------------------------------------
def make_trd_amb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    kin = R["kinari"]
    pnk = R["pink"]
    whi = R["white"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 26.5, 13.8, 4.0, asp[0])

    # Rectangular 3/4 Cedar-Bark Display Tray (x=3..28, y=7..26)
    c.chamfer_rect(3, 7, 28, 26, 3, dw[0])
    # Bark rim framing crimson-dyed soft buckskin display cloth (14px 3/4 top surface y=8..21)
    c.chamfer_rect(4, 8, 27, 21, 2, ced[3])
    c.hline(6, 25, 8, ced[5])
    c.chamfer_rect(6, 10, 25, 19, 1, mpl[1])
    c.chamfer_rect(7, 11, 24, 18, 1, mpl[2])
    # Crisp 1px front bark lip (y=21) + 4px rough bark front elevation (y=22..25)
    c.hline(5, 26, 21, ced[4])
    c.hline(4, 27, 22, wod[3])
    c.hline(4, 27, 23, wod[2])
    c.hline(5, 26, 24, dw[2])
    for kx in (6, 24):
        c.vline(kx, 21, 24, strw[4])  # corner vine stitch on bark tray

    # --- Outer Necklace: Glowing Golden Amber Beads & Pierced Bear Claws ---
    # Fiber cord arc
    c.ellipse_ring(15.5, 13.2, 7.5, 4.2, strw[3], steps=40)
    amber_beads = [(8, 13), (10, 16), (13, 17), (18, 17), (21, 16), (23, 13)]
    for ax, ay in amber_beads:
        c.rect(ax, ay, ax + 1, ay + 1, org[4])
    # Curved Ivory Bear Claws flanking centerpiece at bottom of necklace!
    for cx_claw, dx_c in ((11, -1), (15, 0), (20, 1)):
        c.vline(cx_claw, 17, 19, crm[5])
        c.px(cx_claw + dx_c, 20, crm[6])
    # Large central King-Amber Pendant Gem at (15..16, 16..18)
    c.rect(15, 16, 16, 18, org[4])

    # --- Inner Necklace / Row: Polished White & Pink Shell Currency Disks ---
    shell_pts = [(11, 12), (13, 13), (15, 13), (17, 13), (19, 12)]
    for idx_s, (sx, sy) in enumerate(shell_pts):
        col_s = kin[5] if idx_s % 2 == 0 else pnk[4]
        c.rect(sx, sy, sx + 1, sy + 1, col_s)

    # Glowing amber & pearl highlights drawn AFTER outlines
    for ax, ay in amber_beads:
        c.px(ax, ay, yel[5])
    c.px(15, 16, whi[6])
    c.px(16, 17, org[5])
    c.px(11, 12, whi[6])
    c.px(15, 13, whi[6])
    c.px(19, 12, whi[6])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-trd-slt (2x2 = 32x32, Class B)
# Heavy rawhide pannier overflowing with pale crystalline rock-salt chunks.
# ---------------------------------------------------------------------------
def make_trd_slt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    strw = R["straw"]
    cwh = R["coolwhite"]
    whi = R["white"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Ground shadow
    c.shadow_ellipse(16.0, 26.5, 12.8, 4.2, asp[0])

    # Heavy Stitched Rawhide Trade Pannier Basket (x=5..25, y=11..27)
    c.chamfer_rect(5, 11, 25, 27, 3, dw[0])
    # Tanned rawhide front & side panels (y=14..26)
    c.chamfer_rect(6, 13, 24, 26, 2, cha[3])
    c.rect(7, 14, 18, 25, cha[4])
    c.vline(7, 15, 24, cha[5])  # sunlit left rawhide corner
    # Vertical stitched rawhide seams & willow rib bands
    for sx in (11, 19):
        c.vline(sx, 14, 25, dw[1])
        for sy in range(15, 25, 2):
            c.hline(sx - 1, sx + 1, sy, strw[4])
    c.hline(6, 24, 20, flw[2])
    c.hline(6, 24, 21, strw[3])
    # Wooden toggle carry handles on sides
    c.rect(3, 16, 5, 19, dw[0])
    c.vline(4, 17, 18, strw[4])
    c.rect(25, 16, 27, 19, dw[0])
    c.vline(26, 17, 18, wod[4])

    # Thick Rolled Rawhide 3/4 Collar Rim (y=11..15)
    c.ellipse(15.0, 12.5, 10.2, 3.8, dw[0])
    c.ellipse(15.0, 12.5, 9.2, 2.9, cha[5])
    c.hline(8, 22, 15, cha[6])  # front rolled leather lip

    # --- Overflowing Mound of Angular Pale & Pink Crystalline Rock-Salt Chunks (y=5..14) ---
    salt_blocks = [
        # (x0, y0, x1, y1, shadow_col, mid_col, lit_col)
        (8, 9, 13, 13, cwh[1], cwh[3], cwh[5]),
        (17, 8, 22, 13, cwh[1], pnk[4], pnk[5]),
        (12, 5, 18, 12, cwh[2], cwh[4], whi[5]),
        (10, 10, 15, 14, cwh[2], pnk[4], whi[5]),
        (15, 10, 20, 14, cwh[1], cwh[4], cwh[5]),
    ]
    for x0, y0, x1, y1, scol, mcol, lcol in salt_blocks:
        c.chamfer_rect(x0, y0, x1, y1, 1, scol)
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, mcol)
        c.hline(x0 + 1, x1 - 1, y0 + 1, lcol)
        c.vline(x0 + 1, y0 + 1, y1 - 1, lcol)

    # Spilled Crystalline Rock-Salt Chunks on Ground at Front-Right (x=23..29, y=24..28)
    c.rect(23, 24, 27, 28, cwh[1])
    c.rect(24, 25, 26, 27, cwh[4])
    c.rect(27, 26, 29, 28, cwh[1])
    c.px(28, 27, pnk[4])

    # Crisp pure-white crystalline halite glints drawn LAST
    c.hline(13, 16, 6, whi[6])
    c.px(9, 10, whi[6])
    c.px(19, 9, whi[6])
    c.px(12, 11, whi[6])
    c.px(24, 25, whi[6])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-trd-pel (3x2 = 48x32, Class B)
# Low log table stacked high with folded wolf, bear, and spotted feline pelts.
# ---------------------------------------------------------------------------
def make_trd_pel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    cwh = R["coolwhite"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground shadow
    c.shadow_ellipse(24.0, 27.5, 21.0, 3.5, asp[0])

    # Low Notched Cedar Log Trestle Table (x=3..44, y=18..29)
    # Four stout stump legs (back & front offset)
    for lx in (6, 38):
        c.rect(lx, 21, lx + 4, 29, dw[0])
        c.vline(lx + 1, 22, 28, ced[4])
        c.vline(lx + 2, 22, 28, wod[4])
        c.vline(lx + 3, 22, 28, wod[2])
    # Log table top deck (x=3..44, y=18..23)
    c.chamfer_rect(3, 18, 44, 23, 1, dw[0])
    c.rect(4, 19, 43, 21, ced[3])
    c.hline(4, 43, 21, ced[5])  # sunlit front plank edge
    c.hline(4, 43, 22, wod[3])

    # --- Stack 1 (Left, x=5..17, y=8..20): Shaggy Dark Cave-Bear Fur Pelt Stack ---
    c.chamfer_rect(5, 8, 17, 20, 2, dw[0])
    # 3 folded bear-hide layers visible on front & shaggy 3/4 top
    c.chamfer_rect(6, 9, 16, 14, 1, wod[3])   # 6px 3/4 top fur surface
    for fx in range(7, 16, 2):
        c.px(fx, 10, wod[4])
        c.px(fx + 1, 12, dw[2])
    c.hline(6, 16, 15, cha[5])                # inner tanned suede fold line
    c.rect(6, 16, 16, 17, wod[2])
    c.hline(6, 16, 18, cha[4])
    c.rect(6, 19, 16, 19, dw[2])
    # Red trade binding strap around bear pelts
    c.vline(11, 9, 19, red[3])
    c.px(11, 10, red[4])

    # --- Stack 2 (Center, x=17..30, y=6..20): Frosty Silver-Grey Dire-Wolf Fur Stack ---
    c.chamfer_rect(17, 6, 30, 20, 2, R["kuro"][0])
    # 7px 3/4 fluffy silver wolf-fur top plane (y=7..13)
    c.chamfer_rect(18, 7, 29, 13, 1, stn[4])
    for wx in range(19, 29, 2):
        c.px(wx, 8, cwh[5])
        c.px(wx, 11, stn[5])
        c.px(wx + 1, 10, stn[2])
    # Folded front layers + dangling fluffy wolf tail over front table edge (x=22..25, y=19..25)!
    c.hline(18, 29, 14, cwh[4])
    c.rect(18, 15, 29, 16, stn[3])
    c.hline(18, 29, 17, cwh[3])
    c.rect(18, 18, 29, 19, stn[2])
    c.polygon([(22, 18), (25, 18), (26, 24), (24, 26), (22, 23)], R["kuro"][0])
    c.vline(23, 19, 24, stn[4])
    c.px(24, 25, cwh[5])  # white wolf-tail tip!

    # --- Stack 3 (Right, x=30..42, y=9..20): Spotted Golden Sabertooth / Leopard Pelt ---
    c.chamfer_rect(30, 9, 42, 20, 2, dw[0])
    # 6px 3/4 golden tawny spotted top surface (y=10..15)
    c.chamfer_rect(31, 10, 41, 15, 1, org[4])
    c.hline(32, 40, 10, yel[4])
    # Dark feline rosette spots on 3/4 top!
    for rx_sp, ry_sp in ((33, 11), (37, 12), (35, 14), (39, 14)):
        c.px(rx_sp, ry_sp, dw[0])
        c.px(rx_sp + 1, ry_sp, org[3])
    # Layered folded front edge
    c.hline(31, 41, 16, yel[5])
    c.rect(31, 17, 41, 19, org[3])
    c.px(34, 18, dw[0])
    c.px(38, 18, dw[0])
    # Braided rawhide trade cord
    c.vline(36, 10, 19, strw[4])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-trd-och (2x2 = 32x32, Class B)
# Bark-bound barter crate holding bright ochre lumps alongside shiny black obsidian cores.
# ---------------------------------------------------------------------------
def make_trd_och() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    red = R["red"]
    rof = R["rooftile"]
    kur = R["kuro"]
    ink = R["ink"]
    til = R["tile"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.0, 27.0, 13.5, 3.8, asp[0])

    # Rectangular 3/4 Bark-Bound Barter Crate (x=3..28, y=7..27)
    c.chamfer_rect(3, 7, 28, 27, 2, dw[0])
    # Crate outer timber rim top (y=8..17 = 10px deep 3/4 open top!)
    c.rect(4, 8, 27, 17, ced[4])
    c.rect(6, 9, 14, 16, dw[1])   # left bin interior
    c.rect(17, 9, 25, 16, ink[0]) # right bin interior
    # Central wooden divider board (x=15..16, y=8..17)
    c.rect(15, 8, 16, 17, ced[5])

    # Left Compartment: Heaped Vivid Red-Ochre & Sienna Pigment Lumps (x=6..14, y=6..16)
    ochres = [
        (8.5, 10.0, 2.8, 2.2, red[2], red[4]),
        (12.2, 10.5, 2.5, 2.0, rof[2], red[3]),
        (10.0, 13.2, 3.0, 2.2, red[1], red[4]),
        (7.5, 14.0, 2.2, 1.8, rof[3], red[5]),
        (12.8, 14.2, 2.2, 1.7, red[2], rof[4]),
    ]
    for ox, oy, rx_o, ry_o, o_shd, o_lit in ochres:
        c.ellipse(ox, oy, rx_o, ry_o, o_shd)
        c.ellipse(ox - 0.4, oy - 0.4, rx_o * 0.65, ry_o * 0.65, o_lit)

    # Right Compartment: Glossy Faceted Black/Navy Volcanic Obsidian Cores (x=17..25, y=6..16)
    obsidians = [
        (19, 7, 22, 12),
        (22, 8, 25, 13),
        (17, 11, 21, 16),
        (21, 12, 25, 16),
    ]
    for x0, y0, x1, y1 in obsidians:
        c.chamfer_rect(x0, y0, x1, y1, 1, ink[0])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, kur[1])
        # Conchoidal volcanic glass blue-slate sheen facet
        c.hline(x0 + 1, x1 - 1, y0 + 1, til[3])

    # Crisp 1px Front Crate Rim Lip (y=17) + Bark-Plank Front Elevation (y=18..26)
    c.hline(4, 27, 17, ced[5])
    c.rect(4, 18, 27, 26, wod[3])
    c.hline(4, 27, 21, dw[1])  # horizontal plank seam
    c.hline(4, 27, 22, wod[4])
    c.hline(4, 27, 25, wod[2])
    # Corner & center braided vine bindings on crate front
    for bx in (5, 15, 25):
        c.rect(bx, 17, bx + 1, 26, strw[3])
        c.vline(bx, 18, 25, strw[5])

    # Bright ochre powder highlights & razor-sharp white obsidian glass glints LAST
    c.px(8, 9, red[5])
    c.px(10, 12, red[5])
    c.px(20, 8, whi[6])
    c.px(23, 9, til[6])
    c.px(18, 12, whi[6])
    c.px(22, 13, til[5])

    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-trd-scl (2x2 = 32x32, Class B)
# Suspended wooden balance beam with two woven reed pans for weighing amber and salt.
# ---------------------------------------------------------------------------
def make_trd_scl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    stn = R["stone"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.0, 27.5, 12.5, 3.2, asp[0])

    # Carved Stone-and-Cedar Balance Pedestal Base (x=8..23, y=23..29)
    c.chamfer_rect(8, 23, 23, 29, 2, R["kuro"][0])
    c.chamfer_rect(9, 24, 22, 26, 1, stn[4])  # 3px 3/4 top stone plinth
    c.hline(9, 22, 26, stn[5])
    c.hline(9, 22, 27, stn[2])
    c.hline(10, 21, 28, asp[2])

    # Central Upright Carved Cedar Mast (x=15..16, y=4..25)
    c.rect(14, 5, 17, 25, dw[0])
    c.vline(15, 5, 24, ced[5])
    c.vline(16, 5, 24, wod[4])
    # Bone pivot finial & rawhide wrap at fulcrum (y=4..9)
    c.rect(14, 4, 17, 6, crm[5])
    c.px(15, 4, crm[6])

    # Slightly Tilted Carved Wooden Balance Beam (left pan slightly heavier: x=4,y=9 to x=27,y=7)
    c.line(4, 10, 27, 8, dw[0])
    c.line(4, 9, 27, 7, ced[5])
    c.line(4, 8, 27, 6, dw[0])
    c.rect(14, 7, 17, 9, strw[4])  # fulcrum lashing

    # --- Left Suspended Woven Reed Pan Weighing Golden Amber (cx=7.0, cy=20.0) ---
    c.line(5, 10, 3, 19, strw[3])
    c.line(6, 10, 11, 19, strw[3])
    c.vline(7, 10, 19, strw[4])
    c.ellipse(7.0, 20.2, 5.2, 2.6, dw[0])
    c.ellipse(7.0, 19.8, 4.3, 1.9, strw[4])
    c.hline(4, 10, 21, strw[5])
    # Golden amber nuggets in left pan
    c.rect(5, 18, 7, 19, org[4])
    c.rect(7, 17, 9, 19, org[5])

    # --- Right Suspended Woven Reed Pan Weighing Rock Salt (cx=24.5, cy=18.0) ---
    c.line(25, 8, 21, 17, strw[3])
    c.line(26, 8, 28, 17, strw[3])
    c.vline(25, 8, 17, strw[4])
    c.ellipse(24.5, 18.2, 5.0, 2.5, dw[0])
    c.ellipse(24.5, 17.8, 4.1, 1.8, strw[4])
    c.hline(22, 27, 19, strw[5])
    # Crystalline rock-salt chunks in right pan
    c.rect(23, 16, 25, 18, cwh[4])
    c.rect(25, 16, 26, 17, cwh[5])

    # Specular highlights on amber & salt drawn LAST
    c.px(7, 17, yel[5])
    c.px(6, 18, whi[6])
    c.px(24, 16, whi[6])
    c.px(25, 16, whi[6])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-trd-tnt (3x3 = 48x48, Class A)
# Compact conical hide teepee painted with ochre zigzags and propped doorway flap.
# ---------------------------------------------------------------------------
def make_trd_tnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    crm = R["cream"]
    strw = R["straw"]
    red = R["red"]
    tel = R["teal"]
    stn = R["stone"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 41.5, 20.5, 5.0, asp[0])

    # Crossed Cedar Lodgepole Tips Crowning the Teepee Smoke Hole (x=18..29, y=1..10)
    poles = [(21, 9, 17, 2), (26, 9, 30, 2), (23, 9, 22, 1), (24, 9, 26, 1)]
    for x0, y0, x1, y1 in poles:
        c.line(x0, y0, x1, y1, dw[0])
        c.line(x0 + 1, y0, x1 + 1, y1, ced[5])
    # Rawhide collar binding where poles cross (x=20..27, y=8..10)
    c.rect(20, 8, 27, 10, dw[0])
    c.hline(21, 26, 9, strw[4])

    # --- Conical Stitched-Hide Teepee Body (apex y=9 -> wide elliptical skirt y=36..44, x=4..43) ---
    for y in range(10, 44):
        t = (y - 10) / 33.0
        half_w = 3.5 + 16.0 * t
        # Round bottom skirt arc
        x_left = int(round(23.5 - half_w))
        x_right = int(round(23.5 + half_w))
        for x in range(x_left, x_right + 1):
            u = (x - 23.5) / max(1.0, half_w)  # -1 (left) .. +1 (right)
            # Elliptical bottom hem drop so base reads 3/4 conical!
            hem_y = 39 + int(round(4.5 * math.sqrt(max(0.0, 1.0 - u * u))))
            if y > hem_y:
                continue
            if x == x_left or x == x_right or y == hem_y:
                c.px(x, y, dw[0])
                continue
            # Top smoke-flap dark soot collar (y=10..14)
            if y < 15:
                col_t = wod[2] if u > 0 else wod[4]
            else:
                # Cylindrical top-left lit buckskin hide shading
                if u < -0.45:
                    col_t = crm[5]
                elif u < 0.05:
                    col_t = cha[7]
                elif u < 0.50:
                    col_t = cha[6]
                else:
                    col_t = cha[4]
            c.px(x, y, col_t)

    # Stitched hide vertical panel seam + bone lacing pins above doorway
    c.line(15, 14, 9, 40, cha[5])
    c.line(31, 14, 37, 40, cha[3])
    for py_pin in (15, 18, 21, 24):
        c.hline(22, 25, py_pin, crm[6])

    # Bold Painted Red-Ochre & Teal Tribal Zigzag Bands around Teepee Belly (y=20..35)
    for x in range(8, 40):
        u = (x - 23.5) / 17.0
        if abs(u) > 0.92:
            continue
        curve_drop = int(round(2.5 * math.sqrt(max(0.0, 1.0 - u * u))))
        zy = 25 + curve_drop + abs((x % 4) - 2)
        if 15 < zy < 41 and c.buf[zy, x, 3] == 255:
            c.px(x, zy, red[3] if u < 0.3 else red[2])
            c.px(x, zy + 1, red[4] if u < 0.3 else red[3])
        ty = 31 + curve_drop
        if 18 < ty < 41 and c.buf[ty, x, 3] == 255 and x % 2 == 0:
            c.px(x, ty, tel[3])

    # --- A-Shaped Open Entrance Doorway (x=18..28, y=27..43) + Propped Doorway Flap ---
    door_out = [(23, 26), (29, 43), (18, 43)]
    c.polygon(door_out, dw[0])
    door_in = [(23, 28), (28, 42), (19, 42)]
    c.polygon(door_in, ink[0])
    # Warm woven reed mat & trade pot glimpse inside teepee doorway!
    c.hline(20, 27, 41, strw[3])
    c.hline(21, 26, 42, red[3])
    c.ellipse(22.0, 39.5, 1.8, 1.4, R["rooftile"][4])

    # Propped-Open Triangular Hide Doorway Flap on Right + Slender Prop Pole (x=27..38, y=25..44)
    flap_pts = [(24, 27), (36, 25), (34, 37), (28, 40)]
    c.polygon(flap_pts, dw[0])
    flap_in = [(25, 28), (35, 26), (33, 36), (28, 39)]
    c.polygon(flap_in, cha[6])
    c.line(27, 32, 33, 30, red[4])
    # Slender wooden prop stick holding doorway flap open (x=35 -> x=38, y=26..44)
    c.line(35, 26, 38, 44, dw[0])
    c.line(34, 26, 37, 44, ced[5])

    # Perimeter Anchor Stones & Pegs along Teepee Skirt
    for sx, sy in ((7, 41), (14, 43), (32, 43), (40, 41)):
        c.ellipse(sx, sy, 2.2, 1.3, R["kuro"][0])
        c.px(sx, sy, stn[4])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-trd-jug (2x2 = 32x32, Class B)
# Group of clay fermentation jars sealed with beeswax and woven leaves.
# ---------------------------------------------------------------------------
def make_trd_jug() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    aka = R["aka"]
    rof = R["rooftile"]
    brk = R["brick"]
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground shadow & braided straw floor pads
    c.shadow_ellipse(16.0, 26.0, 13.5, 4.8, asp[0])

    def draw_ferment_jar(cx: float, cy_bot: int, rx: float, h_jar: int, leaf_col: RGBA) -> None:
        cy_mid = cy_bot - h_jar * 0.48
        cy_neck = cy_bot - h_jar + 2
        # Woven straw ring pad at base
        c.ellipse(cx, cy_bot, rx * 0.85, 2.0, dw[0])
        c.ellipse(cx, cy_bot - 0.2, rx * 0.75, 1.3, strw[3])
        # Plump terracotta amphora body
        c.ellipse(cx, cy_mid, rx, h_jar * 0.48, dw[0])
        c.ellipse(cx, cy_mid, rx - 0.9, h_jar * 0.48 - 0.9, aka[3])
        c.ellipse(cx - rx * 0.22, cy_mid - 0.5, rx * 0.62, h_jar * 0.34, rof[4])
        c.ellipse(cx - rx * 0.35, cy_mid - 1.2, rx * 0.30, h_jar * 0.18, rof[5])
        # Dark purple-crimson fermented berry-wine stain trickling on belly & comb bands
        c.hline(int(cx - rx + 2), int(cx + rx - 2), int(cy_mid + 1), aka[1])
        c.vline(int(cx + 1), int(cy_neck + 3), int(cy_mid + 1), brk[2])

        # Broad Woven Jungle-Leaf Cap & Cord Neck Binding
        c.ellipse(cx, cy_neck + 1.5, rx * 0.75, 2.4, dw[0])
        c.ellipse(cx, cy_neck + 1.3, rx * 0.65, 1.7, leaf_col)
        # Drooping leaf tips around neck
        for lx_off in (-int(rx * 0.6), 0, int(rx * 0.6)):
            c.vline(int(cx + lx_off), int(cy_neck + 2), int(cy_neck + 4), fol[3])
        c.hline(int(cx - rx * 0.5), int(cx + rx * 0.5), int(cy_neck + 2), strw[4])

        # Golden-Amber Dripping Beeswax Seal Crown on Top (3/4 ellipse cap!)
        c.ellipse(cx, cy_neck, rx * 0.58, 1.8, dw[0])
        c.ellipse(cx, cy_neck, rx * 0.46, 1.2, org[4])
        c.hline(int(cx - 1), int(cx + 1), int(cy_neck), yel[5])
        c.px(int(cx - 1), int(cy_neck + 2), yel[4])  # beeswax drip

    # Rear-Left Tall Jar (cx=10.5, cy_bot=24, rx=6.2, h=17)
    draw_ferment_jar(10.5, 24, 6.2, 17, fol[4])
    # Rear-Right Medium Jar (cx=21.5, cy_bot=24, rx=5.6, h=15)
    draw_ferment_jar(21.5, 24, 5.6, 15, grn[3])
    # Front-Center Plump Foreground Jar (cx=16.0, cy_bot=28, rx=6.5, h=15)
    draw_ferment_jar(16.0, 28, 6.5, 15, fol[5])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-trd-cag (3x2 = 48x32, Class B)
# Lashed bamboo-and-sapling cage with stone latch holding straw bedding inside.
# ---------------------------------------------------------------------------
def make_trd_cag() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    yel = R["yellow"]
    stn = R["stone"]
    rof = R["rooftile"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.0, 27.5, 21.0, 3.8, asp[0])

    # Cage Floor Frame & Shaded Interior Volume (x=5..42, y=6..27)
    c.rect(5, 6, 42, 27, dw[0])
    c.rect(6, 7, 41, 26, ink[0])

    # Back Cage Bars (darker subtle vertical saplings in background y=8..21)
    for bx in range(9, 40, 4):
        c.vline(bx, 8, 21, wod[1])

    # Golden Straw Bedding & Small Clay Water Dish Inside on Cage Floor (y=20..26)
    c.rect(7, 21, 40, 25, strw[2])
    for sx in range(8, 39, 3):
        c.hline(sx, sx + 1, 22 + (sx % 3), yel[3] if sx % 2 == 0 else strw[4])
        c.px(sx + 1, 24, strw[3])
    # Small terracotta water/feed dish inside right side of cage (cx=34.5, cy=23.0)
    c.ellipse(34.5, 23.0, 3.2, 1.8, dw[0])
    c.ellipse(34.5, 22.8, 2.3, 1.2, rof[4])
    c.hline(34, 35, 22, R["glass"][5])  # water glint

    # --- 7px Deep 3/4 Top Bamboo-Lattice Roof Plane (x=5..42, y=6..12) ---
    # Rear top frame bar (y=6..7)
    c.hline(5, 42, 6, dw[0])
    c.hline(6, 41, 7, ced[4])
    # Transverse 3/4 bamboo roof bars spanning y=7..12 with open dark gaps between them!
    for tx in range(7, 41, 3):
        c.vline(tx, 7, 12, yel[3] if (tx // 3) % 2 == 0 else strw[4])
        c.vline(tx + 1, 7, 12, strw[2])
    # Left & right 3/4 top side frame poles (x=5..6, x=41..42, y=6..13)
    c.rect(5, 6, 6, 13, ced[4])
    c.rect(41, 6, 42, 13, ced[3])

    # Crisp Front Roof Cross-Beam (y=12..13)
    c.hline(5, 42, 12, dw[0])
    c.hline(6, 41, 13, ced[5])

    # --- Front Vertical Sapling & Bamboo Bars Elevation (y=14..26) ---
    for fx in range(8, 41, 3):
        # Wicket door bars in center (x=19..28) slightly brighter bamboo
        in_door = 19 <= fx <= 28
        c.vline(fx, 14, 26, yel[4] if in_door else strw[3])
        c.vline(fx + 1, 14, 26, dw[0])

    # Front Corner Sapling Posts & Bottom Sill Log (y=26..28)
    for px0 in (5, 41):
        c.rect(px0, 12, px0 + 1, 28, ced[4])
        c.rect(px0 - 1, 12, px0 + 2, 14, strw[4])
        c.px(px0, 13, strw[5])
    c.rect(5, 26, 42, 27, ced[3])
    c.hline(5, 42, 28, dw[0])

    # Central Sliding Wicket Door Frame (x=18..29, y=14..26) + Hanging River-Stone Drop Latch!
    c.frame(18, 14, 29, 26, ced[5])
    # Vine cord & heavy bored river-stone counterweight latch hanging at x=29..31, y=15..22
    c.vline(29, 14, 19, strw[5])
    c.ellipse(29.5, 20.5, 2.4, 2.2, R["kuro"][0])
    c.ellipse(29.5, 20.3, 1.7, 1.5, stn[4])
    c.px(29, 19, stn[5])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-trd-mat (3x2 = 48x32, Class B, decal=True)
# Flat hide barter mat laid with arrowheads, shells, and dried fruit bundles.
# ---------------------------------------------------------------------------
def make_trd_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat ground decal: decal=True)
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    pnk = R["pink"]
    kur = R["kuro"]
    stn = R["stone"]
    red = R["red"]
    org = R["orange"]
    fol = R["foliage"]
    strw = R["straw"]

    # Organic Stretched Animal-Hide Barter Mat Laid Flush on Ground (x=3..44, y=4..27)
    hide_pts = [
        (5, 5), (11, 7), (24, 6), (36, 7), (42, 5),   # top leg tabs & neck contour
        (44, 9), (41, 16), (44, 23), (41, 27),        # right flank & hind leg tab
        (34, 25), (24, 27), (13, 25),                 # bottom tail & hind contour
        (6, 27), (3, 23), (6, 16), (3, 9),            # left flank & leg tabs
    ]
    c.polygon(hide_pts, dw[1])
    hide_fur = [
        (6, 6), (11, 8), (24, 7), (36, 8), (41, 6),
        (43, 9), (40, 16), (43, 23), (40, 26),
        (34, 24), (24, 26), (13, 24),
        (7, 26), (4, 23), (7, 16), (4, 9),
    ]
    c.polygon(hide_fur, wod[3])
    # Warm buckskin inner trade surface
    hide_tan = [
        (9, 9), (24, 8), (38, 9),
        (39, 16), (38, 23),
        (24, 24), (9, 23), (8, 16),
    ]
    c.polygon(hide_tan, cha[6])
    # Decorative red-ochre stitch dots along hide border
    for dx in range(11, 37, 4):
        c.px(dx, 9, red[3])
        c.px(dx, 23, red[3])

    # --- Left Section (x=10..19): Neat Row of 4 Chipped Obsidian & Flint Arrowheads ---
    for idx_a, ax in enumerate((11, 14, 17, 20)):
        is_obs = idx_a % 2 == 0
        c.polygon([(ax, 11), (ax - 1, 15), (ax + 1, 15)], kur[0] if is_obs else stn[1])
        c.vline(ax, 12, 14, R["tile"][5] if is_obs else crm[5])
        c.px(ax, 16, strw[4])  # tiny tang notch

    # Small obsidian spearhead below arrowheads (x=11..19, y=19..21)
    c.polygon([(11, 20), (16, 19), (19, 20), (16, 21)], kur[0])
    c.hline(13, 17, 20, R["tile"][5])

    # --- Center Section (x=22..29): Coiled Strings of Cowrie Shell Currency ---
    c.ellipse_ring(25.5, 15.5, 3.4, 3.2, strw[3], steps=28)
    for sx, sy, scol in (
        (23, 13, kin[5]), (26, 12, pnk[4]), (28, 14, kin[5]),
        (28, 17, pnk[4]), (25, 18, kin[5]), (22, 16, crm[6]),
    ):
        c.rect(sx, sy, sx + 1, sy + 1, scol)

    # --- Right Section (x=31..38): Tied Leaf Bundles of Sun-Dried Figs & Crimson Berries ---
    # Leaf parcel 1 (top-right, x=31..37, y=11..15)
    c.ellipse(34.0, 13.0, 3.2, 2.0, fol[2])
    c.ellipse(34.0, 12.8, 2.4, 1.4, fol[4])
    c.px(33, 12, red[4])
    c.px(35, 13, red[5])
    c.px(34, 13, org[5])
    # Leaf parcel 2 (bottom-right, x=31..37, y=17..21)
    c.ellipse(34.0, 19.0, 3.2, 2.0, fol[1])
    c.ellipse(34.0, 18.8, 2.4, 1.4, org[3])
    c.px(33, 18, org[5])
    c.px(35, 19, R["yellow"][5])
    c.vline(34, 17, 20, strw[4])  # vine tie across parcel

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-trd-stl", 4, 3, "Class A", make_trd_stl),
    ("ph-w01-trd-amb", 2, 2, "Class B", make_trd_amb),
    ("ph-w01-trd-slt", 2, 2, "Class B", make_trd_slt),
    ("ph-w01-trd-pel", 3, 2, "Class B", make_trd_pel),
    ("ph-w01-trd-och", 2, 2, "Class B", make_trd_och),
    ("ph-w01-trd-scl", 2, 2, "Class B", make_trd_scl),
    ("ph-w01-trd-tnt", 3, 3, "Class A", make_trd_tnt),
    ("ph-w01-trd-jug", 2, 2, "Class B", make_trd_jug),
    ("ph-w01-trd-cag", 3, 2, "Class B", make_trd_cag),
    ("ph-w01-trd-mat", 3, 2, "Class B (decal)", make_trd_mat),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Tribal Village & Craft - Batch ph01_b10 Barter Market, Shell Currency, Amber & Hide Tents (4x QA | prehistoric.json)",
        fill=(235, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w01-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 8
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
