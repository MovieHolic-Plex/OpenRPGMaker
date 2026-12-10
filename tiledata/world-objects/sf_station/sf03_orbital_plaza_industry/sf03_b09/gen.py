#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b09.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b09
Title: 우주 해적·밀수꾼 아지트·정비 소품 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked RGBA, pv=0, av=0, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% top plane + front elevation, top-left daylight, soft bottom-right contact shadow)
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
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, ch: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            if x0 + inset <= x1 - inset:
                self.hline(x0 + inset, x1 - inset, y, col)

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

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def ellipse_shadow(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-pir-map (3x2 = 48x32, Class A)
# Battered metal table projecting a flickering amber-and-cyan smuggling route map.
# ---------------------------------------------------------------------------
def make_pir_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    wht = R["white"]
    ink = R["ink"]

    # Soft bottom-right contact shadow under legs & central power core
    c.shadow_rect(5, 28, 12, 30, asp[0])
    c.shadow_rect(37, 28, 45, 30, asp[0])
    c.shadow_rect(11, 27, 39, 29, pav[0])
    c.hline(6, 44, 30, pav[0])

    # Splayed heavy A-frame steel legs & central under-table holo power core (y=19..28)
    # Left leg assembly (x=4..10, y=19..28)
    c.rect(4, 19, 10, 28, kur[1])
    c.rect(5, 20, 9, 27, stl[2])
    c.vline(5, 20, 27, ibu[4])
    c.hline(4, 10, 28, kur[0])
    c.hline(5, 9, 27, stl[1])

    # Right leg assembly (x=37..43, y=19..28)
    c.rect(37, 19, 43, 28, kur[0])
    c.rect(38, 20, 42, 27, stl[1])
    c.vline(38, 20, 27, stl[3])
    c.hline(37, 43, 28, kur[0])

    # Under-table projector capacitor box & cross-strut (x=11..36, y=20..25)
    c.hline(10, 37, 22, kur[2])
    c.hline(10, 37, 23, kur[0])
    c.rect(16, 20, 31, 26, kur[1])
    c.rect(17, 21, 30, 25, stl[1])
    for lx in range(19, 29, 2):
        c.vline(lx, 22, 24, kur[0])
    c.px(29, 22, org[4])
    c.px(18, 22, tel[4])
    # Dangling amber power conduit from right side into core
    c.line(41, 18, 35, 24, org[2])
    c.line(35, 24, 31, 24, org[3])

    # Octagonal chamfered tactical table body:
    # Top plane y=5..15 (11px), Front apron elevation y=16..20 (5px), total table+legs y=5..28 (top ~45%)
    c.chamfer_rect(2, 5, 45, 20, 3, kur[1])
    # Top 3/4 brushed battered steel frame (y=5..15)
    c.chamfer_rect(3, 6, 44, 15, 2, ibu[3])
    c.hline(5, 42, 5, kur[2])
    c.hline(5, 42, 6, ibu[5])  # top-left sunlit rear bevel
    c.vline(3, 8, 13, ibu[5])
    c.vline(44, 8, 13, stl[2])
    c.hline(4, 43, 15, ibu[6])  # crisp front lip highlight

    # Corner armor gusset bolts & battle scratches across steel bezel
    for bx, by in ((5, 7), (42, 7), (5, 14), (42, 14)):
        c.px(bx, by, kur[1])
        c.px(bx + 1, by, wht[4])
    # Scratches & weld burns on battered metal top
    c.line(13, 5, 15, 6, stl[1])
    c.px(16, 6, ibu[6])
    c.line(29, 14, 32, 15, kur[2])
    c.px(33, 15, wht[5])

    # Front elevation apron (y=16..20)
    c.rect(4, 16, 43, 19, stl[2])
    c.hline(4, 43, 16, kur[1])  # under-lip shadow groove
    c.hline(5, 42, 20, kur[0])
    # Left & right corner chamfer faces on front apron
    c.vline(3, 15, 18, stl[3])
    c.vline(44, 15, 18, kur[1])
    # Front apron battered details: hazard ticks, data jack port, scratch gouges
    for hx in (7, 9, 11):
        c.px(hx, 17, org[4])
        c.px(hx + 1, 18, kur[1])
    c.rect(16, 17, 29, 18, kur[2])
    c.px(18, 17, tel[4])
    c.px(20, 17, gls[5])
    c.px(25, 17, org[4])
    c.px(27, 17, red[4])
    c.line(33, 17, 36, 18, kur[1])
    c.px(34, 18, ibu[5])

    # Bolted right-side hacker keypad & decrypter dongle on tabletop (x=38..43, y=8..13)
    c.rect(38, 8, 43, 13, kur[1])
    c.rect(39, 9, 42, 12, stl[2])
    c.px(39, 9, org[4])
    c.px(41, 9, gls[5])
    c.px(39, 11, ibu[5])
    c.px(41, 11, org[5])

    # Recessed dark holo-projector basin (x=6..36, y=7..14)
    c.chamfer_rect(6, 7, 36, 14, 1, ink[0])
    c.hline(7, 35, 7, gls[1])
    c.hline(7, 35, 14, stl[4])
    # Subtle cyan scan-grid lines inside basin
    for gx in range(10, 35, 5):
        c.vline(gx, 8, 13, gls[1])
    c.hline(7, 35, 10, gls[1])
    c.hline(7, 35, 12, gls[2])
    # 4 corner holo-emitter lenses
    for ex, ey in ((7, 8), (35, 8), (7, 13), (35, 13)):
        c.px(ex, ey, gls[5])

    # Volumetric 3/4 Smuggling Route Hologram rising slightly above basin (y=3..13)!
    # Outer cyan sector orbit ellipse & planetary nodes
    for deg in range(0, 360, 14):
        rad = math.radians(deg)
        ox = int(round(21.0 + 11.5 * math.cos(rad)))
        oy = int(round(9.5 + 3.6 * math.sin(rad)))
        if 7 <= ox <= 35 and 4 <= oy <= 13:
            c.px(ox, oy, gls[3] if oy > 9 else gls[4])

    # Cyan primary star / orbital station ring on left (x=10..14, y=8..11)
    c.ellipse(12.0, 9.5, 2.1, 1.5, gls[4])
    c.px(12, 9, gls[6])
    c.px(11, 9, wht[6])

    # Patrol blockade hazard zone in upper-center (red/crimson warning cross)
    c.rect(20, 6, 22, 8, red[2])
    c.px(21, 7, red[4])
    c.px(20, 6, red[3])
    c.px(22, 8, red[3])

    # Cyan target drop-point moon on right (x=30..33, y=7..9)
    c.rect(31, 7, 32, 8, tel[4])
    c.px(31, 7, gls[6])
    c.px(30, 8, tel[3])

    # Flickering AMBER illicit smuggling bypass route snaking below blockade!
    amber_waypoints = [
        (14, 10, org[4]), (15, 11, org[5]), (17, 12, cha[7]),
        (19, 12, org[4]), (21, 12, org[5]), (23, 11, cha[7]),
        (25, 10, org[4]), (27, 9, org[5]), (29, 8, cha[7]),
    ]
    for wx, wy, wcol in amber_waypoints:
        c.px(wx, wy, wcol)
    # Floating holographic height-stalk markers & flickering glitch scanbar above table rim
    c.vline(17, 9, 11, org[3])
    c.px(17, 8, org[5])
    c.vline(27, 5, 8, tel[3])
    c.px(27, 4, gls[6])
    c.hline(18, 24, 4, gls[4])  # floating holo-banner tick above rear bezel
    c.px(25, 4, org[5])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-pir-stash (3x2 = 48x32, Class A)
# Stacked illicit cargo cases half-draped in weathered dark-slate tarp.
# ---------------------------------------------------------------------------
def make_pir_stash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    til = R["tile"]
    kur = R["kuro"]
    tar = R["tarmac"]
    ibu = R["ibushi"]
    stl = R["steel"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]
    pav = R["pavement"]
    wht = R["white"]

    # Soft bottom-right ground contact shadow
    c.shadow_rect(4, 28, 46, 30, asp[0])
    c.hline(6, 45, 31, pav[0])

    # Heavy steel cargo skid pallet under stack (x=3..44, y=25..28)
    c.rect(3, 25, 44, 28, kur[1])
    c.hline(4, 43, 25, stl[3])
    c.hline(4, 43, 26, stl[2])
    # Forklift pockets along front of pallet
    for fx0 in (8, 20, 32):
        c.rect(fx0, 26, fx0 + 5, 27, kur[0])
        c.hline(fx0, fx0 + 5, 28, stl[1])

    # Right-front EXPOSED contraband alloy crate peeking out (x=23..40, y=11..25)
    c.chamfer_rect(23, 11, 40, 25, 1, kur[1])
    # Crate 3/4 top lid (y=11..16)
    c.rect(24, 12, 39, 16, ibu[4])
    c.hline(24, 39, 12, ibu[5])
    c.hline(24, 39, 16, ibu[6])  # front lid edge highlight
    for rx in (27, 32, 36):
        c.vline(rx, 12, 15, stl[2])
        c.vline(rx + 1, 12, 15, ibu[5])
    # Crate front face (y=17..24)
    c.rect(24, 17, 39, 24, stl[2])
    c.hline(24, 39, 17, kur[1])
    # Recessed contraband bio/cryo status strip + hazard markings
    c.rect(26, 19, 37, 22, kur[2])
    c.px(27, 20, gls[6])
    c.px(28, 20, tel[4])
    c.px(29, 20, gls[5])
    # Amber hazard diagonal ticks on right half of crate face
    c.px(33, 20, org[4])
    c.px(34, 21, org[4])
    c.px(36, 20, org[4])
    c.px(37, 21, org[4])
    # Heavy steel corner bumpers
    c.rect(24, 23, 26, 24, ibu[4])
    c.rect(37, 23, 39, 24, ibu[3])

    # Strapped pressurized smuggler cylinder canister on far right of pallet (x=39..44, y=15..25)
    c.rect(40, 15, 44, 25, kur[1])
    c.ellipse(42.0, 15.5, 2.2, 1.4, ibu[5])
    c.rect(40, 16, 44, 24, stl[2])
    c.vline(41, 16, 24, ibu[4])
    c.vline(43, 16, 24, kur[2])
    c.hline(40, 44, 19, org[3])
    c.px(41, 19, org[5])
    c.px(42, 14, gls[5])  # pressure valve LED

    # Weathered dark-slate TARPAULIN draped organically over left & upper-center stacked cases!
    # Irregular stepped top profile: upper lockbox hump (x=12..29, y=3..11) + left crate shoulder (x=4..13, y=7..13)
    # and diagonal draped hem cutting across x=30 (top) down to x=24 (bottom) + pooling skirt at x=2..24, y=26
    for y in range(3, 27):
        # Left edge tapers out slightly toward bottom where tarp pools
        if y < 6:
            x_left = 12 + (6 - y)
        elif y < 9:
            x_left = 5 + (9 - y)
        else:
            x_left = 3 if y < 23 else 2

        # Right diagonal draped tarp edge revealing the exposed crate on right
        if y < 6:
            x_right = 28 - (6 - y)
        elif y <= 14:
            x_right = 29 + (y - 6) // 3
        else:
            x_right = 31 - int((y - 14) * 0.65)

        for x in range(x_left, x_right + 1):
            # Soft dark-slate outline on outer silhouette & diagonal hem
            if x == x_left or y == 3 or (y == 7 and x < 12):
                col = til[1]
            elif x == x_right or y == 26:
                col = kur[0]
            else:
                # 3/4 top planes vs front draped cloth folds
                in_upper_top = (4 <= y <= 8 and 12 <= x <= 28)
                in_left_top = (8 <= y <= 12 and 5 <= x <= 14)
                fold_wave = (x * 2 + y * 3) % 11
                diag_crease = abs((x - 10) - (y - 6)) <= 1 or abs((x - 19) - (y - 5)) <= 1

                if in_upper_top or in_left_top:
                    col = til[4] if fold_wave < 4 else til[3]
                    if y in (4, 8) and x < x_right - 2:
                        col = til[5]  # top-left daylight crest on tarp
                else:
                    # Vertical/diagonal hanging tarp folds
                    if diag_crease:
                        col = til[4] if x < 20 else til[3]
                    elif fold_wave in (0, 1):
                        col = kur[1]  # deep cloth fold trough
                    elif fold_wave in (2, 3, 4):
                        col = til[1]
                    elif fold_wave in (5, 6, 7):
                        col = til[2]
                    else:
                        col = tar[3]
            c.px(x, y, col)

    # Shadow cast by draped tarp edge onto the exposed right crate!
    for y in range(12, 25):
        hem_x = 31 if y <= 14 else 31 - int((y - 14) * 0.65)
        if c.get_a(hem_x + 1, y) == 255:
            c.px(hem_x + 1, y, kur[0])

    # Tarp weathered patch, brass grommets & taut orange bungee tie-down cords
    c.rect(7, 15, 11, 18, tar[2])
    c.hline(7, 11, 15, tar[4])
    # Brass grommet eyelets along tarp bottom & diagonal hem
    for gx, gy in ((5, 24), (12, 24), (19, 24), (25, 21), (28, 15)):
        c.px(gx, gy, cha[6])
        c.px(gx + 1, gy, kur[0])
    # Diagonal taut orange bungee strap holding tarp down across crates to pallet hooks
    c.line(12, 4, 25, 21, org[3])
    c.line(25, 21, 25, 25, org[4])
    c.line(6, 9, 12, 24, org[3])
    c.px(15, 8, org[5])
    c.px(21, 16, org[4])
    c.px(9, 16, wht[3])  # small scuff highlight

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-pir-rig (3x3 = 48x48, Class A)
# Makeshift open-frame computer tower tangled with glowing amber and blue jumper cables.
# ---------------------------------------------------------------------------
def make_pir_rig() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    fol = R["foliage"]
    asp = R["asphalt"]
    pav = R["pavement"]
    ink = R["ink"]
    wht = R["white"]

    # Soft bottom-right ground contact shadow
    c.shadow_rect(5, 43, 45, 46, asp[0])
    c.hline(7, 44, 46, pav[0])

    # Asymmetric 2-bay makeshift open-frame server tower:
    # Left main 19" cracking rack (x=5..26, y=5..44) + Right bolted sub-rack & floor UPS (x=27..42, y=8..44)

    # --- 3/4 TOP PLANE (y=5..15 for main bay, y=8..16 for right sub-bay -> ~27% visible top depth!) ---
    # Left main bay top angle-iron frame (x=5..26, y=5..15)
    c.rect(5, 5, 26, 15, kur[1])
    c.rect(6, 6, 25, 14, stl[3])
    c.hline(6, 25, 6, ibu[5])  # sunlit top rear bar
    c.vline(6, 6, 14, ibu[5])
    c.hline(5, 26, 15, ibu[6])  # crisp front top header rail
    # Twin recessed circular top exhaust fans inside main top plane
    for fcx in (11.5, 20.0):
        c.ellipse(fcx, 10.0, 3.3, 2.4, kur[0])
        c.ellipse(fcx, 10.0, 2.5, 1.8, stl[1])
        c.px(int(fcx), 10, ibu[4])
        c.px(int(fcx) - 1, 9, stl[3])

    # Right sub-rack 3/4 top tray (x=27..41, y=8..16)
    c.rect(27, 8, 41, 16, kur[1])
    c.rect(28, 9, 40, 15, stl[2])
    c.hline(28, 40, 9, ibu[4])
    c.hline(27, 41, 16, ibu[5])

    # Jury-rigged illegal signal decryptor box + twin whip antennas perched on right top (x=29..39, y=2..13)
    c.vline(31, 1, 6, stl[4])
    c.px(31, 1, org[5])  # blinking amber antenna tip
    c.vline(36, 2, 6, stl[3])
    c.px(36, 2, gls[6])  # cyan transceiver tip
    c.rect(29, 6, 39, 13, kur[1])
    c.rect(30, 7, 38, 10, til[4])  # top of signal box
    c.hline(30, 38, 7, til[5])
    c.rect(30, 11, 38, 12, til[2])  # front of signal box
    c.px(31, 11, gls[6])
    c.px(33, 11, org[5])
    c.px(36, 11, blu[4])

    # --- FRONT ELEVATION: LEFT MAIN CRACKING BAY (x=5..26, y=16..44) ---
    c.rect(5, 16, 26, 44, kur[0])
    # Perforated vertical steel rack rails at x=5..6 and x=25..26
    c.rect(5, 16, 6, 44, stl[2])
    c.vline(5, 16, 43, ibu[4])
    c.rect(25, 16, 26, 44, kur[2])
    for ry in range(18, 43, 3):
        c.px(6, ry, kur[0])
        c.px(25, ry, kur[0])

    # Slot 1 (y=17..20): Patch bay switchboard bristling with LEDs
    c.rect(7, 17, 24, 20, kur[2])
    c.hline(7, 24, 17, stl[3])
    for px_x, pcol in ((8, blu[4]), (10, gls[6]), (12, org[5]), (14, blu[5]), (17, org[4]), (19, tel[5]), (22, red[4])):
        c.px(px_x, 18, pcol)
        c.px(px_x, 19, kur[0])

    # Slot 2 (y=21..29): Embedded angled hacker CRT/LCD monitor showing brute-force crack bars!
    c.rect(7, 21, 24, 29, stl[1])
    c.rect(8, 22, 23, 28, ink[0])
    c.hline(8, 22, 23, gls[5])  # cyan header line
    c.hline(8, 18, 25, tel[4])  # hex stream 1
    c.hline(8, 21, 26, org[4])  # amber crack progress bar
    c.px(21, 26, org[5])
    c.hline(9, 15, 27, blu[4])
    c.px(9, 22, wht[5])  # glass reflection

    # Slot 3 & 4 (y=30..42): Open-frame dual GPU hash-cracking blades with copper heatsinks
    for sy in (30, 36):
        c.rect(7, sy, 24, sy + 5, kur[1])
        c.hline(7, 24, sy, stl[3])
        # Exposed copper/brass heatsink fins
        for hx in (9, 11, 13, 15):
            c.vline(hx, sy + 1, sy + 4, cha[5] if hx % 4 == 1 else cha[4])
        # PCB & blinking status LEDs
        c.rect(17, sy + 1, 23, sy + 4, fol[1])
        c.px(18, sy + 2, gls[6])
        c.px(20, sy + 2, org[5])
        c.px(22, sy + 3, blu[4])

    # Base steel foot skids of main bay
    c.rect(4, 43, 8, 44, stl[2])
    c.rect(23, 43, 27, 44, stl[1])

    # --- FRONT ELEVATION: RIGHT SUB-RACK & FLOOR UPS (x=27..43, y=17..44) ---
    # Open angle-iron posts (x=27..28 & x=40..41) leaving visible open-frame gaps!
    c.rect(27, 17, 41, 35, kur[0])
    c.vline(27, 17, 43, stl[2])
    c.vline(40, 17, 35, stl[2])
    c.vline(41, 17, 35, kur[1])

    # Exposed green/teal circuit backplane & oscilloscope bar (y=18..26)
    c.rect(29, 18, 39, 25, fol[1])
    c.hline(29, 39, 18, fol[3])
    for bx, bh in ((30, 3), (32, 5), (34, 2), (36, 4), (38, 3)):
        c.vline(bx, 24 - bh, 24, gls[5] if bh >= 4 else blu[4])
    # Mid shelf decryptor module (y=27..33)
    c.rect(28, 27, 40, 33, stl[1])
    c.hline(28, 40, 27, ibu[4])
    c.rect(30, 29, 38, 31, kur[1])
    c.px(31, 30, org[5])
    c.px(33, 30, org[4])
    c.px(36, 30, gls[6])

    # Heavy floor UPS battery unit sticking out slightly at bottom-right (x=27..44, y=35..44)
    c.rect(27, 35, 44, 44, kur[1])
    c.rect(28, 35, 43, 38, ibu[3])  # 3/4 protruding top of battery unit
    c.hline(28, 43, 35, ibu[5])
    c.rect(28, 39, 43, 43, stl[2])
    c.px(30, 40, org[5])
    c.px(31, 40, org[4])
    c.hline(34, 41, 41, cha[5])  # hazard stripe on UPS

    # --- SIGNATURE TANGLED GLOWING AMBER & BLUE JUMPER CABLES ---
    # Catenary amber jumper loop from patch bay (x=13, y=19) across to right sub-rack (x=32, y=29)
    amber_loop_1 = [
        (13, 19), (14, 21), (16, 23), (19, 25), (22, 27),
        (25, 28), (28, 29), (30, 29), (31, 30),
    ]
    for idx, (cx_p, cy_p) in enumerate(amber_loop_1):
        c.px(cx_p, cy_p, org[5] if idx % 2 == 0 else org[4])

    # Tangled bright blue/cyan jumper cable from top signal box (x=35, y=12) draping down across left GPU bay
    blue_loop_1 = [
        (35, 12), (34, 15), (32, 18), (29, 21), (26, 23),
        (24, 26), (23, 29), (22, 32), (21, 33),
    ]
    for idx, (cx_p, cy_p) in enumerate(blue_loop_1):
        c.px(cx_p, cy_p, gls[5] if idx % 3 == 0 else blu[4])

    # Side amber cable looping off left rack post & floor blue/amber coils (y=36..45)
    for cx_p, cy_p in ((5, 25), (3, 28), (3, 31), (4, 34), (6, 37), (8, 38)):
        c.px(cx_p, cy_p, org[4])
    c.px(3, 29, org[5])
    # Floor cable snaking across base (x=9..29, y=43..45)
    for fx, fy, fcol in [
        (10, 44, blu[4]), (11, 45, blu[5]), (12, 45, gls[5]), (13, 45, blu[4]), (14, 44, blu[3]),
        (18, 43, org[4]), (19, 44, org[5]), (20, 45, cha[6]), (21, 45, org[4]), (22, 44, org[3]),
    ]:
        c.px(fx, fy, fcol)

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-pir-safe (2x2 = 32x32, Class A)
# Scratched heavy titanium lockbox pried open revealing glowing credit chips.
# ---------------------------------------------------------------------------
def make_pir_safe() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    asp = R["asphalt"]
    pav = R["pavement"]
    ink = R["ink"]

    # Soft bottom-right ground contact shadow
    c.shadow_rect(5, 26, 29, 29, asp[0])
    c.hline(7, 28, 30, pav[0])

    # Heavy tilted-back PRIED-OPEN titanium lid (x=4..27, y=2..12)
    c.chamfer_rect(4, 2, 27, 11, 2, kur[1])
    # Sunlit brushed-titanium exterior upper surface of tilted lid (y=3..7)
    c.chamfer_rect(5, 3, 26, 8, 1, ibu[5])
    c.hline(6, 25, 3, cwh[4])  # top-left daylight catch
    # Structural X-stamp reinforcement ribs on lid exterior
    c.hline(8, 23, 5, stl[3])
    c.hline(8, 23, 6, wht[5])
    # Thick armored lid front edge & exposed locking bolts (y=8..10)
    c.rect(5, 8, 26, 10, stl[3])
    c.hline(5, 26, 8, cwh[5])
    # Protruding sheared steel locking pins on underside of pried lid
    c.rect(9, 10, 10, 11, cwh[4])
    c.rect(21, 10, 22, 11, cwh[4])
    # Dark shadowed inner lid underside cavity (y=10..12)
    c.rect(6, 10, 25, 12, kur[0])

    # Lower armored vault body (x=4..27, y=11..27)
    c.chamfer_rect(4, 11, 27, 27, 2, kur[0])
    # Vault rim flange surrounding open interior (y=11..16)
    c.rect(5, 12, 26, 16, ibu[4])
    c.vline(5, 12, 16, cwh[4])
    c.vline(26, 12, 16, stl[2])

    # GLOWING INTERIOR CAVITY packed with stolen Galactic Credit Chips (x=7..24, y=11..15)!
    c.rect(7, 11, 24, 15, ink[0])
    # Left & right stacks of glowing cyan & golden-amber credit chips/bars
    # Cyan credit stacks
    c.rect(8, 12, 11, 14, gls[5])
    c.hline(8, 11, 12, gls[6])
    c.px(9, 12, wht[6])
    c.rect(19, 12, 23, 14, tel[4])
    c.hline(19, 22, 12, gls[6])
    c.px(20, 13, wht[6])
    # Golden-amber high-denomination credit ingots in center
    c.rect(12, 11, 17, 14, org[4])
    c.hline(13, 16, 11, org[5])
    c.px(14, 11, wht[6])
    c.px(15, 13, cha[7])
    c.px(18, 14, gls[5])
    # Upward cyan/amber bounce light on safe rim
    c.hline(7, 24, 15, ibu[6])
    c.px(10, 15, gls[5])
    c.px(14, 15, org[5])
    c.px(21, 15, gls[5])

    # Front elevation of heavy scratched titanium safe (x=5..26, y=16..26)
    c.rect(5, 16, 26, 26, ibu[3])
    c.hline(5, 26, 16, kur[1])  # upper rim overhang shadow
    # Heavy corner titanium bumper gussets
    c.rect(5, 17, 8, 26, ibu[4])
    c.vline(5, 17, 25, cwh[4])
    c.rect(23, 17, 26, 26, stl[2])
    c.hline(6, 25, 26, kur[1])

    # Busted electronic keypad lockbox in front center (x=13..18, y=17..22) — pried & sparking!
    c.rect(13, 17, 18, 22, kur[0])
    c.rect(14, 18, 17, 21, kur[2])
    c.px(14, 18, red[4])  # breached fault LED
    c.px(16, 19, gls[4])  # cracked keypad screen
    # Dangling severed amber lock wire
    c.px(15, 22, org[4])
    c.px(16, 23, org[5])

    # Deep diagonal claw/torch scratches & pry scorch marks across front titanium armor!
    c.line(8, 18, 12, 22, kur[1])
    c.line(8, 19, 12, 23, cwh[5])  # bright gouged titanium burr edge
    c.line(19, 20, 22, 22, kur[1])
    c.px(20, 22, cwh[4])
    c.px(12, 17, cha[4])  # torch scorch next to lock

    # Discarded pirate red-and-steel prybar lying at front-left base (x=1..10, y=26..29)
    c.line(2, 29, 9, 26, red[3])
    c.line(2, 28, 8, 26, red[4])
    c.px(1, 29, cwh[4])  # curved steel crowbar claw tip
    c.px(2, 30, kur[0])
    c.px(9, 26, cwh[5])  # chisel prying end

    # Spilled glowing credit chips on floor at front-right (x=24..29, y=27..29)
    c.rect(24, 28, 26, 29, gls[5])
    c.px(24, 28, wht[6])
    c.rect(28, 27, 29, 28, org[5])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-pir-bar (3x2 = 48x32, Class A)
# Welded scrap-metal hideout bar lined with mismatched neon bottles and mugs.
# ---------------------------------------------------------------------------
def make_pir_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    til = R["tile"]
    cha = R["cha"]
    flw = R["floorwood"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    pnk = R["pink"]
    grn = R["green"]
    wht = R["white"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Soft bottom-right ground contact shadow
    c.shadow_rect(4, 27, 46, 30, asp[0])
    c.hline(6, 45, 30, pav[0])

    # L-shaped chamfered hideout bar silhouette:
    # Left return wing (x=2..10, y=4..25) + Main front counter (x=2..45, y=7..27)
    c.chamfer_rect(2, 4, 11, 16, 1, kur[1])
    c.chamfer_rect(2, 7, 45, 27, 2, kur[0])

    # --- 3/4 TOP COUNTERTOP (y=5..15, ~43% visible top plane) ---
    # Left return wing top (x=3..10, y=5..14)
    c.rect(3, 5, 10, 14, ibu[4])
    c.hline(3, 10, 5, ibu[5])
    c.vline(3, 5, 14, ibu[5])
    # Main bar counter top (x=3..44, y=8..14) — patched brushed hull duralumin + salvaged wood slab
    c.rect(3, 8, 22, 14, ibu[4])
    c.rect(23, 8, 34, 14, flw[3])  # salvaged dark timber slab welded into middle!
    c.hline(23, 34, 8, flw[4])
    c.rect(35, 8, 44, 14, stl[3])
    # Top-left highlight & welded seam rivets across counter
    c.hline(10, 43, 8, ibu[5])
    c.hline(23, 34, 8, flw[4])
    c.hline(4, 43, 14, ibu[6])  # bright front bar lip
    c.hline(23, 34, 14, flw[5])
    c.vline(22, 8, 14, kur[1])  # weld seam 1
    c.vline(34, 8, 14, kur[1])  # weld seam 2
    for ry in (9, 13):
        c.px(21, ry, wht[4])
        c.px(35, ry, wht[4])

    # --- FRONT ELEVATION: MISMATCHED WELDED SCRAP HULL PLATES (y=15..26) ---
    # Under-counter overhang shadow & jury-rigged neon strip (y=15..16)
    c.hline(3, 44, 15, kur[0])
    c.hline(6, 19, 16, tel[4])  # cyan under-bar LED glow left
    c.hline(25, 39, 16, org[4])  # amber under-bar LED glow right

    # Panel 1 (Left x=3..16, y=17..26): salvaged slate-navy corrugated hull bulkhead
    c.rect(3, 17, 16, 26, til[2])
    c.vline(3, 16, 25, til[4])
    for cx_r in range(5, 16, 3):
        c.vline(cx_r, 17, 25, til[1])
        c.vline(cx_r + 1, 17, 25, til[3])

    # Vertical messy weld seam between Panel 1 & Panel 2 (x=17)
    c.vline(17, 16, 26, kur[0])
    for wy in (18, 20, 22, 24):
        c.px(17, wy, cha[5])

    # Panel 2 (Center x=18..31, y=17..26): weathered bronze-rust armor plate with bolted patch
    c.rect(18, 17, 31, 26, cha[3])
    c.hline(18, 31, 17, cha[4])
    c.rect(21, 19, 28, 23, ibu[3])  # riveted steel repair patch
    c.frame(21, 19, 28, 23, kur[1])
    c.px(22, 20, ibu[5])
    c.px(27, 20, ibu[5])
    # Stenciled amber hazard stripes on patch
    c.px(23, 21, org[4])
    c.px(25, 21, org[4])
    c.px(26, 22, org[3])

    # Vertical weld seam between Panel 2 & Panel 3 (x=32)
    c.vline(32, 16, 26, kur[0])
    for wy in (17, 21, 23):
        c.px(32, wy, ibu[5])

    # Panel 3 (Right x=33..44, y=17..26): dark gunmetal ribbed panel with vent louvers
    c.rect(33, 17, 44, 26, kur[2])
    for ly in (19, 21, 23):
        c.hline(35, 42, ly, kur[0])
        c.hline(35, 42, ly + 1, stl[3])

    # Heavy salvaged iron foot-rail pipe across front base (x=5..43, y=25..27)
    for bx in (7, 20, 31, 41):
        c.rect(bx, 24, bx + 1, 27, kur[0])
    c.hline(5, 43, 25, ibu[5])
    c.hline(5, 43, 26, stl[2])

    # --- MISMATCHED NEON BOTTLES, MUGS & SALVAGED DRAFT TAP ON BAR TOP ---
    # 1) Left return wing: small green absinthe bottle (x=5..7, y=2..8)
    c.rect(5, 4, 7, 8, grn[2])
    c.vline(5, 4, 7, grn[4])
    c.px(6, 2, wht[4])
    c.px(6, 3, grn[5])

    # 2) Tall glowing cyan neon synth-liquor bottle (x=12..14, y=2..11)
    c.px(13, 2, org[4])  # cork
    c.vline(13, 3, 4, gls[5])
    c.rect(12, 5, 14, 11, gls[3])
    c.vline(12, 5, 10, gls[6])
    c.px(13, 7, wht[6])
    c.hline(12, 14, 11, kur[1])

    # 3) Squat neon-pink/magenta contraband bottle (x=16..19, y=5..12)
    c.hline(17, 18, 5, wht[5])
    c.rect(16, 7, 19, 11, pnk[2])
    c.rect(17, 6, 18, 10, pnk[4])
    c.px(17, 8, pnk[5])
    c.hline(16, 19, 12, kur[1])

    # 4) Frothy heavy steel synth-ale mug in center (x=24..28, y=6..12)
    c.rect(24, 7, 27, 12, stl[2])
    c.vline(24, 7, 11, ibu[5])
    c.hline(24, 27, 6, wht[6])  # frothy foam head
    c.px(25, 7, wht[5])
    c.vline(28, 8, 11, stl[4])  # mug handle

    # 5) Glowing amber whiskey decanter bottle (x=30..32, y=4..11)
    c.px(31, 4, cha[6])
    c.rect(30, 6, 32, 11, org[3])
    c.vline(30, 6, 10, org[5])
    c.px(31, 8, cha[7])

    # 6) Right end: salvaged pipe dual-tap draft dispenser & drip grate (x=36..42, y=2..12)
    c.rect(36, 10, 42, 12, kur[1])  # drip grate
    c.hline(37, 41, 11, stl[3])
    c.rect(38, 3, 40, 10, stl[3])  # vertical chrome pipe tower
    c.vline(38, 3, 10, ibu[6])
    c.hline(36, 40, 3, ibu[5])
    # Dual tap handles (amber & cyan)
    c.vline(36, 2, 4, org[5])
    c.px(36, 5, cha[6])
    c.vline(41, 2, 4, gls[6])
    c.px(41, 5, stl[5])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-pir-gun (3x2 = 48x32, Class A, hang=True)
# Rugged pegboard wall rack hung with modified futuristic blasters and scopes.
# Wall-mounted (hang=True): crisp wall-mounted frame, 3px top ledge, tight wall shadow, zero floor legs.
# ---------------------------------------------------------------------------
def make_pir_gun() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Tight wall-mount drop shadow on right & bottom edge (no floor shadow!)
    c.vline(46, 4, 29, asp[0])
    c.hline(4, 46, 29, asp[0])

    # Heavy steel wall-rack outer frame (x=2..45, y=2..28)
    c.rect(2, 2, 45, 28, kur[0])
    # 3px 3/4 top steel header rail (y=2..4) so it sits cleanly in 3/4 room walls
    c.rect(3, 2, 44, 3, ibu[5])
    c.hline(3, 44, 4, cwh[5])
    # Side & bottom frame rails
    c.rect(2, 4, 4, 27, stl[3])
    c.vline(2, 3, 27, ibu[4])
    c.rect(43, 4, 45, 27, stl[2])
    c.rect(3, 26, 44, 28, stl[2])
    c.hline(4, 43, 26, ibu[4])

    # 4 heavy bolted wall-mounting corner brackets
    for bx, by in ((3, 3), (43, 3), (3, 26), (43, 26)):
        c.rect(bx, by, bx + 1, by + 1, kur[1])
        c.px(bx, by, wht[5])

    # Recessed dark gunmetal perforated pegboard field (x=5..42, y=5..25)
    c.rect(5, 5, 42, 25, kur[1])
    c.hline(5, 42, 5, asp[0])  # top inner frame recess shadow
    c.vline(5, 5, 25, asp[0])
    # Regular perforated peg-hole grid across board
    for py in range(7, 25, 3):
        for px_x in range(7, 42, 3):
            c.px(px_x, py, asp[0])
            c.px(px_x + 1, py, kur[2])

    # Vertical divider strip separating main rifle bays (x=5..32) from sidearm/ammo bay (x=34..42)
    c.vline(33, 5, 25, stl[2])

    # --- WEAPON 1 (Upper bay x=6..31, y=6..14): Modded Long Plasma Carbine with Amber Tactical Scope ---
    # Wall J-hooks under rifle
    c.px(12, 13, ibu[5])
    c.px(24, 13, ibu[5])
    # Drop shadow on pegboard
    c.hline(7, 31, 12, asp[0])
    # Skeletonized tactical stock (x=6..11, y=9..13)
    c.rect(6, 9, 8, 13, kur[2])
    c.vline(6, 9, 13, stl[4])
    c.hline(8, 11, 9, stl[3])
    c.hline(8, 11, 12, kur[2])
    # Receiver & pistol grip (x=12..21, y=9..14)
    c.rect(12, 9, 21, 11, ibu[4])
    c.hline(12, 21, 9, cwh[4])
    c.rect(13, 12, 14, 14, cha[4])  # pistol grip
    c.rect(17, 12, 19, 14, stl[2])  # angled magazine with cyan charge dot
    c.px(18, 13, gls[6])
    # Top-mounted amber optic scope (x=14..21, y=6..8)
    c.rect(14, 6, 21, 7, kur[2])
    c.hline(15, 20, 6, stl[4])
    c.px(14, 7, org[5])  # rear amber eyepiece
    c.px(21, 6, org[5])  # front glowing amber objective lens
    c.px(21, 7, cha[7])
    c.px(16, 8, stl[3])
    c.px(19, 8, stl[3])
    # Glowing cyan plasma accelerator barrel & muzzle brake (x=22..31, y=9..11)
    c.rect(22, 9, 28, 11, stl[2])
    for cx_c in (23, 25, 27):
        c.vline(cx_c, 9, 10, gls[6])
        c.px(cx_c, 11, tel[4])
    c.rect(29, 9, 31, 11, ibu[5])  # heavy compensator muzzle
    c.px(31, 10, kur[0])

    # --- WEAPON 2 (Lower-left bay x=6..25, y=16..24): Heavy Breacher Scatter-Blaster + Red Laser ---
    c.px(11, 23, ibu[5])
    c.px(20, 23, ibu[5])
    # Warm worn wood/leather sawed-off grip (x=6..10, y=19..24)
    c.line(6, 23, 9, 19, cha[4])
    c.line(7, 24, 10, 20, cha[5])
    c.px(6, 24, cha[3])
    # Chunky twin-barrel receiver & vented heat shroud (x=10..24, y=17..21)
    c.rect(10, 17, 24, 21, stl[2])
    c.hline(10, 23, 17, ibu[5])
    c.hline(11, 24, 19, kur[0])  # twin barrel groove
    for vx in (15, 18, 21):
        c.px(vx, 18, kur[0])
    c.vline(24, 17, 21, ibu[4])
    # Under-barrel crimson laser targeter module (x=18..22, y=21..22)
    c.rect(18, 21, 22, 22, kur[2])
    c.px(22, 22, red[4])
    c.px(23, 22, red[5])
    # Spare detached tactical thermal scope clipped at x=27..31, y=18..23
    c.rect(27, 19, 31, 21, stl[3])
    c.hline(27, 31, 19, ibu[5])
    c.px(27, 20, gls[6])
    c.px(31, 20, org[5])
    c.px(29, 22, ibu[4])

    # --- RIGHT BAY (x=35..41, y=6..24): Outlaw Sidearm Pistol & Glowing Power Cells ---
    # Holstered/hooked smuggler blaster pistol (x=35..41, y=7..13)
    c.rect(35, 8, 41, 10, ibu[4])
    c.hline(35, 41, 8, cwh[5])
    c.px(41, 9, tel[5])  # glowing barrel tip
    c.rect(35, 11, 37, 13, cha[4])  # grip
    c.px(38, 7, org[5])  # micro reflex sight

    # Twin spare glowing energy cell magazines clipped vertically (y=16..24)
    # Cyan power cell (x=35..37)
    c.rect(35, 16, 37, 24, kur[2])
    c.hline(35, 37, 16, ibu[5])
    c.vline(36, 18, 22, gls[6])
    # Amber high-output power cell (x=39..41)
    c.rect(39, 16, 41, 24, kur[2])
    c.hline(39, 41, 16, ibu[5])
    c.vline(40, 18, 22, org[5])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-pir-drone (2x2 = 32x32, Class A)
# Cluttered bench with a repainted combat drone fitted with extra sensor pods.
# ---------------------------------------------------------------------------
def make_pir_drone() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]
    pav = R["pavement"]
    ink = R["ink"]

    # Soft bottom-right ground contact shadow
    c.shadow_rect(4, 27, 30, 29, asp[0])
    c.hline(5, 29, 30, pav[0])

    # --- MECHANIC WORKBENCH (x=2..29, y=10..28) ---
    # Steel bench legs (x=3..6 and x=25..28, y=19..28)
    c.rect(3, 19, 6, 28, kur[1])
    c.vline(4, 20, 27, stl[3])
    c.rect(25, 19, 28, 28, kur[0])
    c.vline(26, 20, 27, stl[2])

    # Lower crossbar tool shelf (x=6..25, y=23..26) with blue power pack & parts bin
    c.rect(6, 24, 25, 26, kur[1])
    c.hline(6, 25, 24, stl[3])
    # Blue battery diagnostic brick & red spare-parts bin on lower shelf
    c.rect(8, 21, 13, 24, blu[2])
    c.hline(8, 13, 21, blu[4])
    c.px(9, 22, gls[6])
    c.rect(17, 22, 22, 24, red[2])
    c.hline(17, 22, 22, red[4])

    # Bench 3/4 tabletop (x=2..29, y=10..17) + Front tool apron (y=18..20)
    c.chamfer_rect(2, 10, 29, 20, 1, kur[0])
    # Top surface: steel frame + dark anti-static soldering mat (x=5..26, y=11..16)
    c.rect(3, 11, 28, 17, ibu[4])
    c.hline(3, 28, 11, ibu[5])
    c.rect(5, 12, 26, 16, til[1])  # dark slate work mat
    c.hline(3, 28, 17, ibu[6])  # crisp front bench lip
    # Front apron drawer & power switch (y=18..20)
    c.rect(3, 18, 28, 20, stl[2])
    c.rect(9, 18, 20, 19, kur[2])
    c.hline(13, 16, 19, ibu[5])  # drawer pull
    c.px(6, 19, org[5])
    c.px(24, 19, tel[4])

    # Bench clutter: front-left mini bench vise (x=2..6, y=13..17) & right diagnostic datapad (x=23..28, y=12..16)
    c.rect(2, 13, 5, 16, stl[3])
    c.hline(2, 5, 13, cwh[4])
    c.px(1, 15, ibu[5])  # vise screw handle
    # Diagnostic datapad on right corner
    c.rect(23, 12, 27, 15, kur[1])
    c.rect(24, 13, 26, 14, gls[5])
    c.px(24, 13, wht[6])

    # --- REPAINTED MODDED COMBAT DRONE ON BENCH (x=5..24, y=1..15) ---
    # Drone shadow on workbench mat
    c.rect(8, 13, 22, 15, kur[0])

    # Stubby angled left & right thruster/rotor pods (x=5..9, y=8..13 and x=20..24, y=7..12)
    # Left thruster pod
    c.rect(5, 8, 9, 13, kur[1])
    c.rect(6, 9, 8, 11, stl[3])
    c.hline(5, 8, 8, ibu[5])
    c.px(6, 12, gls[5])  # thruster vent glow
    # Right thruster pod
    c.rect(20, 7, 24, 12, kur[1])
    c.rect(21, 8, 23, 10, stl[2])
    c.hline(20, 23, 7, ibu[4])
    c.px(22, 11, gls[5])

    # Micro whip antenna mast on rear-right of drone (x=18, y=1..3)
    c.vline(18, 1, 4, stl[4])
    c.px(18, 1, org[5])

    # Extra jury-rigged CYAN SENSOR POD bolted asymmetrically onto drone's left shoulder (x=7..11, y=4..8)!
    c.rect(7, 4, 11, 8, kur[1])
    c.rect(8, 5, 10, 7, ibu[4])
    c.hline(8, 10, 4, cwh[5])
    c.rect(8, 6, 9, 7, gls[6])  # bright cyan aftermarket sensor lens
    c.px(8, 6, wht[6])

    # Main bulbous armored drone carapace (x=9..21, y=3..13) — repainted slate-navy + outlaw orange war-stripe!
    c.ellipse(15.0, 8.2, 6.0, 4.8, kur[0])
    for y in range(4, 13):
        for x in range(10, 21):
            dx = (x - 15.0) / 5.4
            dy = (y - 8.2) / 4.2
            if dx * dx + dy * dy <= 1.0:
                # Diagonal repainted pirate orange war-stripe across top carapace!
                if 1 <= (x - y) <= 3 and y <= 9:
                    col = org[5] if y <= 6 else org[4]
                elif dx + dy < -0.45:
                    col = til[4]
                elif dx + dy < 0.25:
                    col = til[3]
                else:
                    col = til[2]
                c.px(x, y, col)

    # Armored front visor slit with menacing glowing RED targeting optic (x=11..19, y=8..11)
    c.rect(11, 8, 19, 11, ink[0])
    c.hline(12, 18, 8, stl[3])
    c.rect(14, 9, 16, 10, red[4])
    c.px(14, 9, red[5])
    c.px(15, 9, wht[5])
    c.px(12, 10, org[4])  # sub-laser dot

    # Open side service hatch trailing amber & cyan jumper wires to the datapad!
    c.px(19, 11, cha[6])
    c.line(19, 12, 23, 14, org[4])
    c.px(21, 13, gls[5])
    # Micro spanner tool lying at front-left of mat (x=7..10, y=15)
    c.hline(7, 10, 15, cwh[4])
    c.px(7, 15, wht[6])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-pir-chair (2x2 = 32x32, Class A)
# Salvaged pilot ejection seat bolted to a scrap steel swivel base.
# ---------------------------------------------------------------------------
def make_pir_chair() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    tar = R["tarmac"]
    cha = R["cha"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    cwh = R["coolwhite"]
    wht = R["white"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Soft bottom-right ground contact shadow under spider base
    c.ellipse_shadow(16.5, 27.5, 11.5, 3.0, asp[0])
    c.hline(7, 26, 30, pav[0])

    # --- SCRAP-STEEL 4-PRONG SWIVEL SPIDER BASE (x=5..26, y=21..29) ---
    # Rear-left & rear-right steel legs
    c.line(14, 24, 6, 26, stl[2])
    c.line(17, 24, 25, 26, kur[2])
    # Front-left & front-right splayed welded legs with bolted floor pads
    c.line(14, 25, 6, 28, ibu[4])
    c.line(14, 26, 7, 29, kur[1])
    c.rect(5, 28, 7, 29, stl[3])
    c.line(17, 25, 25, 28, stl[2])
    c.line(17, 26, 24, 29, kur[0])
    c.rect(24, 28, 26, 29, stl[2])
    # Central hydraulic swivel piston column & welded flange collar (x=13..18, y=21..26)
    c.rect(13, 22, 18, 26, kur[1])
    c.rect(14, 21, 17, 25, stl[3])
    c.vline(14, 21, 25, ibu[5])
    c.hline(12, 19, 24, ibu[4])

    # --- SALVAGED STARFIGHTER EJECTION SEAT (x=4..27, y=1..22) ---
    # Twin overhead amber/yellow ejection pull-handle loops (y=1..3)!
    c.frame(11, 1, 14, 3, org[4])
    c.px(11, 1, org[5])
    c.px(12, 2, None)
    c.px(13, 2, None)
    c.frame(17, 1, 20, 3, org[4])
    c.px(17, 1, org[5])
    c.px(18, 2, None)
    c.px(19, 2, None)

    # Armored parachute headrest housing & protective side ears (x=8..23, y=3..9)
    c.chamfer_rect(8, 3, 23, 9, 1, kur[1])
    c.rect(9, 4, 22, 8, ibu[4])
    c.hline(9, 22, 4, cwh[4])  # 3/4 top edge of headrest pod
    # Twin dark padded head cushions
    c.rect(11, 5, 14, 8, tar[2])
    c.rect(17, 5, 20, 8, tar[2])
    c.vline(15, 4, 8, stl[2])
    # Stenciled amber/dark danger chevrons on left & right headrest wings
    for hy in (5, 7):
        c.px(9, hy, org[4])
        c.px(22, hy, org[3])

    # High-back contoured ejection seat shell & quilted flight backrest (x=7..24, y=9..17)
    c.rect(7, 9, 24, 17, kur[1])
    # Armored side rails of seat frame
    c.rect(7, 9, 9, 16, stl[3])
    c.vline(7, 9, 16, ibu[5])
    c.rect(22, 9, 24, 16, stl[2])
    # Ribbed dark flight backrest cushion (x=10..21, y=9..16)
    c.rect(10, 9, 21, 16, tar[2])
    for ry in (10, 12, 14):
        c.hline(10, 21, ry, tar[3])
        c.hline(10, 21, ry + 1, kur[1])
    # Worn brown leather repair patch on upper-right cushion
    c.rect(17, 10, 20, 12, cha[4])
    c.px(18, 10, cha[5])

    # 4-point white/silver pilot harness straps crossing into central amber quick-release buckle!
    c.line(11, 9, 14, 14, cwh[4])
    c.line(12, 9, 15, 14, wht[5])
    c.line(20, 9, 17, 14, cwh[3])
    c.line(19, 9, 16, 14, cwh[4])
    c.rect(14, 13, 17, 15, kur[0])
    c.rect(15, 13, 16, 14, org[5])  # central harness release disc

    # Severed green/teal ribbed pilot oxygen hose hanging off left rail (x=3..6, y=14..22)
    for hx, hy in ((6, 14), (4, 15), (3, 17), (3, 19), (4, 21)):
        c.px(hx, hy, tel[3])
        c.px(hx, hy + 1, tel[1])
    c.px(4, 22, ibu[5])  # metal hose coupling

    # Heavy bolted steel armrests (Left x=4..8, Right x=23..27, y=13..19)
    # Left armrest
    c.rect(4, 13, 8, 18, kur[1])
    c.rect(5, 13, 8, 15, ibu[5])  # 3/4 armrest top
    c.rect(5, 16, 7, 18, stl[2])
    # Right armrest with salvaged mini flight-stick & glowing console buttons!
    c.rect(23, 13, 27, 18, kur[0])
    c.rect(23, 13, 26, 15, ibu[4])
    c.rect(24, 16, 26, 18, stl[2])
    c.vline(25, 11, 13, kur[2])  # mini side-stick
    c.px(25, 11, red[4])  # fire trigger button tip
    c.px(24, 14, gls[6])  # armrest status LED

    # Deep 3/4 contoured seat pan & padded thigh bolsters (x=7..24, y=16..21)
    c.chamfer_rect(7, 16, 24, 21, 1, kur[0])
    # Left & right raised thigh bolsters
    c.rect(8, 16, 11, 19, cha[4])
    c.hline(8, 11, 16, cha[5])
    c.rect(20, 16, 23, 19, cha[3])
    # Center seat cushion top plane (x=12..19, y=16..19)
    c.rect(12, 16, 19, 19, tar[3])
    c.hline(12, 19, 16, tar[4])
    # Front seat pan steel apron & lower yellow/amber bailout handle between knees (y=19..21)
    c.rect(8, 20, 23, 21, stl[2])
    c.hline(14, 17, 20, org[5])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-pir-crate (3x2 = 48x32, Class A)
# Long low matte-dark smuggler weapons case with twin glowing red latches.
# ---------------------------------------------------------------------------
def make_pir_crate() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    stl = R["steel"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    red = R["red"]
    aka = R["aka"]
    pnk = R["pink"]
    wht = R["white"]

    # Soft bottom-right ground contact shadow
    c.shadow_rect(4, 26, 46, 29, asp[0])
    c.hline(6, 45, 30, pav[0])

    # Long low-profile stealth tactical weapons coffin (x=2..45, y=8..27)
    # Chamfered octagonal footprint so it is never a boxy rectangle
    c.chamfer_rect(2, 8, 45, 27, 3, kur[0])

    # --- 3/4 TOP LID PLANE (y=8..16, 9px top plane out of 20px case height = 45%) ---
    c.chamfer_rect(3, 9, 44, 16, 2, tar[2])
    # Matte-dark top-left bevel sheen
    c.hline(5, 42, 9, tar[4])
    c.line(3, 11, 5, 9, tar[4])
    c.vline(3, 11, 14, tar[3])
    # Recessed matte stealth inner lid panels
    c.rect(6, 10, 41, 15, asp[2])
    c.hline(5, 42, 16, kur[4])  # crisp 3/4 front lid chamfer highlight

    # Three protruding transverse shock-armor ribs wrapping over top & front!
    for rx0 in (8, 22, 36):
        # Protruding 1px above lid line for sculpted non-flat silhouette!
        c.rect(rx0, 8, rx0 + 3, 16, kur[3])
        c.hline(rx0, rx0 + 3, 8, kur[4])
        c.vline(rx0, 9, 16, ibu[4])
        c.vline(rx0 + 3, 9, 16, kur[1])

    # Filed-off / acid-scrubbed unmarked black-market serial plate on left lid panel (x=13..19, y=11..13)
    c.rect(13, 11, 19, 13, stl[2])
    c.line(14, 11, 18, 13, ibu[4])  # scratch marks erasing serial ID
    c.px(16, 12, kur[1])

    # Recessed stealth top carry-bar in center-right panel (x=27..34, y=12..14)
    c.rect(27, 12, 34, 14, kur[0])
    c.hline(28, 33, 13, stl[3])

    # --- FRONT ELEVATION (y=17..27) ---
    c.chamfer_rect(3, 17, 44, 26, 1, kur[1])
    # Heavy weatherproof gasket seam between lid & lower tub (y=17..18)
    c.hline(3, 44, 17, kur[0])
    c.hline(4, 43, 18, kur[2])

    # Lower front armor wall & wrap-around vertical shock ribs
    c.rect(4, 19, 43, 25, asp[1])
    for rx0 in (8, 22, 36):
        c.rect(rx0, 18, rx0 + 3, 26, kur[2])
        c.vline(rx0, 18, 26, kur[3])
        c.vline(rx0 + 3, 18, 26, kur[0])

    # Heavy octagonal corner skid bumpers (left x=3..7, right x=40..44, y=21..27)
    c.rect(3, 21, 7, 26, kur[2])
    c.vline(3, 21, 25, kur[3])
    c.hline(4, 7, 27, kur[0])
    c.rect(40, 21, 44, 26, kur[1])
    c.hline(40, 43, 27, kur[0])

    # Center atmospheric purge valve & recessed fold-down front haul handle (x=22..25, y=20..23)
    c.rect(23, 20, 24, 21, ibu[4])
    c.px(23, 20, wht[4])

    # --- TWIN GLOWING RED BIOMETRIC LATCHES (x=13..18 and x=29..34, y=17..23) ---
    for lx0 in (13, 29):
        # Armored recessed latch housing
        c.rect(lx0, 17, lx0 + 5, 23, kur[0])
        c.frame(lx0, 17, lx0 + 5, 23, kur[3])
        # Subtle crimson bounce glow on surrounding latch bezel
        c.hline(lx0 + 1, lx0 + 4, 17, red[1])
        c.hline(lx0 + 1, lx0 + 4, 23, red[1])
        # Intense glowing crimson-red locking bar & laser status core
        c.rect(lx0 + 1, 18, lx0 + 4, 22, red[2])
        c.rect(lx0 + 1, 19, lx0 + 4, 21, red[4])
        c.hline(lx0 + 2, lx0 + 3, 19, red[5])
        c.px(lx0 + 2, 19, pnk[5])  # hot specular core
        c.px(lx0 + 3, 21, aka[5])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-pir-mark-dc (2x2 = 32x32, Class C, decal=True)
# Walkable stenciled cyan-and-white outlaw faction emblem on metal decking.
# Flat on deck: zero vertical wall extrusion, zero drop shadow, flush walkable contrast.
# ---------------------------------------------------------------------------
def make_pir_mark_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    pav = R["pavement"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]

    # Flush octagonal metal deck plate inlay (x=2..29, y=2..29) — lies completely flat on deck
    c.chamfer_rect(2, 2, 29, 29, 5, pav[1])
    c.chamfer_rect(3, 3, 28, 28, 4, pav[2])
    c.chamfer_rect(4, 4, 27, 27, 4, stl[2])

    # Subtle low-contrast walkable diamond-tread metal decking texture & panel seam
    for y in range(4, 28):
        for x in range(4, 28):
            if c.get_a(x, y) == 255:
                if x == 15 or x == 16:
                    # Subtle flush deck plate seam down center
                    if x == 15:
                        c.px(x, y, pav[1])
                    else:
                        c.px(x, y, stl[3])
                elif (x + y) % 4 == 0 and (x - y) % 4 == 0:
                    c.px(x, y, pav[3])

    # 4 flush corner deck hex-rivets
    for rx, ry in ((7, 5), (24, 5), (7, 26), (24, 26)):
        c.px(rx, ry, pav[1])
        c.px(rx + 1, ry, ibu[4])

    # --- STENCILED CYAN & COOL-WHITE OUTLAW SKULL FACTION EMBLEM (flat spray paint) ---
    cx, cy = 15.5, 15.5

    # 1) Outer broken-stencil cyan targeting / orbital ring (radius ~10.8, 4 cardinal stencil bridges!)
    for deg in range(0, 360, 5):
        # Leave 4 authentic spray-stencil bridge gaps at 0, 90, 180, 270 deg
        if any(abs((deg - g + 180) % 360 - 180) <= 12 for g in (0, 90, 180, 270)):
            continue
        rad = math.radians(deg)
        rx = int(round(cx + 10.6 * math.cos(rad)))
        ry = int(round(cy + 10.6 * math.sin(rad)))
        c.px(rx, ry, tel[4] if (deg // 15) % 2 == 0 else gls[4])

    # 2) Crossed diagonal pirate wrenches / cutlass blades behind skull (stenciled cyan & silver-white)
    for d in range(-9, 10):
        if abs(d) >= 5:
            # Blade/wrench 1 (\)
            x1, y1 = int(round(cx + d)), int(round(cy + d))
            c.px(x1, y1, gls[5])
            c.px(x1 + 1, y1, gls[3])
            # Blade/wrench 2 (/)
            x2, y2 = int(round(cx - d)), int(round(cy + d))
            c.px(x2, y2, gls[5])
            c.px(x2 - 1, y2, tel[3])
    # Stenciled wrench jaws / hilt tips at the 4 diagonal ends
    for wx, wy in ((7, 7), (24, 7), (7, 24), (24, 24)):
        c.px(wx, wy, cwh[3])
        c.px(wx + (1 if wx < 16 else -1), wy, tel[4])

    # 3) Stylized stenciled Cyber-Outlaw Skull (x=10..21, y=7..23)
    # Cranium dome (x=10..21, y=7..15)
    c.chamfer_rect(11, 7, 20, 14, 2, cwh[3])
    c.rect(10, 10, 21, 14, cwh[3])
    # Top-left faded white spray paint concentration + boot-scuff wear streaks
    c.rect(12, 8, 18, 11, cwh[4])
    c.hline(13, 17, 8, cwh[5])
    # Cybernetic stencil circuit notch on left temple
    c.hline(10, 13, 10, tel[4])
    c.px(14, 10, gls[5])

    # Cheekbones & upper maxilla (x=11..20, y=15..18)
    c.rect(11, 15, 20, 17, cwh[3])
    c.rect(12, 18, 19, 18, cwh[2])
    # Stencil gap bridge separating cranium & lower jaw teeth
    c.hline(11, 20, 18, stl[2])

    # Three distinct stenciled vertical skull teeth bars (y=19..22)
    for tx in (12, 15, 18):
        c.rect(tx, 19, tx + 1, 22, cwh[3])
        c.px(tx, 19, cwh[4])

    # Stencil cutout dark-metal eye sockets & nasal cavity!
    # Left eye socket (x=11..14, y=12..15): standard dark deck-metal cutout
    c.rect(11, 12, 14, 15, pav[1])
    c.px(11, 12, stl[2])
    # Right eye socket (x=17..20, y=12..15): pirate cyber-optic cyan reticle stencil!
    c.rect(17, 12, 20, 15, pav[1])
    c.rect(18, 13, 19, 14, tel[4])
    c.px(18, 13, gls[6])
    # Nasal triangle cutout (x=15..16, y=15..17)
    c.rect(15, 16, 16, 17, pav[1])

    # Realistic spray-paint overspray speckles & weathered boot-scuff marks across emblem
    for sx, sy, scol in [
        (5, 13, gls[3]), (26, 11, tel[3]), (13, 25, gls[3]), (20, 5, tel[4]),
        (9, 19, gls[4]), (22, 18, cwh[2]), (16, 9, ibu[4]), (14, 11, stl[3]),
    ]:
        c.px(sx, sy, scol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-pir-map", 3, 2, "Class A", make_pir_map),
    ("sf-w03-pir-stash", 3, 2, "Class A", make_pir_stash),
    ("sf-w03-pir-rig", 3, 3, "Class A", make_pir_rig),
    ("sf-w03-pir-safe", 2, 2, "Class A", make_pir_safe),
    ("sf-w03-pir-bar", 3, 2, "Class A", make_pir_bar),
    ("sf-w03-pir-gun", 3, 2, "Class A (hang)", make_pir_gun),
    ("sf-w03-pir-drone", 2, 2, "Class A", make_pir_drone),
    ("sf-w03-pir-chair", 2, 2, "Class A", make_pir_chair),
    ("sf-w03-pir-crate", 3, 2, "Class A", make_pir_crate),
    ("sf-w03-pir-mark-dc", 2, 2, "Class C (decal)", make_pir_mark_dc),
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
    cell_w, cell_h = 300, 286
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "SF03 Orbital Plaza & Industry - Batch sf03_b09 Space Pirate & Smuggler Hideout Props (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 35, 48, 255),
            outline=(58, 70, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (214 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 52, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 62, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 78, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 78, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 48, 64, 255),
            outline=(88, 104, 130, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 168, 192, 255))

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
