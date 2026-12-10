#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF01 batch sf01_b04.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b04
Title: 수경재배실·우주 농장·외계 식물 돔 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked RGBA, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane 25-45% height, detailed front elevation, top-left daylight)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to hunter-gate RGBA palette tuples."""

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

    def get_a(self, x: int, y: int) -> int:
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
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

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

    def chamfer_box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA, cut: int = 1) -> None:
        """Draw a chamfered sci-fi panel (never a blunt 90-degree rectangle)."""
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            lx = x0 + inset
            rx = x1 - inset
            if lx <= rx:
                self.hline(lx, rx, y, fill)
                self.px(lx, y, border)
                self.px(rx, y, border)
        self.hline(x0 + cut, x1 - cut, y0, border)
        self.hline(x0 + cut, x1 - cut, y1, border)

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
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

    def leaf_tuft(
        self,
        cx: int,
        cy: int,
        dark: RGBA,
        mid: RGBA,
        lit: RGBA,
        hi: RGBA | None = None,
        variant: int = 0,
    ) -> None:
        """Sculpt an asymmetric 3-5px organic leaf cluster with top-left light and lower-right shade."""
        v = variant % 4
        if v == 0:
            # 4x3 notched clover/canopy tuft
            for dx, dy in [(-1, 1), (0, 1), (1, 1), (2, 0)]:
                self.px(cx + dx, cy + dy, dark)
            for dx, dy in [(-2, 0), (-1, 0), (0, 0), (1, 0), (1, -1)]:
                self.px(cx + dx, cy + dy, mid)
            for dx, dy in [(-1, -1), (0, -1), (-2, -1)]:
                self.px(cx + dx, cy + dy, lit)
            if hi is not None:
                self.px(cx - 1, cy - 1, hi)
        elif v == 1:
            # 5x3 broad ruffled bough tuft
            for dx, dy in [(-1, 1), (0, 1), (1, 1), (2, 1), (2, 0)]:
                self.px(cx + dx, cy + dy, dark)
            for dx, dy in [(-2, 0), (-1, 0), (0, 0), (1, 0), (0, -1), (1, -1)]:
                self.px(cx + dx, cy + dy, mid)
            for dx, dy in [(-2, -1), (-1, -1), (0, -2)]:
                self.px(cx + dx, cy + dy, lit)
            if hi is not None:
                self.px(cx - 1, cy - 1, hi)
        elif v == 2:
            # 3x4 upright sprout / crown sprig
            for dx, dy in [(0, 1), (1, 1), (1, 0)]:
                self.px(cx + dx, cy + dy, dark)
            for dx, dy in [(-1, 0), (0, 0), (1, -1)]:
                self.px(cx + dx, cy + dy, mid)
            for dx, dy in [(-1, -1), (0, -1), (0, -2)]:
                self.px(cx + dx, cy + dy, lit)
            if hi is not None:
                self.px(cx, cy - 2, hi)
        else:
            # 4x3 diagonal drooping leaf cluster
            for dx, dy in [(0, 1), (1, 1), (2, 1)]:
                self.px(cx + dx, cy + dy, dark)
            for dx, dy in [(-1, 1), (-1, 0), (0, 0), (1, 0)]:
                self.px(cx + dx, cy + dy, mid)
            for dx, dy in [(-1, -1), (0, -1), (1, -1)]:
                self.px(cx + dx, cy + dy, lit)
            if hi is not None:
                self.px(cx - 1, cy - 1, hi)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w01-hyd-bed-l (4x2 = 64x32, Class A)
# White sci-fi hydroponic planter trough bathed in bright violet-white grow
# lamps with lush greens.
# ---------------------------------------------------------------------------
def make_hyd_bed_l() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    nav = R["navy"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow under pedestal feet & trough
    c.shadow_under(4, 62, 29, 30, asp[0])
    c.shadow_under(6, 61, 31, 31, asp[1])

    # Three recessed dark-titanium pedestal legs (x=5..12, x=28..35, x=51..58, y=26..29)
    for lx in (5, 28, 51):
        c.rect(lx, 26, lx + 7, 29, stl[1])
        c.rect(lx + 1, 27, lx + 6, 28, stl[3])
        c.hline(lx + 1, lx + 4, 27, stl[4])
        c.hline(lx + 2, lx + 5, 29, tel[3])  # subtle deck status strip on feet

    # Main white sci-fi hydroponic trough body (x=2..61, y=12..27)
    # 3/4 Top plane of planter trough: y=12..19 (8px deep), Front elevation: y=20..27 (8px tall)
    c.chamfer_box(2, 12, 61, 27, wht[4], stl[2], cut=2)

    # Top plane beveled white polymer collar (y=12..19)
    c.hline(4, 59, 12, stl[2])
    c.hline(3, 60, 13, wht[6])  # sunlit rear-top white bevel
    c.rect(3, 14, 60, 18, wht[5])
    c.hline(3, 60, 19, wht[6])  # crisp front rim lip highlight
    c.hline(3, 60, 20, cwh[1])  # subtle bevel transition to front apron

    # Side nutrient pipe manifold & sensor pod on left end (x=1..3, y=16..24)
    c.rect(1, 17, 2, 23, stl[2])
    c.vline(1, 18, 22, ibu[5])
    c.px(1, 19, tel[4])

    # Recessed dark hydro-cultivation bed inside top plane (x=5..58, y=14..18)
    c.rect(5, 14, 58, 18, kur[1])
    c.hline(5, 58, 14, stl[1])
    # Two transverse white/steel divider ribs creating 3 hydroponic bays
    for dx in (22, 41):
        c.rect(dx, 13, dx + 1, 19, wht[4])
        c.vline(dx, 14, 18, stl[3])
        c.px(dx + 1, 13, wht[6])

    # Nutrient water glimmer visible between plants in the 3 bays
    for wx in (7, 13, 19, 26, 33, 38, 45, 51, 56):
        c.px(wx, 18, tel[3])
        c.px(wx + 1, 17, tel[2])

    # Sculpted lush hydroponic vegetables cresting out of the 3 bays (y=10..18)
    # Bay 1 (x=6..21): ruffled emerald space-lettuce heads
    for lx, ly, v in [(8, 15, 0), (13, 14, 1), (18, 15, 3), (10, 16, 2), (16, 16, 0)]:
        c.leaf_tuft(lx, ly, grn[1], grn[3], grn[4], grn[5], variant=v)
    # Bay 2 (x=24..40): dense jade-emerald spinach & basil bathed in violet grow light
    for lx, ly, v in [(27, 14, 1), (32, 13, 2), (37, 15, 0), (29, 16, 3), (35, 16, 1)]:
        c.leaf_tuft(lx, ly, fol[1], fol[4], fol[5], fol[6], variant=v)
    # Violet-pink LED light specular flecks kissing the upper leaves
    for vx, vy in [(13, 12), (27, 12), (32, 11), (36, 13), (48, 12)]:
        c.px(vx, vy, pnk[4])
    # Bay 3 (x=43..57): dwarf hydro-greens with ripe red/amber cherry clusters
    for lx, ly, v in [(46, 15, 0), (51, 14, 1), (55, 15, 2), (48, 16, 3)]:
        c.leaf_tuft(lx, ly, fol[2], grn[3], grn[5], None, variant=v)
    for bx, by, bc in [(47, 15, red[4]), (48, 16, red[3]), (52, 15, org[4]), (56, 16, red[4])]:
        c.px(bx, by, bc)

    # Front elevation apron details (y=21..26)
    c.rect(3, 21, 60, 25, wht[4])
    c.hline(4, 59, 25, wht[2])
    c.hline(5, 58, 26, cwh[0])
    # Vertical panel seam grooves
    for sx in (22, 41):
        c.vline(sx, 21, 25, wht[1])
        c.vline(sx + 1, 21, 25, wht[5])

    # Front left: recessed nutrient level cyan glass sight-bar (x=7..19, y=22..24)
    c.rect(7, 22, 19, 24, stl[1])
    c.hline(8, 16, 23, tel[4])
    c.hline(8, 12, 23, gls[6])
    c.px(18, 23, grn[4])

    # Front center: digital grow-cycle & pH control module (x=25..38, y=22..24)
    c.rect(25, 22, 38, 24, kur[1])
    c.hline(26, 31, 23, pnk[4])  # violet spectrum bar
    c.hline(33, 35, 23, tel[5])  # EC/pH cyan readout
    c.px(37, 23, grn[5])

    # Front right: brushed titanium air-ventilation louvers (x=44..56, y=22..24)
    for vx in range(45, 56, 2):
        c.vline(vx, 22, 24, stl[2])
        c.vline(vx + 1, 22, 24, wht[5])

    # Twin slim chrome gantry arches supporting overhead LED grow-lamp bar
    # Left arch (x=4..7, y=5..15) & Right arch (x=56..59, y=5..15)
    for gx, side in [(4, -1), (57, 1)]:
        c.vline(gx, 6, 15, stl[2])
        c.vline(gx + 1, 5, 15, ibu[6] if side < 0 else ibu[5])
        c.vline(gx + 2, 6, 15, stl[3])
        # Base collar where strut meets white trough rim
        c.rect(gx, 14, gx + 2, 15, stl[4])
        c.px(gx + 1, 14, wht[6])

    # Overhead sleek 3/4 LED grow-lamp canopy bar (x=4..59, y=2..7)
    # Top 3/4 face of hood (y=2..4) + glowing violet-white LED emitter underside (y=6..7)
    c.chamfer_box(4, 2, 59, 6, wht[5], stl[2], cut=1)
    c.hline(5, 58, 3, wht[6])  # bright sunlit top face of lamp hood
    c.hline(5, 58, 4, cwh[4])
    # Heat-sink ribs along top of grow-lamp hood
    for hx in range(10, 55, 6):
        c.hline(hx, hx + 2, 3, ibu[4])
    # Underside bright violet-white grow LEDs (y=6..7)
    c.hline(6, 57, 6, nav[4])
    for lx in range(7, 56, 3):
        c.px(lx, 6, wht[6])
        c.px(lx + 1, 6, pnk[5])
        c.px(lx + 2, 6, nav[5])
        c.px(lx + 1, 7, pnk[4])
    # Subtle subtle violet light motes suspended in air under the lamp
    for mx, my in [(11, 9), (20, 8), (30, 9), (44, 8), (53, 9)]:
        c.px(mx, my, pnk[5] if mx % 2 == 0 else nav[5])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-hyd-tower (2x3 = 32x48, Class A)
# Tall cylindrical white aeroponic column sprouting tiers of crisp emerald
# lettuce and herbs.
# ---------------------------------------------------------------------------
def make_hyd_tower() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right of circular turntable dock)
    c.shadow_ellipse(17.0, 43.5, 11.5, 3.8, asp[0])
    c.shadow_ellipse(18.0, 44.2, 10.5, 3.0, asp[1])

    # 3/4 Rotating cylindrical base basin & motor turntable (y=36..45)
    c.ellipse(15.5, 42.0, 11.0, 3.8, stl[1])  # dark steel base ring
    c.ellipse(15.5, 41.2, 10.8, 3.5, stl[3])
    # Glowing cyan rotation indicator dots along base skirt
    for bx in (9, 13, 18, 22):
        c.px(bx, 43 if 12 <= bx <= 19 else 42, tel[4])
    c.px(13, 43, gls[6])

    # White nutrient catch-basin collar above turntable (y=36..41)
    c.ellipse(15.5, 39.8, 10.2, 3.4, stl[2])
    c.ellipse(15.5, 39.3, 9.5, 3.0, wht[3])
    c.ellipse(15.5, 38.3, 9.2, 2.8, wht[5])
    # Inner nutrient water moat visible in 3/4 top of basin
    c.ellipse(15.5, 38.0, 7.6, 2.0, tel[2])
    c.hline(10, 20, 38, tel[4])
    c.px(11, 38, gls[6])

    # Central cylindrical white aeroponic column shaft (x=9..22, y=6..38)
    for y in range(6, 39):
        c.px(9, y, stl[2])
        c.px(10, y, wht[4])
        c.px(11, y, wht[6])  # top-left cylindrical specular highlight band
        c.px(12, y, wht[6])
        c.px(13, y, wht[5])
        c.px(14, y, wht[5])
        c.px(15, y, wht[4])
        c.px(16, y, wht[4])
        c.px(17, y, cwh[3])
        c.px(18, y, wht[2])
        c.px(19, y, wht[1])
        c.px(20, y, cwh[0])
        c.px(21, y, stl[2])

    # Vertical narrow LED grow-light channels integrated into column (x=15)
    for y in range(9, 37):
        if y % 7 not in (0, 1):
            c.px(15, y, gls[5] if y % 2 == 0 else pnk[4])

    # 4 Stacked Rotating Pod Tiers (y=12, 19, 26, 33)
    # Each tier has brushed-steel rotation seam + angled white planting cups jutting out left, front-left, front-right, right
    tiers = [
        (12, [(6, 12, True), (11, 13, True), (18, 13, False), (23, 12, False)], 0),
        (19, [(5, 19, True), (12, 20, False), (19, 20, True), (24, 19, False)], 1),
        (26, [(5, 26, False), (11, 27, True), (18, 27, True), (24, 26, False)], 2),
        (33, [(6, 33, True), (12, 34, True), (19, 34, False), (23, 33, True)], 3),
    ]
    for ty, pods, t_idx in tiers:
        # Horizontal modular ring seam on column
        c.hline(10, 20, ty + 2, stl[3])
        c.hline(11, 16, ty + 2, ibu[5])

        for px0, py0, is_lettuce in pods:
            # Angled white cup-holder pocket (3-4px wide, 3px tall)
            is_left = px0 < 15
            cup_lit = wht[6] if is_left else wht[4]
            cup_mid = wht[4] if is_left else wht[2]
            c.rect(px0 - 1, py0, px0 + 2, py0 + 2, cup_mid)
            c.hline(px0 - 1, px0 + 1, py0, cup_lit)
            c.px(px0 - 1 if is_left else px0 + 2, py0 + 1, stl[2])
            c.hline(px0, px0 + 1, py0 + 2, stl[2])

            # Lush emerald lettuce or sage/jade herb tuft sprouting out of each pod cup
            if is_lettuce:
                c.leaf_tuft(px0, py0 - 2, grn[1], grn[3], grn[4], grn[5], variant=(t_idx + px0) % 4)
            else:
                dark_c = fol[1] if t_idx % 2 == 0 else mos[1]
                mid_c = fol[4] if t_idx % 2 == 0 else mos[3]
                lit_c = fol[5] if t_idx % 2 == 0 else mos[5]
                hi_c = fol[6] if is_left else None
                c.leaf_tuft(px0 + (1 if not is_left else 0), py0 - 2, dark_c, mid_c, lit_c, hi_c, variant=(t_idx + 1) % 4)

    # Top 3/4 Elliptical Aeroponic Cap & Mist Crown (cx=15.0, cy=6.0, rx=6.5, ry=3.0)
    c.ellipse(15.0, 6.2, 6.6, 3.0, stl[2])
    c.ellipse(15.0, 5.8, 5.8, 2.5, wht[5])
    c.ellipse(14.6, 5.5, 4.8, 2.0, wht[6])
    # Recessed glowing cyan mist-diffuser ring & central rotor hub on top plane
    c.ellipse(15.0, 5.8, 3.6, 1.4, gls[3])
    c.hline(13, 17, 5, tel[5])
    c.px(15, 6, ibu[6])
    c.px(14, 5, wht[6])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-hyd-dome (3x3 = 48x48, Class A)
# Hemispherical glass botanical pod housing glowing cyan alien fern fronds on
# dark soil.
# ---------------------------------------------------------------------------
def make_hyd_dome() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    nav = R["navy"]
    sol = R["soil"]
    fol = R["foliage"]
    org = R["orange"]
    asp = R["asphalt"]

    cx, base_cy = 23.5, 31.0

    # Soft bottom-right ground contact shadow
    c.shadow_ellipse(25.0, 41.5, 19.5, 5.2, asp[0])
    c.shadow_ellipse(26.0, 42.2, 18.0, 4.4, asp[1])

    # Heavy 3/4 cylindrical white-and-titanium containment pedestal (y=29..44)
    # Lower dark-titanium armored skirt (y=36..44)
    for y in range(34, 44):
        ry = 6.2
        rx = 18.5 if y < 41 else 17.5
        c.ellipse(cx, y - 1.5, rx, ry - 1.2, stl[1] if y >= 41 else stl[2])

    # White sculpted outer containment ring (y=31..40)
    for x in range(5, 43):
        dx = (x - cx) / 18.5
        if abs(dx) <= 1.0:
            y_front = int(round(33.5 + 6.2 * (1.0 - dx * dx) ** 0.5))
            # Left sunlit -> center white -> right shaded cylindrical ramp
            if dx < -0.45:
                wall_c = wht[6]
                low_c = wht[4]
            elif dx < 0.15:
                wall_c = wht[5]
                low_c = wht[3]
            elif dx < 0.6:
                wall_c = cwh[3]
                low_c = wht[1]
            else:
                wall_c = wht[1]
                low_c = stl[2]
            if abs(dx) > 0.92:
                wall_c = stl[2]
                low_c = stl[1]
            c.vline(x, y_front - 5, y_front - 2, wall_c)
            c.vline(x, y_front - 1, y_front + 1, low_c)
            c.px(x, y_front + 2, stl[1])

    # Side brass/steel gas-exchange pressure valves on left & right of pedestal
    c.rect(4, 34, 6, 37, stl[3])
    c.px(4, 35, org[4])
    c.rect(41, 34, 43, 37, stl[1])
    c.px(43, 35, tel[3])

    # Front environmental control bay inset (x=18..29, y=38..43)
    c.chamfer_box(18, 38, 29, 43, kur[1], stl[2], cut=1)
    c.hline(20, 24, 40, tel[5])  # glowing cyan bio-atmosphere readout
    c.hline(20, 23, 41, gls[4])
    c.px(26, 40, org[4])  # amber quarantine seal LED
    c.px(27, 40, tel[4])

    # Hemispherical dark glass interior volume (cx=23.5, cy=30.0, R_x=17.5, R_y=24.0 -> apex y=6)
    for y in range(6, 33):
        for x in range(6, 42):
            dx = (x - cx) / 17.5
            dy = (y - 30.5) / 24.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Subtle radial atmospheric depth inside pressurized xeno-dome
                if r2 > 0.86:
                    c.px(x, y, gls[3] if dx < 0.2 else gls[2])
                elif r2 > 0.72:
                    c.px(x, y, gls[1])
                else:
                    c.px(x, y, gls[0])

    # 3/4 Elliptical Dark Alien Soil Terrarium Bed inside the dome base (cx=23.5, cy=30.5, rx=16.5, ry=5.5)
    c.ellipse(cx, 30.8, 16.5, 5.4, sol[0])
    c.ellipse(cx - 0.5, 30.5, 15.0, 4.6, sol[1])
    c.ellipse(cx - 1.5, 30.2, 11.5, 3.4, sol[2])
    # Organic soil clods, dark xeno-moss & magenta crystal nodules on the soil bed
    for sx, sy, sc in [
        (12, 30, sol[3]), (15, 32, fol[0]), (16, 31, fol[1]), (20, 33, sol[3]),
        (28, 32, fol[0]), (31, 31, sol[2]), (34, 30, sol[1]),
        (14, 29, pnk[2]), (15, 29, pnk[4]), (32, 30, pnk[3]), (33, 29, nav[4]),
        (22, 32, tel[1]), (25, 33, tel[2]),
    ]:
        c.px(sx, sy, sc)

    # Glowing Cyan Alien Fern Fronds unfurling from the center of the dark soil!
    # Center tall curled fiddlehead frond (x=23..26, rising from y=30 up to y=12)
    c.line(23, 30, 23, 18, tel[2])
    c.line(24, 30, 24, 15, tel[4])
    c.line(24, 15, 26, 13, tel[5])
    c.px(27, 13, gls[6])
    c.px(27, 14, tel[5])
    c.px(26, 15, wht[6])  # glowing curled fiddlehead spore core!
    # Bilateral glowing cyan pinnae (fern leaflets) along center frond
    for fy, span in [(27, 4), (24, 5), (21, 4), (18, 3), (16, 2)]:
        c.hline(23 - span, 23, fy, tel[3])
        c.hline(24, 24 + span, fy, tel[4])
        c.px(23 - span, fy - 1, tel[5])
        c.px(24 + span, fy - 1, gls[6])

    # Left arching bioluminescent fern frond (x=11..21, y=18..30)
    c.line(21, 30, 16, 23, tel[3])
    c.line(16, 23, 12, 19, tel[4])
    c.px(11, 19, gls[6])
    c.px(11, 20, tel[5])
    c.px(12, 21, pnk[4])  # xeno-spore tip glow
    for lx, ly in [(18, 26), (16, 25), (14, 23), (17, 22), (15, 20)]:
        c.px(lx, ly, tel[5])
        c.px(lx - 1, ly + 1, tel[3])

    # Right arching bioluminescent fern frond (x=26..36, y=19..30)
    c.line(26, 30, 31, 24, tel[2])
    c.line(31, 24, 35, 20, tel[4])
    c.px(36, 20, tel[5])
    c.px(36, 21, gls[6])
    c.px(35, 22, pnk[4])
    for rx_p, ry_p in [(29, 27), (31, 26), (33, 24), (30, 22), (33, 21)]:
        c.px(rx_p, ry_p, tel[4])
        c.px(rx_p + 1, ry_p - 1, tel[5])

    # Floating bioluminescent spore motes inside the glass hemisphere
    for mx, my, mc in [(16, 15, tel[5]), (20, 12, gls[6]), (30, 15, tel[4]), (28, 18, pnk[4])]:
        c.px(mx, my, mc)

    # Glass Dome Rim Collar (3/4 steel gasket ring where glass meets pedestal at y=28..36)
    for deg_x in range(6, 42):
        dx = (deg_x - cx) / 17.8
        if abs(dx) <= 1.0:
            yf = int(round(30.8 + 5.6 * (1.0 - dx * dx) ** 0.5))
            c.px(deg_x, yf, ibu[6] if dx < 0 else stl[4])
            c.px(deg_x, yf + 1, stl[2])

    # Curved 3/4 Structural Glass Arch Rib & Specular Reflections over the Dome
    for y in range(7, 31):
        dy = (y - 30.5) / 24.5
        rem = max(0.0, 1.0 - dy * dy) ** 0.5
        xl = int(round(cx - 17.5 * rem))
        xr = int(round(cx + 17.5 * rem))
        # Outer dark-ramp glass/steel silhouette edge (never black!)
        c.px(xl, y, stl[2] if y > 14 else stl[3])
        c.px(xr, y, stl[1] if y > 14 else stl[2])
        # Crisp top-left curved specular highlight arc inside glass wall
        if 10 <= y <= 24:
            hx = xl + 3
            c.px(hx, y, wht[6] if y <= 18 else gls[6])
            c.px(hx + 1, y, gls[5])
        # Secondary faint right-side rim reflection
        if 13 <= y <= 25:
            c.px(xr - 2, y, gls[3])

    # Top 3/4 Atmospheric Crown Cap & Sensor Ring at Dome Apex (cx=23.5, cy=6.5, rx=5.5, ry=2.2)
    c.ellipse(cx, 6.8, 5.8, 2.3, stl[2])
    c.ellipse(cx, 6.3, 5.0, 1.8, wht[5])
    c.hline(20, 26, 5, wht[6])
    c.hline(21, 26, 6, tel[5])  # glowing cyan apex ring
    c.px(23, 6, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-hyd-tank (2x2 = 32x32, Class A)
# Metal-framed clear reservoir bubbling with pale-green hydroponic nutrient
# water and pipes.
# ---------------------------------------------------------------------------
def make_hyd_tank() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    mid = R["midori"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.shadow_under(5, 30, 29, 30, asp[0])
    c.shadow_under(7, 29, 31, 31, asp[1])

    # Right-side external circulation pipe manifold & pump housing (x=24..29, y=7..28)
    # Top pipe elbow feeding into tank header (x=21..27, y=6..9)
    c.rect(21, 6, 27, 8, stl[2])
    c.hline(21, 26, 7, ibu[5])
    # Vertical stainless circulation pipe (x=25..28, y=8..27)
    c.rect(25, 8, 28, 27, stl[1])
    c.vline(26, 8, 26, ibu[5])
    c.vline(27, 8, 26, stl[3])
    # Pipe flange collars & compact lower pump block
    for fy in (11, 18):
        c.hline(24, 29, fy, stl[4])
        c.hline(24, 29, fy + 1, stl[1])
    c.rect(24, 22, 29, 27, kur[2])
    c.rect(25, 23, 28, 26, stl[3])
    c.px(27, 24, grn[4])  # pump active LED

    # Main Metal-Framed Reservoir Body (x=3..24, y=3..29)
    # 3/4 Top Plane: y=3..10 (8px deep = 30% of height), Glass Chamber: y=11..23, Base Manifold: y=24..29
    c.chamfer_box(3, 3, 24, 10, stl[5], stl[1], cut=2)
    c.hline(5, 22, 4, ibu[7])  # bright top-left brushed metal bevel
    c.rect(5, 5, 22, 8, stl[4])
    c.hline(4, 23, 9, ibu[6])  # front top lip highlight
    c.hline(4, 23, 10, stl[1])

    # Bolted circular inspection hatch on top plane (cx=12.0, cy=6.5, rx=4.5, ry=2.0)
    c.ellipse(12.0, 6.5, 4.6, 2.0, stl[2])
    c.ellipse(12.0, 6.2, 3.8, 1.5, ibu[6])
    c.px(9, 6, stl[1])
    c.px(15, 6, stl[1])
    # Analog pressure gauge on right side of top header (x=18..20, y=5..7)
    c.rect(18, 5, 20, 7, kur[1])
    c.px(19, 6, wht[6])
    c.px(20, 5, red[4])

    # Clear Glass Nutrient Chamber (x=4..23, y=11..23) framed by heavy corner steel pillars
    c.rect(4, 11, 23, 23, gls[1])  # upper head-space air gap behind glass

    # 3/4 Pale-green nutrient liquid meniscus surface visible at y=12..14!
    c.rect(6, 13, 21, 23, grn[2])  # deep emerald-green nutrient body
    c.hline(7, 20, 12, mid[6])  # rear liquid meniscus rim
    c.hline(6, 21, 13, grn[5])  # bright pale-green top liquid surface plane!
    c.hline(7, 20, 14, tel[5])  # front meniscus glow

    # Luminous nutrient water shading (brighter top-left, richer teal-green bottom-right)
    c.rect(6, 15, 13, 21, grn[3])
    c.rect(7, 15, 11, 19, tel[4])
    c.rect(15, 17, 21, 23, grn[1])
    c.hline(6, 21, 23, tel[1])

    # Submerged vertical aerator diffuser rod inside tank (x=14..15, y=11..22)
    c.vline(14, 11, 22, tel[2])
    c.vline(15, 11, 22, stl[3])

    # Rising aeration bubbles & crisp diagonal glass specular reflection
    for bx, by, bc in [
        (10, 21, grn[5]), (11, 19, mid[7]), (9, 17, wht[6]), (12, 16, grn[5]),
        (16, 21, tel[5]), (17, 18, grn[5]), (16, 15, wht[6]), (19, 20, mid[6]),
    ]:
        c.px(bx, by, bc)
    # Crisp glass reflection streak on left front pane
    c.vline(7, 12, 21, wht[6])
    c.vline(8, 15, 22, gls[6])

    # Heavy vertical steel corner mullions framing the glass (x=4..5 and x=22..23)
    c.vline(4, 10, 24, stl[1])
    c.vline(5, 11, 23, ibu[6])  # sunlit left steel frame
    c.vline(22, 11, 23, stl[3])
    c.vline(23, 10, 24, stl[1])
    # Graduated volume tick marks etched on right glass edge
    for ty in (14, 17, 20):
        c.hline(20, 21, ty, gls[6])

    # Lower Steel Manifold Base & Drain Valve Wheel (x=3..24, y=24..29)
    c.rect(3, 24, 24, 28, stl[2])
    c.hline(4, 23, 24, ibu[5])
    c.rect(4, 25, 23, 27, stl[3])
    # Corner armored feet (x=3..6, x=21..24, y=28..29)
    c.rect(3, 28, 7, 29, stl[1])
    c.hline(4, 6, 28, stl[4])
    c.rect(20, 28, 24, 29, stl[1])
    c.hline(21, 23, 28, stl[3])

    # Front orange shutoff valve wheel (x=9..12, y=25..28) & digital EC sensor (x=15..19, y=25..27)
    c.rect(9, 25, 12, 28, org[1])
    c.px(10, 25, org[5])
    c.px(11, 25, org[4])
    c.px(9, 26, org[4])
    c.px(12, 26, org[3])
    c.px(10, 27, org[3])
    c.rect(15, 25, 20, 27, kur[1])
    c.hline(16, 18, 26, tel[5])
    c.px(19, 26, grn[5])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-hyd-tree (3x4 = 48x64, Class B)
# Clean hexagonal white sci-fi planter supporting a lush green oxygen-producing
# park tree.
# STRICT RULE: Sculpt multi-lobed overlapping 2-5px leaf tuft clusters
# (never smooth lollipop oval).
# ---------------------------------------------------------------------------
def make_hyd_tree() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    sol = R["soil"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow under hexagonal planter
    c.shadow_ellipse(25.5, 59.5, 16.5, 3.8, asp[0])
    c.shadow_ellipse(26.5, 60.2, 15.0, 3.0, asp[1])

    # -----------------------------------------------------------------------
    # A. Clean 3/4 Hexagonal White-and-Glass Sci-Fi Planter (x=8..39, y=43..61)
    # -----------------------------------------------------------------------
    # Top 3/4 hexagonal plane (y=43..50, 8px deep):
    # Hex vertices: back-left (15,43), back-right (32,43), mid-left (8,47),
    # mid-right (39,47), front-left (15,50), front-right (32,50).
    hex_spans = {
        43: (15, 32),
        44: (13, 34),
        45: (11, 36),
        46: (9, 38),
        47: (8, 39),
        48: (10, 37),
        49: (12, 35),
        50: (15, 32),
    }
    for y, (xl, xr) in hex_spans.items():
        c.hline(xl, xr, y, wht[5] if y <= 47 else wht[6])
        c.px(xl, y, stl[2])
        c.px(xr, y, stl[2])
    c.hline(15, 32, 43, stl[2])
    c.hline(14, 33, 44, wht[6])  # sunlit back-top bevel

    # Inner hexagonal soil & glowing cyan O2 diffuser ring (y=45..49)
    inner_spans = {
        45: (14, 33),
        46: (12, 35),
        47: (11, 36),
        48: (13, 34),
        49: (16, 31),
    }
    for y, (xl, xr) in inner_spans.items():
        # Glowing cyan O2 bio-ring along inner rim
        c.hline(xl, xr, y, tel[4] if y <= 47 else gls[5])
        if xl + 2 <= xr - 2 and 45 <= y <= 48:
            c.hline(xl + 2, xr - 2, y, sol[1] if y < 48 else sol[2])
    # Moss pads & dark aerated soil texture around root flare
    for mx, my, mc in [
        (15, 46, mos[3]), (16, 47, mos[4]), (17, 46, fol[3]), (19, 48, sol[3]),
        (28, 48, mos[2]), (30, 47, mos[3]), (31, 46, fol[2]), (27, 46, sol[0]),
    ]:
        c.px(mx, my, mc)

    # Three visible 3/4 vertical hexagonal facets (y=48..60):
    # 1) Left sunlit angled facet (x=8..14)
    for x in range(8, 15):
        t = x - 8  # 0..6
        yt = 47 + (t + 1) // 2
        yb = 57 + (t + 1) // 2
        c.vline(x, yt, yb - 1, wht[5])
        c.px(x, yt, wht[6])
        c.px(x, yb - 1, stl[2])
        c.px(x, yb, stl[1])  # recessed titanium plinth
    # Illuminated cyan glass root-mist window in left facet (x=10..13, y=51..55)
    for x in range(10, 14):
        yo = (x - 10) // 2
        c.vline(x, 51 + yo, 55 + yo, gls[4])
        c.px(x, 52 + yo, tel[5] if x < 12 else gls[5])
    c.px(10, 51, wht[6])

    # 2) Center front facet (x=15..32, y=51..61)
    c.rect(15, 51, 32, 59, wht[4])
    c.hline(15, 32, 51, cwh[2])  # crisp overhang lip under front rim
    c.vline(15, 50, 60, stl[3])  # left hex corner seam
    c.vline(32, 50, 60, stl[2])  # right hex corner seam
    c.hline(16, 31, 59, stl[2])
    c.rect(15, 60, 32, 61, stl[1])  # recessed dark titanium plinth base
    c.hline(19, 28, 60, tel[3])  # subtle deck O2 status glow strip

    # Center facet wide illuminated botanical glass window (x=18..29, y=53..57)
    c.rect(17, 52, 30, 58, stl[2])
    c.rect(18, 53, 29, 57, gls[2])
    c.hline(18, 25, 53, gls[5])
    c.hline(19, 27, 55, tel[4])
    c.px(19, 54, wht[6])
    c.px(22, 56, tel[5])
    c.px(25, 54, grn[4])
    c.px(28, 56, grn[5])

    # 3) Right shaded angled facet (x=33..39)
    for x in range(33, 40):
        t = 39 - x  # 6..0
        yt = 47 + (t + 1) // 2
        yb = 57 + (t + 1) // 2
        c.vline(x, yt, yb - 1, wht[2] if x < 38 else cwh[0])
        c.px(x, yb - 1, stl[1])
        c.px(x, yb, stl[0])
    # Shaded cyan glass window in right facet (x=34..37)
    for x in range(34, 38):
        yo = (37 - x) // 2
        c.vline(x, 51 + yo, 55 + yo, gls[2])
        c.px(x, 53 + yo, tel[3])
    c.vline(39, 47, 57, stl[1])
    c.vline(8, 47, 57, stl[2])

    # -----------------------------------------------------------------------
    # B. Sculpted Organic Branching Hardwood Trunk (y=25..47)
    # -----------------------------------------------------------------------
    # Root flare anchored in soil at (20..27, 45..47)
    c.hline(19, 28, 47, wod[2])
    c.hline(20, 24, 47, ced[3])
    c.rect(21, 35, 26, 46, wod[2])
    # Bark vertical lighting & grain (sunlit left bark, dark right crevice)
    c.vline(20, 43, 46, ced[3])
    c.vline(21, 35, 46, ced[4])
    c.vline(22, 34, 46, ced[5])
    c.vline(23, 35, 46, wod[3])
    c.vline(24, 36, 46, wod[2])
    c.vline(25, 35, 46, wod[1])
    c.vline(26, 38, 46, wod[0])
    c.px(23, 41, wod[1])  # bark knot

    # Three diverging upper boughs visible through canopy gaps!
    # Left bough -> (14, 27)
    c.line(21, 36, 15, 29, ced[4])
    c.line(22, 37, 16, 30, wod[3])
    c.line(22, 38, 16, 31, wod[1])
    # Center bough -> (24, 24)
    c.line(23, 35, 23, 24, ced[3])
    c.line(24, 35, 24, 24, wod[1])
    # Right bough -> (33, 29)
    c.line(25, 36, 32, 30, wod[3])
    c.line(26, 37, 33, 31, wod[1])

    # -----------------------------------------------------------------------
    # C. Multi-Lobed Canopy of Overlapping 2-5px Leaf Tuft Clusters (y=3..36)
    # Built back-to-front across 6 distinct bough lobes — NEVER an oval!
    # -----------------------------------------------------------------------
    # Layer 1: Deep inner/underside foliage shadow caves & irregular lower fringe
    shadow_tufts = [
        (11, 31, 0), (15, 32, 1), (9, 28, 3), (7, 25, 0),
        (22, 30, 1), (26, 31, 3), (31, 33, 0), (36, 32, 1), (39, 29, 3),
        (19, 24, 0), (28, 24, 1), (24, 19, 2), (15, 19, 0), (33, 19, 1),
    ]
    for tx, ty, tv in shadow_tufts:
        c.leaf_tuft(tx, ty, fol[0], fol[1], fol[2], None, variant=tv)

    # Layer 2: Lower-right shaded bough lobe (x=28..43, y=21..34) — distinct drooping notch
    lr_tufts = [
        (30, 31, 1), (35, 31, 0), (39, 28, 3), (41, 26, 2),
        (33, 28, 0), (37, 25, 1), (40, 23, 0), (31, 25, 2), (35, 22, 3),
    ]
    for tx, ty, tv in lr_tufts:
        c.leaf_tuft(tx, ty, fol[0], fol[2], fol[3], fol[4] if ty < 25 else None, variant=tv)

    # Layer 3: Lower-left overhanging bough lobe (x=5..19, y=19..33) — asymmetric jutting sprigs
    ll_tufts = [
        (13, 31, 3), (9, 29, 0), (6, 26, 1), (7, 22, 2),
        (11, 26, 1), (15, 28, 0), (12, 22, 3), (16, 24, 2),
    ]
    for tx, ty, tv in ll_tufts:
        c.leaf_tuft(tx, ty, fol[1], fol[3], fol[4], fol[5] if tx <= 11 else None, variant=tv)

    # Deliberate dark bough-separation clefts between lower and upper lobes
    for cx_p, cy_p in [(18, 25), (19, 26), (27, 25), (28, 26), (29, 25), (34, 20), (35, 21)]:
        c.px(cx_p, cy_p, fol[0])

    # Layer 4: Mid-right bough mass (x=25..41, y=11..22)
    mr_tufts = [
        (28, 21, 0), (33, 19, 1), (38, 18, 2), (39, 15, 3),
        (30, 17, 2), (35, 15, 0), (32, 13, 1), (27, 15, 3),
    ]
    for tx, ty, tv in mr_tufts:
        c.leaf_tuft(tx, ty, fol[1], fol[3], fol[4], fol[5] if ty <= 15 else None, variant=tv)

    # Layer 5: Mid-left sunlit bough mass (x=6..24, y=10..22)
    ml_tufts = [
        (9, 18, 1), (7, 15, 2), (11, 14, 0), (15, 18, 3),
        (19, 20, 1), (22, 18, 0), (15, 14, 1), (20, 15, 2), (10, 11, 3),
    ]
    for tx, ty, tv in ml_tufts:
        c.leaf_tuft(tx, ty, fol[2], fol[4], fol[5], fol[6] if tx <= 15 else grn[4], variant=tv)

    # Layer 6: Upper crown & top-left sunlit oxygen-leaf crest (x=12..34, y=4..13)
    crown_tufts = [
        (29, 10, 0), (32, 11, 3), (25, 11, 1), (22, 12, 0),
        (14, 10, 1), (18, 10, 2), (25, 8, 3), (29, 8, 2),
        (16, 7, 0), (21, 7, 1), (24, 6, 2), (19, 5, 2),
    ]
    for tx, ty, tv in crown_tufts:
        c.leaf_tuft(tx, ty, fol[2], fol[4], fol[5], fol[6], variant=tv)

    # Individual sculpted 2-3px outer leaf sprigs breaking the contour organically
    sprigs = [
        # Top notched leaf tips
        [(18, 3, fol[6]), (19, 3, grn[5]), (17, 4, fol[5])],
        [(23, 3, fol[5]), (24, 4, grn[4]), (25, 4, fol[4])],
        [(13, 6, fol[6]), (12, 7, fol[5]), (13, 7, grn[5])],
        [(31, 6, fol[4]), (32, 7, fol[3])],
        # Left ragged leaf tips
        [(4, 15, fol[5]), (5, 16, fol[4])],
        [(3, 25, fol[4]), (4, 26, fol[3]), (4, 27, fol[1])],
        [(8, 32, fol[2]), (9, 32, fol[1])],
        # Right ragged leaf tips
        [(42, 16, fol[3]), (41, 17, fol[2])],
        [(43, 25, fol[3]), (44, 26, fol[2]), (43, 27, fol[1])],
        [(37, 33, fol[1]), (36, 34, fol[0])],
        # Sunlit emerald accents across upper-left boughs
        [(14, 12, grn[5]), (15, 12, fol[6]), (20, 9, grn[5]), (10, 16, grn[4])],
    ]
    for sp in sprigs:
        for sx, sy, sc in sp:
            c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-hyd-seed (2x3 = 32x48, Class A)
# Brushed aluminum botanical seed bank freezer with backlit cyan specimen
# drawers.
# ---------------------------------------------------------------------------
def make_hyd_seed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    fol = R["foliage"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.shadow_under(5, 30, 44, 46, asp[0])
    c.shadow_under(7, 29, 47, 47, asp[1])

    # Leveling feet under cryo-cabinet (x=5..8, x=23..26, y=44..45)
    c.rect(5, 44, 8, 45, stl[1])
    c.px(6, 44, ibu[5])
    c.rect(23, 44, 26, 45, stl[1])
    c.px(24, 44, stl[3])

    # Main Brushed-Aluminum Cryo Vault Body (x=3..28, y=3..44)
    # 3/4 Top Plane: y=3..14 (12px deep = 28.5% of 42px height!), Front Elevation: y=15..44
    c.chamfer_box(3, 3, 28, 44, ibu[4], stl[1], cut=2)

    # Top 3/4 Brushed Aluminum Header Plane (y=3..14)
    c.hline(5, 26, 3, stl[2])
    c.hline(4, 27, 4, ibu[7])  # crisp top-left highlight
    c.rect(4, 5, 27, 13, ibu[6])
    c.rect(17, 5, 27, 13, ibu[5])  # subtle lateral brushed-metal falloff
    c.hline(4, 27, 14, wht[6])  # bright front bevel lip
    c.hline(4, 27, 15, stl[2])  # overhang seam

    # Recessed Cryogenic Exhaust Louver & Frost Pipe on Top Plane
    c.rect(6, 6, 17, 11, stl[2])
    for ly in (7, 9, 11):
        c.hline(7, 16, ly, kur[1])
        c.hline(7, 16, ly - 1, ibu[5])
    # Top-right cryo-telemetry module & frosted coolant line
    c.rect(19, 6, 25, 11, stl[3])
    c.rect(20, 7, 24, 9, kur[1])
    c.hline(21, 23, 8, tel[5])
    c.px(20, 10, grn[5])
    c.px(24, 10, blu[5])

    # Front Elevation Frame & Side Chamfered Pilasters (y=16..43)
    c.rect(4, 16, 27, 43, ibu[4])
    c.vline(4, 16, 42, ibu[6])  # sunlit left pilaster
    c.vline(5, 16, 42, ibu[5])
    c.vline(26, 16, 42, ibu[2])  # shaded right pilaster
    c.vline(27, 16, 42, stl[2])

    # Upper Header Status Strip (x=6..25, y=16..18)
    c.rect(6, 16, 25, 18, kur[1])
    c.hline(7, 12, 17, blu[5])  # -80C CRYO LED bar
    c.px(14, 17, wht[6])
    c.px(22, 17, grn[5])  # bio-seed icon LED
    c.px(24, 17, tel[5])

    # 2 Columns x 4 Rows of Backlit Cyan Cryo-Specimen Drawers (x=6..25, y=20..38)
    # Col L: x=6..15, Col R: x=16..25; Rows at y=20..23, 25..28, 30..33, 35..38
    drawer_rows = [20, 25, 30, 35]
    for r_idx, dy in enumerate(drawer_rows):
        for c_idx, dx in enumerate((6, 16)):
            is_open = r_idx == 1 and c_idx == 0  # Row 2 left drawer slightly pulled out in 3/4!
            if is_open:
                # Recessed dark cavity behind pulled-out drawer
                c.rect(dx, dy, dx + 9, dy + 3, kur[0])
                # Exposed top tray of open drawer showing glowing seed vial ampoules!
                c.rect(dx - 1, dy, dx + 8, dy + 1, tel[3])
                for vx in (dx, dx + 2, dx + 4, dx + 6):
                    c.px(vx, dy, wht[6])
                    c.px(vx + 1, dy, grn[5])
                # Shifted drawer face 1px down-left in 3/4 projection
                c.rect(dx - 1, dy + 1, dx + 8, dy + 4, ibu[5])
                c.hline(dx, dx + 7, dy + 2, gls[6])
                c.hline(dx + 1, dx + 6, dy + 3, tel[5])
                c.hline(dx + 2, dx + 5, dy + 4, stl[2])
            else:
                # Drawer bezel
                c.rect(dx, dy, dx + 9, dy + 3, stl[2])
                c.hline(dx, dx + 8, dy, ibu[6])
                # Backlit cyan glass specimen window showing tiny green seed capsules inside
                c.rect(dx + 1, dy + 1, dx + 8, dy + 2, gls[4] if c_idx == 0 else gls[3])
                c.hline(dx + 1, dx + 7, dy + 1, gls[6] if c_idx == 0 else tel[4])
                # Tiny seed-vial silhouettes inside backlit drawer
                c.px(dx + 2, dy + 2, fol[4])
                c.px(dx + 4, dy + 2, grn[4])
                c.px(dx + 6, dy + 2, tel[5])
                # Brushed chrome pull handle
                c.hline(dx + 3, dx + 6, dy + 3, ibu[7])

    # Lower Cryo-Compressor Vent Base (x=6..25, y=40..43)
    c.rect(6, 40, 25, 42, kur[1])
    for vx in range(8, 22, 2):
        c.vline(vx, 40, 42, stl[3])
    c.px(23, 41, org[4])  # defrost standby LED
    c.px(24, 41, blu[5])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-hyd-bot (2x2 = 32x32, Class A)
# Compact charging pad holding a small white spherical greenhouse tending drone.
# ---------------------------------------------------------------------------
def make_hyd_bot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow under octagonal charging pad
    c.shadow_under(5, 29, 28, 29, asp[0])
    c.shadow_under(7, 28, 30, 30, asp[1])

    # Rear Water-Refill & Telemetry Docking Mast (x=21..27, y=7..20)
    c.rect(22, 9, 26, 20, stl[2])
    c.vline(23, 9, 19, ibu[5])
    c.vline(25, 9, 19, stl[1])
    # Mast top 3/4 cap & blinking green beacon antenna
    c.rect(21, 7, 27, 9, ibu[6])
    c.hline(21, 27, 9, stl[2])
    c.vline(25, 4, 6, stl[4])
    c.px(25, 3, grn[5])  # antenna beacon tip
    # Blue nutrient-water feed hose curving from mast to pad
    c.vline(27, 13, 20, tel[3])
    c.px(27, 15, gls[6])

    # 3/4 Low-Profile Octagonal Charging Pad (x=3..28, y=18..28)
    # Top plane: y=18..25 (8px deep), Front beveled apron: y=26..28
    c.chamfer_box(3, 18, 28, 28, stl[3], stl[1], cut=3)
    # Top plane of charging pad (y=19..25)
    for y in range(19, 26):
        dy = min(y - 18, 26 - y)
        ins = max(1, 3 - dy)
        c.hline(3 + ins, 28 - ins, y, stl[4] if y < 23 else ibu[5])
    # Glowing cyan inductive charging ring on pad top surface (cx=14.0, cy=22.0, rx=7.2, ry=2.4)
    c.ellipse(14.0, 22.0, 7.2, 2.4, kur[1])
    c.ellipse(14.0, 22.0, 6.2, 1.9, tel[4])
    c.ellipse(14.0, 22.0, 4.5, 1.2, kur[2])
    c.px(9, 22, gls[6])
    c.px(19, 22, gls[6])

    # Front beveled apron of charging pad (y=26..28)
    c.hline(6, 25, 26, ibu[6])  # crisp front rim bevel
    c.hline(6, 25, 27, kur[2])
    # Front status LEDs on charging pad
    c.hline(10, 14, 27, tel[5])
    c.px(17, 27, grn[5])
    c.px(19, 27, grn[4])
    c.px(22, 27, org[4])

    # Hovering/Docked Shadow directly under the spherical drone on the pad
    c.ellipse(14.0, 21.5, 5.0, 1.4, kur[0])

    # Small White Spherical Greenhouse Tending Drone (cx=14.0, cy=13.0, rx=7.2, ry=6.8)
    # Left micro-watering spray nozzle arm (x=4..7, y=13..16)
    c.rect(4, 14, 7, 15, stl[3])
    c.px(3, 14, ibu[6])  # brass/chrome mist nozzle tip
    c.px(2, 13, gls[6])  # tiny water mist droplet
    c.px(2, 15, tel[5])

    # Right micro-leaf sensor / pruning claw arm (x=21..23, y=13..16)
    c.rect(21, 14, 23, 15, stl[2])
    c.px(23, 13, ibu[5])
    c.px(23, 16, stl[4])

    # Spherical white chassis with true 3D top-left illumination & material dark-ramp outline
    for y in range(6, 21):
        for x in range(7, 22):
            dx = (x - 14.0) / 7.2
            dy = (y - 13.0) / 6.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.80:
                    col = stl[2] if (dx + dy) < 0.2 else stl[1]
                else:
                    # Smooth spherical lighting vector from top-left (-0.45, -0.45)
                    ld = (dx + 0.45) ** 2 + (dy + 0.45) ** 2
                    if ld < 0.22:
                        col = wht[6]
                    elif ld < 0.65:
                        col = wht[5]
                    elif ld < 1.25:
                        col = wht[4]
                    elif ld < 1.95:
                        col = cwh[2]
                    else:
                        col = wht[1]
                c.px(x, y, col)

    # Top botanical leaf-emblem hatch & emerald status jewel on drone crown
    c.hline(12, 16, 7, wht[6])
    c.hline(13, 15, 8, grn[4])
    c.px(14, 8, grn[5])

    # Equatorial titanium trim seam & dark glass optical visor faceplate (x=10..18, y=11..16)
    c.hline(8, 20, 14, stl[3])
    c.chamfer_box(10, 11, 18, 16, gls[0], stl[1], cut=1)
    c.hline(11, 16, 11, gls[2])
    # Friendly glowing cyan optical scanner eye + green plant-health laser dot
    c.rect(12, 13, 14, 14, tel[5])
    c.px(12, 13, wht[6])
    c.px(16, 13, grn[5])  # botanical chlorophyll sensor
    c.px(16, 14, tel[4])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-hyd-bench (3x2 = 48x32, Class A)
# Steel greenhouse lab table with potted seedlings, grow-light probe, and
# harvest baskets.
# ---------------------------------------------------------------------------
def make_hyd_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    sol = R["soil"]
    ced = R["cedar"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow under legs & lower rack (open center gap preserved!)
    c.shadow_under(4, 45, 28, 30, asp[0])
    c.shadow_under(6, 44, 31, 31, asp[1])

    # Rear table legs visible in 3/4 depth (x=7..8, x=39..40, y=18..26)
    c.rect(7, 18, 8, 26, stl[1])
    c.rect(39, 18, 40, 26, stl[1])

    # Lower slatted steel storage shelf under table (x=6..41, y=22..26)
    c.rect(6, 22, 41, 25, stl[2])
    c.hline(6, 41, 22, stl[4])
    for sx in range(8, 40, 3):
        c.hline(sx, sx + 1, 23, ibu[4])
        c.px(sx + 2, 23, kur[1])
    c.hline(6, 41, 25, stl[1])

    # Items stored on lower shelf: green nutrient jug (x=10..14, y=18..23) & spare tray (x=28..36, y=20..23)
    c.rect(10, 19, 14, 23, tel[3])
    c.vline(11, 19, 22, tel[5])
    c.hline(11, 13, 18, wht[5])
    c.rect(27, 20, 36, 23, cha[3])
    c.hline(28, 35, 20, cha[5])

    # Front brushed-steel square legs (x=4..6, x=41..43, y=17..29)
    for lx in (4, 41):
        c.rect(lx, 17, lx + 2, 29, stl[1])
        c.vline(lx + 1, 17, 28, ibu[5] if lx < 20 else stl[4])
        c.hline(lx, lx + 2, 29, ibu[6])  # stainless rubber-pad foot

    # 3/4 Brushed Stainless-Steel Greenhouse Tabletop (x=2..45, y=7..18)
    # Visible top plane: y=7..15 (9px deep), Front apron rail: y=16..18
    c.chamfer_box(2, 7, 45, 17, ibu[5], stl[1], cut=1)
    c.hline(3, 44, 8, ibu[7])  # crisp sunlit rear bevel
    c.rect(3, 9, 44, 14, ibu[6])
    c.rect(26, 9, 44, 14, ibu[5])  # gentle top-left to right metal shading
    # Recessed perforated drainage grid inset in left half of tabletop (x=5..21, y=9..14)
    c.rect(5, 9, 21, 14, stl[4])
    for gx in range(6, 21, 2):
        c.px(gx, 13, stl[2])
    c.hline(3, 44, 15, wht[6])  # bright front stainless table edge
    c.hline(3, 44, 16, stl[3])  # front apron face
    c.hline(3, 44, 17, stl[1])  # under-apron shadow

    # -----------------------------------------------------------------------
    # Tabletop Clutter 1 (Left, x=6..18): Three white potted seedlings
    # -----------------------------------------------------------------------
    pots = [(6, 9, True), (12, 10, False), (17, 8, True)]
    for px0, py0, tall in pots:
        # 3x3 crisp white square seedling pot + dark soil top
        c.rect(px0, py0 + 1, px0 + 3, py0 + 4, wht[4])
        c.vline(px0, py0 + 1, py0 + 3, wht[6])
        c.vline(px0 + 3, py0 + 1, py0 + 4, stl[3])
        c.hline(px0 + 1, px0 + 2, py0 + 1, sol[1])
        # Sprouting multi-pixel emerald seedling leaves
        if tall:
            c.leaf_tuft(px0 + 1, py0 - 1, fol[2], grn[3], grn[5], fol[6], variant=2)
        else:
            c.leaf_tuft(px0 + 1, py0, grn[1], grn[3], grn[4], grn[5], variant=0)

    # -----------------------------------------------------------------------
    # Tabletop Clutter 2 (Center, x=21..31): Photosynthesis Analyzer & Grow-Light Probe
    # -----------------------------------------------------------------------
    # Angled lab analyzer console on tabletop (x=22..30, y=9..14)
    c.chamfer_box(22, 9, 30, 14, kur[2], stl[1], cut=1)
    c.rect(23, 10, 28, 12, gls[1])
    # Glowing chlorophyll waveform & PAR spectrum readout
    c.px(24, 11, grn[5])
    c.px(25, 10, tel[5])
    c.px(26, 11, grn[4])
    c.px(27, 10, gls[6])
    c.px(29, 13, org[4])
    # Articulated goose-neck grow-light probe arching over the third seedling (x=19..24, y=2..9)
    c.vline(24, 4, 9, stl[3])
    c.vline(23, 3, 8, ibu[6])
    c.hline(19, 23, 2, ibu[6])
    c.hline(19, 22, 3, stl[2])
    # Probe head emitting violet-cyan PAR measurement beam onto seedling at x=18..19
    c.rect(18, 3, 20, 4, wht[5])
    c.px(19, 5, pnk[5])
    c.px(18, 6, tel[5])

    # -----------------------------------------------------------------------
    # Tabletop Clutter 3 (Right, x=32..43): Harvest Basket Overflowing with Produce
    # -----------------------------------------------------------------------
    # Woven cedar/polymer harvest basket (x=32..43, y=7..14)
    c.chamfer_box(32, 8, 43, 14, cha[4], cha[1], cut=1)
    # Woven horizontal & vertical wicker texture on front of basket
    for bx in range(33, 43):
        c.px(bx, 11, cha[5] if bx % 2 == 0 else cha[2])
        c.px(bx, 12, cha[2] if bx % 2 == 0 else cha[6])
        c.px(bx, 13, ced[2])
    # Freshly harvested leafy greens & red/amber cherry tomatoes heaped inside basket (y=5..10)
    c.leaf_tuft(35, 8, fol[1], fol[4], fol[5], fol[6], variant=1)
    c.leaf_tuft(40, 8, grn[1], grn[3], grn[4], grn[5], variant=0)
    c.px(37, 8, red[4])
    c.px(38, 9, red[5])
    c.px(38, 10, red[3])
    c.px(41, 9, org[4])
    c.px(42, 9, org[5])
    # Arched carry handle over basket (x=37..38, y=4..7)
    c.vline(37, 5, 7, cha[6])
    c.vline(38, 5, 7, cha[3])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-hyd-crate (2x2 = 32x32, Class A)
# Clean white-and-green ribbed polymer harvest crates packed with fresh produce.
# ---------------------------------------------------------------------------
def make_hyd_crate() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Unified irregular bottom-right contact shadow under the 2-crate cluster
    c.shadow_under(4, 24, 27, 29, asp[0])
    c.shadow_under(17, 30, 28, 30, asp[0])
    c.shadow_under(19, 29, 31, 31, asp[1])

    # -----------------------------------------------------------------------
    # Crate 1 (Main Rear-Left Open Insulated Harvest Crate: x=2..23, y=5..27)
    # -----------------------------------------------------------------------
    # 3/4 Top Plane: y=5..14 (10px deep = 43% of height!), Ribbed Front Wall: y=15..27
    c.chamfer_box(2, 5, 23, 27, wht[4], stl[2], cut=1)

    # Top insulated white polymer rim + emerald corner bumper pads (y=5..14)
    c.rect(3, 6, 22, 13, wht[5])
    c.hline(3, 22, 6, wht[6])
    c.hline(3, 22, 14, wht[6])  # front rim highlight
    # Emerald-green molded shock-bumper corners on top rim
    for bx0, by0 in [(2, 5), (20, 5), (2, 12), (20, 12)]:
        c.rect(bx0, by0, bx0 + 3, by0 + 2, fol[3])
        c.hline(bx0, bx0 + 2, by0, grn[4])
        c.px(bx0, by0, grn[5])

    # Dark chilled interior liner inside open crate (x=5..20, y=7..12)
    c.rect(5, 7, 20, 12, kur[1])
    c.hline(5, 20, 7, gls[3])  # cold-mist rim inside chilled liner

    # Packed Fresh Space Produce mounding up out of Crate 1 (y=5..12)!
    # Left cluster: ruffled crisp lettuce & jade greens
    c.leaf_tuft(8, 9, grn[1], grn[3], grn[4], grn[5], variant=1)
    c.leaf_tuft(12, 8, fol[2], fol[4], fol[5], fol[6], variant=0)
    c.leaf_tuft(10, 11, fol[1], grn[3], grn[4], None, variant=3)
    # Right compartment of crate: bright orange space-peppers/carrots & ruby hydro-tomatoes
    c.rect(15, 8, 17, 10, org[3])
    c.px(15, 8, org[5])
    c.px(16, 9, org[4])
    c.px(14, 7, grn[4])  # carrot/pepper green stem
    c.rect(17, 10, 19, 12, red[3])
    c.px(18, 10, red[5])
    c.px(17, 11, red[4])
    c.px(19, 9, fol[5])
    # Subtle cold-vapor cyan sparkle
    c.px(6, 11, gls[6])

    # Front Ribbed Polymer Elevation of Crate 1 (x=3..22, y=15..26)
    c.rect(3, 15, 22, 26, wht[4])
    c.hline(3, 22, 15, cwh[2])
    # Emerald bio-identification band across upper wall (y=16..17)
    c.hline(4, 21, 16, fol[4])
    c.hline(4, 21, 17, fol[3])
    # Recessed dark carry-handle grip & cyan cold-chain LED tag in center
    c.rect(9, 16, 15, 18, kur[1])
    c.hline(10, 12, 17, tel[5])
    c.px(14, 17, grn[5])
    # Vertical structural polymer ribs along lower wall (y=19..25)
    for rx_p in (5, 8, 11, 14, 17):
        c.vline(rx_p, 19, 25, wht[2])
        c.vline(rx_p + 1, 19, 25, wht[5])
    # Lower green bumper base rail
    c.hline(3, 16, 26, fol[2])
    c.hline(3, 16, 27, stl[2])

    # -----------------------------------------------------------------------
    # Crate 2 (Smaller Sealed White-and-Green Booster Crate forward-right: x=16..29, y=14..29)
    # -----------------------------------------------------------------------
    c.chamfer_box(16, 14, 29, 29, wht[3], stl[1], cut=1)
    # Sealed 3/4 molded lid (y=14..20, 7px top plane = 44% of 16px crate height)
    c.rect(17, 15, 28, 19, wht[5])
    c.hline(17, 28, 15, wht[6])
    c.hline(17, 28, 20, wht[6])  # front lid lip
    # Twin green locking straps running front-to-back across sealed lid (x=19, x=26)
    for sx in (19, 25):
        c.rect(sx, 14, sx + 1, 22, fol[3])
        c.hline(sx, sx + 1, 15, grn[4])
        c.px(sx, 21, grn[5])  # front latch clasp
    # Recessed lid center badge with glowing cyan cold-seal LED
    c.rect(21, 16, 24, 18, cwh[2])
    c.hline(22, 23, 17, tel[5])

    # Ribbed front face of Crate 2 (y=21..28)
    c.rect(17, 21, 28, 28, wht[3])
    c.vline(17, 21, 28, wht[5])
    for rx_p in (20, 23, 26):
        c.vline(rx_p, 23, 27, cwh[1])
        c.vline(rx_p + 1, 23, 27, wht[4])
    c.hline(17, 28, 28, fol[2])
    c.hline(17, 28, 29, stl[1])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-hyd-grate-dc (3x1 = 48x16, Class C, decal=True)
# Walkable stainless steel drainage floor grate strip with subtle water glint.
# Flat flush deck decal — NO vertical wall face, NO drop shadow.
# ---------------------------------------------------------------------------
def make_hyd_grate_dc() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    ink = R["ink"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]

    # Flush recessed titanium trench mounting frame on deck (x=1..46, y=2..13)
    c.chamfer_box(1, 2, 46, 13, stl[3], stl[1], cut=1)
    # Top-left recessed bevel shadow vs bottom-right sunlit inner lip (shows flush deck recess!)
    c.hline(2, 45, 3, stl[2])
    c.hline(2, 45, 12, ibu[6])
    c.vline(2, 3, 12, stl[2])
    c.vline(45, 3, 12, ibu[5])

    # Flush corner mounting hex-rivets on flange
    for rx_p, ry_p in [(3, 3), (44, 3), (3, 12), (44, 12), (16, 3), (31, 3), (16, 12), (31, 12)]:
        c.px(rx_p, ry_p, kur[2])

    # Three modular removable stainless grate sections: x=4..15, x=18..29, x=32..43 (y=4..11)
    # Transverse steel divider crossbars at x=16..17 and x=30..31
    for dx in (16, 30):
        c.rect(dx, 4, dx + 1, 11, stl[4])
        c.vline(dx, 4, 11, ibu[6])

    sections = [(4, 15), (18, 29), (32, 43)]
    for sx0, sx1 in sections:
        # Dark recessed drainage channel trough below bars
        c.rect(sx0, 4, sx1, 11, ink[0])
        # Horizontal tie-rod running across middle of grate at y=7..8
        c.hline(sx0, sx1, 7, stl[2])

        # Alternating vertical stainless-steel bearing bars & drainage slots
        for gx in range(sx0, sx1 + 1):
            if (gx - sx0) % 2 == 0:
                # Brushed stainless steel grate bar (flush walkable surface)
                c.vline(gx, 4, 11, ibu[5])
                c.px(gx, 4, ibu[7])  # top-end glint
                c.px(gx, 7, stl[4])  # tie-rod weld dimple
                c.px(gx, 11, stl[3])
            else:
                # Open drainage slot showing dark channel + subtle nutrient water glints below
                c.px(gx, 4, kur[0])
                c.px(gx, 11, kur[1])

    # Subtle cyan-teal water glints & tiny stray sprout leaf shimmering inside drainage slots
    water_glints = [
        (7, 6, tel[3]), (7, 8, tel[5]), (9, 9, gls[6]), (11, 6, tel[2]),
        (21, 5, tel[3]), (23, 6, gls[5]), (23, 9, tel[4]), (25, 10, wht[6]), (27, 8, tel[3]),
        (35, 9, tel[4]), (37, 6, tel[5]), (37, 5, gls[6]), (41, 8, tel[2]),
    ]
    for wx, wy, wc in water_glints:
        c.px(wx, wy, wc)

    # One tiny wet green herb leaf caught on the grate near right corner for micro-storytelling
    c.px(39, 9, grn[4])
    c.px(40, 10, grn[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-hyd-bed-l", 4, 2, "Class A", make_hyd_bed_l),
    ("sf-w01-hyd-tower", 2, 3, "Class A", make_hyd_tower),
    ("sf-w01-hyd-dome", 3, 3, "Class A", make_hyd_dome),
    ("sf-w01-hyd-tank", 2, 2, "Class A", make_hyd_tank),
    ("sf-w01-hyd-tree", 3, 4, "Class B", make_hyd_tree),
    ("sf-w01-hyd-seed", 2, 3, "Class A", make_hyd_seed),
    ("sf-w01-hyd-bot", 2, 2, "Class A", make_hyd_bot),
    ("sf-w01-hyd-bench", 3, 2, "Class A", make_hyd_bench),
    ("sf-w01-hyd-crate", 2, 2, "Class A", make_hyd_crate),
    ("sf-w01-hyd-grate-dc", 3, 1, "Class C (decal)", make_hyd_grate_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 340
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "SF01 Bridge, Medbay & Lab - Batch sf01_b04 Hydroponics, Space Farm & Xeno-Dome (4x QA + 1x | hunter-gate.json)",
        fill=(226, 235, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 35, 48, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized cleanly to 4x sprite (supports up to 4x4 = 256x256px)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 76, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 76, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 48, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("sf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
