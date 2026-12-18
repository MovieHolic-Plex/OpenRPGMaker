#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b05.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b05
Title: 인공지능 코어·양자 서버실·데이터 아카이브 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% visible top plane + front elevation, top-left daylight)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            lx, rx = x0 + inset, x1 - inset
            if lx <= rx:
                self.hline(lx, rx, y, fill)
                if outline is not None:
                    if y == y0 or y == y1:
                        self.hline(lx, rx, y, outline)
                    else:
                        self.px(lx, y, outline)
                        self.px(rx, y, outline)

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
        inner_ratio: float = 0.72,
    ) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        ir2 = inner_ratio * inner_ratio
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if ir2 <= d2 <= 1.0:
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
# 1. sf-w01-ai-core (3x3 = 48x48, Class A)
# Cylindrical dark-titanium mainframe pillar with pulsing cyan optical fiber rings.
# ---------------------------------------------------------------------------
def make_ai_core() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    asp = R["asphalt"]
    org = R["orange"]

    # Soft bottom-right ground contact shadow
    c.ellipse(25.5, 41.0, 20.0, 5.5, asp[0])
    c.ellipse(26.5, 42.0, 18.5, 4.5, asp[1])

    # Octagonal stepped armored deck plinth (y=34..45, x=4..43)
    c.chamfer_rect(4, 34, 43, 44, 5, kur[2], kur[0])
    c.chamfer_rect(6, 35, 41, 41, 4, ibu[3], kur[1])
    c.hline(10, 37, 35, stl[5])  # top-left sunlit plinth bevel
    c.hline(9, 38, 42, kur[3])   # front plinth step face
    c.hline(10, 37, 43, gls[4])  # recessed cyan deck bus ring
    c.hline(14, 33, 43, gls[6])

    # Four bolted stabilizer outrigger pads on plinth corners
    for px0, py0 in ((5, 37), (39, 37), (8, 41), (36, 41)):
        c.rect(px0, py0, px0 + 3, py0 + 2, stl[2])
        c.px(px0 + 1, py0, stl[5])
        c.px(px0 + 2, py0 + 1, gls[5])

    # Cylindrical dark-titanium mainframe tower body (x=11..36, y=8..38)
    for y in range(8, 39):
        # Bottom curvature of cylinder at base
        curve = int(round(2.5 * math.sqrt(max(0.0, 1.0 - ((23.5 - 23.5) / 13.0) ** 2))))
        _ = curve
        for x in range(11, 37):
            nx = (x - 11) / 25.0  # 0.0 left -> 1.0 right
            if x in (11, 36):
                col = kur[0]
            elif nx < 0.16:
                col = kur[3]
            elif nx < 0.36:
                col = stl[4]  # top-left sunlit titanium highlight band
            elif nx < 0.60:
                col = kur[4]
            elif nx < 0.82:
                col = kur[2]
            else:
                col = kur[1]
            c.px(x, y, col)

    # Rounded cylinder bottom collar (y=37..40)
    c.ellipse(23.5, 38.0, 12.8, 3.2, kur[1])
    c.ellipse(23.5, 37.5, 12.0, 2.6, stl[3])
    c.hline(15, 25, 39, stl[4])

    # Recessed glowing quantum optical chamber & 3 pulsing cyan fiber rings (y=14..35)
    c.rect(14, 15, 33, 35, gls[0])
    # Vertical glowing plasma spine conduits inside core
    for vx, vcol in ((17, gls[3]), (20, gls[5]), (23, tel[5]), (24, wht[6]), (27, gls[4]), (30, gls[2])):
        c.vline(vx, 15, 35, vcol)

    # Three curved pulsing cyan optical fiber rings wrapping cylinder (y=17, 24, 31)
    for ry in (17, 24, 31):
        # Outer glow band
        c.hline(11, 36, ry - 1, gls[2])
        c.hline(11, 36, ry + 2, gls[1])
        # Curved bright optical fiber ring
        for x in range(10, 38):
            dist = abs(x - 23.5) / 14.0
            dy = 1 if dist < 0.55 else 0
            if x in (10, 37):
                c.px(x, ry, gls[3])
            elif dist < 0.28:
                c.px(x, ry + dy, wht[6])
                c.px(x, ry + dy - 1, gls[6])
            elif dist < 0.65:
                c.px(x, ry + dy, gls[6])
                c.px(x, ry + dy - 1, tel[4])
            else:
                c.px(x, ry + dy, gls[4])

    # Vertical armored titanium ribs / buttress fins flanking cylinder (breaking silhouette!)
    # Left buttress fin (x=8..12, y=11..37)
    c.rect(8, 12, 11, 36, kur[0])
    c.rect(9, 13, 11, 35, stl[3])
    c.vline(9, 13, 34, stl[5])
    for ny in (16, 23, 30):
        c.rect(7, ny, 9, ny + 2, kur[2])
        c.px(8, ny + 1, gls[5])

    # Right buttress fin (x=36..39, y=11..37)
    c.rect(36, 12, 39, 36, kur[0])
    c.rect(36, 13, 38, 35, kur[2])
    c.vline(37, 13, 34, stl[3])
    for ny in (16, 23, 30):
        c.rect(38, ny, 40, ny + 2, kur[1])
        c.px(39, ny + 1, gls[4])

    # Center front narrow structural telemetry spine (x=22..25, y=14..36) with status nodes
    c.vline(22, 14, 36, kur[1])
    c.vline(25, 14, 36, kur[0])
    for sy in (20, 27, 34):
        c.rect(22, sy, 25, sy + 1, stl[4])
        c.px(23, sy, org[5] if sy == 27 else gls[6])

    # 3/4 Visible Top Plane of Cylinder (y=2..14 -> 13px = 30% of tower height!)
    c.ellipse(23.5, 8.5, 13.5, 5.8, kur[0])
    c.ellipse(23.5, 8.5, 12.6, 5.0, ibu[4])
    c.ellipse(22.8, 8.0, 11.4, 4.3, stl[5])  # top-left sunlit titanium crown
    c.ellipse(23.5, 8.5, 9.5, 3.6, kur[1])   # recessed inner bezel
    # Radial cooling vents on top ring
    for vx in (14, 17, 30, 33):
        c.px(vx, 8, kur[1])
        c.px(vx, 9, stl[3])
    # Central glowing quantum dome lens on top plane
    c.ellipse(23.5, 8.3, 7.2, 2.7, gls[3])
    c.ellipse(23.2, 8.1, 5.4, 2.0, gls[5])
    c.ellipse(22.8, 7.9, 3.4, 1.3, tel[5])
    c.px(21, 7, wht[6])
    c.px(22, 7, wht[6])
    c.px(22, 8, gls[6])
    # Front lip highlight of top crown
    c.hline(17, 29, 13, stl[6])
    c.hline(15, 32, 14, kur[1])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-ai-rack-lg (2x3 = 32x48, Class A)
