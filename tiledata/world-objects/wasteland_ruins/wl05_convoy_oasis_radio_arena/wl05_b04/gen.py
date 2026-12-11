#!/usr/bin/env python3
"""1-Pass pixel-art generator for WL05 batch wl05_b04.

World: wasteland_ruins / Pack: wl05_convoy_oasis_radio_arena / Batch: wl05_b04
Title: 황무지 고철 투기장·철창·화로·경보종·전리품 기둥 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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
# 1. wl-w05-arn-cge (3x3 = 48x48, Class B)
# Rusted welded chain-link and steel-plate wasteland arena cage wall topped
# with razor wire.
# ---------------------------------------------------------------------------
def make_arn_cge() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    con = R["concrete"]

    # Ground contact shadow
    c.ellipse(24.0, 43.5, 21.0, 2.5, R["ink"][1])

    # Concrete & gusseted steel anchor shoes for left/right cage columns (y=39..44)
    for fx in (3, 38):
        c.rect(fx, 40, fx + 6, 43, con[3])
        c.hline(fx, fx + 6, 40, con[5])

    # --- Upper Perforated Diamond Chain-Link Mesh Cage Panel (x=8..39, y=11..29) ---
    for y in range(12, 30):
        for x in range(8, 40):
            if (x + y) % 2 == 0:
                is_rust = ((x * 5 + y * 3) % 13) < 4
                c.px(x, y, cha[4] if is_rust else stl[3])
            elif (x % 6 == 0) or (y == 20):
                c.px(x, y, kur[2])
    # Welded diagonal tension rebar X-braces across chain-link mesh
    c.line(8, 12, 39, 29, cha[4])
    c.line(39, 12, 8, 29, cha[3])

    # Top & mid horizontal steel pipe cage rails (3/4 top highlight!)
    c.rect(7, 10, 40, 12, stl[3])
    c.hline(7, 40, 10, ibu[6])
    c.rect(7, 28, 40, 30, cha[3])
    c.hline(7, 40, 28, cha[5])

    # --- Lower Bolted Scrap-Armor Kick Plate & Arena Hazard Stripes (x=8..39, y=30..42) ---
    for gx in range(8, 40):
        rib = (gx - 8) % 4
        c.vline(gx, 30, 41, ibu[4] if rib == 0 else (stl[2] if rib < 3 else kur[2]))
    # Patched rusted steel armor sheet + crimson arena paint/scuff marks
    c.rect(12, 32, 24, 39, cha[3])
    c.hline(12, 24, 32, cha[5])
    c.rect(27, 33, 36, 39, red[2])
    c.px(29, 35, red[4])
    c.px(32, 34, cha[6])  # yellow/amber hazard chevron spot
    c.px(34, 36, cha[6])

    # Left & Right Heavy Welded I-Beam Cage Posts + Angled Y-Arms (y=6..42)
    for px0 in (4, 39):
        c.rect(px0, 9, px0 + 3, 41, stl[3])
        c.vline(px0, 9, 41, ibu[5])
        c.vline(px0 + 2, 9, 41, cha[3])
        # Y-cantilever razor-wire brackets at top of post
        c.line(px0 + 1, 9, px0 - 1, 5, cha[4])
        c.line(px0 + 2, 9, px0 + 4, 5, stl[4])

    # --- Coiled Glistening Razor Wire Crown Across Top of Cage (x=4..43, y=3..10) ---
    for wx in range(5, 42, 4):
        c.ellipse_ring(wx + 1.5, 6.5, 2.3, 2.8, stl[4], steps=20)
        c.px(wx + 1, 4, ibu[7])  # razor blade glint
        c.px(wx + 3, 7, cha[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. wl-w05-arn-brz (2x3 = 32x48, Class B)
# Slotted rusted oil-drum wasteland arena brazier mounted on steel tripod
# roaring with orange flames.
# ---------------------------------------------------------------------------
def make_arn_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]

    # Ground contact shadow + warm ash scatter
    c.ellipse(16.0, 43.5, 11.5, 2.6, R["ink"][1])

    # --- 3-Legged Welded Angle-Iron Tripod Stand (y=31..44) ---
    c.line(15, 32, 18, 41, stl[1])  # rear 3rd leg
    c.line(10, 32, 6, 43, cha[5])
    c.line(11, 32, 7, 43, stl[3])
    c.line(21, 32, 25, 43, cha[4])
    c.line(20, 32, 24, 43, stl[2])
    c.hline(8, 23, 38, stl[3])  # tripod tie ring

    # --- Perforated Rusted 55-Gallon Oil-Drum Fire Basket (x=8..23, y=16..34) ---
    for x in range(8, 24):
        t = (x - 8) / 15.0
        col = cha[4] if t < 0.25 else (cha[3] if t < 0.6 else (cha[2] if t < 0.85 else kur[2]))
        c.vline(x, 17, 33, col)
    # Rolled steel drum ribs
    c.hline(8, 23, 22, ibu[4])
    c.hline(8, 23, 28, cha[4])
    c.ellipse(15.5, 33.0, 7.6, 1.8, cha[2])
    # Open 3/4 Drum Rim Filled with Glowing Embers (y=15..18)
    c.ellipse(15.5, 16.5, 7.8, 2.4, ibu[5])
    c.ellipse(15.5, 16.5, 6.4, 1.6, red[3])

    # Vertical Torch-Cut Vent Slots Around Drum Belly
    for sx in (10, 13, 16, 19, 21):
        c.vline(sx, 19, 21, red[3])
        c.vline(sx, 24, 27, red[2])

    # --- Sculpted Multi-Tongued Roaring Arena Flames Rising Above Drum (y=3..17) ---
    # Outer deep crimson-red flame silhouette (gets outlined cleanly)
    c.poly([(9, 16), (8, 10), (11, 12), (13, 5), (15, 9), (17, 3), (19, 10), (22, 7), (23, 16)], red[3])
    c.poly([(10, 16), (11, 11), (14, 7), (16, 11), (17, 5), (20, 11), (21, 16)], red[4])

    c.outline_silhouette(ink)

    # Luminous Emissive Inner Flame Tongues, Glowing Drum Vent Slots & Flying Sparks AFTER outline!
    c.poly([(11, 16), (13, 10), (15, 13), (17, 7), (19, 13), (20, 16)], aka[6])
    c.vline(14, 11, 16, aka[7])
    c.vline(17, 9, 16, aka[7])
    c.vline(16, 12, 16, yel[5])
    c.px(15, 15, R["white"][6])
    # Glowing fire shining through drum vent slots!
    for sx in (13, 16, 19):
        c.vline(sx, 19, 21, aka[6])
        c.px(sx, 20, aka[7])
        c.vline(sx, 24, 26, red[4])
        c.px(sx, 25, aka[6])
    # Rising crisp 1px ember sparks above flame tips (not outlined so they float brightly!)
    c.px(11, 3, aka[6])
    c.px(20, 2, red[4])
    c.px(15, 1, aka[7])
    return c


# ---------------------------------------------------------------------------
# 3. wl-w05-arn-thr (3x3 = 48x48, Class B)
# Imposing wasteland warlord throne welded from a red car bucket seat, chrome
# exhaust pipes, and skulls.
# ---------------------------------------------------------------------------
def make_arn_thr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    wht = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(24.0, 43.5, 20.0, 3.0, R["ink"][1])

    # --- Stepped Diamond-Plate & Truck-Tire Dais Platform (x=6..41, y=34..43) ---
    c.poly([(9, 34), (38, 34), (42, 39), (5, 39)], stl[3])
    c.hline(9, 38, 34, ibu[5])
    c.rect(5, 39, 42, 42, cha[2])
    for sx in range(7, 41, 4):
        c.px(sx, 40, cha[6])  # hazard rivets along dais riser
        c.px(sx + 1, 37, ibu[6])

    # --- Fanning Chrome Exhaust-Pipe Halo Crest Behind Throne (x=8..39, y=5..34) ---
    pipe_specs = [
        (11, 14, 17, 32), (14, 9, 18, 32), (18, 6, 20, 32),
        (29, 6, 27, 32), (33, 9, 29, 32), (36, 14, 30, 32),
    ]
    for x_top, y_top, x_bot, y_bot in pipe_specs:
        c.line(x_top, y_top, x_bot, y_bot, ibu[6])
        c.line(x_top + 1, y_top, x_bot + 1, y_bot, stl[3])
        c.px(x_top, y_top, kur[1])  # open exhaust pipe tip

    # Spiked iron backrest arch & 3 Trophy Skulls crowning backrest (y=5..15)
    c.rect(18, 8, 29, 15, cha[3])
    for sk_x, sk_y in ((16, 9), (23, 5), (30, 9)):
        c.rect(sk_x, sk_y, sk_x + 2, sk_y + 2, yel[5])
        c.px(sk_x + 1, sk_y, wht[6])
        c.px(sk_x, sk_y + 1, kur[0])
        c.px(sk_x + 2, sk_y + 1, kur[0])

    # --- Quilted Red Leather Muscle-Car Bucket Seat (x=16..31, y=13..37) ---
    # High bucket headrest & ribbed backrest
    c.rect(20, 12, 27, 16, red[3])
    c.hline(20, 27, 12, red[5])
    c.rect(17, 16, 30, 29, red[2])
    c.vline(18, 16, 29, red[4])  # left side bolster highlight
    c.vline(29, 16, 29, red[1])
    for ry in range(18, 28, 3):
        c.hline(20, 27, ry, red[3])
    # 3/4 Seat Cushion Plane Projecting Forward (x=16..31, y=28..35)
    c.poly([(17, 28), (30, 28), (32, 33), (15, 33)], red[3])
    c.hline(17, 29, 29, red[4])
    c.rect(15, 33, 32, 36, red[1])

    # Heavy Tire-Tread & Wrench-Welded Armrests Left & Right (y=23..36)
    for ax in (12, 32):
        c.rect(ax, 24, ax + 3, 35, asp[2])
        c.hline(ax, ax + 3, 24, ibu[6])  # chrome wrench top of armrest
        c.vline(ax + 1, 26, 34, cha[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. wl-w05-arn-rck (2x2 = 32x32, Class B)
# Welded rebar arena weapon stand bristling with sawblade axes, spiked bats,
# and car-door shields.
# ---------------------------------------------------------------------------
def make_arn_rck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    wod = R["wood"]
    ced = R["cedar"]
    til = R["tile"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 13.0, 2.2, R["ink"][1])

    # --- Welded Rebar & Scrap-Plank A-Frame Weapon Stand (x=4..25, y=13..28) ---
    c.rect(5, 24, 24, 27, wod[3])
    c.hline(5, 24, 24, ced[4])
    c.line(6, 27, 8, 13, cha[5])
    c.line(23, 27, 21, 13, cha[4])
    c.hline(7, 22, 15, stl[3])  # notched weapon crossbar

    # --- Weapon 1 (Left): Circular-Sawblade Battle Axe (x=6..13, y=3..25) ---
    c.vline(10, 8, 25, cha[4])  # steel pipe haft
    # Notched circular sawblade head (cx=9.5, cy=7.5, r=4)
    c.ellipse(9.5, 7.5, 3.8, 3.8, ibu[5])
    c.ellipse(9.0, 7.0, 2.6, 2.6, ibu[6])
    for sx, sy in ((6, 5), (9, 3), (13, 6), (13, 9), (6, 10)):
        c.px(sx, sy, ibu[7])  # serrated saw teeth
    c.px(7, 8, red[3])        # crimson paint/rust streak on blade
    c.px(9, 7, kur[1])        # arbor hole

    # --- Weapon 2 (Center): Nail-Spiked Wooden Club & Rebar Spear (x=14..19, y=2..25) ---
    c.line(15, 25, 14, 6, ced[4])
    c.line(16, 25, 15, 6, wod[3])
    for ny in (7, 9, 11):
        c.px(13, ny, ibu[7])  # protruding nails
        c.px(16, ny + 1, ibu[6])
    # Tall leaf-bladed scrap spear beside club
    c.vline(18, 4, 24, cha[3])
    c.poly([(18, 2), (20, 6), (18, 7), (17, 6)], ibu[7])

    # --- Weapon 3 (Foreground Right): Salvaged Car-Door Riot Shield (x=18..28, y=13..28) ---
    c.poly([(19, 13), (26, 13), (28, 18), (28, 27), (18, 27)], til[3])
    c.hline(19, 26, 13, til[5])
    # Cutout car door window frame (y=14..18) + chrome door handle + red arena X paint!
    c.rect(20, 15, 25, 18, kur[0])
    c.rect(19, 19, 27, 27, til[4])
    c.hline(20, 22, 21, ibu[7])  # chrome car door handle
    c.line(21, 22, 26, 26, red[4])
    c.line(26, 22, 21, 26, yel[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. wl-w05-arn-gon (2x3 = 32x48, Class B)
# Scrap steel A-frame suspending a cut oxygen-cylinder gong with an iron
# hammer striker.
# ---------------------------------------------------------------------------
def make_arn_gon() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    tel = R["teal"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(16.0, 43.5, 12.5, 2.5, R["ink"][1])

    # --- Welded Scrap-Steel A-Frame Stand & Splayed 3/4 Feet (x=4..27, y=5..44) ---
    # 3/4 Base skid bars on left & right
    c.line(3, 43, 8, 38, cha[4])
    c.line(24, 43, 28, 38, cha[3])
    # Main angled pipe uprights
    c.line(5, 43, 7, 6, cha[5])
    c.line(6, 43, 8, 6, stl[3])
    c.line(25, 43, 23, 6, cha[4])
    c.line(26, 43, 24, 6, stl[2])
    # Top steel I-beam crossbar (x=4..27, y=5..8)
    c.rect(4, 5, 27, 7, stl[3])
    c.hline(4, 27, 5, ibu[6])

    # --- Suspended Cut Oxygen-Cylinder Bell Gong (x=11..19, y=8..32) ---
    c.vline(13, 8, 12, ibu[5])  # left hanging chain
    c.vline(17, 8, 12, ibu[5])  # right hanging chain
    # Domed top shoulder of oxidized teal-and-brass steel gas tank
    c.ellipse(15.0, 14.0, 4.2, 3.0, tel[3])
    c.ellipse(14.5, 13.5, 2.8, 1.8, tel[5])
    c.rect(14, 10, 16, 12, cha[6])  # brass cylinder neck valve ring
    # Cylindrical cut tank body (x=11..19, y=14..30)
    c.rect(11, 14, 19, 30, tel[2])
    c.vline(12, 14, 30, tel[4])
    c.vline(13, 14, 30, tel[3])
    c.vline(18, 14, 30, tel[1])
    # Polished dented brass/steel strike bullseye in center of cylinder!
    c.ellipse(15.0, 22.0, 2.6, 2.6, cha[6])
    c.px(14, 21, yel[5])
    c.hline(11, 19, 18, red[3])  # red warning stencil band
    # Open hollow bottom bell mouth of cut cylinder (3/4 view)
    c.ellipse(15.0, 30.0, 4.2, 1.6, kur[0])
    c.hline(12, 18, 29, ibu[6])  # bright torch-cut steel ringing edge

    # --- Hanging Iron Sledge-Hammer Striker Chained to Right Post (x=20..25, y=15..30) ---
    c.line(23, 14, 21, 24, ibu[4])  # hanging chain
    c.vline(21, 22, 29, R["cedar"][4])  # wooden hammer handle
    c.rect(19, 27, 23, 29, stl[4])      # heavy iron striker head
    c.px(19, 27, ibu[7])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. wl-w05-arn-blc (4x2 = 64x32, Class B)
# Two-tier rickety wasteland arena spectator bleachers built from scavenged
# planks and steel beams.
# ---------------------------------------------------------------------------
def make_arn_blc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(32.0, 28.5, 28.5, 2.4, R["ink"][1])

    # --- Under-Bleacher Oil-Drum Piers & Steel Diagonal Stringers (y=12..28) ---
    for sx in (7, 23, 40, 55):
        c.rect(sx, 13, sx + 2, 27, cha[3])
        c.vline(sx, 13, 27, stl[4])
    # Two cut rusted half-drums wedged as central support piers under lower bench
    for dx in (14, 46):
        c.rect(dx, 20, dx + 5, 27, cha[2])
        c.vline(dx + 1, 20, 27, cha[4])
        c.hline(dx, dx + 5, 23, ibu[4])
    # Cross-brace rebar behind bleachers
    c.line(9, 14, 23, 26, kur[2])
    c.line(42, 14, 55, 26, kur[2])

    # --- Back Guardrail & Tattered Red Arena Pennants Along Top Tier (y=3..9) ---
    for px_i in (7, 23, 40, 56):
        c.vline(px_i, 3, 9, cha[5])
    c.hline(7, 56, 4, ibu[5])
    # Hanging tattered red & yellow cloth arena banners on back rail
    c.poly([(11, 5), (18, 5), (17, 9), (14, 8), (12, 9)], red[3])
    c.poly([(44, 5), (51, 5), (50, 9), (46, 8)], cha[6])

    # --- Upper Tier Bench Planks (3/4 Top Seat Plane, x=5..58, y=9..15) ---
    c.poly([(7, 9), (57, 9), (58, 13), (5, 13)], wod[3])
    c.hline(7, 57, 9, ced[4])
    c.hline(6, 57, 11, dwd[2])  # two-plank seam
    c.hline(6, 58, 12, ced[3])
    c.hline(5, 58, 14, dwd[1])  # front thickness of upper plank
    # Riveted sheet-metal repair patch on upper bench
    c.rect(28, 10, 35, 13, ibu[5])

    # --- Lower Forward Tier Bench Planks (3/4 Top Seat Plane, x=3..60, y=17..23) ---
    c.poly([(5, 17), (59, 17), (60, 21), (3, 21)], wod[4])
    c.hline(5, 59, 17, ced[5])
    c.hline(4, 59, 19, dwd[2])
    c.hline(4, 60, 20, ced[4])
    c.hline(3, 60, 22, wod[2])
    # Patched red road-sign seat patch & forgotten tin mug on lower bench
    c.rect(16, 18, 22, 21, red[3])
    c.hline(17, 21, 18, yel[4])
    c.rect(49, 15, 51, 18, ibu[6])  # spectator tin mug

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. wl-w05-arn-tot (2x4 = 32x64, Class C)
# Tall welded-pipe wasteland arena trophy totem impaled with dented helmets,
# chains, and tattered flags.
# ---------------------------------------------------------------------------
def make_arn_tot() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    asp = R["asphalt"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 59.5, 11.5, 2.5, R["ink"][1])

    # Weighted truck-wheel & welded rebar spikes base (x=7..24, y=52..60)
    c.ellipse(15.5, 57.5, 8.0, 2.8, asp[2])
    c.ellipse(15.5, 55.8, 7.5, 2.4, cha[3])
    c.line(13, 56, 8, 51, ibu[5])
    c.line(18, 56, 23, 51, cha[5])

    # Central vertical welded iron pipe spine (x=14..16, y=8..56)
    c.rect(14, 8, 16, 56, cha[3])
    c.vline(14, 8, 56, ibu[5])

    # Impaled rubber tire collar around mid-lower totem (x=9..21, y=38..44)
    c.ellipse(15.0, 41.5, 6.2, 2.8, asp[2])
    c.ellipse(15.0, 40.2, 5.8, 2.2, asp[4])
    c.ellipse(15.0, 40.2, 2.4, 1.0, cha[4])

    # --- Tattered Crimson Arena Champion Pennant Fluttering Right (x=17..28, y=11..21) ---
    c.poly([(17, 11), (28, 14), (24, 17), (27, 20), (17, 19)], red[3])
    c.line(17, 11, 27, 14, red[5])
    c.px(20, 15, yel[5])  # painted gold emblem on flag
    c.px(21, 15, yel[4])

    # --- Horizontal Rebar Cross-Spikes Impaling Dented Raider Helmets & Chains ---
    c.hline(6, 25, 24, cha[5])
    # Left trophy: dented olive combat helmet with crack (x=5..11, y=19..24)
    c.ellipse(8.0, 22.0, 3.2, 2.8, mid[3])
    c.hline(6, 10, 20, mid[5])
    c.hline(5, 11, 23, kur[1])
    # Right trophy: rusted welding/gladiator visor mask (x=20..26, y=22..28)
    c.rect(20, 22, 25, 27, stl[3])
    c.hline(20, 25, 22, ibu[6])
    c.hline(21, 24, 24, kur[0])  # dark eye slit
    # Dangling iron chains looping between cross-arms and mid tire
    c.line(8, 25, 13, 33, ibu[4])
    c.line(23, 28, 17, 35, ibu[5])

    # --- Apex Trophy: Horned Bleached Skull & Spiked Crown Helmet (x=10..20, y=3..11) ---
    c.line(12, 7, 8, 3, yel[4])   # left horn
    c.line(18, 7, 22, 3, yel[4])  # right horn
    c.rect(12, 5, 18, 9, yel[5])
    c.hline(13, 17, 4, wht[6])
    c.px(13, 7, kur[0])
    c.px(17, 7, kur[0])
    c.vline(15, 2, 4, ibu[7])     # central iron spear point

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. wl-w05-arn-bth (3x2 = 48x32, Class B)
# Corrugated-iron wasteland betting stall with chalked odds board and jars of
# bottle-cap currency.
# ---------------------------------------------------------------------------
def make_arn_bth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    aka = R["aka"]
    gls = R["glass"]
    wht = R["white"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(24.0, 28.5, 20.5, 2.4, R["ink"][1])

    # --- Left-Back Upright Slate Chalked Arena Odds Board (x=5..21, y=3..16) ---
    c.rect(5, 3, 21, 16, wod[3])
    c.hline(5, 21, 3, ced[4])
    c.rect(7, 5, 19, 14, kur[1])  # dark chalkboard slate
    # Crisp white & red chalk fighter odds tally marks ('3:1', 'II', 'X')
    c.hline(8, 10, 6, wht[6])
    c.px(12, 6, red[4])
    c.vline(14, 6, 8, wht[6])
    c.hline(8, 11, 10, yel[5])
    c.px(14, 10, wht[6])
    c.px(16, 10, wht[6])
    c.line(15, 12, 17, 13, red[4])

    # --- 3/4 Wooden Plank Betting Countertop & Corrugated Front Wall (x=4..43, y=14..28) ---
    c.poly([(6, 14), (42, 14), (44, 18), (4, 18)], wod[3])
    c.hline(6, 42, 14, ced[4])
    c.hline(4, 44, 18, ced[3])
    # Corrugated-iron stall front skirt (y=19..27)
    for gx in range(5, 43):
        rib = (gx - 5) % 3
        c.vline(gx, 19, 27, ibu[5] if rib == 0 else (stl[3] if rib == 1 else stl[1]))
    # Painted red/gold 'BETS' arrow placard on stall front (x=17..31, y=21..26)
    c.rect(17, 21, 31, 26, red[2])
    c.hline(17, 31, 21, cha[6])
    for tx in (19, 22, 25, 28):
        c.vline(tx, 23, 25, yel[5])

    # --- Countertop Props: Two Glass Jars of Bottle-Cap Currency & Cash Lockbox! ---
    # Jar 1 & Jar 2 brimming with crimson & gold bottle caps (x=24..28, x=30..34, y=9..16)
    for jx in (24, 30):
        c.rect(jx, 10, jx + 4, 16, gls[4])
        # Colorful stacked bottle caps visible through glass jar
        for cy_j in range(12, 16):
            for cx_j in range(jx + 1, jx + 4):
                c.px(cx_j, cy_j, red[4] if (cx_j + cy_j) % 2 == 0 else aka[7])
        c.vline(jx, 10, 15, gls[6])       # glass jar highlight
        c.hline(jx + 1, jx + 3, 9, ibu[6])  # tin screw lid
    # Scattered bottle caps & heavy riveted iron cash box on right (x=36..42, y=11..16)
    c.px(21, 16, red[4])
    c.px(22, 17, aka[7])
    c.rect(36, 12, 42, 16, stl[3])
    c.hline(36, 42, 12, ibu[6])
    c.px(39, 14, cha[6])  # brass padlock

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. wl-w05-arn-lgt (2x4 = 32x64, Class C)
# Tall scrap-pipe stadium pole rigged with four salvaged car headlights
# blazing warm beams.
# ---------------------------------------------------------------------------
def make_arn_lgt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    aka = R["aka"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 59.5, 12.0, 2.5, R["ink"][1])

    # Welded Steel Cross-Skid Footing & Strapped Car Battery at Base (y=49..60)
    c.rect(5, 57, 26, 59, stl[3])
    c.hline(5, 26, 57, ibu[5])
    c.line(13, 47, 7, 57, cha[4])
    c.line(17, 47, 23, 57, cha[3])
    # Salvaged car battery powering the 4 stadium headlights (x=17..25, y=50..57)
    c.rect(17, 51, 25, 57, kur[2])
    c.hline(17, 25, 51, blu[4])
    c.px(18, 50, red[4])
    c.px(23, 50, ibu[6])

    # Tall Welded Scrap-Pipe Mast + Spiraling Red Power Cable (x=13..16, y=16..57)
    c.rect(14, 16, 16, 57, stl[3])
    c.vline(14, 16, 57, ibu[5])
    for wy in range(18, 52, 6):
        c.line(13, wy, 17, wy + 4, red[3])
    # Mid-pole junction switch box
    c.rect(12, 36, 18, 41, cha[4])
    c.hline(12, 18, 36, cha[6])

    # --- Upper 2x2 Rebar Stadium Rack Rigged with 4 Round Car Headlights (x=6..25, y=3..17) ---
    c.rect(6, 4, 25, 16, kur[2])
    c.hline(6, 25, 4, cha[5])  # 3/4 top hood bar
    c.vline(15, 4, 16, cha[4])
    # 4 Round Chrome-Bezel Car Headlight Buckets (2x2 grid)
    lamp_centers = [(10.5, 7.5), (20.5, 7.5), (10.5, 13.5), (20.5, 13.5)]
    for lcx, lcy in lamp_centers:
        c.ellipse(lcx, lcy, 3.6, 2.8, ibu[5])
        c.ellipse(lcx, lcy, 2.5, 1.9, cha[6])

    c.outline_silhouette(ink)

    # Blazing warm halogen car-headlight cores drawn AFTER outline_silhouette!
    for lcx, lcy in lamp_centers:
        ix, iy = int(lcx), int(lcy)
        c.rect(ix - 1, iy - 1, ix + 2, iy + 1, aka[7])
        c.rect(ix, iy - 1, ix + 1, iy, yel[5])
        c.px(ix, iy, wht[6])
    return c


# ---------------------------------------------------------------------------
# 10. wl-w05-arn-mrk (4x3 = 64x48, Class C, decal=True)
# Flat faded crimson spray-painted circular arena battle ring on cracked
# desert sand.
# ---------------------------------------------------------------------------
def make_arn_mrk() -> Canvas:
    c = Canvas(4, 3)  # 64x48 — flat ground decal (NO outline_silhouette box!)
    sol = R["soil"]
    ear = R["earth"]
    red = R["red"]
    brk = R["brick"]
    maple = R["maple"]

    cx, cy = 32.0, 24.0
    rx, ry = 26.5, 17.5

    # 1) Trampled dusty desert sand & scuffed arena pit base (soft irregular rim)
    for y in range(3, 45):
        for x in range(3, 61):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.hypot(dx, dy)
            # Deterministic organic edge jitter (no smooth vector edge!)
            jit = 0.05 * math.sin(x * 0.7 + y * 1.1) + 0.03 * math.cos(x * 1.3 - y * 0.5)
            if d <= 1.04 + jit:
                if 0.84 + jit <= d <= 0.98 + jit:
                    # Faded crimson spray-painted circular arena boundary ring (scuffed gaps!)
                    is_scuff = ((x * 7 + y * 11) % 23) < 4
                    if is_scuff:
                        c.px(x, y, ear[2])
                    elif d < 0.91 + jit:
                        c.px(x, y, red[2] if (x + y) % 3 != 0 else maple[3])
                    else:
                        c.px(x, y, brk[2])
                elif d < 0.84 + jit:
                    # Trampled inner sand pit floor (low-contrast earth/soil tones)
                    if 0.36 <= d <= 0.42 and ((x + y) % 4 != 0):
                        # Inner challenger starting ring dashed crimson line
                        c.px(x, y, brk[3])
                    else:
                        tone = ear[2] if ((x // 2 + y // 2) % 3 != 0) else ear[3]
                        c.px(x, y, tone)

    # 2) Spray-painted crimson crossed-blades / X-duel mark at dead center (cx=32, cy=24)
    for step in range(-6, 7):
        c.px(32 + step, 24 + (step * 2) // 3, red[2])
        c.px(32 + step + 1, 24 + (step * 2) // 3, brk[3])
        c.px(32 + step, 24 - (step * 2) // 3, red[2])
        c.px(32 + step + 1, 24 - (step * 2) // 3, brk[3])

    # 3) Cracked dry desert fissures & dark dried combat splatters inside pit
    c.line(18, 18, 24, 21, sol[2])
    c.line(24, 21, 26, 25, sol[1])
    c.line(41, 27, 47, 30, sol[2])
    for sx, sy in ((22, 27), (23, 27), (39, 19), (37, 29), (38, 29)):
        c.px(sx, sy, maple[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w05-arn-cge", 3, 3, "Class B", make_arn_cge),
    ("wl-w05-arn-brz", 2, 3, "Class B", make_arn_brz),
    ("wl-w05-arn-thr", 3, 3, "Class B", make_arn_thr),
    ("wl-w05-arn-rck", 2, 2, "Class B", make_arn_rck),
    ("wl-w05-arn-gon", 2, 3, "Class B", make_arn_gon),
    ("wl-w05-arn-blc", 4, 2, "Class B", make_arn_blc),
    ("wl-w05-arn-tot", 2, 4, "Class C", make_arn_tot),
    ("wl-w05-arn-bth", 3, 2, "Class B", make_arn_bth),
    ("wl-w05-arn-lgt", 2, 4, "Class C", make_arn_lgt),
    ("wl-w05-arn-mrk", 4, 3, "Class C (decal)", make_arn_mrk),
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
    cell_w, cell_h = 352, 410
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WL05 Wasteland Ruins - Batch wl05_b04 Scrap Arena Cage, Brazier, Warlord Throne & Totem (4x QA | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(65, 72, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 304
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 43, 52, 255), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w05-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(164, 174, 184, 255))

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

    verify_against_catalog("wl05_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
