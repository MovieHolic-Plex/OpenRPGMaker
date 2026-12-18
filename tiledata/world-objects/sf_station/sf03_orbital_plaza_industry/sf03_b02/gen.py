#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b02.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b02
Title: 우주 정거장 관제실·관측소·통신 센터 (10)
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
# 1. sf-w03-obs-scope (3x3 = 48x48, Class A)
# Precision white-and-slate motorized deep-space observatory telescope on
# heavy azimuth turntable & U-fork gimbal mount with side radio dish feed.
# ---------------------------------------------------------------------------
def make_obs_scope() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(25.0, 42.5, 16.5, 4.2, asp[0])
    c.ellipse(26.0, 43.0, 14.0, 3.2, asp[1])

    # --- 1) Stabilizer Outrigger Feet (3/4 radial tripod pads) ---
    for fx0, fx1, fy in [(6, 10, 40), (37, 41, 40), (21, 26, 44)]:
        c.rect(fx0, fy, fx1, fy + 2, kur[0])
        c.hline(fx0 + 1, fx1 - 1, fy, stl[4])
        c.hline(fx0 + 1, fx1 - 1, fy + 1, stl[2])
        c.px(fx0 + 1, fy, whi[5])

    # --- 2) Heavy Motorized Azimuth Pedestal Base (x=10..37, y=31..44) ---
    c.ellipse(23.5, 40.5, 13.5, 4.2, kur[0])
    c.ellipse(23.5, 39.5, 12.8, 3.8, stl[1])
    c.rect(11, 35, 36, 40, kur[0])
    c.rect(12, 35, 35, 39, stl[2])
    # Cylindrical shading on pedestal drum
    c.rect(13, 35, 18, 39, stl[4])
    c.rect(19, 35, 27, 39, stl[3])
    c.rect(28, 35, 34, 39, stl[1])
    # Recessed azimuth degree scale & glowing cyan status strip
    c.hline(13, 34, 38, kur[1])
    for gx in range(14, 34, 3):
        c.px(gx, 38, gls[5])
    c.px(23, 38, org[4])
    c.px(24, 38, org[5])

    # 3/4 Top Turntable Plane of Azimuth Base (y=30..36)
    c.ellipse(23.5, 33.5, 13.5, 3.8, kur[1])
    c.ellipse(23.5, 33.2, 12.5, 3.1, ibu[5])
    c.ellipse(22.8, 32.8, 10.5, 2.3, cwh[4])
    c.hline(15, 31, 35, whi[5])  # crisp front rim highlight

    # --- 3) Motorized U-Fork Gimbal Yoke Arms (x=9..38, y=15..33) ---
    # Fork cross-saddle sitting on turntable
    c.chamfer_rect(10, 28, 37, 33, 2, kur[1])
    c.chamfer_rect(11, 28, 36, 31, 2, stl[3])
    c.hline(13, 34, 28, cwh[4])  # 3/4 top saddle highlight

    # Left Gimbal Fork Arm (x=9..15, y=15..30)
    c.chamfer_rect(9, 15, 15, 30, 1, kur[0])
    c.rect(10, 16, 14, 29, cwh[3])
    c.rect(10, 16, 14, 18, whi[5])  # 3/4 flat top cap of left arm
    c.vline(10, 17, 28, whi[6])     # top-left sunlit edge
    c.vline(14, 19, 29, stl[2])     # inner right shadow

    # Right Gimbal Fork Arm (x=32..38, y=15..30)
    c.chamfer_rect(32, 15, 38, 30, 1, kur[0])
    c.rect(33, 16, 37, 29, cwh[2])
    c.rect(33, 16, 37, 18, cwh[4])  # 3/4 flat top cap of right arm
    c.vline(33, 17, 28, cwh[4])
    c.vline(37, 18, 29, stl[1])

    # Altitude Servo Drive Drums on outer fork hubs (y=18..24)
    c.rect(6, 18, 9, 24, kur[1])
    c.rect(7, 19, 9, 23, stl[4])
    c.px(7, 19, whi[6])
    c.px(7, 21, tel[4])  # active servo LED

    c.rect(38, 18, 41, 24, kur[1])
    c.rect(38, 19, 40, 23, stl[2])
    c.px(39, 21, org[4])

    # --- 4) Auxiliary Co-Aligned Radio Parabolic Dish on Right Boom (x=37..45, y=6..16) ---
    c.line(36, 17, 40, 13, stl[3])
    c.ellipse(41.0, 10.5, 4.2, 4.8, kur[1])
    c.ellipse(41.0, 10.5, 3.4, 4.0, cwh[4])
    c.ellipse(40.5, 10.2, 2.5, 3.0, whi[5])
    c.ellipse(41.3, 10.8, 1.5, 1.8, stl[3])
    # Radio feed horn & struts
    c.line(39, 8, 43, 9, stl[4])
    c.line(39, 13, 43, 9, stl[2])
    c.px(43, 9, gls[5])
    c.px(44, 9, whi[6])

    # --- 5) Main Deep-Space Optical Telescope Tube Assembly (tilted 3/4 upward-left) ---
    # Rear Primary Mirror Cell & CCD Cryo-Camera (centered lower-right slightly: x=17..31, y=20..30)
    c.chamfer_rect(16, 20, 31, 29, 2, kur[0])
    c.chamfer_rect(17, 21, 30, 28, 2, stl[2])
    c.hline(18, 28, 21, stl[4])
    # Cooling fins & cryo-CCD sensor pod at rear bottom
    for fy in (23, 25, 27):
        c.hline(18, 29, fy, kur[1])
    c.rect(20, 26, 27, 30, kur[1])
    c.rect(21, 27, 26, 29, ibu[5])
    c.px(22, 28, gls[5])
    c.px(25, 28, red[4])
    # Coiled dark telemetry cable looping from CCD to fork base
    c.line(27, 29, 31, 32, kur[1])
    c.px(30, 31, blu[3])

    # Main White Composite Optical Barrel (angled 3/4 upward toward top-left: y=3..24, x=12..31)
    # Draw cylindrical barrel segments stepping subtly up-left to give dramatic 3/4 elevation & visible top spine!
    for seg_i, (sy0, sy1, sx0, sx1) in enumerate([
        (16, 22, 15, 31),
        (10, 16, 14, 30),
        (5, 11, 13, 29),
    ]):
        c.chamfer_rect(sx0, sy0, sx1, sy1, 2, kur[1])
        # Sunlit top-left white composite spine -> mid coolwhite -> lower-right slate shadow
        w_span = sx1 - sx0 - 2
        c.rect(sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1, cwh[3])
        c.rect(sx0 + 1, sy0 + 1, sx0 + 2 + w_span // 2, sy1 - 2, whi[5])
        c.rect(sx0 + 2, sy0 + 1, sx0 + 1 + w_span // 3, sy1 - 3, whi[6])  # bright 3/4 top cylinder crest
        c.rect(sx1 - 3, sy0 + 2, sx1 - 1, sy1 - 1, cwh[1])                # lower-right cylinder shade

    # Dark-slate CNC clamping rings & tension truss bars wrapping the white optical barrel
    c.chamfer_rect(15, 19, 31, 21, 1, kur[1])
    c.hline(16, 29, 19, stl[4])
    c.hline(16, 24, 19, ibu[6])
    c.chamfer_rect(14, 13, 30, 15, 1, kur[1])
    c.hline(15, 28, 13, stl[4])
    c.hline(15, 23, 13, ibu[6])
    # Orange precision alignment badge on barrel
    c.rect(23, 16, 26, 17, org[4])
    c.px(23, 16, org[5])

    # --- 6) Open Dew-Shield Aperture & Coated Sapphire Primary Objective Lens (x=12..28, y=2..11) ---
    c.ellipse(20.0, 6.8, 8.2, 4.8, kur[0])
    c.ellipse(20.0, 6.8, 7.3, 4.1, whi[5])      # bright white dew-shield outer rim
    c.ellipse(20.2, 7.0, 6.3, 3.4, kur[1])      # recessed dark baffle interior
    c.ellipse(20.4, 7.2, 5.2, 2.8, nav[1])      # deep multi-coated sapphire lens
    c.ellipse(20.0, 7.0, 4.0, 2.1, blu[2])
    c.ellipse(19.2, 6.5, 2.5, 1.3, gls[4])      # cyan anti-reflective optical gleam
    c.px(17, 6, gls[6])                         # crisp specular starlight glint
    c.px(18, 5, whi[6])
    c.px(19, 6, gls[5])
    c.px(22, 8, blu[4])                         # secondary bottom-right lens reflex

    # --- 7) Parallel Auxiliary Guide / Finder Scope on Top-Left Spine (x=9..16, y=6..16) ---
    c.line(14, 15, 11, 13, kur[1])
    c.line(13, 10, 10, 8, kur[1])
    c.rect(8, 6, 13, 14, kur[1])
    c.rect(9, 7, 12, 13, whi[5])
    c.vline(9, 7, 12, whi[6])
    c.vline(12, 8, 13, cwh[2])
    # Finder objective lens
    c.rect(9, 6, 11, 7, gls[4])
    c.px(9, 6, whi[6])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-obs-desk (4x2 = 64x32, Class A)
# Curved 3-tier astrophysics monitoring console with emission spectrum graphs,
# deep-space starfield map, sloped tactile control deck, and recessed knee bay.
# ---------------------------------------------------------------------------
def make_obs_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Curved bottom-right ground contact shadow
    c.rect(15, 28, 50, 29, asp[0])
    c.rect(4, 29, 18, 30, asp[0])
    c.rect(47, 29, 61, 30, asp[0])
    c.hline(6, 59, 30, asp[1])

    # --- 1) Front Elevation Base Pedestals & Recessed Center Knee-Well (y=20..29) ---
    # Center recessed knee-well bay (x=18..45, y=20..27)
    c.rect(18, 20, 45, 27, kur[0])
    c.rect(19, 21, 44, 26, kur[1])
    c.hline(20, 43, 21, gls[4])      # glowing cyan under-desk ambient LED strip
    c.hline(25, 38, 21, gls[6])
    # Footrest bar & cable conduit inside knee bay
    c.hline(21, 42, 25, stl[3])
    c.hline(21, 42, 26, kur[0])

    # Left & Right forward-swept curved side pedestals (x=2..18 and x=45..61, y=19..29)
    for px0, px1, is_left in [(2, 18, True), (45, 61, False)]:
        c.chamfer_rect(px0, 19, px1, 29, 2, kur[0])
        c.rect(px0 + 1, 20, px1 - 1, 28, cwh[2] if is_left else stl[3])
        c.vline(px0 + 1, 20, 27, cwh[4] if is_left else stl[4])
        c.vline(px1 - 1, 20, 27, stl[2] if is_left else stl[1])
        # Recessed dark-slate drive/cooling vents on front pedestals
        c.rect(px0 + 3, 22, px1 - 3, 26, kur[1])
        for vy in (23, 25):
            c.hline(px0 + 4, px1 - 4, vy, stl[2])
        c.px(px0 + 4, 21, tel[4] if is_left else blu[4])
        c.px(px0 + 6, 21, grn[4])
        # Brushed titanium toe-kick plinth
        c.hline(px0 + 2, px1 - 2, 28, kur[2])

    # --- 2) Tier 2 & 3: Curved 3/4 Sloped Control Deck & Worktop Plane (y=13..21) ---
    # Center deck section (x=15..48, y=13..20) + forward-curved outer wings (x=2..16, x=47..61, y=14..21)
    c.chamfer_rect(2, 13, 61, 20, 2, kur[1])
    c.rect(15, 13, 48, 19, cwh[4])
    c.hline(16, 47, 13, whi[5])
    # Forward-stepped left & right wings (curved C-desk top contour!)
    c.chamfer_rect(3, 14, 17, 20, 1, cwh[4])
    c.chamfer_rect(46, 14, 60, 20, 1, cwh[3])
    c.hline(4, 16, 14, whi[6])
    c.hline(16, 47, 19, whi[6])      # crisp front bevel of center desk
    c.hline(16, 47, 20, stl[2])      # center desk front lip thickness
    c.hline(4, 17, 20, whi[5])       # wing front bevels
    c.hline(46, 59, 20, cwh[4])

    # Tier-2 Mid-Step Instrument Strip (y=13..15) + Tier-3 Wrist/Keyboard Deck (y=16..18)
    c.hline(5, 58, 15, stl[3])       # crisp step seam between Tier 2 & Tier 3
    # Left wing tactile rotary dials & spectrum faders (x=5..15)
    c.rect(5, 16, 14, 18, kur[2])
    for kx in (6, 9, 12):
        c.px(kx, 17, whi[5])
        c.px(kx + 1, 17, tel[4])
    # Center backlit astrophysics keyboard & glowing cyan holo-trackpad (x=21..42)
    c.rect(21, 16, 35, 18, kur[1])
    for kx in range(22, 35, 2):
        c.px(kx, 16, gls[5])
        c.px(kx, 17, cwh[4])
    c.rect(37, 16, 42, 18, nav[1])
    c.frame(37, 16, 42, 18, gls[5])
    c.px(39, 17, whi[6])
    # Right wing telemetry keypad & alert buttons (x=49..58)
    c.rect(49, 16, 58, 18, kur[2])
    c.px(50, 17, org[4])
    c.px(52, 17, grn[4])
    c.px(54, 17, gls[5])
    c.px(56, 17, blu[4])

    # --- 3) Tier 1: Curved Upper Panoramic Monitor Bridge (y=2..13) ---
    # Center monitor housing (x=17..46, y=2..13)
    c.chamfer_rect(17, 2, 46, 13, 2, kur[0])
    # 3/4 Top canopy hood of center bridge (y=2..5)
    c.rect(19, 2, 44, 5, cwh[4])
    c.hline(19, 44, 2, whi[6])
    c.hline(18, 45, 5, whi[5])

    # Angled Left & Right Wing Monitor Housings (stepped 1px lower/forward: y=3..14)
    c.chamfer_rect(3, 3, 18, 14, 2, kur[0])
    c.rect(5, 3, 17, 5, cwh[4])
    c.hline(5, 17, 3, whi[6])
    c.hline(4, 17, 5, whi[5])

    c.chamfer_rect(45, 3, 60, 14, 2, kur[0])
    c.rect(46, 3, 58, 5, cwh[3])
    c.hline(46, 58, 3, whi[5])
    c.hline(46, 59, 5, cwh[4])

    # --- Screen A (Left Wing, x=5..16, y=6..12): Multi-Band Emission Spectrum Graph ---
    c.rect(5, 6, 16, 12, nav[0])
    c.hline(6, 15, 11, nav[2])  # baseline axis
    spec_heights = [
        (6, 9, blu[4]),
        (7, 8, gls[5]),
        (8, 7, tel[5]),
        (9, 9, gls[4]),
        (10, 7, whi[6]),
        (11, 8, org[4]),
        (12, 6, org[5]),
        (13, 8, pnk[4]),
        (14, 10, blu[4]),
        (15, 9, tel[4]),
    ]
    for sx, sy_top, scol in spec_heights:
        c.vline(sx, sy_top, 11, scol)

    # --- Screen B (Center Panoramic, x=19..44, y=6..12): Deep-Space Starfield & Orbit Map ---
    c.rect(19, 6, 44, 12, nav[0])
    # Subtle coordinate grid
    for gx in (25, 31, 37):
        c.vline(gx, 6, 12, nav[1])
    c.hline(19, 44, 9, nav[1])
    # Elliptical galactic orbit arc & constellation vectors
    c.ellipse_ring(31.5, 9.0, 9.5, 2.5, gls[3], steps=48)
    c.line(22, 10, 27, 7, blu[4])
    c.line(27, 7, 34, 8, blu[4])
    c.line(34, 8, 40, 7, gls[4])
    # Glowing spiral core / target star reticle
    c.px(31, 9, org[5])
    c.px(32, 9, whi[6])
    c.px(31, 8, org[4])
    # Crisp starfield points
    for sx, sy, sc in [
        (21, 7, whi[6]), (22, 10, gls[6]), (27, 7, whi[6]), (34, 8, tel[5]),
        (38, 11, gls[5]), (40, 7, whi[6]), (42, 10, blu[5]), (24, 11, blu[4]),
    ]:
        c.px(sx, sy, sc)

    # --- Screen C (Right Wing, x=47..58, y=6..12): Radio Pulsar Waveform & Telemetry ---
    c.rect(47, 6, 58, 12, nav[0])
    # Oscillating pulsar trace
    wave_y = [10, 10, 9, 7, 11, 6, 10, 9, 9, 8, 10, 10]
    for i, wy in enumerate(wave_y):
        c.px(47 + i, wy, grn[4] if i not in (3, 5) else whi[6])
    c.hline(48, 52, 7, gls[4])
    c.hline(54, 57, 11, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-obs-globe (2x3 = 32x48, Class A)
# Octagonal white-and-titanium holo-projector pedestal suspending a crisp
# rotating 3D cyan holographic planet globe with continental relief & ring.
# ---------------------------------------------------------------------------
def make_obs_globe() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # Bottom-right ground contact shadow
    c.ellipse(16.8, 43.8, 11.8, 3.2, asp[0])
    c.ellipse(17.5, 44.2, 10.0, 2.5, asp[1])

    # --- 1) Lower Octagonal Projector Pedestal (x=4..27, y=27..45) ---
    # Heavy dark-titanium floor plinth (y=39..44)
    c.chamfer_rect(4, 39, 27, 44, 3, kur[0])
    c.chamfer_rect(5, 39, 26, 43, 3, stl[2])
    c.hline(8, 23, 39, stl[4])
    # Glowing cyan base status accents
    c.hline(10, 21, 42, gls[4])
    c.hline(13, 18, 42, gls[6])

    # Waisted white-and-slate pedestal column (x=7..24, y=32..40)
    c.chamfer_rect(7, 32, 24, 40, 2, kur[1])
    c.rect(8, 33, 23, 39, cwh[3])
    c.rect(8, 33, 13, 39, whi[5])    # sunlit left column face
    c.rect(19, 33, 23, 39, cwh[1])   # shaded right column face
    # Front miniature telemetry readout panel (x=11..20, y=35..38)
    c.rect(11, 35, 20, 38, kur[0])
    c.rect(12, 36, 17, 37, nav[1])
    c.hline(12, 15, 36, gls[5])
    c.px(19, 36, org[4])
    c.px(19, 37, tel[4])

    # 3/4 Top Circular Emitter Dish Plane (x=4..27, y=26..34)
    c.ellipse(15.5, 30.2, 11.2, 4.0, kur[0])
    c.ellipse(15.5, 29.8, 10.4, 3.4, cwh[4])
    c.hline(9, 22, 27, whi[6])       # top-left dish rim glint
    c.hline(8, 23, 32, whi[5])       # crisp front dish rim bevel
    # Recessed glowing holo-emitter lens aperture
    c.ellipse(15.5, 29.6, 7.6, 2.3, kur[1])
    c.ellipse(15.5, 29.6, 6.4, 1.8, gls[3])
    c.ellipse(15.5, 29.6, 4.4, 1.2, gls[5])
    c.hline(13, 18, 29, whi[6])      # intense central projector core

    # --- 2) Upward Projection Light Cone Rays (y=22..28) ---
    for lx0, ly0, lx1, ly1, lcol in [
        (9, 29, 6, 20, gls[2]),
        (22, 29, 25, 20, gls[2]),
        (12, 28, 10, 23, gls[3]),
        (19, 28, 21, 23, gls[3]),
        (15, 28, 15, 24, gls[5]),
        (16, 28, 16, 24, tel[5]),
    ]:
        c.line(lx0, ly0, lx1, ly1, lcol)

    # --- 3) Back Arc of Tilted 3D Orbital Ring (behind planet, y=9..15) ---
    for i in range(48):
        ang = math.pi + (math.pi * i / 47.0)  # upper/back half
        rx, ry = 13.0, 4.2
        # Tilt ring by -16 degrees
        ux = rx * math.cos(ang)
        uy = ry * math.sin(ang)
        tx = int(round(15.5 + ux * 0.96 - uy * 0.26))
        ty = int(round(14.5 + ux * 0.26 + uy * 0.96))
        c.px(tx, ty, gls[2])

    # --- 4) Suspended 3D Rotating Cyan Holographic Planet Globe (cx=15.5, cy=14.5, r=8.8) ---
    cx, cy, rad = 15.5, 14.5, 8.8
    for y in range(5, 25):
        for x in range(6, 26):
            dx = (x - cx) / rad
            dy = (y - cy) / rad
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                # Holographic Fresnel limb glow (brighter cyan near outer spherical edge!)
                if dist > 0.86:
                    col = gls[5] if (dx + dy < 0.3) else gls[4]
                elif dist > 0.72:
                    col = gls[3]
                else:
                    # Interior translucent deep-sapphire hologram matrix with scanlines
                    col = gls[1] if (y % 2 == 0) else nav[1]
                c.px(x, y, col)

    # Longitude / Latitude Wireframe Grid Curves inside Globe
    c.hline(8, 23, 14, gls[2])       # equator wireframe
    c.hline(9, 22, 10, blu[2])       # northern tropic
    c.hline(9, 22, 18, blu[2])       # southern tropic
    for wy in range(7, 23):
        off = int(round(3.6 * math.sin(math.pi * (wy - 6) / 17.0)))
        c.px(15 - off, wy, blu[2])
        c.px(16 + off, wy, blu[2])

    # Polar Ice-Cap Scan Highlight (North Pole y=6..8)
    c.hline(13, 18, 6, whi[6])
    c.hline(12, 19, 7, gls[6])

    # Sculpted Holographic Continental Landmasses (crisp teal & bright cyan topography!)
    continents = [
        # Western / North-Central continent
        (11, 9, tel[3]), (12, 9, tel[4]), (13, 9, gls[5]),
        (10, 10, tel[3]), (11, 10, tel[5]), (12, 10, gls[6]), (13, 10, tel[4]), (14, 10, tel[3]),
        (10, 11, tel[4]), (11, 11, gls[5]), (12, 11, tel[5]), (13, 11, tel[4]),
        (11, 12, tel[3]), (12, 12, tel[4]), (13, 12, tel[3]),
        (12, 13, tel[3]), (13, 13, tel[4]),
        # Eastern / Equatorial archipelago & continent
        (17, 11, tel[3]), (18, 11, tel[4]), (19, 11, tel[5]), (20, 11, gls[5]),
        (16, 12, tel[3]), (17, 12, tel[5]), (18, 12, gls[6]), (19, 12, tel[5]), (20, 12, tel[4]), (21, 12, tel[3]),
        (17, 13, tel[4]), (18, 13, tel[5]), (19, 13, tel[4]), (20, 13, tel[3]),
        (18, 14, tel[3]), (19, 14, tel[4]), (20, 14, tel[4]),
        (17, 16, tel[3]), (18, 16, tel[4]), (19, 16, tel[5]),
        (16, 17, tel[3]), (17, 17, tel[5]), (18, 17, gls[5]), (19, 17, tel[3]),
        (17, 18, tel[4]), (18, 18, tel[3]),
        # Southern sub-continent
        (11, 17, tel[3]), (12, 17, tel[4]), (13, 17, tel[3]),
        (12, 18, tel[4]), (13, 18, tel[5]),
        (13, 19, tel[3]),
    ]
    for lx, ly, lcol in continents:
        c.px(lx, ly, lcol)

    # Active Horizontal Laser Elevation Scan Band + Amber Anomaly Target Reticle
    c.hline(8, 23, 15, tel[5])
    c.hline(11, 20, 15, whi[6])
    # Target ping marker at (18, 12)
    c.px(18, 12, org[5])
    c.px(17, 12, org[4])
    c.px(19, 12, org[4])
    c.px(18, 11, org[4])
    c.px(18, 13, org[4])

    # Top-left spherical specular star glint
    c.px(10, 8, whi[6])
    c.px(9, 9, whi[6])
    c.px(11, 8, gls[6])

    # --- 5) Front Arc of Tilted 3D Orbital Ring + Orbiting Telemetry Satellite ---
    for i in range(56):
        ang = math.pi * i / 55.0  # lower/front half passing in front of globe!
        rx, ry = 13.2, 4.2
        ux = rx * math.cos(ang)
        uy = ry * math.sin(ang)
        tx = int(round(15.5 + ux * 0.96 - uy * 0.26))
        ty = int(round(14.5 + ux * 0.26 + uy * 0.96))
        c.px(tx, ty, gls[6] if 14 <= i <= 40 else gls[4])

    # Tiny orbiting moon / beacon node on right orbital apex (x=28, y=17..18)
    c.rect(27, 17, 28, 18, whi[6])
    c.px(29, 17, org[5])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-obs-wall (4x3 = 64x48, Class A)
# Multi-panel dark control-room display wall showing star-system orbit rings,
# docking traffic schematic, polar radar sweep, 3/4 overhead canopy & base bus.
# ---------------------------------------------------------------------------
def make_obs_wall() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Bottom-right ground contact shadow
    c.chamfer_rect(4, 44, 62, 46, 2, asp[0])
    c.hline(6, 61, 47, asp[1])

    # --- 1) Main Freestanding Structural Frame (x=2..61, y=2..45) ---
    c.chamfer_rect(2, 2, 61, 45, 2, kur[0])

    # --- 2) 3/4 Top Structural Canopy & Cooling Header (y=2..11 -> 10px top plane!) ---
    c.chamfer_rect(3, 3, 60, 10, 2, stl[3])
    c.rect(5, 3, 58, 8, ibu[5])
    c.hline(5, 58, 3, cwh[4])        # sunlit rear-top edge
    c.rect(6, 4, 57, 7, stl[4])
    # Recessed top cooling louver bays & signal bus bars on top plane
    for bx0 in (8, 24, 40):
        c.rect(bx0, 5, bx0 + 13, 7, kur[2])
        c.hline(bx0 + 1, bx0 + 12, 6, stl[2])
    # Overhead status beacon bars embedded in canopy brow (y=9..10)
    c.hline(3, 60, 9, cwh[4])
    c.hline(3, 60, 10, whi[5])       # crisp front canopy lip highlight
    c.hline(10, 18, 9, gls[5])
    c.hline(27, 36, 9, org[4])       # central sector alert indicator
    c.hline(45, 53, 9, gls[5])
    c.hline(3, 60, 11, kur[0])       # 1px canopy overhang shadow

    # --- 3) Left & Right Heavy Angled Titanium Stanchion Pillars (x=2..5, x=58..61) ---
    c.rect(3, 11, 5, 34, stl[4])
    c.vline(3, 11, 34, cwh[4])
    c.rect(58, 11, 60, 34, stl[2])
    c.vline(60, 11, 34, stl[1])

    # --- 4) Panoramic 3-Section Dark Display Wall Array (x=6..57, y=12..33) ---
    c.rect(6, 12, 57, 33, kur[1])
    # Vertical slim mullions separating Left (6..18), Center (20..43), Right (45..57)
    c.vline(19, 12, 33, stl[2])
    c.vline(44, 12, 33, stl[2])

    # === Left Display (x=6..18, y=13..32): Docking Bay Berths & Traffic Queue ===
    c.rect(6, 13, 18, 22, nav[0])
    c.hline(7, 17, 14, gls[4])       # header bar "DOCK TRAFFIC"
    # 4 Docking berth schematic slots
    for bi, (by, bcol) in enumerate([(16, grn[4]), (18, grn[4]), (20, org[4])]):
        c.rect(7, by, 10, by + 1, stl[3])
        c.px(11, by, bcol)
        c.hline(13, 17, by, gls[5] if bcol == grn[4] else org[5])
    # Lower Left Sub-panel (y=24..32): Scrolling Approach Telemetry
    c.hline(6, 18, 23, stl[1])
    c.rect(6, 24, 18, 32, nav[0])
    for ry, rlen, rcol in [(25, 9, gls[5]), (27, 7, blu[4]), (29, 10, tel[4]), (31, 6, gls[4])]:
        c.hline(7, 7 + rlen, ry, rcol)
        c.px(17, ry, grn[4] if ry != 29 else org[4])

    # === Center Main Display (x=20..43, y=13..32): Star-System Orbit Rings & Vectors ===
    c.rect(20, 13, 43, 32, nav[0])
    # Subtle polar coordinate crosshairs
    c.hline(21, 42, 22, nav[1])
    c.vline(31, 14, 31, nav[1])
    # 3 Concentric elliptical orbit rings around central primary star/station
    c.ellipse_ring(31.5, 22.5, 10.2, 7.2, blu[2], steps=64)
    c.ellipse_ring(31.5, 22.5, 7.2, 5.0, gls[3], steps=52)
    c.ellipse_ring(31.5, 22.5, 4.0, 2.8, gls[5], steps=36)
    # Central glowing golden primary star / orbital station hub
    c.rect(31, 22, 32, 23, whi[6])
    c.px(30, 22, org[5])
    c.px(33, 23, org[5])
    c.px(31, 21, org[4])
    c.px(32, 24, org[4])
    # Orbiting planets & docking approach vector corridor
    c.rect(24, 20, 25, 21, tel[5])   # inner cyan planet
    c.px(24, 20, whi[6])
    c.rect(38, 25, 39, 26, blu[5])   # outer blue gas planet
    c.line(21, 15, 28, 20, grn[3])   # inbound approach trajectory
    c.px(23, 16, grn[5])             # ship chevron 1
    c.px(26, 18, org[5])             # ship chevron 2
    # Top-left & bottom-right HUD status overlays inside main screen
    c.hline(21, 26, 14, gls[5])
    c.hline(37, 42, 31, tel[4])

    # === Right Display (x=45..57, y=13..32): Polar Radar Sweep & Comm Channels ===
    c.rect(45, 13, 57, 23, nav[0])
    c.ellipse_ring(51.0, 18.0, 4.6, 4.2, tel[2], steps=36)
    c.ellipse_ring(51.0, 18.0, 2.3, 2.1, tel[3], steps=24)
    c.line(51, 18, 54, 15, tel[5])   # active radar sweep beam
    c.px(51, 18, whi[6])
    c.px(53, 16, grn[5])             # radar contact blip
    c.px(48, 20, org[5])             # second contact blip
    # Lower Right Sub-panel (y=25..32): Comm Signal Bars & Alert Status
    c.hline(45, 57, 24, stl[1])
    c.rect(45, 25, 57, 32, nav[0])
    bar_hs = [3, 5, 4, 6, 5, 2, 4, 5, 3]
    for idx, bh in enumerate(bar_hs):
        bx = 47 + idx
        bcol = tel[4] if bh < 5 else (gls[6] if bh == 6 else grn[4])
        c.vline(bx, 31 - bh, 31, bcol)
    c.px(56, 26, red[4])

    # --- 5) Projecting 3/4 Lower Base Credenza & Power Bus Plinth (y=34..45) ---
    # 4px deep 3/4 sunlit horizontal service ledge (y=34..37)
    c.rect(3, 34, 60, 37, ibu[5])
    c.hline(3, 60, 34, cwh[4])
    c.hline(3, 60, 37, whi[5])       # crisp front ledge highlight
    # Status LEDs & recessed data ports along service ledge
    for lx in (9, 13, 25, 31, 38, 50, 54):
        c.px(lx, 35, gls[5] if lx != 31 else org[4])

    # Front Equipment Cabinet Plinth (y=38..44) with 4 modular access bays
    c.rect(3, 38, 60, 44, stl[2])
    c.hline(3, 60, 38, kur[1])
    for bay_i in range(4):
        bx0 = 5 + bay_i * 14
        bx1 = bx0 + 11
        c.rect(bx0, 39, bx1, 43, kur[1])
        c.hline(bx0 + 1, bx1 - 1, 39, stl[3])
        c.hline(bx0 + 2, bx1 - 2, 41, kur[0])
        c.hline(bx0 + 2, bx1 - 2, 42, stl[2])
        c.px(bx0 + 2, 40, blu[4] if bay_i % 2 == 0 else tel[4])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-obs-rack (2x3 = 32x48, Class A)
# Tall scientific spectrum signal receiver rack packed with green CRT
# oscilloscope, backlit analog telemetry dials, spectrum LED analyzer & patch coax.
# ---------------------------------------------------------------------------
def make_obs_rack() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Bottom-right ground contact shadow
    c.chamfer_rect(5, 44, 29, 46, 2, asp[0])
    c.hline(7, 28, 47, asp[1])

    # --- 1) Main 19-Inch Scientific Rack Cabinet Silhouette (x=3..28, y=3..45) ---
    c.chamfer_rect(3, 3, 28, 45, 1, kur[0])

    # --- 2) 3/4 Top Roof Plane (y=3..12 -> 10px deep 3/4 top surface!) ---
    c.rect(4, 4, 27, 11, cwh[3])
    c.hline(4, 27, 4, whi[5])        # rear-top sunlit edge
    c.vline(4, 4, 11, whi[5])        # left-top sunlit edge
    c.hline(4, 27, 11, whi[6])       # crisp front roof overhang bevel
    c.hline(4, 27, 12, kur[0])       # 1px eave shadow

    # Circular recessed exhaust fan grille on left-center of roof (x=6..15, y=5..9)
    c.ellipse(10.5, 7.2, 4.2, 2.2, stl[2])
    c.ellipse(10.5, 7.2, 3.2, 1.5, kur[1])
    c.hline(8, 13, 7, stl[3])
    c.vline(10, 6, 8, stl[3])

    # Top-mounted RF Waveguide & Dual Coax Telemetry Stubs on rear-right (x=18..25, y=1..8)
    c.rect(18, 5, 25, 9, kur[1])
    c.rect(19, 5, 24, 8, stl[4])
    c.hline(19, 24, 5, whi[6])
    # Twin vertical RF antenna/waveguide stubs protruding slightly above top edge
    c.vline(20, 1, 5, stl[5])
    c.px(20, 1, gls[6])
    c.vline(23, 2, 5, stl[4])
    c.px(23, 2, org[5])

    # --- 3) Rack Front Side Rails & Mounting Bolts (x=4..5 and x=26..27, y=13..43) ---
    c.rect(4, 13, 5, 43, stl[3])
    c.vline(4, 13, 43, cwh[4])       # left sunlit bezel
    c.rect(26, 13, 27, 43, stl[1])
    for sy in range(15, 43, 5):
        c.px(5, sy, whi[5])          # rack cage-nut screws
        c.px(26, sy, stl[4])

    # --- 4) Module 1 (y=13..22): Dual-Trace CRT Oscilloscope Unit ---
    c.rect(6, 13, 25, 22, cwh[2])
    c.hline(6, 25, 13, cwh[4])
    # Recessed phosphor-green CRT oscilloscope screen (x=7..18, y=14..21)
    c.rect(7, 14, 18, 21, kur[0])
    c.rect(8, 15, 17, 20, fol[0])
    # Subtle graticule crosshairs
    c.hline(8, 17, 18, fol[1])
    c.vline(12, 15, 20, fol[1])
    # Crisp glowing dual sine/chirp waveform trace!
    scope_pts = [(8, 18), (9, 17), (10, 15), (11, 18), (12, 20), (13, 17), (14, 15), (15, 18), (16, 19), (17, 17)]
    for sx, sy in scope_pts:
        c.px(sx, sy, grn[5] if sy <= 16 else grn[4])
    c.px(10, 15, whi[6])             # phosphor peak glint
    c.px(14, 15, whi[6])
    # Oscilloscope rotary knobs & trigger LED on right side (x=20..24)
    for kx, ky in [(20, 15), (23, 15), (20, 18), (23, 18)]:
        c.rect(kx, ky, kx + 1, ky + 1, kur[1])
        c.px(kx, ky, whi[5])
    c.px(20, 21, grn[4])
    c.px(23, 21, org[4])

    c.hline(6, 25, 23, kur[0])       # module seam 1

    # --- 5) Module 2 (y=24..30): Triple Backlit Analog Telemetry Dials ---
    c.rect(6, 24, 25, 30, stl[2])
    c.hline(6, 25, 24, stl[4])
    for dx0, needle_col, nx in [(7, red[3], 10), (13, blu[3], 15), (19, org[3], 22)]:
        c.rect(dx0, 25, dx0 + 4, 28, kur[0])
        c.rect(dx0 + 1, 26, dx0 + 3, 28, cre[6])
        c.px(dx0 + 1, 26, whi[6])
        c.line(dx0 + 2, 28, nx, 26, needle_col)
    # Calibration toggle switches under meters
    for tx in (8, 11, 15, 18, 21, 24):
        c.px(tx, 29, whi[5] if tx % 2 == 0 else tel[4])

    c.hline(6, 25, 31, kur[0])       # module seam 2

    # --- 6) Module 3 (y=32..38): Digital Spectrum Receiver & Coax Patch Loop ---
    c.rect(6, 32, 25, 38, ibu[2])
    c.hline(6, 25, 32, stl[3])
    # Wide LED frequency waterfall window (x=7..18, y=33..37)
    c.rect(7, 33, 18, 37, nav[0])
    spec_cols = [blu[4], gls[4], tel[5], gls[6], org[5], tel[4], blu[5], gls[4], tel[4], blu[3]]
    spec_h = [2, 3, 4, 4, 3, 2, 3, 4, 2, 1]
    for i, (sh, sc) in enumerate(zip(spec_h, spec_cols)):
        c.vline(8 + i, 37 - sh, 36, sc)
    # BNC patch jacks & hanging blue coaxial jumper cable on right (x=20..24)
    c.px(20, 34, whi[5])
    c.px(23, 34, whi[5])
    c.px(20, 36, whi[5])
    c.px(23, 36, whi[5])
    # Draped blue coax patch cord connecting (20,34) -> (24,39)
    c.line(20, 35, 22, 38, blu[4])
    c.line(22, 38, 24, 35, blu[5])

    c.hline(6, 25, 39, kur[0])       # module seam 3

    # --- 7) Module 4 (y=40..44): Lower Power Bus, Intake Grille & Heavy Feet ---
    c.rect(6, 40, 25, 44, kur[1])
    for gy in (41, 43):
        c.hline(8, 20, gy, stl[2])
    # Master green illuminated power switch
    c.rect(22, 41, 23, 42, grn[4])
    c.px(22, 41, grn[5])
    # Heavy rubberized rack feet
    c.rect(4, 44, 8, 45, kur[0])
    c.rect(23, 44, 27, 45, kur[0])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-obs-chair (1x2 = 16x32, Class A)
# Sleek dark-slate ergonomic control-room mesh swivel chair on five-star
# brushed-chrome caster base (3/4 front-angled RPG readability).
# ---------------------------------------------------------------------------
def make_obs_chair() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow under 5-star caster footprint
    c.ellipse(8.2, 28.2, 6.2, 2.4, asp[0])
    c.hline(4, 13, 30, asp[1])

    # --- 1) Five-Star Brushed Chrome Caster Base (y=22..29) ---
    # Pneumatic center cylinder
    c.rect(7, 20, 8, 25, kur[1])
    c.vline(7, 21, 25, stl[5])
    c.vline(8, 21, 25, stl[2])

    # 5 radiating chrome legs
    c.line(7, 25, 2, 27, stl[5])     # front-left leg (sunlit)
    c.line(8, 25, 13, 27, stl[3])    # front-right leg
    c.line(7, 25, 5, 29, stl[5])     # lower-left leg
    c.line(8, 25, 10, 29, stl[4])    # lower-right leg
    c.line(7, 24, 3, 24, stl[3])     # rear-left leg
    c.px(7, 25, whi[6])              # chrome hub glint

    # Twin-wheel dark casters at the 5 tips
    for cx, cy in [(2, 27), (13, 27), (5, 29), (10, 29), (3, 25)]:
        c.rect(cx, cy, cx + 1, cy + 1, kur[0])
        c.px(cx, cy, stl[3])

    # --- 2) Contoured 3/4 Waterfall Seat Cushion (x=3..12, y=15..20) ---
    c.chamfer_rect(3, 15, 12, 20, 1, kur[0])
    c.rect(4, 15, 11, 18, kur[3])    # 3/4 top seat plane
    c.hline(4, 10, 15, stl[4])       # rear/left cushion highlight
    c.rect(5, 16, 10, 17, kur[2])    # contoured ergonomic seat bolster
    c.hline(4, 11, 18, gls[4])       # sleek cyan piping trim along front seat edge
    c.hline(4, 11, 19, kur[1])       # thick waterfall front cushion lip

    # --- 3) Sculpted Titanium T-Armrests (x=1..3 and x=12..14, y=12..18) ---
    # Left armrest
    c.vline(2, 13, 17, stl[4])
    c.hline(1, 3, 12, kur[2])
    c.px(1, 12, stl[5])
    # Right armrest
    c.vline(13, 13, 17, stl[2])
    c.hline(12, 14, 12, kur[2])
    c.px(12, 12, stl[4])

    # --- 4) Framed Breathable Dark-Mesh Backrest & Headrest (x=4..11, y=2..15) ---
    # Headrest bolster with 3/4 top edge (y=2..5, x=5..10)
    c.rect(5, 2, 10, 5, kur[0])
    c.hline(5, 10, 2, cwh[4])        # 3/4 top headrest thickness
    c.px(5, 2, whi[6])
    c.rect(6, 3, 9, 4, kur[2])
    c.hline(6, 9, 3, kur[3])

    # Titanium exo-spine neck connector
    c.rect(7, 5, 8, 6, stl[5])

    # Ergonomic mesh lumbar frame (x=4..11, y=6..15)
    c.chamfer_rect(4, 6, 11, 15, 1, kur[0])
    c.hline(5, 10, 6, cwh[4])        # 3/4 top shoulder rail of backrest
    c.vline(4, 7, 14, stl[5])        # brushed titanium left frame rail
    c.vline(11, 7, 14, stl[2])       # shaded titanium right frame rail
    # Breathable woven mesh interior dither (x=5..10, y=7..14)
    for my in range(7, 15):
        for mx in range(5, 11):
            c.px(mx, my, kur[2] if (mx + my) % 2 == 0 else stl[2])
    # Horizontal dynamic lumbar support band across mid-back (y=11)
    c.hline(5, 10, 11, ibu[5])
    c.px(7, 11, gls[5])              # subtle cyan spine emblem

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-obs-table (4x2 = 64x32, Class A)
# Long chamfered frosted-glass briefing table with glowing embedded tablet
# screens around the perimeter, central star-chart slate & twin titanium legs.
# ---------------------------------------------------------------------------
def make_obs_table() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft ground contact shadow beneath twin trestle pedestals & overhang
    c.chamfer_rect(6, 26, 59, 29, 3, asp[0])
    c.hline(10, 56, 30, asp[1])

    # --- 1) Twin Sculpted Brushed-Titanium Trestle Pedestals & Power Spine (y=19..28) ---
    # Central under-table power conduit beam (x=18..45, y=22..24)
    c.rect(18, 22, 45, 24, kur[1])
    c.hline(19, 44, 23, stl[3])
    c.hline(25, 38, 23, gls[4])      # glowing power bus core

    # Left & Right architectural angled pedestal legs (x=10..19 and x=44..53, y=19..28)
    for lx0, lx1 in [(10, 19), (44, 53)]:
        c.chamfer_rect(lx0, 19, lx1, 28, 1, kur[0])
        c.rect(lx0 + 1, 20, lx1 - 1, 26, stl[3])
        c.rect(lx0 + 1, 20, lx0 + 3, 26, cwh[4])  # sunlit left leg bevel
        c.vline(lx0 + 1, 20, 26, whi[5])
        c.vline(lx1 - 1, 20, 26, stl[1])
        # Wide splayed floor runner foot (y=26..28)
        c.chamfer_rect(lx0 - 2, 26, lx1 + 2, 28, 1, kur[0])
        c.hline(lx0 - 1, lx1 + 1, 27, ibu[5])
        c.px(lx0 + 4, 23, gls[5])

    # --- 2) Chamfered 3/4 Frosted-Glass Tabletop Plane (x=2..61, y=3..20) ---
    # Outer dark-slate rim + brushed platinum bezel + thick illuminated glass edge
    c.chamfer_rect(2, 3, 61, 20, 4, kur[1])
    # Thick front elevation apron of tabletop (y=18..20): titanium frame + glowing cyan glass edge
    c.chamfer_rect(3, 17, 60, 19, 3, stl[3])
    c.hline(6, 57, 18, gls[6])       # illuminated frosted-glass front edge!
    c.hline(7, 56, 19, ibu[4])       # titanium lower support lip

    # Brushed platinum outer tabletop bezel (y=3..17)
    c.chamfer_rect(3, 3, 60, 17, 3, cwh[4])
    c.hline(6, 57, 3, whi[6])        # crisp top-left sunlit rim
    c.line(3, 6, 6, 3, whi[6])

    # Recessed Frosted Cyan-White Glass Surface (x=5..58, y=5..16)
    c.chamfer_rect(5, 5, 58, 16, 2, gls[5])
    c.chamfer_rect(6, 6, 57, 15, 2, gls[6])
    # Subtle muted shadow of under-table titanium trestles seen through frosted glass!
    c.rect(12, 7, 17, 14, gls[4])
    c.rect(46, 7, 51, 14, gls[4])
    c.hline(18, 45, 10, gls[5])

    # Crisp diagonal frosted-glass specular sheen streaks
    c.line(8, 14, 15, 7, whi[6])
    c.line(9, 14, 16, 7, cwh[5])
    c.line(48, 14, 54, 8, whi[6])

    # --- 3) Central Shared Holographic Tactical Briefing Slate (x=24..39, y=8..13) ---
    c.rect(24, 8, 39, 13, nav[1])
    c.frame(24, 8, 39, 13, gls[4])
    # Orbit chart & target markers on center tabletop display
    c.ellipse_ring(31.5, 10.5, 5.2, 1.8, tel[4], steps=32)
    c.px(31, 10, whi[6])
    c.px(32, 11, org[5])
    c.px(28, 10, gls[6])
    c.px(35, 11, grn[4])

    # --- 4) 6 Embedded Glowing Briefing Tablet Pads Around Table Perimeter ---
    # 3 far-side seats (y=5..7) + 3 near-side seats (y=13..15)
    tablet_slots = [
        (9, 5, tel[5]),
        (28, 5, gls[5]),
        (47, 5, blu[5]),
        (9, 13, gls[5]),
        (28, 14, tel[5]),
        (47, 13, org[4]),
    ]
    for tx, ty, accent in tablet_slots:
        th = 1 if ty == 14 else 2
        c.rect(tx, ty, tx + 7, ty + th, nav[0])
        c.hline(tx + 1, tx + 4, ty, whi[6])
        if th == 2:
            c.hline(tx + 1, tx + 6, ty + 1, accent)
            c.px(tx + 6, ty, grn[4])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-obs-server (2x2 = 32x32, Class A)
# Low horizontal titanium auxiliary orbital-compute cabinet humming with neat
# sapphire/cyan status LEDs, dual hot-swap blade bays, and top heatsink fins.
# ---------------------------------------------------------------------------
def make_obs_server() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Bottom-right ground contact shadow
    c.chamfer_rect(4, 27, 29, 29, 2, asp[0])
    c.hline(6, 28, 30, asp[1])

    # --- 1) Outer Chamfered Horizontal Titanium Chassis (x=2..29, y=4..28) ---
    c.chamfer_rect(2, 4, 29, 28, 2, kur[0])

    # --- 2) 3/4 Brushed-Titanium Top Plane (y=4..13 -> 10px deep!) ---
    c.chamfer_rect(3, 5, 28, 13, 2, cwh[3])
    c.hline(5, 26, 5, whi[6])        # sunlit rear-top bevel
    c.line(3, 7, 5, 5, whi[6])       # sunlit top-left chamfer
    c.rect(4, 6, 27, 12, cwh[4])
    c.hline(4, 27, 13, whi[6])       # crisp front top-lip highlight
    c.hline(3, 28, 14, kur[0])       # 1px overhang seam

    # Recessed dark-slate heatsink fin array on left-center of top deck (x=6..17, y=7..11)
    c.rect(6, 7, 17, 11, kur[1])
    for fx in range(7, 17, 2):
        c.vline(fx, 7, 11, stl[4])
    # Flush circular telemetry/fiber port & status ring on right of top deck (x=20..25, y=7..11)
    c.rect(20, 7, 25, 11, stl[2])
    c.rect(21, 8, 24, 10, nav[1])
    c.px(22, 9, gls[6])
    c.px(23, 9, blu[5])

    # --- 3) Front Compute Blade Elevation (y=15..27) ---
    c.rect(3, 15, 28, 27, stl[3])
    # Brushed titanium shock-mount corner bumpers
    c.rect(3, 15, 4, 26, cwh[4])
    c.vline(3, 15, 26, whi[5])
    c.rect(27, 15, 28, 26, stl[2])

    # Center vertical bus divider with vertical cyan fiber activity bar
    c.rect(15, 15, 16, 26, kur[1])
    c.vline(15, 16, 25, blu[4])
    c.px(15, 18, gls[6])
    c.px(15, 22, whi[6])

    # Twin Side-by-Side Hot-Swap Compute Bays (Left x=5..14, Right x=17..26), 3 blades each
    for bx0, bx1, seed in [(5, 14, 0), (17, 26, 1)]:
        for bi, by in enumerate((16, 20, 24)):
            c.rect(bx0, by, bx1, by + 2, kur[1])
            c.hline(bx0, bx1, by, stl[2])
            # Micro-perforated intake mesh dots
            for mx in range(bx0 + 1, bx0 + 5, 2):
                c.px(mx, by + 1, asp[2])
            # Neat row of glowing sapphire & cyan status LEDs!
            c.px(bx1 - 4, by + 1, blu[5])
            c.px(bx1 - 3, by + 1, gls[6] if (bi + seed) % 2 == 0 else blu[4])
            c.px(bx1 - 2, by + 1, tel[5] if (bi == 1 and seed == 0) else blu[5])
            # Silver hot-swap ejector latch on right end of blade
            c.vline(bx1, by, by + 1, cwh[4])

    # Low rubberized vibration-damping feet (y=28)
    c.rect(5, 27, 8, 28, kur[0])
    c.rect(23, 27, 26, 28, kur[0])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-obs-clock (3x1 = 48x16, Class A, hang=true)
# Wall-mounted wide digital galactic standard chronometer & docking countdown
# display panel. Cleanly wall-mounted (3/4 top housing depth, no floor shadow).
# ---------------------------------------------------------------------------
def _draw_digit_3x5(
    c: Canvas,
    ox: int,
    oy: int,
    glyph: str,
    fg: tuple[int, int, int, int],
    hi: tuple[int, int, int, int],
) -> None:
    """Crisp 3x5 pixel digital 7-segment glyph helper."""
    patterns: dict[str, list[str]] = {
        "0": ["111", "101", "101", "101", "111"],
        "1": ["010", "110", "010", "010", "111"],
        "2": ["111", "001", "111", "100", "111"],
        "4": ["101", "101", "111", "001", "001"],
        "8": ["111", "101", "111", "101", "111"],
        "-": ["000", "000", "111", "000", "000"],
    }
    rows = patterns[glyph]
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.px(ox + dx, oy + dy, hi if dy == 0 else fg)


def make_obs_clock() -> Canvas:
    c = Canvas(3, 1)  # 48x16 (hang=true)
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Top flush wall-mounting brackets (x=7..10 and x=37..40, y=0..2)
    for mx in (7, 37):
        c.rect(mx, 0, mx + 3, 2, kur[1])
        c.hline(mx + 1, mx + 2, 0, stl[5])
        c.px(mx + 1, 1, whi[5])

    # Subtle 1px wall contact drop-shadow directly behind lower-right edge (no floor shadow!)
    c.hline(3, 46, 15, asp[0])
    c.vline(47, 4, 14, asp[0])

    # --- 1) Chamfered Wide Titanium Wall Housing (x=1..46, y=1..14) ---
    c.chamfer_rect(1, 1, 46, 14, 1, kur[0])

    # 3px 3/4 Top Housing Plane projecting from wall (y=1..3)
    c.hline(2, 45, 1, whi[5])
    c.hline(2, 45, 2, cwh[4])
    c.hline(2, 45, 3, ibu[6])        # crisp front bezel ridge

    # Front brushed-titanium faceplate frame (y=4..13)
    c.rect(2, 4, 45, 13, stl[2])
    c.vline(2, 4, 13, cwh[3])        # sunlit left bezel edge
    c.hline(2, 45, 13, kur[2])       # shaded bottom bezel edge

    # --- 2) Left Display Window (x=4..27, y=5..12): Galactic Standard Time "21:08" ---
    c.rect(4, 5, 27, 12, nav[0])
    c.hline(4, 27, 4, kur[1])        # recessed top inner shadow
    # Micro status header ticks ("GST" telemetry bar + sync dot)
    c.hline(5, 9, 5, blu[4])
    c.px(26, 5, tel[5])

    # Crisp glowing cyan-white 3x5 digits: "21:08" at y=7..11
    _draw_digit_3x5(c, 6, 7, "2", gls[5], whi[6])
    _draw_digit_3x5(c, 10, 7, "1", gls[5], whi[6])
    # Blinking colon at x=14
    c.px(14, 8, whi[6])
    c.px(14, 10, gls[6])
    _draw_digit_3x5(c, 16, 7, "0", gls[5], whi[6])
    _draw_digit_3x5(c, 20, 7, "8", gls[5], whi[6])
    # Seconds sub-tick bar at x=25
    c.vline(25, 8, 11, tel[4])
    c.px(25, 8, whi[6])

    # Center titanium divider mullion (x=28)
    c.vline(28, 5, 12, stl[3])

    # --- 3) Right Display Window (x=29..43, y=5..12): Docking Countdown "-04" ---
    c.rect(29, 5, 43, 12, kur[0])
    c.hline(29, 43, 4, kur[1])
    # Amber docking alert header strip & green lock LED
    c.hline(30, 36, 5, org[3])
    c.px(42, 5, grn[5])

    # Glowing amber/gold countdown digits "-04" at y=7..11
    _draw_digit_3x5(c, 30, 7, "-", org[4], org[5])
    _draw_digit_3x5(c, 34, 7, "0", org[4], org[5])
    _draw_digit_3x5(c, 38, 7, "4", org[5], whi[6])
    c.px(42, 11, org[4])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-obs-grid-dc (3x2 = 48x32, Class C, decal=true)
# Walkable textured dark-slate ESD anti-static control-room rubber floor mat.
# Lies strictly flat on deck (chamfered beveled rubber ramp edge, zero height wall).
# ---------------------------------------------------------------------------
def make_obs_grid_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (Class C flat walkable floor decal)
    kur = R["kuro"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    stl = R["steel"]
    gls = R["glass"]
    org = R["orange"]
    yel = R["yellow"]

    # --- 1) Flat Chamfered Beveled Rubber Safety Perimeter (x=1..46, y=2..29, cut=3) ---
    # Outer 1px low-profile rubber contact edge (soft dark-slate ramp, NO cast shadow)
    c.chamfer_rect(1, 2, 46, 29, 3, kur[1])

    # Sloped 2px safety ramp border: top & left catch subtle deck light; bottom & right slope into shade
    c.chamfer_rect(2, 3, 45, 28, 2, asp[2])
    c.hline(4, 43, 3, asp[4])        # top beveled ramp catching top-left light
    c.vline(2, 5, 26, asp[3])        # left beveled ramp
    c.line(2, 5, 4, 3, asp[4])       # top-left chamfer glint
    c.hline(4, 43, 28, kur[0])       # bottom beveled ramp edge
    c.vline(45, 5, 26, asp[1])       # right beveled ramp edge

    # Recessed cyan/silver ESD safety corner ticks on the 4 bevel corners
    for cx0, cx1, cy in [(5, 8, 4), (39, 42, 4), (5, 8, 27), (39, 42, 27)]:
        c.hline(cx0, cx1, cy, gls[3])
        c.px(cx0 + 1, cy, yel[4])

    # Inner recessed perimeter drainage/anti-curl groove (x=4..43, y=5..26)
    c.frame(4, 5, 43, 26, kur[0])

    # --- 2) Interlocking Textured Dark-Slate ESD Rubber Mat Field (x=5..42, y=6..25) ---
    c.rect(5, 6, 42, 25, tar[1])

    # 3 Modular Interlocking Tile Sections (x=5..17, 18..30, 31..42) with puzzle-tooth seams
    for seam_x in (17, 30):
        for sy in range(6, 26):
            zx = seam_x + (1 if (sy // 2) % 2 == 0 else 0)
            c.px(zx, sy, kur[0])
            c.px(zx + 1, sy, asp[3])

    # Raised coin-stud / diamond anti-static grip relief across each rubber section
    for gy in range(7, 25, 3):
        for gx in range(6, 42, 3):
            # Skip direct overlap on puzzle seams so interlocking joints stay crisp
            if gx in (16, 17, 18, 29, 30, 31):
                continue
            # Tiny 2x2 low-relief ESD rubber stud (top-left lit asp[3], bottom-right shaded kur[1])
            c.px(gx, gy, asp[3])
            c.px(gx + 1, gy, tar[2])
            c.px(gx, gy + 1, tar[2])
            c.px(gx + 1, gy + 1, kur[1])

    # Subtle worn operator chair-roll zone in center of mat (x=19..28, y=11..20) for organic realism
    for wy, wx in [(12, 21), (12, 24), (15, 21), (15, 24), (15, 27), (18, 24)]:
        c.px(wx, wy, asp[4])

    # Copper/brass ESD ground-snap terminal button in bottom-left corner (x=6..7, y=23..24)
    c.rect(6, 23, 7, 24, kur[0])
    c.px(6, 23, org[5])
    c.px(7, 23, org[3])
    c.px(6, 24, stl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-obs-scope", 3, 3, "Class A", make_obs_scope),
    ("sf-w03-obs-desk", 4, 2, "Class A", make_obs_desk),
    ("sf-w03-obs-globe", 2, 3, "Class A", make_obs_globe),
    ("sf-w03-obs-wall", 4, 3, "Class A", make_obs_wall),
    ("sf-w03-obs-rack", 2, 3, "Class A", make_obs_rack),
    ("sf-w03-obs-chair", 1, 2, "Class A", make_obs_chair),
    ("sf-w03-obs-table", 4, 2, "Class A", make_obs_table),
    ("sf-w03-obs-server", 2, 2, "Class A", make_obs_server),
    ("sf-w03-obs-clock", 3, 1, "Class A (hang)", make_obs_clock),
    ("sf-w03-obs-grid-dc", 3, 2, "Class C (decal)", make_obs_grid_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF03 Orbital Plaza & Industry - Batch sf03_b02 Control Room, Observatory & Comms (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
