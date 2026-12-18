#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b01.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b01
Title: 함교 사령석·항법 콘솔·홀로맵 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        col: tuple[int, int, int, int],
    ) -> None:
        """Octagonal / chamfered rectangle preserving vertical side walls."""
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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
        col: tuple[int, int, int, int],
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w01-cmd-chair (2x2 = 32x32, Class A)
# High-backed dark-titanium spaceship captain command chair with glowing cyan
# armrest touchpads. Front-facing 3/4 throne geometry (never side-elevation).
# ---------------------------------------------------------------------------
def make_cmd_chair() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    org = R["orange"]
    asp = R["asphalt"]

    # Bottom-right ground contact shadow
    c.chamfer_rect(6, 28, 28, 30, 2, asp[0])
    c.hline(8, 26, 31, asp[1])

    # --- 1) Heavy Octagonal Swivel Pedestal Base (x=6..25, y=24..29) ---
    c.chamfer_rect(6, 25, 25, 29, 2, kur[0])
    c.chamfer_rect(7, 25, 24, 27, 2, stl[3])     # 3/4 beveled base top plate
    c.hline(9, 22, 25, stl[4])
    c.hline(8, 23, 27, ibu[6])                    # front lip of base flange
    c.hline(9, 22, 28, gls[4])                    # recessed cyan swivel ring
    c.hline(11, 20, 28, gls[6])
    c.hline(8, 23, 29, kur[1])

    # Central hydraulic swivel column (x=12..19, y=22..26)
    c.rect(12, 22, 19, 26, kur[1])
    c.rect(13, 23, 18, 25, stl[2])
    c.vline(14, 23, 25, stl[5])

    # --- 2) High-Backed Captain Throne Backrest (x=7..24, y=1..17) ---
    c.chamfer_rect(7, 1, 24, 17, 2, kur[0])
    # 5px deep 3/4 Top Shoulder & Headrest Plane (y=2..6)
    c.chamfer_rect(8, 2, 23, 6, 1, kur[4])
    # Porcelain-white outer shoulder armor caps on top plane
    c.rect(8, 3, 10, 5, cwh[4])
    c.rect(21, 3, 23, 5, cwh[3])
    c.hline(11, 20, 2, kur[3])
    c.hline(11, 20, 3, ibu[5])                    # sunlit titanium headrest top
    c.hline(11, 20, 4, kur[4])
    c.hline(9, 22, 5, stl[6])                     # crisp 1px front-top headrest lip
    c.hline(9, 22, 6, kur[1])                     # 1px overhang shadow

    # Backrest Front Elevation (y=7..16): padded navy/titanium upholstery + white bolsters
    c.rect(8, 7, 23, 16, kur[2])
    # Porcelain-white sculpted side shoulder bolsters
    c.rect(8, 7, 10, 14, cwh[4])
    c.vline(8, 7, 14, whi[5])
    c.rect(21, 7, 23, 14, cwh[2])
    # Contoured central navy/dark-titanium captain padding (x=11..20, y=7..16)
    c.rect(11, 7, 20, 15, nav[1])
    c.rect(12, 7, 19, 14, nav[2])
    # Glowing cyan starfleet captain chevron emblem on headrest pad (y=8..10)
    c.px(15, 8, whi[6])
    c.px(16, 8, gls[6])
    c.px(14, 9, gls[5])
    c.px(17, 9, gls[5])
    c.hline(13, 18, 10, tel[3])
    # Ribbed lumbar cushion seams
    c.hline(12, 19, 12, kur[1])
    c.hline(12, 19, 13, nav[3])

    # --- 3) 3/4 Deep Seat Cushion (x=9..22, y=15..23) ---
    # 5px deep horizontal 3/4 seat top plane (y=15..19)
    c.rect(9, 15, 22, 23, kur[0])
    c.rect(10, 15, 21, 19, kur[3])
    c.rect(11, 16, 20, 18, nav[2])
    c.hline(11, 19, 16, nav[3])                   # top-left light on seat bolster
    c.vline(15, 16, 18, kur[2])                   # ergonomic center seat groove
    c.vline(16, 16, 18, kur[2])
    c.hline(10, 21, 19, stl[5])                   # crisp 1px front seat edge
    # Front seat apron & under-thigh titanium cowling (y=20..22)
    c.rect(10, 20, 21, 22, kur[2])
    c.hline(12, 19, 21, cwh[4])                   # porcelain trim bar on seat front
    c.px(15, 21, gls[6])
    c.px(16, 21, gls[6])

    # Integrated chrome captain footrest bar (x=11..20, y=24..25)
    c.hline(11, 20, 24, ibu[6])
    c.hline(11, 20, 25, kur[1])

    # --- 4) Twin Heavy Command Armrests with Glowing Cyan Touchpads ---
    # Left Armrest (x=3..9, y=12..22) & Right Armrest (x=22..28, y=12..22)
    for ax0, ax1, is_left in ((3, 9, True), (22, 28, False)):
        c.rect(ax0, 12, ax1, 22, kur[0])
        # 5px deep 3/4 Horizontal Armrest Top Console (y=13..17)
        c.rect(ax0 + 1, 13, ax1 - 1, 17, cwh[4] if is_left else cwh[3])
        c.vline(ax0 + 1, 13, 17, whi[5] if is_left else cwh[4])
        # Recessed Glowing Cyan Holographic Touchpad (y=14..16)
        c.rect(ax0 + 2, 14, ax1 - 2, 16, gls[1])
        c.hline(ax0 + 2, ax1 - 2, 14, gls[6])
        c.px(ax0 + 2, 15, tel[5])
        c.px(ax0 + 3, 15, whi[6])
        c.px(ax1 - 2, 16, org[4] if is_left else tel[4])  # tactical alert / comm key
        # 1px front armrest nose highlight (y=18)
        c.hline(ax0 + 1, ax1 - 1, 18, whi[6] if is_left else cwh[5])
        # Front vertical armored armrest housing (y=19..21)
        c.rect(ax0 + 1, 19, ax1 - 1, 21, kur[3] if is_left else kur[2])
        c.hline(ax0 + 2, ax1 - 2, 20, gls[5])     # front cyan status slit

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-cmd-helm (3x2 = 48x32, Class A)
# Curved brushed-steel pilot helm console with dual glowing holographic
# flight displays and yoke. Strictly straight vertical side walls (x=2, x=45).
# ---------------------------------------------------------------------------
def make_cmd_helm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(4, 29, 46, 30, 2, asp[0])
    c.hline(6, 45, 31, asp[1])

    # --- 1) Main Curved Brushed-Steel Console Body (x=2..45, y=8..29) ---
    # Curved wrap-around top/front corners via chamfer, straight vertical sides x=2 & x=45
    c.chamfer_rect(2, 8, 45, 29, 3, kur[0])

    # 9px deep 3/4 Top Control Deck Surface (y=9..17)
    c.chamfer_rect(3, 9, 44, 17, 2, ibu[5])
    c.hline(5, 42, 9, stl[4])
    # Porcelain-white outer wing cowlings on top surface
    c.rect(3, 10, 10, 16, cwh[4])
    c.vline(3, 11, 16, whi[5])
    c.rect(37, 10, 44, 16, cwh[3])
    # Brushed titanium panel seams on top deck
    c.vline(11, 9, 17, stl[3])
    c.vline(36, 9, 17, stl[3])

    # Left Top Instrument Bay: twin glowing thruster throttle levers (x=4..9, y=11..15)
    c.rect(4, 11, 9, 15, kur[1])
    c.vline(5, 12, 14, gls[4])
    c.vline(8, 12, 14, gls[4])
    c.hline(5, 6, 12, whi[6])                     # forward throttle knob
    c.hline(7, 8, 13, gls[6])                     # secondary throttle knob
    c.px(6, 15, tel[5])

    # Center Top Avionics Matrix & Nav Keypad (x=13..34, y=11..15)
    c.rect(13, 11, 34, 15, kur[1])
    # Left nav vector mini-grid
    c.rect(14, 12, 18, 14, gls[1])
    c.hline(14, 17, 13, tel[4])
    c.px(16, 12, whi[6])
    # Right engine output status bars
    c.rect(29, 12, 33, 14, gls[1])
    c.hline(29, 32, 12, gls[6])
    c.hline(29, 31, 13, tel[5])
    c.px(33, 14, org[4])
    c.px(31, 14, red[4])

    # Crisp 1px Front Console Lip (y=17) & 1px Eave Shadow (y=18)
    c.hline(4, 43, 17, whi[6])
    c.px(3, 17, cwh[5])
    c.px(44, 17, cwh[4])
    c.hline(3, 44, 18, kur[1])

    # --- 2) Front Vertical Elevation of Helm Console (y=19..28) ---
    c.rect(3, 19, 44, 28, stl[3])
    # Left & Right chamfered porcelain-white armor cheeks (x=3..11, x=36..44)
    c.rect(3, 19, 11, 26, cwh[3])
    c.vline(3, 19, 26, cwh[5])
    c.vline(4, 19, 26, cwh[4])
    c.rect(36, 19, 44, 26, cwh[2])
    c.vline(44, 19, 26, stl[2])
    # Recessed glowing cyan trim strips across side cheeks (y=21)
    c.hline(5, 10, 21, gls[5])
    c.px(6, 21, whi[6])
    c.hline(37, 42, 21, gls[4])
    c.px(41, 21, gls[6])
    # Vent louvers on lower cheeks
    for vy in (23, 25):
        c.hline(5, 9, vy, stl[2])
        c.hline(38, 42, vy, stl[1])

    # Center recessed brushed-titanium avionics bay & pilot knee-well (x=12..35, y=19..27)
    c.rect(12, 19, 35, 26, kur[2])
    c.rect(14, 20, 33, 25, kur[1])
    # Illuminated flight computer core bar inside center bay
    c.hline(16, 31, 21, gls[2])
    c.hline(18, 29, 21, gls[5])
    c.px(23, 21, whi[6])
    c.px(24, 21, whi[6])
    # Rudder pedal bars peeking in lower recess (y=24..25)
    c.rect(17, 24, 20, 25, stl[4])
    c.rect(27, 24, 30, 25, stl[3])

    # Heavy Titanium Plinth Footing (y=27..28)
    c.hline(4, 43, 27, stl[4])
    c.hline(5, 42, 28, kur[1])

    # --- 3) Dual Glowing Holographic Flight Displays at Rear-Top (y=2..10) ---
    # Slim 1-2px holographic glass screens mounted on titanium projector hinges (no thick CRT brow!)
    for sx0, sx1, is_left in ((6, 22, True), (25, 41, False)):
        # Titanium emitter hinge base sitting on console deck (y=9..10)
        c.rect(sx0 + 3, 9, sx1 - 3, 10, kur[2])
        c.hline(sx0 + 4, sx1 - 4, 9, gls[6])
        # Crisp glowing cyan holographic screen frame (y=2..9)
        c.rect(sx0, 2, sx1, 8, gls[2])
        c.frame(sx0, 2, sx1, 8, gls[5])
        c.hline(sx0 + 1, sx1 - 1, 2, whi[6])      # top edge laser highlight
        c.rect(sx0 + 1, 3, sx1 - 1, 7, gls[0])    # deep translucent-look holo interior
        if is_left:
            # Flight attitude artificial horizon & pitch ladder
            c.hline(sx0 + 2, sx1 - 2, 5, tel[4])
            c.rect(sx0 + 7, 4, sx0 + 9, 6, gls[5])
            c.px(sx0 + 8, 5, whi[6])
            c.hline(sx0 + 3, sx0 + 5, 4, gls[4])
            c.hline(sx1 - 5, sx1 - 3, 6, gls[4])
            c.px(sx0 + 2, 3, org[4])
        else:
            # Warp corridor trajectory tunnel & speed vectors
            c.line(sx0 + 2, 7, sx0 + 8, 4, blu[4])
            c.line(sx1 - 2, 7, sx0 + 9, 4, blu[4])
            c.hline(sx0 + 6, sx0 + 10, 4, gls[6])
            c.px(sx0 + 8, 4, whi[6])
            c.hline(sx1 - 5, sx1 - 2, 3, tel[5])
            c.hline(sx1 - 4, sx1 - 2, 5, org[4])

    # --- 4) Projecting Pilot Dual-Horn Flight Yoke (x=19..28, y=13..20) ---
    # Steering shaft angled forward from center console
    c.rect(22, 14, 25, 17, kur[1])
    c.hline(23, 24, 15, stl[5])
    # Sculpted W-shaped dark-titanium pilot yoke grips overhanging front edge (y=15..20)
    c.rect(19, 15, 28, 19, kur[0])
    c.vline(20, 15, 18, kur[4])                   # left yoke horn
    c.vline(27, 15, 18, kur[3])                   # right yoke horn
    c.hline(20, 27, 17, ibu[5])                   # yoke crossbar
    c.px(20, 15, gls[6])                          # left thumb trigger LED
    c.px(27, 15, red[4])                          # right weapon/thruster lock LED
    c.rect(23, 16, 24, 18, cwh[5])                # center hub cap

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-cmd-tact-tbl (3x2 = 48x32, Class A)
# Octagonal metal tactical table projecting a crisp glowing cyan star-system
# orbital map.
# ---------------------------------------------------------------------------
def make_cmd_tact_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(5, 28, 45, 30, 4, asp[0])
    c.hline(9, 41, 31, asp[1])

    # --- 1) Heavy Octagonal Pedestal Base & Lower Elevation (x=6..41, y=20..29) ---
    c.chamfer_rect(7, 25, 40, 29, 3, kur[0])
    c.chamfer_rect(8, 26, 39, 28, 2, stl[3])
    c.hline(10, 37, 26, stl[5])                   # 3/4 deck base flange top
    c.hline(11, 36, 28, kur[1])
    # Sculpted octagonal support column & cooling fins (x=9..38, y=20..26)
    c.rect(9, 20, 38, 26, kur[1])
    c.rect(10, 21, 15, 25, cwh[3])                # left angled porcelain strut
    c.vline(10, 21, 25, cwh[5])
    c.rect(32, 21, 37, 25, cwh[2])                # right angled porcelain strut
    c.rect(16, 21, 31, 25, kur[2])                # central holo-core bay
    # Glowing cyan projector power ring around column waist (y=22)
    c.hline(11, 36, 22, gls[5])
    c.hline(18, 29, 22, whi[6])
    # Vertical heat-sink vents below power ring
    for vx in range(18, 31, 3):
        c.vline(vx, 23, 25, stl[4])

    # --- 2) Large 3/4 Octagonal Titanium Table Top (x=2..45, y=7..20 -> 13px top plane!) ---
    c.chamfer_rect(2, 7, 45, 20, 5, kur[0])
    c.chamfer_rect(3, 8, 44, 18, 4, cwh[4])       # porcelain-titanium table rim
    c.hline(8, 39, 8, cwh[3])
    # Brushed steel inner bevel & 4 officer touch-console pads around rim
    c.chamfer_rect(6, 9, 41, 17, 3, stl[3])
    # Officer touchpads on left, right, front-left, front-right rim
    c.rect(4, 12, 5, 14, gls[5])
    c.rect(42, 12, 43, 14, gls[4])
    c.hline(11, 15, 18, tel[5])
    c.hline(32, 36, 18, gls[5])

    # Deep Dark-Glass Holo-Emitter Well in center of table top (x=8..39, y=10..16)
    c.chamfer_rect(8, 10, 39, 16, 3, ink[0])
    c.ellipse_ring(23.5, 13.0, 12.5, 2.6, gls[2])
    c.ellipse_ring(23.5, 13.0, 6.5, 1.5, gls[3])

    # Crisp 1px Front Octagonal Table Lip (y=19) & 1px Overhang Shadow (y=20)
    c.hline(7, 40, 19, whi[6])
    c.px(5, 17, whi[5])
    c.px(6, 18, whi[6])
    c.px(41, 18, cwh[4])
    c.px(42, 17, cwh[3])
    c.hline(7, 40, 20, kur[0])

    # --- 3) Crisp Glowing Cyan Star-System Orbital Map Hologram (y=1..15) ---
    # Vertical holo-projection shimmer beams rising from emitter well
    for bx in (13, 19, 24, 29, 34):
        c.vline(bx, 11, 14, gls[1])

    # Outer & inner 3/4 tilted elliptical planetary orbits floating above the table!
    c.ellipse_ring(23.5, 8.0, 15.5, 4.3, gls[4], steps=120)
    c.ellipse_ring(23.5, 8.0, 9.5, 2.6, tel[4], steps=80)
    # Bright front arc of outer orbit for crisp 3D depth
    for ox in range(13, 35, 2):
        c.px(ox, 12, gls[6])

    # Central Blazing Holographic Star / Sun (cx=23.5, cy=8)
    c.ellipse(23.5, 8.0, 3.0, 2.3, gls[5])
    c.rect(23, 7, 24, 9, whi[6])
    c.hline(22, 25, 8, whi[6])

    # Orbiting Planet 1 (Left, x=10..14, y=6..8): Amber-ringed gas giant + elevation pin
    c.vline(12, 9, 13, gls[2])                    # projection altitude stem to table grid
    c.px(12, 13, gls[5])
    c.rect(11, 6, 13, 8, org[4])
    c.px(11, 6, org[5])
    c.hline(9, 15, 7, whi[6])                     # crisp planetary ring!
    c.px(10, 7, org[5])
    c.px(14, 7, gls[6])

    # Orbiting Planet 2 (Upper-Right, x=31..33, y=5..6): Glowing cyan-ice world
    c.vline(32, 7, 12, gls[2])
    c.rect(31, 5, 32, 6, tel[5])
    c.px(31, 5, whi[6])

    # Orbiting Planet 3 / Tactical Hostile Target Vector (Right-Front, x=36..39, y=8..10)
    c.px(38, 9, red[5])
    c.px(37, 8, red[4])
    c.px(39, 8, red[4])
    c.vline(38, 10, 13, red[2])
    # Friendly fleet formation chevron on upper-left arc
    c.px(17, 4, whi[6])
    c.px(16, 5, gls[6])
    c.px(18, 5, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-cmd-comms (3x2 = 48x32, Class A)
# Multi-screen deep-space communications workstation with illuminated
# waveform bars and headset.
# ---------------------------------------------------------------------------
def make_cmd_comms() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    fol = R["foliage"]
    org = R["orange"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(5, 45, 31, asp[1])

    # Subspace transceiver antenna mast on rear-left of console (x=5..7, y=0..4)
    c.vline(6, 1, 4, stl[4])
    c.px(6, 0, gls[6])                            # glowing cyan transceiver tip
    c.hline(5, 7, 2, stl[5])

    # --- 1) Rear Armored Multi-Screen Monitor Hood Assembly (x=3..44, y=2..13) ---
    c.rect(3, 2, 44, 13, kur[0])
    # 4px deep 3/4 Top Hood Surface (y=3..5 + front lip y=6)
    c.rect(4, 3, 43, 5, ibu[5])
    c.hline(4, 43, 3, stl[4])
    c.rect(4, 3, 10, 5, cwh[4])                   # porcelain-white left accent cap
    c.rect(37, 3, 43, 5, cwh[3])                  # porcelain-white right accent cap
    c.hline(4, 43, 6, whi[5])                     # crisp 1px hood front lip

    # 3 Recessed Deep-Space Comms Monitors under hood (y=7..12)
    # Screen L (x=5..15): Subspace frequency spectrum analyzer bars
    c.rect(5, 7, 15, 12, ink[0])
    for bx, bh, bcol in [
        (6, 2, tel[4]), (8, 4, tel[5]), (10, 3, gls[6]), (12, 4, fol[5]), (14, 2, tel[4])
    ]:
        c.vline(bx, 12 - bh, 11, bcol)
        c.px(bx, 12 - bh, whi[6])

    # Screen C (x=17..30): Wide primary live audio/subspace waveform display
    c.rect(17, 7, 30, 12, ink[0])
    c.hline(18, 29, 10, gls[2])                   # zero-axis baseline
    waveform = [10, 9, 8, 11, 7, 12, 8, 10, 9, 8, 11, 10]
    for idx, wy in enumerate(waveform):
        wx = 18 + idx
        c.vline(wx, min(wy, 10), max(wy, 10), gls[5])
        c.px(wx, wy, whi[6] if wy <= 8 else tel[5])

    # Screen R (x=32..42): Deep-space relay node constellation & amber incoming beacon
    c.rect(32, 7, 42, 12, ink[0])
    c.line(34, 11, 37, 8, blu[4])
    c.line(37, 8, 40, 10, gls[4])
    c.px(34, 11, gls[6])
    c.px(37, 8, whi[6])
    c.rect(39, 9, 40, 10, org[5])                 # amber priority hail beacon

    # --- 2) 6px Deep 3/4 Desk Worktop Plane (x=2..45, y=13..18) ---
    c.rect(2, 13, 45, 29, kur[0])
    c.rect(3, 13, 44, 17, cwh[4])                 # sleek porcelain-white desk surface
    c.hline(3, 44, 13, stl[3])                    # monitor base seam shadow
    c.vline(3, 14, 17, whi[5])

    # Embedded Channel Mixer Sliders & Frequency Dial (x=5..24, y=14..16)
    c.rect(5, 14, 18, 16, kur[1])
    for mx, my in [(6, 15), (8, 14), (10, 16), (12, 15), (14, 14), (16, 15)]:
        c.vline(mx, 14, 16, stl[2])
        c.px(mx, my, gls[6])
    # Rotary subspace tuning wheel (x=20..23, y=14..16)
    c.rect(20, 14, 23, 16, stl[2])
    c.rect(21, 14, 22, 15, ibu[6])
    c.px(21, 14, whi[6])

    # Gooseneck Comms Microphone rising from center-right of desk (x=26..28, y=11..16)
    c.px(26, 16, kur[2])
    c.vline(27, 13, 16, stl[4])
    c.px(28, 12, kur[2])
    c.px(28, 11, tel[5])                          # live mic ring LED

    # Detailed Operator Comms Headset resting on right desk pad (x=32..41, y=13..17)
    c.rect(32, 14, 41, 17, stl[3])                # dark desk mat
    c.hline(34, 39, 13, kur[2])                   # headband arch
    c.hline(35, 38, 13, ibu[6])
    c.rect(33, 14, 34, 16, kur[1])                # left earcup
    c.px(33, 15, gls[6])                          # glowing cyan earcup ring
    c.rect(39, 14, 40, 16, kur[1])                # right earcup
    c.px(39, 15, gls[6])
    c.hline(34, 36, 16, stl[5])                   # headset boom mic

    # Crisp 1px Front Desk Edge (y=18) & 1px Overhang Shadow (y=19)
    c.hline(3, 44, 18, whi[6])
    c.hline(3, 44, 19, kur[1])

    # --- 3) Front Vertical Elevation: Rack Bays & Operator Knee-Well (y=20..28) ---
    # Left Signal-Encryption Blade Module (x=3..14, y=20..27)
    c.rect(3, 20, 14, 27, stl[3])
    c.vline(3, 20, 27, stl[5])
    c.rect(5, 21, 12, 25, kur[1])
    c.hline(6, 11, 22, tel[5])
    c.hline(6, 9, 24, gls[5])
    c.px(11, 24, org[4])

    # Center Recessed Operator Knee-Well & Coiled Headset Cord (x=15..32, y=20..27)
    c.rect(15, 20, 32, 27, kur[1])
    c.rect(16, 21, 31, 26, ink[0])
    c.hline(16, 31, 20, gls[4])                   # under-desk ambient cyan LED strip
    # Coiled cord hanging on right side of knee-well
    for cy in range(21, 25):
        c.px(29 + (cy % 2), cy, stl[3])

    # Right Subspace Amplifier Cabinet (x=33..44, y=20..27)
    c.rect(33, 20, 44, 27, cwh[3])
    c.vline(44, 20, 27, stl[2])
    c.rect(35, 21, 42, 25, kur[2])
    for gy in (22, 24):
        c.hline(36, 41, gy, stl[4])
    c.px(36, 21, gls[6])

    # Titanium Base Plinth (y=27..28)
    c.hline(3, 44, 27, stl[4])
    c.hline(3, 44, 28, kur[1])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-cmd-radar (4x2 = 64x32, Class A, hang=true)
# Wall-mounted wide curved orbital telemetry monitor showing planetary rings
# and fleet vectors. Clean bulkhead wall-mount brackets, no floor shadow!
# ---------------------------------------------------------------------------
def make_cmd_radar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    red = R["red"]
    ink = R["ink"]

    # Upper Bulkhead Wall-Mounting Clamps (x=9..15 and x=48..54, y=0..2)
    for mx0 in (9, 48):
        c.rect(mx0, 0, mx0 + 6, 2, kur[1])
        c.hline(mx0 + 1, mx0 + 5, 1, stl[5])
        c.px(mx0 + 2, 1, whi[6])

    # Subtle 1px wall contact cast shadow directly below wall-mounted chassis (y=30)
    c.hline(4, 60, 30, kur[0])

    # --- 1) Wide Wall-Mounted Titanium Monitor Chassis (x=2..61, y=2..29) ---
    c.chamfer_rect(2, 2, 61, 29, 2, kur[0])

    # 6px deep 3/4 Top Armored Hood & Bezel Plane (y=2..7)
    c.chamfer_rect(3, 2, 60, 7, 1, ibu[5])
    c.hline(4, 59, 2, stl[3])
    # Porcelain-white outer wing shoulders on top plane
    c.rect(3, 3, 12, 6, cwh[4])
    c.rect(51, 3, 60, 6, cwh[3])
    # Top telemetry status bar inset (x=24..39, y=4..5)
    c.rect(24, 4, 39, 5, kur[1])
    c.hline(26, 37, 4, gls[6])
    c.px(31, 4, whi[6])
    c.px(32, 4, whi[6])
    # Crisp 1px front hood lip (y=7) & 1px recessed screen shadow (y=8)
    c.hline(3, 60, 7, whi[6])
    c.hline(3, 60, 8, ink[0])

    # Side vertical armored bezels (x=3..4 and x=59..60, y=8..28)
    c.rect(3, 8, 4, 28, cwh[4])
    c.vline(3, 8, 28, whi[5])
    c.rect(59, 8, 60, 28, cwh[2])

    # --- 2) Panoramic Orbital Telemetry Display Screen (x=5..58, y=9..26) ---
    c.rect(5, 9, 58, 26, ink[0])
    # Subtle deep-space tactical sector grid
    for gx in range(13, 49, 9):
        c.vline(gx, 9, 26, nav[0])
    for gy in (13, 18, 23):
        c.hline(5, 48, gy, nav[0])
    # Distant stars
    for sx, sy in [(8, 11), (15, 24), (34, 11), (43, 24), (46, 12)]:
        c.px(sx, sy, nav[3])

    # Back half of planetary ring behind sphere
    c.line(11, 20, 33, 13, org[3])
    c.line(12, 20, 34, 13, cwh[3])

    # Ringed Gas-Giant Planet centered at (cx=22, cy=17, r=5.5)
    c.ellipse(22.0, 17.0, 5.6, 5.4, blu[1])
    c.ellipse(21.4, 16.5, 4.6, 4.4, blu[3])
    c.ellipse(20.6, 15.6, 3.0, 2.8, gls[5])
    # Atmospheric cloud bands across planet
    c.hline(18, 25, 15, gls[6])
    c.hline(17, 26, 17, blu[4])
    c.hline(18, 25, 19, blu[2])
    c.px(20, 14, whi[6])

    # Front half of planetary ring sweeping across planet face!
    c.line(10, 21, 34, 14, org[5])
    c.line(11, 21, 33, 14, whi[6])
    c.px(10, 21, org[4])
    c.px(34, 14, org[4])

    # Sweeping Orbital Trajectory Arc & Fleet Vector Chevrons (x=26..47)
    for tx, ty in [
        (26, 23), (28, 23), (30, 22), (32, 21), (34, 20), (36, 19), (38, 18), (40, 16), (42, 15)
    ]:
        c.px(tx, ty, tel[4])
    # Friendly Fleet Vector Formation (3 crisp cyan chevrons + vector trails)
    for fx, fy in [(37, 18), (41, 15), (40, 20)]:
        c.px(fx + 1, fy, whi[6])
        c.px(fx, fy - 1, gls[6])
        c.px(fx, fy + 1, gls[5])
        c.hline(fx - 2, fx - 1, fy, tel[3])

    # Hostile Contact Reticle Box on upper-right orbital quadrant (x=43..47, y=11..15)
    c.px(43, 11, red[4])
    c.px(47, 11, red[4])
    c.px(43, 15, red[4])
    c.px(47, 15, red[4])
    c.rect(45, 13, 45, 13, red[5])
    c.px(44, 13, org[5])

    # Right-Side Telemetry Readout Sidebar (x=49..57, y=10..25)
    c.vline(49, 9, 26, gls[2])
    c.rect(50, 10, 57, 25, gls[0])
    # Mini radar circle at top of sidebar
    c.rect(52, 11, 55, 14, gls[2])
    c.px(53, 12, whi[6])
    c.px(54, 13, tel[5])
    # Telemetry horizontal data bars
    c.hline(51, 56, 16, gls[6])
    c.hline(51, 55, 18, tel[5])
    c.hline(51, 57, 20, gls[5])
    c.hline(51, 54, 22, org[5])
    c.hline(51, 56, 24, red[4])

    # --- 3) Lower Titanium Bezel & Indicator Strip (y=27..29) ---
    c.hline(4, 59, 27, stl[5])
    c.hline(4, 59, 28, kur[2])
    for lx, lcol in [(10, tel[5]), (12, gls[6]), (31, whi[6]), (51, org[4]), (53, red[4])]:
        c.px(lx, 28, lcol)

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-cmd-alert (1x2 = 16x32, Class A)
# Compact armored deck pylon topped with glowing status beacons and
# override button.
# ---------------------------------------------------------------------------
def make_cmd_alert() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 14, 30, asp[0])
    c.hline(4, 13, 31, asp[1])

    # --- 1) Top Armored Beacon Cage & 4px 3/4 Cap (x=3..12, y=1..12) ---
    c.chamfer_rect(3, 1, 12, 12, 1, kur[0])
    # 4px deep 3/4 elliptical/octagonal titanium dome cap (y=2..5)
    c.rect(4, 2, 11, 4, ibu[5])
    c.hline(5, 10, 2, stl[4])
    c.hline(5, 9, 3, cwh[5])
    c.hline(4, 11, 5, whi[6])                     # crisp 1px front cap edge

    # Upper Crimson Red Alert Beacon Lens (x=4..11, y=6..8)
    c.rect(4, 6, 11, 8, red[2])
    c.rect(5, 6, 10, 8, red[4])
    c.hline(6, 8, 7, red[5])
    c.px(6, 6, whi[6])                            # bright strobe core glint

    # Center steel divider ring (y=9)
    c.hline(4, 11, 9, stl[4])

    # Lower Cyan Status Beacon Lens (x=4..11, y=10..12)
    c.rect(4, 10, 11, 12, gls[3])
    c.rect(5, 10, 10, 11, gls[5])
    c.hline(6, 9, 11, tel[5])
    c.px(6, 10, whi[6])

    # Protective vertical cage struts on left & right of beacons
    c.vline(4, 6, 12, stl[4])
    c.vline(11, 6, 12, kur[2])

    # --- 2) Armored Pylon Shoulder & Override Button Housing (x=2..13, y=13..25) ---
    c.rect(2, 13, 13, 28, kur[0])
    # 3px 3/4 Stepped Porcelain-Titanium Collar Shelf (y=13..15)
    c.rect(3, 13, 12, 14, cwh[4])
    c.hline(3, 12, 15, whi[6])                    # crisp collar front edge
    c.hline(3, 12, 16, kur[1])                    # collar shadow

    # Front vertical armored body (y=17..25)
    c.rect(3, 17, 12, 25, cwh[3])
    c.vline(3, 17, 25, whi[5])
    c.vline(12, 17, 25, stl[2])

    # Recessed Manual Override Control Box (x=4..11, y=17..23)
    c.rect(4, 17, 11, 23, kur[1])
    # Glowing crimson emergency palm-button (x=6..9, y=18..20)
    c.rect(6, 18, 9, 20, red[4])
    c.px(6, 18, red[5])
    c.px(7, 18, whi[6])
    c.px(10, 19, tel[5])                          # armed LED
    # Amber/dark hazard caution chevron strip (y=22)
    for hx in range(5, 11):
        c.px(hx, 22, org[4] if hx % 2 == 1 else kur[0])

    # --- 3) Heavy Bolted Deck Plinth (x=2..13, y=26..29) ---
    c.hline(2, 13, 26, stl[5])                    # 3/4 top flange of deck base
    c.hline(2, 13, 27, stl[3])
    c.hline(2, 13, 28, kur[2])
    c.px(3, 27, whi[5])                           # anchor bolt left
    c.px(12, 27, stl[4])                          # anchor bolt right

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-cmd-dais (3x2 = 48x32, Class A)
# Low beveled titanium command platform step edged with cyan deck strip
# lighting. Strictly orthographic parallel vertical side walls.
# ---------------------------------------------------------------------------
def make_cmd_dais() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 46, 30, asp[0])
    c.hline(4, 45, 31, asp[1])

    # --- 1) Upper Command Platform Deck (x=1..46, y=3..21) ---
    # 15px deep 3/4 Horizontal Brushed-Titanium Platform Top (y=3..17)
    c.chamfer_rect(1, 3, 46, 29, 2, kur[0])
    c.rect(2, 4, 45, 17, ibu[4])
    c.hline(3, 44, 4, stl[3])                     # rear bevel

    # Porcelain-titanium side border trim rails on upper deck (x=2..4 and x=43..45)
    c.rect(2, 5, 4, 17, cwh[3])
    c.vline(2, 5, 17, cwh[5])
    c.rect(43, 5, 45, 17, cwh[2])

    # Recessed glowing cyan deck perimeter channel on upper platform
    c.hline(6, 41, 6, gls[3])
    c.vline(6, 6, 15, gls[4])
    c.vline(41, 6, 15, gls[3])

    # 3 Modular Brushed-Titanium Deck Plates inside upper platform (x=7..40, y=7..16)
    c.rect(7, 7, 40, 16, pav[4])
    for jx in (18, 29):
        c.vline(jx, 7, 16, pav[2])                # panel seam groove
        c.vline(jx + 1, 7, 16, ibu[5])            # sunlit panel edge
    # Subtle non-slip tread grooves & corner deck rivets
    for ty in (10, 13):
        c.hline(9, 16, ty, pav[3])
        c.hline(20, 27, ty, pav[3])
        c.hline(31, 38, ty, pav[3])
    for rx in (8, 17, 20, 28, 31, 39):
        c.px(rx, 8, ibu[6])
        c.px(rx, 15, pav[2])

    # Crisp 1px Bullnose Front Nose of Upper Platform (y=18)
    c.hline(2, 45, 18, whi[5])
    c.hline(6, 41, 18, whi[6])

    # Glowing Cyan LED Strip Light recessed under upper platform nose (y=19)
    c.hline(2, 45, 19, kur[2])
    c.hline(5, 42, 19, gls[5])
    for lx in range(8, 40, 4):
        c.hline(lx, lx + 1, 19, tel[5])
    c.px(23, 19, whi[6])
    c.px(24, 19, whi[6])

    # Upper Step Vertical Riser Face (y=20..21)
    c.hline(2, 45, 20, kur[2])
    c.hline(2, 45, 21, kur[1])

    # --- 2) Lower Stepped-Forward Beveled Stair Tread (x=1..46, y=22..29) ---
    # 5px deep 3/4 Lower Stair Tread Top Surface (y=22..26)
    c.rect(2, 22, 45, 25, ibu[5])
    c.hline(2, 45, 22, stl[3])                    # rear step shadow
    # Anti-slip tactile titanium tread slots across step
    for sx in range(6, 42, 3):
        c.hline(sx, sx + 1, 24, stl[3])
    # Amber corner step-edge caution chevrons on left & right of tread
    c.rect(3, 23, 4, 25, org[4])
    c.rect(43, 23, 44, 25, org[4])

    # Crisp 1px Lower Step Bullnose Edge (y=26)
    c.hline(2, 45, 26, whi[6])

    # Lower Step Cyan Deck Strip Light (y=27) & Beveled Base Skirt (y=28)
    c.hline(3, 44, 27, kur[2])
    c.hline(6, 41, 27, gls[5])
    c.hline(16, 31, 27, gls[6])
    c.hline(3, 44, 28, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-cmd-datapad (2x2 = 32x32, Class A)
# Angled metallic briefing podium holding glowing glass datapads and
# security keycard. Follows canonical 3/4 lectern geometry.
# ---------------------------------------------------------------------------
def make_cmd_datapad() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(6, 28, 28, 30, 2, asp[0])
    c.hline(8, 26, 31, asp[1])

    # --- 1) Beveled 3/4 Podium Base Plinth (x=5..26, y=24..29) ---
    c.chamfer_rect(5, 24, 26, 29, 2, kur[0])
    c.chamfer_rect(6, 25, 25, 27, 1, ibu[5])      # 3px visible 3/4 base top plane
    c.hline(7, 24, 25, stl[4])
    c.hline(6, 25, 27, whi[5])                    # crisp front base lip
    c.hline(6, 25, 28, kur[2])                    # vertical base riser
    c.hline(11, 20, 28, gls[5])                   # recessed base cyan indicator

    # --- 2) Sculpted Central Titanium Pedestal Column (x=10..21, y=16..25) ---
    c.rect(10, 16, 21, 25, kur[0])
    c.rect(11, 17, 20, 24, kur[2])                # dark side channels
    c.rect(12, 17, 19, 24, cwh[3])                # porcelain-white central armor spine
    c.vline(12, 17, 24, cwh[5])
    # Glowing vertical cyan optical data bus down column center
    c.vline(15, 18, 24, gls[5])
    c.vline(16, 18, 24, tel[5])
    c.px(15, 19, whi[6])

    # --- 3) Wide Angled 3/4 Metallic Briefing Podium Top (x=3..28, y=2..16) ---
    # 12px deep visible 3/4 slanted desk plane (y=3..14) + front fascia (y=15..16)
    c.chamfer_rect(3, 2, 28, 16, 1, kur[0])
    c.rect(4, 3, 27, 14, cwh[4])                  # sleek porcelain-titanium reading surface
    c.hline(4, 27, 3, cwh[3])                     # rear top edge
    c.vline(4, 3, 14, whi[5])                     # sunlit left rim
    c.vline(27, 3, 14, stl[4])                    # shaded right rim
    c.rect(5, 4, 26, 13, stl[2])                  # dark recessed magnetic dock mat

    # Primary Glowing Cyan Glass Tactical Datapad on left of mat (x=6..17, y=5..12)
    c.rect(6, 5, 17, 12, gls[1])
    c.frame(6, 5, 17, 12, gls[5])
    c.hline(7, 16, 5, whi[6])                     # glass tablet top bezel glint
    # Tactical star-map & mission log lines on datapad
    c.rect(8, 7, 10, 9, tel[5])
    c.px(9, 8, whi[6])
    c.hline(12, 15, 7, gls[6])
    c.hline(12, 14, 9, gls[5])
    c.hline(8, 15, 11, tel[4])

    # Secondary Slim Blue Telemetry Pad on upper-right (x=19..25, y=5..9)
    c.rect(19, 5, 25, 9, blu[1])
    c.frame(19, 5, 25, 9, blu[4])
    c.hline(20, 24, 6, whi[6])
    c.hline(20, 23, 8, gls[5])

    # Officer Crimson-and-White Security Keycard in lower-right card slot (x=19..25, y=11..13)
    c.rect(19, 11, 25, 13, whi[6])
    c.hline(19, 25, 11, red[4])                   # command clearance red stripe
    c.px(20, 12, org[5])                          # gold biometric chip
    c.hline(22, 24, 12, stl[3])

    # Raised front datapad lip (y=14), front fascia (y=15..16), under-hood shadow (y=17)
    c.hline(4, 27, 14, whi[6])
    c.hline(4, 27, 15, ibu[4])
    c.hline(12, 19, 15, gls[6])                   # front NFC badge scanner bar
    c.hline(4, 27, 16, kur[1])
    c.hline(11, 20, 17, kur[0])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-cmd-glass-rl (4x1 = 64x16, Class A)
# Sleek chrome and cyan-edged tempered glass bridge balcony guardrail.
# ---------------------------------------------------------------------------
def make_cmd_glass_rl() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Subtle bottom-right contact shadow on bridge deck (y=15)
    c.hline(2, 63, 15, asp[0])

    # --- 1) Continuous Deck Curb Rail at Base (x=1..62, y=12..14) ---
    c.rect(1, 12, 62, 14, kur[0])
    c.hline(2, 61, 12, ibu[5])                    # 3/4 top surface of lower deck shoe
    c.hline(2, 61, 13, stl[3])                    # front vertical face of lower curb
    c.hline(2, 61, 14, kur[1])

    # --- 2) Tempered Cyan-Edged Bridge Glass Bays (x=6..29 and x=34..57, y=5..11) ---
    for gx0, gx1 in ((6, 29), (34, 57)):
        # Deep tempered glass body (binary alpha opaque cool glass tones)
        c.rect(gx0, 5, gx1, 11, gls[2])
        c.hline(gx0, gx1, 5, tel[5])              # bright under-rail cyan LED edge-glow
        c.hline(gx0, gx1, 6, gls[4])
        c.vline(gx0, 5, 11, gls[5])               # left laser-etched glass edge
        c.vline(gx1, 5, 11, gls[5])               # right laser-etched glass edge
        c.hline(gx0 + 1, gx1 - 1, 11, gls[4])     # bottom glass channel glow
        # Precision horizontal etched safety vector line across mid-pane (y=8)
        for ex in range(gx0 + 2, gx1 - 1):
            if ex % 4 != 0:
                c.px(ex, 8, gls[4])
        # Crisp diagonal specular reflections across tempered glass
        for d in range(5):
            c.px(gx0 + 4 + d, 6 + d, gls[5])
            c.px(gx0 + 5 + d, 6 + d, whi[5] if d < 2 else gls[6])
            c.px(gx0 + 14 + d, 6 + min(d, 4), gls[5])

    # --- 3) Sleek 4px 3/4 Brushed-Chrome Top Handrail (x=0..63, y=1..4) ---
    c.hline(0, 63, 1, stl[1])                     # rear top rail outline
    c.hline(0, 63, 2, ibu[6])                     # 3/4 flat brushed-chrome top plane
    c.hline(0, 63, 3, cwh[5])                     # sunlit upper-front curve
    c.hline(0, 63, 4, whi[6])                     # crisp 1px front specular edge

    # --- 4) Three Armored Chrome & Porcelain Stanchion Posts (Left, Center, Right) ---
    for px0, px1 in ((1, 5), (30, 33), (58, 62)):
        c.rect(px0, 1, px1, 14, kur[0])
        # 3/4 Top Post Cap (y=1..4) sitting slightly proud on top handrail
        c.rect(px0 + 1, 1, px1 - 1, 3, cwh[5])
        c.hline(px0 + 1, px1 - 1, 4, whi[6])
        # Front vertical post elevation (y=5..11)
        c.rect(px0 + 1, 5, px1 - 1, 11, cwh[3])
        c.vline(px0 + 1, 5, 11, whi[5])
        # Glowing cyan status pip embedded in each stanchion post
        c.px(px0 + 1, 7, gls[6])
        if px1 - px0 >= 4:
            c.px(px0 + 2, 7, tel[5])
        # Bolted 3/4 flared post foot flange (y=12..14)
        c.hline(px0, px1, 12, whi[5])
        c.hline(px0 + 1, px1 - 1, 13, stl[4])
        c.hline(px0, px1, 14, kur[1])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-cmd-deck-dc (3x2 = 48x32, Class C, decal=true)
# Walkable recessed floor emblem decal of a sleek starfleet chevron on
# titanium decking. Flat flush floor inlay (no vertical front wall/drop shadow),
# calm walkable contrast so characters standing over it read clearly.
# ---------------------------------------------------------------------------
def make_cmd_deck_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    lan = R["lane"]
    pav = R["pavement"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]

    # Outer recessed octagonal titanium deck inlay plate (x=2..45, y=2..29)
    # Flush-recessed bevel: dark top/left lip (tar[1]), lighter bottom/right lip (lan[3])
    c.chamfer_rect(2, 2, 45, 29, 6, tar[1])
    c.chamfer_rect(3, 3, 45, 29, 6, lan[3])
    c.chamfer_rect(3, 3, 44, 28, 5, tar[3])

    # Deck plate seam lines & subtle recessed corner bolts
    c.hline(9, 38, 15, tar[2])
    c.vline(23, 4, 27, tar[2])
    for bx, by in [(9, 5), (38, 5), (9, 26), (38, 26)]:
        c.px(bx, by, lan[2])

    # Recessed Circular / Elliptical Medallion Ring (cx=23.5, cy=15.5, rx=16.5, ry=11.0)
    c.ellipse(23.5, 15.5, 16.5, 11.0, pav[2])
    c.ellipse(23.5, 15.5, 15.2, 9.8, tar[2])
    # Calm recessed cyan-slate ring channel & cardinal compass ticks
    c.ellipse_ring(23.5, 15.5, 14.5, 9.2, gls[3], steps=96)
    for tx, ty in [(23, 5), (24, 5), (23, 26), (24, 26), (7, 15), (40, 15)]:
        c.px(tx, ty, lan[4])

    # Sweeping Orbital Ring behind/around the Starfleet Chevron
    c.ellipse_ring(23.5, 16.5, 10.5, 4.2, til[3], steps=72)

    # Sleek Starfleet Command Delta / Chevron Inlay (x=15..32, y=6..24)
    # Asymmetric classic swept delta arrowhead in brushed platinum-slate (lan[4..5])
    # Apex at (23..24, 6), left wing tip at (16, 23), right wing tip at (31, 22), inner notch at (23, 18)
    for y in range(6, 24):
        t = y - 6
        lx = 23 - (t * 7) // 17
        rx = 24 + (t * 7) // 16
        for x in range(lx, rx + 1):
            # Carve classic inverted-V tail notch below y=17
            if y >= 17:
                notch_half = ((y - 17) * 5) // 6
                if 23 - notch_half <= x <= 24 + notch_half:
                    continue
            # Left facet slightly brighter brushed platinum, right facet calm blue-slate
            if x == lx or x == rx:
                c.px(x, y, pav[2])
            elif x <= 23:
                c.px(x, y, lan[5] if y < 14 else lan[4])
            else:
                c.px(x, y, lan[3] if y < 15 else til[4])

    # Crisp muted-cyan orbital swoosh crossing front of chevron (calm floor-safe glow)
    for ox, oy in [
        (13, 18), (14, 18), (15, 17), (17, 17), (19, 16), (21, 16),
        (23, 15), (25, 15), (27, 14), (29, 14), (31, 13), (33, 13), (34, 12),
    ]:
        c.px(ox, oy, gls[4])
        if 18 <= ox <= 28:
            c.px(ox, oy + 1, tel[2])
    c.px(23, 15, gls[5])
    c.px(24, 15, gls[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-cmd-chair", 2, 2, "Class A", make_cmd_chair),
    ("sf-w01-cmd-helm", 3, 2, "Class A", make_cmd_helm),
    ("sf-w01-cmd-tact-tbl", 3, 2, "Class A", make_cmd_tact_tbl),
    ("sf-w01-cmd-comms", 3, 2, "Class A", make_cmd_comms),
    ("sf-w01-cmd-radar", 4, 2, "Class A (hang)", make_cmd_radar),
    ("sf-w01-cmd-alert", 1, 2, "Class A", make_cmd_alert),
    ("sf-w01-cmd-dais", 3, 2, "Class A", make_cmd_dais),
    ("sf-w01-cmd-datapad", 2, 2, "Class A", make_cmd_datapad),
    ("sf-w01-cmd-glass-rl", 4, 1, "Class A", make_cmd_glass_rl),
    ("sf-w01-cmd-deck-dc", 3, 2, "Class C (decal)", make_cmd_deck_dc),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF01 Bridge, Medbay & Lab - Batch sf01_b01 Command Bridge, Helm & Holomap (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(56, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 58, 75, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 47, 62, 255), outline=(86, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
