#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b10.

Slug: mc01_academic_labs_studios / Batch: mc01_b10
Title: 복도 로커·신발장·음수대·화분·게시 스탠드 (10)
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

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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
# 1. mc-w01-hal-lkr (3x3 = 48x48, Class B)
# Bank of six tall sky-blue steel school hallway lockers with louvered vents and padlocks.
# ---------------------------------------------------------------------------
def make_hal_lkr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    bl = R["blue"]
    nv = R["navy"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # 3/4 Sky-Blue Steel Locker Bank Top Plane (x=3..44, y=3..9 -> 7px deep!)
    c.rect(3, 3, 44, 9, bl[3])
    c.rect(4, 4, 43, 8, bl[4])
    c.hline(3, 44, 3, bl[5])
    c.vline(3, 3, 9, bl[5])
    # Top locker compartment seam ticks along roof plane
    for sx in (10, 17, 24, 30, 37):
        c.vline(sx, 4, 8, bl[3])
    # Forgotten crimson baseball cap / notebook resting on top-right locker roof (x=32..39, y=2..6)
    c.rect(32, 3, 37, 6, rd[3])
    c.hline(33, 36, 2, rd[4])
    c.hline(37, 39, 5, rd[2])  # cap visor

    # Main Steel Locker Bank Chassis (x=3..44, y=9..43)
    c.rect(3, 9, 44, 43, bl[2])
    c.hline(3, 44, 9, cw[5])
    c.vline(3, 9, 43, bl[5])
    c.vline(44, 9, 43, nv[2])

    # Six Tall Pastel Sky-Blue Locker Doors across bank!
    door_xs = [(5, 9), (11, 15), (17, 22), (24, 29), (31, 35), (37, 41)]
    for idx, (dx0, dx1) in enumerate(door_xs):
        # Door panel in pastel sky-blue
        c.rect(dx0, 11, dx1, 41, bl[4])
        c.vline(dx0, 11, 41, bl[5])
        c.hline(dx0, dx1, 11, cw[5])

        # White aluminum number tag plate near top (y=12)
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 12, wh[6])

        # Upper 3 louvered ventilation slots (y=15, 17, 19)
        for vy in (15, 17, 19):
            c.hline(dx0 + 1, dx1 - 1, vy, nv[2])
            c.hline(dx0 + 1, dx1 - 1, vy + 1, bl[5])

        # Recessed handle pocket & brass/chrome padlock at waist (y=24..27)
        hx = dx1 - 1
        c.vline(hx, 24, 26, kr[2])
        lock_col = yl[4] if (idx % 2 == 0) else st[6]
        c.rect(hx - 1, 26, hx, 27, lock_col)

        # Lower 3 louvered ventilation slots (y=35, 37, 39)
        for vy in (35, 37, 39):
            c.hline(dx0 + 1, dx1 - 1, vy, nv[2])
            c.hline(dx0 + 1, dx1 - 1, vy + 1, bl[5])

    # Dark Charcoal Steel Plinth Toe-Kick Base (y=43..45)
    c.rect(3, 43, 44, 45, kr[2])
    c.hline(4, 43, 43, kr[3])

    c.outline_silhouette(nv[0], 2, 1, 45, 46)
    c.shadow_under(5, 45, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-hal-sho (3x2 = 48x32, Class B)
# Low birch-wood school entryway shoe cubby cabinet neatly holding rows of white indoor slippers.
# ---------------------------------------------------------------------------
def make_hal_sho() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # 3/4 Low Pale-Birch Top Counter Plane (x=3..44, y=6..11 -> 6px deep!)
    c.rect(3, 6, 44, 11, cd[4])
    c.rect(4, 7, 43, 10, cd[5])
    c.hline(3, 44, 6, cd[6])
    c.vline(3, 6, 11, cd[6])
    # Blue canvas student shoe-pouch lying on top-left of cabinet (x=7..13, y=4..9)
    c.rect(7, 5, 13, 9, bl[3])
    c.hline(8, 12, 5, bl[4])
    c.hline(9, 11, 4, wh[5])  # drawstring handle

    # Main Birch Shoe Cubby Cabinet Body (x=3..44, y=11..28)
    c.rect(3, 11, 44, 28, cd[4])
    c.hline(3, 44, 11, cr[5])
    c.vline(3, 11, 28, cd[5])
    c.vline(44, 11, 28, wd[3])

    # 6 Columns x 3 Tiers = 18 Open Entryway Shoe Cubbies!
    cub_xs = [(5, 9), (11, 16), (18, 22), (25, 29), (31, 36), (38, 42)]
    shelf_ys = [16, 21, 26]
    toe_bands = [rd[3], bl[4], gr[3]]

    c.rect(23, 12, 24, 26, cd[4])  # center vertical structural stile

    for r_idx, sy in enumerate(shelf_ys):
        ty = sy - 4
        band_col = toe_bands[r_idx % len(toe_bands)]  # grade-year color-coded toe stripe!
        for c_idx, (cx0, cx1) in enumerate(cub_xs):
            # Dark oak cubby interior
            c.rect(cx0, ty, cx1, sy - 1, dw[1])
            c.hline(cx0, cx1, ty, dw[0])

            # Leave 2 cubbies empty so grid reads naturally
            if (r_idx == 1 and c_idx == 4) or (r_idx == 2 and c_idx == 1):
                pass
            else:
                # Crisp pair of white indoor school slippers (uwabaki) side-by-side!
                lx = cx0 + 1
                rx = cx1 - 1
                c.vline(lx, ty + 2, sy - 1, wh[6])
                c.px(lx, sy - 1, band_col)
                c.vline(rx, ty + 2, sy - 1, wh[5])
                c.px(rx, sy - 1, band_col)

            c.hline(cx0, cx1, sy, cd[5])

    # Solid birch plinth base & bracket feet (y=27..29)
    c.hline(3, 44, 27, wd[3])
    c.rect(4, 28, 9, 29, wd[3])
    c.rect(22, 28, 25, 29, wd[3])
    c.rect(38, 28, 43, 29, wd[2])

    c.outline_silhouette(dw[0], 2, 3, 45, 30)
    c.shadow_under(5, 45, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-hal-fnt (2x2 = 32x32, Class B)
# Brushed stainless steel hallway drinking fountain with twin bubbler spouts and backsplash.
# ---------------------------------------------------------------------------
def make_hal_fnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    gr = R["green"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Brushed-Stainless Rear Backsplash Guard Plate (x=4..27, y=4..9)
    c.rect(4, 4, 27, 9, st[4])
    c.hline(4, 27, 4, wh[5])
    c.vline(4, 4, 9, wh[5])
    c.hline(5, 26, 5, cw[4])
    # Bottle-filler sensor alcove in center of backsplash (x=14..17, y=5..8)
    c.rect(14, 5, 17, 8, kr[2])

    # Dual-Height 3/4 Brushed-Stainless Drinking Basins:
    # Left Higher Basin (x=3..15, y=9..15 -> 7px deep 3/4 basin!)
    c.chamfer_rect(3, 9, 15, 15, 1, st[5])
    c.rect(5, 10, 13, 13, st[3])   # recessed wet basin bowl
    c.hline(5, 13, 10, st[2])
    c.px(9, 12, kr[1])             # drain strainer hole
    c.rect(5, 9, 6, 11, wh[6])     # left chrome bubbler spout nozzle
    # Front easy-push activation bar on left basin apron (y=15..16)
    c.rect(4, 15, 14, 17, st[4])
    c.hline(6, 12, 16, kr[3])

    # Right Accessible Slightly-Lower Basin (x=16..28, y=11..17)
    c.chamfer_rect(16, 11, 28, 17, 1, st[5])
    c.rect(18, 12, 26, 15, st[3])
    c.hline(18, 26, 12, st[2])
    c.px(22, 14, kr[1])            # drain strainer hole
    c.rect(25, 11, 26, 13, wh[6])  # right chrome bubbler spout nozzle
    c.rect(17, 17, 27, 19, st[4])
    c.hline(19, 25, 18, kr[3])

    # Lower Brushed-Steel Chiller Housing Skirt with Louvered Cooling Vents (x=5..16 / 5..26, y=17..28)
    c.rect(5, 18, 25, 28, st[4])
    c.vline(5, 18, 28, cw[5])
    c.vline(25, 19, 28, st[2])
    for vy in (21, 23, 25):
        c.hline(8, 15, vy, kr[2])
        c.hline(17, 22, vy, kr[2])
    c.rect(5, 28, 25, 29, kr[2])

    c.outline_silhouette(kr[0], 2, 3, 29, 30)
    c.shadow_under(5, 27, 29, 30, sh)

    # Sparkling water arc & green filter-status LED AFTER outline
    c.px(7, 10, gl[6])
    c.px(8, 11, gl[5])
    c.px(15, 6, gr[5])

    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-hal-ext (1x2 = 16x32, Class A, hang=True)
# Recessed crimson steel fire hydrant and extinguisher cabinet mounted on school corridor wall.
# ---------------------------------------------------------------------------
def make_hal_ext() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    rd = R["red"]
    mp = R["maple"]
    gl = R["glass"]
    st = R["steel"]
    yl = R["yellow"]
    wh = R["white"]
    kr = R["kuro"]

    # Round Red Fire Alarm Bell / Strobe mounted above cabinet (NO ground shadow because hang=True!)
    c.ellipse(7.5, 2.5, 2.2, 1.8, rd[3])
    c.px(7, 2, rd[4])

    # 3/4 Recessed Crimson Steel Hydrant Wall Box (x=2..13, y=5..29)
    c.hline(2, 13, 5, rd[4])       # 3/4 top metal trim lip
    c.rect(2, 6, 13, 29, rd[2])
    c.vline(2, 6, 29, rd[4])
    c.vline(13, 6, 29, mp[1])
    # Bold white "FIRE" stencil band across upper door header (x=4..11, y=7..8)
    c.hline(4, 11, 7, wh[6])
    c.px(5, 8, wh[6])
    c.px(8, 8, wh[6])
    c.px(10, 8, wh[6])

    # Frosted Inspection Glass Window (x=4..11, y=10..26)
    c.rect(4, 10, 11, 26, gl[1])
    # Left interior: Coiled white canvas fire hose + brass valve wheel & nozzle!
    c.px(6, 12, yl[4])             # brass hydrant valve
    c.rect(5, 14, 7, 22, wh[5])    # folded white fire hose rack
    c.vline(5, 14, 22, wh[6])
    c.vline(6, 23, 24, yl[4])      # brass hose nozzle

    # Right interior: Upright red ABC fire extinguisher cylinder!
    c.rect(8, 16, 10, 25, rd[3])
    c.vline(8, 16, 25, rd[4])
    c.px(9, 15, yl[5])             # pressure gauge
    c.hline(8, 10, 19, wh[6])      # extinguisher instruction label

    # Diagonal window glass reflection + chrome lever handle on right frame
    c.line(4, 15, 8, 11, gl[5])
    c.vline(12, 17, 19, st[6])

    c.outline_silhouette(mp[0], 1, 0, 14, 30)

    # Bright alarm bell glint AFTER outline
    c.px(7, 2, wh[6])

    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-hal-umb (2x2 = 32x32, Class B)
# Grid-frame hallway umbrella stand filled with colorful folded and long umbrellas.
# ---------------------------------------------------------------------------
def make_hal_umb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    yl = R["yellow"]
    rd = R["red"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    cd = R["cedar"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Lower Brushed-Steel Water Drip-Catcher Base Tray (x=5..26, y=24..28) + short feet (y=29)
    c.rect(5, 24, 26, 28, st[3])
    c.hline(5, 26, 24, st[5])
    c.rect(6, 25, 25, 27, kr[2])
    c.rect(5, 28, 7, 29, kr[2])
    c.rect(24, 28, 26, 29, kr[2])

    # Rear Top Rail of 3/4 Steel Grid Frame (x=5..26, y=12..13)
    c.hline(5, 26, 12, st[4])
    c.hline(5, 26, 14, kr[2])

    # Colorful Long J-Hook & Compact Folded Umbrellas Standing in Grid Slots (y=3..25)!
    # 1) Back-left: Tall Crimson Umbrella with Wooden Curved J-Handle (x=7..9, y=3..24)
    c.hline(6, 8, 3, cd[5])
    c.px(6, 4, cd[4])
    c.vline(8, 4, 7, st[5])
    c.rect(7, 8, 9, 24, rd[3])
    c.vline(7, 8, 24, rd[4])

    # 2) Mid-left: Clear Vinyl Convenience-Store Umbrella with White J-Handle (x=11..13, y=5..24)
    c.hline(11, 13, 5, wh[6])
    c.px(13, 6, wh[5])
    c.vline(11, 6, 8, st[5])
    c.rect(11, 9, 13, 24, gl[5])
    c.vline(11, 9, 24, wh[6])

    # 3) Center: Bright Yellow Student Umbrella tilted slightly (x=15..17, y=4..24)
    c.hline(14, 16, 4, cd[4])
    c.px(14, 5, cd[3])
    c.vline(16, 5, 8, st[5])
    c.rect(15, 9, 17, 24, yl[4])
    c.vline(15, 9, 24, yl[5])

    # 4) Back-right: Royal-Blue Long Umbrella (x=19..21, y=5..24)
    c.hline(19, 21, 5, kr[2])
    c.px(21, 6, kr[1])
    c.vline(19, 6, 9, st[5])
    c.rect(19, 10, 21, 24, bl[3])
    c.vline(19, 10, 24, bl[4])

    # 5) Front-right slots: Compact Folded Teal & Pink Umbrellas with wrist straps (x=22..25, y=11..24)
    c.rect(22, 11, 23, 12, kr[2])  # compact flat cap
    c.rect(22, 13, 24, 24, tl[4])
    c.rect(13, 13, 14, 24, pk[4])  # compact pink umbrella in front-left slot
    c.px(13, 12, wh[6])

    # Foreground 3/4 Steel Grid Frame Bars overlapping lower umbrella shafts! (x=5..26, y=16..24)
    c.hline(5, 26, 16, st[5])      # front top rim of 3/4 grid matrix
    c.hline(5, 26, 20, kr[2])      # mid horizontal retaining bar
    for gx in (5, 10, 15, 21, 26):
        c.vline(gx, 12, 24, kr[2] if gx > 5 else st[4])

    c.outline_silhouette(kr[0], 4, 2, 27, 30)
    c.shadow_under(6, 27, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-hal-plt (1x2 = 16x32, Class A)
# Tall indoor rubber-leaf ficus potted plant in a glazed cream ceramic planter for hallways.
# STRICT RULE: Clustered multi-lobed organic foliage (NEVER a smooth oval).
# ---------------------------------------------------------------------------
def make_hal_plt() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    fl = R["foliage"]
    gr = R["green"]
    wd = R["wood"]
    sl = R["soil"]
    cr = R["cream"]
    kn = R["kinari"]
    cd = R["cedar"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # --- Glazed Cream Ceramic Planter Pot & Potting Soil Base (x=3..12, y=20..29) ---
    # Terracotta/ceramic drainage saucer at floor (x=4..11, y=28..29)
    c.hline(4, 11, 29, cd[3])
    c.hline(5, 10, 28, cd[4])
    # Tapered glazed cream ceramic pot body (y=21..28)
    c.poly([(4, 21), (11, 21), (10, 28), (5, 28)], cr[4])
    c.poly([(4, 21), (8, 21), (7, 28), (5, 28)], cr[5])
    c.vline(5, 22, 27, wh[6])      # vertical ceramic glaze sheen
    c.vline(10, 22, 27, kn[2])     # shaded right curve of pot
    # 3/4 Elliptical ceramic pot rim & dark moist potting soil bed (y=20..21)
    c.hline(3, 12, 20, cr[6])
    c.hline(4, 11, 21, cr[4])
    c.hline(5, 10, 20, sl[1])      # dark soil visible inside 3/4 rim!
    c.px(6, 20, sl[2])

    # Outline planter pot cleanly with warm stone/wood dark contour before canopy overlaps rim
    c.outline_silhouette(wd[0], 2, 19, 13, 30)

    # --- Forked Woody Ficus Trunk & Stems (visible through organic leaf gaps! y=12..20) ---
    c.vline(7, 13, 20, wd[4])
    c.vline(8, 13, 20, wd[2])
    c.line(7, 17, 5, 14, wd[3])    # left branch fork
    c.line(8, 16, 11, 13, wd[2])   # right branch fork

    # --- Sculpted Multi-Lobed Rubber-Leaf Ficus Canopy (7 distinct asymmetrical clusters, NEVER an oval!) ---
    def draw_leaf_cluster(pts: list[tuple[int, int]], col: RGBA) -> None:
        for lx, ly in pts:
            c.px(lx, ly, col)

    # Deep interior shadow core pockets between lobes (creates recessed clefts, not a solid ball!)
    c.rect(5, 7, 9, 14, fl[1])
    c.rect(3, 11, 6, 15, fl[1])
    c.rect(9, 10, 12, 15, fl[1])

    # Lobe 1: Top-center ascending crown tuft (x=6..9, y=2..6 — jagged spear-shaped rubber leaves)
    draw_leaf_cluster(
        [(7, 2), (8, 2), (6, 3), (7, 3), (8, 3), (9, 3), (5, 4), (6, 4), (7, 4), (8, 4), (9, 4), (6, 5), (7, 5), (8, 5)],
        fl[4],
    )
    draw_leaf_cluster([(7, 2), (6, 3), (7, 3), (5, 4), (6, 4)], fl[6])

    # Lobe 2: Upper-left sunlit broad leaf wing jutting out (x=2..6, y=5..9, deep notch at y=10!)
    draw_leaf_cluster(
        [(3, 5), (4, 5), (2, 6), (3, 6), (4, 6), (5, 6), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7), (3, 8), (4, 8), (5, 8)],
        fl[5],
    )
    draw_leaf_cluster([(3, 5), (2, 6), (3, 6), (2, 7)], fl[6])
    c.px(5, 8, fl[3])
    c.px(4, 9, fl[2])              # deep under-lobe cleft separating Lobe 2 from Lobe 4!

    # Lobe 3: Upper-right asymmetrical cluster separated from crown by open sky notch at (10, 3..4)! (x=10..13, y=5..9)
    draw_leaf_cluster(
        [(11, 5), (12, 5), (10, 6), (11, 6), (12, 6), (13, 6), (10, 7), (11, 7), (12, 7), (13, 7), (11, 8), (12, 8)],
        fl[3],
    )
    draw_leaf_cluster([(11, 5), (10, 6), (11, 6)], fl[5])
    c.px(12, 8, fl[1])
    c.px(10, 9, fl[1])             # deep shadow pocket below upper-right lobe

    # Lobe 4: Wide Mid-Left drooping broad rubber leaves jutting out to x=1! (x=1..6, y=11..15)
    draw_leaf_cluster(
        [(2, 11), (3, 11), (4, 11), (1, 12), (2, 12), (3, 12), (4, 12), (5, 12), (1, 13), (2, 13), (3, 13), (4, 13), (2, 14), (3, 14)],
        fl[4],
    )
    draw_leaf_cluster([(2, 11), (3, 11), (1, 12), (2, 12)], fl[6])
    draw_leaf_cluster([(4, 13), (5, 14), (3, 15)], gr[2])

    # Lobe 5: Central glossy leaf cluster overlapping trunk fork (x=6..10, y=8..13)
    draw_leaf_cluster(
        [(7, 8), (8, 8), (6, 9), (7, 9), (8, 9), (9, 9), (6, 10), (7, 10), (8, 10), (9, 10), (7, 11), (8, 11), (7, 12)],
        fl[4],
    )
    draw_leaf_cluster([(7, 8), (6, 9), (7, 9), (6, 10)], fl[5])
    draw_leaf_cluster([(9, 10), (8, 11), (9, 11), (8, 12)], fl[2])

    # Lobe 6: Mid-Right broad ficus leaf tuft jutting to x=14! (x=10..14, y=10..15)
    draw_leaf_cluster(
        [(11, 10), (12, 10), (10, 11), (11, 11), (12, 11), (13, 11), (11, 12), (12, 12), (13, 12), (14, 12), (11, 13), (12, 13), (13, 13), (12, 14)],
        fl[3],
    )
    draw_leaf_cluster([(11, 10), (10, 11), (11, 11)], fl[5])
    draw_leaf_cluster([(13, 12), (14, 12), (13, 13), (12, 14)], fl[2])

    # Lobe 7: Lower flanking broad rubber leaves on left & right leaving central trunk fork visible!
    draw_leaf_cluster([(3, 16), (4, 16), (5, 16), (3, 17), (4, 17)], fl[3])
    c.px(3, 16, fl[5])
    draw_leaf_cluster([(10, 15), (11, 15), (12, 15), (10, 16), (11, 16)], fl[2])
    c.px(10, 15, fl[4])

    # Material-colored deep foliage contour around leaves & trunk
    c.outline_silhouette(fl[0], 0, 1, 15, 19)
    c.shadow_ellipse(8.2, 29.2, 5.2, 1.5, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-hal-bnc (3x2 = 48x32, Class B)
# Clean modern oak-slat hallway waiting bench on dark steel legs.
# ---------------------------------------------------------------------------
def make_hal_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["steel"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Three Dark Powder-Coated Rectangular Loop Steel Sled Legs (left x=6..7, mid x=23..24, right x=40..41)
    for lx in (6, 23, 40):
        # Rear vertical post of 3/4 loop leg + bottom sled runner bar connecting back-to-front
        c.rect(lx + 1, 20, lx + 2, 25, kr[1])
        c.line(lx + 2, 25, lx, 28, kr[2])
        # Front vertical steel leg post (y=19..29)
        c.rect(lx, 19, lx + 1, 29, kr[2])
        c.vline(lx, 19, 28, st[4])
    # Under-seat dark steel support stringer rail (x=6..41, y=19)
    c.hline(6, 41, 19, kr[1])

    # 3/4 Modern Slatted Honey-Oak Bench Deck (4 distinct horizontal oak slats across y=10..18 -> 9px deep!)
    slats = [
        (10, 11, cd[5], cd[4]),
        (12, 13, cd[4], cd[3]),
        (14, 15, cd[5], cd[4]),
        (16, 18, cd[4], wd[3]),  # front bullnose oak slat with 2px front thickness
    ]
    for y0, y1, hi_c, base_c in slats:
        c.rect(4, y0, 43, y1, base_c)
        c.hline(4, 42, y0, hi_c)
        # End-grain oak cap on left & right
        c.vline(4, y0, y1, cd[5])
        c.vline(43, y0, y1, wd[2])
    # Crisp 1px slat separation shadow lines with steel bracket glimpses
    for gap_y in (12, 14, 16):
        for gx in range(5, 43):
            if gx in (7, 23, 40):
                c.px(gx, gap_y, kr[1])
            elif gx % 2 == 0:
                c.px(gx, gap_y, wd[2])

    # Student Canvas Textbook Tote resting casually on right end of waiting bench (x=32..39, y=8..14)
    c.rect(32, 10, 39, 14, bl[3])
    c.hline(32, 38, 10, bl[4])
    c.hline(34, 37, 9, wh[5])      # white notebook & tote strap peeking out

    c.outline_silhouette(dw[0], 3, 7, 44, 30)
    c.shadow_under(5, 43, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-hal-sgn (1x2 = 16x32, Class A)
# Wooden A-frame corridor easel sign displaying a colorful campus festival poster.
# ---------------------------------------------------------------------------
def make_hal_sgn() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Angled Rear Wooden A-Frame Support Leg visible on right for 3/4 depth! (x=11..13, y=5..26)
    c.line(10, 5, 13, 26, wd[2])
    c.line(9, 5, 12, 26, wd[3])
    # Brass folding spreader stay bar connecting front & rear A-frame legs (y=21)
    c.hline(10, 12, 21, yl[4])

    # Front Slanted Honey-Oak Signboard Frame & Legs (x=2..11, y=3..29)
    c.rect(2, 3, 11, 24, cd[4])
    c.vline(2, 3, 29, cd[5])       # left oak leg down to y=29
    c.vline(3, 24, 29, cd[3])
    c.vline(10, 24, 29, cd[4])     # right front oak leg down to y=29
    c.vline(11, 3, 29, wd[3])
    c.hline(2, 11, 3, cd[6])       # top hinge rail
    c.px(6, 3, yl[4])              # brass top hinge

    # Colorful Campus Festival & Academic Schedule Poster inside frame (x=4..9, y=5..22)
    c.rect(4, 5, 9, 22, wh[6])
    # Navy header banner "FESTIVAL"
    c.rect(4, 5, 9, 8, nv[3])
    c.hline(5, 8, 6, yl[5])
    # Festive pennant bunting & balloon/stage graphic (y=9..15)
    c.px(4, 9, rd[4])
    c.px(6, 10, yl[4])
    c.px(8, 9, tl[4])
    c.rect(5, 12, 8, 15, bl[4])
    c.px(6, 13, yl[5])
    c.px(7, 13, rd[4])
    # Crisp timetable schedule rows at bottom of poster (y=17..21)
    c.hline(5, 8, 17, nv[2])
    c.hline(5, 7, 19, rd[3])
    c.hline(5, 8, 21, bl[3])

    c.outline_silhouette(dw[0], 1, 2, 14, 30)
    c.shadow_under(2, 14, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-hal-vnd (2x3 = 32x48, Class B)
# Illuminated modern campus beverage vending machine stocked with colorful drink cans and coin slot.
# ---------------------------------------------------------------------------
def make_hal_vnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    gr = R["green"]
    og = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    sh = R["asphalt"][0]

    # 3/4 Cool-White & Royal-Blue Steel Roof Plane (x=4..27, y=3..8 -> 6px deep!)
    c.rect(4, 3, 27, 8, cw[4])
    c.rect(5, 4, 26, 7, cw[5])
    c.hline(4, 27, 3, wh[6])
    c.vline(4, 3, 8, wh[6])
    c.rect(23, 3, 27, 8, bl[4])    # blue accent stripe wrapping onto roof

    # Main Modern Campus Beverage Vending Chassis (x=4..27, y=8..44)
    c.rect(4, 8, 27, 44, cw[4])
    c.hline(4, 27, 8, wh[6])
    c.vline(4, 8, 43, wh[6])
    # Royal-blue right accent pillar (x=23..27, y=8..43)
    c.rect(23, 8, 27, 43, bl[3])
    c.vline(23, 8, 43, bl[4])
    c.vline(27, 8, 43, nv[2])

    # Large Illuminated Glass Showcase Window (x=6..19, y=10..29)
    c.rect(6, 10, 19, 29, gl[5])
    c.rect(7, 11, 18, 28, wh[5])

    # 3 Tiers of Colorful Drink Cans & PET Bottles inside Display!
    # Tier 1 (y=12..15): Red Cola, Blue Sports Drink, Green Tea, Pink Peach Soda
    tier1 = [(7, rd[3]), (10, bl[4]), (13, gr[3]), (16, pk[4])]
    for cx0, dcol in tier1:
        c.rect(cx0, 12, cx0 + 1, 15, dcol)
        c.px(cx0, 12, wh[6])
    c.hline(6, 19, 16, st[4])      # shelf + selection buttons

    # Tier 2 (y=18..21): Amber Canned Coffee, White Milk Tea, Red Cola, Yellow Lemon Vitamin
    tier2 = [(7, og[3]), (10, cw[3]), (13, rd[4]), (16, yl[4])]
    for cx0, dcol in tier2:
        c.rect(cx0, 18, cx0 + 1, 21, dcol)
        c.px(cx0, 18, wh[6])
    c.hline(6, 19, 22, st[4])

    # Tier 3 (y=24..27): Tall PET Water, Green Matcha, Blue Electrolyte, Orange Juice
    tier3 = [(7, gl[4]), (10, gr[4]), (13, bl[3]), (16, og[4])]
    for cx0, dcol in tier3:
        c.rect(cx0, 24, cx0 + 1, 27, dcol)
        c.px(cx0, 24, wh[6])
    c.hline(6, 19, 28, st[4])

    # Right Payment Control Panel (x=21..25, y=11..31)
    c.rect(21, 11, 25, 31, kr[2])
    c.hline(22, 24, 15, wh[5])     # bill slot
    c.px(23, 18, st[6])            # chrome coin slot
    c.rect(22, 21, 24, 23, bl[4])  # campus IC-card tap reader
    c.rect(22, 27, 24, 29, kr[0])  # coin return cup

    # Lower Dark Recessed Beverage Pickup Flap Door ("PUSH", x=6..19, y=34..40)
    c.rect(6, 33, 19, 34, bl[4])   # blue decorative wave trim above chute
    c.rect(6, 35, 19, 40, kr[1])
    c.frame(6, 35, 19, 40, st[3])
    c.hline(9, 16, 37, st[4])

    # Dark Steel Base Leveling Feet (y=44..45)
    c.rect(4, 44, 8, 45, kr[2])
    c.rect(23, 44, 27, 45, kr[1])

    c.outline_silhouette(kr[0], 3, 2, 28, 46)
    c.shadow_under(5, 29, 45, 46, sh)

    # Bright Glowing Showcase Top LED Strip, Selection Buttons & Digital Credit Display AFTER outline!
    c.hline(7, 18, 10, wh[6])
    c.hline(7, 17, 11, gl[6])
    for sy_b in (16, 22, 28):
        for bx in (8, 11, 14, 17):
            c.px(bx, sy_b, gr[5] if bx != 14 else rd[4])
    # Glowing green digital price readout & cyan IC card halo
    c.hline(22, 24, 13, gr[5])
    c.px(23, 22, gl[6])

    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-hal-mat (3x2 = 48x32, Class B, decal=True)
# Flat ribbed charcoal entrance doormat woven with a crisp gold campus crest border.
# ---------------------------------------------------------------------------
def make_hal_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ap = R["asphalt"]
    tm = R["tarmac"]
    sw = R["straw"]
    ch = R["cha"]

    # Flat beveled dark rubber perimeter safety lip (NO ground shadow, NO vertical thickness!)
    c.chamfer_rect(2, 3, 45, 28, 1, ap[1])
    c.rect(3, 4, 44, 27, tm[1])

    # Low-contrast horizontal ribbed charcoal scraper-carpet field (x=4..43, y=5..26)
    for y in range(5, 27):
        row_col = tm[2] if (y % 2 == 0) else tm[1]
        c.hline(4, 43, y, row_col)

    # Crisp Woven Antique-Gold Campus Crest Border & Corner Notches (x=5..42, y=5..26)
    c.frame(5, 5, 42, 26, sw[3])
    c.frame(7, 7, 40, 24, sw[2])
    for cx0, cy0 in ((6, 6), (41, 6), (6, 25), (41, 25)):
        c.px(cx0, cy0, ch[6])

    # Woven Central Gold Campus Shield Crest Emblem (x=19..28, y=10..21)
    # Shield outline
    c.hline(20, 27, 10, sw[4])
    c.vline(19, 11, 17, sw[3])
    c.vline(28, 11, 17, sw[3])
    c.line(19, 17, 23, 21, sw[3])
    c.line(28, 17, 24, 21, sw[3])
    # Shield interior field + woven gold open-book / academic bars
    c.rect(20, 11, 27, 17, ap[2])
    c.hline(21, 26, 18, ap[2])
    c.hline(22, 25, 19, ap[2])
    # Open book & torch crown woven in gold inside shield
    c.hline(21, 23, 13, ch[6])
    c.hline(24, 26, 13, sw[3])
    c.hline(21, 23, 15, sw[4])
    c.hline(24, 26, 15, sw[3])
    c.vline(23, 12, 16, sw[2])
    c.hline(22, 25, 18, sw[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-hal-lkr", 3, 3, "Class B", make_hal_lkr),
    ("mc-w01-hal-sho", 3, 2, "Class B", make_hal_sho),
    ("mc-w01-hal-fnt", 2, 2, "Class B", make_hal_fnt),
    ("mc-w01-hal-ext", 1, 2, "Class A (hang)", make_hal_ext),
    ("mc-w01-hal-umb", 2, 2, "Class B", make_hal_umb),
    ("mc-w01-hal-plt", 1, 2, "Class A", make_hal_plt),
    ("mc-w01-hal-bnc", 3, 2, "Class B", make_hal_bnc),
    ("mc-w01-hal-sgn", 1, 2, "Class A", make_hal_sgn),
    ("mc-w01-hal-vnd", 2, 3, "Class B", make_hal_vnd),
    ("mc-w01-hal-mat", 3, 2, "Class B (decal)", make_hal_mat),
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
    cell_w, cell_h = 368, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 21, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b10 Hallway Lockers & Amenities (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 32, 44, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 248
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 43, 58, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 178, 200, 255))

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
            raise ValueError(f"{item_id}: objectgen_v2 verify failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc01_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
