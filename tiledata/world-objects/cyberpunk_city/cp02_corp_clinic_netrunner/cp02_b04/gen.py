#!/usr/bin/env python3
"""Strict 1-Pass generator for cyberpunk_city / cp02_corp_clinic_netrunner / cp02_b04.

10 corporate lab, drone assembly, and quantum AI datacenter 3/4 top-down pixel-art objects
locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> RGBA:
    return R[ramp][idx]


class Canvas:
    """Strict binary-alpha, palette-locked integer pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px_grid: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_grid[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_grid[y][x]
        return CLEAR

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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA | None = None, cut: int = 1) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            self.hline(x0 + inset, x1 - inset, y, fill)
        if border is not None:
            for y in range(y0, y1 + 1):
                dy = min(y - y0, y1 - y)
                inset = max(0, cut - dy)
                if y == y0 or y == y1:
                    self.hline(x0 + inset, x1 - inset, y, border)
                else:
                    self.px(x0 + inset, y, border)
                    self.px(x1 - inset, y, border)
                    if dy < cut:
                        self.px(x0 + inset, y, border)
                        self.px(x1 - inset, y, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        r = thick // 2
        while True:
            if thick <= 1:
                self.px(x, y, col)
            else:
                for oy in range(-r, thick - r):
                    for ox in range(-r, thick - r):
                        self.px(x + ox, y + oy, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        inner_ratio: float = 0.72,
        front_only: bool = False,
        back_only: bool = False,
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        r_in_sq = inner_ratio * inner_ratio
        for y in range(iy0, iy1 + 1):
            if front_only and y < cy:
                continue
            if back_only and y > cy:
                continue
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d2 = nx * nx + ny * ny
                if r_in_sq <= d2 <= 1.05:
                    self.px(x, y, col)

    def auto_outline(self, outline_col: RGBA) -> None:
        """Add 4-connected 1px silhouette outline around existing opaque pixels inside bounds."""
        to_set: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px_grid[y][x][3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px_grid[ny][nx][3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.px_grid[y][x] = outline_col

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: list[RGBA] = [col for row in self.px_grid for col in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w02-lab-core.png — 48x64 (3x4, Class A)
#    양자 AI 연산 코어 크리스털 컬럼: Towering glass-encased quantum processor
#    column pulsing with gold-cyan cooling rings.
# ---------------------------------------------------------------------------
def draw_lab_core() -> Image.Image:
    cv = Canvas(48, 64)
    out = C("kuro", 0)

    # --- Heavy octagonal 3/4 containment base pedestal (y=46..62) ---
    # Base floor shadow skirt (y=58..62)
    cv.chamfer_rect(4, 53, 43, 62, C("kuro", 1), border=out, cut=3)
    # 3/4 top deck of octagonal pedestal (y=46..54)
    cv.chamfer_rect(5, 46, 42, 54, C("kuro", 3), border=out, cut=4)
    cv.chamfer_rect(7, 47, 40, 53, C("steel", 3), border=None, cut=3)
    # Top-left directional highlight on pedestal deck
    cv.hline(10, 36, 47, C("steel", 5))
    cv.hline(8, 22, 48, C("steel", 4))
    # Ridge bevel between top deck & front skirt
    cv.hline(8, 39, 54, C("steel", 5))
    cv.hline(26, 39, 54, C("steel", 3))
    # Pedestal front elevation panels (y=55..61)
    cv.rect(8, 55, 15, 60, C("kuro", 2))
    cv.rect(32, 55, 39, 60, C("kuro", 2))
    # Gold bus-bar hazard trim & cyan conduit ports on base sides
    cv.hline(9, 14, 56, C("yellow", 3))
    cv.hline(9, 12, 56, C("yellow", 4))
    cv.rect(10, 58, 13, 59, C("glass", 5))
    cv.hline(33, 38, 56, C("yellow", 2))
    cv.rect(34, 58, 37, 59, C("glass", 4))
    # Corner anchor bolts
    for bx in (6, 41):
        cv.rect(bx, 51, bx, 52, C("steel", 5))
        cv.px(bx, 58, C("steel", 4))

    # --- Central glass cylinder chamber (x=11..36, y=13..50) ---
    for y in range(13, 51):
        for x in range(11, 37):
            # Cylindrical dark cyan-navy glass shading
            dx = x - 11
            if dx <= 2:
                col = C("glass", 2)
            elif dx <= 5:
                col = C("glass", 3)
            elif dx <= 18:
                col = C("glass", 0) if (x + y) % 7 != 0 else C("glass", 1)
            elif dx <= 22:
                col = C("glass", 1)
            else:
                col = C("glass", 2)
            cv.px(x, y, col)

    # Back-arcs of the 3 superconducting cooling rings (drawn behind crystal core)
    ring_ys = (20, 30, 40)
    for ry_c in ring_ys:
        cv.ellipse_ring(23.5, ry_c, 11.5, 3.2, C("yellow", 2), inner_ratio=0.65, back_only=True)
        cv.ellipse_ring(23.5, ry_c + 1, 9.5, 2.3, C("glass", 4), inner_ratio=0.60, back_only=True)

    # --- Luminous faceted Quantum Crystal Column Core (x=19..28, y=13..49) ---
    for y in range(13, 50):
        pulse = 1 if (y % 10 in (2, 3, 4)) else 0
        cv.px(19, y, C("teal", 2 + pulse))
        cv.px(20, y, C("glass", 4 + pulse))
        cv.px(21, y, C("glass", 5))
        cv.px(22, y, C("glass", 6))
        cv.px(23, y, C("white", 6))
        cv.px(24, y, C("glass", 6))
        cv.px(25, y, C("teal", 4 + pulse))
        cv.px(26, y, C("glass", 4))
        cv.px(27, y, C("glass", 3))
        cv.px(28, y, C("teal", 2))
        # Quantum entanglement lattice nodes
        if y in (16, 25, 35, 45):
            cv.hline(21, 26, y, C("pink", 4))
            cv.hline(22, 25, y, C("pink", 5))
            cv.px(23, y - 1, C("pink", 3))
            cv.px(24, y + 1, C("pink", 3))

    # Front-arcs of the 3 gold-cyan cooling rings wrapping visibly in 3/4 view
    for ry_c in ring_ys:
        # Outer gold superconducting torus
        cv.ellipse_ring(23.5, ry_c, 12.2, 3.6, C("yellow", 3), inner_ratio=0.68, front_only=True)
        cv.ellipse_ring(23.5, ry_c - 0.3, 12.0, 3.4, C("yellow", 4), inner_ratio=0.76, front_only=True)
        # Top-left gold specular glint on ring
        for gx in range(13, 22):
            gy = int(round(ry_c + 3.2 * math.sqrt(max(0.0, 1.0 - ((gx - 23.5) / 11.8) ** 2))))
            cv.px(gx, gy - 1, C("yellow", 5))
        # Pulsing cyan inner plasma channel inside ring
        for gx in range(14, 34):
            gy = int(round(ry_c + 2.8 * math.sqrt(max(0.0, 1.0 - ((gx - 23.5) / 11.0) ** 2))))
            cv.px(gx, gy, C("glass", 6) if gx < 26 else C("teal", 4))
            cv.px(gx, gy + 1, C("yellow", 1))

    # Elliptical crystal base socket inside glass at y=48..50
    cv.ellipse_fill(23.5, 49.5, 11.5, 2.5, C("kuro", 2))
    cv.ellipse_fill(23.5, 49.2, 8.5, 1.8, C("glass", 5))
    cv.ellipse_fill(23.5, 49.0, 5.0, 1.0, C("white", 6))

    # Crisp glass cylinder vertical specular highlight & outer borders
    cv.vline(10, 13, 50, out)
    cv.vline(37, 13, 50, out)
    cv.vline(13, 15, 47, C("glass", 5))
    cv.vline(14, 16, 45, C("glass", 6))
    cv.vline(35, 15, 47, C("glass", 3))

    # Four external armored support struts (left x=7..9, right x=38..40)
    for sx, light in ((7, True), (38, False)):
        cv.rect(sx, 12, sx + 2, 50, out)
        cv.vline(sx + 1, 13, 49, C("steel", 4 if light else 2))
        cv.vline(sx + (0 if light else 2), 13, 49, out)
        if light:
            cv.vline(sx + 2, 13, 49, C("kuro", 3))
        else:
            cv.vline(sx, 13, 49, C("kuro", 4))
        # Gold ring clamp brackets anchoring each cooling ring to the struts
        for ry_c in ring_ys:
            cv.rect(sx, ry_c - 1, sx + 2, ry_c + 2, C("yellow", 4 if light else 2))
            cv.px(sx + 1, ry_c, C("yellow", 5 if light else 3))

    # --- Upper 3/4 Octagonal Crown Cap (x=6..41, y=2..14) ---
    cv.chamfer_rect(6, 7, 41, 14, C("kuro", 2), border=out, cut=3)
    # Visible 3/4 top roof plane of the crown (y=2..9)
    cv.chamfer_rect(7, 2, 40, 9, C("kuro", 4), border=out, cut=4)
    cv.chamfer_rect(9, 3, 38, 8, C("steel", 4), border=None, cut=3)
    cv.hline(12, 34, 3, C("steel", 6))
    # Glowing top quantum heat-exchanger core window on roof
    cv.ellipse_fill(23.5, 5.5, 8.5, 2.2, C("kuro", 1))
    cv.ellipse_fill(23.5, 5.5, 6.8, 1.6, C("glass", 5))
    cv.hline(20, 27, 5, C("white", 6))
    cv.px(16, 5, C("yellow", 4))
    cv.px(31, 5, C("yellow", 4))
    # Crown front cornice ridge & vents (y=9..13)
    cv.hline(9, 38, 9, C("steel", 6))
    cv.hline(27, 38, 9, C("steel", 4))
    for vx in range(11, 36, 4):
        cv.rect(vx, 11, vx + 1, 12, C("kuro", 0))
    cv.hline(18, 29, 13, C("yellow", 4))
    cv.hline(20, 27, 14, C("glass", 6))

    # --- Front micro-telemetry operator terminal at pedestal center (x=17..30, y=50..62) ---
    cv.chamfer_rect(17, 50, 30, 62, C("kuro", 2), border=out, cut=1)
    # Angled 3/4 terminal console top hood (y=51..55)
    cv.rect(18, 51, 29, 55, C("steel", 4))
    cv.hline(18, 29, 51, C("steel", 6))
    # Mini glowing telemetry display
    cv.rect(19, 52, 28, 55, C("glass", 0))
    cv.hline(20, 24, 53, C("glass", 6))
    cv.hline(23, 27, 54, C("orange", 4))
    cv.px(21, 54, C("yellow", 5))
    # Lower console front panel
    cv.hline(18, 29, 56, C("yellow", 4))
    cv.rect(19, 58, 28, 60, C("kuro", 1))
    cv.px(20, 59, C("green", 5))
    cv.px(22, 59, C("glass", 6))
    cv.px(26, 59, C("pink", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. cp-w02-lab-arm.png — 48x48 (3x3, Class A)
#    정밀 로봇 조립팔 워크스테이션: Industrial yellow-and-white articulated
#    robotic assembly arm on a cleanroom bench.
# ---------------------------------------------------------------------------
def draw_lab_arm() -> Image.Image:
    cv = Canvas(48, 48)
    out = C("kuro", 0)

    # --- Cleanroom Workbench (x=2..45, y=19..46) ---
    # Bench front cabinet body (y=31..46)
    cv.rect(3, 31, 44, 45, C("coolwhite", 2))
    cv.frame(2, 19, 45, 46, out)
    # Dark kickplate & sturdy cleanroom leveling feet
    cv.rect(3, 43, 44, 45, C("kuro", 1))
    cv.rect(5, 44, 9, 45, C("steel", 3))
    cv.rect(38, 44, 42, 45, C("steel", 2))

    # 3/4 Top cleanroom work surface (x=3..44, y=20..31) — 12px deep top face
    cv.rect(3, 20, 44, 30, C("coolwhite", 4))
    cv.hline(3, 44, 20, C("coolwhite", 5))
    cv.vline(3, 20, 30, C("coolwhite", 5))
    cv.vline(44, 20, 30, C("coolwhite", 3))
    # Crisp 1px front-top table edge highlight
    cv.hline(3, 32, 31, C("white", 6))
    cv.hline(33, 44, 31, C("coolwhite", 4))
    cv.hline(3, 44, 32, C("coolwhite", 1))

    # ESD dark conductive work-mat inlaid on right side of bench top (x=20..42, y=21..29)
    cv.rect(20, 21, 42, 29, C("tile", 1))
    cv.frame(20, 21, 42, 29, C("tile", 3))
    for gx in range(23, 41, 4):
        for gy in range(23, 28, 3):
            cv.px(gx, gy, C("glass", 3))

    # Precision PCB / Drone-core wafer clamped in fixture on ESD mat (x=26..39, y=22..28)
    cv.rect(26, 23, 39, 28, C("steel", 2))
    cv.rect(27, 23, 38, 27, C("green", 2))
    cv.rect(28, 24, 37, 26, C("green", 3))
    cv.rect(30, 24, 34, 26, C("kuro", 1))
    cv.px(28, 25, C("yellow", 4))
    cv.px(36, 25, C("yellow", 4))
    cv.px(35, 24, C("yellow", 5))
    # Component feeder tray at back-right (x=37..42, y=21..23)
    cv.rect(37, 21, 42, 23, C("kuro", 2))
    cv.px(38, 22, C("pink", 4))
    cv.px(40, 22, C("glass", 5))

    # Emergency Red E-Stop Mushroom Button on front-left of tabletop (x=5..8, y=27..29)
    cv.rect(5, 28, 8, 29, C("yellow", 4))
    cv.rect(6, 26, 7, 28, C("red", 3))
    cv.px(6, 26, C("red", 5))

    # Front cabinet bays (y=33..42)
    # Left Servo Controller Rack Bay (x=5..21)
    cv.rect(5, 33, 21, 42, C("kuro", 2))
    cv.frame(5, 33, 21, 42, C("kuro", 1))
    # Yellow/dark hazard stripe header
    for hx in range(6, 21):
        cv.px(hx, 34, C("yellow", 4) if (hx // 2) % 2 == 0 else C("kuro", 0))
    # Glowing PLC screen & status LEDs
    cv.rect(7, 36, 15, 40, C("glass", 0))
    cv.hline(8, 13, 37, C("glass", 6))
    cv.hline(8, 11, 39, C("teal", 4))
    cv.px(17, 37, C("green", 5))
    cv.px(19, 37, C("yellow", 4))
    cv.px(17, 39, C("glass", 5))

    # Right Cleanroom Tool Drawers (x=23..42)
    cv.vline(22, 33, 42, C("coolwhite", 0))
    cv.rect(24, 34, 42, 37, C("coolwhite", 3))
    cv.hline(24, 42, 34, C("coolwhite", 4))
    cv.hline(30, 36, 35, C("steel", 2))
    cv.rect(24, 39, 42, 42, C("coolwhite", 3))
    cv.hline(30, 36, 40, C("steel", 2))

    # --- Articulated Yellow-and-White 6-Axis Robotic Arm ---
    # 1) 3/4 Rotary Turret Pedestal mounted at (x=7..18, y=18..27)
    cv.ellipse_fill(12.5, 25.0, 6.0, 2.8, out)
    cv.ellipse_fill(12.5, 24.8, 5.2, 2.2, C("kuro", 2))
    cv.rect(8, 20, 17, 25, C("kuro", 3))
    cv.vline(8, 20, 24, out)
    cv.vline(17, 20, 24, out)
    cv.vline(10, 20, 24, C("steel", 5))
    cv.ellipse_fill(12.5, 20.0, 4.8, 2.0, C("coolwhite", 4))
    cv.ellipse_fill(12.5, 19.8, 3.8, 1.4, C("coolwhite", 5))

    # 2) Shoulder Turret Fork in Crisp White & Safety Yellow (x=8..17, y=12..20)
    cv.chamfer_rect(8, 12, 17, 19, C("yellow", 3), border=out, cut=1)
    cv.rect(9, 13, 12, 18, C("yellow", 4))
    cv.vline(9, 13, 17, C("yellow", 5))
    # Circular white servo motor cap on shoulder front
    cv.ellipse_fill(13.0, 15.5, 2.6, 2.6, C("kuro", 1))
    cv.ellipse_fill(13.0, 15.5, 1.8, 1.8, C("coolwhite", 5))
    cv.px(13, 15, C("orange", 4))

    # Flexible dark hydraulic umbilical cable loop behind shoulder/elbow
    cv.line(8, 16, 6, 10, C("asphalt", 0))
    cv.line(6, 10, 11, 5, C("asphalt", 0))
    cv.line(11, 5, 20, 4, C("asphalt", 1))

    # 3) Upper Boom Arm rising diagonally from (12, 13) to Elbow (24, 5)
    # Outline first, then yellow/white body
    cv.line(11, 13, 24, 5, out, thick=6)
    cv.line(11, 13, 24, 5, C("yellow", 2), thick=4)
    cv.line(11, 12, 24, 4, C("yellow", 4), thick=2)
    cv.line(11, 11, 23, 3, C("yellow", 5), thick=1)
    # White industrial stripe mid-boom
    cv.rect(17, 7, 19, 10, C("coolwhite", 4))
    cv.px(17, 7, C("white", 6))

    # 4) Elbow Joint Housing at (x=22..29, y=3..10) in White + Yellow + Dark Steel
    cv.chamfer_rect(22, 3, 29, 9, C("coolwhite", 4), border=out, cut=2)
    cv.hline(24, 27, 4, C("white", 6))
    cv.rect(24, 5, 27, 8, C("kuro", 2))
    cv.rect(25, 6, 26, 7, C("yellow", 4))

    # 5) Forearm descending from Elbow (27, 8) to Wrist (33, 16)
    cv.line(27, 8, 33, 16, out, thick=5)
    cv.line(27, 8, 33, 16, C("coolwhite", 3), thick=3)
    cv.line(26, 8, 32, 16, C("coolwhite", 5), thick=1)
    cv.line(28, 9, 33, 15, C("yellow", 4), thick=1)

    # 6) Precision Wrist & Laser Micro-Assembly End-Effector (x=30..36, y=15..23)
    cv.chamfer_rect(30, 15, 36, 19, C("kuro", 3), border=out, cut=1)
    cv.hline(31, 35, 16, C("yellow", 4))
    # Dual chrome micro-gripper prongs & central laser nozzle
    cv.vline(31, 19, 22, C("steel", 5))
    cv.vline(35, 19, 22, C("steel", 4))
    cv.vline(33, 19, 23, C("glass", 6))
    # Bright cyan-white laser assembly spark on the PCB!
    cv.px(33, 24, C("white", 6))
    cv.px(32, 24, C("glass", 6))
    cv.px(34, 24, C("teal", 5))
    cv.px(33, 23, C("white", 6))
    cv.px(31, 23, C("yellow", 5))
    cv.px(35, 23, C("glass", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. cp-w02-lab-drone.png — 32x32 (2x2, Class A)
#    반조립 보안 드론 테스트 거치대: Hover-drone chassis clamped in a
#    diagnostic cradle with glowing green sensor ring.
# ---------------------------------------------------------------------------
def draw_lab_drone() -> Image.Image:
    cv = Canvas(32, 32)
    out = C("kuro", 0)

    # --- Diagnostic Test Cradle Platform (x=2..29, y=16..30) ---
    # Lower front console skirt (y=24..30)
    cv.chamfer_rect(2, 23, 29, 30, C("kuro", 2), border=out, cut=1)
    # 3/4 Top test deck (x=3..28, y=16..24)
    cv.chamfer_rect(3, 16, 28, 24, C("kuro", 4), border=out, cut=2)
    cv.rect(5, 17, 26, 23, C("steel", 2))
    cv.hline(5, 25, 17, C("steel", 4))
    # Recessed thruster exhaust grate under drone center
    cv.rect(10, 19, 21, 23, C("kuro", 1))
    for gx in range(11, 21, 2):
        cv.vline(gx, 20, 22, C("glass", 3))
    # Front bevel & diagnostic readout apron (y=24..29)
    cv.hline(4, 27, 24, C("steel", 5))
    cv.rect(5, 26, 13, 28, C("kuro", 1))
    cv.px(6, 27, C("green", 5))
    cv.px(8, 27, C("green", 4))
    cv.px(10, 27, C("yellow", 4))
    cv.px(12, 27, C("glass", 5))
    # Umbilical diagnostic cables plugged from cradle front up into drone belly
    cv.line(18, 27, 16, 21, C("orange", 4))
    cv.line(21, 27, 18, 21, C("glass", 5))
    cv.rect(23, 26, 26, 28, C("yellow", 3))

    # Left & Right Vertical Clamp Gantries holding the drone arms (x=2..6, x=25..29)
    for gx, light in ((2, True), (25, False)):
        cv.rect(gx, 9, gx + 4, 22, out)
        cv.rect(gx + 1, 10, gx + 3, 21, C("steel", 4 if light else 3))
        cv.hline(gx + 1, gx + 3, 10, C("steel", 6 if light else 5))
        # Yellow hydraulic clamp jaws at y=11..14
        cv.rect(gx + 1, 11, gx + 3, 13, C("yellow", 4 if light else 3))

    # --- Semi-Assembled Security Hover-Drone Chassis (y=3..19) ---
    # Rear twin ducted rotor pods (assembled, top-left x=4..10,y=3..8 & top-right x=21..27,y=3..8)
    for rx in (7.0, 24.0):
        cv.ellipse_fill(rx, 5.5, 3.8, 2.6, out)
        cv.ellipse_fill(rx, 5.5, 3.0, 1.9, C("kuro", 3))
        cv.ellipse_fill(rx, 5.5, 2.0, 1.2, C("kuro", 1))
        cv.hline(int(rx - 2), int(rx + 2), 5, C("steel", 5))
        cv.px(int(rx), 5, C("coolwhite", 5))

    # Diagonal carbon struts connecting rotors to central fuselage
    cv.line(8, 7, 13, 10, C("kuro", 2), thick=2)
    cv.line(23, 7, 18, 10, C("kuro", 2), thick=2)
    cv.line(12, 13, 7, 17, C("kuro", 2), thick=2)
    cv.line(19, 13, 24, 17, C("kuro", 2), thick=2)

    # Central Armored Hexagonal Fuselage (x=9..22, y=5..19)
    cv.chamfer_rect(9, 6, 22, 19, C("kuro", 2), border=out, cut=3)
    # 3/4 Top armor shell (left half assembled white armor, right-back half open internal bay!)
    cv.chamfer_rect(10, 6, 21, 14, C("coolwhite", 4), border=None, cut=2)
    cv.hline(12, 17, 6, C("white", 6))
    cv.hline(11, 16, 7, C("coolwhite", 5))
    # Semi-assembled open avionics bay on top-right of fuselage (x=17..20, y=7..10)
    cv.rect(17, 7, 20, 10, C("kuro", 1))
    cv.px(18, 8, C("orange", 4))
    cv.px(19, 8, C("yellow", 5))
    cv.px(18, 9, C("glass", 5))

    # --- Signature Glowing Green Sensor Ring around central dome (cx=15.5, cy=11.5) ---
    cv.ellipse_fill(15.5, 11.5, 5.2, 3.6, C("green", 1))
    cv.ellipse_ring(15.5, 11.5, 4.8, 3.3, C("green", 4), inner_ratio=0.58)
    cv.ellipse_ring(15.5, 11.2, 4.5, 3.0, C("green", 5), inner_ratio=0.68)
    # Bright neon lime-green specular arcs
    cv.hline(13, 17, 9, C("foliage", 6))
    cv.hline(13, 18, 14, C("green", 5))
    cv.px(14, 9, C("white", 6))
    # Inner dark optic core dome
    cv.ellipse_fill(15.5, 11.5, 2.4, 1.6, C("kuro", 1))
    cv.px(15, 11, C("green", 5))
    cv.px(14, 11, C("white", 6))

    # Forward nose sensor visor (y=16..18)
    cv.rect(12, 16, 19, 18, C("kuro", 0))
    cv.hline(13, 18, 17, C("green", 5))
    cv.px(15, 17, C("white", 6))

    # Front semi-assembled rotor hubs (exposed copper stator coils! x=4..9, x=22..27, y=15..20)
    for rx in (6.5, 24.5):
        cv.ellipse_fill(rx, 17.5, 3.4, 2.3, out)
        cv.ellipse_fill(rx, 17.5, 2.5, 1.6, C("orange", 3))
        cv.px(int(rx - 1), 17, C("orange", 5))
        cv.px(int(rx + 1), 18, C("yellow", 4))
        cv.px(int(rx), 17, C("steel", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. cp-w02-lab-chem.png — 48x32 (3x2, Class A)
#    자동 시약 분석기·원심분리기 벤치: White high-tech lab table with sealed
#    glowing test-tube carousel and micro-pipette arm.
# ---------------------------------------------------------------------------
def draw_lab_chem() -> Image.Image:
    cv = Canvas(48, 32)
    out = C("kuro", 0)

    # --- High-Tech White Cleanroom Lab Table (x=2..45, y=8..30) ---
    cv.rect(3, 19, 44, 29, C("coolwhite", 2))
    cv.frame(2, 8, 45, 30, out)
    # Dark recessed kickplate (y=28..29)
    cv.rect(3, 28, 44, 29, C("kuro", 1))
    cv.hline(6, 18, 29, C("teal", 4))

    # 3/4 Top Tabletop Plane (x=3..44, y=9..18) — 10px deep crisp cleanroom top
    cv.rect(3, 9, 44, 18, C("coolwhite", 4))
    cv.hline(3, 44, 9, C("coolwhite", 5))
    cv.vline(3, 9, 18, C("coolwhite", 5))
    # Crisp 1px front ridge highlight
    cv.hline(3, 35, 19, C("white", 6))
    cv.hline(36, 44, 19, C("coolwhite", 4))
    cv.hline(3, 44, 20, C("coolwhite", 1))

    # Recessed stainless spill/assay tray on right half of benchtop (x=22..42, y=11..17)
    cv.rect(22, 11, 42, 17, C("steel", 2))
    cv.hline(22, 42, 17, C("steel", 4))

    # Front Cabinet Elevations (y=21..27)
    # Left Bay: Dark glass reagent analyzer readout
    cv.rect(5, 21, 19, 27, C("glass", 0))
    cv.frame(5, 21, 19, 27, C("kuro", 1))
    cv.hline(7, 13, 23, C("glass", 6))
    cv.hline(7, 11, 25, C("pink", 4))
    cv.px(16, 23, C("green", 5))
    cv.px(16, 25, C("yellow", 4))
    # Center Bay: Centrifuge speed keypad & cyan status bar
    cv.vline(21, 21, 27, C("coolwhite", 0))
    cv.rect(23, 22, 31, 26, C("coolwhite", 3))
    cv.hline(24, 30, 23, C("teal", 4))
    cv.px(25, 25, C("kuro", 2))
    cv.px(27, 25, C("kuro", 2))
    cv.px(29, 25, C("orange", 4))
    # Right Bay: Sealed chilled reagent compartment
    cv.vline(33, 21, 27, C("coolwhite", 0))
    cv.rect(35, 21, 43, 27, C("coolwhite", 3))
    cv.hline(36, 42, 22, C("teal", 3))
    cv.vline(37, 24, 26, C("steel", 2))

    # --- Left Module: Sealed Glowing Test-Tube Centrifuge Carousel (x=5..20, y=3..17) ---
    # Dark-steel circular centrifuge base collar on table (cx=12.5, cy=14.0)
    cv.ellipse_fill(12.5, 14.5, 7.5, 3.2, out)
    cv.ellipse_fill(12.5, 14.2, 6.8, 2.6, C("kuro", 2))
    cv.ellipse_fill(12.5, 13.5, 5.8, 2.2, C("kuro", 1))

    # Transparent Glass Dome Enclosure (x=6..19, y=3..14)
    for y in range(4, 15):
        half_w = 6.5 if y >= 8 else math.sqrt(max(1.0, 6.5 * 6.5 - ((8 - y) * 1.25) ** 2))
        x0 = int(round(12.5 - half_w))
        x1 = int(round(12.5 + half_w))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 4:
                cv.px(x, y, C("glass", 4) if x < 14 else C("glass", 2))
            else:
                cv.px(x, y, C("glass", 1) if x > 10 else C("glass", 2))
    cv.hline(10, 15, 3, out)

    # Ring of glowing reagent test-tubes inside carousel + central spindle
    cv.vline(12, 7, 13, C("steel", 4))
    cv.px(12, 7, C("steel", 6))
    vials = [
        (8, 9, "glass", 6, "teal", 4),
        (10, 11, "pink", 5, "pink", 3),
        (13, 12, "glass", 6, "glass", 5),
        (15, 11, "yellow", 5, "orange", 4),
        (17, 9, "teal", 5, "green", 4),
        (14, 7, "pink", 4, "pink", 3),
        (10, 7, "yellow", 4, "yellow", 3),
    ]
    for vx, vy, r_hi, i_hi, r_lo, i_lo in vials:
        cv.px(vx, vy - 1, C("coolwhite", 5))  # vial cap
        cv.px(vx, vy, C(r_hi, i_hi))
        cv.px(vx, vy + 1, C(r_lo, i_lo))

    # Glass dome top-left curved specular glint & seal ring
    cv.px(8, 5, C("white", 6))
    cv.px(9, 5, C("glass", 6))
    cv.px(8, 6, C("glass", 6))
    cv.ellipse_ring(12.5, 14.2, 7.0, 2.7, out, inner_ratio=0.82, front_only=True)

    # --- Center-Right Module: Automated Micro-Pipette Gantry Arm (x=21..35, y=2..17) ---
    # Glowing 96-well assay micro-plate on tray (x=26..35, y=12..16)
    cv.rect(26, 12, 35, 16, C("kuro", 1))
    cv.frame(26, 12, 35, 16, C("steel", 4))
    for wx in range(28, 35, 2):
        cv.px(wx, 13, C("glass", 6) if wx % 4 == 0 else C("pink", 4))
        cv.px(wx, 15, C("yellow", 5) if wx % 4 == 2 else C("teal", 5))

    # Rear linear gantry tower (x=23..26, y=2..13)
    cv.rect(23, 2, 26, 13, out)
    cv.rect(24, 3, 25, 12, C("steel", 4))
    cv.vline(24, 3, 12, C("steel", 6))
    # Horizontal cantilevered pipette carriage extending right (x=22..33, y=3..7)
    cv.chamfer_rect(22, 3, 33, 7, C("coolwhite", 4), border=out, cut=1)
    cv.hline(23, 32, 4, C("white", 6))
    cv.hline(24, 31, 5, C("teal", 4))
    # Dual precision micro-pipette needles & glowing reagent drop over plate
    cv.vline(29, 7, 11, C("steel", 5))
    cv.px(29, 12, C("pink", 5))
    cv.vline(32, 7, 10, C("steel", 5))
    cv.px(32, 11, C("glass", 6))

    # --- Far-Right Module: Sealed Glowing Reagent Bottles in Rack (x=36..43, y=5..16) ---
    # Bottle 1 (Cyan reagent, x=36..39, y=6..15)
    cv.rect(36, 8, 39, 15, out)
    cv.rect(37, 6, 38, 8, C("coolwhite", 5))
    cv.rect(37, 9, 38, 14, C("glass", 5))
    cv.px(37, 10, C("white", 6))
    # Bottle 2 (Amber reagent, x=40..43, y=7..15)
    cv.rect(40, 9, 43, 15, out)
    cv.rect(41, 7, 42, 9, C("coolwhite", 4))
    cv.rect(41, 10, 42, 14, C("orange", 4))
    cv.px(41, 11, C("yellow", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. cp-w02-lab-hood.png — 48x48 (3x3, Class A)
#    유리 밀폐 클린룸 바이오 흄후드: Enclosed glass laboratory fume hood
#    lit brightly inside with glowing flasks.
# ---------------------------------------------------------------------------
def draw_lab_hood() -> Image.Image:
    cv = Canvas(48, 48)
    out = C("kuro", 0)

    # Outer main structural silhouette (x=2..45, y=2..46)
    cv.rect(3, 3, 44, 45, C("coolwhite", 3))
    cv.frame(2, 2, 45, 46, out)

    # --- 1) 3/4 Top Roof Plane & Twin HEPA Exhaust Scrubbers (y=2..10) ---
    cv.rect(3, 3, 44, 9, C("coolwhite", 4))
    cv.hline(3, 44, 3, C("coolwhite", 5))
    cv.vline(3, 3, 9, C("coolwhite", 5))
    # Twin raised HEPA exhaust duct boxes on roof
    for dx in (8, 27):
        cv.chamfer_rect(dx, 3, dx + 12, 8, C("steel", 4), border=out, cut=1)
        cv.hline(dx + 1, dx + 11, 4, C("steel", 6))
        cv.rect(dx + 2, 5, dx + 10, 7, C("kuro", 2))
        for lx in range(dx + 3, dx + 10, 2):
            cv.px(lx, 6, C("kuro", 0))
        cv.px(dx + 10, 4, C("glass", 6))

    # Crisp roof-to-front header ridge (y=10..13)
    cv.hline(3, 36, 10, C("white", 6))
    cv.hline(37, 44, 10, C("coolwhite", 4))
    cv.rect(3, 11, 44, 13, C("coolwhite", 2))
    # Header digital airflow monitor & cleanroom teal stripe
    cv.hline(4, 17, 12, C("teal", 3))
    cv.rect(19, 11, 29, 13, C("kuro", 1))
    cv.hline(20, 24, 12, C("green", 5))
    cv.hline(26, 28, 12, C("glass", 6))
    cv.hline(31, 43, 12, C("teal", 3))

    # --- 2) Brightly Illuminated Enclosed Glass Work Chamber (x=5..42, y=14..32) ---
    # Left & right vertical cleanroom frame pillars
    cv.rect(3, 14, 5, 32, C("coolwhite", 4))
    cv.rect(42, 14, 44, 32, C("coolwhite", 2))
    cv.frame(5, 14, 42, 32, out)

    # Interior back baffle wall (y=15..24) brightly lit from overhead UV-white strip
    cv.rect(6, 15, 41, 24, C("glass", 3))
    cv.hline(6, 41, 15, C("white", 6))  # bright interior overhead lamp bar!
    cv.hline(6, 41, 16, C("glass", 6))
    cv.rect(7, 17, 40, 23, C("tile", 5))
    # Negative-pressure rear suction slots
    for sy in (19, 22):
        cv.hline(9, 16, sy, C("tile", 2))
        cv.hline(20, 27, sy, C("tile", 2))
        cv.hline(31, 38, sy, C("tile", 2))

    # Interior 3/4 horizontal work deck (y=24..31) — visible inside glass!
    cv.hline(6, 41, 24, C("tile", 2))
    cv.rect(6, 25, 41, 31, C("tile", 6))
    cv.rect(8, 26, 39, 30, C("glass", 5))

    # --- Glowing Flasks & Bio-Apparatus inside the lit chamber ---
    # (A) Left: Conical Erlenmeyer flask with glowing emerald-green culture (x=9..15, y=20..29)
    cv.rect(11, 20, 13, 23, C("glass", 6))
    cv.hline(11, 13, 20, C("white", 6))
    for fy, hw in ((24, 2), (25, 2), (26, 3), (27, 3), (28, 3)):
        cv.hline(12 - hw, 12 + hw, fy, out)
        cv.hline(13 - hw, 11 + hw, fy, C("green", 4) if fy >= 26 else C("glass", 6))
    cv.hline(10, 14, 26, C("foliage", 6))
    cv.px(11, 27, C("white", 6))
    cv.hline(9, 15, 29, out)

    # (B) Center: Round-bottom boiling flask on stand + condenser bridge (x=18..29, y=18..29)
    cv.vline(19, 25, 29, C("kuro", 2))
    cv.vline(25, 25, 29, C("kuro", 2))
    cv.hline(19, 25, 28, C("orange", 4))  # mini heating mantle glow
    cv.ellipse_fill(22.0, 24.5, 3.2, 2.8, out)
    cv.ellipse_fill(22.0, 24.5, 2.3, 2.0, C("teal", 4))
    cv.hline(21, 23, 24, C("glass", 6))
    cv.px(21, 23, C("white", 6))
    cv.rect(21, 19, 23, 22, C("glass", 6))
    # Glass condenser arch over to receiving beaker at x=28
    cv.hline(22, 28, 19, C("white", 6))
    cv.vline(28, 19, 25, C("glass", 6))
    cv.rect(26, 25, 30, 29, out)
    cv.rect(27, 26, 29, 28, C("glass", 6))
    cv.px(28, 26, C("teal", 5))

    # (C) Right: Rack of glowing magenta & amber reagent vials (x=32..39, y=22..29)
    cv.rect(32, 25, 39, 29, C("steel", 3))
    cv.hline(32, 39, 25, C("steel", 5))
    for vx, col_r, col_i in ((33, "pink", 5), (35, "yellow", 5), (37, "pink", 4)):
        cv.vline(vx, 22, 28, C(col_r, col_i))
        cv.px(vx, 21, C("white", 6))

    # --- Tempered Glass Front Sliding Sash Overlay (handle bar + diagonal glass glints) ---
    # Diagonal specular reflections on front glass pane
    cv.line(7, 21, 12, 16, C("white", 6))
    cv.line(8, 22, 13, 17, C("glass", 6))
    cv.line(34, 22, 39, 17, C("white", 6))
    # Sliding sash horizontal stainless rail at y=29..30
    cv.hline(6, 41, 30, C("steel", 5))
    cv.hline(6, 41, 31, C("steel", 2))
    cv.rect(19, 30, 28, 31, C("kuro", 2))
    cv.hline(20, 27, 30, C("steel", 6))

    # --- 3) Protruding Bench Lip & Lower Chemical Storage Cabinet (y=33..45) ---
    cv.hline(3, 38, 33, C("white", 6))
    cv.hline(39, 44, 33, C("coolwhite", 4))
    cv.hline(3, 44, 34, C("coolwhite", 1))

    # Twin cupboard doors (x=5..23 and x=24..42, y=35..42)
    cv.rect(5, 35, 23, 42, C("coolwhite", 3))
    cv.rect(25, 35, 42, 42, C("coolwhite", 2))
    cv.vline(24, 35, 42, C("coolwhite", 0))
    # Recessed handles
    cv.vline(21, 37, 40, C("steel", 2))
    cv.vline(27, 37, 40, C("steel", 2))
    # Amber bio-chemical hazard diamond placard on left door
    cv.rect(9, 37, 12, 40, C("yellow", 4))
    cv.frame(9, 37, 12, 40, C("orange", 2))
    cv.px(10, 38, C("kuro", 1))
    # Vent louver on right door
    for vy in (37, 39, 41):
        cv.hline(33, 39, vy, C("coolwhite", 1))

    # Dark base plinth with cyan cleanroom floor-status LED strip (y=43..45)
    cv.rect(3, 43, 44, 45, C("kuro", 1))
    cv.hline(16, 31, 44, C("glass", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. cp-w02-lab-cryo.png — 32x32 (2x2, Class A)
#    극저온 시료 보관 액화질소 탱크: Polished steel cryo-storage dewar
#    venting tiny wisps of chilled white vapor.
# ---------------------------------------------------------------------------
def draw_lab_cryo() -> Image.Image:
    cv = Canvas(32, 32)
    out = C("steel", 0)

    # --- Dark-steel rolling caster ring pedestal (x=6..25, y=26..30) ---
    cv.ellipse_fill(15.5, 28.2, 10.0, 2.6, C("kuro", 0))
    cv.ellipse_fill(15.5, 27.8, 9.2, 2.0, C("kuro", 2))
    # Frost condensation rime at base seam
    cv.px(8, 28, C("glass", 6))
    cv.px(13, 29, C("coolwhite", 5))
    cv.px(19, 29, C("glass", 5))

    # --- Polished Cylindrical Brushed-Steel Dewar Body (x=6..25, y=9..27) ---
    # Directional left-lit metallic cylinder ramp (NO pillow shading!)
    col_bands = [
        out,            # x=6  left silhouette outline
        C("steel", 3),  # x=7  left reflected edge
        C("steel", 5),  # x=8  left bright shoulder
        C("steel", 6),  # x=9  specular chrome highlight
        C("white", 5),  # x=10 core chrome specular
        C("steel", 6),  # x=11 specular shoulder
        C("steel", 5),  # x=12
        C("steel", 5),  # x=13
        C("steel", 4),  # x=14
        C("steel", 4),  # x=15
        C("steel", 4),  # x=16
        C("steel", 3),  # x=17
        C("steel", 3),  # x=18
        C("steel", 2),  # x=19
        C("steel", 2),  # x=20
        C("steel", 1),  # x=21 core dark shadow
        C("steel", 1),  # x=22
        C("steel", 2),  # x=23 right rim bounce light
        C("steel", 1),  # x=24
        out,            # x=25 right silhouette outline
    ]
    for x in range(6, 26):
        dx_norm = (x - 15.5) / 9.8
        curve_y = int(round(2.4 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        y_top = 10 - int(round(1.6 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        y_bot = 25 + curve_y
        for y in range(y_top, y_bot + 1):
            if y == y_bot:
                cv.px(x, y, out)
            else:
                cv.px(x, y, col_bands[x - 6])

    # Curved 3/4 Cyber-Blue LN2 Identification Band wrapping around cylinder (y~14..17)
    blue_bands = [
        out, C("blue", 2), C("blue", 4), C("blue", 5), C("glass", 6), C("blue", 5),
        C("blue", 4), C("blue", 4), C("blue", 3), C("blue", 3), C("blue", 3),
        C("blue", 2), C("blue", 2), C("blue", 1), C("blue", 1), C("navy", 1),
        C("navy", 1), C("blue", 1), C("navy", 0), out,
    ]
    for x in range(6, 26):
        dx_norm = (x - 15.5) / 9.8
        cy_off = int(round(2.1 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        for dy in range(0, 4):
            y = 13 + dy + cy_off
            if 6 < x < 25:
                if dy == 0:
                    cv.px(x, y, C("glass", 6) if x <= 14 else C("blue", 3))
                elif dy == 3:
                    cv.px(x, y, C("navy", 1))
                else:
                    cv.px(x, y, blue_bands[x - 6])

    # Lower structural weld rib curving in 3/4 view (y~21)
    for x in range(7, 25):
        dx_norm = (x - 15.5) / 9.8
        cy_off = int(round(2.1 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        cv.px(x, 20 + cy_off, C("steel", 2) if x < 17 else C("steel", 1))
        cv.px(x, 21 + cy_off, C("steel", 6) if x < 14 else C("steel", 3))

    # Vertical glowing ice-cyan cryo level sight-gauge on front (x=15..16, y=14..24)
    cv.rect(14, 14, 17, 24, C("kuro", 1))
    cv.vline(15, 15, 23, C("glass", 6))
    cv.vline(16, 17, 23, C("teal", 4))
    cv.px(15, 15, C("white", 6))

    # --- 3/4 Elliptical Polished Dome Shoulder & Insulated Neck Cap (y=4..12) ---
    cv.ellipse_fill(15.5, 9.5, 9.6, 3.6, out)
    cv.ellipse_fill(15.5, 9.5, 8.7, 2.9, C("steel", 4))
    cv.ellipse_fill(13.5, 9.0, 5.5, 1.9, C("steel", 6))
    cv.hline(10, 15, 8, C("white", 6))

    # Central raised insulated cryo neck & locking lid (x=11..20, y=4..9)
    cv.ellipse_fill(15.5, 7.5, 4.6, 2.0, out)
    cv.rect(12, 5, 19, 8, C("navy", 2))
    cv.vline(11, 5, 7, out)
    cv.vline(20, 5, 7, out)
    cv.ellipse_fill(15.5, 5.2, 4.2, 1.7, out)
    cv.ellipse_fill(15.5, 5.2, 3.4, 1.1, C("coolwhite", 5))
    cv.hline(13, 17, 5, C("white", 6))
    # Locking latch clasp on front of neck
    cv.rect(14, 7, 16, 9, C("steel", 5))

    # Brass/gold pressure-relief valve & mini dial on top-right (x=20..26, y=4..9)
    cv.hline(20, 23, 6, C("steel", 4))
    cv.rect(22, 4, 24, 7, out)
    cv.px(23, 5, C("yellow", 5))
    cv.px(23, 6, C("yellow", 3))
    # Pressure dial
    cv.rect(24, 6, 26, 8, out)
    cv.px(25, 7, C("glass", 6))

    # --- Tiny Wisps of Chilled White & Ice-Cyan Vapor Venting ---
    # Left curl from lid seal (x=4..9, y=2..6)
    vapor_pts = [
        (9, 5, C("glass", 6)),
        (8, 4, C("white", 6)),
        (7, 4, C("coolwhite", 5)),
        (6, 3, C("white", 6)),
        (5, 3, C("glass", 5)),
        (7, 2, C("glass", 6)),
        (4, 2, C("coolwhite", 5)),
        # Right valve vent wisps (x=24..28, y=1..4)
        (23, 3, C("white", 6)),
        (25, 3, C("glass", 6)),
        (26, 2, C("white", 6)),
        (27, 2, C("coolwhite", 5)),
        (25, 1, C("glass", 5)),
        (28, 1, C("glass", 6)),
    ]
    for vx, vy, vcol in vapor_pts:
        cv.px(vx, vy, vcol)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. cp-w02-lab-wall.png — 64x32 (4x2, Class A)
#    대형 실시간 텔레메트리 벽면 디스플레이: Wide wall-mounted glass telemetry
#    screen graphing crisp cyan and orange data curves.
# ---------------------------------------------------------------------------
def draw_lab_wall() -> Image.Image:
    cv = Canvas(64, 32)
    out = C("kuro", 0)

    # Rear heavy wall-mount bracket clamps peeking at top (give unmistakable 3/4 depth)
    for bx in (10, 48):
        cv.rect(bx, 1, bx + 5, 4, out)
        cv.rect(bx + 1, 2, bx + 4, 3, C("steel", 4))
        cv.hline(bx + 1, bx + 4, 2, C("steel", 6))

    # --- 3/4 Main Ultrawide Display Housing (x=2..61, y=3..29) ---
    # Visible 3/4 horizontal top chassis plane (x=3..60, y=3..7) — 5px deep!
    cv.chamfer_rect(2, 3, 61, 28, C("kuro", 2), border=out, cut=1)
    cv.rect(3, 4, 60, 7, C("kuro", 4))
    cv.hline(3, 60, 4, C("kuro", 5))
    # Top chassis cooling louver slots & beacon pips
    for vx in range(18, 46, 3):
        cv.hline(vx, vx + 1, 5, C("kuro", 1))
    cv.px(6, 5, C("glass", 6))
    cv.px(8, 5, C("orange", 4))
    cv.px(56, 5, C("green", 5))

    # Sharp 1px front-top metallic bevel ridge at y=7
    cv.hline(3, 48, 7, C("steel", 6))
    cv.hline(49, 60, 7, C("steel", 4))

    # Side heatsink fins on outer left & right edges (x=1..2 and x=61..62)
    for fy in range(10, 26, 3):
        cv.px(1, fy, out)
        cv.px(1, fy + 1, C("kuro", 3))
        cv.px(62, fy, out)
        cv.px(62, fy + 1, C("kuro", 2))

    # --- Wide Glass Telemetry Screen Interior (x=4..59, y=9..25) ---
    cv.rect(4, 9, 59, 25, C("glass", 0))
    cv.frame(4, 8, 59, 26, C("kuro", 1))

    # Subtle dark telemetry grid lines inside glass
    for gx in range(10, 58, 6):
        cv.vline(gx, 10, 24, C("navy", 1))
    for gy in (13, 17, 21):
        cv.hline(5, 58, gy, C("navy", 1))

    # Pane dividers (3 modular HUD zones: Left x=5..17, Center Graph x=19..46, Right x=48..58)
    cv.vline(18, 9, 25, C("glass", 2))
    cv.vline(47, 9, 25, C("glass", 2))

    # (A) Left Telemetry Pane (x=6..16, y=10..24): Orbital Quantum Node + Progress Bars
    cv.hline(6, 14, 10, C("glass", 5))
    cv.ellipse_ring(11.0, 15.0, 4.0, 3.0, C("glass", 4), inner_ratio=0.55)
    cv.px(9, 13, C("glass", 6))
    cv.px(11, 15, C("pink", 5))
    cv.px(12, 15, C("orange", 4))
    # Horizontal telemetry bars
    cv.hline(6, 15, 20, C("teal", 4))
    cv.hline(6, 12, 20, C("glass", 6))
    cv.hline(6, 13, 22, C("orange", 4))
    cv.hline(6, 16, 24, C("glass", 3))

    # (B) Center Main Real-Time Dual-Curve Graph Pane (x=20..45, y=10..24)
    # Top HUD header ticks
    cv.hline(20, 27, 10, C("glass", 5))
    cv.hline(30, 35, 10, C("orange", 4))
    cv.px(43, 10, C("white", 6))
    cv.px(45, 10, C("pink", 4))

    # Crisp Cyan Data Curve + subtle under-glow fill (x=20..45)
    cyan_ys = [
        21, 20, 18, 16, 15, 16, 18, 19, 17, 14, 12, 11, 13,
        15, 17, 16, 14, 13, 15, 18, 19, 17, 14, 12, 11, 12,
    ]
    # Crisp Orange Data Curve intersecting harmonically (x=20..45)
    orange_ys = [
        16, 17, 19, 21, 22, 21, 19, 17, 15, 16, 18, 20, 21,
        19, 17, 15, 13, 12, 13, 15, 16, 18, 20, 19, 17, 15,
    ]
    # Soft dark-cyan scan under-fill first
    for idx, cy_val in enumerate(cyan_ys):
        gx = 20 + idx
        for fy in range(cy_val + 1, 25):
            if (gx + fy) % 2 == 0:
                cv.px(gx, fy, C("glass", 1))

    # Plot Orange Curve
    for idx, oy_val in enumerate(orange_ys):
        gx = 20 + idx
        cv.px(gx, oy_val, C("orange", 4))
        if idx > 0:
            prev_y = orange_ys[idx - 1]
            if abs(oy_val - prev_y) > 1:
                cv.vline(gx, min(oy_val, prev_y), max(oy_val, prev_y), C("orange", 3))
        if oy_val <= 13:
            cv.px(gx, oy_val, C("yellow", 5))

    # Plot Cyan Curve on top with white peak nodes
    for idx, cy_val in enumerate(cyan_ys):
        gx = 20 + idx
        cv.px(gx, cy_val, C("glass", 6))
        cv.px(gx, min(24, cy_val + 1), C("teal", 3))
        if idx > 0:
            prev_y = cyan_ys[idx - 1]
            if abs(cy_val - prev_y) > 1:
                cv.vline(gx, min(cy_val, prev_y), max(cy_val, prev_y), C("glass", 5))
        if cy_val <= 12:
            cv.px(gx, cy_val, C("white", 6))

    # (C) Right Pane (x=49..58, y=10..24): Spectrum Analyzer Columns & Readouts
    bar_heights = [(49, 17, "glass", 5), (51, 13, "teal", 5), (53, 15, "orange", 4), (55, 11, "glass", 6), (57, 16, "pink", 4)]
    for bx, top_y, br, bi in bar_heights:
        cv.vline(bx, top_y, 21, C(br, bi))
        cv.px(bx, top_y, C("white", 6) if top_y <= 13 else C(br, bi))
    cv.hline(49, 57, 23, C("coolwhite", 4))
    cv.hline(49, 54, 24, C("orange", 4))

    # Subtle diagonal glass reflection streak on top-left of screen
    cv.line(5, 13, 9, 9, C("glass", 4))
    cv.line(6, 14, 11, 9, C("glass", 3))

    # --- Protruding 3/4 Lower Sensor & Conduit Shelf Bar (x=6..57, y=27..30) ---
    cv.rect(6, 27, 57, 30, out)
    cv.hline(7, 56, 27, C("steel", 5))  # 3/4 top lip of protruding soundbar/conduit ledge
    cv.hline(7, 56, 28, C("kuro", 3))
    cv.hline(7, 56, 29, C("kuro", 1))
    # Status LEDs along bottom bar
    cv.hline(27, 36, 28, C("glass", 6))
    cv.px(10, 28, C("green", 5))
    cv.px(53, 28, C("orange", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. cp-w02-lab-suit.png — 32x48 (2x3, Class A)
#    방진 클린룸 보호복 보관 유리 로커: Illuminated locker displaying crisp
#    white hazmat cleanroom suits and helmets.
# ---------------------------------------------------------------------------
def draw_lab_suit() -> Image.Image:
    cv = Canvas(32, 48)
    out = C("kuro", 0)

    # Outer twin-locker cabinet shell (x=2..29, y=2..46)
    cv.rect(3, 3, 28, 45, C("coolwhite", 3))
    cv.frame(2, 2, 29, 46, out)

    # --- 1) 3/4 Top Roof Plane & Positive-Pressure UV Air Filter Unit (y=2..10) ---
    cv.rect(3, 3, 28, 9, C("coolwhite", 4))
    cv.hline(3, 28, 3, C("coolwhite", 5))
    cv.vline(3, 3, 9, C("coolwhite", 5))
    # Raised air-shower filter module on roof (x=7..24, y=3..7)
    cv.chamfer_rect(7, 3, 24, 7, C("kuro", 3), border=out, cut=1)
    cv.hline(8, 23, 4, C("steel", 5))
    cv.hline(10, 21, 6, C("glass", 5))

    # Front-top ridge bevel & digital decontamination header (y=10..13)
    cv.hline(3, 23, 10, C("white", 6))
    cv.hline(24, 28, 10, C("coolwhite", 4))
    cv.rect(3, 11, 28, 13, C("kuro", 2))
    cv.hline(5, 11, 12, C("glass", 6))
    cv.px(14, 12, C("green", 5))
    cv.px(17, 12, C("green", 5))
    cv.hline(20, 26, 12, C("teal", 4))

    # --- 2) Twin Illuminated Glass Display Bays (Left x=4..14, Right x=17..27, y=14..39) ---
    for bx in (4, 17):
        # Backlit UV-cyan cleanroom interior
        cv.rect(bx, 14, bx + 10, 39, out)
        cv.rect(bx + 1, 15, bx + 9, 38, C("glass", 2))
        cv.hline(bx + 1, bx + 9, 15, C("white", 6))  # bright top LED strip
        cv.hline(bx + 1, bx + 9, 16, C("glass", 5))
        # Upper helmet shelf divider at y=23
        cv.hline(bx + 1, bx + 9, 23, C("steel", 4))

        # --- Crisp White Hazmat Helmet on Shelf (y=17..22) ---
        hx = bx + 2
        cv.chamfer_rect(hx, 17, hx + 6, 22, C("coolwhite", 5), border=C("coolwhite", 1), cut=1)
        cv.hline(hx + 1, hx + 5, 17, C("white", 6))
        # Wide dark-blue/gold reflective hazmat visor
        cv.rect(hx + 1, 19, hx + 5, 21, C("navy", 1))
        cv.hline(hx + 1, hx + 3, 19, C("yellow", 4))
        cv.px(hx + 2, 19, C("yellow", 5))
        cv.px(hx + 4, 20, C("glass", 6))

        # --- Crisp White Hanging Hazmat Cleanroom Suit (y=24..38) ---
        sx = bx + 1
        # Coat hanger hook
        cv.px(sx + 4, 24, C("steel", 5))
        # Shoulders & sleeves (x = sx+1 .. sx+7, y=25..33)
        cv.chamfer_rect(sx + 1, 25, sx + 7, 33, C("coolwhite", 4), border=None, cut=1)
        cv.hline(sx + 2, sx + 6, 25, C("white", 6))
        # Left lit sleeve vs right shaded sleeve
        cv.vline(sx + 1, 26, 33, C("white", 5))
        cv.vline(sx + 7, 26, 33, C("coolwhite", 2))
        # Torso & legs (y=26..37)
        cv.rect(sx + 2, 26, sx + 6, 37, C("coolwhite", 5))
        cv.vline(sx + 4, 33, 37, C("glass", 2))  # gap between suit legs
        cv.vline(sx + 6, 27, 37, C("coolwhite", 3))
        # Cleanroom cyan collar seal, zipper seam & chest dosimeter badge
        cv.hline(sx + 3, sx + 5, 26, C("teal", 4))
        cv.vline(sx + 4, 27, 32, C("coolwhite", 2))
        cv.px(sx + 3, 28, C("glass", 6) if bx == 4 else C("orange", 4))
        cv.hline(sx + 2, sx + 6, 31, C("teal", 3))  # waist belt seal
        # Dark grey sealed glove cuffs & boot cuffs
        cv.px(sx + 1, 34, C("kuro", 2))
        cv.px(sx + 7, 34, C("kuro", 2))
        cv.hline(sx + 2, sx + 3, 38, C("kuro", 2))
        cv.hline(sx + 5, sx + 6, 38, C("kuro", 2))

        # Diagonal glass pane reflection streaks over suit & helmet
        cv.line(bx + 1, 21, bx + 4, 18, C("white", 6))
        cv.line(bx + 2, 35, bx + 7, 30, C("glass", 6))

    # Central vertical mullion with biometric keypad handles (x=15..16, y=14..39)
    cv.rect(15, 14, 16, 39, C("coolwhite", 3))
    cv.rect(14, 26, 14, 29, C("kuro", 1))
    cv.px(14, 27, C("glass", 6))
    cv.rect(17, 26, 17, 29, C("kuro", 1))
    cv.px(17, 27, C("glass", 6))

    # --- 3) Lower Vented Air-Return Base Plinth (y=40..45) ---
    cv.hline(3, 28, 40, C("coolwhite", 5))
    cv.rect(3, 41, 28, 45, C("kuro", 2))
    for lx in (6, 19):
        cv.hline(lx, lx + 7, 42, C("kuro", 0))
        cv.hline(lx, lx + 7, 44, C("kuro", 0))
    cv.hline(13, 18, 43, C("glass", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. cp-w02-lab-cart.png — 32x32 (2x2, Class A)
#    시료 운반 자동 주행 미니 로버 카트: Low autonomous wheeled lab courier
#    cart carrying sealed metallic specimen cases.
# ---------------------------------------------------------------------------
def draw_lab_cart() -> Image.Image:
    cv = Canvas(32, 32)
    out = C("kuro", 0)

    # --- Four Chunky Autonomous Omni-Wheels (drawn beneath/around rover skirt) ---
    # Rear wheels (x=2..5, y=19..24 and x=26..29, y=19..24)
    for wx in (2, 26):
        cv.rect(wx, 19, wx + 3, 24, out)
        cv.rect(wx + 1, 20, wx + 2, 23, C("asphalt", 2))
        cv.px(wx + 1, 21, C("steel", 4))
    # Front wheels (x=3..7, y=25..30 and x=24..28, y=25..30)
    for wx in (3, 24):
        cv.rect(wx, 25, wx + 4, 30, out)
        cv.rect(wx + 1, 26, wx + 3, 29, C("asphalt", 1))
        cv.hline(wx + 1, wx + 3, 27, C("asphalt", 3))
        cv.px(wx + 2, 28, C("steel", 5))

    # --- Rover AGV Chassis & Navigation Nose (x=3..28, y=15..28) ---
    # Lower armored bumper skirt (y=22..28)
    cv.chamfer_rect(3, 21, 28, 28, C("kuro", 2), border=out, cut=2)
    # Yellow industrial corner bumper guards
    cv.rect(4, 23, 7, 26, C("yellow", 4))
    cv.px(5, 24, C("yellow", 5))
    cv.rect(24, 23, 27, 26, C("yellow", 3))

    # Front autonomous LiDAR & Optical Navigation Visor (x=8..23, y=23..27)
    cv.rect(8, 23, 23, 26, out)
    cv.hline(9, 22, 24, C("glass", 5))
    cv.hline(12, 19, 24, C("glass", 6))
    cv.px(15, 24, C("white", 6))
    cv.hline(10, 21, 25, C("teal", 3))
    # Twin amber corner LEDs
    cv.px(9, 25, C("orange", 5))
    cv.px(22, 25, C("orange", 4))

    # 3/4 Flat Cargo Bed Deck (x=4..27, y=15..22) in crisp cleanroom white/steel
    cv.chamfer_rect(4, 15, 27, 22, C("coolwhite", 4), border=out, cut=2)
    cv.rect(6, 16, 25, 21, C("kuro", 3))
    cv.hline(5, 26, 22, C("white", 6))  # front deck lip highlight

    # --- Rear-Left Wireless Telemetry Antenna Mast (x=5..7, y=5..16) ---
    cv.rect(5, 12, 7, 16, out)
    cv.px(6, 13, C("steel", 4))
    cv.vline(6, 6, 12, out)
    cv.vline(5, 7, 12, C("steel", 5))
    # Glowing cyan beacon tip
    cv.rect(5, 4, 7, 6, out)
    cv.px(6, 5, C("glass", 6))
    cv.px(5, 5, C("white", 6))

    # --- Cargo 1: Larger Brushed-Steel Cryo-Specimen Case (left-back, x=7..18, y=8..20) ---
    cv.chamfer_rect(7, 8, 18, 20, C("steel", 3), border=out, cut=1)
    # 3/4 Top lid of steel case (y=9..13) with stiffening ribs
    cv.rect(8, 9, 17, 13, C("steel", 5))
    cv.hline(8, 17, 9, C("steel", 6))
    cv.hline(9, 16, 11, C("steel", 3))
    cv.hline(11, 14, 8, C("kuro", 2))  # top carry handle
    cv.hline(11, 14, 9, C("kuro", 1))
    # Front face of steel case (y=14..19)
    cv.hline(8, 17, 13, C("white", 6))
    cv.rect(8, 14, 17, 19, C("steel", 3))
    # Yellow clasps & glowing cyan bio-containment seal bar
    cv.px(9, 14, C("yellow", 4))
    cv.px(16, 14, C("yellow", 4))
    cv.rect(10, 16, 15, 17, C("kuro", 1))
    cv.hline(11, 14, 16, C("glass", 6))

    # --- Cargo 2: Compact Sealed Cleanroom Specimen Case (front-right, x=16..26, y=11..21) ---
    cv.chamfer_rect(16, 11, 26, 21, C("coolwhite", 3), border=out, cut=1)
    # 3/4 Top lid (y=12..15)
    cv.rect(17, 12, 25, 15, C("coolwhite", 5))
    cv.hline(17, 24, 12, C("white", 6))
    # Dark corner guards
    cv.px(17, 12, C("kuro", 2))
    cv.px(25, 12, C("kuro", 2))
    # Front face (y=16..20) with glowing magenta specimen tag!
    cv.hline(17, 25, 15, C("white", 6))
    cv.rect(17, 16, 25, 20, C("coolwhite", 3))
    cv.rect(19, 17, 23, 19, C("kuro", 1))
    cv.hline(20, 22, 18, C("pink", 5))
    cv.px(18, 16, C("steel", 4))
    cv.px(24, 16, C("steel", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. cp-w02-lab-pad.png — 32x32 (2x2, Class C, decal=true)
#     클린룸 정전기 제거 바닥 발판(바닥): Walkable glowing pale-blue
#     anti-static cleanroom entry floor pad.
# ---------------------------------------------------------------------------
def draw_lab_pad() -> Image.Image:
    cv = Canvas(32, 32)
    border = C("tile", 0)

    # Flush walkable chamfered floor mat silhouette (x=1..30, y=2..30)
    # Low-profile 2px front beveled threshold ramp at y=28..30
    cv.chamfer_rect(1, 2, 30, 30, C("tile", 2), border=border, cut=2)

    # Top-left lit metallic rim frame (x=2..29, y=3..27)
    cv.chamfer_rect(2, 3, 29, 27, C("steel", 4), border=None, cut=2)
    cv.hline(4, 27, 3, C("steel", 5))
    cv.vline(2, 5, 25, C("steel", 5))
    cv.vline(29, 5, 25, C("tile", 2))

    # Sloped front entry threshold strip (y=28..29) with subtle ESD ticks
    cv.hline(3, 28, 28, C("steel", 3))
    cv.hline(3, 28, 29, C("tile", 1))
    for tx in (7, 11, 20, 24):
        cv.px(tx, 28, C("yellow", 4))
    cv.hline(14, 17, 28, C("glass", 5))

    # Corner flush hex bolts
    for bx, by in ((4, 5), (27, 5), (4, 26), (27, 26)):
        cv.px(bx, by, C("tile", 1))

    # --- Walkable Glowing Pale-Blue Anti-Static ESD Pad Surface (x=5..26, y=5..25) ---
    cv.rect(5, 5, 26, 25, C("tile", 2))
    # Luminous pale-blue perimeter grounding channel (x=6..25, y=6..24)
    cv.rect(6, 6, 25, 24, C("glass", 5))
    cv.hline(7, 24, 6, C("glass", 6))
    cv.vline(6, 7, 23, C("glass", 6))

    # Walkable calm pale-blue conductive mat interior (x=7..24, y=7..23)
    cv.rect(7, 7, 24, 23, C("tile", 5))
    for y in range(8, 23):
        for x in range(8, 24):
            # Subtle micro-ribbed conductive ESD texture (figure-ground calm!)
            if y % 3 == 0:
                cv.px(x, y, C("glass", 4))
            elif (x + y) % 4 == 0:
                cv.px(x, y, C("glass", 5))
            else:
                cv.px(x, y, C("tile", 6) if y < 15 else C("tile", 5))

    # Quadrant grounding channels & flush central ESD diamond motif
    cv.hline(7, 24, 15, C("glass", 5))
    cv.vline(15, 7, 23, C("glass", 5))
    cv.vline(16, 7, 23, C("glass", 5))

    # Central flush pale-blue glowing ESD grounding ring (cx=15.5, cy=15.0)
    cv.chamfer_rect(12, 12, 19, 18, C("glass", 4), border=C("glass", 6), cut=2)
    cv.rect(14, 14, 17, 16, C("glass", 6))
    cv.hline(15, 16, 15, C("coolwhite", 5))

    # Tiny flush corner LED status pips
    for lx, ly in ((6, 6), (25, 6), (6, 24), (25, 24)):
        cv.px(lx, ly, C("coolwhite", 5))

    return cv.to_image()


ITEMS: list[tuple[str, int, int, Callable[[], Image.Image]]] = [
    ("cp-w02-lab-core.png", 48, 64, draw_lab_core),
    ("cp-w02-lab-arm.png", 48, 48, draw_lab_arm),
    ("cp-w02-lab-drone.png", 32, 32, draw_lab_drone),
    ("cp-w02-lab-chem.png", 48, 32, draw_lab_chem),
    ("cp-w02-lab-hood.png", 48, 48, draw_lab_hood),
    ("cp-w02-lab-cryo.png", 32, 32, draw_lab_cryo),
    ("cp-w02-lab-wall.png", 64, 32, draw_lab_wall),
    ("cp-w02-lab-suit.png", 32, 48, draw_lab_suit),
    ("cp-w02-lab-cart.png", 32, 32, draw_lab_cart),
    ("cp-w02-lab-pad.png", 32, 32, draw_lab_pad),
]


def build_preview_4x(saved_paths: list[Path], out_path: Path) -> None:
    """Render 5x2 QA preview sheet with true 4x NEAREST + 1x inset per sprite."""
    cols, rows = 5, 2
    cell_w, cell_h = 292, 316
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (22, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(saved_paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Stage card with subtle checkerboard for binary alpha check
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(34, 38, 52, 255), outline=(68, 76, 98, 255))
        tile_chk = 12
        for cy in range(sy0 + 1, sy1, tile_chk):
            for cx in range(sx0 + 1, sx1, tile_chk):
                if ((cx - sx0) // tile_chk + (cy - sy0) // tile_chk) % 2 == 1:
                    draw.rectangle(
                        [cx, cy, min(cx + tile_chk - 1, sx1 - 1), min(cy + tile_chk - 1, sy1 - 1)],
                        fill=(40, 45, 60, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(228, 234, 246, 255))

        # 4x NEAREST main render
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x native inset box in top-right corner of cell stage
        in_w, in_h = w + 10, h + 10
        ix0 = sx1 - in_w - 4
        iy0 = sy0 + 4
        draw.rectangle([ix0, iy0, ix0 + in_w, iy0 + in_h], fill=(24, 27, 38, 255), outline=(92, 104, 132, 255))
        sheet.alpha_composite(im, (ix0 + 5, iy0 + 5))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for filename, exp_w, exp_h, builder in ITEMS:
        im = builder()
        assert im.size == (exp_w, exp_h), f"{filename}: expected {exp_w}x{exp_h}, got {im.size}"
        out_file = PIECES_DIR / filename
        im.save(out_file)
        saved.append(out_file)
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({exp_w}x{exp_h})")

    build_preview_4x(saved, PREVIEW_PATH)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)} (5x2 4x+1x preview)")


if __name__ == "__main__":
    main()