# Tall dark server rack blinking with neat cyan, white, and amber blade-server LEDs.
# ---------------------------------------------------------------------------
def make_ai_rack_lg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.rect(6, 44, 29, 46, asp[0])
    c.hline(7, 28, 47, asp[1])
    c.vline(29, 16, 45, asp[1])

    # Overhead fiber-optic cable tray stub & rear power conduit (y=1..5, breaking top silhouette)
    c.rect(8, 1, 23, 4, kur[1])
    c.hline(9, 22, 2, org[4])   # amber fiber trunk
    c.hline(9, 22, 3, gls[5])   # cyan optical trunk
    c.vline(11, 2, 5, stl[4])
    c.vline(20, 2, 5, stl[3])

    # Main chamfered server cabinet chassis (x=3..28, y=4..44)
    c.chamfer_rect(3, 4, 28, 43, 2, kur[2], kur[0])

    # Leveling feet & recessed kick-skirt (y=42..45)
    c.rect(5, 43, 8, 45, kur[0])
    c.rect(6, 43, 7, 44, stl[3])
    c.rect(23, 43, 26, 45, kur[0])
    c.rect(24, 43, 25, 44, stl[2])
    c.rect(9, 42, 22, 43, kur[1])
    c.hline(11, 20, 43, gls[4])  # subtle under-rack cyan status glow

    # 3/4 Visible Top Roof Plane (y=4..14 -> 11px = 26% of cabinet height!)
    c.chamfer_rect(4, 5, 27, 13, 1, ibu[3], None)
    c.hline(5, 26, 5, stl[4])
    c.vline(4, 6, 13, stl[5])     # sunlit left top bevel
    c.hline(4, 27, 13, stl[5])    # crisp front roof lip highlight
    c.hline(4, 27, 14, kur[0])    # roof overhang shadow

    # Twin recessed circular exhaust fans on 3/4 top roof
    for fcx in (10.5, 20.5):
        c.ellipse(fcx, 9.0, 3.8, 2.3, kur[1])
        c.ellipse(fcx, 9.0, 2.8, 1.6, kur[3])
        c.px(int(fcx - 1), 8, stl[4])
        c.px(int(fcx + 1), 9, gls[4])

    # Front Elevation Frame & Beveled Vertical Posts (y=15..41)
    c.vline(4, 15, 41, stl[4])   # sunlit left titanium post
    c.vline(5, 15, 41, kur[3])
    c.vline(26, 15, 41, kur[2])
    c.vline(27, 15, 41, kur[1])  # shaded right titanium post

    # Interior dark blade-server bay cavity (x=6..25, y=15..41)
    c.rect(6, 15, 25, 41, kur[0])

    # Right vertical fiber-optic patch waterfall channel (x=23..25)
    c.rect(23, 15, 25, 41, gls[1])
    c.vline(24, 16, 40, gls[5])
    for fy in range(17, 41, 4):
        c.px(24, fy, gls[6])
        c.px(23, fy + 1, tel[4])

    # 6 Stacked High-Density Blade Server Units (x=6..22, y=16..40)
    led_patterns = [
        (gls[6], wht[6], gls[5], grn[4]),
        (gls[5], org[5], gls[6], wht[6]),
        (wht[6], gls[6], tel[5], gls[5]),
        (gls[6], gls[4], org[4], gls[6]),
        (tel[5], wht[6], gls[6], org[5]),
        (gls[5], gls[6], grn[4], wht[6]),
    ]
    for bi, cols in enumerate(led_patterns):
        by = 16 + bi * 4
        # 3px tall blade chassis + 1px dark bay divider
        c.rect(6, by, 22, by + 2, kur[2])
        c.hline(6, 22, by, kur[3])
        # Drive caddy vertical micro-slots
        for dx in range(7, 17, 2):
            c.vline(dx, by + 1, by + 2, kur[1])
        # Crisp blinking LEDs (cyan, white, amber, green)
        c.px(8, by + 1, cols[0])
        c.px(11, by + 1, cols[1])
        c.px(14, by + 1, cols[2])
        c.px(18, by + 1, cols[3])
        c.px(20, by + 1, gls[6] if bi % 2 == 0 else org[5])
        # Tiny silver latch handle on left of blade
        c.px(6, by + 1, stl[5])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-ai-term (2x2 = 32x32, Class A)
