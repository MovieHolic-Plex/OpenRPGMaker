#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b06.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b06
Title: 무기고·사격장·보안실 플라즈마 총기·터렛·에너지 방패 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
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
PACK_DIR = BATCH_DIR.parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
CATALOG_PATH = PACK_DIR / "catalog.json"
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
                raise ValueError(f"Pure black forbidden in ramp: {name}")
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
        self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96
    ) -> None:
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
# 1. sf-w04-arm-rck (3x3 = 48x48, Class B)
# Backlit dark-alloy sci-fi armory gun rack lined with glowing cyan pulse rifles and stun batons.
# ---------------------------------------------------------------------------
def make_arm_rck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    ink = R["ink"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Main 3/4 cabinet chassis (x=4..43, y=3..43)
    c.chamfer_rect(4, 3, 43, 43, 2, kur[2])
    # 7px deep 3/4 top armored canopy (y=3..9)
    c.chamfer_rect(5, 3, 42, 9, 1, ibu[4])
    c.hline(6, 41, 3, stl[3])
    c.rect(5, 4, 11, 8, cwh[3])
    c.rect(36, 4, 42, 8, cwh[2])
    c.rect(14, 5, 33, 7, kur[1])  # top vent recess
    c.hline(5, 42, 9, whi[5])     # crisp 1px front canopy edge
    c.hline(5, 42, 10, kur[1])    # overhang shadow

    # Side vertical armored pillars (x=4..6 and x=41..43, y=10..42)
    c.rect(4, 10, 6, 42, stl[3])
    c.vline(4, 10, 42, ibu[5])
    c.rect(41, 10, 43, 42, stl[2])

    # Recessed Backlit Weapon Display Bay (x=7..40, y=11..35)
    c.rect(7, 11, 40, 35, ink[0])
    c.rect(8, 12, 39, 34, gls[1])  # cool backlit bay wall
    for gy in range(15, 34, 4):
        c.hline(8, 39, gy, gls[2])
    c.vline(30, 12, 34, kur[2])    # divider between rifle bay & baton rack

    # Clamp bar across middle of rifle bay
    c.hline(8, 29, 23, stl[2])

    # 3 Vertical Sci-Fi Pulse Rifles in left bay (x=10..27)
    for rx in (10, 17, 24):
        # Heavy tactical buttstock at bottom (y=29..33)
        c.rect(rx, 29, rx + 3, 33, kur[1])
        c.vline(rx, 29, 33, kur[3])
        # Receiver body & scope rail (y=19..28)
        c.rect(rx, 19, rx + 2, 28, stl[3])
        c.vline(rx + 3, 21, 26, kur[2])  # magazine / grip
        # Precision barrel shroud (y=13..18)
        c.vline(rx + 1, 13, 18, ibu[5])
        c.vline(rx + 2, 14, 18, stl[2])

    # 2 Mounted Stun Batons in right bay (x=33, x=37)
    for bx in (33, 37):
        c.vline(bx, 15, 31, kur[2])
        c.vline(bx + 1, 25, 31, stl[3])  # insulated handle
        c.hline(bx - 1, bx + 1, 25, ibu[4])  # handguard

    # Lower Armored Ordnance Drawer Plinth (x=5..42, y=36..43)
    c.hline(5, 42, 36, ibu[5])     # 3/4 shelf lip
    c.rect(5, 37, 42, 42, kur[2])
    c.rect(8, 38, 22, 41, stl[2])  # left ammo drawer
    c.hline(13, 17, 39, ibu[5])
    c.rect(25, 38, 39, 41, stl[2]) # right battery drawer
    c.hline(30, 34, 39, ibu[5])
    c.hline(5, 42, 43, kur[1])

    c.outline_silhouette(kur[0])
    c.shadow_under(5, 45, 44, 46, asp[0])

    # --- Post-outline bright glowing elements ---
    # Overhead canopy security LED strip & bay backlight top tube
    c.hline(16, 31, 6, gls[5])
    c.hline(21, 26, 6, whi[6])
    c.hline(8, 39, 12, gls[6])
    c.hline(10, 28, 13, tel[5])

    # Glowing cyan plasma coils & optic sights on the 3 pulse rifles
    for rx in (10, 17, 24):
        c.vline(rx + 1, 20, 24, gls[6])
        c.px(rx + 1, 21, whi[6])
        c.px(rx + 2, 22, tel[5])
        c.px(rx + 1, 13, gls[5])  # muzzle tip glow
        c.px(rx, 25, org[4])      # safety indicator

    # Glowing arc-discharge tips on stun batons
    for bx in (33, 37):
        c.vline(bx, 15, 18, gls[6])
        c.px(bx, 14, whi[6])
        c.px(bx + 1, 16, tel[5])

    # Biometric keypad & green/amber status pips on right pillar
    c.px(42, 21, grn[5])
    c.px(42, 23, gls[6])
    c.px(10, 40, tel[5])
    c.px(27, 40, tel[5])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-arm-tur (2x2 = 32x32, Class B)
# Compact armored slate-and-red automated sci-fi security sentry turret with glowing targeting lens.
# ---------------------------------------------------------------------------
def make_arm_tur() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    org = R["orange"]
    gls = R["glass"]
    asp = R["asphalt"]

    # 3/4 Splayed Armored Tripod Struts & Anchor Pads (y=19..28)
    # Rear-center stabilizer leg
    c.rect(14, 18, 17, 23, kur[2])
    # Front-left splayed leg (x=4..12, y=20..28)
    c.line(12, 20, 6, 26, stl[4])
    c.line(13, 21, 7, 27, stl[2])
    c.rect(4, 26, 8, 28, kur[3])
    c.hline(4, 8, 26, ibu[5])
    # Front-right splayed leg (x=19..27, y=20..28)
    c.line(19, 20, 25, 26, stl[3])
    c.line(18, 21, 24, 27, kur[2])
    c.rect(23, 26, 27, 28, kur[2])
    c.hline(23, 27, 26, stl[4])
    # Center hydraulic gimbal ring (x=11..20, y=17..22)
    c.chamfer_rect(11, 17, 20, 22, 1, kur[2])
    c.hline(12, 19, 18, ibu[4])
    c.hline(12, 19, 20, kur[3])

    # 3/4 Armored Slate-and-Red Sentry Turret Pod (x=6..25, y=4..17)
    c.chamfer_rect(6, 4, 25, 17, 3, kur[2])
    # 6px deep 3/4 top armor carapace (y=4..9)
    c.chamfer_rect(7, 4, 24, 9, 2, stl[4])
    c.hline(9, 22, 4, stl[3])
    # Crimson tactical armor stripes on top shoulders
    c.rect(8, 5, 11, 8, red[2])
    c.hline(8, 11, 5, red[3])
    c.rect(20, 5, 23, 8, red[1])
    # Top ammo sensor hatch
    c.rect(13, 5, 18, 8, cwh[4])
    c.hline(8, 23, 9, whi[5])  # crisp 1px front carapace lip

    # Front turret face & dark sensor visor cavity (y=10..16)
    c.rect(7, 10, 24, 16, stl[2])
    c.rect(7, 11, 9, 15, red[2])
    c.rect(22, 11, 24, 15, red[1])
    c.rect(11, 10, 20, 15, kur[1])  # central optic housing

    # Twin forward-projecting twin-laser barrels (left x=7..9, right x=22..24, y=13..19)
    for bx, hi in ((7, ibu[6]), (22, stl[4])):
        c.rect(bx, 14, bx + 2, 19, kur[2])
        c.vline(bx, 14, 18, hi)
        c.vline(bx + 1, 14, 18, stl[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 28, 28, 30, asp[0])

    # --- Post-outline glowing targeting lens & laser muzzle tips ---
    # Blazing crimson targeting optic eye in center visor
    c.rect(13, 11, 18, 14, red[2])
    c.rect(14, 11, 17, 13, red[4])
    c.rect(15, 12, 16, 13, red[5])
    c.px(15, 11, whi[6])
    c.px(12, 12, org[5])  # rangefinder amber pip

    # Twin laser barrel muzzle charge glow
    c.px(8, 19, red[5])
    c.px(23, 19, red[5])
    c.px(8, 18, whi[6])
    c.px(23, 18, org[5])
    # Top IFF status beacon
    c.px(15, 6, red[5])
    c.px(16, 6, gls[6])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-arm-arm (2x3 = 32x48, Class B)
# Illuminated metallic sci-fi armor bay displaying a matte-slate tactical space-marine exo-suit.
# ---------------------------------------------------------------------------
def make_arm_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    ink = R["ink"]
    org = R["orange"]
    asp = R["asphalt"]

    # Armored Display Bay Frame & 3/4 Pedestal Dais (x=4..27, y=3..43)
    c.chamfer_rect(4, 3, 27, 10, 2, ibu[4])  # 3/4 overhead light hood
    c.hline(6, 25, 3, stl[3])
    c.rect(5, 4, 8, 8, cwh[4])
    c.rect(23, 4, 26, 8, cwh[2])
    c.hline(5, 26, 9, whi[5])                # front lip of top canopy

    # Rear stanchion frame & dark backlit bay recess (x=5..26, y=10..38)
    c.rect(5, 10, 26, 38, kur[2])
    c.rect(7, 11, 24, 37, ink[0])
    c.vline(5, 10, 38, ibu[5])
    c.vline(26, 10, 38, stl[2])

    # Lower 3/4 Octagonal Display Dais (x=3..28, y=37..43)
    c.chamfer_rect(3, 37, 28, 43, 2, kur[2])
    c.chamfer_rect(4, 37, 27, 40, 1, ibu[4])  # 4px visible 3/4 dais deck
    c.hline(4, 27, 40, whi[5])
    c.rect(4, 41, 27, 43, stl[2])

    # --- Matte-Slate Tactical Space-Marine Exo-Suit inside bay (x=8..23, y=12..38) ---
    # 3/4 Armored Helmet (x=13..18, y=12..17)
    c.chamfer_rect(13, 12, 18, 17, 1, stl[4])
    c.hline(14, 17, 12, cwh[5])  # sunlit helmet crown
    # Broad Sculpted Pauldrons (left x=8..12, right x=19..23, y=16..22)
    c.chamfer_rect(8, 16, 12, 22, 1, ibu[5])
    c.hline(9, 11, 16, whi[5])
    c.chamfer_rect(19, 16, 23, 22, 1, stl[3])
    # Heavy Chest Cuirass & Ribbed Torso (x=12..19, y=17..26)
    c.rect(12, 17, 19, 26, stl[3])
    c.rect(13, 18, 18, 22, cwh[3])  # breastplate
    c.hline(13, 18, 24, kur[2])     # tactical utility belt
    c.rect(15, 24, 16, 25, org[4])  # belt buckle clasp
    # Gauntlets / Forearms (x=9..11 and x=20..22, y=23..28)
    c.rect(9, 23, 11, 28, kur[3])
    c.vline(9, 23, 27, stl[5])
    c.rect(20, 23, 22, 28, kur[2])
    # Armored Thighs & Greave Boots planted on dais (x=11..14 and x=17..20, y=27..38)
    c.rect(11, 27, 14, 38, stl[3])
    c.vline(11, 27, 37, ibu[5])
    c.rect(11, 32, 14, 34, cwh[3])  # left knee guard
    c.rect(17, 27, 20, 38, stl[2])
    c.rect(17, 32, 20, 34, ibu[4])  # right knee guard
    c.hline(10, 14, 38, kur[3])     # left boot sole
    c.hline(17, 21, 38, kur[2])     # right boot sole

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 29, 44, 46, asp[0])

    # --- Post-outline glowing visor, reactor core, and bay strips ---
    # Overhead bay spotlight strip
    c.hline(9, 22, 10, gls[6])
    c.hline(12, 19, 6, tel[5])
    # Glowing cyan T-visor on space-marine helmet
    c.hline(14, 17, 14, gls[6])
    c.px(15, 14, whi[6])
    c.vline(15, 14, 16, tel[5])
    # Glowing exo-suit chest arc-core
    c.rect(15, 19, 16, 20, gls[6])
    c.px(15, 19, whi[6])
    # Vertical side bay LED strips & dais trim glow
    c.vline(7, 13, 35, gls[4])
    c.vline(24, 13, 35, gls[3])
    c.hline(8, 23, 42, tel[5])
    c.hline(13, 18, 42, gls[6])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-arm-cel (3x3 = 48x48, Class B)
# Armored sci-fi brig doorway projecting translucent glowing cyan vertical laser containment bars.
# ---------------------------------------------------------------------------
def make_arm_cel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Heavy 3/4 Brig Bulkhead Archway Frame (x=3..44, y=2..44)
    # 7px deep 3/4 Top Lintel Header (y=2..8)
    c.chamfer_rect(3, 2, 44, 9, 2, ibu[4])
    c.hline(5, 42, 2, stl[3])
    c.rect(4, 3, 11, 7, cwh[3])
    c.rect(36, 3, 43, 7, cwh[2])
    # Caution chevron strip recessed on upper lintel face (y=6..7)
    for hx in range(13, 35):
        c.px(hx, 6, org[4] if (hx // 2) % 2 == 0 else kur[1])
    c.hline(4, 43, 8, whi[5])
    c.hline(4, 43, 9, kur[1])

    # Thick Armored Left & Right Jamb Pillars (x=3..11 and x=36..44, y=9..43)
    c.rect(3, 9, 11, 43, stl[3])
    c.vline(3, 9, 43, cwh[4])
    c.rect(5, 12, 9, 39, kur[2])
    c.rect(36, 9, 44, 43, stl[2])
    c.rect(38, 12, 42, 39, kur[2])
    # Biometric brig lock panel on right pillar (x=38..42, y=21..29)
    c.rect(38, 21, 42, 29, kur[1])
    c.frame(38, 21, 42, 29, ibu[4])

    # Dark Brig Interior Threshold & Floor Sill (x=12..35, y=10..43)
    c.rect(12, 10, 35, 38, ink[0])
    # Faint interior cell rear bench silhouette for 3/4 room depth
    c.hline(15, 32, 29, ink[2])
    c.rect(15, 30, 32, 33, ink[1])
    # Armored 3/4 bottom emitter threshold sill (x=11..36, y=39..43)
    c.rect(11, 39, 36, 43, stl[3])
    c.hline(12, 35, 39, ibu[5])
    c.hline(12, 35, 41, kur[2])

    # Top & Bottom Emitter Nozzles for 5 vertical laser bars (x=14, 19, 24, 29, 33)
    bar_xs = (14, 19, 24, 29, 33)
    for bx in bar_xs:
        c.rect(bx - 1, 9, bx + 1, 10, ibu[5])
        c.rect(bx - 1, 38, bx + 1, 39, ibu[5])

    c.outline_silhouette(kur[0])
    c.shadow_under(3, 45, 44, 46, asp[0])

    # --- Post-outline glowing cyan vertical laser containment bars & security LEDs ---
    for bx in bar_xs:
        # Outer translucent cyan aura & blazing white-cyan core
        c.vline(bx - 1, 11, 37, gls[3])
        c.vline(bx + 1, 11, 37, gls[3])
        c.vline(bx, 11, 37, gls[6])
        for sy in range(12, 37, 4):
            c.px(bx, sy, whi[6])
            c.px(bx, sy + 1, tel[5])
        # Emitter contact hotspots
        c.px(bx, 10, whi[6])
        c.px(bx, 38, whi[6])

    # Red LOCKED status bar above doorway & biometric keypad LEDs
    c.hline(20, 27, 4, red[4])
    c.hline(22, 25, 4, red[5])
    c.px(23, 4, whi[6])
    c.rect(39, 23, 41, 24, gls[5])
    c.px(39, 27, red[5])
    c.px(41, 27, org[5])
    c.vline(7, 16, 34, gls[4])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-arm-dsk (3x2 = 48x32, Class B)
# Compact security checkpoint console showing glowing station corridor cameras and red alert button.
# ---------------------------------------------------------------------------
def make_arm_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Rear Quad-CCTV Monitor Hood (x=4..43, y=3..13)
    c.chamfer_rect(4, 3, 43, 13, 1, kur[2])
    c.rect(5, 3, 42, 6, ibu[4])     # 4px 3/4 hood top plane
    c.hline(6, 41, 3, stl[3])
    c.rect(5, 4, 10, 5, cwh[4])
    c.rect(37, 4, 42, 5, cwh[2])
    c.hline(5, 42, 6, whi[5])       # crisp hood front edge
    # Recessed screen bezels under hood (y=7..12)
    c.rect(6, 7, 31, 12, ink[0])    # 4-split CCTV main display area
    c.rect(33, 7, 41, 12, ink[0])   # access log side screen

    # 6px deep 3/4 Checkpoint Desk Worktop (x=3..44, y=13..18)
    c.chamfer_rect(3, 13, 44, 28, 1, kur[2])
    c.rect(4, 13, 43, 17, cwh[3])
    c.vline(4, 13, 17, whi[5])
    c.rect(7, 14, 24, 16, kur[1])   # recessed security keyboard pad
    c.rect(27, 14, 33, 16, stl[2])  # badge scanner pad
    c.rect(36, 14, 41, 16, kur[1])  # emergency lockdown button housing
    c.hline(4, 43, 18, whi[6])      # crisp 1px front desk lip
    c.hline(4, 43, 19, kur[1])      # overhang shadow

    # Front Checkpoint Armored Apron (y=20..27)
    c.rect(4, 20, 14, 27, stl[3])
    c.vline(4, 20, 27, ibu[5])
    c.rect(33, 20, 43, 27, stl[2])
    # Center reinforced security shield plate with hazard stripe (x=15..32, y=20..27)
    c.rect(15, 20, 32, 27, kur[1])
    c.rect(17, 21, 30, 25, stl[2])
    for hx in range(18, 30):
        c.px(hx, 25, org[4] if (hx // 2) % 2 == 0 else kur[1])
    c.hline(4, 43, 27, ibu[4])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 45, 29, 30, asp[0])

    # --- Post-outline glowing quad-CCTV screens & red alert button ---
    # 2x2 CCTV split dividers (x=18, y=9)
    c.vline(18, 7, 12, stl[2])
    c.hline(6, 31, 9, stl[2])
    # Cam 1 (upper-left): corridor perspective
    c.rect(7, 7, 17, 8, gls[2])
    c.hline(9, 15, 8, gls[5])
    c.px(7, 7, grn[5])
    # Cam 2 (upper-right): airlock gate
    c.rect(19, 7, 30, 8, gls[2])
    c.hline(22, 27, 8, tel[5])
    c.px(19, 7, grn[5])
    # Cam 3 (lower-left): armory view
    c.rect(7, 10, 17, 11, gls[1])
    c.hline(10, 14, 11, gls[6])
    c.px(16, 10, org[5])
    # Cam 4 (lower-right): brig corridor alert
    c.rect(19, 10, 30, 11, gls[2])
    c.hline(21, 28, 11, gls[5])
    c.px(29, 10, red[5])

    # Right access telemetry screen
    c.hline(34, 40, 8, tel[5])
    c.hline(34, 38, 10, gls[5])
    c.hline(34, 39, 11, red[4])

    # Keyboard LEDs, badge reader cyan strip, and blazing RED ALERT button!
    for kx in range(9, 23, 3):
        c.px(kx, 15, gls[5])
    c.hline(28, 32, 15, tel[5])
    c.rect(37, 14, 40, 16, red[4])
    c.rect(38, 14, 39, 15, red[5])
    c.px(38, 14, whi[6])
    # Front shield security badge LED
    c.hline(22, 25, 22, gls[6])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-arm-drn (2x2 = 32x32, Class B)
# Hexagonal charging pad docking a hovering armored white-and-red security patrol drone.
# ---------------------------------------------------------------------------
def make_arm_drn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # 1) Low 3/4 Hexagonal Charging Pad at Bottom (x=4..27, y=21..28)
    c.chamfer_rect(4, 21, 27, 28, 4, kur[2])
    c.chamfer_rect(5, 21, 26, 26, 3, stl[3])   # 6px 3/4 hexagonal deck top
    c.chamfer_rect(8, 22, 23, 25, 2, kur[1])   # dark induction coil well
    c.hline(8, 23, 26, ibu[5])                 # front hexagonal bevel lip
    c.hline(8, 23, 27, kur[2])

    # 2) Hovering White-and-Red Security Patrol Drone above pad (x=5..26, y=4..17)
    # Left & Right Vectored Thruster Pods (x=5..8 and x=23..26, y=8..14)
    c.rect(5, 8, 8, 14, stl[3])
    c.hline(5, 8, 8, cwh[5])
    c.rect(23, 8, 26, 14, stl[2])
    c.hline(23, 26, 8, cwh[3])

    # Central 3/4 Armored Discoid/Domed Drone Hull (x=8..23, y=4..16)
    c.chamfer_rect(8, 4, 23, 16, 3, cwh[3])
    # Sunlit porcelain 3/4 top dome (y=4..9)
    c.chamfer_rect(9, 4, 22, 9, 2, cwh[5])
    c.hline(11, 19, 5, whi[6])
    # Crimson security squadron stripes on upper wings
    c.rect(9, 6, 11, 9, red[3])
    c.rect(20, 6, 22, 9, red[2])
    # Dark wrap-around armored sensor band (y=10..14)
    c.rect(9, 10, 22, 14, kur[1])
    # Underslung micro-stunner chin turret (x=14..17, y=15..17)
    c.rect(14, 15, 17, 17, stl[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(5, 28, 29, 30, asp[0])

    # --- Post-outline glowing induction field, red patrol eye, and thruster glow ---
    # Hexagonal charging pad induction ring & upward hover shimmer
    c.hline(10, 21, 23, gls[5])
    c.hline(11, 20, 24, tel[5])
    c.px(15, 23, whi[6])
    c.px(16, 23, whi[6])
    c.px(13, 19, gls[4])
    c.px(18, 19, gls[4])

    # Blazing crimson security scanner eye on drone visor
    c.hline(11, 20, 12, red[2])
    c.rect(14, 11, 17, 13, red[4])
    c.rect(15, 11, 16, 12, red[5])
    c.px(15, 11, whi[6])

    # Thruster downward cyan plasma jets & nav strobes
    c.px(6, 15, gls[6])
    c.px(24, 15, gls[6])
    c.px(6, 7, red[5])
    c.px(25, 7, org[5])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-arm-tgt (2x3 = 32x48, Class B)
# Metallic sci-fi firing-range projector emitting a crisp glowing red holographic silhouette target.
# ---------------------------------------------------------------------------
def make_arm_tgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    org = R["orange"]
    aka = R["aka"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Heavy 3/4 Floor Holo-Emitter Pedestal Base (x=4..27, y=34..43)
    c.chamfer_rect(4, 34, 27, 43, 3, kur[2])
    # 5px deep 3/4 top emitter deck (y=34..38)
    c.chamfer_rect(5, 34, 26, 38, 2, ibu[4])
    c.hline(7, 24, 34, stl[3])
    c.rect(8, 35, 23, 37, kur[1])  # dark holo-projector lens trench
    c.hline(6, 25, 39, whi[5])     # crisp front lip
    # Front vertical armored fascia with caution chevrons (y=40..43)
    c.rect(5, 40, 26, 43, stl[2])
    for hx in range(8, 24):
        c.px(hx, 41, org[4] if (hx // 2) % 2 == 0 else kur[1])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 28, 44, 46, asp[0])

    # --- Post-outline glowing red holographic combat silhouette target (y=4..35) ---
    # Emitter lens blaze
    c.hline(10, 21, 36, red[5])
    c.hline(13, 18, 36, whi[6])

    # Upward projection scanbeams from emitter trench
    for bx in (9, 13, 18, 22):
        for by in range(29, 36, 2):
            c.px(bx, by, red[1])

    # Holographic Humanoid Silhouette Target (head y=5..10, shoulders/torso y=12..29)
    # Translucent dark-crimson holo fill with scanline gaps
    for ty in range(6, 11):
        c.hline(13, 18, ty, red[1] if ty % 2 == 0 else red[2])
    c.hline(14, 17, 11, red[1])  # neck
    for ty in range(12, 29):
        half_w = 8 if ty < 22 else 6
        col = red[1] if ty % 2 == 0 else red[2]
        c.hline(15 - half_w, 16 + half_w, ty, col)

    # Crisp glowing red holographic perimeter contour around silhouette
    c.frame(13, 5, 18, 10, red[4])
    c.hline(14, 17, 5, red[5])
    c.hline(8, 12, 12, red[4])
    c.hline(19, 23, 12, red[4])
    c.vline(7, 12, 21, red[4])
    c.vline(24, 12, 21, red[4])
    c.vline(9, 22, 28, red[4])
    c.vline(22, 22, 28, red[4])
    c.hline(9, 22, 29, red[4])

    # Headshot & Center-of-Mass Glowing Bullseye Reticles!
    c.px(15, 8, whi[6])
    c.px(16, 8, red[5])
    # Chest bullseye concentric ring (cx=15.5, cy=18.5)
    c.ellipse_ring(15.5, 18.5, 4.2, 4.2, red[4], steps=40)
    c.frame(14, 17, 17, 20, red[5])
    c.hline(12, 19, 18, aka[6])
    c.vline(15, 15, 22, aka[6])
    c.rect(15, 18, 16, 19, whi[6])

    # Floating range-score readout pips beside target shoulder
    c.hline(25, 27, 9, gls[5])
    c.hline(25, 28, 11, org[5])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-arm-box (2x2 = 32x32, Class B)
# Rugged olive-and-slate reinforced sci-fi military ordnance crate with glowing green charge seals.
# ---------------------------------------------------------------------------
def make_arm_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mid = R["midori"]
    mos = R["moss"]
    grn = R["green"]
    fol = R["foliage"]
    whi = R["white"]
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy 3/4 Military Ordnance Crate Body (x=3..28, y=7..27)
    c.chamfer_rect(3, 7, 28, 27, 1, kur[2])

    # 8px deep 3/4 Ribbed Tactical-Olive Lid (y=7..14)
    c.rect(4, 7, 27, 14, mid[3])
    c.hline(5, 26, 7, mid[2])
    c.hline(4, 27, 8, mos[4])  # top-left sunlit olive bevel
    # 3 raised structural ribs across lid top plane
    for rx in (9, 15, 21):
        c.rect(rx, 8, rx + 1, 13, mid[4])
        c.vline(rx + 2, 8, 13, mid[1])
    # Slate-steel reinforced corner bumpers on lid (4 corners)
    for cx0, cx1 in ((3, 6), (25, 28)):
        c.rect(cx0, 7, cx1, 9, ibu[5])
        c.rect(cx0, 13, cx1, 15, ibu[5])
    c.hline(4, 27, 14, mos[5])  # crisp 1px front lid lip
    c.hline(4, 27, 15, kur[1])  # lid seam shadow

    # Front Armored Crate Elevation (y=16..27)
    c.rect(4, 16, 27, 26, mid[2])
    c.vline(4, 16, 26, mid[4])
    # Slate-steel corner vertical armor skids
    c.rect(3, 16, 6, 27, stl[3])
    c.vline(3, 16, 26, ibu[5])
    c.rect(25, 16, 28, 27, stl[2])
    # Twin heavy magnetic compression latches on front (x=9..11, x=20..22)
    for lx in (9, 20):
        c.rect(lx, 15, lx + 2, 21, stl[4])
        c.hline(lx, lx + 2, 15, whi[5])
        c.rect(lx, 19, lx + 2, 20, kur[1])
    # Central recessed ordnance stencil plate (x=13..18, y=18..24)
    c.rect(13, 18, 18, 24, kur[1])
    c.hline(7, 24, 27, kur[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 29, 28, 30, asp[0])

    # --- Post-outline glowing emerald-green charge seals & ordnance hazard pips ---
    c.hline(7, 8, 15, grn[5])
    c.hline(12, 19, 15, grn[5])
    c.hline(23, 24, 15, grn[5])
    c.px(15, 15, whi[6])
    c.px(16, 15, fol[6])
    # Charge level bar inside front stencil plate
    c.hline(14, 17, 20, grn[5])
    c.hline(14, 16, 22, fol[5])
    c.px(17, 22, org[5])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-arm-cam (1x2 = 16x32, Class A, hang=true)
# Compact wall-mounted armored sci-fi dome security camera with tiny glowing red lens.
# ---------------------------------------------------------------------------
def make_arm_cam() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    grn = R["green"]
    ink = R["ink"]

    # Bulkhead Wall-Mounting Plate (x=4..11, y=3..11) — hang=true, NO floor shadow!
    c.chamfer_rect(4, 3, 11, 11, 1, stl[3])
    c.hline(5, 10, 3, ibu[5])
    c.px(5, 4, whi[5])   # top-left mounting bolt
    c.px(10, 4, stl[4])  # top-right mounting bolt

    # Projecting 3/4 Armored Overhang Arm & Dome Shroud (x=3..12, y=8..17)
    c.chamfer_rect(3, 8, 12, 17, 1, cwh[3])
    c.rect(4, 8, 11, 12, cwh[4])  # 5px 3/4 top hood plane
    c.hline(4, 11, 8, whi[5])
    c.hline(4, 11, 13, whi[6])    # crisp front hood brow
    c.hline(4, 11, 14, kur[1])

    # Dark Tinted Hemispherical Gimbal Camera Dome underneath shroud (x=4..11, y=15..23)
    c.ellipse(7.5, 18.5, 3.8, 4.5, ink[0])
    c.ellipse(7.5, 18.0, 2.8, 3.3, kur[2])
    c.px(6, 16, stl[5])           # curved glass dome specular highlight

    c.outline_silhouette(kur[0])
    # Subtle 1px bulkhead cast shadow directly beneath wall bracket (not floor!)
    c.hline(5, 10, 25, kur[1])

    # --- Post-outline glowing red camera optic lens & armed LED ---
    c.rect(7, 18, 9, 20, red[3])
    c.rect(7, 18, 8, 19, red[5])
    c.px(7, 18, whi[6])
    c.px(9, 10, grn[5])           # green power link pip on upper shroud
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-arm-bar (3x2 = 48x32, Class B, decal=true)
# Flat glowing red-and-amber RESTRICTED floor projection strip on dark metal deck.
# ---------------------------------------------------------------------------
def make_arm_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    pav = R["pavement"]
    lan = R["lane"]
    red = R["red"]
    org = R["orange"]
    aka = R["aka"]
    whi = R["white"]

    # Flush walkable dark-metal deck plate (x=2..45, y=4..27) — NO vertical wall, NO drop shadow!
    c.chamfer_rect(2, 4, 45, 27, 3, tar[1])
    c.chamfer_rect(3, 5, 44, 26, 2, tar[2])
    # Flush left & right floor-emitter rail inlays (x=3..5 and x=42..44)
    c.rect(3, 7, 5, 24, pav[2])
    c.rect(42, 7, 44, 24, pav[2])
    # Subtle recessed corner deck bolts
    for bx, by in ((6, 6), (41, 6), (6, 25), (41, 25)):
        c.px(bx, by, lan[2])

    c.outline_silhouette(tar[0])

    # --- Post-outline flat glowing red-and-amber RESTRICTED holo floor strip ---
    # Upper & lower diagonal amber-red hazard bands (y=7..9 and y=22..24)
    for y in (7, 8, 23, 24):
        for x in range(7, 41):
            stripe = ((x + y) // 3) % 2 == 0
            c.px(x, y, org[4] if stripe else red[2])
    c.hline(7, 40, 10, red[4])
    c.hline(7, 40, 21, red[4])

    # Central dark-crimson holographic field (x=7..40, y=11..20)
    for y in range(11, 21):
        c.hline(7, 40, y, red[0] if y % 2 == 0 else red[1])

    # Flush emitter laser diodes on left & right rails
    for ey in (9, 13, 18, 22):
        c.px(5, ey, org[5])
        c.px(42, ey, org[5])

    # Crisp pixel-art restricted barrier icon + "STOP" / barred warning glyphs in center (y=13..18)
    # Left warning octagon/cross icon (x=9..14, y=13..18)
    c.frame(9, 13, 14, 18, red[5])
    c.line(10, 14, 13, 17, org[5])
    # Crisp 5px-tall pixel glyphs "STOP" (x=17..35, y=13..18)
    # S (x=17..20)
    c.hline(17, 20, 13, aka[7])
    c.px(17, 14, aka[7])
    c.hline(17, 20, 15, aka[7])
    c.px(20, 16, aka[7])
    c.hline(17, 20, 18, aka[7])
    # T (x=22..25)
    c.hline(22, 25, 13, aka[7])
    c.vline(23, 13, 18, aka[7])
    # O (x=27..30)
    c.frame(27, 13, 30, 18, aka[7])
    # P (x=32..35)
    c.vline(32, 13, 18, aka[7])
    c.hline(32, 35, 13, aka[7])
    c.hline(32, 35, 15, aka[7])
    c.px(35, 14, aka[7])
    # Right exclamation hazard bar (x=38)
    c.vline(38, 13, 16, whi[6])
    c.px(38, 18, org[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-arm-rck", 3, 3, "Class B", make_arm_rck),
    ("sf-w04-arm-tur", 2, 2, "Class B", make_arm_tur),
    ("sf-w04-arm-arm", 2, 3, "Class B", make_arm_arm),
    ("sf-w04-arm-cel", 3, 3, "Class B", make_arm_cel),
    ("sf-w04-arm-dsk", 3, 2, "Class B", make_arm_dsk),
    ("sf-w04-arm-drn", 2, 2, "Class B", make_arm_drn),
    ("sf-w04-arm-tgt", 2, 3, "Class B", make_arm_tgt),
    ("sf-w04-arm-box", 2, 2, "Class B", make_arm_box),
    ("sf-w04-arm-cam", 1, 2, "Class A (hang)", make_arm_cam),
    ("sf-w04-arm-bar", 3, 2, "Class B (decal)", make_arm_bar),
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


def _boxes_overlap(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    max_h_px = max(ht * 16 for _, _, ht, _, _ in generated)
    stage_zone_h = max(216, max_h_px * 4 + 20)
    footer_h = max(68, max_h_px + 24)
    cell_w = 320
    cell_h = 16 + stage_zone_h + footer_h
    hdr_h = 36

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b06 Armory, Turrets & Security (4x QA + 1x | hunter-gate.json)",
        fill=(233, 239, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 32, 42, 255),
            outline=(66, 76, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (35, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(51, 59, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(73, 82, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(73, 82, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 111, 123, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        if _boxes_overlap(box4, box1):
            raise ValueError(f"{item_id}: 4x box {box4} overlaps 1x inset {box1}")
        draw.rectangle(list(box1), fill=(35, 43, 54, 255), outline=(102, 111, 123, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 239, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}) pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}")

    verify_against_catalog("sf04_b06", generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
