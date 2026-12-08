#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b02
스마트팩토리 CNC·로봇암·생산라인·제어반 10종 (1-Pass Carbon Medium object-gen-v2)

Strict craft guarantees:
  - 100% opaque pixels locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
  - Strictly binary alpha 0 or 255 (av=0)
  - Zero #000000 pure-black pixels (0px)
  - Form-Class A/B/C 3/4 orthographic top-down physical depth (no trapezoid, no isometric side walls)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _hex_to_rgba(h: str) -> RGBA:
    s = h.strip().lstrip("#")
    rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    assert rgb != (0, 0, 0), "Pure black #000000 forbidden"
    return (rgb[0], rgb[1], rgb[2], 255)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [_hex_to_rgba(c) for c in cols] for name, cols in raw["ramps"].items()}


R = load_ramps()

# Tiny 3x5 pixel bitmap font for crisp 1x LED & industrial stencils
FONT_3X5: dict[str, tuple[str, ...]] = {
    "S": ("111", "100", "111", "001", "111"),
    "A": ("010", "101", "111", "101", "101"),
    "F": ("111", "100", "110", "100", "100"),
    "E": ("111", "100", "110", "100", "111"),
    "D": ("110", "101", "101", "101", "110"),
    "Y": ("101", "101", "010", "010", "010"),
    ":": ("0", "1", "0", "1", "0"),
    "0": ("111", "101", "101", "101", "111"),
    "1": ("010", "110", "010", "010", "111"),
    "2": ("111", "001", "111", "100", "111"),
    "3": ("111", "001", "011", "001", "111"),
    "4": ("101", "101", "111", "001", "001"),
    "5": ("111", "100", "111", "001", "111"),
    "6": ("111", "100", "111", "101", "111"),
    "7": ("111", "001", "001", "010", "010"),
    "8": ("111", "101", "111", "101", "111"),
    "9": ("111", "101", "111", "001", "111"),
    " ": ("00", "00", "00", "00", "00"),
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.grid: list[list[RGBA]] = [[CLEAR] * w for _ in range(h)]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return CLEAR

    def px_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.grid[y][x][3] == 0:
            self.grid[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def shadow_ellipse(self, x0: int, y0: int, x1: int, y1: int, c: RGBA | None = None) -> None:
        col = c or R["asphalt"][1]
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(1.0, (x1 - x0) / 2.0)
        ry = max(0.8, (y1 - y0) / 2.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / (rx + 0.35)
                ny = (y - cy) / (ry + 0.35)
                if nx * nx + ny * ny <= 1.0:
                    self.px_if_empty(x, y, col)

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA | None = None) -> None:
        col = c or R["asphalt"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.px_if_empty(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, fill: RGBA, outline: RGBA | None = None) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        inside: set[tuple[int, int]] = set()
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
        for x, y in inside:
            if outline is not None:
                if any((x + dx, y + dy) not in inside for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.px(x, y, outline)
                else:
                    self.px(x, y, fill)
            else:
                self.px(x, y, fill)

    def draw_text_3x5(self, x: int, y: int, text: str, c_main: RGBA, c_hi: RGBA | None = None) -> int:
        cx = x
        for ch in text:
            glyph = FONT_3X5.get(ch)
            if not glyph:
                cx += 2
                continue
            gw = len(glyph[0])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        col = c_hi if (c_hi is not None and gy == 0) else c_main
                        self.px(cx + gx, y + gy, col)
            cx += gw + 1
        return cx

    def box34(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_h: int,
        *,
        out: RGBA,
        top_back: RGBA,
        top_main: RGBA,
        top_edge: RGBA,
        eave: RGBA,
        front_main: RGBA,
        front_hi: RGBA | None = None,
        front_sh: RGBA | None = None,
        chamfer_top: bool = True,
    ) -> int:
        """
        Strict Form-Class A 3/4 rectangular volume:
          - Parallel horizontal top plane of height `top_h` (no trapezoid, no isometric side face)
          - 1px specular front edge + 1px under-eave shadow
          - Vertical front face with top-left lighting bias
        Returns y coordinate of the front face start (right below eave).
        """
        self.rect(x0, y0, x1, y1, out)
        if chamfer_top:
            self.px(x0, y0, CLEAR)
            self.px(x1, y0, CLEAR)
            self.px(x0 + 1, y0, out)
            self.px(x1 - 1, y0, out)

        ty0 = y0 + 1
        ty_edge = y0 + top_h
        # Top plane
        for y in range(ty0, ty_edge):
            col = top_back if y == ty0 else top_main
            self.hline(x0 + 1, x1 - 1, y, col)
        # 1px bright front bevel edge
        self.hline(x0 + 1, x1 - 1, ty_edge, top_edge)
        # 1px eave shadow
        fy_eave = ty_edge + 1
        if fy_eave < y1:
            self.hline(x0 + 1, x1 - 1, fy_eave, eave)
        # Vertical front face
        fy0 = fy_eave + 1
        for y in range(fy0, y1):
            self.hline(x0 + 1, x1 - 1, y, front_main)
            if front_hi is not None and x0 + 1 <= x1 - 2:
                self.px(x0 + 1, y, front_hi)
            if front_sh is not None and x1 - 1 >= x0 + 2:
                self.px(x1 - 1, y, front_sh)
        return fy0

    def thick_capsule(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        c_out: RGBA,
        c_sh: RGBA,
        c_mid: RGBA,
        c_hi: RGBA,
    ) -> None:
        """Render a shaded 3D cylindrical linkage/tube with top-left illumination."""
        pad = int(math.ceil(radius + 2))
        bx0 = max(0, int(min(x0, x1)) - pad)
        bx1 = min(self.w - 1, int(max(x0, x1)) + pad)
        by0 = max(0, int(min(y0, y1)) - pad)
        by1 = min(self.h - 1, int(max(y0, y1)) + pad)

        vx = x1 - x0
        vy = y1 - y0
        vlen2 = max(1e-6, vx * vx + vy * vy)
        # Normal for top-left light (-0.65, -0.76)
        lx, ly = -0.65, -0.76

        pts: dict[tuple[int, int], tuple[float, float]] = {}
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                t = ((x - x0) * vx + (y - y0) * vy) / vlen2
                t = max(0.0, min(1.0, t))
                px_c = x0 + t * vx
                py_c = y0 + t * vy
                dx = x - px_c
                dy = y - py_c
                dist = math.hypot(dx, dy)
                if dist <= radius:
                    light = (dx * lx + dy * ly) / max(0.5, radius)
                    pts[(x, y)] = (dist, light)

        for (x, y), (dist, light) in pts.items():
            is_border = any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if is_border and radius >= 1.9:
                self.px(x, y, c_out)
            else:
                if light > 0.30:
                    self.px(x, y, c_hi)
                elif light > -0.22:
                    self.px(x, y, c_mid)
                else:
                    self.px(x, y, c_sh)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.grid for px in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. mo2k-c18-robot-arm-orange (3x3 -> 48x48, Class C)
#    KUKA-style vivid safety-orange articulated 6-axis industrial welding
#    robot arm bolted to a yellow-striped safety pedestal
# ---------------------------------------------------------------------------
def gen_robot_arm_orange() -> Image.Image:
    c = Canvas(48, 48)
    or_r = R["orange"]
    yl_r = R["yellow"]
    st_r = R["steel"]
    ku_r = R["kuro"]
    gl_r = R["glass"]
    wh_r = R["white"]

    # Ground shadows under safety pedestal & welding fixture stand
    c.shadow_ellipse(4, 42, 28, 46)
    c.shadow_ellipse(30, 41, 45, 45)

    # --- Compact Class C Steel Welding Fixture Stand (right side, x=31..44, y=30..43) ---
    # Back offset legs (higher & darker for true Class C 3/4 depth)
    c.vline(34, 33, 40, st_r[1])
    c.vline(41, 33, 40, st_r[1])
    c.hline(34, 41, 38, st_r[1])
    # Front legs (lower & brighter)
    c.vline(32, 33, 43, st_r[2])
    c.vline(33, 33, 43, st_r[4])
    c.vline(42, 33, 43, st_r[4])
    c.vline(43, 33, 43, st_r[2])
    c.hline(33, 42, 39, st_r[2])
    # 3px 3/4 steel jig tabletop + 1px front lip
    c.rect(31, 30, 44, 33, st_r[1])
    c.hline(32, 43, 30, st_r[4])
    c.hline(32, 43, 31, st_r[5])
    c.hline(32, 43, 32, st_r[6])
    # Clamped steel workpiece on jig
    c.rect(34, 28, 41, 30, st_r[2])
    c.hline(35, 40, 28, st_r[6])
    c.hline(35, 40, 29, st_r[4])
    c.px(34, 29, or_r[4])  # tiny toggle clamp handle
    c.px(41, 29, or_r[4])

    # --- Heavy Bolted Floor Flange & Yellow-Striped Safety Pedestal (x=5..26, y=28..45) ---
    # Heavy anchor base plate with 3/4 top bevel
    c.rect(5, 41, 26, 44, ku_r[0])
    c.hline(6, 25, 41, st_r[4])
    c.hline(6, 25, 42, st_r[5])
    c.hline(6, 25, 43, st_r[2])
    for bx in (7, 12, 19, 24):
        c.px(bx, 42, wh_r[5])  # anchor hex bolts

    # Yellow/black diagonal hazard-striped pedestal trunk (y=33..41)
    c.rect(8, 32, 23, 41, ku_r[0])
    for y in range(33, 41):
        for x in range(9, 23):
            stripe = ((x + y) // 3) % 2 == 0
            if stripe:
                col = yl_r[5] if x < 13 else (yl_r[4] if x < 19 else yl_r[2])
            else:
                col = ku_r[2] if x < 14 else ku_r[1]
            c.px(x, y, col)

    # Axis-1 Rotary Turntable Waist Cap (5px deep 3/4 elliptical cap at y=28..33)
    c.ellipse(15.5, 31.0, 8.0, 3.0, ku_r[2], ku_r[0])
    c.ellipse(15.5, 30.0, 7.5, 2.5, st_r[4], ku_r[1])
    c.hline(11, 20, 29, st_r[5])

    # --- Axis-2 Shoulder Turret & Rear Counterbalance Servo Motor ---
    # Black AC servo drive pack protruding left-rear (x=4..11, y=22..27)
    c.rect(4, 22, 11, 27, ku_r[0])
    c.hline(5, 10, 23, ku_r[4])
    c.hline(5, 10, 24, ku_r[2])
    c.hline(5, 10, 25, ku_r[3])
    c.hline(5, 10, 26, ku_r[1])
    c.px(5, 24, or_r[4])  # encoder connector cap

    # Vivid safety-orange rounded shoulder clevis casting (x=10..20, y=21..29)
    c.rect(10, 22, 20, 29, or_r[0])
    c.hline(11, 19, 21, or_r[0])
    c.rect(11, 22, 19, 28, or_r[3])
    c.hline(12, 18, 22, or_r[5])
    c.vline(11, 23, 28, or_r[4])
    c.vline(19, 24, 28, or_r[1])

    # --- Lower Main Boom Arm (Axis 2 -> Axis 3: (15, 24) up-left to (13, 10)) ---
    # Corrugated black dress-pack cable conduit running behind lower boom
    for cy_i, cx_i in ((22, 8), (20, 7), (18, 7), (16, 7), (14, 8), (12, 8)):
        c.px(cx_i, cy_i, ku_r[0])
        c.px(cx_i + 1, cy_i, ku_r[3] if cy_i % 2 == 0 else ku_r[1])

    c.thick_capsule(15.5, 24.0, 13.0, 10.0, 3.4, or_r[0], or_r[2], or_r[3], or_r[5])
    # Crisp KUKA dark recess groove on lower boom
    c.line(15, 21, 13, 13, or_r[1])

    # Shoulder rotary bearing hub (on top of boom base)
    c.ellipse(15.5, 25.0, 3.2, 3.0, st_r[3], ku_r[0])
    c.px(15, 24, st_r[6])
    c.px(16, 25, ku_r[1])

    # --- Axis-3 Elbow Knuckle, Rear Servo Motor & Upper Forearm ---
    # Rear elbow servo motor cylinder (x=4..11, y=7..12)
    c.rect(4, 7, 10, 12, ku_r[0])
    c.hline(5, 9, 8, ku_r[4])
    c.hline(5, 9, 9, ku_r[2])
    c.hline(5, 9, 10, ku_r[3])
    c.hline(5, 9, 11, ku_r[1])
    c.vline(4, 8, 11, or_r[3])  # orange servo end cap

    # High-arched black umbilical cable harness looping above forearm (x=15..29, y=2..8)
    arch_pts = [
        (15, 7), (16, 5), (18, 4), (20, 3), (22, 3),
        (24, 3), (26, 4), (28, 5), (29, 7), (30, 9),
    ]
    for ax, ay in arch_pts:
        c.px(ax, ay, ku_r[0])
        c.px(ax, ay + 1, ku_r[3] if ax % 2 == 0 else ku_r[1])
    # Silver dress-pack strap clamps
    c.vline(21, 3, 8, st_r[4])
    c.vline(27, 4, 10, st_r[4])

    # Upper forearm casting ((13, 9) -> (33, 13))
    c.thick_capsule(13.0, 9.5, 33.0, 13.0, 3.1, or_r[0], or_r[2], or_r[3], or_r[5])
    # Brand dark accent stripe along forearm side
    c.line(18, 10, 29, 12, ku_r[1])
    c.line(18, 9, 29, 11, or_r[4])

    # Elbow Axis-3 rotary bearing cap
    c.ellipse(13.0, 9.5, 3.0, 3.0, st_r[3], ku_r[0])
    c.px(12, 9, st_r[6])
    c.px(13, 10, ku_r[1])

    # --- Axes 4-5-6 Articulated In-Line Wrist & MIG Welding Torch (x=32..41, y=12..27) ---
    c.thick_capsule(33.0, 13.0, 37.5, 19.5, 2.3, ku_r[0], st_r[2], st_r[4], st_r[6])
    c.ellipse(33.0, 13.0, 2.2, 2.2, or_r[4], or_r[0])
    # Wrist pitch joint
    c.rect(36, 18, 39, 21, ku_r[1])
    c.px(37, 19, or_r[4])
    c.px(38, 19, st_r[5])
    # Swan-neck MIG welding torch & copper gas nozzle
    c.vline(37, 21, 24, st_r[4])
    c.vline(38, 21, 24, ku_r[1])
    c.vline(37, 25, 26, yl_r[4])  # brass/copper nozzle
    c.vline(38, 25, 26, or_r[3])

    # Crisp welding arc glow & sparks on workpiece!
    c.px(37, 27, wh_r[6])
    c.px(38, 27, gl_r[6])
    c.px(36, 27, gl_r[5])
    c.px(37, 28, gl_r[6])
    # Micro flying weld sparks
    c.px(34, 25, yl_r[5])
    c.px(41, 25, yl_r[5])
    c.px(43, 27, or_r[4])

    return c.to_image()


# ---------------------------------------------------------------------------
# 2. mo2k-c18-cnc-mill-machine (4x3 -> 64x48, Class A)
#    Enclosed white-and-navy industrial CNC vertical machining center with
#    illuminated sliding window, coolant nozzles, and side control panel
# ---------------------------------------------------------------------------
def gen_cnc_mill_machine() -> Image.Image:
    c = Canvas(64, 48)
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    st = R["steel"]
    ku = R["kuro"]
    gl = R["glass"]
    bl = R["blue"]
    or_r = R["orange"]
    gr = R["green"]
    yl = R["yellow"]
    rd = R["red"]

    # Ground shadow (main machine footprint + pendant drop shadow)
    c.shadow_rect(4, 44, 47, 46)
    c.shadow_rect(49, 44, 59, 45)

    # --- Main CNC Enclosure Box (x=3..47, y=5..44, Class A: 7px flat top plane) ---
    c.box34(
        3, 5, 47, 44, 7,
        out=nv[0],
        top_back=cw[3],
        top_main=cw[4],
        top_edge=wh[6],
        eave=nv[0],
        front_main=cw[4],
        front_hi=wh[5],
        front_sh=cw[2],
    )

    # Roof sheet-metal panel seams, exhaust louver, & protruding Z-axis spindle servo head
    c.vline(15, 6, 11, cw[2])
    c.vline(35, 6, 11, cw[2])
    # Left roof mist-collector grille
    c.rect(6, 7, 12, 10, st[2])
    for gy in (8, 10):
        c.hline(7, 11, gy, ku[1])

    # Protruding Z-axis spindle head tower on roof (x=20..30, y=2..10, own 3px 3/4 top cap)
    c.box34(
        20, 2, 30, 10, 3,
        out=ku[0],
        top_back=ku[3],
        top_main=ku[4],
        top_edge=st[5],
        eave=ku[0],
        front_main=nv[2],
        front_hi=nv[3],
        front_sh=nv[1],
        chamfer_top=False,
    )
    # Energy cable drag-chain looping from spindle tower onto roof
    for dx, dy in ((31, 4), (32, 4), (33, 5), (33, 6), (33, 7), (32, 8), (31, 8)):
        c.px(dx, dy, ku[1])
        c.px(dx + 1, dy, ku[3])

    # Navy upper fascia header (y=13..17)
    c.rect(4, 13, 46, 17, nv[2])
    c.hline(4, 46, 13, nv[1])
    c.hline(4, 46, 17, nv[0])
    # Crisp CNC brand badge on left & 3-color status light bar on right
    c.hline(6, 13, 15, wh[6])
    c.hline(15, 18, 15, gl[5])
    c.hline(36, 38, 15, gr[5])
    c.hline(39, 41, 15, yl[4])
    c.hline(42, 44, 15, rd[3])

    # Twin sliding doors (y=18..37) with center rubber seal & handles
    c.vline(25, 18, 37, ku[1])
    c.vline(24, 18, 37, cw[5])
    c.vline(26, 18, 37, cw[2])

    # --- Large Illuminated Safety-Glass Work Window (x=8..42, y=19..34) ---
    # Left window leaf (x=8..23) & right window leaf (x=27..42) or wide unified twin-pane window
    for wx0, wx1 in ((8, 22), (28, 42)):
        c.rect(wx0, 19, wx1, 33, ku[1])
        c.rect(wx0 + 1, 20, wx1 - 1, 32, gl[3])
        # Bright internal LED work-light bar at top of chamber
        c.hline(wx0 + 1, wx1 - 1, 20, wh[6])
        c.hline(wx0 + 1, wx1 - 1, 21, gl[5])
        # T-slot steel machining table visible along bottom of window
        c.hline(wx0 + 1, wx1 - 1, 31, st[4])
        c.hline(wx0 + 1, wx1 - 1, 32, st[2])
        # Diagonal glass specular sheen
        c.line(wx0 + 2, 23, wx0 + 4, 21, gl[6])

    # Ergonomic vertical black door handles flanking center seal
    c.vline(23, 23, 30, ku[0])
    c.vline(27, 23, 30, ku[0])

    # Inside Left Window Pane: Secondary ATC tool carousel drum & coolant spray
    c.rect(10, 22, 14, 26, st[2])
    c.hline(10, 14, 23, or_r[4])  # toolholder tapers in magazine
    c.vline(11, 26, 28, st[5])
    c.vline(13, 26, 28, st[5])
    # Machined block + vise part on left side & articulated coolant nozzle
    c.line(16, 22, 19, 25, bl[4])
    c.px(19, 25, or_r[4])  # Loc-Line orange nozzle tip
    c.line(19, 26, 21, 29, gl[6])  # bright coolant jet
    c.rect(16, 29, 21, 30, st[5])

    # Inside Right Window Pane: Active CNC Spindle Head, Endmill, Vise & Coolant Jet!
    c.rect(32, 21, 36, 25, st[2])
    c.vline(33, 21, 25, st[5])
    c.vline(34, 25, 28, st[6])  # spinning carbide endmill
    # Articulated blue/orange Loc-Line coolant hose spraying cutter
    c.line(39, 22, 37, 25, bl[4])
    c.px(37, 25, or_r[4])
    c.px(36, 26, wh[6])
    c.px(35, 27, gl[6])
    c.px(33, 28, wh[6])  # cutting mist splash!
    # Precision machinist vise & aluminum workpiece
    c.rect(31, 29, 38, 30, bl[2])
    c.hline(32, 36, 28, wh[5])

    # Lower Navy Base Skirt & Chip Sump Grate (y=38..43)
    c.rect(4, 38, 46, 43, nv[1])
    c.hline(4, 46, 38, nv[3])
    c.rect(11, 40, 39, 42, ku[1])
    for gx in range(13, 39, 3):
        c.vline(gx, 40, 42, st[3])

    # Heavy leveling feet under main cabinet
    for fx in (5, 24, 42):
        c.rect(fx, 44, fx + 3, 45, ku[1])
        c.hline(fx, fx + 3, 44, st[4])

    # --- Cantilevered Swivel CNC Operator Control Pendant (x=49..60, y=11..36, Class A: 5px top) ---
    # Heavy articulated steel swivel arm mounting pendant to main CNC frame
    c.rect(47, 23, 49, 26, ku[0])
    c.hline(47, 49, 24, st[4])
    c.hline(47, 49, 25, st[2])
    c.rect(47, 33, 54, 36, ku[0])
    c.hline(47, 53, 34, st[4])
    c.hline(47, 53, 35, st[2])

    c.box34(
        49, 11, 60, 35, 5,
        out=nv[0],
        top_back=nv[2],
        top_main=nv[3],
        top_edge=cw[5],
        eave=nv[0],
        front_main=cw[3],
        front_hi=cw[5],
        front_sh=cw[2],
    )
    # Glowing CNC G-code LCD Monitor (x=51..58, y=18..24)
    c.rect(51, 18, 58, 24, ku[0])
    c.hline(52, 57, 19, gl[5])  # X/Y/Z axis header
    c.hline(52, 55, 21, gr[5])  # green coordinate readout
    c.hline(52, 56, 22, gl[6])
    c.px(56, 21, yl[4])
    c.px(57, 22, gr[4])

    # Membrane CNC keypad grid (y=26..29)
    c.rect(51, 26, 58, 29, st[2])
    for kx in (52, 54, 56, 57):
        c.px(kx, 27, cw[5])
        c.px(kx, 28, yl[4] if kx == 56 else st[5])

    # Operator jog shelf: MPG silver handwheel + green cycle-start + red E-stop (y=31..33)
    c.hline(50, 59, 30, cw[5])
    c.rect(51, 31, 53, 33, st[5])  # MPG encoder dial
    c.px(52, 32, st[2])
    c.px(55, 32, gr[4])  # green start
    c.rect(56, 31, 58, 33, yl[4])  # yellow E-stop collar
    c.px(57, 32, rd[4])  # red mushroom E-stop

    return c.to_image()


# ---------------------------------------------------------------------------
# 3. mo2k-c18-plc-control-cab (2x3 -> 32x48, Class A)
#    Light-grey industrial steel electrical PLC control cabinet crowned with
#    a red/amber/green tower stack-light and analog gauges
# ---------------------------------------------------------------------------
def gen_plc_control_cab() -> Image.Image:
    c = Canvas(32, 48)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    rd = R["red"]
    yl = R["yellow"]
    or_r = R["orange"]
    gr = R["green"]
    gl = R["glass"]
    bl = R["blue"]

    # Ground shadow
    c.shadow_rect(5, 45, 29, 46)

    # --- Main Industrial Steel PLC Enclosure (x=4..27, y=10..45, Class A: 6px flat top) ---
    c.box34(
        4, 10, 27, 43, 6,
        out=st[1],
        top_back=cw[3],
        top_main=cw[4],
        top_edge=wh[6],
        eave=st[2],
        front_main=cw[3],
        front_hi=cw[5],
        front_sh=st[4],
    )
    # Dark heavy plinth toe-kick base (y=43..45)
    c.rect(4, 43, 27, 45, ku[0])
    c.hline(5, 26, 43, ku[2])
    c.hline(5, 26, 44, ku[1])
    c.px(6, 44, st[4])
    c.px(25, 44, st[4])

    # Roof details: exhaust fan louver & cable gland
    c.rect(6, 12, 11, 14, st[3])
    c.hline(7, 10, 13, st[1])
    c.rect(21, 12, 24, 14, st[3])
    c.px(22, 12, st[5])

    # --- Red / Amber / Green Tower Stack-Light Mounted on Cabinet Roof (x=13..18, y=1..13) ---
    # Roof mounting flange + cast shadow on roof
    c.hline(16, 19, 13, cw[2])
    c.rect(13, 12, 18, 13, st[2])
    c.hline(14, 17, 12, st[5])
    # Chrome stem
    c.vline(15, 9, 11, st[5])
    c.vline(16, 9, 11, st[3])
    # Stack-light cylinder outline
    c.rect(13, 1, 18, 9, ku[0])
    # Dark cap (y=1..2)
    c.hline(14, 17, 1, ku[3])
    c.hline(14, 17, 2, ku[2])
    # Glowing RED tier (y=3..4)
    c.hline(14, 17, 3, rd[4])
    c.hline(14, 17, 4, rd[3])
    c.px(15, 3, rd[5])
    # Glowing AMBER tier (y=5..6)
    c.hline(14, 17, 5, yl[4])
    c.hline(14, 17, 6, or_r[3])
    c.px(15, 5, yl[5])
    # Glowing GREEN tier (y=7..8)
    c.hline(14, 17, 7, gr[4])
    c.hline(14, 17, 8, gr[3])
    c.px(15, 7, gr[5])

    # --- Front Cabinet Door Gasket & Instrumentation (x=6..25, y=18..41) ---
    c.frame(6, 18, 25, 41, st[3])
    # Left door hinges
    c.px(5, 21, ku[1])
    c.px(5, 37, ku[1])

    # Twin round analog volt / amp gauges (x=7..11 and x=13..17, y=19..23)
    for gx in (7, 13):
        c.rect(gx, 19, gx + 4, 23, st[2])
        c.px(gx, 19, cw[3])
        c.px(gx + 4, 19, cw[3])
        c.px(gx, 23, cw[3])
        c.px(gx + 4, 23, cw[3])
        c.rect(gx + 1, 20, gx + 3, 22, wh[6])
        c.px(gx + 2, 21, ku[1])
        c.px(gx + 3, 20, rd[3])  # gauge needle

    # Yellow High-Voltage Warning Triangle Plaque (x=19..23, y=19..23)
    c.px(21, 19, yl[4])
    c.hline(20, 22, 20, yl[4])
    c.hline(20, 22, 21, yl[4])
    c.hline(19, 23, 22, yl[4])
    c.px(21, 20, ku[0])
    c.px(21, 21, ku[0])

    # Recessed PLC HMI Diagnostic Display (x=8..18, y=25..30)
    c.rect(8, 25, 18, 30, ku[0])
    c.hline(9, 17, 26, gl[4])
    c.px(9, 28, gr[5])
    c.px(11, 28, gr[5])
    c.px(13, 28, gr[4])
    c.px(15, 28, yl[4])
    c.hline(9, 14, 29, gl[5])

    # Main Rotary Disconnect Switch (OSHA red-on-yellow, x=20..23, y=26..29)
    c.rect(20, 26, 23, 29, yl[4])
    c.px(21, 27, rd[4])
    c.px(22, 28, rd[3])

    # Illuminated Pushbutton & Selector Row (y=32..33)
    c.px(8, 32, gr[4])
    c.px(10, 32, rd[4])
    c.px(12, 32, bl[4])
    c.px(14, 32, yl[4])
    c.px(16, 32, ku[1])

    # Vertical Swing-Handle Cam Latch (x=23, y=33..37)
    c.vline(23, 33, 37, ku[1])
    c.px(23, 34, st[5])

    # Stamped Cooling Louver Vents (x=8..20, y=35..39)
    for ly in (35, 37, 39):
        c.hline(8, 20, ly, st[2])
        c.hline(8, 20, ly + 1, cw[5])

    return c.to_image()


# ---------------------------------------------------------------------------
# 4. mo2k-c18-assembly-belt-ln (4x2 -> 64x32, Class A)
#    Clean factory automated green-belt electronics assembly conveyor carrying
#    green PCB circuit boards under an inspection camera hood
# ---------------------------------------------------------------------------
def gen_assembly_belt_ln() -> Image.Image:
    c = Canvas(64, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    ku = R["kuro"]
    md = R["midori"]
    gr = R["green"]
    yl = R["yellow"]
    or_r = R["orange"]
    rd = R["red"]
    gl = R["glass"]

    # Ground shadow along length of conveyor
    c.shadow_rect(3, 29, 61, 30)

    # --- Underframe Support Legs & Inverter Drive Box (y=22..29) ---
    for lx in (6, 30, 54):
        # Darker rear offset leg (Class A/C depth cue)
        c.rect(lx + 2, 22, lx + 3, 26, st[1])
        # Front extruded aluminum leg + leveling pad
        c.rect(lx, 22, lx + 2, 28, st[3])
        c.vline(lx, 22, 28, st[4])
        c.hline(lx - 1, lx + 3, 29, ku[1])
    # Horizontal lower stretcher rail
    c.hline(8, 54, 26, st[2])

    # Under-slung VFD motor controller box (x=12..20, y=22..27)
    c.rect(12, 22, 20, 27, nv[0])
    c.rect(13, 23, 19, 26, nv[2])
    c.px(14, 24, gr[5])  # run status LED
    c.px(16, 24, yl[4])
    c.hline(17, 18, 25, st[4])

    # --- Conveyor Bed & Extruded Aluminum Side Rails (x=1..62, y=9..22, Class A: 8px belt top) ---
    # End drive drum rollers
    for rx in (1, 60):
        c.rect(rx, 11, rx + 2, 21, ku[1])
        c.vline(rx + 1, 12, 20, st[4])
        c.px(rx + 1, 15, st[6])

    # Rear aluminum guide rail (y=9..10)
    c.hline(3, 60, 9, st[2])
    c.hline(3, 60, 10, st[5])

    # 8px deep 3/4 ESD Matte-Green Conveyor Belt Top Plane (x=3..60, y=11..18)
    for y in range(11, 19):
        base = md[3] if y < 14 else (md[2] if y < 17 else md[1])
        c.hline(3, 60, y, base)
    # Subtle belt tracking ribs
    for bx in range(5, 60, 6):
        c.vline(bx, 11, 18, md[1])

    # --- Three Precision Green PCB Circuit Boards Riding the Belt ---
    for px0 in (6, 26, 46):
        px1 = px0 + 11
        # Board drop shadow on belt
        c.hline(px0 + 1, px1, 17, md[0])
        # Emerald solder-mask PCB substrate (12x5 px, y=12..16)
        c.rect(px0, 12, px1, 16, gr[2])
        c.hline(px0, px1 - 1, 12, gr[4])
        c.rect(px0 + 1, 13, px1 - 1, 15, gr[3])
        # Gold edge-connector fingers on right edge
        c.vline(px1, 13, 15, yl[4])
        c.px(px1, 13, yl[5])
        # Central dark QFP microchip + silver pins
        c.rect(px0 + 4, 13, px0 + 6, 15, ku[0])
        c.px(px0 + 5, 13, ku[2])
        c.px(px0 + 3, 14, st[5])
        c.px(px0 + 7, 14, st[5])
        # SMD capacitors & copper traces
        c.px(px0 + 2, 13, yl[4])
        c.px(px0 + 2, 15, wh[5])
        c.px(px0 + 9, 13, or_r[4])
        c.px(px0 + 8, 15, gr[5])

    # Front extruded aluminum guide rail (y=19..22)
    c.hline(3, 60, 19, st[6])  # crisp 1px front bevel edge
    c.hline(3, 60, 20, st[4])
    c.hline(3, 60, 21, st[2])  # T-slot channel shadow
    c.hline(3, 60, 22, st[4])
    # Optical board-presence sensors & E-stop on front rail
    c.rect(19, 19, 20, 21, ku[1])
    c.px(19, 19, gr[5])
    c.rect(42, 19, 43, 21, ku[1])
    c.px(42, 19, gr[5])
    c.rect(56, 19, 58, 21, yl[4])
    c.px(57, 20, rd[4])

    # --- Overhead AOI Inspection Camera Hood Bridging Center PCB (x=23..40, y=1..20, Class A) ---
    # Rear hood support uprights anchored to rear rail
    c.vline(24, 7, 10, st[2])
    c.vline(39, 7, 10, st[2])

    # Overhead AOI camera lens barrel & non-occluding cyan laser inspection crosshair on PCB #2
    c.rect(30, 11, 33, 12, ku[1])
    c.hline(31, 32, 12, gl[6])  # glowing telecentric lens ring
    c.px(29, 13, gl[6])
    c.px(34, 13, gl[6])
    c.px(29, 15, gl[6])
    c.px(34, 15, gl[6])
    c.px(31, 14, wh[6])  # laser reticle dot right on IC chip!

    # Hood upper gantry box (x=23..40, y=2..11, 5px 3/4 roof plane y=2..6)
    c.box34(
        23, 2, 40, 11, 4,
        out=nv[0],
        top_back=cw[3],
        top_main=cw[5],
        top_edge=wh[6],
        eave=nv[1],
        front_main=cw[4],
        front_hi=wh[5],
        front_sh=cw[2],
    )
    # Top status dome beacon & camera coax port on hood roof
    c.rect(31, 0, 32, 2, gr[3])
    c.px(31, 0, gr[5])
    c.rect(26, 3, 28, 4, ku[2])
    c.px(27, 3, st[5])

    # Hood front fascia details (y=8..10): navy accent band, mini AOI preview screen & PASS LEDs
    c.hline(24, 39, 8, nv[2])
    c.rect(25, 8, 30, 10, ku[0])
    c.hline(26, 29, 9, gl[5])
    c.px(27, 9, gr[5])
    c.px(35, 9, gr[5])
    c.px(37, 9, gl[5])

    # Front hood support pillars bolted to front conveyor rail (x=23..24 and x=39..40, y=11..20)
    c.rect(23, 11, 24, 20, nv[0])
    c.vline(24, 11, 19, cw[4])
    c.rect(39, 11, 40, 20, nv[0])
    c.vline(39, 11, 19, cw[3])

    return c.to_image()


# ---------------------------------------------------------------------------
# 5. mo2k-c18-hydraulic-press (3x3 -> 48x48, Class A)
#    Heavy industrial teal-blue steel C-frame hydraulic stamping press
#    machine with twin safety light curtains and red stop buttons
# ---------------------------------------------------------------------------
def gen_hydraulic_press() -> Image.Image:
    c = Canvas(48, 48)
    tl = R["teal"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    or_r = R["orange"]
    gr = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Ground shadow
    c.shadow_rect(6, 45, 43, 46)

    # --- Deep C-Frame Throat & Heavy Side Columns (x=8..39, y=16..29) ---
    c.rect(8, 16, 39, 29, tl[0])
    c.rect(12, 17, 35, 28, ku[0])  # deep recessed throat shadow
    c.rect(14, 18, 33, 27, ku[1])

    # --- Upper Hydraulic Powerhead Crown (x=8..39, y=3..17, Class A: 6px top plane) ---
    c.box34(
        8, 3, 39, 17, 5,
        out=tl[0],
        top_back=tl[2],
        top_main=tl[3],
        top_edge=tl[5],
        eave=tl[1],
        front_main=tl[2],
        front_hi=tl[3],
        front_sh=tl[1],
    )
    # Top hydraulic manifold & motor cap protruding from crown roof (x=18..29, y=1..6)
    c.rect(18, 1, 29, 6, ku[0])
    c.hline(19, 28, 2, st[5])
    c.hline(19, 28, 3, st[4])
    c.hline(19, 28, 4, ku[2])
    c.hline(19, 28, 5, ku[1])
    # Hydraulic oil return pipes on roof
    c.hline(12, 17, 5, st[4])
    c.hline(30, 35, 5, st[4])

    # Crown front details: round hydraulic tonnage gauge + rating nameplate + rivets
    c.rect(11, 11, 15, 15, st[1])
    c.rect(12, 12, 14, 14, wh[6])
    c.px(13, 13, ku[1])
    c.px(14, 12, rd[4])  # pressure needle
    # Tonnage plaque ("150T" style bar)
    c.rect(29, 11, 36, 14, ku[0])
    c.hline(30, 35, 12, yl[4])
    c.hline(30, 33, 13, wh[5])

    # --- Central Hydraulic Ram Cylinder, Polished Piston & Stamping Dies ---
    # Heavy cylinder gland collar under crown
    c.rect(19, 16, 28, 19, tl[1])
    c.hline(20, 27, 17, tl[3])
    # Gleaming chrome hydraulic piston shaft (x=22..25, y=19..22)
    c.vline(22, 19, 22, st[3])
    c.vline(23, 19, 22, wh[6])
    c.vline(24, 19, 22, st[5])
    c.vline(25, 19, 22, st[2])
    # Upper & lower machined stamping dies + golden brass stamped part!
    c.rect(17, 22, 30, 24, st[2])
    c.hline(18, 29, 23, st[5])
    # Freshly stamped brass/copper workpiece between dies
    c.hline(20, 27, 25, yl[5])
    c.px(19, 25, or_r[4])
    c.px(28, 25, or_r[4])
    # Lower die block
    c.rect(17, 26, 30, 28, st[1])
    c.hline(18, 29, 26, st[4])

    # --- Twin OSHA Safety-Yellow Optical Light Curtains (x=9..12 and x=35..38, y=17..28) ---
    for lx in (9, 35):
        c.rect(lx, 17, lx + 3, 28, ku[0])
        c.vline(lx + 1, 18, 27, yl[5] if lx == 9 else yl[4])
        c.vline(lx + 2, 18, 27, yl[3] if lx == 9 else yl[4])
        # Optical emitter slit & alignment LEDs
        col_slit = lx + 2 if lx == 9 else lx + 1
        c.vline(col_slit, 19, 26, ku[0])
        c.px(col_slit, 19, gr[5])
        c.px(col_slit, 22, rd[4])
        c.px(col_slit, 25, rd[4])

    # --- Lower Machined Steel Bolster Bed (5px deep 3/4 top plane, x=6..41, y=28..32) ---
    c.rect(6, 28, 41, 33, st[1])
    c.hline(7, 40, 28, st[4])
    c.hline(7, 40, 29, st[5])
    c.hline(7, 40, 30, st[4])  # T-slot line
    c.hline(7, 40, 31, st[5])
    c.hline(7, 40, 32, wh[5])  # crisp 1px front machined edge

    # --- Two-Hand Operator Control Bar with Red Mushroom Stop Buttons (y=33..35) ---
    c.rect(7, 33, 40, 35, ku[1])
    c.hline(8, 39, 34, st[3])
    # Left palm button, central RED Emergency Stop button, right palm button
    for bx, is_estop in ((11, True), (16, False), (23, True), (31, False), (35, True)):
        if is_estop:
            c.rect(bx, 33, bx + 2, 35, yl[4])
            c.px(bx + 1, 34, rd[4])
            c.px(bx + 1, 33, rd[5])
        else:
            c.rect(bx, 33, bx + 1, 34, gr[4])

    # --- Heavy Teal-Blue Base Pedestal & Bolted Flanges (x=8..39, y=36..45) ---
    c.rect(8, 36, 39, 44, tl[0])
    c.rect(9, 36, 38, 43, tl[2])
    c.vline(9, 36, 43, tl[3])
    c.vline(38, 36, 43, tl[1])
    # Recessed reservoir inspection hatch & hydraulic oil level sight-glass
    c.frame(14, 38, 30, 42, tl[1])
    c.px(15, 39, cw[4])
    c.px(29, 39, cw[4])
    c.rect(33, 38, 35, 42, ku[0])
    c.vline(34, 39, 41, yl[4])  # oil level sight gauge
    c.px(34, 39, cw[5])

    # Flared floor mounting feet
    for fx0, fx1 in ((6, 13), (34, 41)):
        c.rect(fx0, 43, fx1, 45, tl[0])
        c.hline(fx0 + 1, fx1 - 1, 43, tl[3])
        c.hline(fx0 + 1, fx1 - 1, 44, tl[1])
        c.px(fx0 + 2, 44, st[5])
        c.px(fx1 - 2, 44, st[5])

    return c.to_image()


# ---------------------------------------------------------------------------
# 6. mo2k-c18-welding-booth-sp (3x2 -> 48x32, Class A)
#    Industrial steel welding table cluttered with clamps, MIG welder unit,
#    welding helmet, and translucent green safety curtain screen
# ---------------------------------------------------------------------------
def gen_welding_booth_sp() -> Image.Image:
    c = Canvas(48, 32)
    st = R["steel"]
    ku = R["kuro"]
    gr = R["green"]
    tl = R["teal"]
    or_r = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    nv = R["navy"]

    # Ground shadows
    c.shadow_rect(3, 25, 31, 26)
    c.shadow_rect(5, 29, 46, 30)

    # --- Rear Translucent Green Welding Safety Curtain Screen (x=2..30, y=1..25) ---
    # Galvanized tubular steel frame
    c.hline(3, 29, 1, st[5])
    c.hline(3, 29, 2, st[2])
    c.vline(2, 2, 25, st[3])
    c.vline(3, 2, 25, st[5])
    c.vline(29, 2, 24, st[4])
    c.vline(30, 2, 24, st[2])
    c.hline(1, 5, 25, st[3])  # left stabilizer foot

    # Hanging pleated emerald-green UV safety vinyl strips (x=4..28, y=3..22)
    for x in range(4, 29):
        strip_mod = (x - 4) % 4
        for y in range(3, 23):
            if strip_mod == 0:
                col = gr[1]
            elif strip_mod == 1:
                col = gr[4] if y < 9 else gr[3]
            elif strip_mod == 2:
                col = gr[3] if y < 14 else gr[2]
            else:
                col = gr[2]
            # Subtle translucent backlit sheen in center of curtain
            if 11 <= x <= 20 and 6 <= y <= 10 and strip_mod in (1, 2):
                col = gr[5] if (x == 14 and y == 7) else gr[4]
            c.px(x, y, col)
        # Curtain grommet hooks along top bar
        if strip_mod == 1:
            c.px(x, 2, st[6])
    c.hline(4, 28, 22, gr[0])

    # --- Foreground Heavy Steel Fixture Welding Table (x=5..32, y=11..29, Class A: 6px top) ---
    # Back offset table legs (y=19..26) + lower shelf bar
    c.rect(8, 19, 9, 26, st[1])
    c.rect(27, 19, 28, 26, st[1])
    c.hline(7, 30, 25, st[2])
    c.hline(7, 30, 26, st[1])

    # Front square steel legs (y=19..29)
    c.rect(5, 19, 7, 29, st[1])
    c.vline(6, 19, 28, st[4])
    c.rect(30, 19, 32, 29, st[1])
    c.vline(31, 19, 28, st[4])

    # Table top slab + apron (x=4..33, y=11..19, 6px deep 3/4 perforated steel top y=11..16)
    c.box34(
        4, 11, 33, 19, 5,
        out=st[0],
        top_back=st[3],
        top_main=st[4],
        top_edge=st[6],
        eave=st[1],
        front_main=st[2],
        front_hi=st[3],
        front_sh=st[1],
        chamfer_top=False,
    )
    # Acorn fixture-hole grid pattern across 3/4 tabletop
    for gy in (13, 15):
        for gx in range(7, 32, 3):
            c.px(gx, gy, st[1])

    # --- Tabletop Props: Clamped Steel Plates, Orange C-Clamps & Welding Helmet ---
    # Two steel plates butt-welded together (x=8..18, y=12..15)
    c.rect(8, 12, 18, 15, st[5])
    c.hline(8, 18, 12, wh[5])
    c.vline(13, 12, 15, tl[4])  # bluish heat-affected weld bead!
    # Twin vivid safety-orange C-clamps gripping the plates
    for cx in (8, 16):
        c.vline(cx, 9, 13, or_r[4])
        c.hline(cx, cx + 2, 9, or_r[5])
        c.vline(cx + 2, 10, 12, st[5])  # threaded clamp screw

    # Auto-darkening Welding Helmet resting on right side of table (x=21..27, y=8..14)
    c.rect(21, 9, 27, 14, ku[0])
    c.rect(22, 8, 26, 13, ku[2])
    c.hline(22, 25, 8, nv[4])  # crown highlight
    # Reflective cyan-blue auto-darkening visor lens
    c.rect(22, 10, 26, 12, gl[1])
    c.hline(23, 25, 11, gl[5])
    c.px(23, 10, wh[6])
    # Yellow leather welding glove beside helmet
    c.rect(28, 13, 31, 15, yl[4])
    c.px(29, 13, yl[5])

    # --- Right-Side Shielding Argon Gas Cylinder & MIG Welder Unit (x=34..46, y=4..29) ---
    # Tall dark-teal Argon gas bottle at rear-right (x=41..45, y=4..27)
    c.rect(41, 7, 45, 27, tl[0])
    c.vline(42, 7, 26, tl[3])
    c.vline(43, 7, 26, tl[2])
    c.vline(44, 7, 26, tl[1])
    # Rounded bottle shoulder + brass regulator & tiny white dial
    c.hline(42, 44, 6, tl[3])
    c.px(43, 5, yl[4])
    c.px(43, 4, st[5])
    c.px(41, 4, wh[6])  # regulator pressure gauge
    c.px(42, 4, rd[4])

    # Compact crimson-and-charcoal MIG Welder Box (x=34..43, y=14..28, Class A: 4px 3/4 top)
    c.box34(
        34, 14, 43, 28, 4,
        out=ku[0],
        top_back=rd[2],
        top_main=rd[3],
        top_edge=rd[5],
        eave=ku[0],
        front_main=ku[2],
        front_hi=rd[3],
        front_sh=ku[1],
        chamfer_top=False,
    )
    # Top black carry handle on welder
    c.hline(37, 40, 13, ku[1])
    c.px(37, 14, ku[1])
    c.px(40, 14, ku[1])
    # MIG front panel: digital amp LED, twin silver voltage/wire-feed dials, louver vents
    c.hline(36, 39, 20, rd[4])
    c.px(41, 20, gr[5])
    c.px(36, 22, st[5])
    c.px(39, 22, st[5])
    c.hline(36, 41, 24, ku[0])
    c.hline(36, 41, 26, ku[0])
    # Wheels under welder cart
    c.rect(35, 28, 36, 29, ku[1])
    c.rect(41, 28, 42, 29, ku[1])

    # Coiled black MIG welding torch lead snaking from welder front onto table
    for tx, ty in ((34, 23), (33, 23), (32, 22), (31, 20), (30, 18), (28, 16), (26, 15), (20, 14), (19, 13)):
        c.px(tx, ty, ku[0])
    c.px(18, 13, yl[4])  # brass MIG torch tip near plate

    return c.to_image()


# ---------------------------------------------------------------------------
# 7. mo2k-c18-air-compressor-i (3x2 -> 48x32, Class A)
#    Horizontal royal-blue industrial pressurized air-compressor tank topped
#    with twin cast-iron piston pumps, pressure dial, and coiled hose
# ---------------------------------------------------------------------------
def gen_air_compressor_i() -> Image.Image:
    c = Canvas(48, 32)
    bl = R["blue"]
    st = R["steel"]
    ku = R["kuro"]
    or_r = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]

    # Ground shadow
    c.shadow_ellipse(4, 27, 45, 30)

    # --- Welded Saddle Legs & Rubber Vibration Feet (y=25..29) ---
    for lx in (9, 31):
        c.rect(lx, 25, lx + 4, 28, bl[0])
        c.hline(lx + 1, lx + 3, 26, bl[3])
        c.hline(lx + 1, lx + 3, 27, bl[1])
        c.hline(lx - 1, lx + 5, 29, ku[1])  # rubber vibration pad
        c.px(lx, 28, st[5])
        c.px(lx + 4, 28, st[5])
    # Brass condensate drain valve under tank belly
    c.px(22, 26, yl[4])
    c.px(22, 27, yl[3])

    # --- Horizontal Royal-Blue Cylindrical Pressure Tank (x=3..40, y=13..25) ---
    for y in range(13, 26):
        # Hemispherical dished end-caps taper at top/bottom rows
        dy = abs(y - 19.0)
        inset = 0
        if dy >= 5.5:
            inset = 4
        elif dy >= 4.5:
            inset = 2
        elif dy >= 3.2:
            inset = 1
        x0 = 3 + inset
        x1 = 40 - inset

        if y == 13 or y == 25:
            col = bl[0]
        elif y in (14, 15):
            col = bl[4]  # broad 3/4 top surface of cylinder
        elif y in (16, 17):
            col = bl[5]  # gleaming enamel top-front specular ridge
        elif y in (18, 19, 20):
            col = bl[3]  # rich royal-blue front belly
        elif y in (21, 22):
            col = bl[2]
        else:
            col = bl[1]

        c.hline(x0, x1, y, col)
        c.px(x0, y, bl[0])
        c.px(x1, y, bl[0])

    # Vertical dished-head weld seam bands
    for wx in (8, 35):
        c.vline(wx, 14, 24, bl[2])
        c.vline(wx + 1, 15, 23, bl[4])
        c.px(wx + 1, 16, wh[5])

    # Crisp industrial pressure-vessel nameplate & safety decal on front belly
    c.rect(17, 18, 26, 21, bl[1])
    c.rect(18, 19, 25, 20, wh[5])
    c.px(19, 19, rd[4])
    c.px(20, 19, yl[4])

    # --- Top Welded Saddle Platform (x=9..33, y=11..13, 3/4 plate) ---
    c.rect(9, 11, 33, 13, bl[0])
    c.hline(10, 32, 11, bl[4])
    c.hline(10, 32, 12, bl[3])

    # --- Left: Electric Drive Motor & Slotted Belt-Guard Cage (x=6..18, y=5..11) ---
    c.rect(6, 5, 18, 11, ku[0])
    c.hline(7, 17, 5, ku[3])
    c.rect(7, 6, 17, 10, ku[2])
    # Slotted belt-guard grille revealing flywheel & motor pulley
    for gx in (8, 10, 12, 14, 16):
        c.vline(gx, 7, 9, st[4] if gx in (8, 10) else ku[0])
    c.px(9, 8, st[6])  # flywheel hub

    # --- Center: Twin Finned Cast-Iron V-Piston Pumps (x=19..31, y=2..11) ---
    for px0, top_y in ((19, 3), (26, 2)):
        px1 = px0 + 5
        c.rect(px0, top_y, px1, 11, st[0])
        # Shiny aluminum 3/4 cylinder head cap (3px top)
        c.hline(px0 + 1, px1 - 1, top_y, st[6])
        c.hline(px0 + 1, px1 - 1, top_y + 1, st[5])
        # Horizontal cast-iron cooling fins
        for fy in range(top_y + 2, 11):
            c.hline(px0 + 1, px1 - 1, fy, st[4] if fy % 2 == 0 else st[1])
        # Black circular air intake filter canister on side
        c.rect(px0 - 1, top_y + 2, px0, top_y + 4, ku[1])

    # Finned copper high-pressure discharge tube curving from heads into tank check valve!
    for cx, cy in ((24, 4), (25, 4), (31, 4), (32, 5), (33, 6), (33, 8), (33, 10), (33, 12)):
        c.px(cx, cy, or_r[4])
    c.px(32, 4, or_r[5])
    c.rect(32, 11, 34, 13, yl[4])  # brass check valve

    # --- Right-Top: Pressure Regulator Manifold & Round Dial Gauge (x=34..39, y=5..12) ---
    c.vline(36, 9, 13, yl[3])
    c.rect(34, 5, 38, 9, st[1])
    c.rect(35, 6, 37, 8, wh[6])
    c.px(36, 7, ku[1])
    c.px(37, 6, rd[4])  # red PSI needle
    c.px(39, 8, rd[4])  # red safety relief valve knob

    # --- Coiled Safety-Orange Pneumatic Air Hose Hanging on Right Bracket (x=38..46, y=14..27) ---
    c.rect(39, 15, 42, 16, st[4])  # hose hanger bracket
    # Multi-loop coiled orange air hose
    for loop_x in (39, 41, 43):
        c.ellipse(loop_x + 0.5, 21.0, 2.2, 5.2, or_r[4], or_r[1])
    # Crisp individual hose coil highlights
    for hx in (39, 41, 43):
        c.vline(hx, 17, 24, or_r[4])
        c.px(hx, 16, yl[4])
        c.px(hx, 25, or_r[2])
        c.vline(hx + 1, 18, 23, or_r[2])
    # Brass quick-coupler air gun nozzle at hose end
    c.px(45, 24, or_r[3])
    c.px(45, 25, yl[4])
    c.px(45, 26, st[5])

    return c.to_image()


# ---------------------------------------------------------------------------
# 8. mo2k-c18-factory-kpi-brd (4x2 -> 64x32, Class B)
#    Industrial green-and-white factory safety board displaying glowing LED
#    'SAFE DAYS: 365' and production target counters
# ---------------------------------------------------------------------------
def gen_factory_kpi_brd() -> Image.Image:
    c = Canvas(64, 32)
    gr = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    or_r = R["orange"]
    gl = R["glass"]
    rd = R["red"]

    # Ground shadows under twin pedestals + connecting shadow bar
    c.shadow_rect(7, 29, 57, 30)

    # --- Twin Heavy Steel Support Posts & Stepped 3/4 Floor Base Plates (y=24..30) ---
    for px0 in (11, 48):
        # Vertical H-column post
        c.rect(px0, 24, px0 + 4, 27, ku[0])
        c.vline(px0 + 1, 24, 27, st[4])
        c.vline(px0 + 2, 24, 27, st[5])
        c.vline(px0 + 3, 24, 27, st[2])
        # Stepped 3/4 pedestal base plate (4px physical foot depth!)
        bx0, bx1 = px0 - 3, px0 + 7
        c.rect(bx0, 27, bx1, 30, ku[0])
        c.hline(bx0 + 1, bx1 - 1, 27, st[5])
        c.hline(bx0 + 1, bx1 - 1, 28, st[4])
        c.hline(bx0 + 1, bx1 - 1, 29, st[2])
        c.px(bx0 + 2, 28, wh[6])  # anchor bolts
        c.px(bx1 - 2, 28, wh[6])

    # --- Slim Class B Electronic Safety & KPI Display Cabinet (x=3..60, y=3..25) ---
    # Slim 2px 3/4 angled top weather hood + 1px front specular bezel (authentic Class B!)
    c.rect(3, 3, 60, 25, gr[0])
    c.px(3, 3, CLEAR)
    c.px(60, 3, CLEAR)
    c.hline(4, 59, 3, gr[3])
    c.hline(4, 59, 4, gr[4])
    c.hline(4, 59, 5, gr[5])  # 1px slim front lip

    # Green-and-white industrial safety frame (y=6..24)
    c.rect(4, 6, 59, 24, gr[2])
    c.rect(5, 6, 58, 23, wh[5])
    c.hline(5, 58, 6, wh[6])
    # Green safety header stripe along y=7
    c.hline(6, 57, 7, gr[3])
    c.hline(14, 26, 7, wh[6])
    c.hline(37, 49, 7, wh[6])

    # Top-Center Safety Cross Crest Plaque (x=28..34, y=0..6: 5x5 white square with crisp 3x3 '+' cross)
    c.rect(28, 0, 34, 6, gr[0])
    c.px(28, 0, CLEAR)
    c.px(34, 0, CLEAR)
    c.rect(29, 1, 33, 5, wh[6])
    c.hline(30, 32, 3, gr[3])
    c.vline(31, 2, 4, gr[3])

    # --- Upper Main LED Matrix Banner: "SAFE DAYS:365" (x=6..57, y=8..15) ---
    c.rect(6, 8, 57, 15, ku[0])
    c.hline(6, 57, 15, cw[3])  # clean white/silver middle divider bezel
    # Draw crisp 1x readable 3x5 LED characters!
    # "SAFE" (x=8..22) + "DAYS" (x=25..39) + ":" (x=41) + "365" (x=43..54)
    c.draw_text_3x5(8, 9, "SAFE", gr[4], gr[5])
    c.draw_text_3x5(25, 9, "DAYS", gr[4], gr[5])
    c.draw_text_3x5(41, 9, ":", gr[3])
    c.draw_text_3x5(43, 9, "365", yl[4], yl[5])

    # --- Lower Split Production Target & Actual Output LED Counters (y=16..22) ---
    # Left Counter: TARGET = "1200" (x=6..28, y=16..22)
    c.rect(6, 16, 28, 22, ku[0])
    # Green "GOAL" badge tag on left
    c.rect(7, 17, 10, 21, gr[2])
    c.hline(8, 9, 18, wh[6])
    c.hline(8, 9, 20, gr[5])
    # Glowing cyan 7-segment digits "1200"
    c.draw_text_3x5(12, 17, "1200", gl[5], gl[6])

    # Center Efficiency Bar / Andon Status Column (x=30..33, y=16..22)
    c.rect(30, 16, 33, 22, ku[0])
    c.hline(31, 32, 17, gr[5])
    c.hline(31, 32, 18, gr[4])
    c.hline(31, 32, 19, gr[4])
    c.hline(31, 32, 20, yl[4])
    c.hline(31, 32, 21, rd[3])

    # Right Counter: ACTUAL = "1198" (x=35..57, y=16..22)
    c.rect(35, 16, 57, 22, ku[0])
    # Amber "NOW" badge tag
    c.rect(36, 17, 39, 21, or_r[3])
    c.hline(37, 38, 18, wh[6])
    c.hline(37, 38, 20, yl[5])
    # Glowing amber-gold 7-segment digits "1198"
    c.draw_text_3x5(41, 17, "1198", or_r[4], yl[5])

    # Bottom metallic cabinet trim (y=24)
    c.hline(4, 59, 24, st[4])

    return c.to_image()


# ---------------------------------------------------------------------------
# 9. mo2k-c18-agv-factory-bot (2x2 -> 32x32, Class A)
#    Low-profile yellow-and-charcoal autonomous factory AGV mobile transport
#    robot with cyan LIDAR bumper carrying a blue parts tote
# ---------------------------------------------------------------------------
def gen_agv_factory_bot() -> Image.Image:
    c = Canvas(32, 32)
    yl = R["yellow"]
    bl = R["blue"]
    ku = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    tl = R["teal"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]
    or_r = R["orange"]

    # Ground shadow
    c.shadow_ellipse(3, 27, 28, 30)

    # --- Low-Profile Drive Wheels Peeking Under Chassis (y=26..28) ---
    c.rect(6, 26, 9, 28, ku[0])
    c.px(7, 27, ku[2])
    c.rect(22, 26, 25, 28, ku[0])
    c.px(23, 27, ku[2])

    # --- Autonomous AGV Robot Chassis (x=3..28, y=14..27, Class A: 5px 3/4 deck top) ---
    c.box34(
        3, 14, 28, 27, 4,
        out=ku[0],
        top_back=yl[3],
        top_main=yl[4],
        top_edge=yl[5],
        eave=yl[1],
        front_main=yl[3],
        front_hi=yl[4],
        front_sh=yl[2],
    )
    # Dark rotary lifting turntable pad on AGV top deck (around tote base)
    c.hline(6, 25, 17, ku[2])
    # Front-left red E-stop mushroom & front-right green/cyan wireless beacon on AGV deck shoulders
    c.px(5, 16, rd[4])
    c.px(5, 15, rd[5])
    c.px(26, 16, gr[5])
    c.px(26, 15, gl[6])

    # Diagonal black/yellow hazard chevrons at front corners (y=19..21)
    for cx in (4, 5, 6, 25, 26, 27):
        for cy in range(19, 22):
            if (cx + cy) % 2 == 0:
                c.px(cx, cy, ku[1])
    # Crisp AGV ID stencil on center yellow fascia
    c.hline(13, 18, 20, ku[1])
    c.px(14, 20, wh[6])
    c.px(17, 20, wh[6])

    # --- Recessed Cyan LIDAR Scanner Slot & Charcoal Optical Safety Bumper (y=22..26) ---
    c.rect(4, 22, 27, 24, ku[0])
    # Glowing 270-degree cyan LIDAR sweep laser & corner nav LEDs!
    c.hline(5, 26, 23, tl[3])
    c.hline(8, 23, 23, gl[5])
    c.hline(12, 19, 23, gl[6])
    c.px(15, 23, wh[6])
    c.px(16, 23, wh[6])
    c.px(5, 22, gl[5])
    c.px(26, 22, gl[5])

    # Heavy charcoal rubber bumper skirt (y=25..26)
    c.hline(4, 27, 25, ku[3])
    c.hline(4, 27, 26, ku[1])

    # --- Carried Royal-Blue Euro Parts Tote Bin (x=6..25, y=4..16, Class A: 5px open top) ---
    c.box34(
        6, 4, 25, 16, 5,
        out=bl[0],
        top_back=bl[3],
        top_main=bl[4],
        top_edge=bl[5],
        eave=bl[1],
        front_main=bl[3],
        front_hi=bl[4],
        front_sh=bl[2],
        chamfer_top=False,
    )
    # Recessed open tote interior packed with precision machined steel gears & copper pins!
    c.rect(8, 5, 23, 8, bl[1])
    c.hline(8, 23, 5, bl[0])
    # Machined metal parts neatly nested inside bin
    for gx in (9, 13, 17, 21):
        c.rect(gx, 6, gx + 2, 8, st[4])
        c.px(gx + 1, 6, wh[5])
        c.px(gx, 7, st[6])
    c.px(12, 7, or_r[4])
    c.px(20, 7, or_r[4])

    # Vertical structural ribs & white Kanban barcode sticker on blue tote front wall
    for rx in (9, 13, 22):
        c.vline(rx, 11, 15, bl[2])
        c.vline(rx + 1, 11, 15, bl[4])
    c.rect(16, 11, 20, 14, wh[6])
    c.hline(17, 19, 12, ku[1])  # micro barcode bars
    c.px(17, 13, bl[3])
    c.px(19, 13, rd[4])

    return c.to_image()


# ---------------------------------------------------------------------------
# 10. mo2k-c18-lathe-metalwork (3x2 -> 48x32, Class A)
#     Classic industrial slate-green metalworking precision lathe machine
#     with chuck, carriage handwheels, work lamp, and curled steel shavings
# ---------------------------------------------------------------------------
def gen_lathe_metalwork() -> Image.Image:
    c = Canvas(48, 32)
    md = R["midori"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]

    # Ground shadow
    c.shadow_rect(3, 29, 45, 30)

    # --- Articulated Gooseneck Halogen Work Lamp (x=19..27, y=1..8) ---
    c.vline(20, 4, 8, st[3])
    c.line(20, 4, 23, 2, st[4])
    # Domed slate-green lamp hood + warm glowing halogen spot
    c.rect(23, 1, 27, 4, md[1])
    c.hline(24, 26, 2, md[5])
    c.hline(24, 26, 3, md[3])
    c.hline(24, 26, 4, yl[5])
    c.px(25, 4, wh[6])

    # --- Rear Slate-Green Backsplash Guard (x=15..42, y=8..14) ---
    c.rect(15, 8, 42, 14, md[0])
    c.hline(16, 41, 8, md[5])  # 3/4 top lip of splash guard
    c.rect(16, 9, 41, 13, md[1])

    # --- Lower Cabinet Pedestals & Central Recessed Swarf Chip Pan (y=21..29) ---
    # Left pedestal cabinet (x=3..14, y=21..29)
    c.rect(3, 21, 14, 29, md[0])
    c.rect(4, 22, 13, 27, md[2])
    c.frame(5, 23, 12, 26, md[1])
    c.px(11, 24, st[5])  # cabinet latch
    c.hline(3, 14, 28, ku[1])  # toe kick

    # Right pedestal cabinet (x=35..43, y=21..29)
    c.rect(35, 21, 43, 29, md[0])
    c.rect(36, 22, 42, 27, md[2])
    c.frame(37, 23, 41, 26, md[1])
    c.px(38, 24, st[5])
    c.hline(35, 43, 28, ku[1])

    # Central chip tray brimming with curled spiral steel shavings! (x=14..35, y=22..27)
    c.rect(14, 22, 35, 27, md[0])
    c.rect(15, 23, 34, 26, st[1])
    c.hline(15, 34, 27, md[3])  # front lip of chip tray
    # Sparkling curled spiral metal swarf shavings inside tray
    shavings = [
        (16, 24, st[5]), (17, 25, cw[5]), (18, 24, st[3]),
        (20, 25, wh[5]), (21, 24, st[5]), (22, 25, tl[4]),
        (24, 24, cw[5]), (25, 25, st[4]), (27, 24, wh[5]),
        (28, 25, st[5]), (30, 24, st[4]), (31, 25, cw[5]),
        (32, 24, tl[4]),
    ]
    for sx, sy, scol in shavings:
        c.px(sx, sy, scol)
    # Two tiny stray curled steel shavings on floor rim
    c.px(21, 28, st[5])
    c.px(22, 28, cw[5])
    c.px(29, 28, st[4])

    # --- Left Geared Headstock (x=3..16, y=6..21, Class A: 5px deep 3/4 top plane) ---
    c.box34(
        3, 6, 16, 21, 4,
        out=md[0],
        top_back=md[3],
        top_main=md[4],
        top_edge=md[6],
        eave=md[1],
        front_main=md[3],
        front_hi=md[4],
        front_sh=md[2],
    )
    # Rubber mat + silver chuck key resting on headstock roof
    c.rect(5, 7, 13, 8, ku[1])
    c.hline(7, 10, 7, st[5])
    c.px(9, 8, st[5])
    # Headstock front controls: RPM chart plate, gear levers, oil sight glass, power buttons
    c.rect(5, 13, 9, 15, st[4])
    c.hline(6, 8, 14, ku[1])
    c.vline(12, 13, 15, st[5])
    c.px(12, 13, rd[4])  # red gear knob
    c.vline(14, 13, 15, st[5])
    c.px(14, 13, ku[0])  # black gear knob
    c.px(6, 18, yl[4])   # oil sight glass
    c.px(11, 18, gr[4])  # green start
    c.px(13, 18, rd[4])  # red stop

    # --- Precision Ground Steel Bed Ways, Leadscrew, Chuck & Spinning Shaft ---
    # 3/4 horizontal ground steel ways bed (x=16..36, y=16..18)
    c.hline(16, 36, 16, st[5])
    c.hline(16, 36, 17, st[2])
    c.hline(16, 36, 18, st[6])
    # Chrome leadscrew & feed rod below ways
    c.hline(15, 35, 20, st[4])
    c.hline(15, 35, 21, md[2])

    # Heavy 3-Jaw Machined Steel Lathe Chuck (x=16..19, y=11..17)
    c.rect(16, 11, 19, 17, st[1])
    c.hline(17, 18, 11, st[5])
    c.hline(17, 18, 12, wh[6])  # top specular glint
    c.hline(17, 18, 13, st[4])
    c.hline(17, 18, 14, ku[1])  # jaw slot
    c.hline(17, 18, 15, st[5])
    c.hline(17, 18, 16, st[3])

    # Turned cylindrical steel shaft workpiece between chuck & tailstock center (x=20..34, y=13..14)
    c.hline(20, 34, 13, wh[6])
    c.hline(20, 34, 14, st[4])

    # --- Right Tailstock & Handwheel (x=35..45, y=10..20, Class A: 4px 3/4 top plane) ---
    # Tapered chrome live-center quill supporting workpiece
    c.hline(34, 36, 13, st[6])
    c.hline(34, 36, 14, st[3])
    c.box34(
        36, 10, 43, 20, 3,
        out=md[0],
        top_back=md[3],
        top_main=md[4],
        top_edge=md[6],
        eave=md[1],
        front_main=md[3],
        front_hi=md[4],
        front_sh=md[2],
        chamfer_top=False,
    )
    c.px(39, 9, ku[1])  # quill lock lever
    # Tailstock right handwheel (x=44..45, y=12..16)
    c.vline(44, 14, 14, st[3])
    c.vline(45, 12, 16, st[5])
    c.px(45, 12, wh[5])
    c.px(45, 16, st[2])

    # --- Cross-Slide Toolpost & Carriage Apron with Twin Handwheels (x=22..30, y=12..23) ---
    # 4-way square toolpost & cutting bit right against shaft
    c.rect(24, 12, 27, 15, st[2])
    c.hline(24, 27, 12, st[5])
    c.px(25, 11, yl[4])  # brass toolpost clamping T-handle
    c.px(23, 14, yl[5])  # tiny hot cutting spark / carbide insert tip!

    # Carriage apron housing (x=22..30, y=17..23)
    c.rect(22, 17, 30, 23, md[0])
    c.rect(23, 18, 29, 22, md[3])
    c.hline(23, 29, 17, md[5])
    # Twin circular chrome handwheels on apron front
    for wx, wy in ((23, 19), (27, 19)):
        c.rect(wx, wy, wx + 2, wy + 2, st[5])
        c.px(wx, wy, wh[6])
        c.px(wx + 1, wy + 1, ku[1])
        c.px(wx + 2, wy + 2, st[2])

    return c.to_image()


ITEMS: list[tuple[str, str, int, int, str, object]] = [
    ("mo2k-c18-robot-arm-orange", "6축 오렌지 로봇암", 3, 3, "C", gen_robot_arm_orange),
    ("mo2k-c18-cnc-mill-machine", "대형 CNC 머시닝센터", 4, 3, "A", gen_cnc_mill_machine),
    ("mo2k-c18-plc-control-cab", "PLC 전기제어반 & 경광등", 2, 3, "A", gen_plc_control_cab),
    ("mo2k-c18-assembly-belt-ln", "전자 조립 컨베이어 & AOI", 4, 2, "A", gen_assembly_belt_ln),
    ("mo2k-c18-hydraulic-press", "대형 유압 프레스기", 3, 3, "A", gen_hydraulic_press),
    ("mo2k-c18-welding-booth-sp", "용접 작업대 & 차광커튼", 3, 2, "A", gen_welding_booth_sp),
    ("mo2k-c18-air-compressor-i", "블루 에어콤프레셔 탱크", 3, 2, "A", gen_air_compressor_i),
    ("mo2k-c18-factory-kpi-brd", "무재해·생산목표 전광판", 4, 2, "B", gen_factory_kpi_brd),
    ("mo2k-c18-agv-factory-bot", "자율주행 물류로봇(AGV)", 2, 2, "A", gen_agv_factory_bot),
    ("mo2k-c18-lathe-metalwork", "기계공장 정밀 범용 선반", 3, 2, "A", gen_lathe_metalwork),
]


def build_preview_4x(written: Sequence[tuple[str, int, int, str, Path]]) -> None:
    cols = 5
    rows = (len(written) + cols - 1) // cols
    cell_w, cell_h = 296, 260
    header_h = 40
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, sheet.width, header_h], fill=(18, 22, 30, 255))
    draw.text(
        (14, 12),
        "Modern Objects 2000 - c18_b02 (Smart Factory CNC / Robot Arm / Production Line / PLC)  |  4x Nearest QA Sheet",
        fill=(235, 240, 250, 255),
    )

    scale = 4
    for idx, (item_id, tw, th, fcls, png_path) in enumerate(written):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(36, 41, 54, 255),
            outline=(68, 76, 96, 255),
        )
        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        short_id = item_id.replace("mo2k-c18-", "")
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {short_id}", fill=(240, 244, 252, 255))
        draw.text(
            (x0 + 12, y0 + 25),
            f"{tw}x{th} tiles ({w}x{h}px)  [Class {fcls}]",
            fill=(148, 176, 214, 255),
        )

        # 4x stage with subtle 16px*4 tile grid
        im4 = im.resize((w * scale, h * scale), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 44 + ((cell_h - 56) - im4.height) // 2

        # Checkerboard stage backdrop behind sprite bounding box
        for cy in range(0, im4.height, 16):
            for cx in range(0, im4.width, 16):
                chk = (46, 52, 66, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (40, 46, 58, 255)
                draw.rectangle(
                    [sx + cx, sy + cy, min(sx + im4.width - 1, sx + cx + 15), min(sy + im4.height - 1, sy + cy + 15)],
                    fill=chk,
                )
        # 16px tile boundary guides (every 64px at 4x)
        for gx in range(0, im4.width + 1, 16 * scale):
            draw.line([(sx + gx, sy), (sx + gx, sy + im4.height)], fill=(62, 70, 88, 255))
        for gy in range(0, im4.height + 1, 16 * scale):
            draw.line([(sx, sy + gy), (sx + im4.width, sy + gy)], fill=(62, 70, 88, 255))

        sheet.alpha_composite(im4, (sx, sy))
        # 1x native thumbnail in top-right corner of cell
        tx = x0 + cell_w - 14 - w
        ty = y0 + 10
        draw.rectangle([tx - 2, ty - 2, tx + w + 1, ty + h + 1], fill=(28, 32, 42, 255), outline=(76, 86, 108, 255))
        sheet.alpha_composite(im, (tx, ty))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, int, int, str, Path]] = []
    for item_id, _ko, tw, th, fcls, fn in ITEMS:
        im = fn()
        assert im.size == (tw * 16, th * 16), f"{item_id}: expected {tw*16}x{th*16}, got {im.size}"
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        written.append((item_id, tw, th, fcls, out_path))
        print(f"Wrote {out_path.name} ({im.width}x{im.height}, Class {fcls})")

    build_preview_4x(written)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
