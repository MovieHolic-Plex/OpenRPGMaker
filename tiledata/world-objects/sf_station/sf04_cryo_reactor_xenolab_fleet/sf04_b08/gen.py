#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b08.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b08
Title: 우주 광업·소행성 채굴 레이저 드릴·제련로·광석 호퍼 (10)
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
# 1. sf-w04-min-drl (3x3 = 48x48, Class B)
# Heavy industrial yellow-and-steel asteroid mining laser drill rig emitting a bright cyan beam.
# ---------------------------------------------------------------------------
def make_min_drl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    org = R["orange"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    stn = R["stone"]
    asp = R["asphalt"]

    # 1) Heavy Splayed 3-Leg Industrial Tripod Base (y=24..42)
    # Rear stabilizer leg (x=18..23, y=25..34)
    c.rect(19, 25, 22, 33, kur[2])
    c.rect(17, 32, 23, 34, stl[3])
    # Front-left hydraulic outrigger leg (x=4..16, y=26..42)
    for d in range(11):
        c.rect(14 - d, 27 + d, 16 - d, 29 + d, stl[4] if d < 6 else org[3])
    c.rect(3, 39, 9, 42, stl[3])
    c.hline(3, 9, 39, ibu[5])
    # Front-right hydraulic outrigger leg (x=25..34, y=26..42)
    for d in range(9):
        c.rect(24 + d, 27 + d, 26 + d, 29 + d, stl[3] if d < 5 else org[2])
    c.rect(30, 38, 36, 41, stl[2])
    c.hline(30, 36, 38, stl[4])

    # Central Swivel Gimbal Pedestal (x=14..27, y=20..29)
    c.chamfer_rect(14, 20, 27, 29, 2, kur[2])
    c.rect(15, 21, 26, 24, ibu[4])
    c.rect(16, 25, 25, 28, stl[2])

    # 2) Heavy 3/4 Industrial Amber-Yellow & Steel Plasma Laser Cannon Housing (x=6..36, y=5..21)
    c.chamfer_rect(6, 5, 32, 20, 2, org[3])
    # 7px deep 3/4 Top Armor Cowling (y=5..11)
    c.chamfer_rect(7, 5, 31, 11, 1, org[4])
    c.hline(8, 29, 6, org[5])  # sunlit yellow-amber top highlight
    # Recessed plasma capacitor coil trench on top plane
    c.rect(12, 7, 25, 9, kur[1])
    c.hline(7, 31, 11, org[5])
    # Front industrial side elevation with hazard chevrons & cooling vents (y=12..19)
    c.rect(7, 12, 31, 19, stl[2])
    c.rect(7, 12, 14, 18, org[3])
    for hx in range(16, 29):
        c.px(hx, 18, org[4] if (hx // 2) % 2 == 0 else kur[1])

    # Stepped Focusing Emitter Barrel pointing forward-right (x=31..38, y=13..21)
    c.rect(31, 13, 35, 19, ibu[4])
    c.hline(31, 35, 13, whi[5])
    c.rect(35, 15, 38, 20, stl[3])

    # Small asteroid target rock chunk at bottom-right focal point (x=37..44, y=37..42)
    c.chamfer_rect(37, 37, 44, 42, 2, stn[2])
    c.rect(38, 37, 42, 39, stn[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(3, 11, 43, 44, asp[0])
    c.shadow_under(29, 45, 42, 44, asp[0])

    # --- Post-outline blazing cyan mining laser beam, plasma coils & impact sparks ---
    # Top plasma capacitor coil glow
    for cx in (14, 17, 20, 23):
        c.vline(cx, 7, 9, gls[6])
        c.px(cx, 7, whi[6])
    c.px(9, 14, grn[5])
    c.px(11, 14, gls[6])

    # Crisp Blazing Cyan Mining Laser Beam from barrel nozzle (38,18) -> asteroid rock (41,38)!
    c.line(37, 19, 40, 38, gls[5])
    c.line(39, 18, 42, 38, tel[5])
    c.line(38, 18, 41, 38, whi[6])
    # Emitter muzzle flare & rock vaporization hotspot
    c.rect(37, 17, 39, 19, gls[6])
    c.px(38, 18, whi[6])
    c.rect(39, 37, 42, 39, gls[6])
    c.rect(40, 38, 41, 39, whi[6])
    c.px(37, 35, gls[6])
    c.px(44, 35, tel[5])
    c.px(43, 40, gls[5])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-min-sml (3x3 = 48x48, Class B)
# Armored sci-fi ore smelter furnace glowing molten orange core inside steel cooling ribs.
# ---------------------------------------------------------------------------
def make_min_sml() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    aka = R["aka"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Twin Top Exhaust Stacks (x=11..16 and x=31..36, y=2..8)
    for sx0 in (11, 31):
        c.rect(sx0, 2, sx0 + 5, 8, stl[3])
        c.hline(sx0 + 1, sx0 + 4, 2, ibu[5])
        c.vline(sx0 + 1, 3, 7, ibu[5])

    # Main 3/4 Cylindrical Armored Arc-Smelter Column (x=7..40, y=6..43)
    c.chamfer_rect(7, 6, 40, 43, 4, kur[2])
    # 7px deep 3/4 Top Crucible Dome Collar (y=6..12)
    c.chamfer_rect(8, 6, 39, 12, 3, ibu[4])
    c.hline(12, 35, 7, ibu[5])
    c.rect(16, 8, 31, 10, kur[1])  # top ore feed hatch
    c.hline(10, 37, 12, whi[5])    # crisp front collar lip

    # Vertical Side Armor Pillars & Dark Core Chamber (y=13..33)
    c.rect(8, 13, 12, 34, stl[3])
    c.vline(8, 13, 34, ibu[5])
    c.rect(35, 13, 39, 34, stl[2])
    c.rect(13, 13, 34, 33, kur[1])

    # 3 Heavy Circumferential Steel Cooling Ribs clamping across molten core!
    for ry in (17, 23, 29):
        c.rect(6, ry, 41, ry + 2, stl[3])
        c.hline(7, 40, ry, ibu[5])
        c.hline(7, 40, ry + 2, kur[1])

    # Lower Armored Foundation & Front Molten Slag Tap Spout (x=5..42, y=34..43)
    c.chamfer_rect(5, 34, 42, 43, 2, stl[3])
    c.hline(7, 40, 34, ibu[5])
    # Projecting front ingot tap basin (x=17..30, y=35..42)
    c.rect(17, 35, 30, 42, kur[2])
    c.rect(19, 36, 28, 40, kur[1])

    c.outline_silhouette(kur[0])
    c.shadow_under(6, 43, 44, 46, asp[0])

    # --- Post-outline blazing molten orange-gold smelter core & pouring slag ---
    # 3 Horizontal Core Viewport Bands between the steel cooling ribs (y=14..16, 20..22, 26..28, 32..33)
    for vy0, vy1 in ((14, 16), (20, 22), (26, 28), (32, 33)):
        c.rect(14, vy0, 33, vy1, org[2])
        c.rect(16, vy0, 31, vy1, org[4])
        c.hline(19, 28, vy0, org[5])
        c.hline(21, 26, (vy0 + vy1) // 2, aka[7])
        # Vertical armored cage bars over molten core
        c.vline(19, vy0, vy1, kur[1])
        c.vline(28, vy0, vy1, kur[1])
    # White-hot arc plasma core center
    c.rect(23, 21, 24, 22, whi[6])
    c.rect(23, 27, 24, 27, whi[6])

    # Glowing molten metal stream in lower tap trough & top furnace heat shimmer
    c.vline(23, 34, 38, org[5])
    c.vline(24, 35, 38, aka[7])
    c.rect(20, 38, 27, 39, org[4])
    c.hline(22, 25, 38, org[5])
    c.px(13, 37, gls[6])  # digital pyrometer readout
    c.px(14, 37, gls[5])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-min-hop (3x2 = 48x32, Class B)
# Industrial metallic ore sorting hopper brimming with glowing violet and cyan asteroid crystals.
# ---------------------------------------------------------------------------
def make_min_hop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    org = R["orange"]
    stn = R["stone"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    nav = R["navy"]
    asp = R["asphalt"]

    # 1) Heavy Flared 3/4 Open-Topped Steel Sorting Hopper Rim (x=3..44, y=6..16)
    c.chamfer_rect(3, 6, 44, 16, 2, ibu[4])
    c.hline(5, 42, 6, stl[4])
    # Dark open crusher mouth filled with raw dark asteroid chunks (x=6..41, y=8..14)
    c.rect(6, 8, 41, 14, kur[1])
    for rx, ry, rw in ((8, 10, 5), (15, 9, 6), (23, 10, 5), (30, 9, 6), (36, 11, 4)):
        c.rect(rx, ry, rx + rw, 13, stn[2])
        c.hline(rx + 1, rx + rw - 1, ry, stn[3])
    # Crisp 1px Front Hopper Rim Lip (y=15) & Overhang Shadow (y=16)
    c.hline(4, 43, 15, whi[5])
    c.hline(5, 42, 16, kur[1])

    # 2) Tapered Ribbed Hopper Funnel & Heavy I-Beam Skid Frame (x=5..42, y=17..28)
    for y in range(17, 25):
        ins = (y - 17) // 2
        c.hline(5 + ins, 42 - ins, y, stl[3] if y < 21 else stl[2])
    # Vertical reinforcing hopper ribs
    for rx in (11, 19, 28, 36):
        c.vline(rx, 17, 24, ibu[5])
    # Amber-and-dark industrial caution stripe across hopper front
    for hx in range(13, 35):
        c.px(hx, 20, org[4] if (hx // 2) % 2 == 0 else kur[1])

    # Sturdy outer corner steel legs & discharge chute gate at bottom (y=17..28)
    c.rect(5, 17, 8, 28, stl[3])
    c.vline(5, 17, 28, ibu[5])
    c.rect(39, 17, 42, 28, stl[2])
    c.rect(18, 24, 29, 27, kur[2])
    c.hline(9, 38, 26, stl[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(5, 44, 29, 30, asp[0])

    # --- Post-outline radiant violet/magenta & cyan asteroid crystals brimming in hopper! ---
    # Cyan crystal clusters (left & right-center)
    for cx, cy in ((11, 7), (13, 9), (28, 6), (30, 8)):
        c.rect(cx, cy, cx + 2, 12, gls[5])
        c.vline(cx, cy, 11, gls[6])
        c.px(cx + 1, cy - 1, whi[6])
        c.px(cx + 2, cy + 1, tel[5])

    # Violet / Magenta crystal clusters (center & right)
    for vx, vy in ((18, 6), (21, 8), (35, 7)):
        c.rect(vx, vy, vx + 2, 12, pnk[3])
        c.vline(vx, vy, 11, pnk[4])
        c.px(vx + 1, vy - 1, pnk[5])
        c.px(vx + 2, vy + 2, nav[4])

    # Sorting optical scanner LED on front chute
    c.px(23, 25, tel[5])
    c.px(24, 25, whi[6])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-min-cnv (4x2 = 64x32, Class B)
# Motorized sci-fi steel conveyor roller belt carrying gleaming raw space-ore nuggets.
# ---------------------------------------------------------------------------
def make_min_cnv() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    org = R["orange"]
    stn = R["stone"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    grn = R["green"]
    asp = R["asphalt"]

    # 1) 3/4 Horizontal Conveyor Frame & Ribbed Belt Top (x=3..60, y=8..20)
    c.chamfer_rect(3, 8, 60, 20, 2, stl[3])
    # Rear steel guide rail (y=8..9)
    c.hline(5, 58, 8, ibu[5])
    c.hline(5, 58, 9, stl[2])
    # 7px deep 3/4 Segmented Dark Conveyor Belt Surface (x=6..57, y=10..16)
    c.rect(6, 10, 57, 16, kur[1])
    for bx in range(8, 57, 4):
        c.vline(bx, 10, 16, kur[2])
        c.px(bx + 1, 13, stl[2])  # directional belt cleat
    # Left & Right Rounded End Rollers
    c.rect(4, 10, 6, 17, ibu[4])
    c.rect(57, 10, 59, 17, stl[3])

    # 4 Chunky Raw Asteroid Ore Nuggets riding on the belt!
    nuggets = [(12, 9, 6, 5), (24, 10, 7, 5), (38, 8, 7, 6), (50, 10, 5, 4)]
    for nx, ny, nw, nh in nuggets:
        c.chamfer_rect(nx, ny, nx + nw, ny + nh, 1, stn[1])
        c.rect(nx + 1, ny, nx + nw - 1, ny + 2, stn[3])

    # Front Raised Steel Guide Rail with Amber Caution Ticks (y=17..20)
    c.hline(4, 59, 17, whi[5])
    c.rect(4, 18, 59, 20, stl[3])
    for hx in range(14, 54, 6):
        c.hline(hx, hx + 2, 19, org[4])

    # 2) Motorized Drive Housing on Left & 3 Heavy H-Frame Support Legs (y=20..27)
    c.rect(5, 20, 14, 27, org[3])   # yellow-amber motor gearbox
    c.hline(5, 14, 21, org[4])
    c.rect(7, 22, 12, 25, kur[2])
    for lx in (28, 43, 55):
        c.rect(lx, 21, lx + 3, 27, stl[3])
        c.vline(lx, 21, 27, ibu[5])
        c.hline(lx - 1, lx + 4, 27, stl[4])
    # Under-belt return rollers bar
    c.hline(15, 55, 22, kur[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 16, 28, 29, asp[0])
    c.shadow_under(27, 60, 28, 29, asp[0])

    # --- Post-outline gleaming crystal/gold veins in ore nuggets & drive motor LEDs ---
    # Nugget 1: cyan crystal vein
    c.px(14, 10, gls[6])
    c.px(15, 11, tel[5])
    c.px(14, 11, whi[6])
    # Nugget 2: warm gold-amber ore vein
    c.hline(26, 28, 11, org[5])
    c.px(27, 12, org[4])
    # Nugget 3: radiant cyan & violet crystal cluster
    c.rect(40, 9, 41, 11, gls[6])
    c.px(40, 9, whi[6])
    c.px(43, 10, pnk[4])
    c.px(43, 11, pnk[5])
    # Nugget 4: teal glint
    c.px(52, 11, tel[5])
    c.px(53, 11, whi[6])
    # Motor drive green active LED
    c.px(8, 23, grn[5])
    c.px(10, 23, gls[6])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-min-rck (3x2 = 48x32, Class B)
# Craggy dark-gray asteroid boulder bursting with radiant glowing cyan-and-magenta energy crystals.
# ---------------------------------------------------------------------------
def make_min_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    whi = R["white"]
    asp = R["asphalt"]

    # Sculpted Multi-Faceted Craggy 3/4 Asteroid Boulder (x=5..42, y=9..27)
    c.chamfer_rect(5, 13, 42, 27, 4, stn[0])
    c.chamfer_rect(9, 9, 36, 25, 4, stn[1])
    # Sunlit top-left angular basalt facets (never smooth radial oval!)
    c.chamfer_rect(10, 10, 24, 17, 2, stn[3])
    c.rect(12, 10, 19, 13, stn[4])
    c.chamfer_rect(25, 12, 37, 19, 2, flg[2])
    c.chamfer_rect(7, 16, 18, 24, 2, stn[2])
    # Deep shadow crevices & impact micro-craters on front-right face
    c.rect(21, 19, 35, 25, stn[1])
    c.rect(14, 21, 17, 23, stn[0])
    c.px(14, 24, stn[3])
    c.rect(31, 20, 34, 22, kur[0])
    c.px(32, 23, flg[2])

    # Base crystal cluster silhouettes anchored into boulder fractures before outline
    # Left-top cyan spire cluster (x=13..20, y=3..12)
    c.rect(15, 4, 18, 12, gls[2])
    c.rect(12, 7, 14, 13, gls[2])
    # Center-right magenta spire cluster (x=25..33, y=4..14)
    c.rect(27, 5, 30, 14, pnk[1])
    c.rect(31, 8, 33, 15, pnk[1])
    # Front-left cyan shard (x=18..21, y=14..20)
    c.rect(19, 15, 21, 20, tel[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(6, 43, 28, 30, asp[0])

    # --- Post-outline radiant glowing cyan & magenta crystal facets & tips ---
    # Tall Cyan Spire (x=15..18, y=4..12)
    c.vline(15, 5, 11, gls[6])
    c.vline(16, 4, 12, whi[6])
    c.vline(17, 5, 12, tel[5])
    c.vline(18, 6, 11, gls[4])
    c.px(16, 3, gls[6])
    # Side Cyan Spire (x=12..14, y=7..13)
    c.vline(12, 8, 12, gls[6])
    c.vline(13, 7, 13, tel[5])
    c.px(12, 7, whi[6])
    # Front Cyan Crystal Pocket (x=19..21, y=15..20)
    c.vline(19, 15, 19, gls[6])
    c.vline(20, 16, 20, tel[5])
    c.px(19, 15, whi[6])

    # Tall Magenta-Pink Energy Spire (x=27..30, y=5..14)
    c.vline(27, 6, 13, pnk[4])
    c.vline(28, 5, 14, pnk[5])
    c.vline(29, 6, 14, pnk[3])
    c.px(28, 4, whi[6])
    # Right Magenta Shard (x=31..33, y=8..15)
    c.vline(31, 8, 14, pnk[5])
    c.vline(32, 9, 15, pnk[3])
    c.px(31, 8, whi[6])

    # Glowing fracture veins across dark rock face
    c.line(18, 13, 22, 16, gls[5])
    c.line(26, 15, 24, 19, pnk[4])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-min-bot (2x2 = 32x32, Class B)
# Rugged tracked yellow-and-slate autonomous space mining drone fitted with rotary drill head.
# ---------------------------------------------------------------------------
def make_min_bot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # 1) Twin Heavy Armored Caterpillar Tracks (x=4..23, y=19..27)
    c.chamfer_rect(4, 20, 23, 27, 2, kur[2])
    c.hline(6, 21, 20, stl[4])
    # 3 road-wheel bogie hubs along visible front track
    for wx in (7, 13, 19):
        c.rect(wx, 22, wx + 2, 25, stl[3])
        c.px(wx + 1, 23, ibu[6])

    # 2) 3/4 Industrial Yellow-and-Slate Rover Hull (x=5..22, y=7..20)
    c.chamfer_rect(5, 8, 22, 20, 2, org[3])
    # 6px deep 3/4 Top Engine & Ore-Hopper Deck (y=8..13)
    c.rect(6, 8, 21, 13, org[4])
    c.hline(7, 19, 8, org[5])
    c.rect(7, 9, 13, 12, kur[2])  # rear exhaust louver grate
    # Protective top steel roll-cage bar (x=14..20, y=5..8)
    c.vline(15, 5, 8, ibu[5])
    c.vline(20, 5, 8, stl[4])
    c.hline(15, 20, 5, whi[5])
    # Front chassis armor & lidar sensor slot (y=14..19)
    c.hline(6, 21, 13, org[5])
    c.rect(6, 14, 21, 19, stl[2])
    c.rect(6, 14, 11, 18, org[3])
    c.rect(13, 14, 20, 17, kur[1])  # sensor visor bay

    # 3) Forward-Projecting Conical Spiral Tungsten Rotary Drill Auger (x=21..28, y=13..20)
    c.rect(21, 14, 23, 19, kur[3])  # gimbal collar
    for dx in range(5):
        half = max(0, 2 - dx // 2)
        col = ibu[6] if dx % 2 == 0 else stl[3]
        c.vline(24 + dx, 16 - half, 17 + half, col)

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 27, 28, 30, asp[0])

    # --- Post-outline glowing cyan lidar visor, twin work-headlights & amber beacon ---
    c.hline(14, 19, 15, gls[6])
    c.px(16, 15, whi[6])
    c.px(18, 16, tel[5])
    c.px(12, 16, whi[6])   # headlight
    c.px(17, 4, org[5])    # top roll-cage amber strobe
    c.px(18, 4, whi[6])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-min-ing (2x2 = 32x32, Class B)
# Heavy steel pallet stacked neatly with gleaming brushed-silver and gold refined starship ingots.
# ---------------------------------------------------------------------------
def make_min_ing() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    cha = R["cha"]
    grn = R["green"]
    gls = R["glass"]
    asp = R["asphalt"]

    # 1) Heavy 3/4 Slotted Steel Cargo Pallet Base (x=3..28, y=20..27)
    c.chamfer_rect(3, 20, 28, 27, 1, stl[3])
    c.rect(4, 20, 27, 22, ibu[4])   # 3/4 pallet deck surface
    c.hline(4, 27, 23, ibu[6])      # crisp front pallet edge
    c.rect(4, 24, 27, 27, kur[2])
    # Twin forklift tine pockets on front face (x=7..12, x=19..24)
    c.rect(7, 25, 12, 26, kur[0])
    c.rect(19, 25, 24, 26, kur[0])

    # 2) Left Pyramid Stack of Brushed-Platinum / Titanium Ingots (x=5..15, y=8..21)
    # Bottom tier (2 ingots side-by-side in 3/4, y=15..21)
    for ix0 in (5, 10):
        c.rect(ix0, 15, ix0 + 4, 21, cwh[3])
        c.rect(ix0, 15, ix0 + 4, 17, cwh[5])  # 3/4 sunlit ingot top face
        c.hline(ix0, ix0 + 4, 18, whi[5])
    # Upper tier (2 ingots stacked above, y=9..15)
    for ix0 in (6, 11):
        c.rect(ix0, 9, ix0 + 3, 14, cwh[4])
        c.rect(ix0, 9, ix0 + 3, 11, whi[5])
        c.hline(ix0, ix0 + 3, 12, whi[6])

    # 3) Right Pyramid Stack of Gleaming Refined Gold-Alloy Ingots (x=16..26, y=9..21)
    # Bottom tier (y=15..21)
    for ix0 in (16, 21):
        c.rect(ix0, 15, ix0 + 4, 21, cha[5])
        c.rect(ix0, 15, ix0 + 4, 17, org[4])  # 3/4 gold ingot top face
        c.hline(ix0, ix0 + 4, 18, org[5])
    # Upper tier (y=10..15)
    for ix0 in (17, 22):
        c.rect(ix0, 10, ix0 + 3, 14, org[4])
        c.rect(ix0, 10, ix0 + 3, 11, org[5])
        c.hline(ix0, ix0 + 3, 12, cha[7])

    # Dark steel cargo strapping bands cinching each stack
    c.vline(9, 9, 21, kur[2])
    c.vline(20, 10, 21, kur[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 29, 28, 30, asp[0])

    # --- Post-outline crisp metallic specular glints & RFID cargo tag LED ---
    c.px(7, 10, whi[6])
    c.px(12, 10, whi[6])
    c.px(18, 10, cha[7])
    c.px(23, 10, whi[6])
    c.px(15, 24, grn[5])
    c.px(16, 24, gls[6])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-min-lgt (2x3 = 32x48, Class B)
# Telescoping yellow industrial tripod worklight blazing crisp cool-white floodlight panel.
# ---------------------------------------------------------------------------
def make_min_lgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    gls = R["glass"]
    grn = R["green"]
    asp = R["asphalt"]

    # 1) Splayed 3/4 Yellow-and-Steel Tripod Base & Power Pack (x=5..26, y=31..43)
    c.line(15, 31, 6, 42, org[4])
    c.line(15, 32, 7, 42, org[3])
    c.rect(4, 41, 8, 43, kur[3])
    c.line(16, 31, 25, 42, org[3])
    c.line(16, 32, 24, 42, org[2])
    c.rect(23, 41, 27, 43, kur[2])
    c.vline(15, 31, 39, stl[3])  # rear center leg
    c.rect(14, 38, 17, 40, kur[2])

    # Clip-on Heavy Battery Box at base of mast (x=11..20, y=31..36)
    c.rect(11, 31, 20, 36, kur[2])
    c.hline(12, 19, 31, org[4])

    # 2) Telescoping Chrome & Industrial-Yellow Mast (x=14..17, y=15..31)
    c.rect(14, 22, 17, 31, org[4])
    c.vline(14, 22, 30, org[5])
    c.hline(13, 18, 22, kur[2])   # twist-lock collar
    c.rect(15, 15, 16, 21, ibu[6])  # upper chrome mast tube

    # 3) Wide Twin-Panel 3/4 LED Floodlight Head (x=5..26, y=4..15)
    c.chamfer_rect(5, 4, 26, 15, 1, kur[2])
    # 3px 3/4 Top Yellow Cooling Hood (y=4..6)
    c.rect(6, 4, 25, 6, org[4])
    c.hline(6, 25, 4, org[5])
    # Twin floodlight emitter bays separated by center yoke bar (x=15..16)
    c.rect(6, 7, 14, 14, gls[3])
    c.rect(17, 7, 25, 14, gls[3])
    c.rect(15, 7, 16, 14, stl[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 9, 44, 45, asp[0])
    c.shadow_under(23, 28, 44, 45, asp[0])

    # --- Post-outline blazing cool-white & ice-cyan LED floodlight panels ---
    for px0, px1 in ((7, 13), (18, 24)):
        c.rect(px0, 8, px1, 13, gls[6])
        c.rect(px0 + 1, 9, px1 - 1, 12, whi[6])
        c.hline(px0, px1, 7, cwh[5])
    # Battery pack charge indicator LEDs
    c.px(13, 33, grn[5])
    c.px(15, 33, grn[5])
    c.px(17, 33, gls[6])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-min-tnk (2x2 = 32x32, Class B)
# Steel safety rack strapping four tall teal-and-yellow pressurized mining gas cylinders.
# ---------------------------------------------------------------------------
def make_min_tnk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    tel = R["teal"]
    org = R["orange"]
    gls = R["glass"]
    grn = R["green"]
    asp = R["asphalt"]

    # Rear Top Protective Roll-Bar Frame (x=4..27, y=4..8)
    c.rect(4, 4, 27, 6, stl[3])
    c.hline(5, 26, 4, ibu[5])
    c.vline(5, 6, 24, stl[4])
    c.vline(26, 6, 24, stl[2])

    # 4 Pressurized Mining Gas Cylinders strapped upright (2 Teal O2, 2 Yellow-Amber He-3)
    tanks = [
        (7, tel[4], tel[5], tel[2]),
        (11, tel[3], tel[4], tel[1]),
        (17, org[3], org[4], org[2]),
        (21, org[3], org[5], org[2]),
    ]
    for tx, mid_c, hi_c, sh_c in tanks:
        # Brass/chrome top valve stem (y=6..8)
        c.rect(tx + 1, 6, tx + 2, 8, ibu[6])
        # Hemispherical 3/4 tank shoulder & cylindrical body (y=9..23)
        c.hline(tx + 1, tx + 2, 9, hi_c)
        c.rect(tx, 10, tx + 3, 23, mid_c)
        c.vline(tx, 10, 23, hi_c)
        c.vline(tx + 3, 10, 23, sh_c)
        c.hline(tx, tx + 3, 12, whi[5])  # neck identification band

    # Center-Height Steel Retaining Strap Bar with Center Clasp (y=16..17)
    c.hline(5, 26, 16, ibu[5])
    c.hline(5, 26, 17, kur[2])
    c.rect(14, 15, 17, 18, stl[4])

    # Heavy 3/4 Steel Skid Base Tray (x=4..27, y=23..27)
    c.rect(4, 23, 27, 27, stl[3])
    c.hline(4, 27, 23, whi[5])
    for hx in range(7, 25, 4):
        c.hline(hx, hx + 1, 25, org[4])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 28, 28, 30, asp[0])

    # --- Post-outline pressure-gauge glints & safety status LED ---
    for gx in (8, 12, 18, 22):
        c.px(gx, 7, whi[6])
    c.px(15, 16, grn[5])
    c.px(16, 16, gls[6])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-min-deb (3x2 = 48x32, Class B, decal=true)
# Flat scatter of dark asteroid rubble chips and tiny glowing cyan mineral shards.
# ---------------------------------------------------------------------------
def make_min_deb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    stn = R["stone"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]

    # Organic Walkable Scatter of Dark Asteroid Rubble Chips (NO rectangular plate, NO drop shadow!)
    rubble_clusters = [
        (7, 10, 6, 4),
        (16, 7, 5, 3),
        (21, 14, 8, 5),
        (33, 9, 7, 4),
        (11, 20, 7, 4),
        (28, 21, 9, 4),
        (39, 17, 5, 3),
    ]
    for rx, ry, rw, rh in rubble_clusters:
        c.chamfer_rect(rx, ry, rx + rw, ry + rh, 1, tar[2])
        c.rect(rx + 1, ry, rx + rw - 1, ry + 1, pav[3])
        c.px(rx + rw - 1, ry + rh - 1, stn[1])

    # Smaller individual pebbles bridging the scatter naturally
    for px_x, px_y in ((14, 15), (19, 11), (31, 16), (24, 23), (39, 23), (8, 17)):
        c.rect(px_x, px_y, px_x + 1, px_y + 1, tar[3])

    c.outline_silhouette(tar[0])

    # --- Post-outline tiny glowing cyan & teal mineral crystal shards scattered in rubble ---
    shards = [
        (10, 11, True),
        (24, 15, True),
        (26, 16, False),
        (35, 10, True),
        (14, 21, False),
        (31, 22, True),
        (40, 18, False),
    ]
    for sx, sy, bright in shards:
        c.px(sx, sy, gls[6] if bright else tel[4])
        c.px(sx + 1, sy, tel[5] if bright else gls[4])
        if bright:
            c.px(sx, sy - 1, whi[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-min-drl", 3, 3, "Class B", make_min_drl),
    ("sf-w04-min-sml", 3, 3, "Class B", make_min_sml),
    ("sf-w04-min-hop", 3, 2, "Class B", make_min_hop),
    ("sf-w04-min-cnv", 4, 2, "Class B", make_min_cnv),
    ("sf-w04-min-rck", 3, 2, "Class B", make_min_rck),
    ("sf-w04-min-bot", 2, 2, "Class B", make_min_bot),
    ("sf-w04-min-ing", 2, 2, "Class B", make_min_ing),
    ("sf-w04-min-lgt", 2, 3, "Class B", make_min_lgt),
    ("sf-w04-min-tnk", 2, 2, "Class B", make_min_tnk),
    ("sf-w04-min-deb", 3, 2, "Class B (decal)", make_min_deb),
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
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b08 Space Mining, Smelter & Ore (4x QA + 1x | hunter-gate.json)",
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

    verify_against_catalog("sf04_b08", generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
