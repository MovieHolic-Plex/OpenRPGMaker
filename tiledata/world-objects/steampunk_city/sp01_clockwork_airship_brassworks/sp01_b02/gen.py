#!/usr/bin/env python3
"""1-Pass pixel-art generator for SP01 batch sp01_b02.

World: steampunk_city / Wave: sp01_clockwork_airship_brassworks / Batch: sp01_b02
Title: 비행선 도크 계류탑·프로펠러·항법 콘솔·화물 기중기 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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
# 1. sp-w01-air-mst (3x5 = 48x80, formClass C)
# Tall lattice iron-and-brass sky-dock airship mooring mast topped with glowing amber beacon and cables.
# ---------------------------------------------------------------------------
def make_air_mst() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    cp = R["orange"]
    sw = R["straw"]
    wh = R["white"]

    # Heavy bolted dock concrete-and-iron plinth base (x=7..40, y=65..76)
    c.rect(7, 67, 40, 75, kr[2])
    c.rect(8, 65, 39, 69, st[3])  # 3/4 octagonal top apron
    c.hline(9, 38, 65, ib[6])
    c.hline(8, 39, 70, br[3])
    # Front mooring winch drum coiled with thick hawser rope (x=16..31, y=69..75)
    c.rect(16, 69, 31, 75, kr[1])
    for rx in range(18, 30):
        c.vline(rx, 70, 74, sw[4] if rx % 2 == 0 else sw[2])
    c.rect(15, 69, 17, 75, br[3])
    c.rect(30, 69, 32, 75, br[2])

    # Guy-wire mooring cables stretching from upper gallery down to outer dock anchor rings
    c.line(14, 21, 5, 66, kr[3])
    c.line(33, 21, 42, 66, kr[3])
    c.rect(4, 65, 7, 68, br[3])
    c.rect(40, 65, 43, 68, br[2])

    # Rear recessed lattice struts & X-bracing (y=21..65)
    for tier_y0, tier_y1, x_l0, x_r0, x_l1, x_r1 in (
        (21, 35, 19, 28, 17, 30),
        (36, 50, 17, 30, 14, 33),
        (51, 65, 14, 33, 11, 36),
    ):
        c.line(x_l0 + 2, tier_y0, x_r1 - 2, tier_y1, kr[2])
        c.line(x_r0 - 2, tier_y0, x_l1 + 2, tier_y1, kr[2])

    # Foreground 4-girder tapered cast-iron lattice tower + foreground steel X-braces
    for tier_y0, tier_y1, x_l0, x_r0, x_l1, x_r1 in (
        (21, 35, 18, 29, 16, 31),
        (36, 50, 16, 31, 13, 34),
        (51, 65, 13, 34, 10, 37),
    ):
        c.line(x_l0 + 1, tier_y0, x_r1 - 1, tier_y1, st[3])
        c.line(x_r0 - 1, tier_y0, x_l1 + 1, tier_y1, ib[4])
        # Left lit girder & right shaded girder
        for y in range(tier_y0, tier_y1 + 1):
            t = (y - tier_y0) / max(1, tier_y1 - tier_y0)
            lx = int(round(x_l0 + (x_l1 - x_l0) * t))
            rx = int(round(x_r0 + (x_r1 - x_r0) * t))
            c.px(lx, y, ib[6])
            c.px(lx + 1, y, st[3])
            c.px(rx - 1, y, st[3])
            c.px(rx, y, kr[2])

    # Riveted horizontal brass collar decks at y=51, y=36 + brass pulley sheaves
    for cy_band, hw in ((51, 13), (36, 10)):
        c.rect(24 - hw, cy_band - 1, 23 + hw, cy_band + 1, br[3])
        c.hline(24 - hw, 23 + hw, cy_band - 1, br[5])
        for rx in range(25 - hw, 23 + hw, 4):
            c.px(rx, cy_band, cp[4])

    # Upper 3/4 circular brass mooring observation gallery & bow-docking gimbal cone (y=14..22)
    c.ellipse(23.5, 19.0, 11.5, 3.2, br[2])
    c.ellipse(23.5, 18.0, 11.5, 3.0, st[4])  # 3/4 platform floor
    c.ellipse_ring(23.5, 16.0, 11.5, 2.8, br[4], steps=48)  # brass safety railing
    for post_x in (13, 17, 23, 29, 34):
        c.vline(post_x, 16, 19, br[4])
    # Projecting copper bow-coupling mooring cone & brass pulley wheel on left (x=7..16, y=15..20)
    c.poly([(7, 17), (15, 14), (15, 20)], cp[4])
    c.line(7, 17, 15, 15, br[5])
    c.ellipse(16.0, 23.0, 2.2, 2.2, br[4])  # brass pulley block with looped rope
    c.vline(16, 25, 68, sw[3])

    # Top lantern turret & lightning spire (x=19..28, y=2..16)
    c.rect(20, 9, 27, 16, br[3])
    c.vline(21, 9, 16, br[5])
    c.ellipse(23.5, 8.5, 4.5, 2.0, cp[4])  # copper dome cap
    c.vline(23, 2, 7, br[4])
    c.vline(24, 3, 7, cp[3])

    c.shadow_under(8, 41, 76, 77, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Warm amber-gold sky-dock navigation beacon & spire tip!
    c.rect(21, 10, 26, 14, cp[4])
    c.rect(22, 10, 25, 13, br[5])
    c.px(23, 11, wh[6])
    c.px(24, 11, wh[6])
    c.px(23, 2, br[5])
    return c


# ---------------------------------------------------------------------------
# 2. sp-w01-air-prp (3x3 = 48x48, formClass B)
# Sturdy timber hangar cradle displaying a massive varnished-mahogany and brass-tipped four-blade airship propeller.
# ---------------------------------------------------------------------------
def make_air_prp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    st = R["steel"]
    ib = R["ibushi"]
    kr = R["kuro"]
    wh = R["white"]

    # Rear timber cradle crossbar & rear A-frame support (3/4 depth: y=22..40)
    c.rect(10, 36, 37, 39, dw[2])
    c.hline(10, 37, 36, wd[3])
    c.line(21, 21, 15, 37, dw[3])
    c.line(26, 21, 32, 37, dw[3])

    # Four massive varnished-mahogany & brass-sheathed airship propeller blades radiating from (23.5, 21.5)
    cx, cy = 23.5, 21.5
    blade_angles = (-2.35, -0.78, 0.78, 2.35)  # 4 diagonal X-blades
    for bang in blade_angles:
        ux, uy = math.cos(bang), math.sin(bang)
        px_n, py_n = -uy, ux
        for r_step in range(4, 21):
            t = r_step / 20.0
            # Paddle airfoil profile: narrow root -> broad paddle belly -> rounded tip
            half_w = 1.6 + 2.4 * math.sin(math.pi * min(1.0, t * 1.08))
            bx = cx + r_step * ux
            by = cy + r_step * uy
            is_brass_tip = r_step >= 16
            for w_off in range(-4, 5):
                wf = w_off * 0.75
                if abs(wf) <= half_w:
                    x = int(round(bx + wf * px_n))
                    y = int(round(by + wf * py_n))
                    is_leading = wf < -half_w * 0.45
                    if is_brass_tip or is_leading:
                        # Gleaming riveted brass tip & leading-edge sheath
                        col = br[5] if (wf < 0 and uy < 0.3) else (br[4] if wf <= 0.5 else br[2])
                    else:
                        # Laminated mahogany & cedar woodgrain layers
                        lam = int(abs(wf * 2) + r_step // 4) % 3
                        if lam == 0:
                            col = cd[4] if wf < 0 else wd[4]
                        elif lam == 1:
                            col = wd[5] if wf < 0 else wd[3]
                        else:
                            col = wd[3] if wf < 0 else dw[3]
                    c.px(x, y, col)

    # Front heavy timber hangar cradle skids & bolted iron V-saddle (x=7..40, y=22..44)
    c.rect(7, 40, 40, 43, dw[2])
    c.hline(8, 39, 40, cd[4])  # 3/4 top surface of front skid beam
    c.hline(8, 39, 41, wd[3])
    # Left & right angled oak cradle posts supporting central axle pillow-blocks
    for lx_top, lx_bot in ((20, 11), (27, 36)):
        c.line(lx_top, 24, lx_bot, 41, wd[4])
        c.line(lx_top + 1, 24, lx_bot + 1, 41, wd[3])
        c.line(lx_top - 1, 24, lx_bot - 1, 41, cd[5] if lx_bot < 24 else dw[2])
    # Horizontal iron tie-rod & wooden chock wedges
    c.hline(14, 33, 33, st[3])
    c.hline(14, 33, 34, kr[2])
    c.rect(9, 38, 13, 40, br[3])
    c.rect(34, 38, 38, 40, br[2])

    # Central spun-brass propeller hub boss & 8-bolt flange (cx=23.5, cy=21.5, r=4.8)
    c.ellipse(23.5, 21.5, 4.8, 4.8, cp[3])
    c.ellipse(23.2, 21.2, 3.8, 3.8, br[4])
    c.ellipse(22.5, 20.5, 2.0, 2.0, br[5])
    c.px(22, 20, wh[6])
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0
        c.px(int(round(23.5 + 3.6 * math.cos(a))), int(round(21.5 + 3.6 * math.sin(a))), dw[1])

    c.shadow_under(8, 41, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. sp-w01-air-hlm (3x2 = 48x32, formClass B)
# Polished brass-and-teak airship bridge helm pedestal with spoked wheel, throttle levers, and glowing dials.
# ---------------------------------------------------------------------------
def make_air_hlm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]

    # Bolted brass & teak bridge deck plinth (x=8..39, y=25..28)
    c.rect(8, 25, 39, 28, br[2])
    c.hline(9, 38, 25, br[4])
    for rx in (10, 16, 31, 37):
        c.px(rx, 27, br[5])

    # Teak bridge helm console cabinet (x=9..38, y=9..25)
    # 1) Slanted 3/4 top instrument binnacle deck (y=9..16, x=9..38)
    c.rect(9, 9, 38, 16, wd[3])
    c.hline(10, 37, 9, cd[5])
    c.vline(9, 9, 16, cd[4])
    c.frame(10, 10, 37, 15, br[3])  # inlaid brass instrument bezel
    # 2) Front vertical paneled teak cabinet face (y=17..25)
    c.rect(9, 17, 38, 25, dw[2])
    c.hline(9, 38, 16, cd[4])
    c.rect(11, 18, 16, 23, wd[2])
    c.rect(31, 18, 36, 23, wd[2])

    # Central raised brass magnetic binnacle compass dome atop console (x=20..27, y=4..12)
    c.rect(20, 7, 27, 12, br[3])
    c.vline(21, 7, 11, br[5])
    c.ellipse(23.5, 6.5, 3.8, 2.4, cp[4])
    c.ellipse(23.5, 8.5, 2.6, 1.8, gl[3])  # compass glass window

    # Twin altimeter & airspeed white dials on left instrument deck (x=11..18, y=11..14)
    for dx in (12, 16):
        c.rect(dx, 11, dx + 2, 13, wh[5])
        c.px(dx + 1, 12, rd[4])

    # Engine-telegraph brass throttle quadrant & twin levers on right deck (x=30..37, y=5..14)
    c.ellipse(33.5, 12.5, 3.0, 2.0, br[4])
    c.line(32, 12, 31, 6, br[5])
    c.px(31, 5, rd[4])  # port red throttle knob
    c.line(35, 12, 36, 7, br[4])
    c.px(36, 6, br[5])  # starboard brass pitch knob

    # Classic 8-spoked mahogany & brass airship helm wheel mounted on front center (cx=23.5, cy=19.5)
    cx, cy = 23.5, 19.5
    # Projecting brass handle pegs around perimeter
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        x_in = int(round(cx + 2.0 * math.cos(ang)))
        y_in = int(round(cy + 2.0 * math.sin(ang)))
        x_rim = int(round(cx + 6.0 * math.cos(ang)))
        y_rim = int(round(cy + 6.0 * math.sin(ang)))
        x_peg = int(round(cx + 8.0 * math.cos(ang)))
        y_peg = int(round(cy + 8.0 * math.sin(ang)))
        c.line(x_in, y_in, x_rim, y_rim, br[4])
        c.line(x_rim, y_rim, x_peg, y_peg, br[5] if y_peg <= cy else br[3])
    # Varnished mahogany wheel rim (r=5.2..6.5)
    for y in range(12, 28):
        for x in range(16, 32):
            d = math.hypot(x - cx, y - cy)
            if 4.8 <= d <= 6.4:
                c.px(x, y, cd[4] if (x + y) < 43 else wd[3])
    # Gleaming brass wheel center cap
    c.ellipse(cx, cy, 2.2, 2.2, br[4])
    c.px(23, 19, br[5])

    c.shadow_under(8, 40, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Illuminated cyan binnacle compass card & dial highlights!
    c.px(23, 8, gl[6])
    c.px(24, 8, wh[6])
    c.px(23, 9, gl[5])
    c.px(12, 11, wh[6])
    c.px(16, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sp-w01-air-tnk (3x2 = 48x32, formClass B)
# Riveted copper-and-slate pressurized lifting-gas cylinder bank with glowing cyan pressure sight-tubes.
# ---------------------------------------------------------------------------
def make_air_tnk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    kw = R["kawara"]
    cp = R["orange"]
    br = R["yellow"]
    rd = R["red"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    # Heavy bolted steel cradle frame underneath tank bank (x=5..42, y=22..28)
    c.rect(6, 24, 41, 28, kr[2])
    c.hline(6, 41, 24, st[4])
    for sx in (10, 23, 36):
        c.rect(sx, 22, sx + 3, 28, st[3])
        c.vline(sx, 22, 27, st[5])

    # Three staggered 3/4 horizontal pressurized lifting-gas cylinders (rear -> mid -> front)
    tanks = [
        (8, 39, 4, 10),   # top-rear tank
        (6, 38, 9, 16),   # middle tank
        (5, 37, 15, 23),  # front-lower main tank
    ]
    for x0, x1, y0, y1 in tanks:
        h_t = y1 - y0
        # Hemispherical copper left end-dome
        c.ellipse(x0 + 1.0, (y0 + y1) / 2.0, 2.8, h_t / 2.0, cp[3])
        c.ellipse(x0 + 0.8, (y0 + y1) / 2.0 - 0.5, 2.0, h_t / 2.6, cp[5])
        # Slate-steel cylindrical pressure vessel body
        for y in range(y0, y1 + 1):
            ry_norm = (y - y0) / max(1, h_t)
            col = kw[6] if ry_norm < 0.22 else (kw[4] if ry_norm < 0.55 else (kw[3] if ry_norm < 0.82 else kw[1]))
            c.hline(x0 + 2, x1, y, col)
        # Riveted gleaming brass & copper reinforcement straps
        for bx in (x0 + 6, (x0 + x1) // 2, x1 - 5):
            c.vline(bx, y0, y1, br[4])
            c.vline(bx + 1, y0, y1, cp[3])
            c.px(bx, y0, br[5])
        # Right brass valve neck
        c.rect(x1 + 1, y0 + 2, x1 + 3, y1 - 2, br[3])
        c.hline(x1 + 1, x1 + 3, y0 + 2, br[5])

    # Right-side common copper collector manifold pipe & crimson shutoff handwheel (x=39..44, y=6..23)
    c.rect(40, 6, 42, 23, cp[3])
    c.vline(40, 6, 23, cp[5])
    c.ellipse(42.0, 13.0, 2.4, 2.4, rd[3])
    c.ellipse_ring(42.0, 13.0, 2.0, 2.0, rd[4], steps=16)
    c.px(42, 13, br[5])
    # Top pressure gauge on rear tank
    c.ellipse(24.0, 4.5, 2.3, 2.3, br[4])
    c.px(24, 4, wh[6])
    c.px(24, 5, rd[4])

    # Brass sight-tube housings across front cylinder (x=14, 22, 30, y=16..22)
    for gx in (14, 22, 30):
        c.rect(gx - 1, 16, gx + 1, 22, br[2])

    c.shadow_under(6, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Luminous cyan pressurized aether sight-tubes!
    for gx in (14, 22, 30):
        c.vline(gx, 17, 21, gl[5])
        c.px(gx, 18, wh[6])
        c.px(gx, 19, gl[6])
        c.px(gx, 20, tl[4])
    return c


# ---------------------------------------------------------------------------
# 5. sp-w01-air-crn (3x4 = 48x64, formClass C)
# Swiveling cast-iron and brass steam cargo crane hoisting a strapped leather mail trunk over deck.
# ---------------------------------------------------------------------------
def make_air_crn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    cp = R["orange"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    rd = R["red"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Bolted dock slewing pedestal & geared brass turntable ring (x=5..24, y=49..60)
    c.rect(5, 52, 24, 59, kr[2])
    c.rect(6, 51, 23, 54, st[3])  # 3/4 top deck of pedestal
    c.hline(6, 23, 51, ib[6])
    # Geared brass turntable collar (x=8..21, y=48..51)
    c.rect(8, 48, 21, 50, br[3])
    c.hline(8, 21, 48, br[5])
    for gx in range(9, 21, 2):
        c.px(gx, 50, br[1])

    # Swiveling steam-winch machinery deck & vertical copper boiler counterweight (x=5..23, y=25..48)
    # Rear/left copper vertical steam boiler & smokestack (x=5..11, y=22..47)
    c.rect(5, 27, 11, 47, cp[3])
    c.vline(6, 27, 46, cp[5])
    c.vline(7, 27, 46, cp[4])
    c.hline(5, 11, 33, br[4])
    c.hline(5, 11, 42, br[3])
    c.rect(7, 20, 9, 27, kr[2])  # boiler exhaust stack
    c.vline(7, 20, 26, st[4])

    # Cast-iron A-frame kingpost & open brass cable-winch drum (x=11..23, y=21..47)
    c.rect(11, 34, 22, 47, kr[2])
    c.hline(11, 22, 34, st[4])
    # Brass winch drum + exposed cogwheel
    c.ellipse(16.0, 40.0, 4.2, 4.2, br[3])
    c.ellipse_ring(16.0, 40.0, 3.8, 3.8, br[5], steps=24)
    c.px(16, 40, kr[1])
    # Vertical iron kingpost mast rising to y=19
    c.rect(13, 19, 16, 35, st[3])
    c.vline(13, 19, 34, ib[6])
    c.rect(12, 18, 17, 20, br[4])

    # Diagonal lattice steel-and-brass crane jib boom from (17, 37) up-right to (41, 6)
    c.line(17, 36, 40, 6, ib[6])
    c.line(18, 37, 41, 7, st[4])
    c.line(20, 39, 43, 9, st[2])
    c.line(19, 38, 42, 8, kr[2])
    # Cross-lattice struts along boom
    for step in range(4):
        bx0 = 20 + step * 5
        by0 = 33 - step * 6
        c.line(bx0, by0, bx0 + 3, by0 + 2, br[4])
    # Tension steel tie-rod from kingpost top (16, 19) to jib head (40, 6)
    c.line(16, 19, 40, 6, st[4])
    # Brass jib-head pulley sheave wheel at (41, 7)
    c.ellipse(41.0, 7.5, 2.8, 2.8, br[4])
    c.px(41, 7, br[5])

    # Steel hoist cable running from winch drum over jib head & dropping vertically at x=37
    c.line(17, 36, 39, 6, kr[3])
    c.vline(37, 10, 35, st[3])
    c.vline(38, 10, 33, kr[2])
    # Brass weighted pulley block & forged cargo hook (x=35..39, y=33..38)
    c.rect(35, 33, 39, 36, br[4])
    c.px(37, 37, st[5])
    c.px(36, 38, st[4])

    # Suspended 3/4 strapped leather & brass-cornered airmail cargo trunk (x=28..44, y=39..51)
    # Rope sling bridle from hook to trunk corners
    c.line(37, 38, 31, 40, R["straw"][4])
    c.line(37, 38, 42, 40, R["straw"][3])
    # Trunk 3/4 top lid (y=40..44) & front face (y=45..51)
    c.rect(28, 40, 44, 44, cd[4])
    c.hline(29, 43, 40, cd[5])
    c.rect(28, 45, 44, 51, wd[3])
    c.hline(28, 44, 44, dw[2])
    # Brass corner protectors, twin vertical leather straps & red royal mail seal
    for cx0 in (28, 42):
        c.rect(cx0, 40, cx0 + 2, 42, br[4])
        c.rect(cx0, 49, cx0 + 2, 51, br[3])
    for sx in (32, 40):
        c.vline(sx, 40, 51, dw[3])
        c.px(sx, 46, br[5])
    c.rect(35, 45, 37, 47, br[5])  # center brass lockplate
    c.px(38, 48, rd[4])            # red airmail wax tag

    # Shadows: solid under crane pedestal + detached drop shadow on dock under hovering trunk!
    c.shadow_under(6, 25, 60, 61, R["stone"][1])
    c.ellipse(36.5, 58.5, 7.0, 1.8, R["stone"][1])
    c.outline_silhouette(ink, 0, 0, 47, 55)
    # Re-ensure detached floor shadow stays soft stone[1] without harsh ink ring
    c.ellipse(36.5, 58.5, 7.0, 1.8, R["stone"][1])
    c.outline_silhouette(ink, 3, 47, 26, 61)

    # POST-OUTLINE pale steam puffs from crane boiler stack!
    for sx, sy, scol in ((8, 18, cw[4]), (7, 17, wh[5]), (6, 15, wh[6]), (8, 16, cw[5])):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 6. sp-w01-air-skf (4x2 = 64x32, formClass B)
# Compact brass-and-canvas personal steampunk sky-skiff craft with brass nose propeller and leather seat.
# ---------------------------------------------------------------------------
def make_air_skf() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    cr = R["cream"]
    sw = R["straw"]
    mp = R["maple"]
    rd = R["red"]
    gl = R["glass"]
    st = R["steel"]

    # Twin timber dock launch chocks under hull (x=16..21 & x=43..48, y=24..28)
    for tx in (16, 43):
        c.rect(tx, 24, tx + 5, 28, dw[3])
        c.hline(tx, tx + 5, 25, wd[4])

    # Far-side starboard cream-canvas winglet peeking behind hull in 3/4 depth (x=25..39, y=5..11)
    c.poly([(24, 11), (29, 6), (39, 6), (36, 11)], sw[3])
    c.line(29, 6, 39, 6, cr[5])

    # Rear vertical cream-canvas rudder tailfin & copper steam thruster pod (x=47..59, y=4..19)
    c.poly([(47, 14), (54, 4), (58, 5), (56, 16)], cr[4])
    c.line(54, 4, 57, 5, cr[6])
    c.vline(55, 6, 14, rd[3])  # crimson squadron tail stripe
    # Copper steam-jet exhaust nozzle at stern
    c.rect(52, 15, 59, 19, cp[3])
    c.hline(52, 59, 15, cp[5])
    c.vline(59, 15, 19, dw[1])

    # Sleek 3/4 mahogany-and-copper sky-skiff fuselage hull facing left (x=8..54, y=11..24)
    for y in range(11, 25):
        # Tapered boat bow on left (x=8..18) and tapered stern on right (x=46..54)
        bow_x = 8 + int(max(0, abs(y - 17) - 1) * 1.4)
        stern_x = 54 - int(max(0, y - 16) * 0.9)
        if y <= 14:
            # 3/4 curved upper deck cowling
            col = cd[5] if y == 11 else cd[4]
        elif y == 15:
            col = br[4]  # gleaming brass gunwale rub-rail
        elif y <= 20:
            col = wd[4] if y <= 18 else wd[3]
        else:
            col = cp[3] if y <= 22 else cp[2]  # riveted copper lower keel plating
        c.hline(bow_x, stern_x, y, col)

    # Open 3/4 pilot cockpit well (x=22..39, y=11..15) with tufted burgundy leather seat & windscreen
    c.rect(23, 11, 38, 14, dw[1])
    c.rect(32, 9, 37, 14, mp[3])   # burgundy leather seat backrest
    c.hline(32, 37, 9, mp[4])
    c.vline(26, 11, 14, br[4])     # brass control stick
    # Angled cyan glass cockpit windscreen (x=20..24, y=8..13)
    c.poly([(20, 13), (23, 8), (25, 8), (23, 13)], gl[5])
    c.line(23, 8, 20, 13, br[5])

    # Round brass side porthole & air-intake louvers on forward engine cowling (x=12..20)
    c.rect(16, 17, 18, 19, br[4])
    c.px(17, 18, gl[5])
    for lx in (12, 14):
        c.vline(lx, 17, 19, dw[1])

    # Near-side 3/4 swept canvas-and-brass winglet projecting forward-down-right (x=23..43, y=18..25)
    c.poly([(23, 18), (38, 18), (43, 24), (27, 24)], cr[5])
    c.hline(24, 38, 18, br[4])     # brass leading-edge spar
    c.hline(27, 42, 24, sw[3])
    for rib_x in (28, 33, 38):
        c.line(rib_x, 19, rib_x + 3, 23, sw[4])
    c.line(25, 16, 30, 21, st[4])  # steel wing brace strut

    # Nose-mounted gleaming 2-blade brass tractor propeller & copper spinner cone (x=3..9, y=7..25)
    c.poly([(4, 16), (8, 14), (8, 18)], cp[4])
    c.px(5, 15, cp[5])
    # Upper & lower vertical-diagonal brass propeller blades
    c.poly([(5, 7), (7, 7), (7, 15), (6, 15)], br[4])
    c.vline(6, 7, 14, br[5])
    c.poly([(6, 17), (7, 17), (7, 25), (5, 25)], br[3])
    c.vline(6, 18, 24, br[4])

    c.shadow_under(8, 56, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. sp-w01-air-gnd (4x2 = 64x32, formClass B)
# Timber-and-brass open airship passenger gondola resting on dock chocks with hanging sandbags.
# ---------------------------------------------------------------------------
def make_air_gnd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    br = R["yellow"]
    cp = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    sw = R["straw"]
    cr = R["cream"]
    gl = R["glass"]
    st = R["steel"]

    # Heavy timber dock chock cradles beneath gondola keel (x=13..18 & x=45..50, y=25..28)
    for cx0 in (13, 45):
        c.rect(cx0, 25, cx0 + 5, 28, dw[3])
        c.hline(cx0, cx0 + 5, 25, wd[4])

    # Rear brass safety railing & overhead suspension rigging posts (x=9..54, y=6..11)
    c.hline(10, 53, 7, br[4])
    for px_r in (10, 20, 31, 42, 53):
        c.vline(px_r, 6, 11, br[4])
        c.px(px_r, 5, br[5])  # cable attachment ring finials
    # Coiled steel suspension cables resting over bow & stern stanchions
    c.line(10, 5, 7, 11, st[4])
    c.line(53, 5, 56, 11, st[4])

    # Open 3/4 passenger cabin deck & crimson velvet bench seats visible inside (x=9..54, y=10..17)
    c.rect(9, 10, 54, 17, fw[2])
    c.hline(10, 53, 10, cd[4])  # rear coaming plank
    # Three rows of tufted crimson passenger benches inside gondola
    for bx in (15, 28, 41):
        c.rect(bx, 10, bx + 7, 15, mp[3])
        c.hline(bx, bx + 7, 10, rd[4])
        c.hline(bx, bx + 7, 13, rd[3])
    # Mini forward brass steering wheel inside bow (x=11..13, y=10..14)
    c.vline(12, 10, 15, br[5])
    c.px(11, 11, br[4])

    # Curved clinker-planked teak gondola outer hull (x=5..58, y=14..25)
    for y in range(15, 26):
        inset = max(0, (y - 19)) + (1 if y == 15 else 0)
        xl = 5 + inset
        xr = 58 - inset
        if y == 15:
            col = br[4]  # gleaming brass top gunwale rail
        elif y == 16:
            col = cd[5]
        elif y in (19, 22):
            col = dw[2]  # clinker plank lap shadow line
        elif y < 22:
            col = wd[4]
        else:
            col = wd[3]
        c.hline(xl, xr, y, col)
    # Brass bow & stern stem-post reinforcement plates
    c.line(5, 15, 10, 25, br[5])
    c.line(58, 15, 53, 25, br[3])
    c.hline(11, 52, 25, cp[3])  # copper keel shoe

    # Three round brass portholes along hull side
    for px_h in (21, 32, 43):
        c.rect(px_h, 18, px_h + 2, 20, br[4])
        c.px(px_h + 1, 19, gl[5])

    # Four hanging canvas ballast sandbags suspended from front brass rail (y=16..24)
    for sbx in (14, 26, 37, 49):
        c.vline(sbx + 1, 15, 17, sw[5])  # hemp tie rope
        c.rect(sbx, 18, sbx + 2, 22, cr[4])
        c.vline(sbx, 18, 22, cr[5])
        c.hline(sbx, sbx + 2, 22, sw[3])

    c.shadow_under(10, 54, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. sp-w01-air-map (2x2 = 32x32, formClass B)
# Ornate brass gimbaled aerial navigation globe marked with crimson airship trade routes.
# ---------------------------------------------------------------------------
def make_air_map() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    gl = R["glass"]
    tl = R["teal"]
    cr = R["cream"]
    sw = R["straw"]
    rd = R["red"]
    wh = R["white"]

    # Carved 3-legged mahogany & brass tripod stand (x=7..24, y=21..29)
    c.vline(15, 21, 27, wd[4])
    c.vline(16, 21, 27, dw[3])
    c.line(15, 24, 8, 28, wd[4])
    c.line(15, 25, 9, 28, cd[4])
    c.line(16, 24, 23, 28, wd[3])
    c.line(16, 25, 22, 28, dw[2])
    c.px(8, 28, br[4])
    c.px(23, 28, br[3])
    c.rect(14, 26, 17, 28, br[4])  # center brass finial compass under stand

    # Back half of 3/4 horizontal brass horizon gimbal ring (cy=15, rx=11.5, ry=3.8)
    for i in range(48):
        ang = math.pi + math.pi * i / 48.0
        gx = int(round(15.5 + 11.5 * math.cos(ang)))
        gy = int(round(15.0 + 3.8 * math.sin(ang)))
        c.px(gx, gy, br[3])

    # Spherical aerial navigation globe (cx=15.5, cy=13.5, r=8.2)
    cx, cy = 15.5, 13.5
    for y in range(5, 23):
        for x in range(7, 25):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 8.1:
                d_lit = math.hypot(x - 13.0, y - 10.5)
                # Stylized continents vs azure sky-oceans
                in_land = (
                    (10 <= x <= 15 and 8 <= y <= 14)
                    or (17 <= x <= 21 and 11 <= y <= 17)
                    or (12 <= x <= 16 and 16 <= y <= 19)
                )
                if in_land:
                    col = cr[6] if d_lit < 4.0 else (cr[4] if d_lit < 8.0 else sw[2])
                else:
                    col = gl[5] if d_lit < 3.5 else (tl[3] if d_lit < 7.5 else gl[2])
                c.px(x, y, col)

    # White cloud-current swirls & crimson airship trade routes curving across globe!
    for rx, ry in ((10, 13), (12, 12), (14, 12), (16, 13), (18, 14), (20, 13)):
        c.px(rx, ry, rd[4])
    for rx, ry in ((13, 9), (15, 10), (17, 11), (15, 15), (14, 17)):
        c.px(rx, ry, rd[3])
    c.px(12, 8, wh[6])
    c.px(13, 8, wh[5])
    c.px(19, 10, wh[5])

    # Vertical tilted brass meridian ring & top axis finial (r=9.4)
    for i in range(-18, 22):
        ang = math.pi * i / 36.0
        mx = int(round(cx + 9.2 * math.sin(ang) * 0.55))
        my = int(round(cy - 9.2 * math.cos(ang)))
        c.px(mx, my, br[5] if my < cy else br[3])
    c.px(15, 3, br[5])
    c.px(16, 4, cp[4])

    # Front half of 3/4 horizontal brass horizon gimbal ring with degree ticks
    for i in range(49):
        ang = math.pi * i / 48.0
        gx = int(round(15.5 + 11.5 * math.cos(ang)))
        gy = int(round(15.0 + 3.8 * math.sin(ang)))
        c.px(gx, gy, br[5] if gx < 16 else br[4])
        c.px(gx, gy + 1, cp[3])

    c.shadow_under(8, 24, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. sp-w01-air-sgn (3x2 = 48x32, formClass B, hang=True)
# Wall-mounted dark-wood and brass split-flap mechanical airship departure schedule board.
# ---------------------------------------------------------------------------
def make_air_sgn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    kr = R["kuro"]
    st = R["steel"]
    cr = R["cream"]
    gr = R["green"]
    rd = R["red"]
    wh = R["white"]

    # Wall-mounted (hang=True -> NO ground shadow!)
    # Brass wall-mounting chains/brackets at top corners (x=7, x=40, y=2..5)
    for bx in (7, 40):
        c.rect(bx, 2, bx + 1, 5, br[4])
        c.px(bx, 2, br[5])

    # 3/4 Top walnut cornice ledge & central brass crest clock (x=3..44, y=5..8)
    c.rect(3, 5, 44, 8, wd[3])
    c.hline(4, 43, 5, cd[5])
    # Mini round brass station clock centered on top pediment (cx=23.5, cy=5.5)
    c.ellipse(23.5, 5.5, 3.5, 3.5, br[4])
    c.ellipse(23.5, 5.5, 2.1, 2.1, wh[5])
    c.px(23, 5, rd[4])
    c.px(24, 5, kr[0])

    # Dark-walnut & riveted brass schedule board cabinet (x=3..44, y=8..28)
    c.rect(3, 8, 44, 28, dw[2])
    c.frame(4, 9, 43, 27, br[3])
    c.hline(4, 41, 9, br[5])
    c.vline(4, 9, 26, br[4])
    # Exposed brass split-flap drive gears on right side housing (x=42..45, y=13..23)
    c.rect(43, 13, 45, 16, cp[4])
    c.px(44, 14, br[5])
    c.rect(43, 19, 45, 22, br[4])
    c.px(44, 20, br[5])

    # Recessed dark slate split-flap matrix bay (x=6..41, y=11..25)
    c.rect(6, 11, 41, 25, kr[0])
    # Column dividers: Gate (x=7..10) | Destination Flaps (x=12..29) | Time (x=31..36) | Status Lamp (x=38..40)
    c.vline(11, 11, 25, st[2])
    c.vline(30, 11, 25, st[2])
    c.vline(37, 11, 25, st[2])

    # Four horizontal rows of mechanical split-flap cards
    rows_spec = [
        (12, gr[4], [1, 1, 0, 1, 1, 1, 0, 1]),  # Boarding (green)
        (16, gr[4], [1, 0, 1, 1, 1, 0, 1, 1]),  # On-time (green)
        (20, br[4], [1, 1, 1, 0, 1, 1, 0, 0]),  # Docking (amber)
        (23, rd[4], [1, 0, 1, 1, 0, 1, 1, 0]),  # Delayed (crimson)
    ]
    for ry, lamp_col, pattern in rows_spec:
        # Gate number flap
        c.rect(7, ry, 9, ry + 1, kr[2])
        c.px(8, ry, br[5])
        # Destination letter flaps
        for idx_p, lit_glyph in enumerate(pattern):
            fx = 13 + idx_p * 2
            c.rect(fx, ry, fx + 1, ry + 1, kr[2])
            if lit_glyph:
                c.px(fx, ry, cr[6])
                c.px(fx + 1, ry + 1, cr[4])
        # Departure time digits
        for tx in (31, 34):
            c.rect(tx, ry, tx + 1, ry + 1, kr[2])
            c.px(tx, ry, br[4])
            c.px(tx + 1, ry + 1, cr[5])

    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Illuminated departure status lamps + twin top brass hood bulbs!
    for ry, lamp_col, _ in rows_spec:
        c.rect(38, ry, 39, ry + 1, lamp_col)
    c.px(38, 12, gr[5])
    c.px(38, 16, gr[5])
    c.px(38, 20, br[5])
    c.px(38, 23, rd[5])
    c.px(13, 6, wh[6])
    c.px(34, 6, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. sp-w01-air-pad (3x3 = 48x48, formClass B, decal=True)
# Flat riveted brass-and-slate circular airship dock mooring target emblem.
# ---------------------------------------------------------------------------
def make_air_pad() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    pv = R["pavement"]
    tm = R["tarmac"]
    sw = R["straw"]
    br = R["yellow"]
    cp = R["orange"]
    kr = R["kuro"]

    # Flush circular dock mooring target emblem (decal=True -> NO standing shadow or harsh black box!)
    cx, cy = 23.5, 23.5
    for y in range(2, 46):
        for x in range(2, 46):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 20.6:
                lit = (x - cx) + (y - cy)
                if dist >= 19.2:
                    # Outer flush slate curb ring
                    col = pv[3] if lit < 0 else pv[1]
                elif dist >= 15.8:
                    # Riveted inlaid brass degree ring (muted floor-safe brass/straw tones)
                    col = sw[4] if lit < -8 else (sw[3] if lit < 8 else sw[2])
                elif dist >= 14.5:
                    col = tm[0]
                elif dist >= 5.5:
                    # Recessed dark slate compass bed with radial stone joint lines
                    is_seam = (abs(x - int(cx)) == 0) or (abs(y - int(cy)) == 0)
                    col = tm[1] if is_seam else (tm[3] if ((x + y) % 5 == 0) else tm[2])
                elif dist >= 3.2:
                    # Central copper mooring bullseye collar
                    col = cp[3] if lit < 0 else cp[2]
                else:
                    # Flush recessed iron mooring anchor eye
                    col = kr[1]
                c.px(x, y, col)

    # 8 inlaid brass & copper compass-rose points inside slate disc
    # 4 cardinal points (N, S, E, W)
    c.poly([(23.5, 6.0), (26.0, 19.0), (21.0, 19.0)], sw[4])   # North
    c.vline(23, 7, 18, br[4])
    c.poly([(23.5, 41.0), (26.0, 28.0), (21.0, 28.0)], sw[3])  # South
    c.vline(23, 29, 39, sw[4])
    c.poly([(6.0, 23.5), (19.0, 21.0), (19.0, 26.0)], sw[4])   # West
    c.hline(7, 18, 23, br[4])
    c.poly([(41.0, 23.5), (28.0, 21.0), (28.0, 26.0)], sw[3])  # East
    c.hline(29, 39, 23, sw[4])

    # 4 intercardinal copper points (NW, NE, SW, SE)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        c.line(23 + dx * 4, 23 + dy * 4, 23 + dx * 10, 23 + dy * 10, cp[3])
        c.line(24 + dx * 4, 23 + dy * 4, 24 + dx * 9, 23 + dy * 9, cp[2])

    # Re-stamp central copper bullseye & iron anchor cross-bar cleanly over compass center
    c.ellipse(cx, cy, 4.5, 4.5, cp[2])
    c.ellipse(cx - 0.3, cy - 0.3, 3.8, 3.8, sw[4])
    c.ellipse(cx, cy, 2.4, 2.4, kr[1])
    c.hline(22, 25, 23, pv[4])  # flush steel mooring tie-bar across anchor eye

    # 12 flush rivets spaced around outer brass ring
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        rx = int(round(cx + 17.5 * math.cos(ang)))
        ry = int(round(cy + 17.5 * math.sin(ang)))
        c.px(rx, ry, cp[3] if ry > cy else br[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sp-w01-air-mst", 3, 5, "Class C", make_air_mst),
    ("sp-w01-air-prp", 3, 3, "Class B", make_air_prp),
    ("sp-w01-air-hlm", 3, 2, "Class B", make_air_hlm),
    ("sp-w01-air-tnk", 3, 2, "Class B", make_air_tnk),
    ("sp-w01-air-crn", 3, 4, "Class C", make_air_crn),
    ("sp-w01-air-skf", 4, 2, "Class B", make_air_skf),
    ("sp-w01-air-gnd", 4, 2, "Class B", make_air_gnd),
    ("sp-w01-air-map", 2, 2, "Class B", make_air_map),
    ("sp-w01-air-sgn", 3, 2, "Class B (hang)", make_air_sgn),
    ("sp-w01-air-pad", 3, 3, "Class B (decal)", make_air_pad),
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
    cell_w, cell_h = 340, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SP01 Steampunk Sky-Dock - Batch sp01_b02 Airship Mast, Propeller, Helm, Crane & Skiff (4x QA | fable-city.json)",
        fill=(246, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 30, 48, 255),
            outline=(75, 72, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 44, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 56, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 82, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 82, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 116, 148, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 10
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 40, 62, 255), outline=(120, 116, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sp-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 234, 216, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(172, 168, 192, 255))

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

    verify_against_catalog("sp01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