# Angled pedestal computer kiosk with crisp floating cyan code display and glowing keypad.
# ---------------------------------------------------------------------------
def make_ai_term() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    org = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right deck contact shadow
    c.chamfer_rect(7, 27, 28, 30, 2, asp[0], None)
    c.hline(9, 27, 31, asp[1])

    # Flared octagonal floor base plate (x=5..26, y=25..29)
    c.chamfer_rect(5, 25, 26, 29, 3, kur[2], kur[0])
    c.hline(8, 23, 25, stl[4])
    c.hline(9, 22, 28, gls[4])  # cyan base accent strip

    # Tapered central pedestal column (x=10..21, y=18..26)
    c.rect(10, 18, 21, 26, kur[0])
    c.rect(11, 19, 20, 25, kur[2])
    c.vline(11, 19, 25, stl[4])  # sunlit left bevel
    c.vline(19, 19, 25, kur[1])
    # Glowing vertical fiber conduit down center of pedestal
    c.vline(15, 19, 25, gls[5])
    c.vline(16, 19, 25, gls[3])
    c.px(15, 21, wht[6])

    # Angled 3/4 Keypad Control Deck (x=3..28, y=12..19 -> 8px visible angled top plane = 29%!)
    c.chamfer_rect(3, 12, 28, 19, 2, ibu[3], kur[0])
    c.chamfer_rect(4, 13, 27, 17, 2, stl[4], None)
    c.hline(6, 25, 18, stl[6])   # crisp front palm-rest highlight
    c.hline(5, 26, 19, kur[1])   # underside lip

    # Recessed glowing cyan keypad matrix on angled deck (x=6..20, y=14..17)
    c.rect(6, 14, 20, 17, gls[1])
    for kx in range(7, 20, 2):
        c.px(kx, 14, gls[6] if kx % 4 == 3 else tel[4])
        c.px(kx, 16, gls[5])
    # Right-side security keycard swipe slot & amber lock LED (x=22..25, y=14..16)
    c.rect(22, 14, 25, 16, kur[1])
    c.px(23, 15, org[5])
    c.px(24, 15, gls[6])

    # Holo-projector emitter bar at rear of deck (x=6..25, y=11..12)
    c.rect(6, 11, 25, 12, kur[1])
    c.hline(8, 23, 11, gls[6])

    # Floating Translucent Cyan Holographic Code Display (x=4..27, y=1..10)
    # Stepped sci-fi HUD screen silhouette (notched top corners)
    c.chamfer_rect(4, 1, 27, 10, 2, gls[2], gls[4])
    c.rect(5, 2, 26, 9, gls[1])
    # Top HUD header bar
    c.hline(6, 25, 2, gls[5])
    c.px(7, 2, wht[6])
    c.px(24, 2, org[5])
    # Crisp floating cyan & white code lines on left (x=6..17)
    c.hline(6, 15, 4, tel[5])
    c.hline(6, 12, 5, gls[5])
    c.hline(8, 16, 6, wht[6])
    c.hline(6, 14, 7, gls[6])
    c.hline(6, 10, 8, tel[4])
    # Mini wireframe security lock / hex glyph box on right (x=19..24, y=4..8)
    c.frame(19, 4, 24, 8, gls[6])
    c.rect(21, 5, 22, 7, wht[6])
    # Projection rays linking emitter to screen
    for rx in (8, 15, 23):
        c.px(rx, 10, gls[5])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-ai-cable (3x1 = 48x16, Class C, decal=True)
# Walkable heavy braided cyan-and-slate power conduit bundle clipped across deck plating.
# ---------------------------------------------------------------------------
def make_ai_cable() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    nav = R["navy"]
    org = R["orange"]
    asp = R["asphalt"]

    # Flat walkable Class-C cable run across x=0..47 with gentle S-wave organic routing
    for x in range(48):
        # Gentle 1px wave so conduit bundle feels braided and organic, never a stiff bar
        wy = int(round(0.7 * math.sin(x * math.pi / 12.0)))

        # Subtle 1px deck contact shadow beneath cables
        c.px(x, 12 + wy, asp[0])

        # Upper dark-navy shielded data cable (y=3..4 + wy)
        c.px(x, 3 + wy, nav[1])
        c.px(x, 4 + wy, nav[4] if (x % 3 != 0) else stl[4])

        # Center thick braided slate-titanium power conduit (y=5..7 + wy)
        braid = (x + wy) % 4
        c.px(x, 5 + wy, stl[5] if braid in (0, 1) else ibu[4])
        c.px(x, 6 + wy, kur[3] if braid in (1, 2) else stl[3])
        c.px(x, 7 + wy, kur[1])

        # Glowing cyan optical fiber trunk cable (y=8..9 + wy)
        pulse = (x % 6 == 2)
        c.px(x, 8 + wy, wht[6] if pulse else gls[6])
        c.px(x, 9 + wy, tel[4] if (x % 2 == 0) else gls[4])

        # Lower auxiliary dark slate cable (y=10..11 + wy)
        c.px(x, 10 + wy, kur[4] if (x % 3 == 1) else kur[2])
        c.px(x, 11 + wy, kur[0])

    # Three flush bolted deck cable-clamp bridges (at x=6..11, 21..26, 36..41)
    for cx0 in (6, 21, 36):
        wy = int(round(0.7 * math.sin((cx0 + 2) * math.pi / 12.0)))
        top_y = 1 + wy
        bot_y = 13 + wy
        # Chamfered low-profile walkable titanium clamp bracket
        c.chamfer_rect(cx0, top_y, cx0 + 5, bot_y, 1, ibu[3], kur[0])
        c.vline(cx0 + 1, top_y + 1, bot_y - 1, stl[5])  # sunlit left bevel
        c.vline(cx0 + 4, top_y + 1, bot_y - 1, kur[2])  # right bevel
        # Flush hex bolts at top & bottom anchor flanges
        c.px(cx0 + 2, top_y + 1, stl[6])
        c.px(cx0 + 2, bot_y - 1, stl[4])
        # Tiny amber caution tick & cyan fiber window in clamp center
        c.px(cx0 + 3, top_y + 3, org[5])
        c.px(cx0 + 2, top_y + 7, gls[6])
        c.px(cx0 + 3, top_y + 7, tel[5])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-ai-cool (2x3 = 32x48, Class A)
# Industrial brushed-metal liquid-cooling manifold with frosted blue coolant sight-glasses.
# ---------------------------------------------------------------------------
def make_ai_cool() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    wht = R["white"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.rect(6, 44, 30, 46, asp[0])
    c.hline(8, 29, 47, asp[1])

    # Protruding side coolant manifold pipe elbows (left x=1..4, right x=27..30 -> mechanical silhouette!)
    for py in (18, 31):
        # Left insulated return pipe elbow
        c.rect(1, py, 4, py + 4, kur[0])
        c.rect(2, py + 1, 4, py + 3, stl[4])
        c.hline(2, 4, py + 1, stl[6])
        c.vline(3, py, py + 4, org[4])  # copper compression collar
        # Right supply pipe elbow
        c.rect(27, py + 2, 30, py + 6, kur[0])
        c.rect(27, py + 3, 29, py + 5, stl[2])
        c.vline(28, py + 2, py + 6, org[3])

    # Main brushed-metal cooling tower housing (x=4..27, y=4..44)
    c.chamfer_rect(4, 4, 27, 44, 2, ibu[3], kur[0])

    # Top-mounted twin pressure caps & curved header loop (y=1..5)
    for pcx in (9, 16):
        c.rect(pcx, 2, pcx + 3, 5, kur[0])
        c.rect(pcx + 1, 2, pcx + 2, 4, stl[5])
        c.px(pcx + 1, 2, wht[5])
    # Overhead copper-and-steel bypass U-pipe on top-right (x=20..25, y=1..6)
    c.rect(20, 1, 25, 5, kur[0])
    c.rect(21, 2, 24, 5, org[4])
    c.hline(21, 24, 2, org[5])
    c.rect(22, 4, 23, 5, ibu[3])

    # 3/4 Visible Brushed-Metal Top Manifold Deck (y=5..14 -> 10px = 24.5%, + header = 30%!)
    c.chamfer_rect(5, 5, 26, 13, 1, ibu[5], None)
    c.hline(6, 25, 5, stl[6])
    c.vline(5, 6, 13, stl[6])     # sunlit left bevel
    c.hline(5, 26, 13, ibu[7])    # front lip highlight
    c.hline(5, 26, 14, kur[1])    # under-bevel shadow
    # Frosted coolant inspection port on top deck
    c.rect(8, 8, 17, 11, kur[1])
    c.rect(9, 9, 16, 10, gls[5])
    c.px(10, 9, wht[6])

    # Front Elevation Brushed Metal Body (y=15..39)
    c.rect(5, 15, 26, 39, ibu[3])
    c.vline(5, 15, 39, stl[5])    # bright left edge
    c.vline(26, 15, 39, kur[2])   # shaded right edge

    # Twin Vertical Frosted-Blue Coolant Sight-Glass Cylinders (x=7..11 and x=13..17, y=16..36)
    for gx0 in (7, 13):
        c.rect(gx0, 16, gx0 + 4, 36, kur[0])
        # Top & bottom brass/copper compression glands
        c.hline(gx0 + 1, gx0 + 3, 17, org[4])
        c.hline(gx0 + 1, gx0 + 3, 35, org[3])
        # Frosted glowing blue-cyan liquid column (y=18..34)
        for gy in range(18, 35):
            c.px(gx0 + 1, gy, gls[6] if gy < 23 else gls[5])  # frosted left specular highlight
            c.px(gx0 + 2, gy, tel[5] if gy % 4 == 0 else gls[4])
            c.px(gx0 + 3, gy, blu[3])
        # Meniscus & rising micro-bubbles + frost rim
        c.hline(gx0 + 1, gx0 + 3, 19, wht[6])
        c.px(gx0 + 2, 24, wht[6])
        c.px(gx0 + 1, 29, wht[5])
        c.px(gx0 + 2, 32, gls[6])
        # Graduation level ticks along right bezel
        for ty in range(20, 35, 3):
            c.px(gx0 + 4, ty, stl[5])

    # Right-side Radiator Louver Grille, Dial Gauge & Copper Shutoff Valve (x=19..25, y=16..37)
    # Round pressure gauge (x=20..24, y=16..20)
    c.rect(20, 16, 24, 20, kur[1])
    c.rect(21, 17, 23, 19, wht[5])
    c.px(22, 18, org[4])  # gauge needle
    # Copper handwheel valve (x=20..24, y=22..26)
    c.ellipse(22.0, 24.0, 2.3, 2.3, org[2])
    c.ellipse(22.0, 24.0, 1.6, 1.6, org[4])
    c.px(21, 23, org[5])
    c.px(22, 24, stl[5])
    # Heat-exchanger vents (y=28..35)
    for vy in range(28, 36, 2):
        c.hline(19, 25, vy, kur[0])
        c.hline(19, 25, vy + 1, ibu[4])
    # Status LEDs
    c.px(20, 37, grn[5])
    c.px(22, 37, gls[6])

    # Heavy bolted drip-pan plinth base (y=40..44)
    c.rect(5, 40, 26, 43, kur[2])
    c.hline(5, 26, 40, stl[4])
    for bx in (7, 13, 18, 24):
        c.px(bx, 42, stl[5])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-ai-holo-ar (3x2 = 48x32, Class A)
# Sleek white sci-fi library terminal displaying floating translucent data cubes.
# ---------------------------------------------------------------------------
def make_ai_holo_ar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cwh = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.chamfer_rect(7, 27, 44, 30, 3, asp[0], None)
    c.hline(9, 43, 31, asp[1])

    # Tapered pedestal base of porcelain-white archive console (x=7..40, y=21..29)
    c.chamfer_rect(7, 21, 40, 29, 3, cwh[1], cwh[0])
    c.rect(9, 22, 38, 27, cwh[3])
    c.hline(10, 37, 27, gls[5])  # glowing cyan library trim band at base
    c.hline(14, 33, 27, gls[6])
    # Center recessed dark-titanium archive cartridge bay (x=17..30, y=22..26)
    c.rect(17, 22, 30, 26, kur[1])
    for cx in range(19, 29, 2):
        c.vline(cx, 23, 25, gls[5] if cx % 4 == 3 else stl[4])

    # Sleek Curved White 3/4 Console Top Table (x=3..44, y=12..22 -> 11px visible top = 38%!)
    c.chamfer_rect(3, 12, 44, 21, 4, cwh[4], cwh[0])
    c.chamfer_rect(5, 13, 42, 19, 3, wht[5], None)
    c.hline(8, 39, 13, wht[6])   # top-left porcelain highlight
    c.hline(6, 41, 20, wht[6])   # crisp front bevel highlight
    c.hline(7, 40, 21, cwh[2])   # front thickness fascia

    # Left & right angled touch-index panels on white console top
    for px0, px1 in ((7, 13), (34, 40)):
        c.rect(px0, 15, px1, 18, gls[2])
        c.hline(px0 + 1, px1 - 1, 16, gls[6])
        c.hline(px0 + 1, px1 - 2, 17, tel[4])

    # Central elliptical recessed holo-emitter ring on console deck (cx=23.5, cy=16.5)
    c.ellipse(23.5, 16.5, 8.5, 2.8, kur[1])
    c.ellipse(23.5, 16.5, 7.0, 2.1, gls[3])
    c.ellipse(23.5, 16.5, 4.8, 1.3, gls[6])
    c.hline(21, 26, 16, wht[6])

    # Vertical faint projection light columns rising from emitter
    for lx in (13, 21, 23, 26, 34):
        for ly in range(10, 16, 2):
            c.px(lx, ly, gls[5] if lx in (21, 23, 26) else gls[4])

    # Helper to draw a crisp 3D isometric translucent glowing data cube
    def draw_holo_cube(cx: int, top_y: int, half_w: int, body_h: int) -> None:
        # Top diamond facet (brightest cyan-white)
        for dy in range(half_w + 1):
            span = half_w - abs(dy - half_w // 2) * 2
            _ = span
        mid_y = top_y + half_w // 2 + 1
        # Top diamond
        for y in range(top_y, mid_y + 1):
            t = y - top_y
            rx = min(half_w, t * 2 + 1)
            c.hline(cx - rx, cx + rx, y, gls[6])
        for y in range(mid_y + 1, mid_y + (mid_y - top_y) + 1):
            t = (mid_y + (mid_y - top_y)) - y
            rx = min(half_w, t * 2 + 1)
            c.hline(cx - rx, cx + rx, y, tel[5])
        diamond_bot = mid_y + (mid_y - top_y)
        # Left sunlit face & right sapphire-shaded face
        for y in range(mid_y + 1, mid_y + body_h + 1):
            # Taper bottom edge to form isometric hex silhouette
            bot_trim = max(0, y - (mid_y + body_h - (mid_y - top_y))) * 2
            lx = cx - half_w + bot_trim
            rx = cx + half_w - bot_trim
            if lx <= cx:
                c.hline(lx, cx, y, gls[5] if y > diamond_bot else tel[5])
            if cx + 1 <= rx:
                c.hline(cx + 1, rx, y, blu[4] if y > diamond_bot else gls[4])
        # Crisp glowing wireframe edges
        c.px(cx, top_y, wht[6])
        c.hline(cx - 1, cx + 1, top_y + 1, wht[6])
        c.vline(cx, diamond_bot, mid_y + body_h, wht[6])
        c.vline(cx - half_w, mid_y, mid_y + body_h - (mid_y - top_y), gls[6])
        c.vline(cx + half_w, mid_y, mid_y + body_h - (mid_y - top_y), gls[5])

    # Three Floating Translucent Data Cubes (center primary archive cube + 2 orbiting cubes)
    draw_holo_cube(23, 1, 5, 7)   # Large center quantum cube (x=18..28, y=1..11)
    draw_holo_cube(12, 5, 3, 4)   # Left orbiting archive cube (x=9..15, y=5..11)
    draw_holo_cube(35, 4, 3, 4)   # Right orbiting archive cube (x=32..38, y=4..10)

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-ai-vault (2x2 = 32x32, Class A)
# Heavy armored titanium cube safe with biometric palm scanner and glowing cyan lock.
# ---------------------------------------------------------------------------
def make_ai_vault() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.chamfer_rect(6, 27, 30, 30, 2, asp[0], None)
    c.hline(8, 29, 31, asp[1])

    # Four reinforced shock-mount corner feet (protruding silhouette at y=26..30)
    for fx0 in (3, 24):
        c.rect(fx0, 26, fx0 + 4, 29, kur[0])
        c.rect(fx0 + 1, 27, fx0 + 3, 28, stl[3])
        c.px(fx0 + 1, 27, stl[5])

    # Heavy octagonal-chamfered titanium vault body (x=3..28, y=3..28)
    c.chamfer_rect(3, 3, 28, 28, 3, kur[2], kur[0])

    # Protruding heavy hinge lugs on left flank (x=2..3, y=14..16 and y=22..24)
    for hy in (14, 22):
        c.rect(2, hy, 4, hy + 2, kur[0])
        c.px(3, hy + 1, stl[5])

    # 3/4 Visible Armored Top Slab (y=4..12 -> 9px = 34% of vault height!)
    c.chamfer_rect(4, 4, 27, 11, 2, ibu[5], None)
    c.hline(6, 25, 4, stl[6])
    c.vline(4, 6, 11, stl[6])    # sunlit left bevel
    # Recessed titanium reinforcement rib plate on top plane
    c.frame(7, 6, 24, 9, ibu[3])
    c.hline(8, 23, 7, stl[5])
    # Four corner security anchor bolts on top
    for bx, by in ((6, 5), (25, 5), (6, 10), (25, 10)):
        c.px(bx, by, kur[1])
    c.hline(5, 26, 11, ibu[7])   # crisp front top bevel highlight
    c.hline(4, 27, 12, kur[0])   # armored door seam shadow

    # Front Armored Vault Door Face (x=4..27, y=13..27)
    c.chamfer_rect(4, 13, 27, 27, 1, ibu[3], None)
    c.vline(4, 13, 26, stl[5])   # sunlit left cheek
    c.vline(27, 13, 26, kur[1])  # shaded right cheek
    # Inset blast-door frame (x=6..25, y=14..26)
    c.frame(6, 14, 25, 26, kur[1])
    c.rect(7, 15, 24, 25, kur[3])

    # Left: Glowing Cyan Quantum Rotary Ring Lock & Locking Bolts (cx=11.5, cy=20.0)
    c.hline(7, 16, 20, stl[5])   # horizontal titanium deadbolt bar
    c.vline(11, 15, 25, stl[4])  # vertical deadbolt bar
    c.ellipse(11.5, 20.0, 3.6, 3.6, kur[0])
    c.ellipse(11.5, 20.0, 2.7, 2.7, gls[5])
    c.ellipse(11.5, 20.0, 1.5, 1.5, kur[1])
    c.px(11, 19, wht[6])
    c.px(12, 20, gls[6])

    # Right: Illuminated Biometric Palm-Scanner Pad (x=17..23, y=15..22)
    c.rect(17, 15, 23, 22, kur[0])
    c.rect(18, 16, 22, 21, gls[1])
    # Tiny crisp glowing cyan palm/biometric scan silhouette inside pad
    c.vline(19, 17, 20, gls[6])
    c.vline(20, 16, 20, wht[6])
    c.vline(21, 17, 20, tel[5])
    c.px(18, 19, gls[5])
    # Dual LED status bar below palm scanner (y=24)
    c.px(18, 24, grn[5])
    c.px(20, 24, gls[6])
    c.px(22, 24, org[5])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-ai-workst (3x2 = 48x32, Class A)
# Modern dark-steel operator desk lined with three glowing curved diagnostic displays.
# ---------------------------------------------------------------------------
def make_ai_workst() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadows under left/right sled legs & under-desk modesty panel
    c.rect(4, 28, 12, 30, asp[0])
    c.rect(37, 28, 45, 30, asp[0])
    c.hline(12, 37, 27, asp[1])

    # Cantilevered Left & Right Dark-Steel Sled Legs (x=3..9 and x=38..44, y=18..29)
    # Open knee-well arch in center (x=10..37, y=24..30) -> authentic desk silhouette!
    for lx0, lx1 in ((3, 9), (38, 44)):
        c.rect(lx0, 18, lx1, 29, kur[0])
        c.rect(lx0 + 1, 19, lx1 - 1, 28, kur[3])
        c.vline(lx0 + 1, 19, 28, stl[4])
        c.hline(lx0 + 1, lx1 - 1, 28, stl[3])  # brushed steel foot runner
        c.px(lx0 + 3, 25, gls[5])              # leg accent LED

    # Recessed under-desk CPU tower & cable modesty bay (x=11..36, y=20..24)
    c.rect(11, 20, 36, 23, kur[1])
    c.hline(13, 34, 23, gls[3])  # subtle cyan under-desk ambient strip
    # Compact under-slung workstation node on left (x=11..16, y=21..26)
    c.rect(11, 21, 16, 26, kur[0])
    c.rect(12, 22, 15, 25, kur[2])
    c.px(13, 23, gls[6])
    c.px(13, 24, grn[4])

    # Curved Ergonomic 3/4 Dark-Steel Desktop Plane (x=2..45, y=12..20 -> 9px top = 32%!)
    c.chamfer_rect(2, 12, 45, 20, 3, kur[3], kur[0])
    c.chamfer_rect(3, 13, 44, 18, 2, ibu[3], None)
    # Curved front cockpit cutout nuance & sunlit front edge
    c.hline(5, 42, 19, stl[5])
    c.hline(14, 33, 18, stl[4])

    # Desktop accessories: backlit mechanical keyboard (x=17..29, y=15..17), mouse pad (x=32..36), coffee mug (x=8..10)
    c.rect(17, 15, 29, 17, kur[0])
    c.hline(18, 28, 15, gls[5])
    c.hline(18, 27, 16, wht[5])
    # Glowing cyan mouse pad + mouse
    c.rect(32, 15, 36, 17, gls[3])
    c.rect(33, 15, 35, 16, kur[1])
    c.px(34, 15, gls[6])
    # Steel thermal mug on left
    c.rect(8, 14, 10, 17, stl[5])
    c.px(8, 14, wht[6])
    c.px(10, 16, kur[2])

    # Triple Monitor Articulated Mount Bar (y=11..13)
    c.rect(10, 11, 37, 13, kur[1])
    for sx in (11, 23, 36):
        c.rect(sx - 1, 10, sx + 1, 13, stl[3])

    # Panoramic Triple Curved Diagnostic Displays (y=1..11)
    # 1) Left angled wing monitor (x=3..15, y=3..11)
    c.chamfer_rect(3, 3, 15, 11, 1, kur[0], kur[0])
    c.hline(4, 14, 3, stl[4])  # top bezel thickness
    c.rect(4, 4, 14, 10, gls[1])
    # Telemetry vertical bar chart (emerald + cyan)
    for bx, bh, bcol in ((5, 3, tel[4]), (7, 5, gls[6]), (9, 4, grn[5]), (11, 6, gls[5]), (13, 3, tel[5])):
        c.vline(bx, 10 - bh, 9, bcol)

    # 2) Center primary curved widescreen display (x=16..31, y=1..10)
    c.rect(16, 1, 31, 10, kur[0])
    c.hline(17, 30, 1, stl[5])  # 3/4 top bezel highlight
    c.rect(17, 2, 30, 9, gls[0])
    c.hline(18, 29, 2, gls[4])
    # Glowing quantum network node graph & waveform
    c.hline(18, 29, 6, gls[3])
    for wx, wy in ((19, 6), (20, 4), (21, 5), (22, 3), (23, 7), (24, 5), (25, 4), (26, 6), (27, 5), (28, 4)):
        c.px(wx, wy, gls[6] if wx not in (22, 25) else wht[6])
    c.px(19, 8, tel[5])
    c.hline(21, 28, 8, gls[5])

    # 3) Right angled wing monitor (x=32..44, y=3..11)
    c.chamfer_rect(32, 3, 44, 11, 1, kur[0], kur[0])
    c.hline(33, 43, 3, stl[4])
    c.rect(33, 4, 43, 10, gls[1])
    # Scrolling code lines + amber thermal load indicator
    c.hline(34, 40, 5, gls[6])
    c.hline(34, 38, 6, tel[4])
    c.hline(34, 41, 7, wht[5])
    c.rect(40, 8, 42, 9, org[5])
    c.hline(34, 38, 9, gls[5])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-ai-drone (2x2 = 32x32, Class A)
# Sleek pedestal dock charging a hovering white-and-cyan optical security drone.
# ---------------------------------------------------------------------------
def make_ai_drone() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cwh = R["coolwhite"]
    wht = R["white"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(16.5, 27.5, 11.5, 3.3, asp[0])
    c.ellipse(17.5, 28.2, 10.0, 2.6, asp[1])

    # Lower Induction Charging Dock Pedestal (x=5..26, y=19..29)
    # Octagonal dark-titanium & white base elevation
    c.chamfer_rect(5, 20, 26, 29, 3, kur[2], kur[0])
    c.rect(7, 24, 24, 28, ibu[3])
    c.vline(7, 24, 27, stl[5])
    # Front dock charge-level LED bar (y=26..27)
    c.rect(11, 26, 20, 27, kur[0])
    c.hline(12, 17, 26, gls[6])
    c.px(19, 26, grn[5])

    # 3/4 Visible Concave Induction Charging Pad Dish (y=19..24 -> 6px top dish on 10px dock!)
    c.ellipse(15.5, 21.5, 10.2, 3.0, cwh[4])
    c.ellipse(15.5, 21.5, 8.6, 2.3, kur[1])
    c.ellipse(15.5, 21.5, 6.8, 1.7, gls[4])
    c.ellipse(15.5, 21.5, 4.4, 1.0, gls[6])
    c.hline(14, 17, 21, wht[6])

    # Wireless cyan induction energy motes across 2px air gap (y=17..19)
    c.px(13, 18, gls[5])
    c.px(15, 17, wht[6])
    c.px(16, 18, tel[5])
    c.px(18, 17, gls[6])

    # Hovering Spherical White-and-Cyan Optical Security Drone (cx=15.5, cy=9.5, rx=7.5, ry=7.2)
    # Side stabilizer thruster pods / winglets (x=5..8 and x=23..26, y=8..12)
    for wx0, side in ((5, -1), (23, 1)):
        c.rect(wx0, 8, wx0 + 3, 12, kur[0])
        c.rect(wx0 + 1, 9, wx0 + 2, 11, stl[5] if side < 0 else ibu[3])
        c.px(wx0 + (1 if side < 0 else 2), 12, gls[6])  # downward hover thruster glow

    # Top tiny telemetry antenna fin (x=15..16, y=1..2)
    c.vline(15, 1, 2, stl[5])
    c.px(15, 1, gls[6])

    # Spherical porcelain-white drone chassis with 3/4 top-left daylight shading
    cx, cy, rx, ry = 15.5, 9.5, 7.6, 7.2
    for y in range(2, 18):
        for x in range(8, 24):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80:
                    col = cwh[0]  # soft cool-grey material outline
                else:
                    # Top-left light vector
                    lit = -0.55 * dx - 0.70 * dy
                    if lit > 0.45:
                        col = wht[6]
                    elif lit > 0.15:
                        col = wht[5]
                    elif lit > -0.18:
                        col = cwh[4]
                    elif lit > -0.45:
                        col = cwh[2]
                    else:
                        col = cwh[1]
                c.px(x, y, col)

    # Equatorial dark-titanium seam band & cyan trim wrapping drone sphere (y=9..10)
    c.hline(9, 22, 9, kur[2])
    c.hline(9, 22, 10, kur[1])
    c.px(10, 9, gls[5])
    c.px(21, 9, gls[4])

    # Central Glowing Cyan Optical Sensor Eye (cx=15.5, cy=10.0)
    c.ellipse(15.5, 10.0, 3.6, 3.3, kur[0])
    c.ellipse(15.5, 10.0, 2.7, 2.4, gls[2])
    c.ellipse_ring(15.5, 10.0, 2.6, 2.3, gls[6], inner_ratio=0.58)
    c.px(15, 10, tel[5])
    c.px(14, 9, wht[6])   # crisp top-left lens glint
    c.px(19, 6, org[5])   # tiny status micro-beacon on brow

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-ai-laser (3x2 = 48x32, Class A)
# Twin armored security doorway pylons emitting crisp thin horizontal cyan scan beams.
# ---------------------------------------------------------------------------
def make_ai_laser() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Low walkable threshold strip linking the twin doorway pylons (x=11..36, y=26..29)
    c.rect(12, 28, 36, 30, asp[0])
    c.rect(11, 25, 36, 28, kur[1])
    c.hline(12, 35, 26, ibu[4])  # flat 3/4 top plate of recessed floor sensor strip
    for tx in range(14, 35, 4):
        c.px(tx, 26, gls[5])
        c.px(tx + 1, 27, kur[3])

    # Helper to render each armored security pylon (left x=2..12, right x=35..45)
    def draw_pylon(x0: int, x1: int, is_left: bool) -> None:
        # Bottom-right contact shadow
        c.rect(x0 + 2, 28, x1 + 2, 30, asp[0])
        c.hline(x0 + 3, x1 + 1, 31, asp[1])

        # Flared octagonal floor anchor boot (y=24..29)
        c.chamfer_rect(x0 - 1, 24, x1 + 1, 29, 2, kur[2], kur[0])
        c.hline(x0 + 1, x1 - 1, 25, stl[4])
        c.px(x0 + 1, 27, stl[5])
        c.px(x1 - 1, 27, stl[3])

        # Main armored pylon shaft (x=x0..x1, y=3..25)
        c.chamfer_rect(x0, 3, x1, 25, 2, ibu[3], kur[0])

        # 3/4 Visible Beveled Top Cap & Warning Beacon (y=3..10 -> 8px = 30% of pylon height!)
        c.chamfer_rect(x0 + 1, 4, x1 - 1, 9, 1, ibu[5], None)
        c.hline(x0 + 2, x1 - 2, 4, stl[6])
        c.vline(x0 + 1, 5, 9, stl[6])
        c.hline(x0 + 1, x1 - 1, 9, ibu[7])   # crisp front cap edge
        c.hline(x0 + 1, x1 - 1, 10, kur[0])  # under-cap shadow

        # Recessed ruby/amber security beacon dome on top cap
        bcx = (x0 + x1) // 2
        c.rect(bcx - 2, 2, bcx + 2, 6, kur[0])
        c.rect(bcx - 1, 3, bcx + 1, 5, red[3])
        c.px(bcx - 1, 3, red[5])
        c.px(bcx, 4, org[5])

        # Front Elevation Armor Detailing (y=11..24)
        c.vline(x0 + 1, 11, 24, stl[5])
        c.vline(x1 - 1, 11, 24, kur[1])
        # Recessed dark vertical status channel on front face
        c.rect(bcx - 1, 12, bcx + 1, 23, kur[1])
        c.vline(bcx, 13, 22, gls[4])
        for ly in (12, 17, 22):
            c.px(bcx, ly, gls[6])
        # Subtle amber caution tick near base
        c.hline(bcx - 2, bcx + 2, 24, org[4])

        # Three inward-facing protruding laser emitter lens housings (y=12, 17, 22)
        ex = x1 + 1 if is_left else x0 - 1
        for ly in (12, 17, 22):
            c.rect(ex - (1 if is_left else 0), ly - 1, ex + (0 if is_left else 1), ly + 1, kur[0])
            c.px(ex, ly, wht[6])

    draw_pylon(2, 11, is_left=True)
    draw_pylon(36, 45, is_left=False)

    # Three Crisp Thin Horizontal Cyan Scan Beams spanning doorway (x=13..34, y=12, 17, 22)
    for ly in (12, 17, 22):
        # Emitter aperture flare pixels right beside lens
        c.px(13, ly - 1, gls[4])
        c.px(13, ly + 1, gls[4])
        c.px(34, ly - 1, gls[4])
        c.px(34, ly + 1, gls[4])
        # Crisp 1px razor-sharp cyan laser beam with bright interference nodes
        for bx in range(13, 35):
            if bx in (13, 14, 33, 34):
                col = wht[6]
            elif (bx + ly) % 5 == 0:
                col = tel[5]
            else:
                col = gls[6]
            c.px(bx, ly, col)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-ai-core", 3, 3, "Class A", make_ai_core),
    ("sf-w01-ai-rack-lg", 2, 3, "Class A", make_ai_rack_lg),
    ("sf-w01-ai-term", 2, 2, "Class A", make_ai_term),
    ("sf-w01-ai-cable", 3, 1, "Class C (decal)", make_ai_cable),
    ("sf-w01-ai-cool", 2, 3, "Class A", make_ai_cool),
    ("sf-w01-ai-holo-ar", 3, 2, "Class A", make_ai_holo_ar),
    ("sf-w01-ai-vault", 2, 2, "Class A", make_ai_vault),
    ("sf-w01-ai-workst", 3, 2, "Class A", make_ai_workst),
    ("sf-w01-ai-drone", 2, 2, "Class A", make_ai_drone),
    ("sf-w01-ai-laser", 3, 2, "Class A", make_ai_laser),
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
        "SF01 Bridge, Medbay & Lab - Batch sf01_b05 AI Core, Quantum Server & Data Archive (4x QA + 1x | hunter-gate.json)",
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

        short_id = item_id.replace("sf-w01-", "")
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
